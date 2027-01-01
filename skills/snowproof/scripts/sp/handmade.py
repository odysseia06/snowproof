"""Looks made of finished pictures, drawn by a person or made in any other way.

A sheet, .snowproof/mocks/<surface>/<look>.yaml, says which picture belongs to which element and where the engine
writes on it. From it the tool draws the mockup, tells what is still missing, and packs a folder for the artist."""

import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageDraw

from . import check, geometry, tokens
from .sheet import font
from .store import Stop, file_version, line_numbers, load_yaml, read, say, stamp, tokens_in, write

FIELDS = {"size", "picture", "slice", "fill", "turn", "words", "about"}
SIDES = {"left", "right", "top", "bottom"}
ALIGN = {"start", "centre", "end"}
WORD = {"at", "type", "colour", "align", "text", "size"}
SAID = {"blocked": "refused", "busy": "under way", "danger": "in danger"}  # Other states read well as they are.
NAMES_TAKEN = {"pictures", "semantics", "layout", "tokens", "components", "grey"}


# For the mockup page.

def four(value):
    """A slice as top, right, bottom, left."""
    return value if isinstance(value, list) else [value] * 4


def token(project, value):
    """The value behind "{ink}", or the value itself."""
    found = re.fullmatch(r"\{([\w.-]+)\}", str(value))
    return project.shared.token_names.get(project.shared.token(found[1])) if found else value


def letters(project, word, height):
    """The style of one text. Without a type it is as large as its place allows."""
    kind = token(project, word.get("type")) or {}
    size = word.get("size") or kind.get("size") or round(height * .62)
    css = {"fontFamily": f"'{kind['font']}', sans-serif" if kind.get("font") else "system-ui, sans-serif", "fontWeight": kind.get("weight", 600), "fontSize": f"{size}px",
           "letterSpacing": f"{kind.get('spacing', 0)}em", "textTransform": {"upper": "uppercase", "lower": "lowercase"}.get(kind.get("case"), "none"),
           "fontStyle": kind.get("style", "normal")}
    given = word.get("colour")
    given = given if isinstance(given, dict) else {"normal": given}
    return css, {state: token(project, value) or "#111" for state, value in {"normal": None, **given}.items()}


def places(entry, size, says, sliced=False):
    """Where the words go until somebody says it better: the key at the left, the lines below each other."""
    w, h = size
    edge = round(min(w, h) * .14)
    found, left = {}, edge
    if entry.get("kind") == "action":
        key = h - 2 * edge
        found["key"], left = {"at": [edge, edge, key, key], "align": "centre"}, edge * 2 + key
        says = 2
    room = min(h - 2 * edge, 64 * says)
    first = round(room * (.6 if says > 1 else 1))
    for n in range(says):
        name = "reason" if n and entry.get("kind") == "action" else n + 1
        top = edge if not n else edge + first + round((room - first) * (n - 1) / (says - 1))
        found[name] = {"at": [left, top, w - left - edge, first if not n else round((room - first) / (says - 1))]}
    return found


def lines(project, surface, element):
    """How many texts an element shows at most."""
    return max((len(says) if isinstance(says := m["shows"][element].get("says", []), list) else 1 for m in project.moments(surface) if element in m["shows"]), default=1) or 1


def ready(project, surface, sheet):
    """What mock.js needs to draw the elements of one sheet."""
    drawn, entries = {}, project.elements(surface)
    for name, entry in sheet.elements.items():
        size = entry["size"]
        files = {state: {part or "base": quote(sheet.short(path.name)) for part in ("", "full", "needle") if (path := sheet.picture(name, state, part))} for state in sorted(check.STATES)}
        words = []
        for key, word in (entry.get("words") or places(entries.get(name) or {}, size, lines(project, surface, name))).items():
            css, colours = letters(project, word, word["at"][3])
            words.append({"name": str(key), "text": word.get("text"), "at": word["at"], "align": word.get("align", "start"), "css": css, "colours": colours})
        drawn[name] = {"size": size, "slice": four(entry["slice"]) if entry.get("slice") else None, "fill": entry.get("fill"), "turn": entry.get("turn"),
                       "files": {state: parts for state, parts in files.items() if parts}, "words": words}
    return drawn


# What has to be drawn, and what is wrong with what was.

def wanted(project, surface, sheet):
    """Every file the sheet asks for, by its name without the ending, with the elements and the moments it is for."""
    elements, staged = project.elements(surface), {}
    for moment in project.moments(surface):
        for name, want in check.expected(moment, elements).items():
            staged.setdefault(name, {}).setdefault(want["state"], []).append(moment["name"])
    found = {}
    for base in dict.fromkeys(map(sheet.base, sheet.elements)):
        users = [name for name in sheet.elements if sheet.base(name) == base]
        states = {}
        for name in users:
            for state, moments in staged.get(name, {}).items():
                states.setdefault(state, []).extend(moments)
        usual = "normal" if "normal" in states or len(states) != 1 else next(iter(states))  # A warning that is only ever red needs one picture.
        extra = [part for part, field in (("full", "fill"), ("needle", "turn")) if any(sheet.elements[u].get(field) for u in users)]
        for state, part in [(usual, ""), *((usual, part) for part in extra), *((s, "") for s in states if s != usual)]:
            stem = ".".join(filter(None, (base, state if state != usual else "", part)))
            found[stem] = {"elements": users, "state": state, "part": part, "usual": state == usual, "moments": list(dict.fromkeys(states.get(state, []))),
                           "path": sheet.picture(users[0], state if state != usual else "normal", part)}
    return found


def largest(project, layout):
    """How many picture pixels one unit of the layout becomes on the largest screen the game supports."""
    zoom = max([1, *(float((s or {}).get("scale") or 1) for s in (project.config.get("settings") or {}).values())])
    return max((geometry.stage(layout, *(int(n) for n in str(size).split("x")))[0] for size in project.config.get("sizes") or []), default=1) * zoom


def sound(project, report):
    """The sheets and the files they name."""
    for surface in project.surfaces():
        elements, layout = project.elements(surface), (project.layer(surface, "layout") or type("", (), {"data": {}})).data
        approved = project.approved_sheet(surface)
        for sheet in project.sheets(surface):
            rows = line_numbers(read(sheet.path))
            say_at = lambda *path: f"{project.short(sheet.path)}:{next((rows[path[:n]] for n in range(len(path), 0, -1) if path[:n] in rows), 1)}"
            for name, entry in sheet.elements.items():
                described(project, surface, layout, name, entry, elements, say_at, report)
            delivered(project, surface, layout, sheet, report, approved and approved.path == sheet.path)


def described(project, surface, layout, name, entry, elements, at, report):
    here = at("elements", name)
    if name not in elements:
        report.error(here, f"{name} has a picture, but layer 1 doesn't have it")
    for field in entry.keys() - FIELDS:
        report.error(at("elements", name, field), f"{name}: no field `{field}`. There are {', '.join(sorted(FIELDS))}")
    size = entry.get("size")
    if not (isinstance(size, list) and len(size) == 2):
        report.error(here, f"{name}: needs `size`, its width and height in the layout, such as [320, 150]")
        return
    region = (layout.get("regions") or {}).get(project.region_of(surface, name)) or {}
    if any(most != "fill" and own > most for own, most in zip(size, region.get("size") or [])):
        report.error(at("elements", name, "size"), f"{name}: {size} is larger than its region, {region['size']}")
    if entry.get("slice") and (entry.get("fill") or entry.get("turn")):
        report.error(at("elements", name, "slice"), f"{name}: a picture that stretches can't be filled or turned. Use one or the other")
    if entry.get("fill") and entry["fill"].get("from", "left") not in SIDES:
        report.error(at("elements", name, "fill"), f"{name}: `from` should be one of {', '.join(sorted(SIDES))}")
    if entry.get("turn") and not entry["turn"].get("about"):
        report.error(at("elements", name, "turn"), f"{name}: needs `about`, the point the needle turns around")
    for key, word in (entry.get("words") or {}).items():
        spot = at("elements", name, "words")
        box = (word or {}).get("at") if isinstance(word, dict) else None
        if not (isinstance(box, list) and len(box) == 4):
            report.error(spot, f"{name}, word {key}: needs `at`, its place on the picture: [x, y, width, height]")
            continue
        if not (re.fullmatch(r"[1-9]\d*", str(key)) or key in ("key", "reason") or word.get("text")):
            report.error(spot, f"{name}, word {key}: use 1, 2 and so on for what the moment says, `key`, `reason`, or give it a `text` of its own")
        for field in word.keys() - WORD:
            report.error(spot, f"{name}, word {key}: no field `{field}`. There are {', '.join(sorted(WORD))}")
        if word.get("align", "start") not in ALIGN:
            report.error(spot, f"{name}, word {key}: `align` should be one of {', '.join(sorted(ALIGN))}")
        if geometry.beyond(box, [0, 0, *size]) > 0:
            report.error(spot, f"{name}, word {key}: {box} reaches outside the picture, {size}")
    for used in tokens_in(project.shared, entry):
        if used not in project.shared.token_names:
            report.error(here, f"{name}: no token {used} in shared/tokens.yaml")


def mistakes(project, surface, sheet):
    """What keeps a sheet from being drawn at all, as one text."""
    report, rows = check.Report(), line_numbers(read(sheet.path))
    for name, entry in sheet.elements.items():
        described(project, surface, project.layer(surface, "layout").data, name, entry, project.elements(surface), lambda *_: f"{project.short(sheet.path)}:{rows.get(('elements', name), 1)}", report)
    return "\n".join(f"  {where}: {text}" for where, text in report.errors)


def delivered(project, surface, layout, sheet, report, approved):
    where, needs = project.short(sheet.path), wanted(project, surface, sheet)
    folder = sheet.data["pictures"]
    gone = [stem for stem, need in needs.items() if not need["path"] and (need["usual"] or need["part"])]
    if gone:
        (report.error if approved else report.warn)(where, f"not in {folder} yet: {', '.join(gone)}" + ("" if approved else ". Until then those elements stay grey"))
    plain = [stem for stem, need in needs.items() if not need["path"] and not need["usual"] and not need["part"] and needs[sheet.base(need["elements"][0])]["path"]]
    if plain:
        report.warn(where, f"no picture of its own for {', '.join(plain)}, so nothing in the drawing tells these states from the usual one")
    expected = {re.sub(r"[ _-]", ".", stem.casefold()): stem for stem, need in needs.items() if not need["path"]}
    for name in sheet.names:
        stem = expected.get(re.sub(r"[ _-]", ".", Path(name).stem.casefold()))
        if stem:
            report.warn(f"{folder}/{name}", f"is it {stem}.png? The name has to match exactly, and end in .png, .webp or .svg")
    sharp = largest(project, layout)
    for stem, need in needs.items():
        size = sheet.elements[need["elements"][0]].get("size")
        if need["path"] and need["path"].suffix != ".svg" and isinstance(size, list):
            for problem in flaws(need["path"], size, sharp, bool(sheet.elements[need["elements"][0]].get("slice"))):
                report.warn(sheet.short(need["path"].name), problem)


def flaws(path, size, sharp, sliced):
    """What usually goes wrong when a picture is exported."""
    try:
        with Image.open(path) as picture:
            picture = picture.convert("RGBA")
    except OSError:
        return ["can't be read as a picture"]
    w, h = picture.size
    found = []
    if abs(w / h / (size[0] / size[1]) - 1) > .02:
        found.append(f"is {w}x{h}, but its place is {size[0]}x{size[1]}: it gets squeezed")
    elif h < size[1] * sharp * .98:
        found.append(f"is {w}x{h}. On the largest screen its place has {size[0] * sharp:.0f}x{size[1] * sharp:.0f} pixels, so it looks soft there")
    if all(picture.getpixel(p) == (255, 255, 255, 255) for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))):
        found.append("has white corners. Was it saved without transparency?")
    return found


def progress(project, surface, sheet):
    needs = wanted(project, surface, sheet)
    return sum(bool(n["path"]) for n in needs.values()), len(needs)


# The artist's folder.

HEAD = """\
# A look made of finished pictures. `check` says what is missing, `shoot {surface} --mock {look}` draws it.
# size    width and height in the layout. The file is {scale:g} times as large
# words   where the engine writes: 1, 2 ... what the moment says, key, reason, or a name with its own text: {{at: [x, y, width, height], type: "{{type.name}}", colour: "{{ink}}", align: centre}}
# slice   24 or [top, right, bottom, left]: the edges that keep their shape while the middle stretches with the words
# fill    {{from: left, of: 100, between: [0, 300]}}: gas.full.png is shown as far as the value goes
# turn    {{about: [60, 60], of: 100, between: [-120, 120]}}: gas.needle.png turns around a point, in degrees
# picture the name of the file, when several elements share one
pictures: {pictures}
scale: {scale:g}
elements:
"""


def shown_in(project, surface, model):
    """The pictures the kit is made from: the look that was asked for, the approved one, or the grey layout."""
    art, runs = project.layer(surface, "art"), project.state / "runs" / surface
    names = [model] if model else [*([Path(art.data["mock"]).stem] if art and art.data.get("mock") else []), "grey"]
    found = next((runs / n for n in names if (runs / n).is_dir() and check.sizes(runs / n)), None)
    if not found:
        raise Stop(f"The kit shows the artist every moment, and there are no pictures yet. Run `shoot {surface} --mock {names[0]}` first.")
    base = "x".join(map(str, (project.layer(surface, "layout").data.get("base") or [1920, 1080])))
    return found, next((s for s in check.sizes(found) if s.name == base), check.sizes(found)[-1])


def boxes(project, surface, folder, layout):
    """The place of each element in each moment, in the layout's own units: {element: {moment: [x, y, w, h]}}."""
    scale, found = geometry.stage(layout, *(int(n) for n in folder.name.split("x")))[0], {}
    for path in sorted(folder.glob("*.json")):
        if (folder / f"{path.stem}.on.png").exists():
            for item in load_yaml(read(path), path).get("elements") or []:
                found.setdefault(str(item["id"]).split(".")[-1], {})[path.stem] = [n / scale for n in item["box"]]
    return found


def room(project, surface, element, layout):
    """Its share of the region, when no look says how large it is."""
    region = (layout.get("regions") or {}).get(project.region_of(surface, element)) or {}
    held, flow, gap = len(region.get("holds") or [0]), region.get("flow", "column"), region.get("gap") or 0
    size = [(layout.get("base") or [1920, 1080])[i] - 2 * (layout.get("safe") or 0) if n == "fill" else n for i, n in enumerate(region.get("size") or [320, 120])]
    along = {"row": 0, "column": 1}.get(flow)
    if along is not None:
        size[along] = (size[along] - gap * (held - 1)) / held
    return [int(n) for n in size]


def start(project, surface, look, pictures, scale, grey, seen, layout):
    """A first sheet, from the sizes of the look that is there. Everything in it can be changed."""
    art = {name: entry if isinstance(entry, dict) else {} for name, entry in project.parts(surface, "art").items() if not name.startswith("(")}
    text, entries, kin = HEAD.format(surface=surface, look=look, pictures=pictures, scale=scale), project.elements(surface), {}
    for name, entry in art.items():
        if entry.get("component") and not entry.get("draws"):  # What has its own drawing can't share a picture.
            kin.setdefault((entry["component"], (entries.get(name) or {}).get("kind")), []).append(name)
    for name, entry in entries.items():
        family, kind = next((key for key, names in kin.items() if name in names and len(names) > 1), (None, None))
        own = [box for n in (kin[family, kind] if family else [name]) for box in seen.get(n, {}).values()]
        shared = family and (family if sum(c == family for c, _ in kin) == 1 else f"{family}-{kind}")
        size, most = room(project, surface, name, layout), (layout.get("regions") or {}).get(project.region_of(surface, name), {}).get("size") or []
        stretch = ""
        if own and not grey:
            size = [round(min(b[2] for b in own)), round(max(b[3] for b in own))]
            if max(b[2] for b in own) > size[0] * 1.08:
                stretch = f"    slice: {round(min(size) / 4)}\n"
        size = [min(s, m) if m != "fill" else s for s, m in zip(size, most or size)]
        text += f"  {name}:\n    size: {size}\n" + (f"    picture: {shared}\n" if shared else "") + stretch + "    words:\n"
        for key, word in places(entry or {}, size, lines(project, surface, name)).items():
            text += f"      {key}: {{at: {word['at']}" + (f", align: {word['align']}" if word.get("align") else "") + "}\n"
    return text


def template(entry, scale, title, out):
    """An empty canvas of the right size, with thin guides for what the picture has to leave free."""
    w, h = (round(n * scale) for n in entry["size"])
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw, thin = ImageDraw.Draw(canvas), max(1, round(scale))
    for key, word in (entry.get("words") or {}).items():
        x, y, ww, hh = (n * scale for n in word["at"])
        draw.rectangle((x, y, x + ww - 1, y + hh - 1), fill=(0, 140, 255, 46), outline=(0, 140, 255, 190), width=thin)
        draw.text((x + 3 * thin, y + 2 * thin), str(word.get("text") or key), (0, 90, 200, 255), font(max(11, round(min(hh * .4, 11 * scale)))))
    if entry.get("slice"):
        top, right, bottom, left = (n * scale for n in four(entry["slice"]))
        for line in ((left, 0, left, h), (w - right, 0, w - right, h), (0, top, w, top), (0, h - bottom, w, h - bottom)):
            draw.line(line, fill=(230, 40, 120, 220), width=thin)
    if entry.get("turn"):
        x, y = (n * scale for n in entry["turn"]["about"])
        draw.line((x - 9 * scale, y, x + 9 * scale, y), fill=(230, 40, 120, 255), width=thin)
        draw.line((x, y - 9 * scale, x, y + 9 * scale), fill=(230, 40, 120, 255), width=thin)
    draw.rectangle((0, 0, w - 1, h - 1), outline=(230, 40, 120, 220), width=thin)
    canvas.save(out)
    return w, h


def longest(project, surface, element, key, text=None):
    """The longest text for one place, in any language the game has."""
    found = []
    for view in [project, *(project.under(name) for name in project.settings())]:
        entry = view.elements(surface).get(element) or {}
        if text:
            found.append(view.setting.word(text) if view.setting else str(text))
        elif key == "key":
            found.append(str((view.config.get("keys") or {}).get(entry.get("input"), entry.get("input") or "")))
        elif key == "reason":
            found += [str(r.get("says", "")) for r in (entry.get("blocked") or {}).values() if isinstance(r, dict)] + [str(entry.get("gesture") or "")]
        else:
            for moment in view.moments(surface):
                says = moment["shows"].get(element, {}).get("says", [])
                says = says if isinstance(says, list) else [says]
                found += [str(says[int(key) - 1])] if len(says) >= int(key) else []
    return max(found, key=len, default="")


def kit(project, surface, look="handmade", pictures=None, scale=None, model=None):
    """Everything somebody needs to draw a surface: what, how large, in which states, over which pictures."""
    if surface not in project.surfaces():
        raise Stop(f"No surface called {surface}. There are: {', '.join(project.surfaces()) or 'none'}")
    if not project.layer(surface, "layout"):
        raise Stop(f"{surface} has no layout yet, and a picture has to know its size. Layout first: reference/layout.md")
    if look in NAMES_TAKEN or not check.ID.fullmatch(look):
        raise Stop(f"{look} can't be the name of a look. Use small letters, such as handmade or watercolour.")
    layout, path = project.layer(surface, "layout").data, project.state / "mocks" / surface / f"{look}.yaml"
    run, folder = shown_in(project, surface, model)
    seen = boxes(project, surface, folder, layout)
    if not path.exists():
        if not pictures:
            raise Stop("Say where the finished pictures go, in the game's own folder: --pictures game/art/hud")
        write(path, start(project, surface, look, pictures.replace("\\", "/").strip("/"), scale or 2, run.name.startswith("grey"), seen, layout))
        say(f"Wrote {project.short(path)} with a first size and place for everything. Correct it, then run `kit` again.")
    elif pictures or scale:
        raise Stop(f"{project.short(path)} is there already. Change `pictures` and `scale` in it.")
    sheet = next(s for s in project.sheets(surface) if s.path == path)
    if wrong := mistakes(project, surface, sheet):
        raise Stop("The sheet needs a correction first:\n" + wrong)
    out, needs = project.state / "kit" / surface / look, wanted(project, surface, sheet)
    if foreign := drawn_in(out):
        raise Stop(f"Somebody worked in {project.short(out)}/: {', '.join(foreign[:6])}{' and more' if len(foreign) > 6 else ''}. Move that to {sheet.data['pictures']}/ or another place first. A new kit would replace it.")
    sheet.folder.mkdir(parents=True, exist_ok=True)
    if out.exists():
        shutil.rmtree(out)
    for name in ("templates", "moments", "now"):
        (out / name).mkdir(parents=True)
    for picture in sorted(folder.glob("*.on.png")):
        for kind in ("on", "off"):
            source = folder / picture.name.replace(".on.", f".{kind}.")
            if source.exists():
                Image.open(source).convert("RGB").save(out / "moments" / source.with_suffix(".jpg").name, quality=88)
    write(out / "kit.html", page(project, surface, look, sheet, needs, seen, folder, layout, out))
    write(out / MADE, json.dumps(contents(out), indent=1))
    ignored = project.state / ".gitignore"
    if ignored.exists() and "kit/" not in read(ignored).split():
        write(ignored, read(ignored).rstrip("\n") + "\nkit/\n")
    for stem, need in needs.items():
        size = sheet.elements[need["elements"][0]]["size"]
        say(f"  {'there' if need['path'] else 'draw '}  {stem + '.png':<28} {size[0] * sheet.scale:.0f}x{size[1] * sheet.scale:.0f}   {', '.join(need['elements'])}"
            + (f", {need['state']}" if not need["usual"] else "") + (f", {need['part']}" if need["part"] else ""))
    done = sum(bool(n["path"]) for n in needs.values())
    say(f"{done} of {len(needs)} pictures are in {sheet.data['pictures']}/. Send the folder {project.short(out)}/ and start with its kit.html.")


MADE = "made.json"  # What the tool put into a kit, so that it never throws away somebody's drawing.


def contents(out):
    return {path.relative_to(out).as_posix(): file_version(*stamp(path)) for path in sorted(out.rglob("*")) if path.is_file() and path.name != MADE}


def drawn_in(out):
    """Files in an old kit that the tool didn't make, or that somebody drew over."""
    made = json.loads(read(out / MADE)) if (out / MADE).exists() else {}
    return [name for name, version in contents(out).items() if made.get(name) != version] if out.exists() else []


def page(project, surface, look, sheet, needs, seen, folder, layout, out):
    """kit.html: one part for each canvas, in the words of the design files."""
    safe, entries, scale = lambda v: html.escape(str(v)), project.elements(surface), geometry.stage(layout, *(int(n) for n in folder.name.split("x")))[0]
    parts, art = [], project.parts(surface, "art")
    for base in dict.fromkeys(map(sheet.base, sheet.elements)):
        users = [n for n in sheet.elements if sheet.base(n) == base]
        entry = sheet.elements[users[0]]
        described_by = art.get(users[0]) if isinstance(art.get(users[0]), dict) else {}
        component = project.shared.components.get(described_by.get("component")) or {}
        full = {**entry, "words": entry.get("words") or places(entries.get(users[0]) or {}, entry["size"], lines(project, surface, users[0]))}
        w, h = template(full, sheet.scale, base, out / "templates" / f"{base}.template.png")
        files = ""
        for stem, need in needs.items():
            if need["elements"] != users:
                continue
            spot = next(((m, seen[u][m]) for m in need["moments"] for u in users if m in seen.get(u, {})), None)
            crop = ""
            if spot and not need["part"]:
                moment, (x, y, bw, bh) = spot
                with Image.open(folder / f"{moment}.on.png") as shot:
                    around = [(x - 16) * scale, (y - 16) * scale, (x + bw + 16) * scale, (y + bh + 16) * scale]
                    shot.convert("RGB").crop([round(min(max(n, 0), shot.size[i % 2])) for i, n in enumerate(around)]).save(out / "now" / f"{stem}.jpg", quality=90)
                crop = f'<img src="now/{quote(stem)}.jpg" alt="{safe(base)} now, in {safe(moment)}">'
            what = {"full": "The same canvas, completely full. The game shows as much of it as there is.", "needle": "The same canvas with only the needle, pointing straight up."}.get(need["part"]) \
                or ("The usual state." if need["usual"] else f"When it is {SAID.get(need['state'], need['state'])}.")
            files += (f'<li class="{"there" if need["path"] else "todo"}"><b>{safe(stem)}.png</b> <span>{"there" if need["path"] else "to draw"}</span><p>{safe(what)}'
                      + (f' Seen in {safe(", ".join(need["moments"][:4]))}{" and more" if len(need["moments"]) > 4 else ""}.' if need["moments"] and not need["part"] else "") + f"</p>{crop}</li>")
        words = "".join(f"<tr><th>{safe(word.get('text') or key)}<td>{safe(max((longest(project, surface, u, key, word.get('text')) for u in users), key=len)) or '&nbsp;'}"
                        f"<td>{word['at'][2] * sheet.scale:.0f} × {word['at'][3] * sheet.scale:.0f}</tr>" for key, word in full["words"].items())
        tells = "".join(f"<li><b>{safe(u)}</b> {safe(entries.get(u, {}).get('verb') or entries.get(u, {}).get('says') or '')}"
                        + (f" <i>{safe(entries[u]['question'])}</i>" if entries.get(u, {}).get("question") else "") + "</li>" for u in users)
        notes = [f"{component['is']}." if component.get("is") else "", f"{described_by['draws']}." if described_by.get("draws") else "",
                 "The edges keep their shape and the middle stretches with the words: keep it plain between the pink lines." if entry.get("slice") else "",
                 entry.get("about") or ""]
        remarks = "".join("<p>" + safe(re.sub(r"[{}]", "", note)) + "</p>" for note in notes if note)
        parts.append(f'<section><h2>{safe(base)}</h2><div class="two"><div><ul class="tells">{tells}</ul>{remarks}'
                     f'<p class="size"><b>{w} × {h} px</b> canvas. On a {(layout.get("base") or [1920, 1080])[1]}-line screen it is {entry["size"][0]} × {entry["size"][1]}.</p>'
                     f'<table><caption>The game writes here. Leave calm ground.</caption><tr><th>Place<th>Longest text<th>Room, px</tr>{words}</table></div>'
                     f'<div class="canvas"><img src="templates/{quote(base)}.template.png" alt="The canvas of {safe(base)} with its guides" style="aspect-ratio:{w}/{h}">'
                     f'<small>templates/{safe(base)}.template.png</small></div></div><ul class="files">{files}</ul></section>')
    colours = "".join(f'<li><i style="background:{safe(v)}"></i>{safe(n.split(".", 1)[1])} <code>{safe(v)}</code></li>' for n, v in project.shared.token_names.items() if tokens.rgba(v))
    moments = "".join(f'<figure><img loading="lazy" src="moments/{quote(m["name"])}.on.jpg" alt=""><figcaption><b>{safe(m["name"])}</b> {safe(m["about"])}</figcaption></figure>'
                      for m in project.moments(surface) if (out / "moments" / f"{m['name']}.on.jpg").exists())
    direction = project.ui / "shared" / "direction.md"
    done = sum(bool(n["path"]) for n in needs.values())
    text = read(Path(__file__).with_name("kit.html"))
    for mark, value in {"TITLE": safe(f"{project.root.name}: {surface}, {look}"), "DONE": str(done), "ALL": str(len(needs)), "FOLDER": safe(sheet.data["pictures"]), "SCALE": f"{sheet.scale:g}",
                        "DIRECTION": f'<details open><summary>What the game should look like</summary><pre>{safe(read(direction).strip())}</pre></details>' if direction.exists() else "",
                        "COLOURS": f'<h2>Colours</h2><ul class="colours">{colours}</ul>' if colours else "", "PARTS": "".join(parts), "MOMENTS": moments}.items():
        text = text.replace(f"%{mark}%", value)
    return text
