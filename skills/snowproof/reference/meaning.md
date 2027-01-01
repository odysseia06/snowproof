# Layer 1: what the player learns and does

The result: `ui/<surface>/semantics.yaml` and its scenarios, approved by the owner. No positions, no colours.

## Begin with moments

What the owner wants the player to feel and to find out stands in `ui/shared/direction.md`, under "Playing". If it says nothing about this surface, ask one round first (`brainstorm.md`).

Write down the moments this surface serves, four to eight of them:

1. **Doing:** what the player is doing, with which hands, and how much time they have.
2. **Question:** the one thing they need to know or decide now.
3. **Known:** what the player or character may know, and what the game keeps hidden.
4. **Cost:** what happens if they miss it, or read it two seconds late.
5. **Rivals:** what else asks for attention, on screen and in the world.
6. **End:** what makes it go away.

If you can't fill in a line, read the code or ask. An element that serves no moment doesn't belong here, however easy it would be to show.

## Write the elements

```yaml
surface: hud
kind: hud                       # or screen, for something the player opens
elements:
  gas:                          # a lasting id. It stays when the label or the key changes
    kind: reading
    question: How long can I stay up?
    says: Lifting gas left in percent, and whether it is steady or falling
    source: game/ship.js:gasTrend
    appears: always
    hidden: Where the envelope is torn
    missed: The ship comes down
  throw-line:
    kind: action
    verb: Throw the line
    input: use                  # the input action, never a key
    gesture: hold 1 s
    source: game/ship.js:offers # what decides that it is possible
    command: game/ship.js:throwLine
    appears: the mast is within 40 m and the ship isn't moored
    blocked:
      too-fast: {when: faster than 3 m/s, says: Too fast. Slow to 3 m/s}
    results:
      done: the ship is moored
      cancelled: let go early and the line stays aboard
open:
- about: gas
  question: May the pilot see the percentage, or only the gauge in the cabin?
```

| Kind | Needs |
|---|---|
| `reading`, `list`, `picture` | `question`, `says`, `appears` |
| `warning` | `says`, `appears`, `leaves`, `missed` |
| `notice` | `says`, `appears`, `leaves` |
| `action` | `input`, `appears`, `results`, and `blocked` with a reason for each way it can be refused |
| `marker`, `text` | `says`, `appears` |

Any kind may also say something: a door that tells whether it is open has `says` beside its `verb`. Add what helps a decision: `unit`, `priority` when two things compete, `updates` when a value can be old, `hidden` for what the game knows and the player must not. An action done only with the pointer gets `pointer: true`.

`source` and `command` are `path:name`, in any language. The tool remembers the code behind the name. When that code changes, the element comes up for another look, and everything that rests on it too. So point to the rule that decides, not to a whole file. Write `source: none yet` for what has to be built.

**The game decides, the interface asks.** Don't copy a condition out of the code into `appears` in full. Say it in the player's terms and let `source` lead to the rule.

A screen also needs this, and each line is a gameplay question:

```yaml
screen:
  opens: the chart key, while flying or moored
  time: goes on. Warnings stay on top of the chart
  closes: back, the chart key, or the first new warning
  keeps: the chosen town until the next landing
  first: the town of the current course is chosen when it opens
```

## Write the scenarios

A scenario is a short sequence that can be repeated exactly. `ui/<surface>/scenarios/torn.yaml`:

```yaml
scenario: torn
about: A storm after dusk tears the envelope
light: storm at night
frame: frames/storm.webp        # the game without its interface, for mockups
world: {mast: [0.61, 0.42]}     # where things stand in that picture, from the top left
steps:
  - step: torn
    do: Fly into the squall until the cloth goes
    state: {gas: 61, torn: true} # what the game needs to stage this moment
    shows:
      gas: {says: ["61 %", falling], state: danger}
      patch: {says: Patch the tear}
  - step: patched
    do: Hold the patch key for four seconds
    hides: [patch]
    shows:
      gas: {says: ["54 %", steady]}
```

Each step carries on from the one before: what was shown stays until it is hidden or changes. `anew: true` starts a step from nothing, for endings that exclude each other.

`frame` is a picture, named from the game's root, and it may also stand in a single step, like `light` and `world`. Layer 1 works without it, and mockups then stand on plain grey. Before the game can be staged, take a screenshot with the interface switched off, or let a few lines of the game's own code draw the scene.

The `state` of a step is for the game: the values it needs to stage the moment. Try them in the real rules, so you don't ask the owner to approve something that can't happen.

`happens: [moored, letters handed over]` says what the game must do because of this step, in order, and `happens: []` that it must do nothing. Use it where a wrong effect would look right, such as a blocked key that still works. The game reports its events (`engines.md`), and they are compared. Mockups skip this.

Under `shows`, each element has its own fields. `says` holds the words that must be readable, in the order of importance, and no others: what stands here reaches every look and the game (`words.md`). `blocked: too-fast` names a reason from layer 1, and its words have to appear. Its `state` is how it should look: one of normal, selected, active, busy, low, danger, empty, new. Anything else you write, such as `value: 61`, reaches the mockups and the game unchanged. Give every reading that may be drawn its number here: a gauge can't be filled from the words "climbing fast". Such numbers need no new yes.

Stage at least:

- nothing going on, and the worst honest moment with several things at once;
- every action offered, blocked for each reason, and gone again after it is done;
- every warning as it starts and after its cause is gone;
- how it ends: won, lost, dead, if this surface shows it;
- for a screen: nothing in it, the usual, full, and the longest name.

## Check and show

`check` finds missing fields, sources that don't exist, keys written as letters, two actions on one key, blocked reasons that are never staged and things that never leave.

Show the owner the elements as a short table in plain words: what the player learns, when, and what stays hidden. Point out what is new compared with the game today. Ask the open questions. Then `approve <surface> semantics --said "..."`. It covers the elements and what the moments say, so show a few of the moments in words too. They may agree to some and not others: `--only gas,ballast`.
