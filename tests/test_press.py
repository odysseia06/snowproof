"""Printing pictures in the approved colours."""

import unittest

import numpy as np
from PIL import Image, ImageDraw

from helpers import Game

INK, BLUE, RED, PAPER = (22, 38, 74), (34, 87, 165), (195, 43, 33), (246, 238, 221)


class Press(Game):
    def setUp(self):
        super().setUp()
        colours = {"paper": PAPER, "ink": INK, "blue": BLUE, "red": RED}
        self.put("ui/shared/tokens.yaml", "colours:\n" + "".join(f'  {n}: "#{r:02x}{g:02x}{b:02x}"\n' for n, (r, g, b) in colours.items()))

    def picture(self, name, mode="RGB", ground=PAPER, draw=lambda d: None, size=(240, 160)):
        image = Image.new(mode, size, ground)
        draw(ImageDraw.Draw(image))
        image.save(self.root / name)
        return str(self.root / name)

    def printed(self, name="out.png"):
        with Image.open(self.root / name) as image:
            return image.copy()

    def test_a_drawing_keeps_its_dark_colours_and_its_lines(self):
        """Blue is dark too. It once turned into ink."""
        def draw(d):
            d.rectangle((20, 20, 100, 140), fill=(40, 92, 158), outline=(15, 25, 60), width=5)
            d.rectangle((140, 20, 220, 140), fill=(188, 50, 42))
        self.run_tool("press", self.picture("scene.png", draw=draw), "--out", "out.png", "--drawn")
        out = self.printed()
        self.assertEqual([out.getpixel(p) for p in ((60, 80), (22, 80), (180, 80), (120, 80))], [BLUE, INK, RED, PAPER])

    def test_no_third_colour_between_a_line_and_its_ground(self):
        scene = Image.open(self.picture("scene.png", size=(960, 640), draw=lambda d: d.ellipse((160, 80, 800, 560), outline=INK, width=24)))
        scene.resize((240, 160), Image.LANCZOS).save(self.root / "soft.png")
        said = self.run_tool("press", str(self.root / "soft.png"), "--out", "out.png", "--drawn")
        self.assertNotIn("blue", said)
        self.assertNotIn("red", said)

    def test_a_render_gets_more_ink_in_the_dark(self):
        ramp = np.tile(np.linspace(20, 250, 240), (160, 1)).astype("uint8")
        Image.fromarray(ramp).convert("RGB").save(self.root / "ramp.png")
        self.run_tool("press", str(self.root / "ramp.png"), "--out", "a.png", "--colours", "ink,paper")
        self.run_tool("press", str(self.root / "ramp.png"), "--out", "b.png", "--colours", "ink,paper")
        a = np.asarray(self.printed("a.png").convert("L"), dtype=float)
        self.assertLess(a[:, :60].mean() + 60, a[:, 180:].mean())
        self.assertTrue((a == np.asarray(self.printed("b.png").convert("L"))).all(), "the same picture has to print the same way twice")

    def test_a_cut_out_stays_cut_out_and_gets_an_outline(self):
        source = self.picture("icon.png", "RGBA", (0, 0, 0, 0), lambda d: d.rectangle((60, 40, 180, 120), fill=(*PAPER, 255)))
        self.run_tool("press", source, "--out", "out.png")
        out = self.printed()
        self.assertEqual(out.getpixel((10, 10))[3], 0)
        self.assertEqual(out.getpixel((120, 80)), (*PAPER, 255))
        self.assertEqual(out.getpixel((61, 80))[:3], INK)

    def test_a_plain_wall_gets_no_strokes(self):
        self.run_tool("press", self.picture("wall.png", ground=(200, 196, 185)), "--out", "out.png")
        self.assertEqual(self.printed().getcolors(), [(240 * 160, PAPER)])

    def test_size_and_warnings(self):
        green = self.picture("green.png", ground=(40, 200, 60))
        said = self.run_tool("press", green, "--out", "art/out.webp", "--drawn", "--size", "300x300")
        self.assertEqual(self.printed("art/out.webp").size, (300, 300))
        self.assertIn("no approved colour near it", said)
        self.assertIn("smaller than its place", said)

    def test_what_it_refuses(self):
        scene = self.picture("scene.png")
        before = (self.root / "scene.png").read_bytes()
        for words, reason in ((("--out", "scene.png"), "replace the original"), (("--out", "a.jpg"), ".png or .webp"), (("--out", "a.png", "--colours", "ink,gold"), "no colour named gold"),
                              (("--out", "a.png", "--colours", "ink"), "at least one more"), (("--out", "a.png", "--size", "big"), "820x600"), (("--out", "a.png", "--size", "9000x50"), "4096"),
                              (("--out", "a.png", "--lines", "1"), "from 3 to 40")):
            self.assertIn(reason, self.run_tool("press", scene, *words, code=1))
        empty = self.picture("empty.png", "RGBA", (0, 0, 0, 0))
        self.assertIn("nothing in it is opaque", self.run_tool("press", empty, "--out", "a.png", code=1))
        self.assertIn("can't be read", self.run_tool("press", str(self.root / "game.py"), "--out", "a.png", code=1))
        self.assertEqual((self.root / "scene.png").read_bytes(), before)
        self.assertFalse((self.root / "a.png").exists())


if __name__ == "__main__":
    unittest.main()
