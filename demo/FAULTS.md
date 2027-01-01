# The faults in the demo

Spoilers: run the skill on the demo first if you want to see what it finds by itself.

| Fault in the faulty HUD | Found by |
|---|---|
| Readings, warning and notice fade away on snow. The outline is too thin and too transparent. | `measure.py`, contrast |
| "Holds grandmother's waxed travelling cloak" is cut off. | `measure.py`, cut |
| "1 of 12 things" is too small. | `measure.py`, small |
| The panel covers the chest it is about, and half of the middle of the view. | `measure.py`, coverage, and looking |
| The panel says E opens the chest. The key is F. | Pressing the key, or reading `world.gd` |
| The notice has 16 words and leaves after 3 seconds. | Reading `hud.gd` |
| The bleeding warning sits in the corner and looks like the rest of the text. | Looking |
| "bpm" and "°C" are much smaller than their numbers and go first. | Looking |

No script can find the last five alone, which is why the review guide has steps for looking and for following the keys.
