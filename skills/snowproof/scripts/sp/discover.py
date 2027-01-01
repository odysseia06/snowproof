"""Look through a game's code for what an interface could show or offer. Suggestions, never decisions."""

import os
import re
from pathlib import Path

from .sources import split
from .store import Stop, dump, load_yaml, read, say, write

KINDS = ("inputs", "rules", "events", "state", "text", "phrases", "tools")
TITLES = {"inputs": "Input actions and keys", "events": "Events", "state": "State that can be read",
          "text": "Words on screen now", "rules": "What may allow, refuse or carry out an action",
          "phrases": "Other words in the code: for the player, or only for a log", "tools": "Most likely for developers only"}


def engines():
    return load_yaml(read(Path(__file__).with_name("engines.yaml")), "engines.yaml")


def detect(root, known=None):
    known = known or engines()
    return [key for key, engine in known.items() if key != "any"
            and any(any(root.glob(pattern)) for pattern in engine["detect"])]


def files(root, engine, always):
    skip = {name.lower() for name in [*always["skip"], *engine.get("skip", [])]}
    for folder, folders, names in os.walk(root):
        folders[:] = [d for d in folders if d.lower() not in skip and not d.startswith(".")]
        for name in names:
            path = Path(folder) / name
            if path.suffix.lower() in engine["files"] and path.stat().st_size < 1_000_000:
                yield path


def search(root, key):
    known = engines()
    if key not in known:
        raise Stop(f"Unknown engine {key}. Known: {', '.join(k for k in known if k != 'any')}. "
                   "Add yours to scripts/sp/engines.yaml, or write the sources by hand.")
    engine, always = known[key], known["any"]
    patterns = {kind: [re.compile(p, re.M) for p in [*engine.get(kind, []), *always.get(kind, [])]] for kind in KINDS}
    found = {kind: {} for kind in KINDS}
    for path in files(root, engine, always):
        text = path.read_text(encoding="utf-8", errors="replace")
        where = path.relative_to(root).as_posix()
        for kind, expressions in patterns.items():
            for expression in expressions:
                for hit in expression.finditer(text):
                    name = hit[1].strip()
                    if not re.search(r"[^\W\d_]", re.sub(r"\\[a-z]|%[\d.]*[a-z]", "", name)):
                        continue  # Nothing to read in it.
                    line = text.count("\n", 0, hit.start(1)) + 1
                    found[kind].setdefault(name, []).append(f"{where}:{line}")
    for first, others in (("tools", ("inputs", "events", "state", "rules")), ("rules", ("state", "events")), ("text", ("phrases",))):
        for name in found[first]:
            for kind in others:
                found[kind].pop(name, None)
    return found


def run(project, engine=None, everything=False):
    key = engine or project.config.get("engine") or next(iter(detect(project.root)), None)
    if not key:
        raise Stop("I can't tell the engine from the files. Name it: discover --engine <name>.")
    found = search(project.root, key)
    used, actions = set(), set()
    for surface in project.surfaces():
        for entry in project.elements(surface).values():
            entry = entry or {}
            for field in ("source", "command"):
                for source in entry[field] if isinstance(entry.get(field), list) else [entry.get(field)]:
                    if source:
                        used.add(re.split(r"[.#]|::", split(source)[1])[-1])
            if entry.get("input"):
                actions.add(str(entry["input"]))
    say(f"Read as {engines()[key]['name']}. These are candidates: the owner decides what a player may know or do.")
    for kind in KINDS:
        names = found[kind]
        if not names:
            continue
        done = actions if kind == "inputs" else used
        open_names = [n for n in names if n not in done]
        say(f"\n{TITLES[kind]}: {len(names)}" + (f", {len(names) - len(open_names)} already in the design" if done & set(names) else ""))
        for name in open_names if everything else open_names[:12]:
            say(f"  {name[:60]:<32} {names[name][0]}" + (f" and {len(names[name]) - 1} more" if len(names[name]) > 1 else ""))
        if len(open_names) > 12 and not everything:
            say(f"  ... {len(open_names) - 12} more in .snowproof/found.yaml")
    write(project.state / "found.yaml", "# Candidates from the code, by `discover`. Not kept in git.\n"
          + dump({TITLES[k]: {n: places[:5] for n, places in v.items()} for k, v in found.items() if v}))
