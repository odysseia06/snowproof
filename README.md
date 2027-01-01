# Snowproof

A skill that helps your coding agent design, build and test the interface inside your game. It works with any engine, and with Claude Code, Codex and other agents.

![A mail airship lands at a mountain town over snow. The interface is made of post: an addressed letter with a postmark that says two minutes early, a strip of tickets for wind, speed, gas and ballast, and a blue stamp with the key E beside the words Throw the line.](docs/images/landing.webp)

This is Fairweather, a small invented game. Its interface was made with Snowproof, and it runs: [try it](examples/fairweather/README.md).

## Three decisions instead of one

Ask an agent for a new look, and it may also move your warnings, drop a number or offer a key too early. Snowproof splits an interface into three layers, and you approve them one by one.

| Layer | You decide |
|---|---|
| **1. Meaning** | What the player learns and can do in each situation, and what stays hidden |
| **2. Layout** | Where the player finds each thing, on every screen size |
| **3. Art** | How the same things look |

First the layout in plain grey. Then the same moment, drawn:

| Layout | Art |
|---|---|
| ![The storm with plain grey boxes that name each element and its value](docs/images/layout.webp) | ![The same storm with the finished interface. Every element stands where its grey box stood.](docs/images/art.webp) |

Because meaning and layout are settled, looks can be compared fairly. These three show the same facts, in the same places, with the same keys:

![Three looks of one moment: printed post, flat signal flags, and brass instruments on dark glass](docs/images/looks.webp)

It works for screens the player opens, too. This chart runs in the game:

![A chart of mountain islands in a sea of cloud. On the left, mail tags for three towns with their due times. On the right, a card for Saint Brae: 17 km, 50 minutes, 15 minutes late. A dashed circle shows how far the gas reaches.](docs/images/chart.webp)

## It asks what you want

Say `brainstorm`, and your agent talks with you before it draws: what playing should feel like, how much interface you want to see, and what it could be made of. It brings ideas from your own game's world and shows quick sketches early, because most people know what they want when they see it. What you say ends up on one page, in your words, and every later step starts from it.

## You can draw the art yourself

The art is a layer of its own, so you can replace it with pictures drawn by hand: all of it or one icon, at the start or years later. What the player learns and where it stands stay as they are.

`kit` makes a folder for you or your artist. It shows every canvas with its size, its states, the places where the game writes, and how it looks today:

![A page for one element, the gas gauge. Beside an empty canvas with marked places for words stand the three pictures to draw: the usual one, the full one, and the one in danger.](docs/images/kit.webp)

Save the pictures under the names it gives, and they appear in the mockup. Nobody writes code for it. What isn't drawn yet stays grey. The tool finds what usually goes wrong, such as a missing state, a picture too small for the largest screen, or a white ground that should be transparent. Then your pictures pass the same checks as any other look.

## It works on a game it has never seen

For a test, an agent that knew nothing but these guides got a small C# game about firing a pottery kiln. The game had its own window, no engine, and debug text for an interface. These are its three looks for one moment:

![Three looks for a kiln at night: chalk writing on sooty bricks, blue painting on white tiles that break when a pot cracks, and brush strokes of white clay that tilt as the heat climbs](docs/images/kiln.webp)

It then built the first one into the game. The checks went through 17 moments at three window sizes and found nothing that differed from what was approved.

## It checks the running game

You describe a few moments once, such as "the ship is torn and no sacks are left". Every mockup draws them, and your game stages them through its own rules. Then the tool compares what was on screen with what you approved:

```
$ snowproof.py shoot hud --url http://localhost:8000/game/index.html --check

hud game: 10 moments at 1920x1080: 1 break with the agreed layers
  semantics: throw-line is on screen, but must not be at this moment   (mooring.moored 1920x1080)
```

Someone had changed a rule, and the game still offered to throw the line after the ship was moored. The tool also finds missing and wrong values, blocked actions without a reason, overlaps, cut text, things that jump, and places where the game differs from the mockup you approved. `measure` finds text that can't be read. That is where the name comes from: white text that looks fine on grass can vanish on snow.

It compares what happened, too. If holding a blocked key moors the ship anyway, the screen can still look right, so a moment can say which events the game must report, or that there must be none.

### No words to fill the space

Agents like to write. They explain the button beside the button, greet the player, and invent a "SYS 04 // ONLINE" because a corner looked empty. Snowproof asks of each text what the player would miss without it, and keeps what they need: keys, reasons, prices, and your game's own voice. Then it points out what a look or the game says without your yes:

```
  worth a look: words that nobody agreed to: 'Fly safe, captain!' (post), 'All systems normal' (speed). Does the player need each of them? See reference/words.md
```

### With a gamepad, in German, or larger

Name the other ways people play your game, and every moment is drawn and checked once more for each:

```
$ snowproof.py shoot hud --mock airmail --with gamepad,german,large --check
```

![The same strip of tickets and two prompts three times: with gamepad buttons Y and X, in German, and everything a fifth larger](docs/images/settings.webp)

When we first did this with Fairweather, it found a German prompt that ran out of its region, and a town whose name disappeared behind a button at the larger size. Both are fixed.

### After a change

It names what needs another look, and nothing else:

```
$ snowproof.py impact

1. hud.patch  semantics: look again, its source changed: game/ship.js:offers
      then layout hands, art patch, moments torn.torn, torn.patching, torn.no-sacks
2. hud.drop-ballast  semantics: look again, its source changed: game/ship.js:offers
      then layout hands, art drop-ballast, moments torn.torn, torn.patching, torn.no-sacks
3. hud.throw-line  semantics: look again, its source changed: game/ship.js:offers
      then layout mooring, art throw-line, moments mooring.too-fast, mooring.slow-enough, mooring.throwing
```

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

Start a new session afterwards. The tool needs Python 3.10 or newer with three packages, and an installed Chrome, Edge or Chromium for mockups:

```sh
pip install pyyaml pillow numpy
```

## Use

Say what you want in your own words:

- "Set up Snowproof in this game, then plan the HUD with me."
- "I don't know what I want for the inventory. Brainstorm with me."
- "Show me four looks for the inventory. Change nothing it says."
- "I want to draw the HUD myself. What do I need?"
- "Make the HUD work on ultrawide. Leave the art alone."
- "Review the HUD. Can you read everything at night and on snow?"

Your agent picks the skill up by itself. To call it by name, type `/snowproof:snowproof` in Claude Code or `$snowproof:snowproof` in Codex. If you copied the folder instead, it is `/snowproof` or `$snowproof`. One of these words behind it goes straight to a job, and nothing behind it tells you where your game stands:

| Word | What you get |
|---|---|
| `start` | The project set up, and two pages about your game |
| `brainstorm` | A talk with sketches, and one page with what you want |
| `meaning hud` | What the HUD tells the player and lets them do |
| `layout hud` | Where everything stands, on every screen |
| `look hud` | Several looks to choose from |
| `picture hud` | Icons, illustrations and scenes that look made by one hand |
| `handmade hud` | A kit for drawing it by hand, and your drawings in the game |
| `build hud` | The approved design in your game |
| `change hud` | One change, and proof that nothing else moved |
| `review hud` | What can't be read or doesn't work, with pictures |

These make what is there better in one way, and change nothing else:

| Word | When |
|---|---|
| `bolder hud` | It's bland |
| `quieter hud` | It's too loud |
| `distill hud` | There is too much of it |
| `clarify hud` | Nobody understands the prompts, or they talk too much |
| `colorize hud` | The colours mean nothing |
| `typeset hud` | The text is hard to read |
| `animate hud` | It feels dead, or you miss what changes |
| `adapt hud` | It has to work on another screen, with a gamepad or in another language |
| `harden hud` | Names get long, bags get full, and everything happens at once |
| `onboard hud` | New players are lost |
| `polish hud` | It's nearly finished |

You choose by looking. The agent makes a page where all variants show the same moment side by side, and it records a layer as approved only with your own words.

## What it keeps in your project

Plain files that you can read, edit and put in git:

```
GAME.md                  the game in two pages: who plays, where, the rules you set
ui/
  hud/
    semantics.yaml       layer 1
    layout.yaml          layer 2
    art.md               layer 3
    scenarios/           the moments to draw and test
  shared/                what you want, design system, tokens, components
.snowproof/
  approvals.yaml         what you agreed to, and when
  approved/              every approved version, so you can go back
  mocks/                 mockups and layout variants
```

Your game's code stays the only place for its rules. The design files point to it, and the tool notices when that code changes.

## Engines

| Engine | Suggests what to show from your code | Tokens as code | Pictures of the running game |
|---|---|---|---|
| Unity | Yes | C# | Adapter for UI Toolkit, uGUI and TextMeshPro. Compiled, not yet run |
| Unreal | Yes | C++ | Adapter for UMG and Slate. Tried with 5.6 and 5.8 |
| Godot | Yes | GDScript | Adapter for Control nodes |
| Browser games | Yes | CSS | Built in |
| Bevy, LÖVE, GameMaker, MonoGame | Yes | Rust, Lua, C# | [Your game saves four files for each moment](skills/snowproof/reference/engines.md) |
| Your own | Add a few patterns | | The same four files |

## What it can't tell you

Pictures show whether text can be read, not whether a player understands it or notices it in time. For that, someone has to play. The limits for contrast and size come from the Xbox Accessibility Guidelines for [text](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101) and [contrast](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102) on a PC. They show you where to look first.

## Help

Found a wrong result, or missing your engine? See [CONTRIBUTING.md](CONTRIBUTING.md). Snowproof is free under the [MIT licence](LICENSE). The typefaces in the example have their own licences, beside each font.
