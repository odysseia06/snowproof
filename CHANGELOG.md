# Changelog

## 0.6.1

- `capture` can hold one command for each system, under `windows`, `macos` and `linux`, so a team can check the same game on all of them. One command for all still works.
- The Godot adapter has run on macOS, with Godot 4.8.

## 0.6.0

- A guide for the words on screen. Agents write more than a player needs, so each text has to say what the player would miss without it. Keys, reasons, prices, states and the game's own voice stay. The idea comes from [yap-free](https://github.com/odysseia06/yap-free).
- `check` points out words that neither layer 1 nor the approved look has, in every look and in the running game, and what a mockup writes around its elements. Approving a look keeps its words.
- `clarify` also takes out what nobody needs.

## 0.5.0

- `brainstorm`: the agent talks with you in rounds, brings ideas from your game's world, shows sketches early, and writes what you want on one page, `direction.md`. The other steps start from it, and ask one round when it doesn't answer.
- Words that refine one thing and leave the rest alone: `bolder`, `quieter`, `distill`, `clarify`, `colorize`, `typeset`, `animate`, `adapt`, `harden`, `onboard` and `polish`. Each says which layer it may touch.
- `handmade`: replace the art with pictures drawn by hand, all of it or one element. A sheet says which picture belongs where and where the game writes on it. The mockup draws it with states, stretching edges, gauges and needles, and nobody writes code.
- `kit` makes the folder for whoever draws: canvases, states, places for words with their longest text, and every moment to paint over.
- `check` finds missing pictures and states, wrong names, squeezed or soft pictures, and grounds that should be transparent.
- Approvals keep every version of a picture. A new drawing makes only its own element worth another look.
- Called with nothing, the skill suggests the words that would help most now.

## 0.4.0

- Words for each job: `start`, `meaning`, `layout`, `look`, `picture`, `build`, `change` and `review`. Called with nothing, the skill says where the game stands.
- A guide for icons, illustrations and scenes: what a picture has to say, where to get it, how to keep all of them in one hand, and how to note where each came from.
- `press` prints a render, a drawing, an old print or a generated scene in the approved ink and colours.

## 0.3.1

- A link to the code now finds the definition even when a call stands alone on an earlier line, as in GDScript, Python and Lua. Before, a change to such a function could go unnoticed.
- Grey mockups use the same text size on screen whatever base a layout has.

## 0.3.0

- Settings: every moment can also be drawn and checked with gamepad labels, a larger interface, another language, or longer words (`shoot hud --with german,large`).
- Events: a moment can say what the game must do, or that it must do nothing (`happens`). The adapters for Unity, Unreal and Godot and the browser games can report it.
- `check` finds words on a map or another ground that disappear behind what stands on it.
- Pictures no longer keep a wrong typeface when a local server turns away a font: the moment is drawn again.
- Fairweather speaks German, has a larger interface, and its moments go through the game's own rules.

## 0.2.0

Rebuilt. Snowproof now works with any engine and keeps a project's interface decisions in the game's own repository.

- Three layers, approved one by one: what the player learns and does, where it stands, how it looks.
- A project system: `GAME.md`, `ui/` with readable files for each surface, and `.snowproof/` with approvals, kept versions and mockups.
- One tool, `snowproof.py`, that sets up a project, suggests what the code could show, limits a change to an agreed scope, shows what differs, lists what a change affects, and restores approved versions.
- Scenarios: the same repeatable moments for every mockup and for the running game, checked for missing, wrong, leftover, overlapping and misplaced elements.
- The running game is also compared with the approved mockup, and pictures older than the design no longer count.
- A review page where the owner compares layers and looks side by side.
- Adapters for Unity, Unreal, Godot and browser games, and a file format for every other engine.
- A new example, Fairweather: a HUD in three looks, a chart screen, and a small game that runs them.
- Removed: the Godot demo and the separate scripts `capture.gd`, `measure.py` and `sheet.py`. The last two are now commands of `snowproof.py`.

## 0.1.0

The first version: one skill with guides for finding a look, building and reviewing, and scripts that capture and measure an interface.
