"""Make the pictures of the README again, from the example's own captures. Shoot them first, as examples/fairweather/README.md says.

kiln.webp is not made here. It shows a second small game, which was used to test the guides and is not in this repository.
kit.webp is not made here either. It is a part of the page that `kit hud` writes, from a copy of the example."""

from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "examples" / "fairweather" / ".snowproof" / "runs"


def shot(surface, variant, moment, size="1920x1080"):
    return Image.open(RUNS / surface / variant / size / f"{moment}.on.png").convert("RGB")


def save(picture, name, width=1600):
    picture = picture.resize((width, round(picture.height * width / picture.width)), Image.LANCZOS)
    picture.save(HERE / "images" / f"{name}.webp", quality=88, method=6)
    print(name, picture.size, (HERE / "images" / f"{name}.webp").stat().st_size // 1024, "KB")


def rows(pictures, gap=14):
    width, height = pictures[0].size
    sheet = Image.new("RGB", (width, len(pictures) * height + (len(pictures) - 1) * gap), "white")
    for i, picture in enumerate(pictures):
        sheet.paste(picture, (0, i * (height + gap)))
    return sheet


save(shot("hud", "game", "mooring.slow-enough"), "landing")
save(shot("hud", "grey", "torn.torn"), "layout", 1200)
save(shot("hud", "airmail", "torn.torn"), "art", 1200)
save(rows([shot("hud", look, "torn.torn").crop((330, 690, 1590, 1064)) for look in ("airmail", "signal", "barometer")]), "looks", 1260)
save(shot("chart", "game", "planning.late"), "chart")
save(rows([shot("hud", way, "torn.torn").crop((300, 694, 1620, 1064)) for way in ("airmail+gamepad", "game+german", "game+large")]), "settings", 1320)
