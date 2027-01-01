"""What one change may touch, and what it makes worth another look."""

import fnmatch
import json
import re
import shutil
import subprocess

from . import discover, sources
from .approvals import Approvals, all_layers, differences
from .store import LAYERS, FILES, MOCK, Project, Shared, Stop, digest, dump, load_yaml, read, today, write, written

ORDER = {"semantics": 0, "layout": 1, "art": 2}


# Scope: a promise made before the change, checked after it.

def scope_file(project):
    return project.state / "scope.yaml"


def design_files(project):
    for folder in (project.ui, project.state / "mocks"):
        for path in sorted(folder.rglob("*")) if folder.is_dir() else []:
            if path.is_file() and path.suffix in (".yaml", ".md", ".html", ".css", ".js") and path.name not in ("data.js", "mock.js"):
                yield path


def changed_in_git(project):
    """Files git sees as changed, with a digest of what is in them now. None outside a git checkout."""
    run = subprocess.run(["git", "-C", str(project.root), "status", "--porcelain", "-z", "--untracked-files=all", "--", "."],
                         capture_output=True)
    if run.returncode:
        return None
    top = subprocess.run(["git", "-C", str(project.root), "rev-parse", "--show-toplevel"], capture_output=True, text=True, encoding="utf-8")
    found, fields = {}, iter(run.stdout.decode("utf-8", "replace").split("\0"))
    for field in fields:
        if not field:
            continue
        if field[0] == "R":
            next(fields, None)
        path = project.root.__class__(top.stdout.strip()) / field[3:]
        try:
            name = path.resolve().relative_to(project.root).as_posix()
        except ValueError:
            continue
        found[name] = digest(path.read_bytes().hex()) if path.is_file() else "gone"
    return found


def set_scope(project, goal, may, files):
    for item in may:
        place, _, layer = item.partition(":")
        surface, _, part = place.partition(".")
        if surface != "shared" and surface not in project.surfaces() and not (project.ui / surface).exists():
            raise Stop(f"{item}: no surface called {surface}. There are: {', '.join(project.surfaces()) or 'none'}")
        if layer and layer not in LAYERS:
            raise Stop(f"{item}: {layer} isn't a layer. Use {', '.join(LAYERS)}")
    before = project.state / "scope"
    if before.exists():
        shutil.rmtree(before)
    for path in design_files(project):
        target = before / path.relative_to(project.root)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    write(scope_file(project), dump({"goal": goal, "on": today(), "may": may, "files": files, "changed_before": changed_in_git(project)}))


def permitted(may, surface, layer, part):
    for item in may:
        place, _, only = item.partition(":")
        name, _, element = place.partition(".")
        if name == surface and (not only or only == layer) and (not element or fnmatch.fnmatch(part, element)):
            return True
    return False


def check_scope(project):
    """(scope, changes inside it, changes outside it). Changes are (title, lines)."""
    path = scope_file(project)
    if not path.exists():
        return None, [], []
    scope = load_yaml(read(path), path)
    before = Project(project.root)
    before.ui = project.state / "scope" / project.ui.relative_to(project.root)
    before.shared = Shared(before.ui / "shared")
    inside, outside = [], []

    def note(surface, layer, part, lines):
        (inside if permitted(scope["may"], surface, layer, part) else outside).append((f"{surface}.{part}  {layer}", lines))

    for surface in sorted({*project.surfaces(), *before.surfaces(), "shared"}):
        for layer in LAYERS:
            old, new = before.parts(surface, layer), project.parts(surface, layer)
            for part in dict.fromkeys([*old, *new]):
                if part == "(mock)":  # Its files are compared below. Here it counts which look was chosen.
                    was, now = ((found.get(part) or {}).get("page") for found in (old, new))
                    if was != now:
                        note(surface, layer, part, differences({"page": was}, {"page": now}))
                    continue
                if part.startswith("(scenario "):  # Compared below, moment by moment.
                    continue
                if old.get(part) != new.get(part):
                    note(surface, layer, part, differences(old.get(part, {}), new.get(part, {})))
        if surface != "shared":
            old = {m["name"]: m["shows"] for m in before.moments(surface)}
            new = {m["name"]: m["shows"] for m in project.moments(surface)}
            for name in dict.fromkeys([*old, *new]):
                if old.get(name) != new.get(name):
                    note(surface, "semantics", f"moment {name}", differences(old.get(name) or {}, new.get(name) or {}))
    mocks = project.state / "mocks"
    for page in sorted(mocks.glob("*/*")) if mocks.is_dir() else []:
        if page.suffix in MOCK and page.name not in ("data.js", "mock.js") and not written(page):
            old = project.state / "scope" / page.relative_to(project.root)
            if not old.exists() or read(old) != read(page):
                note(page.parent.name, "art", f"mock {page.name}", ["changed" if old.exists() else "added"])
    now, then = changed_in_git(project), scope.get("changed_before")
    if scope.get("files") and now is not None and then is not None:
        ui = re.escape(project.short(project.ui))
        design = re.compile(rf"{ui}/shared/(tokens\.yaml|components\.yaml|design-system\.md|direction\.md|pictures\.md|pictures/.*)$|{ui}/[^/]+/(semantics\.yaml|layout\.yaml|art\.md|scenarios/.*)$"
                            r"|\.snowproof/(approvals\.yaml|approved/|mocks/|scope|\.gitignore)")
        for name in sorted(set(now) | set(then)):
            if now.get(name) != then.get(name) and not design.match(name):
                fits = any(fnmatch.fnmatch(name, pattern) for pattern in scope["files"])
                (inside if fits else outside).append((f"file {name}", []))
    return scope, inside, outside


# Impact: from what changed to the smallest set of things worth another look.

def staged(project, surface, element):
    return [m["name"] for m in project.moments(surface) if element in m["shows"]]


def attention(project):
    """Everything that isn't approved as it stands, earliest layer first."""
    approvals, found = Approvals(project), []
    for surface, layer in all_layers(project):
        for part, (state, why) in approvals.status(surface, layer).items():
            if state != "approved":
                found.append((ORDER[layer], surface, layer, part, state, why))
    return sorted(found, key=lambda f: (f[1], f[0]))


def mentions(project, text):
    """Files of the game that name an element by its full id."""
    known = discover.engines()
    key = project.config.get("engine") or next(iter(discover.detect(project.root, known)), None)
    if key not in known:
        return []
    word, found = re.compile(r"(?<![\w.-])%s(?![\w-])" % re.escape(text)), []
    for path in discover.files(project.root, known[key], known["any"]):
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if word.search(line):
                found.append(f"{project.short(path)}:{number}")
    return found


def hangs_on(project, name):
    """Everything connected to one element, token or component, as (title, values)."""
    shared = project.shared
    token = shared.token(name.removeprefix("token "))
    component = name.removeprefix("component ")
    if token or component in shared.components:
        users = [f"{surface}.{element}" for surface in project.surfaces() for element in project.elements(surface)
                 if (token and token in project.art_tokens(surface, element))
                 or ((project.parts(surface, "art").get(element) or {}) if isinstance(project.parts(surface, "art").get(element), dict) else {}).get("component") == component]
        parts = [c for c in shared.components if token and token in project.component_tokens(c)]
        pairs = [u.split(".", 1) for u in users]
        return [("Token" if token else "Component", [token or component]), ("Used by components", parts), ("Drawn in", users),
                ("Seen in moments", sorted({m for s, e in pairs for m in staged(project, s, e)}))]
    surface, _, element = name.partition(".")
    if not element:
        owners = [s for s in project.surfaces() if name in project.elements(s)]
        if len(owners) == 1:
            surface, element = owners[0], name
    entry = project.elements(surface).get(element) if surface in project.surfaces() else None
    if entry is None:
        raise Stop(f"Nothing in the design is called {name}. Use an id such as hud.lift-gas, a token or a component.")
    lines = []
    for field in ("source", "command"):
        if not sources.planned(entry.get(field)):
            seen = sources.look(project.root, entry[field])
            lines.append((field.capitalize(), [f"{entry[field]}" + (f" (line {seen['line']})" if seen["line"] else f" ({seen['why']})")]))
    if entry.get("input"):
        same = [f"{s}.{e}" for s in project.surfaces() for e, other in project.elements(s).items()
                if (other or {}).get("input") == entry["input"] and (s, e) != (surface, element)]
        lines.append(("Input", [str(entry["input"]) + (f", also used by {', '.join(same)}" if same else "")]))
    region = project.region_of(surface, element)
    art = project.parts(surface, "art").get(element)
    return lines + [
        ("Stands in", [f"region {region}"] if region else []),
        ("Shares the region with", [e for e in (project.parts(surface, "layout").get(region) or {}).get("holds", []) if e != element] if region else []),
        ("Drawn as", [f"component {art['component']}"] if isinstance(art, dict) and art.get("component") else []),
        ("Uses tokens", sorted(project.art_tokens(surface, element))),
        ("Seen in moments", staged(project, surface, element)),
        ("Named in the game at", mentions(project, f"{surface}.{element}"))]
