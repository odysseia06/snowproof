# Layer 3: how it looks

The result: a direction the owner chose by looking, `ui/<surface>/art.md`, and the shared design system. What is shown and where it stands is settled already, so every direction can be compared fairly.

## 1. Collect what is fixed

- The approved meaning and layout. Each direction draws all of it.
- What the owner has settled, and what they said they dislike, in their words. When an old look is being replaced, it is something to avoid. Don't offer a polished version of it.

- `ui/shared/direction.md`: what they want it to feel like, the sketch they came nearest to, and who draws. If it is missing or says nothing about the look, brainstorm first (`brainstorm.md`). It saves you three directions nobody wanted.

## 2. Get real frames

Mock up over pictures from the game with its interface hidden, in the brightest, darkest and whitest scene. `shoot --game` saves them as `<moment>.off.png`. Before the game can be staged, screenshots will do. Put them where the scenarios' `frame` points.

Use the game's real names, pictures and numbers, and its longest texts.

## 3. Find directions that differ in idea

Ask of each:

- What **leads**? Place, time, the things carried, the work being done, or the view itself with almost nothing on top.
- Where does it get its form? Look in the game's own world: its tools, its printed matter, its trades, its period, how its people would record such a thing.
- Does the interface exist inside that world, or only for the player?
- What is the one drawing that nobody would find in another game?

Three to five directions. All of them answer `direction.md`. One may break one of its lines, if you say which and why. If two would look the same in grey, they are one direction in two colours, so replace one. To drop a direction, delete its page. Its pictures then leave the board.

Two habits to watch in yourself:

- **The default game panel:** translucent dark rectangles, a cyan or mint accent, rounded corners, thin line icons. Offer it only if the game's world calls for it.
- **The costume:** a picture of an old object with controls lost inside it. Borrow type, colour, order and one strong idea from the object. Keep choosing, scrolling and closing as plain as in any good game.

## 4. Draw them

Each direction is one page in `.snowproof/mocks/<surface>/<name>.html`. It only says how an element looks. The layout places it, and the scenario says what is on it:

```html
<!doctype html><html lang="en"><meta charset="utf-8"><title>HUD: Airmail</title>
<link rel="stylesheet" href="airmail.css">
<script src="data.js"></script><script src="../mock.js"></script>
<script>
art({
  gas: (v) => `<div class="ticket ${v.state}"><small>Gas</small><b>${v.says[0]}</b>${envelope(v.value)}</div>`,
  "throw-line": (v) => `<div class="order"><kbd>${v.key}</kbd><b>${v.text}</b>${v.reason}</div>`,
});
</script></html>
```

`v` has `says` (the list), `text` (joined), `key`, `state`, `reason` for a blocked action, and everything else the scenario gives, such as `value`. The function returns HTML or a node. Put the key in a `<kbd>`. Mark decoration that isn't text with `aria-hidden="true"`. `mock.js` and `data.js` are written by `shoot`; don't edit them.

Draw things the engine can build. Pictures, outlined letters, textures, turned parts and many thin lines work nearly everywhere. Blur, filters and blending often don't: in the game, soot, grain and glow become small pictures made once.

Take care over these, because they make the difference between a mockup and a game:

- **One strong idea, carried through.** Every part comes from the same world, down to how a blocked key looks.
- **Values are drawn, not only written.** A gauge is filled by the real number.
- **Every state is its own drawing:** blocked, busy, danger, empty, selected. And never by colour alone.
- **No words of its own.** A look writes what the scenario says, and a label where a figure needs one. No slogans, no invented numbers or dates, no sentence that explains the prompt beside it (`words.md`). If it looks empty without them, it needs a better drawing.
- **Drawn by a person?** Then you write no page for it. A sheet says which picture goes where (`handmade.md`).
- **Pictures by one hand.** Icons, emblems and scenes follow `picture.md`. Until the owner has chosen a direction, one finished picture for each is enough to judge it.
- **Real type.** Two families at most, chosen for the game, with figures of equal width. Check their licence and their letters for every language.
- **Depth and edges** that fit the material, and separate it from any background.

## 5. Check before the owner looks

```
python <skill>/scripts/snowproof.py shoot hud --mock airmail --mock signal --check
python <skill>/scripts/snowproof.py measure hud airmail     # without a name: every look
```

Fix what is broken, then open the pictures at full size, in each light. At half size, can you still tell what comes first? Is it beautiful? If you wouldn't stop scrolling for it, it isn't ready. An ugly mistake in a mockup costs the direction its fair chance.

## 6. Show them

`board` makes the page: all directions in the same moment, side by side. For each, in the same order and in plain words:

- **Leads with:** the idea, in one sentence.
- **Plays like:** what the player notices first in one of the moments.
- **Adds:** the words it writes beyond layer 1, if there are any. `check` lists them.
- **Downside:** the real one, such as slow to scan, weak at night or a lot of work.
- **Cost:** what has to be built, and how many pictures it needs, from which source.

Say which one you recommend and why. Then ask one question: which direction? The owner may combine two, change one or reject them all. After a rejection, ask what felt wrong before drawing more.

## 7. Write it down

`ui/<surface>/art.md` starts with one treatment for each element, then a page of prose: what leads, what it refuses to be, and the hard cases.

```markdown
---
surface: hud
mock: .snowproof/mocks/hud/airmail.html
elements:
  gas: {component: ticket, draws: "The ship's envelope, filled as far as the gas goes"}
  throw-line: {component: order}
---
# The HUD as post
```

What several surfaces share goes in `ui/shared/`:

- `tokens.yaml`: colours, type, spaces, times in milliseconds. `"{blue}"` or `"{type.figure}"` uses one.
- `components.yaml`: each with `is`, `uses` and `states`, such as `ticket: {is: A paper ticket, uses: ["{paper}", "{ink}"]}`. Only what stands in braces counts as used.
- `design-system.md`: the rules in prose, and the directions turned down, one line each with the reason.

`approve shared art`, then `approve hud art`. Later, `impact blue` lists everything that colour touches.

## 8. Build in parts

Put first the part that proves the idea, and show the owner each part running before you start the next. Go on with `engines.md`.
