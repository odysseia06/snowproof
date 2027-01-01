# Snowproof

A skill that helps your coding agent design, build and review the interface inside your game. It works with Claude Code and Codex.

| On grass | On snow |
|---|---|
| ![White text over green grass: Bleeding, B bind the wound. It can be read.](docs/images/grass.webp) | ![The same white text over snow. It has almost disappeared.](docs/images/snow.webp) |

Both pictures show the same HUD. On snow, the line that says how to stop the bleeding has a contrast of 1.1, and text of that size needs 4.5. This is easy to miss when you test your game on grass. Snowproof stages such moments in your running game, takes the pictures and measures them. This is the same scene after the repair:

![The whole scene over snow. The readings, the notice, the chest's prompt and a red bleeding warning stand on dark plates, and the chest can be seen.](docs/images/repaired.webp)

## Install

**Claude Code**

```sh
claude plugin marketplace add odysseia06/snowproof
claude plugin install snowproof@snowproof
```

**Codex**

```sh
codex plugin marketplace add odysseia06/snowproof
codex plugin add snowproof@snowproof
```

**Other agents:** copy the folder `skills/snowproof` into the place where your agent looks for skills.

Start a new session afterwards. The scripts need Python 3.10 or newer with Pillow and numpy:

```sh
pip install pillow numpy
```

## Use

Say what you want in your own words:

- "Review the HUD. Can you read everything at night and on snow?"
- "I don't like this inventory. Find me a new look."
- "Build the crafting screen from the brief."

Your agent picks the skill up by itself. To call it by name, type `/snowproof:snowproof` in Claude Code or `$snowproof:snowproof` in Codex.

| Job | What you get |
|---|---|
| **Find a look** | Three to five directions that differ in idea, drawn over real frames of your game. You choose by looking, and the choice becomes a short written brief. |
| **Build** | The change itself, with pictures from the running game at every size. There is a guide for Godot 4. |
| **Review** | A list of findings ordered by what they cost the player, each with its evidence. Nothing in the game is changed. |

## What it pays attention to

- **The moment.** What is the player doing, what do they need to know now, and what happens if they miss it?
- **New look or new gameplay.** A nicer map that also shows the player's position is a new rule. The agent asks you before it adds one.
- **Every light.** The brightest, darkest and whitest scene of your game, at 720p, 1080p and ultrawide.
- **The player's own keyboard.** A prompt shows what is printed on the key, on any layout.
- **Who owns each key.** With a screen open, a key must not do one thing on the label and another in the world.

## The scripts

They also work without an agent.

| Script | What it does |
|---|---|
| `capture.gd` | Runs a Godot game, stages each moment you describe, and saves it with the interface shown and hidden. Your project isn't changed. |
| `measure.py` | Reports how much of the view is covered, and the contrast, size and clipping of each text. |
| `sheet.py` | Puts all pictures on one page, or enlarges the texts that are hardest to read. |

The limits come from the Xbox Accessibility Guidelines for [text](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101) and [contrast](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102) on a PC. They show you where to look first.

The Python scripts only read files, so they work with any engine. [Measuring in another engine](skills/snowproof/reference/other-engines.md) describes the files.

## Try it on the demo

`demo/` is a small Godot scene with a faulty HUD and a repaired one. From the root of this repo:

```sh
godot --path demo --script "$PWD/skills/snowproof/scripts/capture.gd" -- --moments "$PWD/demo/moments.gd" --out "$PWD/captures"
python skills/snowproof/scripts/measure.py captures
python skills/snowproof/scripts/sheet.py captures --weak
```

[FAULTS.md](demo/FAULTS.md) lists every fault in it, including the ones no script can find. To look around yourself, open the project and press 1, 2 and 3 for day, night and snow, and Tab to switch HUDs.

## What it can't do

- It can't tell if a player understands a screen or notices a warning in time. Someone has to play for that, and the review says so.
- `capture.gd` is for Godot 4.7 or newer. It needs a window, so it doesn't run headless.
- `measure.py` sometimes takes a small picture for a text. Look at the enlarged pictures before you trust a number.

## Contribute

Bug reports, and pictures of interfaces it judged wrongly, are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) says how to run the tests.

## License

[MIT](LICENSE)
