# Pictures: icons, illustrations and scenes

The result: pictures that say something about this game, look made by the same hand as everything around them, and have a written origin.

Slop is what a player sees when nobody decided. The signs:

- It could hang in any other game of its kind.
- Every corner has the same amount of detail, so nothing leads.
- A rich painting stands behind default buttons and a default font.
- Two pictures side by side have different line, light or colour.
- It looks good until you follow a hand, a rope or a tool.

A drawing tool, a model or a person can produce each of these. So decide first, then make.

## 1. List what is needed

For each picture: where it stands, its size on screen in pixels, its states, and **what the player understands from it**. Strike those that say nothing, or make them part of the frame.

Look for the picture that replaces words or a number. Game speed as a snail, a donkey and a horse needs no label. Empty places for workers can be heads without colour. A building's picture shows the work done there, not its front.

If a picture tells the player something new, such as what hides in a cave, that belongs to layer 1 and needs its own yes.

## 2. Choose where each one comes from

| Needed | Best source |
|---|---|
| Frames, paper, ribbons, gauges, plain signs, everything with many states | Code, as in the mockup |
| Things the game has: buildings, items, vehicles | Its own models, rendered with one camera and one light, then printed |
| People at work, places, events | A person who draws, old prints, or an image generator |
| Words and numbers | The engine, always. Never inside a picture |

When the owner or an artist draws, go on with `handmade.md`. Step 3 then describes their hand, and steps 4 and 5 fall away.

Ask the owner before the first generated picture, unless `GAME.md` already says. Tell them what it means: it uses their account or money, the references go to an outside service, and some publishers and players refuse such art. Steam's [content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey) asks for a detailed description of artwork made with AI that ships in the game. Write the answer into `GAME.md` with its date.

## 3. Settle the hand

Write it in `ui/shared/design-system.md` before the second picture is made:

- **Line:** its colour, its weight on screen, whether it swells, or that there is none.
- **Colours:** which tokens, and what each is for. Four to six are enough.
- **Shadow:** strokes, a flat second colour, or solid black.
- **Light:** the side it comes from, the same in every picture.
- **What stays bare:** the part without any drawing. It makes the rest readable.

Then finish one picture, in its place on the surface and at its real size. Show it to the owner. The others follow after a yes.

## 4. Print them alike

`press` gives a picture the ink and the colours from `tokens.yaml`:

```
python <skill>/scripts/snowproof.py press renders/sawmill.png --out game/art/sawmill.png --size 820x520 --colours ink,blue,red,paper
python <skill>/scripts/snowproof.py press scene.png --out game/art/mooring.png --size 820x520 --colours ink,blue,red,paper --drawn
```

- Without `--drawn` it cuts the lines itself: strokes that swell in the dark, and outlines. Use it for renders and photographs. Transparent ground stays transparent, and the thing gets an outline.
- With `--drawn` the picture keeps its own lines and only takes the colours. Use it for prints, drawings and generated scenes.
- The darkest colour is the ink. `--lines 6` is the distance between two strokes, in pixels.
- **Print at the size on screen and don't scale it afterwards.** Otherwise one picture has finer lines than its neighbour, and that is what gives two hands away. For a screen twice as sharp, print again with `--size` and `--lines` doubled.

It tells you when more than 45 % is ink, when much of the picture had no approved colour near it, and when the source is too small. Renders for printing want strong light from one side, plain ground and few objects. A sky that fades comes out in bands.

It makes printed looks: woodcut, engraving, screen print, stamp. For a painted, pixelled or photographic look, write one treatment as a script in the game's repository and send every picture through it. The rule is the same.

## 5. Generate a scene

Use your own image tool if you have one. Otherwise look for another on the machine, such as Codex: `codex features list` shows `image_generation`, and it works with a ChatGPT login. From another agent (tried with Codex 0.180):

```
codex exec --skip-git-repo-check --ephemeral --no-subagents -s workspace-write -C <folder> -i world.png,hand.png - < task.txt
```

Start the task with "Use the built-in image_gen tool exactly once", and end it with "copy the file to scene.png in the current folder". It can take several minutes, so run it in the background.

**Give two pictures, and say what each is for.** One shows the world: a render of the real ship, house or coat. One shows the hand: a picture that is already printed and approved. Add that the composition of neither is to be copied. Words alone drift, and each scene ends up in a style of its own.

**Write the prompt in this order:**

1. The moment, as one action: "the ship is made fast".
2. Who does what, with which hand, and with what tool. Describe the contact: "one rope, from the post through all six hands to the bow".
3. The place, in a few simple shapes.
4. The technique by its name, with period and use: "a wood engraving for a 1930s airmail stamp".
5. The colours as codes, each with its job.
6. The light, and large calm areas.
7. What must not be there: letters, numbers, borders, signature, gradients.

Ask for few, large figures. Three people who fill the picture still read at 400 pixels, and a crowd doesn't.

**Look at it at full size before you print it.** Follow every hand, rope and tool from end to end. Is it this game's ship, and not just any? Is anything from the wrong century? Are there letters that mean nothing? Correct it with one request at a time, or make it again. Don't hide a mistake under the print.

## 6. Old prints

Woodcuts, engravings and pattern books can suit a game's period better than anything new, and they print well with `--drawn`. That the picture is old doesn't make the scan free: read the licence of that scan on the page of its museum or library, and write it down.

## 7. Look at them together

Put all pictures into the mockup, each in its place and state, and look at the whole at real size and at half size.

- Would you pick one out as coming from another game? Make that one again.
- Is the thing recognisable within a second, without its label?
- Do the empty, blocked and selected states differ in the drawing, and not by colour alone?
- Text stands on a calm ground, not on the picture. `measure` shows where it doesn't.

## 8. Write down where each came from

`ui/shared/pictures.md` has one line for each picture. It answers the store's questions and lets the next one be made the same way:

```markdown
| Picture | Shows | From | Made with | Date |
|---|---|---|---|---|
| mooring.png | Three people haul the ship in | generated | mooring.txt, world.png, hand.png, press --drawn --size 820x520 | 2027-01-01 |
| sawmill.png | The sawmill with its crane | the game's model | press --size 820x520 | 2027-01-01 |
```

Keep the untouched original, its prompt and its references beside it in `ui/shared/pictures/`. When a colour changes, print them again from there. Name the colours in the component that holds the picture, such as `scene: {is: A printed picture, uses: ["{ink}", "{blue}"]}`. Then `impact blue` lists it.
