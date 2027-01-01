# Screens the player opens

Use this with layer 1 (`meaning.md`) and layer 2 (`layout.md`). Inventory, crafting, map, menus, management panels: the player stopped to look, so they can hold more. They still want to get back.

## The world meanwhile

Settle these for each screen under `screen:` in layer 1, and ask the owner if the game doesn't already answer them. They are gameplay.

- Does time go on? Can the player be hurt, walk or look around?
- What closes the screen from outside: an attack, a fall, a voice, the end of a task?
- Is something the player began, such as work or a meal, still running behind it?

## Who owns each input

Most bugs on open screens are two owners of one key. Make this table and fill it from the code:

| Input | In the world | Screen open | Typing | Dragging | Small window on top |
|---|---|---|---|---|---|
| Move keys | | | | | |
| Use key | | | | | |
| Mouse buttons | | | | | |
| Wheel | | | | | |
| Mouse movement | | | | | |
| Escape | | | | | |
| The key that opened it | | | | | |

Then check:

- Each cell has one owner. What the labels on screen say matches the table.
- The press that opens the screen doesn't also act inside it. The press that closes it doesn't also act in the world, including when the key is let go.
- The wheel scrolls the list under the pointer and nothing behind it.
- A move key held while the screen opens doesn't keep the player walking, or does so on purpose.
- Escape goes back one step at a time, and always gets out.
- Everything can be done with the keyboard alone and with the mouse alone, if the game promises both. Same for a gamepad.
- It is always visible what is selected and what the use key will do.

## Looking, choosing, doing

Three different acts. Keep them apart in what the player sees and in the code.

- **Looking** at a thing costs nothing and changes nothing.
- **Choosing** marks what the next action applies to. Looking at something else must not change it.
- **Doing** spends time, goods or chances. Show the price before the press: what it uses, how long it takes, what comes out.

Something that can't be pressed must not look like something that can. Ask for confirmation only when a step can't be undone.

## Blocked actions

For an action that can't be done now, show:

1. Its name, in its usual place, looking different from a possible one by more than colour.
2. The reason in the game's words, the most useful one first: "Needs a sharper knife".
3. What would fix it, if the player may know that. Saying where to find the missing thing is gameplay.

The game decides again at the moment of the press, because the world may have changed. If it refuses, say why in the same place. Don't reorder the list under the player's hand when something becomes possible.

## The cases to stage

Write a scenario step for each that can happen here, and look at the picture:

| Case | What goes wrong |
|---|---|
| Nothing | An empty grid that looks broken, or doesn't say how to begin |
| One | A layout that only works with many |
| Usual | The one everybody tests |
| Full | Hidden items, no sign that there is more, no reason given for refusing a new one |
| Too much | Over the limit by weight or number |
| Long words | The longest name in every language the game has. Translations often run longer than English |
| Large and small numbers | 0, 1, 9999, fractions, units that change from g to kg |
| No picture | An item without art |
| Two alike | Same name, different wear or freshness |
| Changing | An item used up, spoiled or taken while it is selected |

## Interruptions and coming back

- Stage an attack, a loss of window focus, a save, a load and the end of a task while the screen is open and while something is being dragged.
- A drag that is broken off puts the item back. Nothing is doubled or lost.
- Decide what the screen remembers when it opens again: page, scroll position, selection. Remember the item itself, not its place in the list, because the list changes.
- After closing, the mouse and the keys do in the world what they did before.

## Inventory

The player asks: what do I have, where is it, how much more fits, what can I do with this? Keep the order stable. Let like things stand together. Show limits in the same unit as the items. Show what sets two similar things apart in the list itself, not only after selecting them.

## Crafting

The player asks: what can I make now, what is missing for the thing I want, what will it cost? Show the chosen job, its price and its blocker together. When making takes skill or several steps, show the step, what the hands do, how it is going, and what stopping now would keep or lose.

## Map

The player asks: where am I, where is the thing, how do I get there? Decide with the owner what the map knows: places seen, places told of, or everything. Show what is unknown as unknown. Check the scale, which way is up, markers on top of each other, and labels at every zoom. If the player's position is shown, it can be found in under a second.

## Management screens

Here the interface is the game, so density is welcome. What matters is finding, comparing and following up.

- **From alert to cause to action** without losing the place. The list stays when a detail opens.
- **Figures that can be compared** stand in columns, aligned on the decimal point, with the same unit and rounding.
- **A number has one value everywhere.** If two panels show different totals, say why they differ.
- **Direction and age.** Show whether a value rises or falls, over what time, and when it was last known.
- **Forecasts look different from facts.**
- The speed and pause controls can always be reached.
- Explain a term where it stands, on hover or focus.

## Order and words

- The thing the player opened the screen for comes first, both in place and in size. Look at the picture at half size: can you still tell what it is?
- Group by nearness before adding boxes and lines.
- Name things as the game does, the same way everywhere. Verbs on actions, nouns on places.
- Keep key hints in one place, for the keys that work right now.
