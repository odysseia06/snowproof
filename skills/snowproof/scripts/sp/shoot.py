"""Pictures of every moment, from a mockup, from a game in the browser, or from the game itself."""

import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

from PIL import Image

from . import check, handmade, tokens
from .browser import Browser
from .store import WRITTEN, Stop, load_yaml, read, say, write, written

HERE = Path(__file__).parent
GREY = '<!doctype html><meta charset="utf-8"><title>%s, grey layout</title><script src="data.js"></script><script src="../mock.js"></script>\n'
PICTURED = WRITTEN + ''' from %s.yaml, beside this file. Change that one. -->
<!doctype html><meta charset="utf-8"><title>%s: %s</title>%s<script src="data.js"></script><script src="../mock.js"></script><script>art({})</script>
'''

# A game may still be loading its scripts when its page is done.
READY = "(async () => { for (let i = 0; i < 40; i++) { if (window.snowproof?.show) return true; await new Promise((go) => setTimeout(go, 100)); } return false; })()"
TRIES = 6
SYSTEMS = {"win32": "windows", "darwin": "macos"}  # Everything else counts as linux.


def sizes_of(project, given=None):
    names = given or project.config.get("sizes") or ["1280x720", "1920x1080", "2560x1080"]
    return [tuple(int(n) for n in str(size).split("x")) for size in names]


def layouts(project, surface):
    """The approved layout and every variant kept beside the mockups, by name."""
    found = {}
    if project.layer(surface, "layout"):
        found["layout"] = project.short(project.path(surface, "layout"))
    for path in sorted((project.state / "mocks" / surface / "layouts").glob("*.yaml")):
        found[path.stem] = project.short(path)
    return found


def frame_size(project, frame, known={}):
    path = project.root / frame
    if path not in known:
        if not path.exists():
            raise Stop(f"No picture at {frame}. A scenario's `frame` is a picture of the game without its interface.")
        with Image.open(path) as picture:
            known[path] = list(picture.size)
    return known[path]


def prepare(project, surface, wanted=()):
    """Write what the mockup pages read: data.js, mock.js and the grey page."""
    folder = project.state / "mocks" / surface
    moments = []
    for moment in project.moments(surface):
        entry = {k: moment[k] for k in ("name", "scenario", "step", "about", "light", "frame", "state", "steps", "world", "shows", "happens") if k in moment}
        if entry["frame"]:
            entry["frame_size"] = frame_size(project, entry["frame"])
        moments.append(entry)
    if not moments:
        raise Stop(f"{surface} has no scenarios. Write one in {project.short(project.ui / surface)}/scenarios first.")
    data = {"surface": surface, "root": "../../../", "elements": project.elements(surface), "keys": project.config.get("keys") or {},
            "layouts": {name: load_yaml(read(project.root / path), path) for name, path in layouts(project, surface).items()},
            "css": tokens.css(tokens.rows_of(project)), "moments": moments, "settings": {}}
    for sheet in project.sheets(surface):
        if wrong := handmade.mistakes(project, surface, sheet):
            if sheet.name in wanted:
                raise Stop(f"The sheet of {sheet.name} needs a correction first:\n{wrong}")
            continue  # Somebody is still writing it. The other looks don't have to wait.
        data.setdefault("sheets", {})[sheet.name] = handmade.ready(project, surface, sheet)
        page = folder / f"{sheet.name}.html"
        if not page.exists() or written(page):  # A page of its own keeps its drawings, and the sheet replaces some of them.
            css = f'<link rel="stylesheet" href="{sheet.name}.css">' if page.with_suffix(".css").exists() else ""
            write(page, PICTURED % (sheet.name, surface, sheet.name, css))
    for name in project.settings():
        view = project.under(name)
        data["settings"][name] = {"keys": view.setting.keys, "scale": view.setting.scale, "longer": view.setting.longer, "words": view.setting.table,
                                  "elements": view.elements(surface), "shows": {m["name"]: m["shows"] for m in view.moments(surface)}}
    if not data["layouts"]:
        raise Stop(f"{surface} has no layout.yaml yet.")
    text = json.dumps(data, ensure_ascii=False, indent=1, default=str)
    write(folder / "data.js", "// Written by snowproof.py from the design files. Change those instead.\nwindow.SNOWPROOF = " + text + ";\n")
    write(folder / "grey.html", GREY % surface)
    write(folder.parent / "mock.js", read(HERE / "mock.js"))
    return folder


def save(folder, name, on, off, data):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.on.png").write_bytes(on)
    (folder / f"{name}.off.png").write_bytes(off)
    write(folder / f"{name}.json", json.dumps(data, ensure_ascii=False, indent=1))


def missing(browser, url):
    return Stop(f"{url} loads without {', '.join(browser.lost[:3])}. Is that server still running?")


def load(browser, url):
    """Open a page with all its files. A small local server can turn away one of many requests at once, so it gets a few tries."""
    for again in range(TRIES):
        time.sleep(0.3 * again)
        try:
            browser.open(url)
            if browser.run(READY) and not browser.lost:
                return
        except Stop as stop:
            if "ERR_CONNECTION" not in str(stop):
                raise
    raise missing(browser, url) if browser.lost else Stop(f"{url} can't be reached, or has no window.snowproof.show(moment). See reference/engines.md, 'In a browser'.")


def draw(browser, url, moment, empty):
    """One moment with and without its interface. A font or picture may load only now, so a moment that lost one is drawn again."""
    place = (moment.get("frame"), json.dumps(moment.get("scene")))
    for again in range(TRIES):
        if again:
            load(browser, url)
        try:
            browser.run(f"window.snowproof.show({json.dumps(moment['name'])}, {json.dumps(moment, default=str)})")
            data, on, off = browser.run(read(HERE / "collect.js")), browser.picture(), empty.get(place)
            if not off or not moment.get("frame"):
                browser.run("window.snowproof.hide(true)")
                off = browser.picture()
                browser.run("window.snowproof.hide(false)")
        except Stop:
            if not browser.lost:
                raise
            continue
        if not browser.lost:
            empty[place] = off
            return data, on, off
    raise missing(browser, url)


def one_size(pages, size):
    """Every page at one size, in one browser. Each comes with its folder and its moments."""
    with Browser() as browser:
        browser.size(*size)
        for url, folder, moments in pages:
            load(browser, url)
            empty = {}
            for moment in moments:
                data, on, off = draw(browser, url, moment, empty)
                data = {"moment": moment["name"], "light": moment["light"], "about": moment["about"], "world": moment["world"],
                        "frame_size": moment.get("frame_size"), **data}
                save(folder / f"{size[0]}x{size[1]}", moment["name"], on, off, data)


def begin(folder, about, part):
    """A full run starts from nothing. A part of one, with --only or --sizes, adds to what is there."""
    if folder.exists() and not part:
        shutil.rmtree(folder)
    shot = check.about(folder).get("shot", {})
    write(folder / "run.json", json.dumps({**about, "shot": shot}, indent=1))


def finish(project, surface, folder, moments, wanted):
    """Remember what the pictures were made from."""
    run, layout = check.about(folder), check.layout_for(project, surface, folder)
    page = project.root / run["from"] if run["from"].endswith(".html") and not run["from"].startswith("http") else None
    for moment in moments:
        made_of = check.mark(project, surface, moment, layout, page)
        run["shot"].update({f"{w}x{h}/{moment['name']}": made_of for w, h in wanted})
    write(folder / "run.json", json.dumps(run, indent=1))


def chosen(project, surface, only):
    moments = [{**m, "file": None, **({"frame_size": frame_size(project, m["frame"])} if m["frame"] else {})} for m in project.moments(surface)]
    if not moments:
        raise Stop(f"{surface} has no scenarios yet.")
    unknown = [o for o in only or [] if not any(o in (m["name"], m["scenario"]) for m in moments)]
    if unknown:
        raise Stop(f"No moment called {', '.join(unknown)}. There are: {', '.join(m['name'] for m in moments)}")
    return [m for m in moments if not only or m["name"] in only or m["scenario"] in only]


def amount(moments, sizes):
    return f"{len(moments)} moment{'s' * (len(moments) != 1)} at {len(sizes)} size{'s' * (len(sizes) != 1)}"


def ways(project, names):
    """The project as it is, or once for each setting that was asked for."""
    return [project.under(name) for name in (project.settings() if names == ["all"] else names or [None])]


def titled(run, view):
    return f"{run}+{view.setting.name}" if view.setting else run


def in_browser(project, surface, mocks, layout=None, sizes=None, only=None, url=None, settings=None):
    views, pages = [(view, chosen(view, surface, only)) for view in ways(project, settings)], []
    known = layouts(project, surface)
    if layout and layout not in known:
        raise Stop(f"No layout called {layout}. There are: {', '.join(known)}")
    if url:
        for view, moments in views:
            folder = project.state / "runs" / surface / titled("game", view)
            pages.append((view, url, folder, moments))
            begin(folder, {"surface": surface, "from": url, "layout": known.get("layout"), "with": view.setting and view.setting.name}, sizes or only)
    else:
        folder = prepare(project, surface, mocks)
        for name in mocks:
            page = folder / f"{name}.html"
            if not page.exists():
                there = ", ".join(sorted(p.stem for p in folder.glob("*.html")))
                raise Stop(f"No mockup at {project.short(page)}. There are: {there}")
            run = name if not layout or layout == "layout" else f"{name}-{layout}"
            for view, moments in views:
                target = project.state / "runs" / surface / titled(run, view)
                extra = f"&with={quote(view.setting.name)}" if view.setting else ""
                pages.append((view, page.resolve().as_uri() + f"?bare&layout={layout or 'layout'}{extra}", target, moments))
                begin(target, {"surface": surface, "from": project.short(page), "layout": known.get(layout or "layout"), "with": view.setting and view.setting.name}, sizes or only)
    wanted = sizes_of(project, sizes)
    with ThreadPoolExecutor(min(3, len(wanted))) as pool:
        for job in [pool.submit(one_size, [page[1:] for page in pages], size) for size in wanted]:
            job.result()
    for view, _, folder, moments in pages:
        finish(view, surface, folder, moments, wanted)
    say(f"{amount(views[0][1], wanted)}: " + ", ".join(project.short(folder) for _, _, folder, _ in pages))
    return [folder.name for _, _, folder, _ in pages], [m["name"] for m in views[0][1]], [f"{w}x{h}" for w, h in wanted]


def inspect(folder, moment, size):
    """Is it a whole picture of the size that was asked for? Also fills in what the game need not repeat."""
    name = moment["name"]
    for kind in ("on", "off"):
        if not (folder / f"{name}.{kind}.png").exists():
            raise Stop(f"{folder.name}/{name}.{kind}.png is missing.")
        with Image.open(folder / f"{name}.{kind}.png") as picture:
            if picture.size != size:
                raise Stop(f"{folder.name}/{name}.{kind}.png is {picture.width}x{picture.height}. The window didn't get the size it was asked for.")
            w, h = size
            for side, box in (("right", (w - w // 5, 0, w, h)), ("lower", (0, h - h // 5, w, h))):
                if kind == "off" and picture.convert("RGB").crop(box).getbbox() is None:  # None: nothing but black.
                    say(f"Look at {folder.name}/{name}: its {side} part is black. Was the window larger than the screen?")
    path = folder / f"{name}.json"
    write(path, json.dumps({**{k: moment.get(k) or "" for k in ("light", "about")}, **json.loads(read(path))}, ensure_ascii=False, indent=1))


def in_game(project, surface, sizes=None, only=None, settings=None):
    """The game itself, once for each setting."""
    done = [one_way(view, surface, sizes, only) for view in ways(project, settings)]
    return [folder for folder, _, _ in done], *done[0][1:]


def capture_command(project):
    """One command for every system, or one for each, because an engine's program rarely has the same name on all of them."""
    given = project.config.get("capture")
    if not given:
        raise Stop("Set `capture` in .snowproof/config.yaml: the command that stages the moments in the game. See reference/engines.md.")
    if not isinstance(given, dict):
        return given
    system = SYSTEMS.get(sys.platform, "linux")
    if not given.get(system):
        raise Stop(f"`capture` in .snowproof/config.yaml has no command for {system}. It has: {', '.join(map(str, given))}. See reference/engines.md.")
    return given[system]


def one_way(project, surface, sizes, only):
    """Hand the moments to the game's own capture command and check that it saved them."""
    command = capture_command(project)
    moments, wanted = chosen(project, surface, only), sizes_of(project, sizes)
    out = project.state / "runs" / surface / titled("game", project)
    for w, h in wanted:
        for moment in moments:  # Otherwise a capture that fails would leave the old ones, and they would pass.
            (out / f"{w}x{h}" / f"{moment['name']}.json").unlink(missing_ok=True)
    begin(out, {"surface": surface, "from": "the game", "layout": layouts(project, surface).get("layout"), "with": project.setting and project.setting.name}, sizes or only)
    plan = out / "plan.json"
    write(plan, json.dumps({"surface": surface, "out": out.as_posix(), "sizes": wanted, "elements": project.elements(surface),
                            "moments": [{k: v for k, v in m.items() if k != "file"} for m in moments]}, ensure_ascii=False, indent=1, default=str))
    line = command.replace("{plan}", str(plan)).replace("{out}", str(out)).replace("{root}", str(project.root)).replace("{skill}", str(HERE.parent.parent))
    say(f"> {line}")
    result = subprocess.run(line, shell=True, cwd=project.root)
    missing = [f"{w}x{h}/{m['name']}" for w, h in wanted for m in moments if not (out / f"{w}x{h}" / f"{m['name']}.json").exists()]
    if result.returncode or missing:
        raise Stop(f"The capture command ended with {result.returncode}. Missing: {', '.join(missing[:6]) or 'nothing'}"
                   + (f" and {len(missing) - 6} more" if len(missing) > 6 else ""))
    for w, h in wanted:
        for moment in moments:
            inspect(out / f"{w}x{h}", moment, (w, h))
    finish(project, surface, out, moments, wanted)
    say(f"{amount(moments, wanted)}: {project.short(out)}")
    return out.name, [m["name"] for m in moments], [f"{w}x{h}" for w, h in wanted]
