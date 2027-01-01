"""Where a layout puts its regions on a screen of any size. mock.js does the same sums in the browser."""

ACROSS = {"left": 0, "right": 1}
DOWN = {"top": 0, "bottom": 1}


def ratio(text):
    w, h = str(text).split(":")
    return float(w) / float(h)


def stage(layout, width, height):
    """Scale, and the area the interface uses: x, width and height in layout units."""
    bw, bh = layout.get("base") or [1920, 1080]
    mode = layout.get("scale", "smallest")
    scale = {"height": height / bh, "width": width / bw, "none": 1.0}.get(mode, min(width / bw, height / bh))
    scale *= layout.get("zoom", 1)  # Larger for a player who asked for it.
    w, h = width / scale, height / scale
    use = min(w, h * ratio(layout["centred"])) if layout.get("centred") else w
    return scale, (w - use) / 2, use, h


def region_box(layout, region, width, height, point=None):
    """The most a region may take, in picture pixels: x, y, width, height. None when it needs a point in the world."""
    scale, left, sw, sh = stage(layout, width, height)
    safe = layout.get("safe", 0)
    w, h = region.get("size") or ["fill", "fill"]
    w = sw - 2 * safe if w == "fill" else w
    h = sh - 2 * safe if h == "fill" else h
    dx, dy = region.get("offset") or [0, 0]
    at = str(region.get("at", "centre"))
    if at == "world":
        if not point:
            return None
        side = region.get("side", "right")
        px, py = point[0] / scale - left, point[1] / scale
        x = px + dx if side == "right" else px - w - dx if side == "left" else px - w / 2 + dx
        y = py + dy if side == "below" else py - h - dy if side == "above" else py - h / 2 + dy
        x, y = min(max(x, safe), sw - safe - w), min(max(y, safe), sh - safe - h)
    else:
        ax = next((v for k, v in ACROSS.items() if k in at), 0.5)
        ay = next((v for k, v in DOWN.items() if k in at), 0.5)
        x, y = safe + (sw - 2 * safe - w) * ax + dx, safe + (sh - 2 * safe - h) * ay + dy
    return [(x + left) * scale, y * scale, w * scale, h * scale]


def clear_box(layout, width, height):
    clear = layout.get("clear")
    if not clear:
        return None
    clear = clear if isinstance(clear, dict) else {"size": clear}
    return region_box({**layout, "zoom": 1}, {"at": "centre", "size": clear["size"], "offset": clear.get("offset")}, width, height)


def world_point(moment, name, width, height):
    """A point given as fractions of the frame picture, on a screen that shows the middle of that picture."""
    point = (moment.get("world") or {}).get(name)
    if not point:
        return None
    pw, ph = moment.get("frame_size") or (width, height)
    fit = max(width / pw, height / ph)
    return [(width - pw * fit) / 2 + point[0] * pw * fit, (height - ph * fit) / 2 + point[1] * ph * fit]


def overlap(a, b):
    w = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    h = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return w * h if min(w, h) > 2 else 0  # Less is rounding.


def beyond(box, limit):
    """How far a box reaches outside another, in pixels."""
    return max(limit[0] - box[0], limit[1] - box[1], box[0] + box[2] - limit[0] - limit[2],
               box[1] + box[3] - limit[1] - limit[3])
