# In the engine

The design files know nothing about an engine. The game does the drawing, in its own way, and the tool judges the result. This page has two parts: how a game shows its moments to the tool, and what each engine needs from you when you build.

## Building from the layers

1. Write the approved tokens as code: `tokens --as css|csharp|unity|unreal|godot|rust|lua --out <file>`. Run it again after a change. Nobody types a colour by hand.
2. Build the layout with the engine's own anchors and containers, at the base size and with the scaling the layout names. The mockup's HTML is a picture. In a browser game you may keep its drawing code.
3. Keep three things apart: reading the game's state, deciding what is offered, drawing. The game's rules decide, and decide again at the moment of the press. Then a new look can't change what the interface says.
4. Put the lasting ids from layer 1 in the code, for example as names of widgets, so a person can search for `throw-line` and find all of it.
5. Change scenes, prefabs and assets in the engine's own format, and only the ones this work is about. Look at the diff. If someone edited by hand since, keep their work.

## Showing the moments

`shoot <surface> --game` writes a plan and runs the command under `capture` in `.snowproof/config.yaml`. That command stages each moment, and saves four files for each size:

```
<out>/1920x1080/torn.patched.on.png     with the interface
<out>/1920x1080/torn.patched.off.png    the same frame without it
<out>/1920x1080/torn.patched.off2.png   optional: without it again, which shows how much the world moves by itself
<out>/1920x1080/torn.patched.json       what was on screen
```

```json
{"moment": "torn.patched", "size": [1920, 1080],
 "world": {"mast": [0.61, 0.42]},
 "elements": [{"id": "hud.gas", "box": [960, 890, 320, 150], "state": "danger", "key": "", "says": "Gas 54 % steady"}],
 "texts": [{"element": "hud.gas", "text": "54 %", "box": [984, 930, 96, 40], "height": 38, "color": [22, 38, 74, 255], "alpha": 1, "cut": false, "outside": false}]}
```

Boxes are x, y, width and height in picture pixels from the top left. `height` belongs to the font and size, not to the word: from the top of a b to the bottom of a g. Add `"turned": true` to a text that stands at an angle. `world` gives points as parts of the screen, for regions that stand beside something. Text the game draws itself has no widget to ask: put its words in `says`, and its colour in `"inks": [[22, 38, 74]]`.

The plan has `out`, `sizes` and `moments`, each with `name`, `state` and `shows` from the scenario. Stage from `state`, through the game's real rules. `state` holds everything set so far. If your scenarios press keys or let time pass instead of setting values, play `steps`: the steps that lead to this moment, one by one. Don't show what `shows` says: then the check would compare the design with itself.

Two optional parts:

- **Events.** If scenarios say what `happens`, add `"events": ["moored"]` to the JSON: what the game's rules did because of the last step, in order. Take it from the rules, not from the plan. The adapters have a hook for it, and a browser game gives `window.snowproof.events()`.
- **Settings.** With `shoot hud --game --with german` each moment also has `with`, such as `{"name": "german", "words": "lang/de.json"}` or `{"name": "large", "scale": 1.25}`. Switch the game's own setting before you stage. Things already drawn must change too: a cache that forgets the language shows up here.

In the command, `{plan}`, `{out}`, `{root}` and `{skill}` are filled in. Each adapter's first lines show the whole command.

If people work on the game on more than one system, give each its own command, because the engine's program has another name there:

```yaml
capture:
  windows: godot.exe --path "{root}" --script "{skill}/adapters/godot/capture.gd" -- --plan "{plan}" --stage tools/stage.gd
  macos: godot --path "{root}" --script "{skill}/adapters/godot/capture.gd" -- --plan "{plan}" --stage tools/stage.gd
```

### Ready-made adapters

They do everything but the staging. Copy the example beside each one and replace its parts: load the game, put it into a moment, and say which widget is which element.

| Engine | In `<skill>/adapters/` | Reads | Tried with |
|---|---|---|---|
| Browser | built in, below | HTML and SVG | Chrome and Edge |
| Unity | `unity/SnowproofCapture.cs` | UI Toolkit, uGUI, TextMeshPro | compiled against 6000.5, not run yet |
| Unreal | `unreal/SnowproofCapture.cpp` | UMG, Slate text | 5.8 and 5.6 on Windows, started from the editor. Not in a packaged game yet |
| Godot | `godot/capture.gd` | Control nodes | 4.9 development build on Windows, 4.8 on macOS |

Anything else, from Bevy to your own engine, needs about a hundred lines: read the plan, loop over moments and sizes, save the pictures, write the JSON. Fix the seed, use a throwaway save, and stop time while the pictures are taken. End with an error when the window didn't get the size it was asked for. Ask the window itself, after it is open: many toolkits first repeat the size you wished for.

### Hold the game beside the mockup

`check` says when the game stands apart from the approved mockup. Whether letters are as heavy, edges as sharp and spaces as tight, you have to see: `sheet hud game --beside airmail` puts each element of both next to each other, twice as large. On the `board` the game is one more column.

Textures made with the browser's noise (`feTurbulence`) come out the same in any engine if you carry that function over with its numbers and seed.

### In a browser

```
python <skill>/scripts/snowproof.py shoot hud --url http://localhost:8000/ --check
```

Mark each element with `data-ui="hud.gas"`, and its state with `data-state`. Put keys in a `<kbd>`. Then give the page this, in test builds at least:

```js
window.snowproof = {
  async show(name, moment) { /* put the game into moment.state, draw, wait for fonts and pictures */ },
  hide(off) { /* the whole interface */ },
};
```

For a game drawn on a canvas, lay an invisible element with `data-ui` and `data-says` over each part.

## What each engine gets wrong by itself

Look up anything you are unsure of in the documentation of the project's own version.

**Scaling.** The same idea has another name everywhere. Set it to what the layout says under `scale`.

| Engine | `scale: smallest` |
|---|---|
| Unity | UI Toolkit: Panel Settings, Scale With Screen Size, reference resolution = base, match mode Expand. uGUI: Canvas Scaler with the same settings |
| Unreal | Project Settings, User Interface, DPI Scale Rule: Scale to Fit, with the base as Design Screen Size. The default, Shortest Side, is `height` on a landscape screen |
| Godot | Stretch mode `canvas_items`, aspect `expand`, and the base as window size |
| Browser | One scaled root element |
| Bevy, LÖVE, MonoGame, GameMaker | Work out `min(width / base width, height / base height)` once, and use it for everything |

**Safe areas.** Phones and televisions hide their edges. Ask the engine: `Screen.safeArea` in Unity, `SafeZone` in Unreal, `DisplayServer.get_display_safe_area()` in Godot, `env(safe-area-inset-*)` in a browser, `love.window.getSafeArea()` in LÖVE.

**The key on the player's keyboard.** Bind by place, show by label.

| Engine | Label for a binding |
|---|---|
| Unity | `action.GetBindingDisplayString()` of the Input System |
| Unreal | `FKey::GetDisplayName(false)`, and `QueryKeysMappedToAction()` of Enhanced Input for the key that is bound now. On Windows a letter key follows the layout, so WASD moves to other places on a French keyboard |
| Godot | `DisplayServer.keyboard_get_label_from_physical()`. Punctuation comes out as a word, such as Comma: show the character itself when the label is a printable one |
| Browser | `navigator.keyboard.getLayoutMap()`, in Chromium only. Elsewhere remember `event.key` from the first real press |
| LÖVE | `love.keyboard.getKeyFromScancode()` |
| Bevy, winit | The logical key that arrives with each physical one. Remember it |

Words such as Space and Esc need a wider key cap, and mouse buttons and gamepad buttons need their own pictures. Change them the moment the player picks up the other device.

**What a number means.** Font sizes in Unreal are points, and 21 comes out as 28 pixels at 1080p. `FSlateColor(FColor(...))` takes the numbers as linear and shows a paler colour than you typed: use `FLinearColor(FColor(...))`. A switched-off Unreal widget is drawn at 45 % opacity, which often can't be read, so draw the blocked state yourself.

**Text.** Check in the running game, for each:

- A label that is too long: does it wrap, shrink, or cut silently? Most engines cut. An Unreal text block runs on past its box, and its ellipsis works only when Clipping is set too.
- Letters the font doesn't have. Name a fallback font for every language. Turkish needs ı İ ş ğ.
- Capitals made by code go wrong in some languages: `istif` becomes `İSTİF` in Turkish.
- Figures of equal width, so a running number doesn't shake. Use the font's tabular figures, or another font.
- Fonts drawn small and scaled up look soft. Use distance field or vector text, or draw at the final size.

**Finished pictures.** The sheet of a handmade look gives sizes, places for words and the edges that don't stretch. Each engine has its own names for them:

| Engine | Edges that keep their shape | Filled by a value |
|---|---|---|
| Unity | uGUI: borders in the Sprite Editor, Image Type Sliced. UI Toolkit: `-unity-slice-left` and the other three | Image Type Filled, `fillAmount` |
| Unreal | Brush, Draw As Box. Margin is a part of the picture from 0 to 1, not pixels | Progress Bar with the picture as fill |
| Godot | `NinePatchRect`, or `StyleBoxTexture` with `texture_margin_*` | `TextureProgressBar` |
| Browser | `border-image` with `fill` | `clip-path: inset()` |

Edges come out too thick when the files are larger than their place, as with `scale: 2`. Unreal and Godot draw one pixel of the picture as one unit: give the element twice the size and a scale of 0.5, or import stretched pictures at half size. In Unity set the sprite to 200 pixels per unit, or `-unity-slice-scale: 0.5`. (Read in the source of Unreal 5.8 and Godot 4.9 and in Unity 6000.5, not built yet.)

**Focus.** With a gamepad or keyboard something is always focused, or nothing works. Set the first focus when a screen opens, give it back when a window on top closes, and check that focus can't land on something hidden. In Unreal a `UUserWidget` takes no focus until `bIsFocusable` is set, and the focus frame shows only after a key or pad was used.

**Cost.** Redraw what changed. A HUD that rebuilds every frame costs more than it shows. Measure it in the running game, on the weakest machine you support.
