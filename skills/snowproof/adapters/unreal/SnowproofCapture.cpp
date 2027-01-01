#include "SnowproofCapture.h"

#include "AssetCompilingManager.h"
#include "Blueprint/UserWidget.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/RichTextBlock.h"
#include "Containers/Ticker.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Framework/Text/RichTextMarkupProcessing.h"
#include "ImageUtils.h"
#include "Input/HittestGrid.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Serialization/JsonSerializer.h"
#include "Types/ReflectionMetadata.h"
#include "UnrealClient.h"
#include "Widgets/SViewport.h"
#include "Widgets/Text/SRichTextBlock.h"
#include "Widgets/Text/STextBlock.h"

DEFINE_LOG_CATEGORY_STATIC(LogSnowproof, Log, All);

using FJsonRow = TArray<TSharedPtr<FJsonValue>>;

TSharedPtr<ISnowproofStage>& SnowproofCapture::Stage()
{
	static TSharedPtr<ISnowproofStage> Stage;
	return Stage;
}

FSnowproofMark::FSnowproofMark(const FString& Id, const UWidget* Widget, const FString& State, const FString& Key, TOptional<FString> Says)
	: FSnowproofMark(Id, Widget ? Widget->GetCachedWidget() : nullptr, State, Key, Says) {}

// ---- Reading one marked thing ----
// Everything is measured in the pixels of the window, where Slate painted it last. That is after DPI scaling and render transforms.

static TSharedPtr<FJsonValue> Number(double Value) { return MakeShared<FJsonValueNumber>(FMath::RoundToDouble(Value * 10) / 10); }

static FJsonRow Box(const FSlateRect& Rect, const FSlateRect& Picture)
{
	return { Number(Rect.Left - Picture.Left), Number(Rect.Top - Picture.Top), Number(Rect.Right - Rect.Left), Number(Rect.Bottom - Rect.Top) };
}

static bool Holds(const FSlateRect& Big, const FSlateRect& Small, float Above = 1.5f)
{
	return Small.Left >= Big.Left - 1.5f && Small.Right <= Big.Right + 1.5f && Small.Top >= Big.Top - Above && Small.Bottom <= Big.Bottom + Above;
}

static FSlateRect Place(const SWidget& Widget) { return Widget.GetPaintSpaceGeometry().GetRenderBoundingRect(); }

/** How much of itself a widget shows, with every parent's render opacity and colour. */
static float Opacity(const SWidget& Widget)
{
	return Widget.GetPersistentState().WidgetStyle.GetColorAndOpacityTint().A * Widget.GetRenderOpacity();
}

/** Every parent up to the viewport has to lay its child out. A closed page of a switcher is not hidden, only left out. */
static bool Seen(const TSharedPtr<SWidget>& Widget, const SWidget& Viewport)
{
	for (TSharedPtr<SWidget> Up = Widget; Up.Get() != &Viewport;)
	{
		const TSharedPtr<SWidget> Parent = Up ? Up->GetParentWidget() : nullptr;
		if (!Parent) return false;
		FArrangedChildren Children(EVisibility::Visible);
		Parent->ArrangeChildren(Parent->GetPaintSpaceGeometry(), Children);
		if (!Children.GetInternalArray().ContainsByPredicate([&](const FArrangedWidget& Child) { return Child.Widget == Up; })) return false;
		Up = Parent;
	}
	return Opacity(*Widget) >= 0.05f;
}

/** The widget paints once more, into a list of our own, and the list knows where the letters went and in which colour. */
template <typename TBlock>
static void AddText(const TBlock& Block, FString Text, float Points, const FSlateRect& Picture, const FString& Element, FJsonRow& Texts)
{
	const FSlateWidgetPersistentState& Painted = Block.GetPersistentState();
	const FGeometry& Geometry = Painted.AllottedGeometry;
	FHittestGrid Grid;
	FSlateWindowElementList List(FSlateApplication::Get().FindWidgetWindow(Block.AsShared()));
	FWidgetStyle Style = Painted.WidgetStyle;
	Block.OnPaint(FPaintArgs(nullptr, Grid, FVector2f::ZeroVector, FApp::GetCurrentTime(), 0), Geometry, FSlateRect(-1e6f, -1e6f, 1e6f, 1e6f),
		List, 0, Style.BlendOpacity(Block.GetRenderOpacity()), Painted.bParentEnabled);

	FSlateRect Ink;
	FLinearColor Color(ForceInit);
	float Widest = -1, Line = 0;
	bool bDimmed = false;
	auto Look = [&](const auto& Drawn, FVector2f Size)
	{
		const FSlateRect Here = TransformRect(Drawn.GetRenderTransform(), FSlateRotatedRect(FSlateRect(FVector2f::ZeroVector, Size))).ToBoundingRect();
		Ink = Widest < 0 ? Here : Ink.Expand(Here);
		Line = FMath::Max(Line, Here.Bottom - Here.Top);
		if (Size.X < Widest) return; // The colour of the longest piece. A shadow is as long as its text, and drawn before it.
		Widest = Size.X;
		Color = Drawn.GetTint();
		bDimmed = EnumHasAnyFlags(Drawn.GetDrawEffects(), ESlateDrawEffect::DisabledEffect);
	};
	for (const auto& Drawn : List.GetUncachedDrawElements().Get<(uint8)EElementType::ET_ShapedText>()) Look(Drawn, FVector2f(Drawn.GetLocalSize()));
	for (const auto& Drawn : List.GetUncachedDrawElements().Get<(uint8)EElementType::ET_Text>()) Look(Drawn, FVector2f(Block.GetDesiredSize()));
	if (Widest < 0) return;

	// Font sizes are points at 96 to the inch. Without a size, a line is about 1.2 times as high as its letters.
	const float Scale = Geometry.GetAccumulatedRenderTransform().GetMatrix().GetScale().GetVector().Y;
	const float Height = Points > 0 ? Points * FontConstants::RenderDPI / 72.f * Scale * 0.95f : Line * 0.8f;

	// What its parents, the widget itself and the edge of the screen let through.
	bool bAny = false;
	const FSlateRect OnScreen = Ink.IntersectionWith(Picture, bAny);
	if (!bAny || !FSlateRect::DoRectanglesIntersect(OnScreen, Painted.CullingBounds)) return;
	const bool bCut = !Holds(Painted.CullingBounds, OnScreen, Height * 0.3f)
		|| (Block.GetClipping() != EWidgetClipping::Inherit && !Holds(Geometry.GetRenderBoundingRect(), OnScreen, Height * 0.3f));

	TArray<FString> Words;
	Text.ParseIntoArrayWS(Words);
	const FColor Shown = FLinearColor(Color.R, Color.G, Color.B).ToFColorSRGB();
	TSharedRef<FJsonObject> Entry = MakeShared<FJsonObject>();
	Entry->SetStringField(TEXT("element"), Element);
	Entry->SetStringField(TEXT("text"), FString::Join(Words, TEXT(" ")));
	Entry->SetArrayField(TEXT("box"), Box(Ink, Picture));
	Entry->SetField(TEXT("height"), Number(Height));
	Entry->SetArrayField(TEXT("color"), { Number(Shown.R), Number(Shown.G), Number(Shown.B), Number(255) });
	Entry->SetNumberField(TEXT("alpha"), FMath::RoundToDouble(Color.A * (bDimmed ? 0.45 : 1) * 100) / 100); // Slate draws a disabled widget at 0.45.
	Entry->SetBoolField(TEXT("cut"), bCut);
	Entry->SetBoolField(TEXT("outside"), !Holds(Picture, Ink));
	Texts.Add(MakeShared<FJsonValueObject>(Entry));
}

/** Every text below a widget that is laid out now. */
static void AddTexts(const SWidget& Widget, const FSlateRect& Picture, const FString& Element, FJsonRow& Texts)
{
	static const FName Plain("STextBlock"), Rich("SRichTextBlock");
	if (Widget.GetType() == Plain)
	{
		const STextBlock& Block = static_cast<const STextBlock&>(Widget);
		if (!Block.GetText().IsEmptyOrWhitespace()) AddText(Block, Block.GetText().ToString(), Block.GetFont().Size, Picture, Element, Texts);
	}
	else if (Widget.GetType() == Rich)
	{
		const SRichTextBlock& Block = static_cast<const SRichTextBlock&>(Widget);
		TArray<FTextLineParseResults> Lines;
		FString Words;
		FDefaultRichTextMarkupParser::GetStaticInstance()->Process(Lines, Block.GetText().ToString(), Words);
		FString Told;
		for (const FTextLineParseResults& Line : Lines)
		{
			for (const FTextRunParseResults& Run : Line.Runs)
			{
				const FTextRange& Part = Run.Name.IsEmpty() ? Run.OriginalRange : Run.ContentRange;
				Told += Words.Mid(Part.BeginIndex, Part.Len());
			}
			Told += TEXT(" ");
		}
		// Only UMG can tell the size of a rich text.
		const TSharedPtr<FReflectionMetaData> About = Block.GetMetaData<FReflectionMetaData>();
		const URichTextBlock* Source = About ? Cast<URichTextBlock>(About->SourceObject.Get()) : nullptr;
		AddText(Block, Told, Source ? Source->GetCurrentDefaultTextStyle().Font.Size : 0, Picture, Element, Texts);
	}
	FArrangedChildren Children(EVisibility::Visible);
	Widget.ArrangeChildren(Widget.GetPaintSpaceGeometry(), Children);
	for (const FArrangedWidget& Child : Children.GetInternalArray())
		if (Opacity(*Child.Widget) >= 0.05f) AddTexts(*Child.Widget, Picture, Element, Texts);
}

// ---- Going through the plan ----

/** A list of small steps, one a frame. A step is asked again every frame until it says it is done. */
class FSnowproofRun
{
public:
	void Start(const FString& PlanFile)
	{
		Handle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateRaw(this, &FSnowproofRun::Tick));
		GAreScreenMessagesEnabled = false; // The engine's own warnings would stand in the pictures.

		FString Text;
		TSharedPtr<FJsonObject> Plan;
		if (!SnowproofCapture::Stage()) return Fail(TEXT("Nobody set SnowproofCapture::Stage(). See StreamExample.cpp."));
		if (!FApp::CanEverRender()) return Fail(TEXT("With -nullrhi Unreal draws nothing. Use -RenderOffscreen."));
		if (!FFileHelper::LoadFileToString(Text, *PlanFile) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Plan) || !Plan)
			return Fail(FString::Printf(TEXT("Cannot read the plan %s."), *PlanFile));

		Then([] { const UWorld* World = GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr; return World && World->HasBegunPlay(); });
		Then([] { SnowproofCapture::Stage()->Begin(*GEngine->GameViewport->GetWorld()); return true; });
		Settle();
		for (const TSharedPtr<FJsonValue>& Value : Plan->GetArrayField(TEXT("moments")))
		{
			const TSharedPtr<FJsonObject> Moment = Value->AsObject();
			Then([Moment] { SnowproofCapture::Stage()->Stage(*Moment); return true; });
			Settle();
			for (const TSharedPtr<FJsonValue>& Pair : Plan->GetArrayField(TEXT("sizes")))
			{
				const FIntPoint Size(Pair->AsArray()[0]->AsNumber(), Pair->AsArray()[1]->AsNumber());
				Then([Size] { FSystemResolution::RequestResolutionChange(Size.X, Size.Y, EWindowMode::Windowed); return true; });
				Then([this, Size] { return ViewportSize() == Size || Frames > ResizeFrames; });
				Settle();
				Take(Moment, Plan->GetStringField(TEXT("out")) / FString::Printf(TEXT("%dx%d"), Size.X, Size.Y), Size);
			}
		}
	}

private:
	static constexpr int32 SettleFrames = 12, ResizeFrames = 60;
	static constexpr double Patience = 120; // Seconds one step may take.

	FTSTicker::FDelegateHandle Handle;
	TArray<TFunction<bool()>> Steps;
	int32 Step = 0, Frames = 0;
	double Since = 0;
	bool bFailed = false, bWasPaused = false;
	TSharedPtr<FJsonObject> Record;

	void Then(TFunction<bool()> Do) { Steps.Add(MoveTemp(Do)); }
	void Wait(int32 Count) { Then([this, Count] { return Frames >= Count; }); }
	void Settle()
	{
		// An uncooked game still compiles its shaders and textures now.
		Then([] { return SnowproofCapture::Stage()->Ready() && FAssetCompilingManager::Get().GetNumRemainingAssets() == 0; });
		Wait(SettleFrames);
	}

	bool Tick(float)
	{
		if (Frames++ == 0) Since = FPlatformTime::Seconds();
		if (Step < Steps.Num() && !Steps[Step]())
		{
			if (FPlatformTime::Seconds() - Since < Patience) return true;
			Fail(FString::Printf(TEXT("Waited %.0f seconds for Ready() or for the level."), Patience));
			Step = Steps.Num();
		}
		Frames = 0;
		if (++Step < Steps.Num()) return true;
		// A polite exit always ends with 0 on Windows, whatever code it is given.
		FPlatformMisc::RequestExitWithStatus(true, bFailed ? 1 : 0);
		return false;
	}

	void Fail(const FString& Problem)
	{
		bFailed = true;
		UE_LOG(LogSnowproof, Error, TEXT("%s"), *Problem);
	}

	static FIntPoint ViewportSize() { return GEngine->GameViewport->Viewport->GetSizeXY(); }

	void Take(const TSharedPtr<FJsonObject>& Moment, const FString& Folder, FIntPoint Size)
	{
		const FString Path = Folder / Moment->GetStringField(TEXT("name"));
		const auto Reached = [Size] { return ViewportSize() == Size; };
		Then([this, Reached, Size]
		{
			if (Reached())
			{
				// Stop the world, so the pictures differ only by the interface.
				bWasPaused = UGameplayStatics::IsGamePaused(GEngine->GameViewport);
				UGameplayStatics::SetGamePaused(GEngine->GameViewport, true);
				// The eye goes on adapting in a paused game. A cut ends that at once.
				if (APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(GEngine->GameViewport, 0)) Camera->SetGameCameraCutThisFrame();
				GEngine->RedrawViewports(false);
			}
			else Fail(FString::Printf(TEXT("The view became %s instead of %s. Use -RenderOffscreen, or a smaller size of the same shape."), *ViewportSize().ToString(), *Size.ToString()));
			return true;
		});
		Wait(SettleFrames);
		Then([this, Reached, Path, Moment]
		{
			if (!Reached()) return true;
			Save(Path + TEXT(".on.png"));
			Read(*Moment);
			SnowproofCapture::Stage()->Hide(true);
			return true;
		});
		Wait(2);
		Then([this, Reached, Path] { if (Reached()) Save(Path + TEXT(".off.png")); return true; });
		Wait(2);
		Then([this, Reached, Path]
		{
			if (!Reached()) return true;
			Save(Path + TEXT(".off2.png"));
			SnowproofCapture::Stage()->Hide(false);
			UGameplayStatics::SetGamePaused(GEngine->GameViewport, bWasPaused);
			FString Text;
			FJsonSerializer::Serialize(Record.ToSharedRef(), TJsonWriterFactory<>::Create(&Text));
			if (!FFileHelper::SaveStringToFile(Text, *(Path + TEXT(".json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)) Fail(TEXT("Cannot save ") + Path + TEXT(".json"));
			UE_LOG(LogSnowproof, Display, TEXT("%s, %d elements, %d texts"), *Path, Record->GetArrayField(TEXT("elements")).Num(), Record->GetArrayField(TEXT("texts")).Num());
			return true;
		});
	}

	void Save(const FString& Path)
	{
		TArray<FColor> Pixels;
		FIntVector Size;
		GEngine->RedrawViewports(false); // Or the interface is painted a second time over the last frame, and looks less see-through than it is.
		const bool bDrawn = FSlateApplication::Get().TakeScreenshot(GEngine->GameViewport->GetGameViewportWidget().ToSharedRef(), Pixels, Size);
		for (FColor& Pixel : Pixels) Pixel.A = 255; // Otherwise the alpha of the interface ends up in the file.
		if (!bDrawn || FIntPoint(Size.X, Size.Y) != ViewportSize() || !FImageUtils::SaveImageByExtension(*Path, FImageView(Pixels.GetData(), Size.X, Size.Y)))
			Fail(TEXT("Cannot save ") + Path);
	}

	void Read(const FJsonObject& Moment)
	{
		const SWidget& Viewport = *GEngine->GameViewport->GetGameViewportWidget();
		const FSlateRect Picture = Place(Viewport);
		FJsonRow Elements, Texts;
		for (const FSnowproofMark& Mark : SnowproofCapture::Stage()->Marks())
		{
			if (!Seen(Mark.Widget, Viewport)) continue;
			FJsonRow Found;
			AddTexts(*Mark.Widget, Picture, Mark.Id, Found);
			const FString Joined = FString::JoinBy(Found, TEXT(" "), [](const TSharedPtr<FJsonValue>& Entry) { return Entry->AsObject()->GetStringField(TEXT("text")); });
			TSharedRef<FJsonObject> Entry = MakeShared<FJsonObject>();
			Entry->SetStringField(TEXT("id"), Mark.Id);
			Entry->SetArrayField(TEXT("box"), Box(Place(*Mark.Widget), Picture));
			Entry->SetStringField(TEXT("state"), Mark.State);
			Entry->SetStringField(TEXT("key"), Mark.Key);
			Entry->SetStringField(TEXT("says"), Mark.Says.Get(Joined));
			Elements.Add(MakeShared<FJsonValueObject>(Entry));
			Texts.Append(Found);
		}
		TSharedRef<FJsonObject> World = MakeShared<FJsonObject>();
		for (const TPair<FString, FVector2D>& Point : SnowproofCapture::Stage()->World())
			World->SetArrayField(Point.Key, { MakeShared<FJsonValueNumber>(Point.Value.X), MakeShared<FJsonValueNumber>(Point.Value.Y) });
		Record = MakeShared<FJsonObject>();
		for (const TCHAR* Name : { TEXT("light"), TEXT("about") })
		{
			FString Value;
			Moment.TryGetStringField(Name, Value);
			Record->SetStringField(Name, Value);
		}
		Record->SetStringField(TEXT("moment"), Moment.GetStringField(TEXT("name")));
		Record->SetArrayField(TEXT("size"), { Number(ViewportSize().X), Number(ViewportSize().Y) });
		Record->SetObjectField(TEXT("world"), World);
		Record->SetArrayField(TEXT("elements"), Elements);
		Record->SetArrayField(TEXT("inks"), {});
		Record->SetArrayField(TEXT("texts"), Texts);
		if (const TOptional<TArray<FString>> Events = SnowproofCapture::Stage()->Events())
		{
			FJsonRow Told;
			for (const FString& Event : *Events)
				Told.Add(MakeShared<FJsonValueString>(Event));
			Record->SetArrayField(TEXT("events"), Told);
		}
	}
};

static FDelayedAutoRegisterHelper GSnowproof(EDelayedRegisterRunPhase::EndOfEngineInit, []
{
	static TUniquePtr<FSnowproofRun> Run;
	FString PlanFile;
	if (IsRunningGame() && FParse::Value(FCommandLine::Get(), TEXT("-snowproof="), PlanFile, false)) (Run = MakeUnique<FSnowproofRun>())->Start(PlanFile);
});
