"""Put captured pictures on one page to look at together.

    python sheet.py <folder> [--only name,name] [--gray] [--out sheet.jpg]
    python sheet.py <folder> --weak [--out weak.png]

<folder> holds one folder per size, as capture.gd leaves it. The first form makes a grid: a row for
each moment, a column for each size. --gray shows whether meaning survives without colour. The
second form enlarges the weakest texts that measure.py found, each beside the same spot with the
interface hidden. Needs Pillow.
"""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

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
    print(f"{out}  {width}x{height}")


def grid(sizes, only, gray, out):
    names = list(dict.fromkeys(p.stem for s in sizes for p in sorted(s.glob("*.json")) if p.stem != "measure"))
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
                light = json.loads((size / f"{name}.json").read_text(encoding="utf-8"))["light"]
                row.append((f"{name}  {size.name}  {light}", picture))
        if row:
            rows.append(row)
    if not rows:
        sys.exit("No pictures to show.")
    page(rows, out)


def weak(sizes, only, out, most=14):
    found = []
    for size in sizes:
        file = size / "measure.json"
        if not file.exists():
            sys.exit(f"Run measure.py on {size} first.")
        for result in json.loads(file.read_text(encoding="utf-8")):
            if only and result["moment"] not in only:
                continue
            for text in result["texts"]:
                if text["problems"]:
                    found.append((text["contrast"]["worst"] if text["contrast"] else 0, size, result["moment"], text))
    if not found:
        sys.exit("measure.py found no problem texts here.")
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
        print(f"Showing the weakest {most} of {len(found)}.")
    page(rows, out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--only", default="", help="moments to include, separated by commas")
    parser.add_argument("--gray", action="store_true")
    parser.add_argument("--weak", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    sizes = sorted((d for d in args.folder.iterdir() if d.is_dir() and any(d.glob("*.on.png"))),
                   key=lambda d: [int(n) for n in d.name.split("x")])
    if not sizes:
        sys.exit(f"No captures under {args.folder}. Give the folder that holds the <width>x<height> folders.")
    only = [n for n in args.only.split(",") if n]
    if args.weak:
        weak(sizes, only, args.out or args.folder / "weak.png")
    else:
        grid(sizes, only, args.gray, args.out or args.folder / "sheet.jpg")


if __name__ == "__main__":
    main()
