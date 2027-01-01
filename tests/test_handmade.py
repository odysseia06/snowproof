"""A look made of finished pictures: what the artist gets, what is checked, how it is drawn, and what an approval keeps."""

import json
import unittest

from PIL import Image, ImageDraw

from helpers import Game

SHEET = """\
pictures: art/hud
scale: 2
elements:
  water:
    size: [200, 80]
    fill: {from: left, of: 4, between: [20, 180]}
    words:
      1: {at: [20, 10, 160, 40], colour: {normal: "{ink}", low: "{paper}"}}
      label: {text: Water, at: [20, 50, 160, 20]}
  strain:
    size: [240, 80]
    slice: [20, 20, 20, 80]
    words:
      key: {at: [10, 10, 60, 60], align: centre}
      1: {at: [80, 10, 140, 34], size: 24}
      reason: {at: [80, 46, 140, 24], size: 18}
"""
PAGE = ".snowproof/mocks/hud/handmade"
RED, BLUE = (200, 30, 30, 255), (30, 60, 200, 255)


class Handmade(Game):
    def setUp(self):
        super().setUp()
        self.put(f"{PAGE}.yaml", SHEET)
        self.change("ui/hud/scenarios/stream.yaml", "water: 0 l", "water: {says: 0 l, state: low, value: 1}")
        self.change("ui/hud/scenarios/stream.yaml", "water: 2 l", "water: {says: 2 l, value: 2}")

    def draw(self, name, size, colour=BLUE, corner=0):
        """A filled plate. `corner` leaves that much transparent at each edge."""
        path = self.root / "art/hud" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        picture = Image.new("RGBA", size, (0, 0, 0, 0))
        ImageDraw.Draw(picture).rectangle((corner, corner, size[0] - corner - 1, size[1] - corner - 1), fill=colour)
        picture.save(path)

    def draw_all(self):
        for name, size, colour in (("water.png", (400, 160), BLUE), ("water.low.png", (400, 160), RED), ("water.full.png", (400, 160), RED), ("strain.png", (480, 160), BLUE), ("strain.blocked.png", (480, 160), RED)):
            self.draw(name, size, colour)

    def use_it(self):
        self.change("ui/hud/art.md", "surface: hud\n", f"surface: hud\nmock: {PAGE}.html\n")

    def grey_run(self):
        """What `shoot hud --mock grey` leaves behind, without a browser."""
        folder = self.root / ".snowproof/runs/hud/grey/1920x1080"
        for moment in ("stream.no-cloth", "stream.ready", "stream.full"):
            self.put(f".snowproof/runs/hud/grey/1920x1080/{moment}.json", json.dumps(self.record(moment, **({"strain": None} if moment == "stream.full" else {}))))
            for kind in ("on", "off"):
                Image.new("RGB", (1920, 1080), "grey").save(folder / f"{moment}.{kind}.png")


class Kit(Handmade):
    def test_the_first_sheet_comes_from_the_layout_and_works_at_once(self):
        (self.root / f"{PAGE}.yaml").unlink()
        self.grey_run()
        self.put(".snowproof/.gitignore", "runs/\n")
        self.assertIn("Say where the finished pictures go", self.run_tool("kit", "hud", code=1))
        said = self.run_tool("kit", "hud", "--pictures", "art\\hud/")
        sheet = self.project().sheets("hud")[0]
        self.assertEqual((sheet.data["pictures"], sheet.elements["water"]["size"], list(sheet.elements["strain"]["words"])), ("art/hud", [420, 110], ["key", 1, "reason"]))
        self.assertRegex(said, r"draw   water\.low\.png +840x220")
        self.assertRegex(said, r"draw   strain\.blocked\.png")
        self.assertIn("0 of 4 pictures", said)
        self.assertNotIn("Wrong\n", self.run_tool("check", code=None))
        self.assertEqual((self.root / ".snowproof/.gitignore").read_text(encoding="utf-8"), "runs/\nkit/\n")
        self.assertIn("is there already", self.run_tool("kit", "hud", "--pictures", "elsewhere", code=1))

    def test_the_folder_says_what_to_draw(self):
        self.grey_run()
        self.draw("water.png", (400, 160))
        self.put("ui/shared/direction.md", "# Direction\nLike a wet label.\n")
        self.put(".snowproof/config.yaml", "design: ui\nengine: dotnet\nsizes: [1920x1080]\nkeys: {use: E}\nsettings: {german: {words: de.json}}\n")
        self.put("de.json", '{"Strain the water": "Das Wasser durch das Tuch seihen", "Water": "Trinkwasser"}')
        self.assertIn("1 of 5 pictures", self.run_tool("kit", "hud"))
        out = self.root / ".snowproof/kit/hud/handmade"
        page = (out / "kit.html").read_text(encoding="utf-8")
        for text in ("Like a wet label.", "How much can I still drink?", "400 × 160 px", "Das Wasser durch das Tuch seihen", "Needs a cloth", "Trinkwasser", "water.full.png", "When it is refused.", "#101010"):
            self.assertIn(text, page)
        self.assertNotIn("%", page.split("</style>")[1].replace("100%", ""))  # No mark was left unfilled.
        with Image.open(out / "templates/strain.template.png") as canvas:
            self.assertEqual((canvas.size, canvas.getpixel((300, 75))[3], canvas.getpixel((470, 150))[3]), ((480, 160), 46, 0))  # A place for words, and free ground.
        self.assertTrue((out / "moments/stream.ready.off.jpg").exists())
        self.assertTrue((out / "now/strain.blocked.jpg").exists())

    def test_a_drawing_in_the_kit_is_never_thrown_away(self):
        self.grey_run()
        self.run_tool("kit", "hud")
        self.run_tool("kit", "hud")  # Nobody touched it, so it can be made again.
        out = self.root / ".snowproof/kit/hud/handmade"
        Image.new("RGBA", (400, 160), BLUE).save(out / "templates/water.template.png")
        Image.new("RGBA", (400, 160), BLUE).save(out / "water.png")
        before = (out / "water.png").read_bytes()
        said = self.run_tool("kit", "hud", code=1)
        self.assertIn("templates/water.template.png, water.png. Move that to art/hud/", said)
        self.assertEqual((out / "water.png").read_bytes(), before)

    def test_what_it_refuses(self):
        self.assertIn("no pictures yet. Run `shoot hud --mock grey`", self.run_tool("kit", "hud", code=1))
        self.assertIn("No surface called bag", self.run_tool("kit", "bag", code=1))
        self.assertIn("can't be the name", self.run_tool("kit", "hud", "--look", "pictures", code=1))
        (self.root / "ui/hud/layout.yaml").unlink()
        self.assertIn("Layout first", self.run_tool("kit", "hud", code=1))


class Checks(Handmade):
    def test_what_is_missing_is_named_and_only_wrong_once_it_is_the_approved_look(self):
        self.draw("water.png", (400, 160))
        said = self.run_tool("check")
        self.assertIn("not in art/hud yet: water.full, strain. Until then those elements stay grey", said)
        self.assertIn("no picture of its own for water.low,", said)
        self.use_it()
        self.assertIn("Wrong\n  .snowproof/mocks/hud/handmade.yaml: not in art/hud yet", self.run_tool("check", code=1))
        self.assertIn("1 of 5 pictures are in art/hud/", self.run_tool("status"))

    def test_mistakes_of_an_export(self):
        self.draw_all()
        self.assertIn("0 wrong, 0 worth a look", self.run_tool("check"))
        self.draw("water.png", (400, 200))
        self.draw("water.low.png", (200, 80), (255, 255, 255, 255))
        self.change(".snowproof/config.yaml", "[1920x1080]", "[1920x1080, 3840x2160]")
        (self.root / "art/hud/strain.blocked.png").rename(self.root / "art/hud/Strain_blocked.png")
        said = self.run_tool("check")
        self.assertIn("art/hud/water.png: is 400x200, but its place is 200x80: it gets squeezed", said)
        self.assertIn("art/hud/water.low.png: is 200x80. On the largest screen its place has 400x160 pixels", said)
        self.assertIn("art/hud/water.low.png: has white corners", said)
        self.assertIn("art/hud/Strain_blocked.png: is it strain.blocked.png?", said)

    def test_a_sheet_that_contradicts_the_layers(self):
        for old, new, reason in (("  water:\n", "  germs:\n", "germs has a picture, but layer 1 doesn't have it"), ("[200, 80]", "[500, 80]", "[500, 80] is larger than its region, [420, 110]"),
                                 ("at: [20, 50, 160, 20]", "at: [20, 70, 160, 20]", "word label: [20, 70, 160, 20] reaches outside the picture"), ("text: Water, ", "", "word label: use 1, 2 and so on"),
                                 ('"{ink}"', '"{gold}"', "no token gold"), ("slice: [20, 20, 20, 80]", "slice: 20\n    turn: {about: [1, 1]}", "can't be filled or turned"),
                                 ("from: left", "from: inside", "`from` should be one of"), ("    size: [240, 80]\n", "    colour: red\n", "strain: needs `size`")):
            self.put(f"{PAGE}.yaml", SHEET.replace(old, new))
            self.assertIn(reason, self.run_tool("check", code=1))

    def test_the_folder_has_to_be_in_the_game(self):
        self.put(f"{PAGE}.yaml", SHEET.replace("art/hud", "../elsewhere"))
        self.assertIn("has to be a folder inside the game", self.run_tool("check", code=1))

    def test_other_files_beside_the_mockups_are_no_sheets(self):
        self.put(".snowproof/mocks/hud/notes.yaml", "- buy paper\n")
        self.assertEqual([s.name for s in self.project().sheets("hud")], ["handmade"])


class Drawn(Handmade):
    def look(self, moment, words):
        """Shoots nothing, but asks the page that `shoot` writes."""
        from sp import shoot
        from sp.browser import Browser
        folder = shoot.prepare(self.project(), "hud")
        with Browser() as browser:
            browser.size(1920, 1080)
            shoot.load(browser, (folder / "handmade.html").as_uri() + "?bare")
            browser.run(f"window.snowproof.show('{moment}')")
            return browser.run(words)

    FACTS = """({files: [...document.images].map((i) => i.src.split("/").pop() + (i.style.clipPath || "")), words: [...document.querySelectorAll("#stage span, #stage kbd")].map((n) => n.textContent),
        wide: Object.fromEntries([...document.querySelectorAll("[data-ui]")].map((n) => [n.dataset.ui, n.getBoundingClientRect().width])), grey: [...document.querySelectorAll(".grey small")].map((n) => n.textContent),
        colour: getComputedStyle(document.querySelector(".water span") || document.body).color})"""

    def test_each_state_has_its_picture_and_the_engine_writes_the_words(self):
        self.draw_all()
        seen = self.look("stream.no-cloth", self.FACTS)
        self.assertEqual(seen["files"], ["water.low.png", "water.full.pnginset(0px 140px 0px 0px)", "strain.blocked.png"])
        self.assertEqual(seen["words"], ["0 l", "Water", "E", "Strain the water", "Needs a cloth"])
        self.assertEqual((seen["colour"], seen["wide"]["hud.water"]), ("rgb(240, 240, 240)", 200))
        self.assertGreater(seen["wide"]["hud.strain"], 250)  # It stretched with its words.

    def test_what_nobody_has_drawn_stays_grey(self):
        self.draw("water.png", (400, 160))
        seen = self.look("stream.ready", self.FACTS)
        self.assertEqual((seen["files"], seen["grey"]), (["water.png"], ["strain"]))

    def test_a_sheet_that_is_still_being_written_stops_only_its_own_look(self):
        from sp import shoot
        from sp.store import Stop
        self.put(f"{PAGE}.yaml", SHEET.replace("at: [20, 10, 160, 40], ", ""))
        folder = shoot.prepare(self.project(), "hud", ["grey"])
        self.assertNotIn('"sheets"', (folder / "data.js").read_text(encoding="utf-8"))
        with self.assertRaisesRegex(Stop, r"handmade.yaml:4: water, word 1: needs `at`"):
            shoot.prepare(self.project(), "hud", ["handmade"])

    def test_a_sheet_beside_a_page_replaces_only_what_it_lists(self):
        self.draw("water.png", (400, 160))
        self.put(f"{PAGE}.yaml", SHEET.split("  strain:")[0])
        self.put(f"{PAGE}.html", '<!doctype html><script src="data.js"></script><script src="../mock.js"></script><script>art({water: (v) => "old", strain: (v) => `<i>coded</i>`})</script>')
        seen = self.look("stream.ready", "document.querySelector('#stage').textContent")
        self.assertIn("coded", seen)
        self.assertNotIn("old", seen)
        self.assertIn("coded", (self.root / f"{PAGE}.html").read_text(encoding="utf-8"))

    def test_it_passes_the_same_checks_as_any_look_and_a_new_drawing_makes_its_pictures_old(self):
        self.draw_all()
        self.assertIn("hud handmade: 3 moments at 1920x1080: shows what was agreed, where it was agreed", self.run_tool("shoot", "hud", "--mock", "handmade", "--check"))
        self.draw("strain.png", (480, 160), RED)
        said = self.run_tool("check", code=1)
        self.assertIn("2 moments were shot before the design changed", said)  # Not the third, which has no strain in it.


class Kept(Handmade):
    def setUp(self):
        super().setUp()
        self.draw_all()
        self.use_it()
        self.approve_all()

    def test_a_new_drawing_asks_for_another_look_at_its_element_only(self):
        self.assertIn("Nothing approved is affected", self.run_tool("impact"))
        self.draw("water.low.png", (400, 160), BLUE)
        said = self.run_tool("impact")
        self.assertIn("hud.water  art: look again, changed since: picture art/hud/water.low.png", said)
        self.assertNotIn("hud.strain", said)
        self.assertRegex(self.run_tool("diff"), r"~ pictures\.art/hud/water\.low\.png: \w+ -> \w+")

    def test_restore_brings_the_pictures_back(self):
        place = self.root / "art/hud/water.low.png"
        before = place.read_bytes()
        self.draw("water.low.png", (400, 160), BLUE)
        after = place.read_bytes()
        self.run_tool("restore", "hud", "art")
        self.assertEqual((place.read_bytes(), (self.root / ".snowproof/replaced/hud-water.low.png").read_bytes()), (before, after))
        self.assertIn("Nothing approved is affected", self.run_tool("impact"))

    def test_each_version_of_a_picture_is_kept_once(self):
        folder = self.root / ".snowproof/approved/pictures"
        count = len(list(folder.iterdir()))
        self.draw("water.low.png", (400, 160), (1, 2, 3, 255))
        self.run_tool("approve", "hud", "art", "--said", "darker is better")
        self.assertEqual(len(list(folder.iterdir())), count + 1)

    def test_nobody_approves_what_nobody_has_drawn(self):
        (self.root / "art/hud/strain.png").unlink()
        (self.root / "art/hud/strain.blocked.png").unlink()
        self.assertIn("Nobody has drawn strain yet", self.run_tool("approve", "hud", "art", "--said", "yes", code=1))

    def test_choosing_another_look_shows_in_the_scope(self):
        self.run_tool("scope", "larger type", "--may", "hud:layout")
        self.change("ui/hud/art.md", "handmade.html", "coded.html")
        self.assertIn(f"~ page: {PAGE}.html -> .snowproof/mocks/hud/coded.html", self.run_tool("scope", code=1).split("OUTSIDE the scope")[1])

    def test_a_sheet_counts_as_art_in_a_scope_and_its_tokens_are_used(self):
        self.run_tool("scope", "drawn by hand", "--may", "hud:art")
        self.change(f"{PAGE}.yaml", "size: 24", "size: 26")
        self.assertIn("mock handmade.yaml", self.run_tool("scope"))
        self.assertIn("hud.water", self.run_tool("impact", "paper"))


if __name__ == "__main__":
    unittest.main()
