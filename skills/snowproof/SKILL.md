---
name: snowproof
description: Design, build, change and review game interfaces in any engine - HUD, prompts, inventory, crafting, map, menus, management screens. Use when asked to plan, find a look for, mock up, redesign, build, test or critique a game's UI, or when game text is hard to read. Use it instead of a web design skill for anything inside a game, its icons and illustrations included. Keeps what the player learns, where it stands and how it looks as three layers the owner approves one by one.
argument-hint: "[start | meaning | layout | look | picture | build | change | review] [surface]"
---

# Snowproof: game interfaces

A player looks at the interface while doing something else. Judge everything by what the player is doing at that moment, and by what it costs them to read it late or never.

## Three layers

Every surface, such as the HUD, the bag or the map, is decided in three layers. The owner approves them in this order.

| Layer | File | What the owner says yes to |
|---|---|---|
| 1. Meaning | `semantics.yaml`, `scenarios/` | What the player may learn and do in each situation, and what stays hidden |
| 2. Layout | `layout.yaml` | Where the player finds each thing, on every screen size |
| 3. Art | `art.md` | How the same things look |

This is what it buys: five art directions that all tell the player the same, at the same time, with the same keys. And when a rule of the game changes, a list of exactly what needs another look.

A later layer never changes an earlier one on its own. If the approved warning doesn't fit the art, show the owner the conflict. They can move it, shorten it, or choose another treatment.

## Start every session with `status`

```
python <skill>/scripts/snowproof.py status
```

`<skill>` is the folder of this file. Run it anywhere inside the game. It says what is approved, what changed since, which questions are open, and what comes next. It needs Python 3.10 with `pyyaml`, `pillow` and `numpy`, and for mockups an installed Chrome, Edge or Chromium. If something is missing, ask before you install it.

## Commands

The owner can call this skill with one of these words, often with a surface behind it: `look inventory`, `review hud`. Most just say what they want. Both lead to the same row.

| Word | The request | Do | Read |
|---|---|---|---|
| `start` | First time in this game | `init`, then write `GAME.md` with the owner | `reference/start.md` |
| `meaning` | What should this screen tell the player? | Layer 1 | `reference/meaning.md` |
| `layout` | Where does everything go? Support another screen shape | Layer 2 | `reference/layout.md` |
| `look` | Find a look, replace a look, "I hate this UI" | Layer 3. Layers 1 and 2 first if they don't exist | `reference/art.md` |
| `picture` | Icons, illustrations, scenes, "it looks like AI" | Pictures that share one hand. The look comes first if there is none | `reference/picture.md` |
| `build` | Build it in the game | Engine notes and the approved layers | `reference/engines.md` |
| `change` | Change something | "Changing something", below | the guide of that layer |
| `review` | Review, critique, "is this readable?" | Findings with evidence. You change nothing | `reference/review.md` |

A word never skips a layer. If the owner asks for `look` and nothing says what the screen tells the player, say so and start there.

Called with nothing: run `status`, say in two sentences where the game stands and what you would do next, list the words with what each is for, and wait.

With layers 1 and 2, also read what fits the surface: `reference/hud.md` for what shows during play, `reference/screens.md` for what the player opens.

Not every job needs all of this. Clipped text, a wrong key label or one weak colour is a defect: fix it, check it in the running game, done. Use the layers for a surface that is new, that gets a new look, or that keeps changing.

## The owner decides

Read the game's own notes before asking: `GAME.md`, `AGENTS.md`, `CLAUDE.md`, design documents, and the briefs in `.impeccable/` if there are any. They hold decisions already made, and their rules win over this skill.

**Approve only with the owner's words.** `approve` wants `--said "..."`: what the owner wrote, about that layer, after seeing it. Silence, "continue" or your own judgement is not a yes. Never write `approvals.yaml` by hand.

**Ask about gameplay apart from the look.** A new picture often carries a new rule, and the owner may like the picture without noticing it.

| New look | New gameplay |
|---|---|
| The same warning in another place or colour | A warning that comes earlier, or for something that had none |
| A map drawn in another style | A map that shows the player's position, or ground they have not seen |
| A blocked action greyed out with its reason | A hint that says where the missing thing can be found |
| A screen that covers more of the view | A screen that stops time, or lets the player walk while it is open |

The test: could the player now know, do or avoid something they could not before? Then it belongs to layer 1, and it needs its own yes.

**How to ask.** Say what the player would see and do, and what gets worse. Put your recommendation first. Three questions at most in one message, each with its own answer, and gameplay never hidden inside a question about the look. The owner may replace the proposal entirely. What they haven't settled goes under `open:` in layer 1, never quietly into the design.

**When the game contradicts itself**, such as two labels for one key, show both and ask which is right.

## Changing something

1. **`impact`** lists what already needs another look. `impact hud.gas`, or the name of a token, shows everything that hangs on it: source, region, component, moments.
2. **`scope "calmer warnings" --may hud:art`** sets down what this change may touch. Name a layer, one element (`hud.gas:layout`), `shared:art`, or game files with `--files`. Take it from what the owner asked for, no wider.
3. Make the change.
4. **`shoot`, `check`, `measure`** as below, then look at the pictures yourself.
5. **`scope`** compares everything with the promise. Put back what lies outside, or ask the owner to widen it.
6. **`diff`** shows what differs from the approved version. Show the owner that and the pictures, and ask.
7. After a yes: `approve`, then `scope --end`.

Unrelated edits by others stay as they are. When the owner changes their mind about something approved, `reopen` it with the reason. `restore` puts an approved version back.

## Pictures and checks

A scenario is a list of repeatable moments. The same moments are drawn by every mockup and staged by the real game, so the same checks judge both.

| Command | What it answers |
|---|---|
| `shoot hud --mock grey` | What does the layout look like with no art at all? |
| `shoot hud --mock a --mock b --check` | Do these looks still show what was agreed, where it was agreed? |
| `shoot hud --game --check` | Does the real game? A prompt that stays after its action is done fails here, and what stands apart from the approved mockup is pointed out. |
| `shoot hud --mock a --with german,large` | Does it still hold in another language, larger, or on a gamepad? They are named under `settings` in the config |
| `measure` | Can it be read? Contrast right behind the letters, size, clipping, share of the view covered |
| `sheet hud a --weak` | The worst texts, enlarged |
| `sheet hud game --beside a` | Is the game drawn as finely as the mockup? Each element of both, enlarged |
| `board` | One page where the owner compares layers and looks in the same moment |
| `press scene.png --out ui/art/scene.png` | No question: it prints a render or a drawing in the approved ink and colours. See `reference/picture.md` |

Take the sizes from the game: base size, smallest window, orientation. Take the light from the game too: its brightest scene, its darkest and its whitest. Text that passes in a green meadow can vanish on snow.

## Where things live

```
GAME.md                     the game in two pages: who plays, where, the rules the owner set
ui/<surface>/               semantics.yaml, layout.yaml, art.md, scenarios/*.yaml
ui/shared/                  design-system.md, tokens.yaml, components.yaml, pictures.md
.snowproof/config.yaml      engine, sizes, key labels, the capture command
.snowproof/approvals.yaml   who agreed to what, in their words
.snowproof/approved/        every approved version
.snowproof/mocks/           mockups and layout variants
```

All of it belongs in the game's git. Only pictures and temporary files are ignored. Keep one copy of each rule: if the game's code already decides something, point to it with `source`, don't describe it again. When a project is read-only for you, keep everything outside it.

## Beside a web design skill

Inside a game, use this skill and not one made for web pages, such as Impeccable. A game's website or store page is a job for that one. The two can share a repository.

## Before you say it is done

- You looked at pictures from the running game, at every size, in every light and with every setting that applies. A mockup or an editor view doesn't count.
- `check` and `measure` are clean, or you say what isn't and why.
- Nothing outside the scope changed.
- What the owner has not decided is listed as a question, not built.
- You say what you did not check. Pictures can't show whether a player understands the screen or notices it in time. Only someone playing can.
