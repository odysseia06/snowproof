// Snowproof for Unreal Engine 5: stages the moments of a plan in the running game and saves what was drawn.
// Reads UMG and Slate. Put SnowproofCapture.h and .cpp in your game's module, and a stage of your own beside them
// (StreamExample.cpp shows one). The module's Build.cs needs "UMG", "Slate", "SlateCore" and "Json". Then start the game:
//
//   UnrealEditor-Cmd.exe Game.uproject -game -snowproof="<plan.json>" -RenderOffscreen -unattended -nosplash
//
// -RenderOffscreen draws without a window, so nothing pops up and a picture may be larger than the screen.
// With -windowed in its place you can watch, and a size that doesn't fit on the screen fails.
// Without -snowproof these files do nothing. Exit code 0: all pictures saved. 1: something failed, and the log says what.
#pragma once

#include "CoreMinimal.h"

class FJsonObject;
class SWidget;
class UWidget;
class UWorld;

/** One thing of layer 1 that is on screen now. Widget is a UMG widget or a Slate one. */
struct FSnowproofMark
{
	FString Id;
	TSharedPtr<SWidget> Widget;
	FString State, Key;
	TOptional<FString> Says; // For text a widget draws itself. Left out, the texts below the mark are joined.

	FSnowproofMark(const FString& Id, TSharedPtr<SWidget> Widget, const FString& State = TEXT("normal"), const FString& Key = FString(), TOptional<FString> Says = {})
		: Id(Id), Widget(Widget), State(State), Key(Key), Says(Says) {}
	FSnowproofMark(const FString& Id, const UWidget* Widget, const FString& State = TEXT("normal"), const FString& Key = FString(), TOptional<FString> Says = {});
};

/** What your game has to provide. */
class ISnowproofStage
{
public:
	virtual ~ISnowproofStage() = default;
	virtual void Begin(UWorld& World) = 0;               // Load the scene, with a fixed seed and a throwaway save.
	virtual void Stage(const FJsonObject& Moment) = 0;   // Put the game into this moment: one entry of the plan, as it stands in the scenario files.
	virtual bool Ready() { return true; }                // Asked every frame after both. Say no while a level loads or something still fades in.
	virtual TArray<FSnowproofMark> Marks() = 0;          // What is on screen now.
	virtual void Hide(bool bHidden) = 0;                 // The whole interface, for the second picture.
	virtual TMap<FString, FVector2D> World() { return {}; } // Points in the world, 0 to 1 from the top left.
	virtual TOptional<TArray<FString>> Events() { return {}; } // What the game did because of the moment's last step, such as "moored".
};

namespace SnowproofCapture
{
	/** Put your stage here while the module loads: SnowproofCapture::Stage() = MakeShared<FMyStage>(); */
	TSharedPtr<ISnowproofStage>& Stage();
}
