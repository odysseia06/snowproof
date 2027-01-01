# Contributing

## Where things are

| Folder | Holds |
|---|---|
| `skills/snowproof/` | The skill, and all that gets installed for an agent: `SKILL.md`, the guides in `reference/`, the tool in `scripts/`, the engine adapters in `adapters/`. |
| `examples/fairweather/` | The example in the README. Its design files, its mockups and a small game in the browser. It is also the largest test. |
| `tests/` | Tests for the tool and for the skill's own files. |
| `.claude-plugin/` | The manifests that Claude Code and Codex read. |

## Run the tests

```sh
pip install pyyaml pillow numpy
python -m unittest discover tests
```

They need an installed Chrome, Edge or Chromium. GitHub runs them for each pull request, and shoots and checks the example.

## Add your engine

- `scripts/sp/engines.yaml` tells `discover` how to recognise an engine and what to look for in its code. Patterns only, no Python.
- `scripts/sp/tokens.py` writes the tokens as code.
- `adapters/` holds one capture adapter for each engine, with a small example beside it. `reference/engines.md` describes the files it has to save. Say in the table there which version you ran it with.

## Change the skill

- Write a rule only if it changes what an agent does. Say why in the same sentence if it isn't obvious.
- Keep it true for every engine. What only one engine needs goes in `reference/engines.md`.
- Check a fact about an engine by running it, and name the version.
- Keep the description in `SKILL.md` under 500 characters, because Claude Code and Codex read it in every session.
- If the tool judged something wrongly, add the case to `tests/` before you fix it.

## Change the example

Work on it the way the skill says: set a `scope`, change, `shoot`, `check`, then approve. CI fails if a file differs from what was approved.

## Report a wrong result

Attach the files of the moment from `.snowproof/runs/` (`.on.png`, `.off.png` and `.json`) if you can share them. They are all that `check` and `measure` need to show the same result again.
