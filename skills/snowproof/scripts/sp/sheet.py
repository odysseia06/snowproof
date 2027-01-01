"""All pictures of a run on one page, or its weakest texts enlarged."""

import json

from PIL import Image, ImageDraw, ImageFont

from .store import Stop, say

GAP, LABEL, ROW = 12, 26, 300
PAPER, INK = (32, 32, 32), (240, 240, 240)


def font(size=17):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default(size)


def page(rows, out):
    """Rows of (caption, picture) pairs, pasted under their captions."""
    def room(caption, picture):
        return max(picture.width, int(font().getlength(caption))) + GAP

    width = max(sum(room(c, p) for c, p in row) for row in rows) + GAP
    height = sum(max(p.height for _, p in row) + LABEL + GAP for row in rows) + GAP
    sheet = Image.new("RGB", (width, height), PAPER)
    draw, y = ImageDraw.Draw(sheet), GAP
    for row in rows:
        x = GAP
        for caption, picture in row:
            draw.text((x, y), caption, INK, font())
            sheet.paste(picture, (x, y + LABEL))
            x += room(caption, picture)
        y += max(p.height for _, p in row) + LABEL + GAP
    sheet.save(out, quality=90)
    say(f"{out}  {width}x{height}")


def grid(sizes, only, gray, out):
    names = list(dict.fromkeys(p.stem for s in sizes for p in sorted(s.glob("*.json")) if (s / f"{p.stem}.on.png").exists()))
    rows = []
    for name in names:
        if only and name not in only:
            continue
        row = []
        for size in sizes:
            path = size / f"{name}.on.png"
            if path.exists():
                picture = Image.open(path).convert("L" if gray else "RGB").convert("RGB")
                picture.thumbnail((10000, ROW), Image.LANCZOS)
                light = json.loads((size / f"{name}.json").read_text(encoding="utf-8")).get("light", "")
                row.append((f"{name}  {size.name}  {light}", picture))
        if row:
            rows.append(row)
    if not rows:
        raise Stop("No pictures to show.")
    page(rows, out)


def weak(sizes, only, out, most=14):
    found = []
    for size in sizes:
        file = size / "measure.json"
        if not file.exists():
            raise Stop(f"Run `measure` first: {size} has no numbers yet.")
        for result in json.loads(file.read_text(encoding="utf-8")):
            if only and result["moment"] not in only:
                continue
            for text in result["texts"]:
                if text["problems"]:
                    found.append((text["contrast"]["worst"] if text["contrast"] else 0, size, result["moment"], text))
    if not found:
        raise Stop("`measure` found no problem texts here.")
    found.sort(key=lambda f: f[0])
    rows = []
    for worst, size, name, text in found[:most]:
        x, y, w, h = text["box"]
        row = []
        for kind in ("on", "off"):
            picture = Image.open(size / f"{name}.{kind}.png").convert("RGB")
            part = picture.crop((max(0, x - 20), max(0, y - 14), min(picture.width, x + w + 20), min(picture.height, y + h + 14)))
            scale = 2 if part.width <= 450 else 1
            caption = f"{name} {size.name}  {worst}  {', '.join(text['problems'])}" if kind == "on" else "hidden"
            row.append((caption, part.resize((part.width * scale, part.height * scale), Image.NEAREST)))
        rows.append(row)
    if len(found) > most:
        say(f"Showing the weakest {most} of {len(found)}.")
    page(rows, out)


def beside(sizes, other, only, out):
    """Each element twice as large, in two runs: how it was drawn in one and in the other. Shows what no check can: weight, edges, spacing."""
    rows, seen = [], set()
    for size in sizes:
        for path in sorted(size.glob("*.json")):
            name, twin = path.stem, other / size.name / path.name
            if (only and name not in only) or not twin.exists() or not (size / f"{name}.on.png").exists():
                continue
            one, two = (Image.open(folder / f"{name}.on.png").convert("RGB") for folder in (size, twin.parent))
            boxes = [{e["id"]: e["box"] for e in json.loads(p.read_text(encoding="utf-8"))["elements"]} for p in (path, twin)]
            for element in boxes[0].keys() & boxes[1].keys() - (set() if only else seen):
                seen.add(element)
                x, y, w, h = boxes[0][element]
                if w * h > one.width * one.height / 4:
                    continue  # A whole map tells nothing at this size.
                part = tuple(round(v) for v in (x - 12, y - 12, x + w + 12, y + h + 12))
                rows.append((element, name, [(f"{element}  {name}  {title}", picture.crop(part).resize((2 * (part[2] - part[0]), 2 * (part[3] - part[1])), Image.LANCZOS))
                                             for title, picture in ((size.parent.name, one), (other.name, two))]))
    if not rows:
        raise Stop("No moment that both runs have at the same size.")
    page([row for _, _, row in sorted(rows, key=lambda r: r[:2])], out)
