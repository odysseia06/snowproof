# What shows during play

Everything here is read in a glance, by someone whose eyes belong on the world.

Use this with layer 1 (`meaning.md`) and layer 2 (`layout.md`).

## List every cue first

Each thing that can appear is an element: readings, prompts, warnings, notices, markers, the aiming dot, darkening at the edges. Fill the fields from the code, not from one picture. Then look for these:

- a cue whose `question` you can't write down;
- a `warning` or `notice` without a real `leaves`;
- two elements that answer the same question;
- something the game tells only through a world cue, such as breath in the cold, that the HUD would repeat.

## Reading speed

- **One glance, one fact.** While the player moves or is in danger, a cue should say one thing in a few words, or a number with its unit. Put the rest on a screen they open.
- **Kind before content.** Place, shape and colour should tell the player what sort of message it is before they read it. Each place on screen keeps one meaning.
- **Time to read.** People read about three or four words a second when they do nothing else. For a notice, start at 1 second plus a third of a second for each word, and double it if the player is busy. Check this against the game's own timings.
- **The changing part leads.** "Birch branch, too wet" can be read faster than "You cannot use this birch branch because it is too wet".
- **Steady numbers.** Round to what a decision needs. A digit that flickers pulls the eye for nothing. Use figures of equal width so the line doesn't shake.

You can't time a player's glance from a picture. Use length, size and contrast as signs, and ask the owner to try the ones that matter.

## What a miss costs

Match how strongly a cue calls to what it costs to miss it.

| If missed | Treatment |
|---|---|
| Nothing | Show it when asked for, or not at all |
| A little time | Quiet, at the edge |
| A wasted action or lost goods | Where the player is already looking, before they act |
| Injury, death or something that can't be undone | Near the centre, stays until the cause is gone or the player answers, and a second sign such as sound or motion |

Raising or lowering what the player is warned about changes the game, so ask the owner. Making an existing warning readable doesn't.

If many cues sit in the strongest row, none of them stands out. Go back to the cost column.

## The view

- Keep the middle clear while the player walks, aims or watches. Put a prompt beside the thing it is about, or just below the centre, not on top of it.
- `measure` reports how much of the view and of its middle is covered. As a start for first-person games, question more than about 3% with nothing going on, or anything in the middle beyond the aiming dot. While choosing from a list, question more than about 10%. These are rules of thumb. What matters more is whether the thing being looked at is still visible.
- Compare before and after a change. Coverage tends to creep up.
- On an ultrawide screen, readings in the far corners are a long way from the eye. Keep them within a centred area, unless the game wants them at the edge.

## When several come at once

Write a scenario for the worst honest moment: hurt, cold, carrying too much, looking at something usable, with a notice arriving. Then check:

- There is one order of importance, and the screen shows it.
- Nothing overlaps, and nothing jumps when another cue appears or leaves.
- Notices wait their turn. An urgent one goes first, and the one it interrupts comes back or is kept somewhere.
- The same fact isn't shown twice.
- No key is offered for two things at the same time.

## When a cue ends

Every cue needs an event that ends it: the cause is gone, the action is done, the player looked away, the time is up. Check these in the code:

- A warning that ends on a timer although the danger goes on.
- A reading near its limit that switches a warning on and off. Use one value to switch on and another to switch off.
- A prompt that stays for a moment after its action stopped being possible. The game must refuse the action anyway, and say why.
- A cue left over after death, sleep, loading or opening a screen.

## Text on the world

World colours change, so text needs its own ground. From safest to weakest: a solid plate, a translucent plate, a full outline, a soft shadow, nothing.

- White text with a thin translucent shadow works on grass and fails on snow. Check the whitest scene first, then the busiest.
- An outline must be strong enough to hold the letter's shape alone. Picture the letters in the same colour as the background: can you still read them?
- Thin, small units such as "bpm" disappear before the number does. Give them the same treatment.
- Measure against what is right behind the letters, at the worst spot. A good average can hide a flower behind one digit.
- The Xbox guidelines ask for letters at least 18 pixels high at 1080p on a PC and 26 on a television, from the top of the tallest letter to the bottom of the lowest. They ask for a contrast of 4.5, or 3 for letters twice that size. Players should be able to enlarge text to double. Use these as the floor unless the owner decides otherwise.

## More than colour and sight

Never let colour alone carry meaning: add a shape, a word or a place. Look at `sheet <surface> <variant> --gray` to check. Pair a dangerous cue with sound if the game has sound, and make sure it still works with sound off. Give motion a reason, and let players turn off shaking, flashing and pulsing.

## Key prompts

- Show the key printed on the player's own keyboard, read from the binding. Never type a letter into the text. Most engines name keys by their place on a US keyboard, so a player in France or Turkey gets told the wrong one. `engines.md` says how to ask.
- Offer a key only while it works. Show one key for one action.
- Say what the action does in the game's words: "Drink", not "Interact".
- Teaching prompts fade once the player has used them. When, and whether they come back, is for the owner.

## What the player may know

Show what the character or the player has a way to know. A hidden value from the simulation, such as exact germ counts or an animal's health, turns into gameplay as soon as it appears. Show uncertainty as uncertainty: "about 50 m", "looks cloudy".

## Other kinds of game

| Kind | What changes |
|---|---|
| Management, strategy | The interface is where the player works. Lasting panels and dense figures are fine. The map is the middle to keep clear, and an alert must lead to its place. See `screens.md`. |
| Cards and boards | The state of the table is the interface. Show what can be played now, what an action will do before it is confirmed, and whose turn it is. |
| Races and sport | The eye follows one thing. Order, gap and time need fixed places and figures that don't shake. |
| Online action | Your own state near the centre, others at the edge. Chat must never take keys without showing it. |
| Phones | Fingers cover what they touch. Put readings above the controls, and keep clear of notches and rounded corners. |
