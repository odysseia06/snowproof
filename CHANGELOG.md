# Changelog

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
