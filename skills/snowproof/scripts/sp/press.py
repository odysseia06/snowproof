"""Prints a picture in the game's own ink and colours, so a render, an old print and a generated scene look made by one hand."""

import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from .store import Stop, say
from .tokens import rgba

FINE = 2  # Lines are cut at twice the size and scaled down, which smooths their edges.
GREY = np.array([.3, .59, .11])


def scaled(field, width, height):
    return np.asarray(Image.fromarray(field.astype("float32")).resize((width, height), Image.BILINEAR))


def blur(field, sigma):
    height, width = field.shape
    if sigma > 3:
        small = sigma / 2
        return scaled(blur(scaled(field, max(2, round(width / small)), max(2, round(height / small))), 2), width, height)
    reach = int(np.ceil(sigma * 3))
    weights = np.exp(-np.arange(-reach, reach + 1) ** 2 / (2 * sigma ** 2)).astype("float32")
    for _ in (0, 1):  # Along the columns, then turned, along the rows.
        padded, smooth = np.pad(field.astype("float32"), [(reach, reach), (0, 0)], mode="edge"), np.zeros(field.shape, "float32")
        for i, weight in enumerate(weights / weights.sum()):
            smooth += weight * padded[i:i + field.shape[0]]
        field = smooth.T
    return field


def uneven(random, shape, size):
    """Slow noise, so lines wander the way a hand does. The same for the same picture, every time."""
    height, width = (max(3, round(n / size) + 2) for n in shape)
    field = blur(random.normal(size=(height, width)), 1)
    return scaled(field / (field.std() or 1), shape[1], shape[0])


def evened(tone, seen):
    """Half the real brightness, half its rank in the picture. Otherwise a snowfield stays empty and a cliff goes black.
    The less contrast there is, the more the brightness is left alone: a plain wall has no shadow to find."""
    low, high = np.percentile(tone[seen], [1, 99])
    much = min(1, (high - low) / .35)
    low, high = low * much, high * much + 1 - much
    tone = np.clip((tone - low) / (high - low), 0, 1)
    counts, steps = np.histogram(tone[seen], 256, (0, 1))
    rank = (np.cumsum(counts) - counts / 2) / counts.sum()
    return tone, tone + .5 * much * (np.interp(tone, (steps[1:] + steps[:-1]) / 2, rank).astype("float32") - tone)


def cut(tone, seen, gap):
    """Ink for a picture without lines of its own: strokes that swell in the dark and bend with the form, and outlines."""
    random = np.random.default_rng(1)
    height, width = tone.shape
    tone, even = evened(tone, seen)
    even = np.clip(even + (tone - blur(tone, gap * 4)) * .8, 0, 1)
    dark, form = 1 - blur(even, gap * .16), blur(even, gap * 1.6)
    across, down = np.meshgrid(np.arange(width, dtype="float32"), np.arange(height, dtype="float32"))
    edge = uneven(random, tone.shape, gap * .3) * .04
    ink = np.zeros(tone.shape, bool)
    for angle, bend, start, swell in ((-8, 9, .42, .95), (40, -6, .74, 1.1), (82, 3, .90, 1.2)):
        turn = np.deg2rad(angle)
        place = (across * np.sin(turn) + down * np.cos(turn)) / gap + bend * form + uneven(random, tone.shape, gap * 3) * .35
        ink |= np.abs(place % 1 - .5) * 2 < np.where(dark > start, np.clip((dark - start) * swell + edge, 0, .85), 0)
    fine, wide = blur(tone, gap * .12), blur(tone, gap * .28)
    steep = np.hypot(*np.gradient(blur(tone, gap * .14)))
    return ink | (fine - wide < -.022) | (steep > .9 / gap)


def apart(colour):
    """Hue counts more than brightness: a dark blue is nearer to blue than to black."""
    return np.stack([colour @ GREY * .8, (colour[..., 0] - colour[..., 1]) * 1.5, (colour[..., 1] - colour[..., 2]) * 1.3], -1).astype("float32")


def snap(colour, palette, vivid=1):
    """The nearest approved colour for every point, and how far away it is."""
    middle = colour.mean(-1, keepdims=True)
    own = apart(np.clip(middle + (colour - middle) * vivid, 0, 1))
    far = np.stack([((own - apart(p)) ** 2).sum(-1) for p in palette])
    return far.argmin(0), np.sqrt(far.min(0))


def drawn_in(colour, palette):
    """A drawing keeps its lines. Where a line meets a surface the mixed colour can look like a third one: the neighbours decide there."""
    chosen, far = snap(colour, palette)
    votes = np.stack([blur((chosen == i).astype("float32"), 1.2) for i in range(len(palette))])
    return votes.argmax(0), far


def rendered(colour, seen, palette, gap):
    ink = cut(colour @ GREY.astype("float32"), seen, gap)
    # The colour under the ink comes from beside it, or every line would get a dirty rim.
    open_ground = (blur(ink.astype("float32"), 2) < .08) + np.float32(1e-4)
    weight = blur(open_ground, gap * .3)
    fill = np.stack([blur(colour[..., i] * open_ground, gap * .3) / weight for i in range(3)], -1)
    chosen, far = snap(fill, palette[1:], vivid=1.8)
    return np.where(ink, 0, chosen + 1), far


def picture(image, palette, size, gap=6, drawn=False):
    """`palette` has the ink first. Returns the print, how much each colour covers, and how much had no approved colour near it."""
    fine = image.convert("RGBA").resize((size[0] * FINE, size[1] * FINE), Image.LANCZOS)
    whole = np.asarray(fine, dtype="float32") / 255
    cover, paper = whole[..., 3], palette[-1]
    seen, cut_out = cover > .5, cover.min() < .5
    colour = whole[..., :3] * cover[..., None] + paper * (1 - cover[..., None])
    if not seen.any():
        raise Stop("The picture is empty: nothing in it is opaque.")
    if drawn:
        chosen, far = drawn_in(colour, palette)
    else:
        chosen, far = rendered(colour, seen, palette, gap * FINE)
        if cut_out:  # It gets its outline from its own edge.
            chosen = np.where(seen & (blur(cover, gap * FINE * .4) < .85), 0, chosen)
    flat = np.concatenate([palette[chosen], (cover if cut_out else np.ones_like(cover))[..., None]], -1)
    result = Image.fromarray((flat * 255).round().astype("uint8")).resize(size, Image.BOX)
    shares = np.bincount(chosen[seen], minlength=len(palette)) / seen.sum()
    plain = seen & (chosen > 0)
    return result if cut_out else result.convert("RGB"), shares, float((far[plain] > .3).mean()) if plain.any() else 0.


def run(project, source, out, colours=None, gap=6, drawn=False, size=None):
    known = {str(n): rgba(v) for g in ("colours", "colors") for n, v in (project.shared.tokens.get(g) or {}).items() if rgba(v)}
    missing = [c for c in colours or [] if c not in known]
    if missing:
        raise Stop(f"ui/shared/tokens.yaml has no colour named {', '.join(missing)}. It has: {', '.join(known) or 'none yet'}")
    names = list(dict.fromkeys(colours or known))
    if len(names) < 2:
        raise Stop("Printing needs an ink and at least one more colour in ui/shared/tokens.yaml.")
    if not 3 <= gap <= 40:
        raise Stop("--lines is the distance between two lines in pixels, from 3 to 40.")
    target = project.root / out
    if target.suffix.lower() not in (".png", ".webp"):
        raise Stop("--out has to end in .png or .webp. JPEG would smear the lines.")
    if target.exists() and target.resolve() == Path(source).resolve():
        raise Stop("--out would replace the original. Keep it, and give the print another name.")
    try:
        image = Image.open(source)
        image.load()
    except (OSError, ValueError) as error:
        raise Stop(f"{source} can't be read as a picture: {error}")
    width, height = image.size
    if size:
        found = re.fullmatch(r"(\d+)x(\d+)", size)
        if not found:
            raise Stop("--size is the size on screen, such as 820x600.")
        width, height = map(int, found.groups())
    if not (16 <= min(width, height) and max(width, height) <= 4096):
        raise Stop(f"{width}x{height} can't be printed. Give the size on screen with --size, from 16 to 4096 pixels a side.")
    small = width > image.width or height > image.height
    image = ImageOps.fit(image.convert("RGBA"), (width * FINE, height * FINE), Image.LANCZOS)
    names.sort(key=lambda n: np.dot(known[n][:3], GREY))  # The darkest is the ink.
    palette = np.array([known[n][:3] for n in names], dtype="float32") / 255
    result, shares, strange = picture(image, palette, (width, height), gap, drawn)
    target.parent.mkdir(parents=True, exist_ok=True)
    result.save(target, **({"lossless": True} if target.suffix.lower() == ".webp" else {}))
    say(f"{out}   {result.width}x{result.height}   " + ("its own lines kept" if drawn else f"a line every {gap:g} px")
        + "   " + ", ".join(f"{n} {s:.0%}" for s, n in sorted(zip(shares, names), reverse=True) if s >= .005))
    if shares[0] > .45:
        say(f"  worth a look: {shares[0]:.0%} is ink. Light the scene more, or it turns into a black patch at a glance.")
    if strange > .15:
        say(f"  worth a look: {strange:.0%} had no approved colour near it. Change the picture, or ask the owner for one more colour.")
    if small:
        say("  worth a look: the source is smaller than its place on screen, so fine parts are guessed.")
