"""How readable an interface is in the pictures of its moments.

For every moment it compares the picture with the interface shown to the same frame with it hidden:
  covered   how much of the view the interface changes, and how much of the middle of the view
  contrast  each text against what is really behind it: typical, and in its worst stretch
  size      the height of each text in picture pixels
  cut       text that does not fit its box, or reaches outside the screen or its panel

The limits come from the Xbox Accessibility Guidelines 101 and 102 for a PC: letters 18 pixels high
at 1080p, contrast 4.5, or 3 for letters twice that high. They are where to look first, not a verdict.
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

MIN_HEIGHT = 18 / 1080
LARGE_HEIGHT = 36 / 1080
CONTRAST, CONTRAST_LARGE = 4.5, 3.0
CELL = 4  # Drawn text is gathered on a grid this coarse. Gaps of up to three cells join words into a line.


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.int16)


def luminance(rgb):
    c = np.asarray(rgb, dtype=np.float64) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c @ np.array([0.2126, 0.7152, 0.0722])


def contrast(a, b):
    return (np.maximum(a, b) + 0.05) / (np.minimum(a, b) + 0.05)


def grow(mask, pixels):
    image = Image.fromarray(mask.astype(np.uint8) * 255)
    return np.asarray(image.filter(ImageFilter.MaxFilter(2 * pixels + 1))) > 0


def pieces(mask):
    """Boxes around groups of nearby pixels, as x, y, width, height."""
    h, w = mask.shape
    rows, columns = -(-h // CELL), -(-w // CELL)
    cells = np.zeros((rows * CELL, columns * CELL), bool)
    cells[:h, :w] = mask
    cells = cells.reshape(rows, CELL, columns, CELL).any((1, 3))
    left = {(int(y), int(x)) for y, x in zip(*np.nonzero(cells))}
    boxes = []
    while left:
        group = [left.pop()]
        for y, x in group:
            for near in [(y + j, x + i) for j in (-1, 0, 1) for i in range(-3, 4)]:
                if near in left:
                    left.remove(near)
                    group.append(near)
        ys, xs = [y for y, _ in group], [x for _, x in group]
        y0, y1 = min(ys) * CELL, min((max(ys) + 1) * CELL, h)
        x0, x1 = min(xs) * CELL, min((max(xs) + 1) * CELL, w)
        inside = np.nonzero(mask[y0:y1, x0:x1])
        boxes.append((x0 + int(inside[1].min()), y0 + int(inside[0].min()),
                      int(np.ptp(inside[1])) + 1, int(np.ptp(inside[0])) + 1))
    return boxes


def against_background(on, changed, box, color, height):
    """Contrast of one text with the pixels right around its letters, or None if it has no pixels."""
    near = max(1, round(height / 18))
    far = near + 2
    x, y, w, h = box
    x0, y0 = max(0, int(x) - far), max(0, int(y) - far)
    x1, y1 = min(on.shape[1], int(x + w) + far + 1), min(on.shape[0], int(y + h) + far + 1)
    part = on[y0:y1, x0:x1]
    letters = (np.abs(part - np.array(color)).max(2) < 48) & changed[y0:y1, x0:x1]
    own = np.zeros_like(letters)  # Only inside its own box: the edge of a darker word beside it can have the same colour.
    own[max(0, int(y)) - y0:int(np.ceil(y + h)) - y0, max(0, int(x)) - x0:int(np.ceil(x + w)) - x0] = True
    letters &= own
    if letters.sum() < 6:
        return None
    around = grow(letters, far) & ~grow(letters, near)
    if not around.any():
        return None
    ratio = contrast(luminance(part), luminance(color))
    # The worst stretch, about two letters wide: one flower behind one number is enough to lose it.
    step = max(8, int(height))
    stretches = []
    for start in range(0, part.shape[1], step):
        band = around[:, start:start + step]
        if letters[:, start:start + step].sum() >= 4 and band.sum() >= 12:
            stretches.append((float(np.median(ratio[:, start:start + step][band])), x0 + start))
    typical = float(np.median(ratio[around]))
    worst, at = min(stretches) if stretches else (typical, x0)
    return {"typical": round(typical, 2), "worst": round(min(worst, typical), 2), "worst_x": at}


def measure(folder, name):
    record = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
    on, off = (load(folder / f"{name}.{k}.png") for k in ("on", "off"))
    again = load(folder / f"{name}.off2.png") if (folder / f"{name}.off2.png").exists() else off
    height, width = on.shape[:2]
    moving = np.abs(off - again).max(2)
    # Faint noise everywhere raises the limit. Things that really move are left out below instead.
    limit = min(24, max(4, 2 * int(np.percentile(moving, 99.9))))
    changed = (np.abs(on - off).max(2) > limit) & (moving <= limit)
    middle = changed[height // 3:2 * height // 3, width // 3:2 * width // 3]
    result = {"moment": name, "light": record.get("light", ""), "about": record.get("about", ""), "size": [width, height],
              "covered": round(100 * float(changed.mean()), 1), "covered_middle": round(100 * float(middle.mean()), 1),
              "world_moved": round(100 * float((moving > limit).mean()), 2), "drawings": 0, "texts": []}

    unread = changed.copy()
    for text in record.get("texts") or []:
        x, y, w, h = text["box"]
        around = np.s_[max(0, int(y) - 2):int(y + h) + 3, max(0, int(x) - 2):int(x + w) + 3]
        unread[around] = False
        color = np.array(text["color"][:3], float)
        if text.get("alpha", 1) < 1 and w >= 1 and h >= 1:  # See-through letters: what they really look like here.
            behind = np.median(on[max(0, int(y)):int(y + h) + 1, max(0, int(x)):int(x + w) + 1].reshape(-1, 3), axis=0)
            color = text["alpha"] * color + (1 - text["alpha"]) * behind
        found = against_background(on, changed, text["box"], color, text["height"])
        entry = {"text": text["text"], "where": text.get("path") or text.get("element"), "box": [round(v) for v in text["box"]],
                 "height": round(text["height"], 1), "contrast": found, "problems": []}
        if text["height"] < MIN_HEIGHT * height - 0.5:
            entry["problems"].append("small")
        if text.get("cut"):
            entry["problems"].append("cut")
        if text.get("outside"):
            entry["problems"].append("partly outside")
        if not found:
            entry["problems"].append("no letters found in its colour" if changed[around].any() else "can't be seen")
        judge(entry, text["height"], height)
        result["texts"].append(entry)

    if record.get("inks"):
        inks = np.array(record.get("inks"))
        away = np.stack([np.abs(on - ink).max(2) for ink in inks])
        nearest = away.argmin(0)
        mask = unread & (away.min(0) < 32)
        for box in pieces(mask):
            x, y, w, h = box
            part = mask[y:y + h, x:x + w]
            if h < 5 or w < h or h > height / 20 or part.mean() > 0.7:
                continue  # Specks, drawings, panels and bars.
            strokes = (part[:, 1:] & ~part[:, :-1]).sum(1).mean() / (w / h)
            flat = (away.min(0)[y:y + h, x:x + w][part] < 8).mean()
            if w < 4 * h and strokes < 0.95 and flat < 0.05:
                result["drawings"] += 1  # A short shape of few strokes and mixed colour: most likely an icon.
                continue
            ink = inks[np.bincount(nearest[y:y + h, x:x + w][part]).argmax()]
            found = against_background(on, changed, box, ink, h * 1.3)
            if found:
                entry = {"text": None, "where": "drawn in #%02x%02x%02x" % tuple(ink), "box": list(box),
                         "height": None, "contrast": found, "problems": []}
                judge(entry, h * 1.3, height)
                result["texts"].append(entry)
    result["drawn_not_measured"] = bool(unread.mean() > 0.001 and not record.get("inks") and not record.get("texts"))
    result["texts"].sort(key=lambda t: t["contrast"]["worst"] if t["contrast"] else 0)
    return result


def judge(entry, letters, height):
    needed = CONTRAST_LARGE if letters >= LARGE_HEIGHT * height else CONTRAST
    if entry["contrast"] and entry["contrast"]["worst"] < needed:
        entry["problems"].insert(0, "weak" if entry["contrast"]["typical"] >= needed else "weak throughout")


def show(result, everything):
    print("\n%s  (%s)  %s" % (result["moment"], result["light"] or "no light given", result["about"]))
    print("  covers %.1f%% of the view, and %.1f%% of its middle third both ways" % (result["covered"], result["covered_middle"]))
    if result["world_moved"] > 0.5:
        print("  the world moved in %.1f%% of the picture between frames; those pixels are left out" % result["world_moved"])
    if result["drawn_not_measured"]:
        print("  part of the interface has no text listed: give its letter colours in `inks` to measure it")
    listed = [t for t in result["texts"] if everything or t["problems"]]
    for t in listed:
        ratio = "%5.1f typical %5.1f worst" % (t["contrast"]["typical"], t["contrast"]["worst"]) if t["contrast"] else " " * 27
        print("  %s  %-16s at %4d,%-4d %s  %s" % (ratio, ", ".join(t["problems"]) or "fine", t["box"][0], t["box"][1],
              "%2.0f px" % t["height"] if t["height"] else "     ", t["text"] or t["where"]))
    print("  %d of %d texts have a problem" % (sum(bool(t["problems"]) for t in result["texts"]), len(result["texts"]))
          + (". %d shapes left out as drawings" % result["drawings"] if result["drawings"] else ""))


def folder(path):
    """Measure every moment in one size folder, and keep the numbers beside the pictures. Unchanged pictures aren't measured twice by the same version of this file."""
    names = sorted(p.stem for p in path.glob("*.json") if (path / f"{p.stem}.on.png").exists())
    seen = [Path(__file__), *sorted(path.glob("*.png")), *(path / f"{name}.json" for name in names)]
    key, known = " ".join(f"{p.name}:{p.stat().st_mtime_ns}:{p.stat().st_size}" for p in [Path(__file__), *seen]), path / "measured"
    if known.exists() and (path / "measure.json").exists() and known.read_text(encoding="utf-8") == key:
        return json.loads((path / "measure.json").read_text(encoding="utf-8"))
    results = [measure(path, name) for name in names]
    (path / "measure.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    known.write_text(key, encoding="utf-8")
    return results
