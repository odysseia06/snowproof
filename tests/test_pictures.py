"""What was drawn: the same checks for a mockup, a game in a browser and any other game."""

import json
import unittest

from helpers import SCRIPTS, Game

LAYOUT = {"base": [1920, 1080], "safe": 40, "centred": "16:9", "scale": "smallest", "regions": {
    "a": {"at": "top-left", "size": [300, 100], "holds": ["one"]}, "b": {"at": "bottom", "offset": [30, -20], "size": [800, 90], "holds": ["two"]},
    "c": {"at": "right", "size": [200, "fill"], "holds": ["three"]}, "d": {"at": "world", "beside": "mast", "side": "left", "offset": [20, 5], "size": [240, 80], "holds": ["four"]}}}


class Records(Game):
    def problems(self, moment="stream.ready", **changes):
        from sp import check
        project = self.project()
        wanted = next(m for m in project.moments("hud") if m["name"] == moment)
        found = check.record(project, "hud", wanted, self.record(moment, **changes), project.layer("hud", "layout").data)
        return [f"{layer} {element} {text}" for layer, element, text in found]

    def test_a_correct_picture_has_no_problems(self):
        self.assertEqual(self.problems(), [])

    def test_an_offer_that_stays_after_its_time(self):
        found = self.problems("stream.full", water={"says": "2 l"})
        self.assertEqual(found, ["semantics strain is on screen, but must not be at this moment"])

    def test_missing_wrong_and_invented(self):
        found = self.problems(water=None, strain={"says": "E Drink"}, germs={"says": "412 germs"})
        self.assertIn("semantics water should be on screen and isn't", found)
        self.assertIn("semantics strain should say 'Strain the water', says 'E Drink'", found)
        self.assertIn("semantics germs is on screen, but layer 1 doesn't have it", found)

    def test_a_blocked_action_gives_its_reason(self):
        self.assertIn("semantics strain should say 'Needs a cloth', says 'E Strain the water'", self.problems("stream.no-cloth", strain={"state": "blocked"}))
        self.assertEqual(self.problems("stream.no-cloth", strain={"state": "blocked", "says": "E Strain the water. Needs a cloth"}), [])

    def test_an_action_without_its_key(self):
        self.assertIn("semantics strain doesn't show its key", self.problems(strain={"key": ""}))

    def test_a_page_that_loses_a_script_is_noticed(self):
        from sp.browser import Browser
        self.put("page.html", "<script src='http://127.0.0.1:9/gone.js'></script>")
        with Browser() as browser:
            browser.open((self.root / "page.html").as_uri())
            browser.run("1")
            self.assertEqual(browser.lost, ["http://127.0.0.1:9/gone.js"])

    def test_words_on_top_of_words(self):
        from sp import check
        texts = [{"element": "hud.water", "text": "0 l", "box": [60, 980, 90, 30]}, {"element": "hud.water", "text": "left", "box": [100, 990, 90, 30]},
                 {"element": "hud.water", "text": "today", "box": [60, 1008, 90, 30]}]
        self.assertEqual([t for _, _, t in check.piled(texts)], ["'0 l' and 'left' lie on top of each other", "'left' and 'today' lie on top of each other"])
        self.assertEqual(check.piled([texts[0], {**texts[2], "box": [60, 1005, 90, 30]}]), [])

    def test_words_that_stick_out(self):
        from sp import check
        project, data = self.project(), self.record()
        data["texts"] = [{"element": "hud.water", "text": "0 l", "box": [400, 980, 120, 30]}]
        wanted = next(m for m in project.moments("hud") if m["name"] == "stream.ready")
        found = check.record(project, "hud", wanted, data, project.layer("hud", "layout").data)
        self.assertEqual(found, [("layout", "water", "'0 l' stands 60 px outside its region corner")])

    def test_places(self):
        self.assertIn("layout water reaches 60 px outside its region corner", self.problems(water={"box": [40, 960, 480, 80]}))
        self.assertIn("layout water overlaps strain", self.problems(water={"box": [690, 810, 100, 60]}))
        self.assertIn("layout water stands in the safe edge", self.problems(water={"box": [5, 960, 200, 80]}))


class Mockups(Game):
    def test_the_browser_and_the_checks_do_the_same_sums(self):
        from sp import geometry
        from sp.browser import Browser
        moment = {"name": "x.y", "about": "", "shows": dict.fromkeys(("one", "two", "three", "four"), {}), "world": {"mast": [0.6, 0.4]}, "frame_size": [2560, 1080]}
        data = {"surface": "t", "root": "", "elements": {}, "keys": {}, "layouts": {"layout": LAYOUT}, "css": "", "moments": [moment]}
        page = f"<!doctype html><script>window.SNOWPROOF={json.dumps(data)}</script><script>{(SCRIPTS / 'sp' / 'mock.js').read_text(encoding='utf-8')}</script>"
        self.put("page.html", page)
        with Browser() as browser:
            for size in ((1280, 720), (1920, 1080), (2560, 1080), (1024, 768)):
                browser.size(*size)
                browser.open((self.root / "page.html").as_uri() + "?bare")
                drawn = browser.run("Object.fromEntries([...document.querySelectorAll('[data-region]')].map((n) => { const r = n.getBoundingClientRect(); return [n.dataset.region, [r.x, r.y, r.width, r.height]]; }))")
                for name, region in LAYOUT["regions"].items():
                    point = geometry.world_point(moment, region.get("beside"), *size) if region["at"] == "world" else None
                    for mine, theirs in zip(geometry.region_box(LAYOUT, region, *size, point), drawn[name]):
                        self.assertAlmostEqual(mine, theirs, delta=0.6, msg=f"{name} at {size}")

    def test_the_grey_page_follows_the_layers(self):
        output = self.run_tool("shoot", "hud", "--check")
        self.assertIn("hud grey: 3 moments at 1920x1080: shows what was agreed", output)
        self.assertIn("0 with a problem", self.run_tool("measure"))
        self.assertIn("board.html", self.run_tool("board"))

    def test_a_quick_look_keeps_the_other_pictures(self):
        self.run_tool("shoot", "hud")
        output = self.run_tool("shoot", "hud", "--only", "stream.ready", "--sizes", "1024x768", "--check")
        self.assertIn("hud grey: 1 moment at 1024x768: shows what was agreed", output)
        self.assertIn("hud grey: 1 moment at 1024x768, 3 moments at 1920x1080: shows what was agreed", self.run_tool("check"))

    def test_several_moments_can_be_named_in_either_way(self):
        for names in (["--only", "stream.ready", "--only", "stream.full"], ["--only", "stream.ready, stream.full"]):
            self.assertIn("2 moments at 1 size:", self.run_tool("shoot", "hud", *names))
        self.assertIn("No moment called stream.fool.", self.run_tool("shoot", "hud", "--only", "stream.ready,stream.fool", code=1))

    def test_pictures_older_than_the_design_prove_nothing(self):
        self.run_tool("shoot", "hud")
        self.change("ui/hud/layout.yaml", "[420, 110]", "[500, 110]")
        self.assertIn("hud grey: 3 moments were shot before the design changed", self.run_tool("check", code=1))
        self.run_tool("board")
        self.assertIn("stream.ready was shot before the design changed", (self.root / ".snowproof/board.html").read_text(encoding="utf-8"))

    def test_align_moves_a_single_element(self):
        self.change("ui/hud/layout.yaml", "size: [420, 110]", "size: [420, 110]\n    align: end")
        self.run_tool("shoot", "hud")
        data = json.loads((self.root / ".snowproof/runs/hud/grey/1920x1080/stream.ready.json").read_text(encoding="utf-8"))
        x, _, w, _ = next(e["box"] for e in data["elements"] if e["id"] == "hud.water")
        self.assertAlmostEqual(x + w, 460, delta=1)

    def test_something_that_jumps_is_pointed_out(self):
        from sp import check
        project = self.project()
        moments, layout = project.moments("hud"), project.layer("hud", "layout").data
        shots = {"stream.no-cloth": self.record("stream.no-cloth"), "stream.ready": self.record(strain={"box": [760, 800, 400, 80]}, water={"box": [40, 960, 380, 80]})}
        self.assertEqual(check.moving(moments, layout, shots), [("strain", 60, "stream.no-cloth", "stream.ready")])

    def test_a_look_that_keeps_an_old_offer_is_caught(self):
        self.put(".snowproof/mocks/hud/sticky.html", """<!doctype html><meta charset="utf-8"><script src="data.js"></script><script src="../mock.js"></script>
<script>const plate = (v) => `<p style="margin:0;font:700 30px Arial;color:#fff;background:#111;padding:8px">${v.key ? `<kbd>${v.key}</kbd> ` : ""}${v.text} ${v.reason}</p>`;
art({ water: plate, strain: plate }, { after: (m) => m.step === "full" ? `<div data-ui="hud.strain" data-state="normal" style="position:absolute;left:700px;top:800px">${plate({ key: "E", text: "Strain the water", reason: "" })}</div>` : "" });</script>""")
        output = self.run_tool("shoot", "hud", "--mock", "sticky", "--check", code=1)
        self.assertIn("1 break with the agreed layers", output)
        self.assertIn("strain is on screen, but must not be at this moment   (stream.full 1920x1080)", output)

    def test_an_element_too_wide_for_its_region_is_not_squeezed_in_silence(self):
        self.put(".snowproof/mocks/hud/wide.html", """<!doctype html><meta charset="utf-8"><script src="data.js"></script><script src="../mock.js"></script>
<script>const plate = (v) => `<p style="margin:0;white-space:nowrap;font:700 60px Arial;color:#fff;background:#111">${v.key ? `<kbd>${v.key}</kbd> ` : ""}${v.text} ${v.reason}${"and more ".repeat(3)}</p>`; art({ water: plate, strain: plate });</script>""")
        self.assertIn("strain reaches", self.run_tool("shoot", "hud", "--mock", "wide", "--check", code=1))

    def test_a_game_in_the_browser_is_read_the_same_way(self):
        self.put("game.html", """<!doctype html><meta charset="utf-8"><body style="margin:0;background:#345"><div id="ui"></div><script>
window.snowproof = { show(name, m) { const water = m.shows.water.says, strain = m.shows.strain; ui.innerHTML =
  `<b data-ui="hud.water" style="position:absolute;left:40px;top:950px;font:30px Arial;color:#fff;background:#000">${water}</b>` +
  (strain ? `<b data-ui="hud.strain" data-state="${strain.blocked ? "blocked" : "normal"}" style="position:absolute;left:700px;top:790px;font:30px Arial;color:#fff;background:#000"><kbd>E</kbd> ${strain.says} ${strain.blocked ? "Needs a cloth" : ""}</b>` : ""); },
  hide(off) { ui.style.display = off ? "none" : ""; } };</script>""")
        output = self.run_tool("shoot", "hud", "--url", (self.root / "game.html").as_uri(), "--check")
        self.assertIn("hud game: 3 moments at 1920x1080: shows what was agreed", output)

    def test_a_game_that_differs_from_the_approved_mockup(self):
        self.change("ui/hud/art.md", "surface: hud", "surface: hud\nmock: .snowproof/mocks/hud/grey.html")
        self.run_tool("shoot", "hud")
        drawn = (self.root / ".snowproof/runs/hud/grey/1920x1080/stream.ready.json")
        built = self.root / ".snowproof/runs/hud/game/1920x1080/stream.ready.json"
        self.put(str(built.relative_to(self.root)), drawn.read_text(encoding="utf-8"))
        self.assertNotIn("off from the approved mockup", self.run_tool("check", code=1))
        data = json.loads(built.read_text(encoding="utf-8"))
        next(e for e in data["elements"] if e["id"] == "hud.water")["box"][0] += 20
        self.put(str(built.relative_to(self.root)), json.dumps(data))
        self.assertIn("water is up to 20 px off from the approved mockup", self.run_tool("check", code=1))

    def test_any_game_can_save_the_pictures_itself(self):
        self.put("capture.py", """
import json, sys
from PIL import Image
plan = json.load(open(sys.argv[1], encoding="utf-8"))
for w, h in plan["sizes"]:
    for m in plan["moments"]:
        name = f"{plan['out']}/{w}x{h}/{m['name']}"
        import os; os.makedirs(os.path.dirname(name), exist_ok=True)
        for kind in ("on", "off"): Image.new("RGB", (w, h), (60, 90, 120)).save(f"{name}.{kind}.png")
        says = {"water": m["shows"]["water"]["says"]}
        json.dump({"moment": m["name"], "size": [w, h], "texts": [], "elements": [{"id": "hud." + k, "box": [40, 960, 100, 50], "says": v} for k, v in says.items()]}, open(name + ".json", "w", encoding="utf-8"))
""")
        import sys
        self.put(".snowproof/config.yaml", f"design: ui\nengine: dotnet\nsizes: [1920x1080]\ncapture: '\"{sys.executable}\" capture.py \"{{plan}}\"'\n")
        output = self.run_tool("shoot", "hud", "--game", "--check", code=1)
        self.assertIn("strain should be on screen and isn't", output)
        self.assertIn("2 breaks with the agreed layers", output)
        self.assertIn("grey", self.run_tool("shoot", "hud") + self.run_tool("sheet", "hud", "game", "--beside", "grey"))
        self.run_tool("sheet", "hud", "game")
        self.change("capture.py", 'Image.new("RGB", (w, h), (60, 90, 120))', 'Image.new("RGB", (w, h), (0, 0, 0))')
        self.assertIn("its lower part is black", self.run_tool("shoot", "hud", "--game"))
        self.change("capture.py", 'Image.new("RGB", (w, h), (0', 'Image.new("RGB", (w - 9, h), (0')
        self.assertIn("is 1911x1080. The window didn't get the size", self.run_tool("shoot", "hud", "--game", code=1))


if __name__ == "__main__":
    unittest.main()
