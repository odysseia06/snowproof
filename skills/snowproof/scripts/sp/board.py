"""One page for the owner: what each layer says, how every variant looks, and what still needs a yes."""

import html
import json
from pathlib import Path

from . import check
from .approvals import Approvals
from .store import LAYERS, digest, read, shown, write

TITLES = {"semantics": "What the player learns and can do", "layout": "Where it stands", "art": "How it looks"}
CHIP = {"approved": "approved", "new": "waiting for your yes", "changed": "changed since your yes", "look again": "look again",
        "open": "open question", "reopened": "reopened", "gone": "taken out"}


def text(value):
    if isinstance(value, dict):
        return "; ".join(f"{k}: {text(v)}" for k, v in value.items())
    if isinstance(value, list):
        return ", ".join(text(v) for v in value)
    return "" if value is None else str(value)


def safe(value):
    return html.escape(text(value))


def chips(status):
    counts = {}
    for state, _ in status.values():
        counts[state] = counts.get(state, 0) + 1
    return " ".join(f'<span class="chip {k.replace(" ", "-")}">{n} {CHIP[k]}</span>' for k, n in counts.items())


def meaning(project, surface, status):
    elements, moments = project.elements(surface), project.moments(surface)
    steps = [m["step"] for m in moments]
    head = "".join(f'<th class="m" title="{safe(m["about"])}"><span>{safe(m["name"] if steps.count(m["step"]) > 1 else m["step"] or m["name"])}</span></th>' for m in moments)
    rows = []
    for name, entry in elements.items():
        entry = entry or {}
        does = f'<b>{safe(entry.get("verb") or entry.get("says"))}</b>'
        more = [("Asks", entry.get("question")), ("Appears", entry.get("appears")), ("Leaves", entry.get("leaves")),
                ("Input", " · ".join(filter(None, [text(entry.get("input")), text(entry.get("gesture"))]))),
                ("Refused when", ", ".join(f"{text(r.get('when') if isinstance(r, dict) else r)}: “{text(r.get('says')) if isinstance(r, dict) else ''}”"
                                           for r in (entry.get("blocked") or {}).values())),
                ("Ends in", entry.get("results")), ("Stays hidden", entry.get("hidden")), ("If missed", entry.get("missed"))]
        facts = "".join(f"<dt>{k}</dt><dd>{safe(v)}</dd>" for k, v in more if v)
        cells = []
        for m in moments:
            value = m["shows"].get(name)
            if value is None:
                cells.append("<td class=m></td>")
                continue
            want = check.expected(m, elements)[name]
            cells.append(f'<td class="m {want["state"]}" title="{safe(", ".join(map(str, want["says"])))}">'
                         f'{"✕" if want["state"] == "blocked" else "●"}</td>')
        state, why = status.get(name, ("new", ""))
        rows.append(f'<tr><td><code>{name}</code><small>{safe(entry.get("kind"))}</small></td><td>{does}<dl>{facts}</dl></td>{"".join(cells)}'
                    f'<td><span class="chip {state.replace(" ", "-")}" title="{safe(why)}">{CHIP[state]}</span></td></tr>')
    asked = "".join(f'<li><b>{safe(q.get("about"))}</b> {safe(q.get("question"))}'
                    + (f' <i>Suggestion: {safe(q["suggestion"])}</i>' if q.get("suggestion") else "") + "</li>" for q in project.questions(surface))
    layer = project.layer(surface, "semantics")
    screen = (layer.data.get("screen") if layer else None) or {}
    extra = f'<dl class="screen">{"".join(f"<dt>{safe(k)}</dt><dd>{safe(v)}</dd>" for k, v in screen.items())}</dl>' if screen else ""
    said = "".join(f'{name[10:-1]} <span class="chip {state.replace(" ", "-")}" title="{safe(why)}">{CHIP[state]}</span> '
                   for name, (state, why) in status.items() if name.startswith("(scenario "))
    said = f"<p class=key>What the moments say: {said}</p>" if said else ""
    return (f'{"<ul class=asked>" + asked + "</ul>" if asked else ""}{extra}<div class=scroll><table><tr><th>Element<th>What it is for{head}<th></tr>'
            f'{"".join(rows)}</table></div><p class=key>● on screen &nbsp; ✕ on screen, refused. Point at a mark to read what it says.</p>{said}')


def variants(project, surface, results):
    """Pictures of every run, ready for the page's script."""
    found = []
    for _, variant, folder in check.run_folders(project, surface):
        about = json.loads(read(folder / "run.json")) if (folder / "run.json").exists() else {}
        entry = {"name": variant, "from": about.get("from", ""), "grey": variant.startswith("grey"), "sizes": {}}
        for size in check.sizes(folder):
            weak = {r["moment"]: sum(bool(t["problems"]) for t in r["texts"]) for r in json.loads(read(size / "measure.json"))} \
                if (size / "measure.json").exists() else {}
            shots = {}
            for moment in project.moments(surface):
                picture = size / f"{moment['name']}.on.png"
                if picture.exists():
                    problems = results.get((surface, variant), {}).get(size.name, {}).get(moment["name"], [])
                    shots[moment["name"]] = {"src": picture.relative_to(project.state).as_posix() + "?" + digest(str(picture.stat().st_mtime)),
                                             "problems": [f"{e or moment['name']} {t}" for _, e, t in problems], "weak": weak.get(moment["name"])}
            entry["sizes"][size.name] = shots
        if entry["sizes"]:
            found.append(entry)
    return found


def build(project):
    approvals, sections, data, old = Approvals(project), [], {}, []
    results = check.pictures(project, old=old)
    for surface, variant, size, late in old:
        results.setdefault((surface, variant), {}).setdefault(size, {}).update(
            {moment: [("semantics", "", "was shot before the design changed. Shoot it again")] for moment in late})
    for surface in project.surfaces():
        status = {layer: approvals.status(surface, layer) for layer in LAYERS}
        shots = variants(project, surface, results)
        data[surface] = {"moments": [{"name": m["name"], "about": m["about"], "light": m["light"]} for m in project.moments(surface)], "variants": shots}
        sections.append(f'<section data-surface="{surface}"><h2>{safe(surface.upper() if len(surface) < 4 else surface)}</h2>'
                        + f'<h3><i>1</i>{TITLES["semantics"]} {chips(status["semantics"])}</h3>{meaning(project, surface, status["semantics"])}'
                        + "".join(f'<h3><i>{n}</i>{TITLES[layer]} {chips(status[layer])}</h3><div class="shots" data-layer="{layer}"></div>'
                                  for n, layer in ((2, "layout"), (3, "art"))) + "</section>")
    game = project.root / "GAME.md"
    title = next((line.lstrip("# ").strip() for line in read(game).splitlines() if line.startswith("# ")), project.root.name) if game.exists() else project.root.name
    page = read(Path(__file__).with_name("board.html"))
    page = page.replace("%TITLE%", safe(title)).replace("%SECTIONS%", "".join(sections)).replace("%DATA%", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    write(project.state / "board.html", page)
    return project.state / "board.html"
