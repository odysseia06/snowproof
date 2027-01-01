# Finding a direction

Use this when the look is open: a new interface, or one the owner wants replaced. The result is a choice the owner makes by looking, followed by a brief.

## 1. Collect what is fixed

- **Facts.** From the code, list what the current interface tells the player, which actions it offers, and which keys it uses. Each direction must find a place for all of it, or say openly what it drops.
- **Decisions.** What the owner has already settled, and what they said they dislike, in their words. When an old look is being replaced, treat it as something to avoid. Don't offer a polished version of it.
- **Moments.** Pick four to six that matter most: one quiet, one busy, one with a screen open, one where something is missing or blocked, and the hardest one to read. Every direction will show the same moments.

Ask the owner only what you can't find out. One or two questions are usually enough: what should the player feel or notice first, and what would be wrong even if it looked good?

## 2. Get real frames

Mock up over pictures from the game, never over an empty background or a generated scene. `capture.gd` saves each moment with the interface hidden (`<name>.off.png`). Take them at 1920x1080 or the game's own size, in bright, dark and white scenes.

Use the game's real item names, pictures, numbers and longest texts. Take the values from a real state, and mark any you made up.

## 3. Find directions that differ in idea

Start from what should **lead**. One direction can lead with place, another with time, with the things carried, with the work being done, or with the view itself and almost nothing on top. Ask of each:

- What does the player look at first?
- What does this make easy that is hard today?
- Where does it get its form? Look in the game's own world: its tools, its printed matter, its trades, its period, how its people would record such a thing.
- Does the interface exist inside that world, or only for the player?

Three to five directions. If two of them would look the same in grey, they are one direction in two colours, so replace one.

Two habits to watch in yourself:

- **The default game panel:** translucent dark rectangles, a cyan or mint accent, rounded corners, thin line icons. Offer it only if the game's world calls for it.
- **The costume:** a picture of an old object with controls lost inside it. Borrow type, colour, order and one strong idea from the object. Keep choosing, scrolling and closing as plain as in any good game.

## 4. Draw them

Build each direction as an HTML page at the full size of the frame, with the frame as its background. HTML is quick to change and easy to open. It is only a picture, and none of it goes into the game.

Make one index page that:

- shows all directions side by side in the same moment, and opens any of them full size;
- switches moment and light for all of them at once;
- says under each what leads and what the downside is.

Draw text at the size it would have on the player's screen. Draw at least one blocked action, one full case and the longest name. If you can't see how the engine would draw something, leave it out or say it needs a trial.

## 5. Check them before the owner looks

- Every fact from step 1 has a place, or its loss is on the list.
- Text is readable over the snow, night and bright frames. Mockups often pass only on the frame they were drawn on.
- Keys on the labels are the ones on the player's keyboard.
- At half size, you can still tell what comes first.

Open the page yourself and look at each direction in each light. Fix what is broken first. An ugly mistake in a mockup costs the direction its fair chance.

## 6. Present them

For each direction, in the same order and in plain words:

- **Leads with:** one sentence on the idea.
- **Plays like:** what the player does differently in one of the moments.
- **Downside:** the real one, such as slow to scan, hard to read at night or a lot of work.
- **New gameplay:** every rule it adds or changes, or "none".
- **Cost:** what has to be built, including art.

Say which one you recommend and why. Then ask one question: which direction? The owner may combine two, change one or reject them all. A rejection tells you something, so ask what felt wrong before drawing more.

## 7. After the choice

Ask about the gameplay items of the chosen direction one at a time, each with your suggestion. Then write the brief described in `SKILL.md`. Record the rejected directions in one line each, with the reason, so nobody offers them again.

Plan the build in parts. Put first the part that proves the idea, and show the owner each part running before you start the next.
