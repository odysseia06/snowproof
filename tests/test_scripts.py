"""Run with: python -m unittest discover tests

The pictures are drawn here, so the right answers are known. They are also a check that the format
in reference/other-engines.md is enough for the scripts.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCRIPTS = Path(__file__).parent.parent / "skills" / "snowproof" / "scripts"
WIDTH, HEIGHT = 1280, 720


def run(script, *args):
    return subprocess.run([sys.executable, "-B", SCRIPTS / script, *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")


class Captures(unittest.TestCase):
    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary.cleanup)
        self.root = Path(self._temporary.name)
        self.folder = self.root / f"{WIDTH}x{HEIGHT}"
        self.folder.mkdir()

    def capture(self, name, ground, texts, inks=(), listed=True, moving=None):
        """texts: (words, x, y, size, colour, extra fields). Draws them on a plain ground."""
        off = Image.new("RGB", (WIDTH, HEIGHT), ground)
        on, again = off.copy(), off.copy()
        if moving:
            ImageDraw.Draw(again).rectangle(moving, fill=(255, 0, 0))
        draw, entries = ImageDraw.Draw(on), []
        for words, x, y, size, color, extra in texts:
            font = ImageFont.load_default(size)
            box = draw.textbbox((x, y), words, font=font)
            draw.text((x, y), words, color, font)
            entries.append({"path": words, "text": words, "box": [box[0], box[1], box[2] - box[0], box[3] - box[1]],
                            "height": size * 1.3, "color": [*color, 255], "cut": False, "outside": False, **extra})
        for kind, picture in (("on", on), ("off", off), ("off2", again)):
            picture.save(self.folder / f"{name}.{kind}.png")
        (self.folder / f"{name}.json").write_text(json.dumps({
            "moment": name, "light": "test", "about": name, "size": [WIDTH, HEIGHT],
            "inks": [list(i) for i in inks], "texts": entries if listed else []}), encoding="utf-8")

    def measured(self):
        done = run("measure.py", self.folder)
        self.assertEqual(done.returncode, 0, done.stderr)
        return {r["moment"]: r for r in json.loads((self.folder / "measure.json").read_text(encoding="utf-8"))}

    def test_contrast(self):
        pale = (242, 245, 242)
        self.capture("snow", (232, 236, 240), [("Bind the wound", 100, 600, 22, pale, {})])
        self.capture("white", (241, 244, 243), [("Bind the wound", 100, 600, 22, pale, {})])
        self.capture("night", (10, 14, 22), [("Bind the wound", 100, 600, 22, pale, {})])
        found = self.measured()
        self.assertEqual(found["snow"]["texts"][0]["problems"], ["weak throughout"])
        self.assertLess(found["snow"]["texts"][0]["contrast"]["worst"], 1.2)
        self.assertEqual(found["white"]["texts"][0]["problems"], ["can't be seen"])
        self.assertEqual(found["night"]["texts"][0]["problems"], [])
        self.assertGreater(found["night"]["texts"][0]["contrast"]["worst"], 14)

    def test_worst_stretch(self):
        self.capture("flower", (20, 40, 20), [("A long line of words", 100, 600, 22, (242, 245, 242), {})])
        for kind in ("on", "off", "off2"):  # A pale flower behind a part of the line.
            path = self.folder / f"flower.{kind}.png"
            picture = np.array(Image.open(path))
            patch = picture[590:640, 180:230]
            patch[(np.abs(patch.astype(int) - [20, 40, 20]).max(2) < 30)] = [225, 225, 225]
            Image.fromarray(picture).save(path)
        text = self.measured()["flower"]["texts"][0]
        self.assertEqual(text["problems"], ["weak"])
        self.assertGreater(text["contrast"]["typical"], 4.5)

    def test_size_and_fit(self):
        black, white = (0, 0, 0), (255, 255, 255)
        self.capture("fit", white, [("Tiny", 100, 100, 7, black, {}), ("Cut", 100, 200, 22, black, {"cut": True}),
                                    ("Edge", 100, 300, 22, black, {"outside": True}), ("Fine", 100, 400, 22, black, {})])
        found = {t["text"]: t["problems"] for t in self.measured()["fit"]["texts"]}
        self.assertIn("small", found["Tiny"])
        self.assertEqual((found["Cut"], found["Edge"], found["Fine"]), (["cut"], ["partly outside"], []))

    def test_drawn_text(self):
        pale = (242, 245, 242)
        self.capture("drawn", (240, 243, 246), [("72 bpm and falling", 100, 600, 22, (200, 205, 200), {})],
                     inks=[(200, 205, 200)], listed=False)
        self.capture("unlisted", (20, 20, 20), [("72 bpm and falling, and a long line more", 100, 600, 40, pale, {})], listed=False)
        found = self.measured()
        self.assertEqual(found["drawn"]["texts"][0]["problems"], ["weak throughout"])
        self.assertIsNone(found["drawn"]["texts"][0]["text"])
        self.assertTrue(found["unlisted"]["drawn_not_measured"])

    def test_coverage_leaves_out_what_moved(self):
        self.capture("panel", (20, 20, 20), [], moving=(0, 0, 200, 200))
        path = self.folder / "panel.on.png"
        picture = Image.open(path)
        draw = ImageDraw.Draw(picture)
        draw.rectangle((WIDTH // 3, HEIGHT // 3, 2 * WIDTH // 3, 2 * HEIGHT // 3), fill=(90, 90, 90))
        draw.rectangle((0, 0, 100, 100), fill=(0, 255, 0))
        picture.save(path)
        found = self.measured()["panel"]
        self.assertAlmostEqual(found["covered"], 100 / 9, delta=0.3)
        self.assertGreater(found["covered_middle"], 98)
        self.assertGreater(found["world_moved"], 3)

    def test_sheets(self):
        self.capture("snow", (240, 243, 246), [("Bind the wound", 100, 600, 22, (242, 245, 242), {})])
        self.assertIn("Run measure.py", run("sheet.py", self.root, "--weak").stderr)
        self.measured()
        for arguments, file in ([], "sheet.jpg"), (["--weak"], "weak.png"), (["--gray", "--out", self.root / "gray.jpg"], "gray.jpg"):
            done = run("sheet.py", self.root, *arguments)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertTrue((self.root / file).exists())
        again = run("measure.py", self.root)  # The whole folder, with the sheets in it.
        self.assertEqual(again.returncode, 0, again.stderr)

    def test_empty_folder(self):
        done = run("measure.py", self.folder)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("No captures", done.stderr)


if __name__ == "__main__":
    unittest.main()
