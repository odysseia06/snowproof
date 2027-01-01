# Fairweather

An invented game, made to show what [Snowproof](../../README.md) does. You carry the mail between mountain towns in a small airship, above clouds that never open.

| Folder | Holds |
|---|---|
| `GAME.md` | What an agent has to know about the game |
| `ui/` | The three layers of the HUD and the chart, their scenarios, and the shared design system |
| `.snowproof/` | Who approved what, every approved version, and the mockups |
| `game/` | A small playable version: the rules, and the interface built from the design |
| `frames/` | Three views of the world. `scene/fairweather.py` renders them in Blender |
| `fonts/` | Six free typefaces, each with its licence |

## Play it

```sh
cd examples/fairweather
python -m http.server 8000
```

Open http://localhost:8000/game/. The keys 1, 2 and 3 choose a calm morning, a landing and a storm.

| Key | Does |
|---|---|
| W, S | Faster, slower. Throwing the line works below 3 m/s |
| E | Throw the line, when the ship is near a mast. On the chart: set course |
| F, Q | Patch the tear, drop a sack, when the ship needs it |
| M | Open the chart. A and D choose a town, Esc closes it |

Add `?language=german` or `?size=1.2` to the address for German or a larger interface.

## Check it

In a second terminal, in the same folder:

```sh
python ../../skills/snowproof/scripts/snowproof.py status
python ../../skills/snowproof/scripts/snowproof.py shoot hud --mock airmail --mock signal --mock barometer --check
python ../../skills/snowproof/scripts/snowproof.py shoot hud --url http://localhost:8000/game/index.html --check
python ../../skills/snowproof/scripts/snowproof.py shoot hud --url http://localhost:8000/game/index.html --with german,large --check
python ../../skills/snowproof/scripts/snowproof.py measure
python ../../skills/snowproof/scripts/snowproof.py board
```

To see a check fail, let the offer stay after the ship is moored: in `game/ship.js`, remove `&& !this.moored` in `offers()`, and run the third command again.

The game has no gamepad yet, so only the mockups show those buttons: `shoot hud --mock airmail --with gamepad`.

The approvals in this folder were written for the example. In your game they hold your own words.
