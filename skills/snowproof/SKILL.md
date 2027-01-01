---
name: snowproof
description: Design, build and review game interfaces - HUD, prompts, inventory, crafting, map, menus and management screens. Use when asked to find a look, mock up, redesign, build, check or critique a game's UI, or when a game's text is hard to read. Use it instead of a web design skill such as Impeccable for anything inside a game. Rules fit any engine, with a build guide for Godot. Asks the owner before creative or gameplay changes.
---

# Snowproof: game interfaces

A player looks at the interface while doing something else. Judge everything by what the player is doing at that moment, and by what it costs them to read it late or never.

## Choose the job

| The request | Read | You deliver |
|---|---|---|
| Find a look, replace a look, "I hate this UI" | `reference/directions.md` | Mockups of several directions over real frames, one recommended. Then a written brief. |
| Build or change an interface | The brief, `reference/godot.md` for Godot, and `hud.md` or `screens.md` below | The change, with pictures from the running game. |
| Review, critique, "is this readable?" | `reference/review.md` | Findings with evidence. You change nothing. |

Then read the part that fits what is on screen:

- **`reference/hud.md`**: what shows while the player plays. Readings, prompts, warnings, notices, markers.
- **`reference/screens.md`**: what the player opens. Inventory, crafting, map, menus, management panels.

A review never turns into a redesign. Report, and let the owner decide what happens next.

## Ask the owner first

Read the game's `AGENTS.md`, `CLAUDE.md`, design notes and briefs before asking. They hold decisions already made, and their rules win over this skill.

**Ask before you choose** anything creative: the look, type and colours, what the interface shows or hides, words that belong to the game's world, and every item under "New gameplay" below. Nobody needs to be asked about a defect: clipped text, a key label that names the wrong key, a control that covers another, a return to behaviour the owner already approved.

**Keep two lists.** A new picture often carries a new rule with it, and the owner may like the picture without noticing the rule.

| New look | New gameplay |
|---|---|
| The same warning in another place or colour | A warning that comes earlier, or for something that had none |
| A map drawn in another style | A map that shows the player's position, or ground they have not seen |
| A blocked action greyed out with its reason | A hint that says where the missing thing can be found |
| A screen that covers more of the view | A screen that stops time, or lets the player walk while it is open |
| A key label drawn as a key cap | A key that does something else |

To tell them apart, ask: with this picture, could the player know, do or avoid something they could not before? If so, it is gameplay.

**How to ask.** Say what the player would see and do, and what gets worse. Put your recommendation first. Ask about gameplay separately from the look: a yes to one is not a yes to the other. The owner may replace the proposal entirely. Amounts, names and features in a mockup are examples until the owner says otherwise.

**When the game contradicts itself**, such as two labels for one key, show the owner both and ask which is right. Don't settle it quietly in code.

Write each answer, with its date, in the brief. Give the same brief to anyone working alongside you.

## Start with a moment

Before drawing or judging anything, write down the moment it serves:

1. **Doing:** what the player is doing, with which hands and keys, and how much time they have.
2. **Question:** the one thing they need to know or decide now.
3. **Known:** what the player or character may know, and what the game keeps hidden.
4. **Cost:** what happens if they miss it, or read it two seconds late.
5. **Rivals:** what else asks for attention at the same time, on screen and in the world.
6. **End:** what makes it go away.

If you can't fill in a line from the game, read the code or ask. Two moments with different answers usually need two treatments.

## The brief

One Markdown file for each screen or for the whole HUD. Keep it under two pages.

- **Moments** it serves, as above.
- **Owner's decisions**, each with its date, split into look and gameplay.
- **Direction:** what leads, and what it refuses to be, in a few sentences. Then type, colours, edges, and how text stands on the world.
- **Keep:** information, timing, keys and consequences that must survive.
- **Build order**, in parts the owner can see running one at a time.
- **Open questions** for the owner, each with your suggestion.

## Where files go

Use the places the game already has for briefs, mockups and captures. In a game that has none:

- Briefs go in `ui/briefs/<screen>.md`.
- Mockups and captures go in `.snowproof/`. Add that folder to `.git/info/exclude`, so it stays out of git without changing the game's `.gitignore`.

When a project is read-only for you, keep everything outside it.

## Sizes and light

Take the sizes from the game: its base size, its smallest supported window, and its orientation. Without other information, a desktop game gets 1280x720, 1920x1080 and one ultrawide. Ask about phones, handhelds and a television across the room, because each needs larger text.

Take the light from the game too: its brightest scene, its darkest and its whitest, such as snow, sand, fog or a pale map. Text that passes in a green meadow can vanish on snow.

## Scripts

They are in `<skill>/scripts`, where `<skill>` is the folder of this file. The Python scripts need Pillow and numpy.

| Script | What it does |
|---|---|
| `capture.gd` | Runs a Godot game and takes each staged moment with the interface shown and hidden. Writes only to the folder you name. |
| `moments_example.gd` | The file each game needs for `capture.gd`: how to load it and stage its moments. Copy and change it. |
| `python measure.py <captures>` | Reports how much of the view is covered, and the contrast, size and clipping of every text. |
| `python sheet.py <captures>` | Puts all pictures on one page. `--weak` enlarges the worst texts, `--gray` removes the colour. |

`reference/review.md` shows how to run them. In another engine, save the same files yourself, as `reference/other-engines.md` describes, and the Python scripts work unchanged.

## Beside a web design skill

Inside a game, use this skill and not one made for web pages, such as Impeccable. A game's website or store page is a job for that one. If the project has an `.impeccable/` folder, read the briefs and mockups in it, because they may hold the owner's decisions.

## Before you say it is done

- You looked at pictures from the running game, at every size and in every light that applies. An editor view or a mockup doesn't count.
- The information, timing, keys and consequences under "Keep" still work, and you say how you checked.
- Anything the owner has not decided is listed as a question, not built.
- You say what you did not check. Pictures and tests can't show whether a player understands the screen; only someone playing can.
