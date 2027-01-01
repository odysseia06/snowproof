# Layer 2: where things stand

The result: `ui/<surface>/layout.yaml`, looked at in grey at every size, approved by the owner. Still no colours or fonts.

## The file

```yaml
surface: hud
base: [1920, 1080]      # the size all numbers are meant for
scale: smallest         # how it grows: smallest (fits both ways), height, width or none
safe: 40                # kept free at every edge
centred: "16:9"         # on a wider screen, stay within this shape
clear: [820, 420]       # the middle that stays free, or {size: [..], offset: [..]}
regions:
  danger:
    at: top             # top-left, top, top-right, left, centre, right, bottom-left, bottom, bottom-right
    offset: [0, 140]    # counted from the safe edge, so this starts at 180
    size: [820, 140]    # the most it may take. "fill" for the whole width or height
    flow: row           # row, column, or stack: all in one place, for things that never show together
    align: centre       # start, centre, end or stretch. Left out, it follows `at`
    gap: 16             # a look may close or widen it
    holds: [tear, sinking]
  mooring:
    at: world           # beside something in the game's world
    beside: mast        # a name from the scenario's `world`
    side: right
    size: [400, 180]
    holds: [mast, throw-line]
```

Every element stands in exactly one region. The order in `holds` is the order on screen, and it stays the same when one of them is missing. `align` sets the place across the flow: up and down in a row, left and right in a column. Other fields: `bleeds: true` for something that should touch the screen's edge, `moves: true` for a list that closes up when something leaves, `over: [map]` for a region meant to lie on top of another one.

Make the scale the same as the engine's own, or the numbers will mean something else in the game. `engines.md` says how each engine scales. When something must stay beside a fixed part of the scene, scale as the scene does: a camera that keeps its height needs `height`.

## Deciding where

How much interface the owner wants to see stands in `ui/shared/direction.md`, under "Presence". If it is open, show two layouts that answer it differently instead of asking in words.

- **The question decides the place.** What the player checks while acting stands near where they look. What they check between actions stands at the edge.
- **One place, one kind of message.** Players learn places before they learn words.
- **Things read together stand together.** Gas and ballast answer one question, so they are neighbours.
- **Leave room for the worst case.** Two warnings at once, the longest name, text a third longer in another language, letters a third larger.
- **Nothing jumps.** When one thing leaves, the others stay where they are, unless they stand in a list.
- **The middle belongs to the game.**
- For a screen: what the player came for is first, both in place and in size. Write down where the focus starts and how it moves with a gamepad or keyboard, in `focus:`.

## Look at it in grey

```
python <skill>/scripts/snowproof.py shoot hud --mock grey --check
```

The grey pages show every element as a plain box in its region, in every moment and at every size. `check` reports what reaches outside its region, overlaps, stands in the safe edge, covers the clear middle, changes order, or moves while it stays on screen. For a quick look, `--only mooring.too-fast` or `--sizes 1024x768` adds to the pictures you have and judges only those. Open the pictures: is the most important thing the first you see? Is the eye sent from corner to corner?

Opened in a browser, `.snowproof/mocks/hud/grey.html` steps through the moments with the arrow keys. H hides the interface, L outlines the regions.

## Other ways to play

Everyone has the sizes, but some play with a gamepad, in another language, or with everything larger. Name what the game supports, or will support, in `.snowproof/config.yaml`:

```yaml
settings:
  gamepad: {keys: {use: A, back: B}}     # other labels on the prompts
  large: {scale: 1.25}                   # the whole interface larger. The clear middle stays as it is
  german: {words: lang/de.json}          # the game's own translations: {"Throw the line": "Leine werfen", "{} letters": "{} Briefe"}
  longer: {longer: 1.35}                 # before there are translations: every word a third longer
```

`shoot hud --mock grey --with all --check` draws every moment once more for each, and holds it to the same rules. In a words file, `{}` stands for a number or a name and the first entry that fits is used. `"1,234.5": "1.234,5"` says how numbers are written. `check` lists texts that have no translation. Words that only a drawing knows, such as a caption, go through `v.word("Wind")`.

If something doesn't fit, change the region or the words. Don't shrink the letters for one language.

## More than one layout

When the arrangement is open, write two or three variants against the same approved meaning, as `.snowproof/mocks/hud/layouts/<name>.yaml`. They should differ in an idea, such as "everything at the ship" and "everything in one strip", not by a few pixels.

```
python <skill>/scripts/snowproof.py shoot hud --mock grey --layout strip --check
```

They appear side by side on the `board`. Ask one question at a time: the looks come after the owner has chosen a place. You may show a look earlier, as a taste of it, when they ask for one. Say then that the place isn't settled. Copy the chosen one to `ui/hud/layout.yaml`, then `approve hud layout --said "..."`.

## Supporting another screen

Set the scope to `hud:layout` first. Add the size to `sizes` in the config, run the grey pages, and change only what breaks. If something can't fit, say which approved element is in the way and offer the owner the choice: another place, fewer words (layer 1), or a smaller treatment (layer 3).
