# Refining: one word, one kind of change

The result: an interface that is better in one way and the same in every other.

Each word names what may change. That is the promise to the owner, so it goes into the `scope` before you start.

| Word | The owner says | May touch |
|---|---|---|
| `bolder` | "It's bland", "it could be any game" | `hud:art`, `shared:art` |
| `quieter` | "It's too loud", "it's in the way" | `hud:art`, `shared:art` |
| `distill` | "There's too much on screen" | `hud:semantics`, then layout and art |
| `clarify` | "Nobody understands this prompt", "it talks too much" | `hud:semantics`, and the game's texts |
| `colorize` | "It's grey", "the colours mean nothing" | `shared:art`, `hud:art` |
| `typeset` | "The text is hard to read", "the font is wrong" | `shared:art`, `hud:art` |
| `animate` | "It feels dead", "I didn't notice it" | `hud:art`, `shared:art` |
| `adapt` | Another screen, a gamepad, a language | `hud:layout`, and the config |
| `harden` | "What if the name is longer?" | `hud:semantics` for new moments, then what breaks |
| `onboard` | "New players don't get it" | `hud:semantics`, then layout and art |
| `polish` | "Something is off", "is it finished?" | the game's files, `hud:art` |

## The same way for every word

1. **Look first.** `shoot` the surface, the game if it runs, in its calmest and its worst moment. Say in one sentence what you see. The word the owner used is a symptom: "bland" is often a screen where nothing leads, and "too loud" is often too many things. If the cause lies in another layer, say so and name the word that fits.
2. **Brainstorm one round.** Two questions: which moment bothers them most, and what has to stay? Add your own proposal. Leave it out if they have said it already, or if the word is `harden` or `polish`.
3. **Set the scope,** from the table and no wider: `scope "bolder: the gas leads" --may hud:art`.
4. **Show two steps, not one.** Copy the look to `airmail-bolder.html` and `airmail-boldest.html` and change both, the second one further than you would go. With only one, the owner can say nothing but yes or no. Put them beside the present one on the `board`. For words and meaning, a table of before and after does the same.
5. **Check, show, ask,** as under "Changing something" in the main guide. Put the chosen one in the place of the old, and delete the other. What touched layer 1 needs its own yes, before the look.

When the pictures are drawn by a person, `bolder`, `quieter` and `colorize` are requests to them (`handmade.md`). Show the two steps as rough sketches, and let them draw.

## bolder

- Find the one idea of the look and push it in **the element that leads**. Everything at once isn't bold, only loud.
- What works: a figure three times as large as its label, one drawing that breaks out of its frame, a silhouette instead of a rectangle, a material from the game's world.
- What doesn't: glow, thicker frames everywhere, one more accent colour, more movement.
- Danger has to stay the strongest thing on screen. If calm weather is now as loud as a torn envelope, take it back.
- Bold isn't large: `measure` should cover no more of the view than before.

## quieter

- Calm the calm moments. Warnings stay as loud as they were.
- Take away in this order: decoration, frames, colour, size. Never the contrast of the words. `measure` has to stay clean on the whitest scene.
- An element that should fade or vanish while nothing happens changes what the player can know. That is layer 1, with its own yes.

## distill

- Put every element in a table: the moment it serves, the question it answers, and one of *keep*, *join with*, *only when asked for*, *drop*. Say what the player loses in each case.
- An element that serves no moment goes first. Two that answer one question become one.
- Every removal and every "only when" is gameplay. Ask for each by itself, three at a time.
- Don't hide words behind icons or hints to look clean. That moves the effort to the player.

## clarify

- Collect every word on screen: what the scenarios say, what the look adds, and the game's own text files.
- Decide for each: drop, say better, keep or add, as in `words.md`. First ask whether the player needs it, then whether they understand it. A clearer version of a useless sentence is still useless.
- A prompt says what happens: "Patch the tear", not "Interact". A refusal says what to do: "Too fast. Slow to 3 m/s", not "Not possible". A warning names the trouble and the time left.
- One thing has one name, the one in `GAME.md`. Numbers carry their unit. No codes, no exclamation marks.
- Write for the smallest region and the longest language. `shoot hud --mock grey --with all --check` shows what no longer fits.

## colorize

- Give each colour one job, written in `design-system.md`. Four to six are enough. One belongs to danger and appears nowhere else.
- Change the tokens, not the pages. `impact red` lists everything that hangs on a colour.
- Choose over the game's brightest, darkest and whitest scene, never on an empty page.
- Then look without colour: `sheet hud airmail --gray`. If a state can't be told apart, it needs a shape.

## typeset

- List the jobs first: the figure read in a hurry, the label, the sentence, the title. Three or four sizes do all of it.
- Figures read in a hurry get a plain, wide face with figures of equal width. The face with character is for titles.
- Check the letters of every language the game has, and the licence, before the owner falls in love with a font.
- Look at it from the player's distance: a handheld at arm's length, a television across the room. `measure` gives the height in pixels.

## animate

- Movement explains one of five things: it came, it went, it changed, it was refused, it is under way. If it explains nothing, leave it out.
- The press counts at once, and the movement follows. Nobody waits for an animation: under 200 ms for what hands wait for, up to 400 for a screen that opens.
- Once, then still. What keeps moving at the edge of the eye pulls it away from the game, so even an alarm comes to rest.
- Times go in `tokens.yaml` under `motion`. `design-system.md` says what happens with reduced motion: the same information, in place.
- The pictures show only the end. Record the running game, and look at single frames from the middle.

## adapt

- Follow "Supporting another screen" and "Other ways to play" in `layout.md`.
- A handheld needs larger letters, not only a smaller layout. A television needs a wide safe edge. A touch screen needs room for thumbs, and nothing important beneath them. A gamepad needs a way from each thing to the next, and nothing that only shows when pointed at.

## harden

Stage what nobody has staged. Write a moment for each that can happen, and see what the game does:

- nothing, one, full, and more than fits; a number with two more digits; the longest name in every language;
- two warnings at once; an action refused for two reasons; the target gone while the prompt is up; let go halfway;
- paused, loaded in the middle of it, the window resized, the gamepad pulled out, the language changed while it is open.

Where nobody has decided what should happen, it is a question under `open:`. What breaks is a defect, and you fix it in its layer.

## onboard

- List what a new player has to know to get through the first ten minutes, and when they first need each. Strike what the world shows by itself.
- Teach with the real prompt at the real moment, once. It goes when the player has done it, not after some seconds, and it doesn't come back.
- One new thing at a time, never in the worst moment. No page of text before the game.
- How much is explained is gameplay, and some players come for the finding out. Ask.
- Say where a forgotten key can be looked up.

## polish

- Only in the running game. `sheet hud game --beside airmail` puts each element beside its mockup.
- Go through it once in this order: weight of the letters, edges, spaces, lines that should meet, each state, long key names such as Space, the first frame after opening, the last before closing.
- Fix the smallest thing that explains the difference. Stop when what remains can't be seen at real size.
- A surface with an open question isn't ready for this.
