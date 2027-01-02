"""What was drawn: the same checks for a mockup, a game in a browser and any other game."""

import json
import unittest
from unittest import mock

from helpers import ROOT, SCRIPTS, Game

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

    def test_a_moment_that_loses_a_font_is_drawn_again(self):
        from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
        from threading import Thread

        from sp import shoot
        from sp.browser import Browser
        asked = []

        class Busy(SimpleHTTPRequestHandler):
            def do_GET(self):
                asked.append(self.path)
                if self.path == "/late.ttf" and asked.count("/late.ttf") == 1:
                    return self.connection.close()  # Turned away, as a small server does when many ask at once.
                super().do_GET()

            def log_message(self, *_):
                pass

        (self.root / "late.ttf").write_bytes((ROOT / "examples/fairweather/fonts/JosefinSans-Bold.ttf").read_bytes())
        self.put("page.html", """<style>@font-face{font-family:Late;src:url(late.ttf)}</style><div data-ui="hud.water"></div><script>
            window.snowproof = {hide() {}, async show() { document.querySelector("div").innerHTML = '<b style="font-family:Late">0 l</b>'; document.body.offsetWidth; await document.fonts.ready; }}</script>""")
        server = ThreadingHTTPServer(("127.0.0.1", 0), lambda *a: Busy(*a, directory=str(self.root)))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/page.html"
        with Browser() as browser:
            shoot.load(browser, url)
            shoot.draw(browser, url, {"name": "a"}, {})
            self.assertEqual(browser.run("[...document.fonts].map(f => f.status)"), ["loaded"])
        self.assertEqual(asked.count("/late.ttf"), 2)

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

    def test_words_that_nobody_agreed_to(self):
        self.put(".snowproof/mocks/hud/wordy.html", """<!doctype html><meta charset="utf-8"><script src="data.js"></script><script src="../mock.js"></script>
<style>p{margin:0;font:700 20px Arial;color:#fff;background:#111}</style><script>art({
  water: (v) => `<p><small>Water</small> <b>${v.text}</b> <i>${v.text} is not much</i></p>`,
  strain: (v) => `<p><kbd>${v.key}</kbd> <b>${v.text}</b> <i>${v.reason}</i> <i style="display:none">Hidden</i></p>` }, { before: () => "<p style='position:absolute;left:900px'>Field kit</p>" });</script>""")
        output = self.run_tool("shoot", "hud", "--mock", "wordy", "--check")  # Worth a look, but not wrong.
        self.assertIn("words that nobody agreed to: '0 l is not much' (water), 'Field kit' (outside every element), 'Water' (water). Does", output)
        self.change("ui/hud/art.md", "surface: hud", "surface: hud\nmock: .snowproof/mocks/hud/wordy.html")
        self.assertIn("nobody agreed to", self.run_tool("check"))
        self.approve_all()
        self.assertNotIn("nobody agreed to", self.run_tool("check"))  # The owner saw them and said yes.
        # A page that draws with the game's files stays the same when those change. Its new words are still new.
        log = self.root / ".snowproof/approvals.yaml"
        self.assertIn("words:\n  - 0 l is not much\n  - Field kit\n  - Water\n", log.read_text(encoding="utf-8"))
        kept = log.read_text(encoding="utf-8")
        self.change(".snowproof/approvals.yaml", "  - Field kit\n", "")
        self.assertIn("words that nobody agreed to: 'Field kit' (outside every element). Does", self.run_tool("check"))
        log.write_text(kept, encoding="utf-8")
        self.put("game.html", """<!doctype html><meta charset="utf-8"><body style="margin:0;background:#345"><div id="ui"></div><script>
window.snowproof = { show(name, m) { const strain = m.shows.strain; ui.innerHTML = `<b data-ui="hud.water" style="position:absolute;left:40px;top:950px"><i>Water</i> <i>${m.shows.water.says}</i></b>` +
  (strain ? `<b data-ui="hud.strain" data-state="${strain.blocked ? "blocked" : "normal"}" style="position:absolute;left:700px;top:790px"><kbd>E</kbd> <i>Strain the water</i> <i>${strain.blocked ? "Needs a cloth" : "Stay hydrated"}</i></b>` : ""); },
  hide(off) { ui.style.display = off ? "none" : ""; } };</script>""")
        output = self.run_tool("shoot", "hud", "--url", (self.root / "game.html").as_uri(), "--check")
        self.assertIn("words that nobody agreed to: 'Stay hydrated' (strain). Does", output)

    def test_words_the_scenario_carries_are_agreed(self):
        from sp import check
        self.change("ui/hud/scenarios/stream.yaml", "      water: 0 l\n", "      water: {says: 0 l, state: low, rows: [{name: Stream, left: 3 min}]}\n")
        data = self.record("stream.no-cloth", water={"says": "0 l Stream 3 min low"}, strain={"says": "E Strain the water. Needs a cloth", "state": "blocked"})
        data["texts"] = [{"element": "hud.water", "text": text, "box": [60, 980, 90, 30]} for text in ("0 l", "STREAM", "3", "min", "low")]
        self.put(".snowproof/runs/hud/game/1920x1080/stream.no-cloth.json", json.dumps(data))
        found = check.added(self.project(), "hud", "game", {"1920x1080": {"stream.no-cloth": []}})
        self.assertEqual(list(found.values()), [("low", "water")])  # The name of a state isn't a text. Case doesn't matter.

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

    def test_each_system_can_have_its_own_capture_command(self):
        from sp import shoot
        from sp.store import Stop
        self.change(".snowproof/config.yaml", "keys: {use: E}", "keys: {use: E}\ncapture: {windows: game.exe, macos: open game}")
        project = self.project()
        for platform, command in (("win32", "game.exe"), ("darwin", "open game")):
            with mock.patch("sys.platform", platform):
                self.assertEqual(shoot.capture_command(project), command)
        with mock.patch("sys.platform", "linux"), self.assertRaisesRegex(Stop, "no command for linux. It has: windows, macos"):
            shoot.capture_command(project)


GERMAN = """{"1,234.5": "1.234,5", "{} l": "{} Liter", "Strain the water": "Wasser filtern", "Needs a cloth": "Braucht ein Tuch", "Moored at {}": "Vertäut in {}"}"""


class Base(Game):
    def test_grey_text_is_as_large_on_screen_whatever_the_base(self):
        from sp import shoot
        from sp.browser import Browser
        sizes = []
        for factor in (1, 0.6):
            numbers = lambda *given: ", ".join(str(round(n * factor)) for n in given)
            self.put("ui/hud/layout.yaml", f"surface: hud\nbase: [{numbers(1920, 1080)}]\nscale: smallest\nsafe: 0\nregions: {{a: {{at: top, size: [{numbers(900, 200)}], holds: [water]}}, b: {{at: bottom, size: [{numbers(900, 200)}], holds: [strain]}}}}\n")
            folder = shoot.prepare(self.project(), "hud")
            with Browser() as browser:
                browser.size(1920, 1080)
                shoot.load(browser, (folder / "grey.html").as_uri() + "?bare")
                browser.run("snowproof.show('stream.ready')")
                sizes.append(browser.run("(() => { const r = document.createRange(); r.selectNodeContents(document.querySelector('.grey span')); return r.getBoundingClientRect().height; })()"))
        self.assertAlmostEqual(*sizes, delta=1)

    def test_a_larger_interface_has_larger_grey_text(self):
        from sp import shoot
        from sp.browser import Browser
        self.change(".snowproof/config.yaml", "keys: {use: E}", "keys: {use: E}\nsettings: {huge: {scale: 1.5}}")
        folder, heights = shoot.prepare(self.project(), "hud"), []
        with Browser() as browser:
            browser.size(1920, 1080)
            for way in ("", "&with=huge"):
                shoot.load(browser, (folder / "grey.html").as_uri() + "?bare" + way)
                browser.run("snowproof.show('stream.ready')")
                heights.append(browser.run("(() => { const r = document.createRange(); r.selectNodeContents(document.querySelector('.grey span')); return r.getBoundingClientRect().height; })()"))
        self.assertAlmostEqual(heights[1] / heights[0], 1.5, delta=0.1)


class Settings(Game):
    """Other ways to play: a gamepad, a larger interface, another language."""

    def setUp(self):
        super().setUp()
        self.put("words/de.json", GERMAN)
        self.change(".snowproof/config.yaml", "keys: {use: E}", "keys: {use: E}\nsettings:\n  pad: {keys: {use: A}}\n  huge: {scale: 1.5}\n  german: {words: words/de.json}\n  long: {longer: 1.5}")

    def test_each_setting_gets_its_own_pictures(self):
        output = self.run_tool("shoot", "hud", "--with", "all", "--check")
        for name in ("pad", "huge", "german", "long"):
            self.assertIn(f"hud grey+{name}: 3 moments at 1920x1080: shows what was agreed", output)

        def says(run, element):
            data = json.loads((self.root / f".snowproof/runs/hud/{run}/1920x1080/stream.no-cloth.json").read_text(encoding="utf-8"))
            return next(e for e in data["elements"] if e["id"] == f"hud.{element}")
        self.assertEqual(says("grey+pad", "strain")["key"], "A")
        self.assertIn("Wasser filtern · Braucht ein Tuch", says("grey+german", "strain")["says"])
        self.assertIn("0 Liter", says("grey+german", "water")["says"])
        self.assertIn("Strainnnn theee waterrrr", says("grey+long", "strain")["says"])
        self.assertIn("0 with a problem", self.run_tool("measure", "hud", "grey+huge"))

    def test_a_game_that_ignores_the_setting_fails(self):
        from sp import check
        project = self.project().under("pad")
        found = check.record(project, "hud", next(m for m in project.moments("hud") if m["name"] == "stream.ready"), self.record())
        self.assertIn(("semantics", "strain", "should show the key A, shows E"), found)
        project = self.project().under("german")
        found = check.record(project, "hud", next(m for m in project.moments("hud") if m["name"] == "stream.ready"), self.record())
        self.assertIn("should say 'Wasser filtern', says 'E Strain the water'", [text for _, _, text in found])

    def test_what_is_wrong_in_the_settings(self):
        self.put("words/de.json", '{"{} l": "{} Liter"}')
        self.change(".snowproof/config.yaml", "pad: {keys: {use: A}}", "pad: {buttons: {use: A}}")
        output = self.run_tool("check", code=1)
        self.assertIn("settings, pad: buttons is not one of", output)
        self.assertIn("settings, german: has no words for 2 texts: 'Strain the water', 'Needs a cloth'", output)
        self.assertIn("No setting called brail", self.run_tool("shoot", "hud", "--with", "brail", code=1))

    def test_the_mockup_and_the_check_translate_alike(self):
        from sp import shoot
        from sp.browser import Browser
        folder = shoot.prepare(self.project(), "hud")
        texts = ["2 l", "1,840 m", "6.2 km", "13:42", "Moored at Hollin", "Strain the water", "Something (else) $&", "1,234,567.8", "Élan für alle"]
        with Browser() as browser:
            for name in ("german", "long"):
                browser.open((folder / "grey.html").as_uri() + f"?bare&with={name}")
                browser.run(shoot.READY)
                setting = self.project().under(name).setting
                self.assertEqual(browser.run(f"{json.dumps(texts)}.map(snowproof.word)"), [setting.word(t) for t in texts])
        self.assertEqual(self.project().under("german").setting.word("1,840 m"), "1.840 m")

    def test_what_the_game_did(self):
        from sp import check
        self.change("ui/hud/scenarios/stream.yaml", "  - step: full\n", "  - step: full\n    happens: [water strained]\n")
        project = self.project()
        moment = next(m for m in project.moments("hud") if m["name"] == "stream.full")
        right = self.record("stream.full", water={"says": "2 l"}, strain=None)
        self.assertEqual(check.record(project, "hud", moment, {**right, "events": ["Water strained"]}), [])
        self.assertEqual(check.record(project, "hud", moment, {**right, "events": []}), [("semantics", "", "should cause water strained, caused nothing")])
        self.assertNotIn("happens", project.moments("hud")[0])

    def test_words_behind_something_else(self):
        from sp import check
        layout = {"base": [1920, 1080], "regions": {"ground": {"at": "centre", "size": ["fill", "fill"], "holds": ["water"], "over": True}, "card": {"at": "top-left", "size": [400, 200], "holds": ["strain"]}}}
        data = {"size": [1920, 1080], "texts": [{"element": "hud.water", "text": "Hollin", "box": [350, 100, 100, 30]}, {"element": "hud.water", "text": "Carrow", "box": [900, 500, 100, 30]}]}
        found = check.places(layout, {}, data, {"water": {"box": [0, 0, 1920, 1080]}, "strain": {"box": [0, 0, 400, 200]}})
        self.assertEqual(found, [("layout", "water", "'Hollin' lies behind strain")])


if __name__ == "__main__":
    unittest.main()
