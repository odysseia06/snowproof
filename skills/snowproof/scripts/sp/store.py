"""The design files, the approvals, and how they are read."""

import copy
import datetime
import functools
import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

LAYERS = ("semantics", "layout", "art")
FILES = {"semantics": "semantics.yaml", "layout": "layout.yaml", "art": "art.md"}
# Changing one of these only touches the wiring. The player sees the same, so later layers stay approved.
WIRING = ("source", "command", "note")
FRAME = ("base", "scale", "safe", "centred", "clear", "reflow", "focus")
PICTURES = (".png", ".webp", ".svg")


class Stop(Exception):
    """Something the person has to fix. Printed without a traceback."""


def digest(data):
    text = data if isinstance(data, str) else json.dumps(data, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]


def read(path):
    return path.read_text(encoding="utf-8-sig")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def dump(data):
    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=110)


def load_yaml(text, where):
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as error:
        mark = getattr(error, "problem_mark", None)
        line = f":{mark.line + 1}" if mark else ""
        raise Stop(f"{where}{line} is not valid YAML: {getattr(error, 'problem', error)}")


def line_numbers(text):
    """The line of every key in a YAML text, by its path, such as ("elements", "gas", "kind")."""
    lines = {}

    def walk(node, path):
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                here = path + (key.value,)
                lines[here] = key.start_mark.line + 1
                walk(value, here)
        elif isinstance(node, yaml.SequenceNode):
            for index, value in enumerate(node.value):
                lines[path + (index,)] = value.start_mark.line + 1
                walk(value, path + (index,))

    node = yaml.compose(text, Loader=yaml.SafeLoader)
    if node:
        walk(node, ())
    return lines


def front_matter(text, where):
    found = re.match(r"---\r?\n(.*?)\r?\n---\r?\n?(.*)", text, re.S)
    if not found:
        return {}, text.strip()
    return load_yaml(found[1], where) or {}, found[2].strip()


class Layer:
    """One file of one surface, split into the parts that are approved one by one."""

    def __init__(self, layer, text, where, root=None):
        self.layer, self.where, self.text = layer, where, text
        self.body = ""
        if layer == "art":
            self.data, self.body = front_matter(text, where)
        else:
            self.data = load_yaml(text, where) or {}
        if not isinstance(self.data, dict):
            raise Stop(f"{where} should be a mapping of names to values.")
        self.parts = self.split(root)

    def split(self, root):
        data = self.data
        if self.layer == "semantics":
            parts = dict(data.get("elements") or {})
            for name in ("screen", "inputs"):
                if data.get(name):
                    parts["(%s)" % name] = data[name]
            return parts
        if self.layer == "layout":
            parts = dict(data.get("regions") or {})
            parts["(frame)"] = {k: data[k] for k in FRAME if k in data}
            return parts
        parts = dict(data.get("elements") or {})
        if self.body:
            parts["(text)"] = self.body
        mock = data.get("mock")
        if mock and root:
            page = root / mock
            sheet = Sheet.beside(root, page)
            parts["(mock)"] = {"page": mock, "version": digest(page_text(page)) if page.exists() or sheet else "missing", **({"pictures": sheet.versions()} if sheet else {})}
        return parts

    def line(self, *path):
        if not hasattr(self, "_lines"):
            if self.layer == "art":
                found = re.match(r"---\r?\n(.*?)\r?\n---", self.text, re.S)
                self._lines = {k: v + 1 for k, v in line_numbers(found[1]).items()} if found else {}
            else:
                self._lines = line_numbers(self.text)
        while path and path not in self._lines:
            path = path[:-1]
        return self._lines.get(path, 1)


def page_text(page):
    """A mockup and the style sheet, script and sheet of pictures with the same name."""
    return "".join(read(p) for p in map(page.with_suffix, MOCK) if p.exists() and (p.suffix != ".yaml" or is_sheet(p)) and not written(p))


MOCK = (".html", ".css", ".js", ".yaml")
WRITTEN = "<!-- Written by snowproof.py"


def written(page):
    """A page the tool makes from a sheet. It says nothing that the sheet doesn't."""
    return page.suffix == ".html" and read(page).startswith(WRITTEN)


def stamp(path):
    seen = path.stat()
    return path, seen.st_mtime_ns, seen.st_size


@functools.lru_cache(4096)
def file_version(path, *_):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


@functools.lru_cache(256)
def sheet_data(path, *_):
    data = load_yaml(read(path), path)
    return data if isinstance(data, dict) and data.get("pictures") else None


def is_sheet(path):
    return sheet_data(*stamp(path)) is not None


class Sheet:
    """A look made of finished pictures: which file belongs to which element, and what the engine writes on it.
    It lies beside the mockup page with the same name."""

    def __init__(self, root, path):
        self.root, self.path, self.name = root, path, path.stem
        self.data = sheet_data(*stamp(path))
        self.folder = (root / str(self.data["pictures"])).resolve()
        if not self.folder.is_relative_to(root.resolve()):
            raise Stop(f"{path.name}: `pictures` has to be a folder inside the game, counted from its root.")
        self.scale = float(self.data.get("scale") or 1)
        self.elements = {name: entry if isinstance(entry, dict) else {} for name, entry in (self.data.get("elements") or {}).items()}
        self.names = sorted(p.name for p in self.folder.iterdir() if p.is_file()) if self.folder.is_dir() else []

    @classmethod
    def beside(cls, root, page):
        path = page.with_suffix(".yaml")
        return cls(root, path) if path.exists() and is_sheet(path) else None

    def base(self, element):
        """The name its files begin with. Several elements can share one picture."""
        return str(self.elements.get(element, {}).get("picture") or element)

    def picture(self, element, state="normal", part=""):
        """The file for one state, such as gas.danger.png, or None while nobody has drawn it."""
        stem = ".".join(filter(None, (self.base(element), state if state != "normal" else "", part)))
        return next((self.folder / (stem + end) for end in PICTURES if stem + end in self.names), None)

    def versions(self, element=None):
        """Every file that is there for one element, or for all of them, with a mark that changes when it is drawn again."""
        bases = {self.base(e) for e in ([element] if element else self.elements)}
        found = {}
        for name in self.names:
            stem, _, rest = name.partition(".")
            if stem in bases and re.fullmatch(r"([a-z]+\.){0,2}(png|webp|svg)", rest):
                found[self.short(name)] = file_version(*stamp(self.folder / name))
        return found

    def short(self, name):
        return (self.folder / name).relative_to(self.root.resolve()).as_posix()


class Shared:
    """Tokens, components and the design system. Approved together as the art of "shared"."""

    def __init__(self, folder):
        self.folder = folder
        self.tokens, self.components, self.text = {}, {}, ""
        for name in ("tokens", "components"):
            path = folder / f"{name}.yaml"
            if path.exists():
                setattr(self, name, load_yaml(read(path), path) or {})
        if (folder / "design-system.md").exists():
            self.text = read(folder / "design-system.md").strip()
        self.token_names = {}
        for group, entries in self.tokens.items():
            if isinstance(entries, dict):
                for name, value in entries.items():
                    self.token_names[f"{group}.{name}"] = value

    @property
    def parts(self):
        parts = {f"token {name}": value for name, value in self.token_names.items()}
        parts.update({f"component {name}": value for name, value in self.components.items()})
        if self.text:
            parts["(design system)"] = self.text
        return parts

    def token(self, name):
        """A token by its full name (colours.ink) or, when only one fits, by its last part (ink)."""
        if name in self.token_names:
            return name
        fits = [full for full in self.token_names if full.split(".", 1)[1] == name]
        return fits[0] if len(fits) == 1 else None


class Setting:
    """Another way of playing, from `settings` in config.yaml: a gamepad, larger text, another language."""
    FIELDS = ("keys", "scale", "words", "longer")
    NUMBER = "1,234.5"  # Its translation in the words file says how the language writes numbers.

    def __init__(self, project, name):
        given = (project.config.get("settings") or {}).get(name)
        if not isinstance(given, dict):
            known = ", ".join(project.config.get("settings") or {}) or "none"
            raise Stop(f"No setting called {name} in .snowproof/config.yaml. There are: {known}")
        self.name, self.given = name, given
        self.keys, self.scale, self.longer = given.get("keys") or {}, float(given.get("scale") or 1), float(given.get("longer") or 1)
        self.table, self.unknown = {}, []
        if given.get("words"):
            path = project.root / given["words"]
            if not path.exists():
                raise Stop(f"{given['words']}, the words of the setting {name}, doesn't exist.")
            self.table = {str(k): str(v) for k, v in (load_yaml(read(path), path) or {}).items()}
        self.patterns = [(re.compile(re.escape(k).replace(r"\{\}", "(.+?)")), v) for k, v in self.table.items() if "{}" in k]

    def word(self, text):
        """A text as this setting shows it. `word` in mock.js does the same."""
        text = str(text)
        said = self.table.get(text)
        for pattern, form in self.patterns if said is None else []:
            fits = pattern.fullmatch(text)
            if fits:
                said = form
                for part in fits.groups():
                    said = said.replace("{}", part, 1)
                break
        if said is None:
            if self.table and re.search(r"[^\W\d_]{3}", text) and text not in self.unknown:
                self.unknown.append(text)
            said = text
        if self.NUMBER in self.table:
            thousand, point = self.table[self.NUMBER][1], self.table[self.NUMBER][5]
            said = re.sub(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+", lambda n: n[0].translate({ord(","): thousand, ord("."): point}), said)
        if self.longer > 1:
            said = re.sub(r"[^\W\d_]{3,}", lambda w: w[0] + w[0][-1] * max(1, int(len(w[0]) * (self.longer - 1) + 0.5)), said)
        return said

    def element(self, entry):
        """An entry of layer 1 with the words a player reads in it."""
        if not isinstance(entry, dict):
            return entry
        blocked = {k: {**v, "says": self.word(v["says"])} if isinstance(v, dict) and v.get("says") else v for k, v in (entry.get("blocked") or {}).items()}
        return {**entry, **{k: self.word(entry[k]) for k in ("verb", "gesture") if entry.get(k)}, **({"blocked": blocked} if blocked else {})}

    def shows(self, value):
        says = value.get("says")
        return value if says is None else {**value, "says": [self.word(t) for t in says] if isinstance(says, list) else self.word(says)}


class Project:
    setting = None  # Set in the view that `under` returns.

    def __init__(self, root):
        self.root = root
        self.state = root / ".snowproof"
        path = self.state / "config.yaml"
        self.config = (load_yaml(read(path), path) or {}) if path.exists() else {}
        self.ui = root / self.config.get("design", "ui")
        self.shared = Shared(self.ui / "shared")
        self._layers = {}

    def under(self, name):
        """The same project as it is played with one of the settings in config.yaml."""
        if not name:
            return self
        view = copy.copy(self)
        view.setting = Setting(self, name)
        view.config = {**self.config, "keys": {**(self.config.get("keys") or {}), **view.setting.keys}}
        return view

    def settings(self):
        return list(self.config.get("settings") or {})

    @classmethod
    def find(cls, start=None):
        here = Path(start or Path.cwd()).resolve()
        for folder in (here, *here.parents):
            if (folder / ".snowproof" / "config.yaml").exists():
                return cls(folder)
        raise Stop(f"No .snowproof folder in {here} or above it. Run `init` in the game's folder first.")

    def short(self, path):
        try:
            return path.resolve().relative_to(self.root).as_posix()
        except ValueError:
            return str(path)

    def surfaces(self):
        if not self.ui.is_dir():
            return []
        return sorted(d.name for d in self.ui.iterdir()
                      if d.is_dir() and d.name != "shared" and any((d / f).exists() for f in FILES.values()))

    def path(self, surface, layer):
        return self.ui / surface / FILES[layer]

    def layer(self, surface, layer):
        """The layer, or None while it has not been written."""
        key = (surface, layer)
        if key not in self._layers:
            path = self.path(surface, layer)
            self._layers[key] = Layer(layer, read(path), self.short(path), self.root) if path.exists() else None
        return self._layers[key]

    def parts(self, surface, layer):
        if surface == "shared":
            return self.shared.parts if layer == "art" else {}
        found = self.layer(surface, layer)
        if not found:
            return {}
        if layer == "semantics":  # What the moments say is part of the meaning.
            return {**found.parts, **{f"(scenario {path.stem})": told(data) for path, data in self.scenarios(surface)}}
        return found.parts

    def elements(self, surface):
        found = self.layer(surface, "semantics")
        entries = dict((found.data.get("elements") or {})) if found else {}
        return {k: self.setting.element(v) for k, v in entries.items()} if self.setting else entries

    def questions(self, surface):
        found = self.layer(surface, "semantics")
        return list(found.data.get("open") or []) if found else []

    def region_of(self, surface, element):
        found = self.layer(surface, "layout")
        for name, region in ((found.data.get("regions") or {}) if found else {}).items():
            if element in ((region or {}).get("holds") or []):
                return name
        return None

    def sheets(self, surface):
        """The looks of a surface that are made of finished pictures."""
        return [Sheet(self.root, path) for path in sorted((self.state / "mocks" / surface).glob("*.yaml")) if is_sheet(path)]

    def approved_sheet(self, surface):
        """The sheet of the look that art.md names, if it is made of pictures."""
        key = (surface, "sheet")
        if key not in self._layers:
            art = self.layer(surface, "art")
            self._layers[key] = Sheet.beside(self.root, self.root / art.data["mock"]) if art and art.data.get("mock") else None
        return self._layers[key]

    def component_tokens(self, name):
        """Every token a component uses, in any of its fields."""
        return tokens_in(self.shared, self.shared.components.get(name))

    def art_tokens(self, surface, element):
        entry = (self.parts(surface, "art").get(element)) or {}
        if not isinstance(entry, dict):
            return set()
        sheet = self.approved_sheet(surface)
        return tokens_in(self.shared, [entry, sheet.elements.get(element) if sheet else None]) | self.component_tokens(entry.get("component"))

    def scenarios(self, surface):
        folder = self.ui / surface / "scenarios"
        return [(path, load_yaml(read(path), self.short(path)) or {}) for path in sorted(folder.glob("*.yaml"))]

    def moments(self, surface):
        """Every step of every scenario, each with everything carried over from the steps before it."""
        moments = []
        for path, data in self.scenarios(surface):
            shows, state, world, steps = {}, {}, {}, []
            for index, step in enumerate(data.get("steps") or []):
                if step.get("anew"):
                    shows, state, world, steps = {}, {}, {}, []
                for name in step.get("hides") or []:
                    shows.pop(name, None)
                for name, value in (step.get("shows") or {}).items():
                    shows[name] = shown(value)
                state = {**state, **(step.get("state") or {})}
                world = {**world, **(data.get("world") or {} if not index else {}), **(step.get("world") or {})}
                scenario = data.get("scenario", path.stem)
                steps = [*steps, {k: step.get(k) for k in ("step", "do", "state")}]
                moments.append({
                    "name": f"{scenario}.{step.get('step', index + 1)}", "scenario": scenario, "step": step.get("step"),
                    "about": step.get("about") or step.get("do") or data.get("about", ""), "do": step.get("do"), "anew": bool(step.get("anew")),
                    "light": step.get("light") or data.get("light", ""), "frame": step.get("frame") or data.get("frame"),
                    "scene": step.get("scene") or data.get("scene"), "state": dict(state), "steps": steps, "world": dict(world),
                    "shows": {k: self.setting.shows(v) if self.setting else dict(v) for k, v in shows.items()}, "file": path, "index": index,
                    **({"happens": step["happens"] or []} if "happens" in step else {}),
                    **({"with": {"name": self.setting.name, **self.setting.given}} if self.setting else {})})
        return moments


def tokens_in(shared, value):
    found = set()
    if isinstance(value, dict):
        for item in value.values():
            found |= tokens_in(shared, item)
    elif isinstance(value, list):
        for item in value:
            found |= tokens_in(shared, item)
    elif isinstance(value, str):
        for name in re.findall(r"\{([\w.-]+)\}", value):
            found.add(shared.token(name) or name)
    return found


def shown(value):
    """What a scenario expects of one element: true, a text, a list of texts, or a mapping."""
    if value is None or value is True:
        return {}
    if isinstance(value, dict):
        return dict(value)
    return {"says": value if isinstance(value, list) else str(value)}


def told(scenario):
    """What the owner agrees to in a scenario. Its frame, its light and the game's own values are only for staging."""
    steps = {}
    for index, step in enumerate(scenario.get("steps") or [], 1):
        shows = {name: {k: v for k, v in shown(value).items() if k in ("says", "state", "blocked")} for name, value in (step.get("shows") or {}).items()}
        steps[str(step.get("step", index))] = {**{k: step[k] for k in ("do", "anew", "hides", "happens") if k in step}, "shows": shows}
    return steps


def today():
    return datetime.date.today().isoformat()


def player_facing(entry):
    return {k: v for k, v in entry.items() if k not in WIRING} if isinstance(entry, dict) else entry


def say(text=""):
    sys.stdout.write(text + "\n")
