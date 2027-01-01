# Reviewing an interface

You change nothing in the game. The result is a list of findings that someone else can check, and a few questions for the owner.

## 1. Know what was decided

Read `GAME.md`, the approved layers, the owner's recorded decisions and the game's own rules. An approved choice is not a finding, even if you would have chosen otherwise. If it causes a problem, report the problem and name the decision.

Write down what you are reviewing: the commit, whether there are uncommitted changes, and whether the interface is about to be replaced. Findings about a look that is going away are only useful as lessons for the next one.

## 2. Choose moments

Four to eight, picked to break things:

- nothing going on, and the worst honest moment with several cues at once;
- something usable in front of the player, and something blocked;
- each screen with nothing, the usual amount, and full;
- a warning as it starts, and after its cause is gone.

Stage the worst moment in the whitest scene before anything else. A calm walk shows weak readings, but only an injury or an alarm shows whether the text that matters most can be read.

Take what plays over the world in the brightest, darkest and whitest scenes. An open screen with a solid background needs one light.

## 3. Take the pictures and measure

If the game has approved layers, start with `status` and `check`: they say what was agreed and where the game differs from it. Work on a copy if the project must not change, or if someone else is working in it.

```
python <skill>/scripts/snowproof.py shoot hud --game --check
python <skill>/scripts/snowproof.py measure hud game
python <skill>/scripts/snowproof.py sheet hud game --weak
```

If the game has no layers yet, a review still needs its moments and the elements on screen. Write the smallest `semantics.yaml` and scenarios that stage them, outside the project if it must stay untouched. If the game can't be staged at all, take screenshots by hand and say that nothing was measured.

`measure` can take a picture of a stone for a letter, or miss text that the game draws itself. Look at the enlarged text in `weak.png` before you report a number. It can't see bad order, wrong words or missing information.

## 4. Look

Open the pictures at full size. The contact sheet only shows that something differs between sizes.

Go through them in this order, and write down what you see before reading the code that made it:

1. **First look.** What do you notice first? Is that what matters most in this moment?
2. **Every word.** Read all text aloud to yourself. Is it clear to someone who doesn't know the code? Is the same thing always called the same? Would the player miss it if it were gone (`words.md`)?
3. **Every key.** List each key shown, and what it promises.
4. **Every state.** What is selected, possible, blocked, running? How do you know, without colour?
5. **Every size.** What is cut, moved, far from the eye or needlessly large?
6. **The view.** What does the interface hide that the player needs to see?

## 5. Follow it in the code

- For each key on screen: find who handles it in that state. Does it do what the label says? Does anything else react to it?
- For every bound key, not only those in your pictures: print the name the game would show for it, on a keyboard that isn't English. Words such as "QuoteDbl" or "OemComma" mean the key is named by the engine, not by what is printed on it.
- For each blocked action: does the game refuse it too, with the same reason?
- For each cue: what starts it, and what ends it?
- For each reading: where does the value come from, how old can it be, may the player know it?

If you can run it, press the key instead of trusting the code.

## 6. Did behaviour change?

When reviewing a change that should only alter the look, compare before and after in the same staged states:

| Keep | How to check |
|---|---|
| Information | List every fact shown before. Find each one now. |
| Timing | How long notices stay, when warnings start and end |
| Keys | The same presses, sent to both versions, end in the same state of the game |
| What is allowed | The same actions are possible and blocked, with the same reasons |
| Consequences | Goods used, time passed, and what is in the save afterwards |

Run the game's own tests. Read the change itself: a drawing function that also decides something is where behaviour slips. If a test was edited in the same change, find out why. A test that was changed to pass proves nothing.

## 7. Write the findings

Order them by what they cost the player, not by how easy they are to fix.

- **Blocks:** the player can't do it, or loses something because of it.
- **Misleads:** the interface says something untrue.
- **Slows:** it can be read or done, with effort.
- **Rough:** no effect on play.

Each finding has:

- **What the player meets**, in one sentence.
- **Evidence:** the picture and where in it, or `file:line`, or a measured number. No evidence, no finding.
- **How you know:** seen in a picture, pressed in the running game, or read in the code.
- **What would fix it.** If the fix is a creative or gameplay choice, turn it into a question for the owner.

Don't count findings to look thorough, don't give scores, and don't pad the list with taste. If something works well and must survive the next change, say so in a line.

## 8. Say what you couldn't see

State which moments, sizes, screens and lights you left out. A picture shows if text can be read, not if a player understands it or notices it in time. Give the owner a short trial for that: one situation, one thing to try, and two or three questions such as "What stops you from making the rope?" Wrong answers and hesitation are worth more than another opinion.

## The report

```markdown
## <Screen or HUD>: review
<What works, what fails, and the most important thing to fix, in three sentences.>
Reviewed: <commit, moments, sizes, lights>

### Blocks / Misleads / Slows / Rough
**<What the player meets.>** <Why it matters.>
Evidence: <picture, file:line or number>. <Seen, pressed or read.>
Fix: <change>

### Questions for the owner
### Worth keeping
### Not checked
```

Leave out headings with nothing under them. End with what you suggest doing first, and leave the decision to the owner.
