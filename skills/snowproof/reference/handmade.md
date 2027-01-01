# Handmade: pictures that a person draws

The result: a look made of finished pictures, drawn by the owner or an artist, that passes the same checks as any other. They need no code for it, and you need no drawing.

This works because the layers are separate. What the player learns and where it stands stay approved. Only the pictures change, and the tool proves that nothing else did.

It fits at any time: for a first look, for one element of a look drawn in code, or years later, to replace placeholders in a finished game.

## 1. Settle what the hand does

The layout has to exist, because a picture needs to know its size. It should be approved: a region that grows later means drawing again.

Ask the owner, if `direction.md` doesn't say:

- Who draws, with what, and how many pictures can they make? Count them with `kit`, and say the number before they agree.
- Everything, or only what profits from a hand? Illustrations, emblems and frames do. Plain bars rarely do.
- Who owns the drawings, and may the game use them? It goes into `pictures.md` (`picture.md`, step 8).

If a look exists already, set the scope first: `scope "HUD drawn by hand" --may hud:art --may shared:art --files "game/art/hud/*"`.

## 2. Make the kit

```
python <skill>/scripts/snowproof.py shoot hud --mock grey
python <skill>/scripts/snowproof.py kit hud --pictures game/art/hud
```

`--pictures` is the folder in the game where the finished files will live. `--scale 2` is how much larger they are than on a screen of the base size. Take 3 for games that run in 4K with a larger interface. `--look ink` gives the look another name than `handmade`, and `--from airmail` takes sizes and examples from another look than the approved one.

It writes two things:

- **The sheet,** `.snowproof/mocks/hud/handmade.yaml`. It says how large each picture is and where the game writes on it. It is a first guess: correct it, then run `kit hud` again.
- **The kit,** `.snowproof/kit/hud/handmade/`. Send this folder to whoever draws. `kit.html` shows each canvas with its size, its states, the longest text in any language, how it looks now, and the moments it appears in. Beside it lie empty templates and every moment with and without the interface, to paint over. If there is a `direction.md`, it is on the page.

Finished pictures go to the folder in the game, not into the kit. `kit` stops when it finds somebody's work in there.

Go through the sheet with the owner or the artist before the drawing starts. Moving a place for words costs nothing now, and a new drawing later.

## The sheet

```yaml
pictures: game/art/hud            # the folder, from the game's root
scale: 2                          # the files are twice as large as `size`
elements:
  gas:
    size: [330, 132]              # in the layout's units
    fill: {from: left, of: 100, between: [166, 310]}
    words:
      label: {text: Gas, at: [20, 14, 130, 26], type: "{type.label}"}
      1: {at: [20, 38, 140, 54], type: "{type.figure}", colour: {normal: "{ink}", danger: "{paper}"}}
      2: {at: [20, 92, 140, 28], type: "{type.hand}"}
  wind:
    size: [308, 132]
    turn: {about: [256, 66], of: 360, value: from}
  throw-line:
    size: [297, 92]
    picture: order                # shared with two other prompts
    slice: [20, 20, 20, 90]       # top, right, bottom, left
    words:
      key: {at: [13, 13, 66, 66], align: centre}
      1: {at: [96, 12, 185, 40]}
      reason: {at: [96, 50, 185, 30]}
```

| Field | What it does |
|---|---|
| `words` | Where the game writes, as x, y, width and height on the picture. `1`, `2` and so on are what the moment says, in its order. `key` is the key. `reason` is why an action is refused, and otherwise its gesture. Any other name needs its own `text`. A `colour` can differ by state |
| `slice` | The edges that keep their shape. The middle stretches when the words need more room, as in any engine. For prompts and everything with a name in it |
| `fill` | `gas.full.png` lies over the empty picture and shows as far as the value goes. `between` is where nothing and everything lie, counted along that side |
| `turn` | `wind.needle.png` turns around a point. `between: [-120, 120]` are the degrees at nothing and at everything, and 0 is the needle as drawn |
| `value` | Inside `fill` and `turn`: which field of the scenario counts, if it isn't `value` |

**The file names are the states.** `gas.png` is the usual one, `gas.danger.png` the one in danger. PNG, WebP and SVG work. All files of one element have the same canvas, so nothing jumps when the state changes.

Fonts come from `handmade.css` beside the sheet, with one `@font-face` for each. Colours and type come from the tokens. When the artist brings their own colours, take them from the finished pictures into `tokens.yaml`, not the other way round.

If something moves in a way the sheet can't say, such as a pointer along a scale, write that one element as a function in `handmade.html` and use the artist's pictures in it (`art.md`, step 4). Take out the first line, or the tool writes the page anew. What the sheet lists always comes from the sheet.

**To replace single drawings in a look made by code,** put the sheet beside its page under the same name: `airmail.yaml` beside `airmail.html`. What it lists comes from the pictures, all else stays as it was.

## 3. One picture first

Ask for one finished picture before the others, best the one with the most states. Put it into the folder and look:

```
python <skill>/scripts/snowproof.py shoot hud --mock handmade --check
python <skill>/scripts/snowproof.py measure hud handmade
```

Elements without a picture stay grey, so a half-finished look can be tested at any time. Opened in a browser, `.snowproof/mocks/hud/handmade.html` shows a newly saved picture after a reload. Tell the artist: it is the quickest way to see their work in the game.

Then write the hand down (`picture.md`, step 3): line, colours, shadow, light. For a person's drawing you describe what they do, and don't prescribe it.

## 4. Take the pictures in

`check` and `kit hud` say what is missing, and what usually goes wrong: a name that is spelled differently, a canvas with another shape, a picture too small for the largest screen, white corners instead of transparent ones, a state without a drawing of its own.

Then look yourself, at every size and light:

- Do the words stand on calm ground, and do they fit in the longest language? If not, move the place in the sheet first. Ask for a new drawing only when there is no place.
- Is every state told apart without colour? `sheet hud handmade --gray` shows it.
- Do all pictures come from one hand, with one light and one weight of line?

**Never repaint someone's drawing.** No retouching, no redrawing, no generated fillers for what is missing, and no `press` unless they agree. Say what the player can't read, show the picture from the moment, and ask for the change. Cutting, renaming and resaving are yours to do.

`board` shows the handmade look beside the others. The owner approves it like any look: name `.snowproof/mocks/hud/handmade.html` as `mock` in `art.md`, describe the elements, then `approve`. The tool keeps every approved version of a picture, and from then on a new drawing shows up as a change of its element. Finished parts can be approved first with `--only gas,wind`.

## 5. Into the game

The files are already where the game keeps them. Build the elements with the numbers of the sheet: size, places for words, edges that don't stretch. `engines.md` says how each engine names these. Then `shoot hud --game --check` and `sheet hud game --beside handmade`.

**When the artist works in the engine itself,** with its own editor, they need no sheet and no kit. Give them the grey pictures and the table of states. The game's own pictures are checked against layers 1 and 2 as always.
