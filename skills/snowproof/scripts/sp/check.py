"""Do the design files agree with each other, and does what was drawn agree with them?"""

import json
import re
from pathlib import Path

from . import geometry, sources
from .store import LAYERS, Setting, Sheet, Stop, digest, load_yaml, page_text, read, shown, tokens_in

KINDS = {
    "reading": ("question", "says", "appears"),
    "warning": ("says", "appears", "leaves", "missed"),
    "notice": ("says", "appears", "leaves"),
    "action": ("input", "appears", "results"),
    "marker": ("says", "appears"),
    "list": ("question", "says", "appears"),
    "picture": ("question", "says", "appears"),
    "text": ("says", "appears"),
}
PLACES = {"top-left", "top", "top-right", "left", "centre", "right", "bottom-left", "bottom", "bottom-right", "world"}
REGION = {"at": PLACES, "flow": {"row", "column", "stack"}, "align": {"start", "centre", "end", "stretch"}, "side": {"left", "right", "above", "below"},
          "offset": None, "size": None, "gap": None, "holds": None, "beside": None, "bleeds": None, "over": None, "moves": None, "about": None}
ID = re.compile(r"[a-z][a-z0-9]*(-[a-z0-9]+)*")
STATES = {"normal", "blocked", "selected", "active", "busy", "low", "danger", "empty", "new"}


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, text):
        self.errors.append((where, text))

    def warn(self, where, text):
        self.warnings.append((where, text))


def files(project, report):
    """The design files on their own, without any pictures."""
    for surface in project.surfaces():
        semantics, layout, art = (project.layer(surface, layer) for layer in LAYERS)
        elements = project.elements(surface)
        if semantics:
            meaning(project, surface, semantics, elements, report)
        else:
            report.error(project.short(project.ui / surface), "has no semantics.yaml: say what the player learns and does first")
        if layout:
            placing(layout, elements, report)
        if art:
            looks(project, art, elements, report)
        staging(project, surface, elements, report)


def meaning(project, surface, layer, elements, report):
    at = lambda *path: f"{layer.where}:{layer.line(*path)}"
    if not elements:
        report.error(layer.where, "has no elements")
    for name, entry in elements.items():
        here = at("elements", name)
        if not ID.fullmatch(str(name)):
            report.error(here, f"{name}: use a lasting id in small letters, such as lift-gas")
        if not isinstance(entry, dict):
            report.error(here, f"{name}: needs at least a kind")
            continue
        kind = entry.get("kind")
        if kind not in KINDS:
            report.error(here, f"{name}: kind {kind!r} should be one of {', '.join(KINDS)}")
            continue
        missing = [field for field in KINDS[kind] if not entry.get(field)]
        if missing:
            report.error(here, f"{name}: a {kind} also needs {', '.join(missing)}")
        if kind == "action":
            if re.fullmatch(r"[A-Z0-9]|F\d+|Space|Shift|Ctrl|Alt|Tab|Enter|Esc\w*|LMB|RMB", str(entry.get("input", ""))):
                report.error(at("elements", name, "input"), f"{name}: {entry['input']!r} is a key. Name the game's input action; "
                             "the key belongs to the player")
            if not entry.get("command") and not sources.planned(entry.get("source")):
                report.warn(here, f"{name}: say which game command it sends")
        if not entry.get("source"):
            report.warn(here, f"{name}: no source. Say where the game keeps this, or write `source: none yet`")
        for field in ("source", "command"):
            for source in entry[field] if isinstance(entry.get(field), list) else [entry.get(field)]:
                if not sources.planned(source):
                    seen = sources.look(project.root, source)
                    if seen["why"]:
                        report.error(at("elements", name, field), f"{name}: {seen['why']}")
    for index, question in enumerate(layer.data.get("open") or []):
        if not isinstance(question, dict) or not question.get("question"):
            report.error(at("open", index), "an open question needs `about` and `question`")
    if layer.data.get("kind") == "screen" and not layer.data.get("screen"):
        report.error(layer.where, "a screen also needs `screen`: what opens and closes it, whether time goes on, what it remembers")


def placing(layer, elements, report):
    at = lambda *path: f"{layer.where}:{layer.line(*path)}"
    data = layer.data
    base = data.get("base") or [1920, 1080]
    for field in ("base", "safe"):
        if field not in data:
            report.error(layer.where, f"needs `{field}`")
    held = {}
    for name, region in (data.get("regions") or {}).items():
        region = region or {}
        here = at("regions", name)
        for field, value in {"at": None, **region}.items():
            if field not in REGION:
                report.error(at("regions", name, field), f"{name}: no field `{field}`. There are {', '.join(REGION)}")
            elif REGION[field] and value not in REGION[field]:
                report.error(at("regions", name, field), f"{name}: `{field}` should be one of {', '.join(sorted(REGION[field]))}")
        if region.get("at") == "world" and not region.get("beside"):
            report.error(here, f"{name}: a region in the world needs `beside`, the thing it stands next to")
        size = region.get("size")
        if not size:
            report.error(here, f"{name}: needs `size`, the most it may take")
        else:
            for given, most in zip(size, base):
                if given != "fill" and given > most:
                    report.error(here, f"{name}: {size} is larger than the base {base}")
        for element in region.get("holds") or []:
            if element not in elements:
                report.error(here, f"{name}: holds {element}, which layer 1 doesn't have")
            elif element in held:
                report.error(here, f"{element} stands in {held[element]} and in {name}")
            held[element] = name
    for element in elements:
        if element not in held:
            report.error(layer.where, f"{element} has no place. Put it in a region's `holds`")


def looks(project, layer, elements, report):
    at = lambda *path: f"{layer.where}:{layer.line(*path)}"
    given = layer.data.get("elements") or {}
    for element in elements:
        if element not in given:
            report.error(layer.where, f"{element} has no treatment under `elements`")
    for name, entry in given.items():
        if name not in elements:
            report.error(at("elements", name), f"{name} is drawn, but layer 1 doesn't have it")
        component = entry.get("component") if isinstance(entry, dict) else None
        if component and component not in project.shared.components:
            report.error(at("elements", name), f"{name}: no component {component} in shared/components.yaml")
        for token in tokens_in(project.shared, entry):
            if token not in project.shared.token_names:
                report.error(at("elements", name), f"{name}: no token {token} in shared/tokens.yaml")
    mock = layer.data.get("mock")
    if mock and not (project.root / mock).exists() and not Sheet.beside(project.root, project.root / mock):
        report.error(layer.where, f"no mockup at {mock}")


def settings(project, report):
    """The other ways of playing in config.yaml."""
    for name, given in (project.config.get("settings") or {}).items():
        where = f"config.yaml, settings, {name}"
        for field in given if isinstance(given, dict) else []:
            if field not in Setting.FIELDS:
                report.error(where, f"{field} is not one of {', '.join(Setting.FIELDS)}")
        try:
            view = project.under(name)
        except Stop as stop:
            report.error(where, str(stop))
            continue
        known = {e["input"] for s in project.surfaces() for e in project.elements(s).values() if isinstance(e, dict) and e.get("input")}
        for missing in sorted(known - view.setting.keys.keys()) if view.setting.keys else []:
            report.warn(where, f"has no label for {missing}")
        for surface in project.surfaces():
            view.moments(surface), view.elements(surface)
        if view.setting.unknown:
            report.warn(where, f"has no words for {len(view.setting.unknown)} texts: " + ", ".join(repr(t) for t in view.setting.unknown[:4])
                        + (" and more" if len(view.setting.unknown) > 4 else ""))


def components(project, report):
    for name, entry in project.shared.components.items():
        for used in (entry or {}).get("uses") or [] if isinstance(entry, dict) else []:
            if not re.search(r"\{[\w.-]+\}", str(used)):
                report.error("shared/components.yaml", f'{name}: write "{{{used}}}" under `uses`, with the quotes and the braces. Otherwise nothing knows that it is used')
        for token in project.component_tokens(name):
            if token not in project.shared.token_names:
                report.error("shared/components.yaml", f"{name}: no token {token} in shared/tokens.yaml")


def staging(project, surface, elements, report):
    found = project.scenarios(surface)
    if not found:
        report.warn(f"{project.short(project.ui / surface)}/scenarios", "has no scenarios, so nothing can be tested")
        return
    for path, data in found:
        text = read(path)
        where = project.short(path)
        for name in {n for step in data.get("steps") or [] for n in [*(step.get("shows") or {}), *(step.get("hides") or [])]}:
            if name not in elements:
                line = next((i for i, t in enumerate(text.splitlines(), 1) if re.search(rf"\b{re.escape(name)}\b", t)), 1)
                report.error(f"{where}:{line}", f"stages {name}, which layer 1 doesn't have")
    moments = project.moments(surface)
    for name, entry in elements.items():
        entry = entry or {}
        on = [m for m in moments if name in m["shows"]]
        where = f"{surface}.{name}"
        if not on:
            report.warn(where, "is never staged, so nobody has seen it")
            continue
        always = str(entry.get("appears", "")).strip().lower() == "always"
        if always and len(on) < len(moments):
            report.error(where, "appears always, but is missing from " + ", ".join(m["name"] for m in moments if m not in on))
        if not always and len(on) == len(moments):
            report.warn(where, "is on screen in every moment, so nothing shows that it leaves")
        for reason in entry.get("blocked") or {}:
            if not any(m["shows"][name].get("blocked") == reason for m in on):
                report.warn(where, f"its blocked reason {reason} is never staged")
    for moment in moments:
        inputs = {}
        for name in moment["shows"]:
            entry = elements.get(name) or {}
            if entry.get("kind") == "action" and entry.get("input"):
                inputs.setdefault((entry["input"], entry.get("gesture", "press")), []).append(name)
        for (action, gesture), names in inputs.items():
            if len(names) > 1:
                report.error(moment["name"], f"{' and '.join(names)} both want {action} ({gesture})")


# What was drawn, by a mockup or by the game.

def plain(text):
    return re.sub(r"[\s\u00a0\u2009\u202f]+", "", str(text)).casefold().replace("\u2212", "-").replace("’", "'")


def expected(moment, elements):
    """What one moment must show, with the words of a blocked reason filled in from layer 1."""
    wanted = {}
    for name, value in moment["shows"].items():
        value = shown(value)
        says = value.get("says", [])
        says = list(says) if isinstance(says, list) else [says]
        state = value.get("state", "normal")
        if value.get("blocked"):
            state = "blocked"
            reason = ((elements.get(name) or {}).get("blocked") or {}).get(value["blocked"])
            if isinstance(reason, dict) and reason.get("says"):
                says.append(reason["says"])
        wanted[name] = {"says": says, "state": state}
    return wanted


def record(project, surface, moment, data, layout=None):
    """Problems of one picture, each as (layer, element, text)."""
    elements = project.elements(surface)
    problems, drawn = [], {}
    for item in data.get("elements") or []:
        name = str(item["id"]).removeprefix(surface + ".")
        if name in drawn:
            problems.append(("semantics", name, "is on screen twice"))
        drawn[name] = item
    wanted = expected(moment, elements)
    for name, want in wanted.items():
        if name not in drawn:
            problems.append(("semantics", name, "should be on screen and isn't"))
            continue
        item = drawn[name]
        told = plain(item.get("says", ""))
        for text in want["says"]:
            if plain(text) not in told:
                problems.append(("semantics", name, f"should say {text!r}, says {item.get('says', '')!r}"))
        if item.get("state") and item["state"] != want["state"]:
            problems.append(("semantics", name, f"should look {want['state']}, looks {item['state']}"))
        entry = elements.get(name) or {}
        if entry.get("kind") == "action" and want["state"] != "blocked" and not item.get("key") and not entry.get("pointer"):
            problems.append(("semantics", name, "doesn't show its key"))
        label = project.setting.keys.get(entry.get("input")) if project.setting else None
        if label and item.get("key") and plain(item["key"]) != plain(label):
            problems.append(("semantics", name, f"should show the key {label}, shows {item['key']}"))
    for name in drawn:
        if name not in elements:
            problems.append(("semantics", name, "is on screen, but layer 1 doesn't have it"))
        elif name not in wanted:
            problems.append(("semantics", name, "is on screen, but must not be at this moment"))
    if layout:
        problems += places(layout, moment, data, drawn)
    for text in data.get("texts") or []:
        if text.get("cut"):
            problems.append(("layout", text.get("element") or "", f"{text['text']!r} is cut off"))
        elif text.get("outside"):
            problems.append(("layout", text.get("element") or "", f"{text['text']!r} reaches outside the screen"))
    if "happens" in moment and "events" in data and [plain(e) for e in moment["happens"]] != [plain(e) for e in data["events"] or []]:
        problems.append(("semantics", "", f"should cause {' and '.join(moment['happens']) or 'nothing'}, caused {' and '.join(map(str, data['events'] or [])) or 'nothing'}"))
    return problems + piled(data.get("texts") or [])


def piled(texts):
    """Words that lie on other words. A shadow made of the same words doesn't count, and a turned text has no tight box."""
    plain_ones, problems = [t for t in texts if not t.get("turned") and min(t["box"][2:]) > 2], []
    for i, one in enumerate(plain_ones):
        for two in plain_ones[i + 1:]:
            (x, y, w, h), (x2, y2, w2, h2) = one["box"], two["box"]
            wide, high = min(x + w, x2 + w2) - max(x, x2), min(y + h, y2 + h2) - max(y, y2)
            if one["text"] != two["text"] and wide > 0.3 * min(h, h2) and high > 0.35 * min(h, h2):
                problems.append(("layout", str(one.get("element") or "").split(".")[-1], f"{one['text']!r} and {two['text']!r} lie on top of each other"))
    return problems


def places(layout, moment, data, drawn):
    width, height = data["size"]
    scale, left, used, tall = geometry.stage(layout, width, height)
    slack = 3 + 2 * scale
    safe = layout.get("safe", 0)
    limit = [(left + safe) * scale, safe * scale, (used - 2 * safe) * scale, (tall - 2 * safe) * scale]
    problems, standing = [], {}
    for name, region in (layout.get("regions") or {}).items():
        held = [(element, drawn[element]["box"]) for element in region.get("holds") or [] if element in drawn]
        if not held:
            continue
        point = geometry.world_point({**moment, **{k: data[k] for k in ("world", "frame_size") if data.get(k)}},
                                     region.get("beside"), width, height) if region.get("at") == "world" else None
        box = geometry.region_box(layout, region, width, height, point)
        for element, place in held:
            standing[element] = (name, region, place)
            out = geometry.beyond(place, box) if box else 0
            if out > slack:
                problems.append(("layout", element, f"reaches {out:.0f} px outside its region {name}"))
            else:  # The element fits, but words may still stick out of it.
                for text in data.get("texts") or []:
                    if box and str(text.get("element") or "").split(".")[-1] == element and geometry.beyond(text["box"], box) > slack + 4:
                        problems.append(("layout", element, f"{text['text']!r} stands {geometry.beyond(text['box'], box):.0f} px outside its region {name}"))
            if geometry.beyond(place, limit) > slack and not region.get("bleeds"):
                problems.append(("layout", element, "stands in the safe edge"))
        axis = {"row": 0, "column": 1}.get(region.get("flow", "column"))
        starts = [place[axis] for _, place in held] if axis is not None else []
        if starts != sorted(starts):
            problems.append(("layout", name, "its elements are not in the agreed order"))
    names = list(standing)
    for i, one in enumerate(names):
        for two in names[i + 1:]:
            (ra, a, pa), (rb, b, pb) = standing[one], standing[two]
            if allowed(a, rb) or allowed(b, ra):
                if allowed(a, rb):  # A ground, such as a map, with things on it. They may cover it, but not its words.
                    for text in data.get("texts") or []:
                        if str(text.get("element") or "").split(".")[-1] == one and geometry.overlap(text["box"], pb) > 0.15 * text["box"][2] * text["box"][3]:
                            problems.append(("layout", one, f"{text['text']!r} lies behind {two}"))
                continue
            if geometry.overlap(pa, pb) > 12 * scale * scale + 12:
                problems.append(("layout", one, f"overlaps {two}"))
    clear = geometry.clear_box(layout, width, height)
    if clear:
        for name, (_, region, place) in standing.items():
            if region.get("at") != "world" and geometry.overlap(place, clear) > 12:
                problems.append(("layout", name, "covers the middle that should stay clear"))
    return problems


def allowed(region, other):
    over = region.get("over")
    return over is True or other in (over or [])


def run_folders(project, surface=None, only=None):
    """Every set of pictures: (surface, variant, folder)."""
    runs = project.state / "runs"
    for path in sorted(runs.glob("*/*")):
        run = about(path) if path.is_dir() else {}
        made_by = run.get("from", "")
        if run.get("with") and run["with"] not in project.settings():
            continue
        if made_by.startswith(".snowproof/") and not (project.root / made_by).exists():
            continue  # A look that was dropped. Its pictures go with the next full run.
        if path.is_dir() and (not surface or path.parent.name == surface) and (not only or path.name in only):
            yield path.parent.name, path.name, path


def sizes(folder):
    return sorted((d for d in folder.iterdir() if d.is_dir() and re.fullmatch(r"\d+x\d+", d.name)),
                  key=lambda d: [int(n) for n in d.name.split("x")])


def layout_for(project, surface, variant_folder):
    path, found = about(variant_folder).get("layout"), project.layer(surface, "layout")
    if path and (project.root / path).exists():
        layout = load_yaml(read(project.root / path), path)
    else:
        layout = found.data if found else None
    return {**layout, "zoom": project.setting.scale} if layout and project.setting else layout


def mark(project, surface, moment, layout, page=None):
    """What a picture was made from. When this changes, the picture is out of date and proves nothing."""
    made_of = {"wants": expected(moment, project.elements(surface)), **{k: moment.get(k) for k in ("state", "world", "frame", "scene")}, "layout": layout,
               **{k: moment[k] for k in ("with", "happens") if k in moment}}
    sheet = Sheet.beside(project.root, page) if page else None
    if sheet:  # Only the pictures in this moment: a new drawing of the gas says nothing about a chart without it.
        made_of["pictures"] = {name: version for element in moment["shows"] if element in sheet.elements for name, version in sheet.versions(element).items()}
    return digest(json.loads(json.dumps(made_of, default=str))) + (digest(page_text(page)) if page and page.exists() else "")


def about(folder):
    path = folder / "run.json"
    return json.loads(read(path)) if path.exists() else {}


def moving(moments, layout, shots):
    """Things that stay on screen from one step to the next but not in their place, as (element, pixels, step before, step)."""
    held = {element: region for region in (layout.get("regions") or {}).values() for element in (region or {}).get("holds") or []}
    found, before = [], None
    for moment in moments:
        data = shots.get(moment["name"])
        boxes = {str(e["id"]).split(".")[-1]: e["box"] for e in data["elements"]} if data else {}
        if before and before[0]["scenario"] == moment["scenario"] and not moment.get("anew"):
            for name in boxes.keys() & before[1].keys():
                region = held.get(name) or {}
                if region.get("at") == "world" or region.get("moves"):
                    continue
                (x, y, w, h), (x0, y0, w0, h0) = boxes[name], before[1][name]
                # It may grow, as long as one of its edges or its middle stays.
                off = max(min(abs(x - x0), abs(x + w - x0 - w0), abs(x + w / 2 - x0 - w0 / 2)), min(abs(y - y0), abs(y + h - y0 - h0), abs(y + h / 2 - y0 - h0 / 2)))
                if off > 6:
                    found.append((name, off, before[0]["name"], moment["name"]))
        before = (moment, boxes)
    return found


def unlike(project, surface, by_size, game="game"):
    """Where the game stands apart from the approved mockup, as (element, pixels, moment, size). Needs pictures of both."""
    art, found = project.layer(surface, "art"), []
    mock = project.state / "runs" / surface / (Path(art.data["mock"]).stem + game.removeprefix("game")) if art and art.data.get("mock") else None
    for size, shots in by_size.items() if mock and mock.is_dir() else []:
        for moment in shots:
            pair = [folder / size / f"{moment}.json" for folder in (mock, mock.parent / game)]
            if not all(path.exists() for path in pair):
                continue
            drawn, built = ({e["id"]: e["box"] for e in json.loads(read(path))["elements"]} for path in pair)
            for name in drawn.keys() & built.keys():
                off = max(abs(a - b) for a, b in zip(drawn[name], built[name]))
                if off > 8:
                    found.append((str(name).split(".")[-1], off, moment, size))
    return found


def letters(text):
    return set(re.findall(r"[^\W\d_]{2,}", str(text).casefold()))


def strings(value):
    """Every text in what a scenario shows, without the names of states and reasons. Nobody reads those."""
    if isinstance(value, dict):
        return [text for key, part in value.items() if key not in ("state", "blocked") for text in strings(part)]
    return [text for part in value for text in strings(part)] if isinstance(value, list) else [str(value)]


def bare(text):
    """A text without its numbers, which change from moment to moment."""
    return re.sub(r"\d+", "0", text.casefold())


def added(project, surface, variant, by_size):
    """Texts with a word that layer 1 doesn't have, as {bare text: (text, element)}.
    A label is one of these, and so is everything that was written to fill a space."""
    elements, moments, found = project.elements(surface), {m["name"]: m for m in project.moments(surface)}, {}
    for size, shots in by_size.items():
        for name in shots:
            path = project.state / "runs" / surface / variant / size / f"{name}.json"
            if name not in moments or not path.exists():
                continue
            moment, data = moments[name], json.loads(read(path))
            agreed = strings(moment["shows"]) + [text for want in expected(moment, elements).values() for text in want["says"]]
            agreed += [(elements.get(element) or {}).get(field) or "" for element in moment["shows"] for field in ("verb", "gesture")]
            agreed += [item.get("key") or "" for item in data["elements"]]
            known, whole = set().union(*map(letters, agreed)), [plain(text) for text in agreed]
            drawn = [(text["text"], text.get("element")) for text in data.get("texts") or []]
            # What the game draws itself is only in `says`.
            drawn += [(item["says"], item["id"]) for item in data["elements"] if item.get("says") and not any(plain(text) in plain(item["says"]) for text, _ in drawn)]
            for text, element in drawn + [(text, None) for text in data.get("loose") or []]:
                if letters(text) - known and not any(plain(text) in one for one in whole):
                    found.setdefault(bare(text), (text, str(element or "outside every element").split(".")[-1]))
    return found


def own_words(project, surface):
    """What the look in art.md writes beyond layer 1, or None without pictures that show it."""
    art = project.layer(surface, "art")
    mock = Path(art.data["mock"]).stem if art and art.data.get("mock") else None
    shots = pictures(project, surface, [mock]).get((surface, mock)) if mock else None
    return [text for text, _ in added(project, surface, mock, shots).values()] if shots else None


def unagreed(project, approvals, surface, variant, by_size):
    """The texts that neither layer 1 nor the approved look has, as (text, element)."""
    if variant == "grey" or "+" in variant:  # The grey page names every element, and a setting says the same in other words.
        return []
    agreed = []
    if approvals.status(surface, "art").get("(mock)", ("new",))[0] == "approved":
        agreed = approvals.now[surface, "art", "(mock)"]["entry"].get("words")
        if agreed is None:  # Approved before words were kept, or without pictures.
            agreed = own_words(project, surface) or []
    agreed = set(map(bare, agreed))
    return [found for text, found in added(project, surface, variant, by_size).items() if text not in agreed]


def pictures(project, surface=None, only=None, asked=None, small=None, jumps=None, old=None):
    """Check every record against the design. Returns {(surface, variant): {size: {moment: problems}}}.

    `asked` and `small` leave out other moments and sizes. `jumps` and `old` are lists that collect what moves
    between two steps, and the sets of pictures that are older than the design."""
    usual = {str(s) for s in project.config.get("sizes") or []}
    results = {}
    for name, variant, folder in run_folders(project, surface, only):
        found, run = {}, about(folder)
        view = project.under(run.get("with"))
        moments = {m["name"]: m for m in view.moments(name)}
        layout = layout_for(view, name, folder)
        page = project.root / run["from"] if str(run.get("from", "")).endswith(".html") and not str(run["from"]).startswith("http") else None
        for size in sizes(folder):
            if small and size.name not in small:
                continue
            shots, problems, late = {}, {}, []
            for moment in moments.values():
                key, path = f"{size.name}/{moment['name']}", size / f"{moment['name']}.json"
                if asked and moment["name"] not in asked:
                    continue
                if not path.exists():
                    if not usual or size.name in usual:
                        problems[moment["name"]] = [("semantics", "", "has no picture. Run `shoot` without --only")]
                elif key in run.get("shot", {}) and run["shot"][key] != mark(view, name, moment, layout, page):
                    late.append(moment["name"])
                else:
                    shots[moment["name"]] = json.loads(read(path))
                    problems[moment["name"]] = record(view, name, moment, shots[moment["name"]], layout)
                    if moment.get("happens") and not page and "events" not in shots[moment["name"]]:
                        problems[moment["name"]].append(("semantics", "", "says what happens, but the game doesn't report its `events`"))
            if jumps is not None and layout and not view.setting:  # The usual pictures have said it already.
                jumps += [(name, variant, size.name, *jump) for jump in moving(list(moments.values()), layout, shots)]
            if late and old is not None:
                old.append((name, variant, size.name, late))
            if problems:
                found[size.name] = problems
        if found:
            results[(name, variant)] = found
    return results
