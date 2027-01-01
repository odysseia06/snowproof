// The stage SnowproofCapture needs, for one game. This one runs on its own in an empty project.
// Copy it and replace every part: load your real level, put the game into the moment the way its own tests do,
// and point each mark at the real widget. Water is drawn with UMG here and the offer with Slate, to show both.
#include "SnowproofCapture.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/Border.h"
#include "Components/TextBlock.h"
#include "Dom/JsonObject.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Styling/CoreStyle.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

class FStreamExample : public ISnowproofStage
{
	TStrongObjectPtr<UBorder> Water;
	TStrongObjectPtr<UTextBlock> Litres;
	TSharedPtr<SWidget> Interface;
	TSharedPtr<SBorder> Strain;
	TSharedPtr<STextBlock> Offer;
	bool bBlocked = false;

	virtual void Begin(UWorld& World) override
	{
		// In a real game: FMath::RandInit(1), a throwaway save slot, then open the main level and let Ready() wait for it.
		if (const APlayerController* Player = World.GetFirstPlayerController())
			Player->PlayerCameraManager->SetManualCameraFade(1, FColor(58, 90, 72), false);

		// A font size is in points: 21 is 28 pixels at 1920x1080. Unreal scales everything here with the shorter side of the view.
		Litres.Reset(NewObject<UTextBlock>());
		Litres->SetFont(FCoreStyle::GetDefaultFontStyle("Regular", 22));
		Water.Reset(NewObject<UBorder>());
		Water->SetBrushColor(FColor(16, 20, 24));
		Water->SetPadding(FMargin(12, 8));
		Water->SetContent(Litres.Get());

		Interface = SNew(SOverlay)
			+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(40) [ Water->TakeWidget() ]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 202)
			[
				SAssignNew(Strain, SBorder).Padding(FMargin(24, 6))
				.BorderImage(FCoreStyle::Get().GetBrush("GenericWhiteBox")).BorderBackgroundColor(FLinearColor(FColor(16, 20, 24)))
				[ SAssignNew(Offer, STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 21)).ColorAndOpacity(FLinearColor::White).Justification(ETextJustify::Center) ]
			];
		World.GetGameViewport()->AddViewportWidgetContent(Interface.ToSharedRef());
	}

	virtual void Stage(const FJsonObject& Moment) override
	{
		// This project has no game behind it, so it draws what the scenario expects. Yours must not: use the moment's state, and let the real rules decide.
		const TSharedPtr<FJsonObject> Shows = Moment.GetObjectField(TEXT("shows"));
		const TSharedPtr<FJsonValue> Shown = Shows->TryGetField(TEXT("strain"));
		const TSharedPtr<FJsonObject>* Parts = nullptr;
		FString Reason;
		bBlocked = Shown && Shown->TryGetObject(Parts) && (*Parts)->TryGetStringField(TEXT("blocked"), Reason);
		Litres->SetText(FText::FromString(TEXT("Water ") + Says(Shows->TryGetField(TEXT("water")), TEXT("0 l"))));
		Offer->SetText(FText::FromString(TEXT("E  ") + Says(Shown, TEXT("")) + (bBlocked ? TEXT("\nNeeds a cloth") : TEXT(""))));
		Strain->SetVisibility(Shown ? EVisibility::HitTestInvisible : EVisibility::Collapsed);
	}

	static FString Says(const TSharedPtr<FJsonValue>& Shown, const FString& Otherwise)
	{
		const TSharedPtr<FJsonObject>* Parts = nullptr;
		if (!Shown) return Otherwise;
		return Shown->TryGetObject(Parts) ? (*Parts)->GetStringField(TEXT("says")) : Shown->AsString();
	}

	virtual TArray<FSnowproofMark> Marks() override
	{
		return { FSnowproofMark("hud.water", Water.Get()), FSnowproofMark("hud.strain", Strain, bBlocked ? "blocked" : "normal", "E") };
	}

	virtual void Hide(bool bHidden) override { Interface->SetVisibility(bHidden ? EVisibility::Collapsed : EVisibility::SelfHitTestInvisible); }
};

static const bool bRegistered = [] { SnowproofCapture::Stage() = MakeShared<FStreamExample>(); return true; }();
