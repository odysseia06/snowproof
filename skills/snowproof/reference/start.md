# Starting in a game

The result: `GAME.md`, a set-up project folder, and an agreement on which surface comes first.

## 1. Set up

Run `init` in the game's root. It recognises the engine, and makes `.snowproof/` and a folder for the design. If the game already has a `ui/` folder with code in it, the design goes to `ui-design/`. `--design` chooses another place.

Then open `.snowproof/config.yaml`:

- `sizes`: what the game has to support. Smallest window, usual size, widest shape.
- `keys`: a label for each input action, for mockups only. The game itself asks the player's keyboard.
- `settings`: other ways to play that need their own pictures, such as a gamepad, a larger interface or another language. See `layout.md`.
- `capture`: leave it empty until the game can be staged. See `engines.md`.

## 2. Read before asking

Run `discover`. It lists what the code could show or offer, each with its file and line, in groups: input actions, events, state, text already on screen, and developer tools. These are candidates. That the game knows something doesn't mean the player may.

The list is made with simple patterns, so it is a start and not complete. Look yourself for the functions that refuse an action, and for the words the game already uses.

Then read the game's notes and play it, or look at pictures of it. Most questions answer themselves.

## 3. Write GAME.md with the owner

Two pages at most, in the owner's words. Ask only what you couldn't find out, three questions at a time.

```markdown
# <Name>
<What the player does and why it is worth doing, in two sentences.>

## Engine
<Engine and version, where interface code lives, how the game is started and tested.>

## Playing it
<View and camera. What the hands do. How much time there is, and when it gets hectic.>

## Screens and light
<Sizes, distance from the eyes: desk, handheld, sofa. The brightest, darkest and whitest scene.>

## Input
<Devices. The names of the input actions. Keyboards other than English.>

## What stays hidden
<Facts the simulation knows and the character doesn't.>

## Words
<The game's own terms, and words it never uses. Languages.>

## Rules the owner set
<Each with its date, if it is known.>
```

The tool doesn't approve this file. Show it to the owner, correct it, and write their answers with the date under the last heading.

Look and colours don't belong here. They go to `direction.md`, in the next step.

## 4. Ask what they want

Go through one round of `brainstorm.md` now: what playing should feel like, and how present the interface should be. The look can wait until a surface needs one, but write down what the owner says about it by themselves.

## 5. Choose the first surface

Suggest one: the surface that costs the player most today. A HUD is a good start, because everything else has to live beside it. Keep surfaces small enough to look at in one picture. A bag and a map are two.

Then go on with `meaning.md`.

## An interface that already exists

If it is only debug text or a placeholder, treat the surface as new: write layer 1 as it should be, and tell the owner what the debug text shows that you left out.

Otherwise write layer 1 from what the game does today, not from what it should do. Where code and picture disagree, or something looks like an accident, put it under `open:`. Once the owner approves that, every later change is measured against it, and nothing gets lost in a redesign.
