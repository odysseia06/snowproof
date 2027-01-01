# Contributing

## Where things are

| Folder | Holds |
|---|---|
| `skills/snowproof/` | The skill: `SKILL.md`, the guides in `reference/` and the scripts. This is all that gets installed for an agent. |
| `demo/` | The Godot scene with planted faults. It is the example in the README and the test for `capture.gd`. |
| `tests/` | Tests for the Python scripts and for the skill's own files. |
| `.claude-plugin/` | The manifests that Claude Code and Codex read. |

## Run the tests

```sh
pip install pillow numpy
python -m unittest discover tests
```

To test the capture script, run the three commands under "Try it on the demo" in the README, then:

```sh
python tests/check_demo.py captures
```

GitHub runs all of this for each pull request, with two Godot versions.

## Change the skill

- Write a rule only if it changes what an agent does. Say why in the same sentence if it isn't obvious.
- Check a fact about an engine by running it, and name the version.
- Keep the description in `SKILL.md` under 500 characters, because Claude Code and Codex read it in every session.
- Put long or special text in `reference/`, and name the file in `SKILL.md`.
- If a script judged something wrongly, add the case to `tests/test_scripts.py` before you fix it.

## Report a wrong result

Attach the four files of the moment (`.on.png`, `.off.png`, `.off2.png` and `.json`) if you can share them. They are all `measure.py` needs to show the same result again.
