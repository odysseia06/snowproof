"""A very small game to try the tool on."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "snowproof" / "scripts"
sys.path.insert(0, str(SCRIPTS))

SEMANTICS = """\
surface: hud
kind: hud
elements:
  water:
    kind: reading
    question: How much can I still drink?
    says: Water left in the bottle, in litres
    source: game.py:water
    appears: always
  strain:
    kind: action
    verb: Strain the water
    input: use
    source: game.py:can_strain
    command: game.py:strain
    appears: an empty bottle is held at the stream
    blocked:
      no-cloth: {when: no cloth is carried, says: Needs a cloth}
    results: {done: the bottle is full}
"""
LAYOUT = """\
surface: hud
base: [1920, 1080]
safe: 40
centred: "16:9"
regions:
  corner:
    at: bottom-left
    size: [420, 110]
    holds: [water]
  hands:
    at: bottom
    offset: [0, -160]
    size: [700, 90]
    holds: [strain]
"""
SCENARIO = """\
scenario: stream
steps:
  - step: no-cloth
    shows:
      water: 0 l
      strain: {says: Strain the water, blocked: no-cloth}
  - step: ready
    shows:
      strain: {says: Strain the water}
  - step: full
    hides: [strain]
    shows:
      water: 2 l
"""
GAME = """\
water = 0.0


def can_strain(bottle, cloth):
    return bottle == "empty" and cloth


def strain():
    global water
    water = 2.0
"""
ART = """\
---
surface: hud
elements:
  water: {component: plate}
  strain: {component: plate, colour: "{ink}"}
---
Quiet plates.
"""


class Game(unittest.TestCase):
    """Each test gets a fresh game folder with all three layers written."""

    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.root = Path(place.name).resolve()
        self.put("GAME.md", "# Stream\n")
        self.put("game.py", GAME)
        self.put("ui/hud/semantics.yaml", SEMANTICS)
        self.put("ui/hud/layout.yaml", LAYOUT)
        self.put("ui/hud/art.md", ART)
        self.put("ui/hud/scenarios/stream.yaml", SCENARIO)
        self.put("ui/shared/tokens.yaml", 'colours: {ink: "#101010", paper: "#f0f0f0"}\nspace: {gap: 12}\n')
        self.put("ui/shared/components.yaml", 'plate: {is: A plain plate, uses: ["{paper}"]}\n')
        self.put(".snowproof/config.yaml", "design: ui\nengine: dotnet\nsizes: [1920x1080]\nkeys: {use: E}\n")

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def change(self, name, old, new):
        text = (self.root / name).read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.put(name, text.replace(old, new))

    def project(self):
        from sp.store import Project
        return Project(self.root)

    def run_tool(self, *arguments, code=0):
        import snowproof
        from sp.store import Stop
        heard = io.StringIO()
        with contextlib.redirect_stdout(heard):
            try:
                result = snowproof.main(["--in", str(self.root), *arguments])
            except Stop as stop:
                result = 1
                print(stop)
        if code is not None:
            self.assertEqual(result, code, heard.getvalue())
        return heard.getvalue()

    def approve_all(self):
        for surface, layer in (("hud", "semantics"), ("hud", "layout"), ("shared", "art"), ("hud", "art")):
            self.run_tool("approve", surface, layer, "--said", "yes")

    def record(self, moment="stream.ready", **changes):
        """What a correct picture of one moment reports."""
        elements = {"water": {"id": "hud.water", "box": [40, 960, 300, 80], "says": "Water 0 l", "state": "normal", "key": ""},
                    "strain": {"id": "hud.strain", "box": [700, 800, 400, 80], "says": "E Strain the water", "state": "normal", "key": "E"}}
        for name, change in changes.items():
            if change is None:
                elements.pop(name)
            else:
                elements[name] = {**elements.get(name, {"id": f"hud.{name}", "box": [0, 0, 10, 10], "says": "", "state": "normal"}), **change}
        return {"moment": moment, "size": [1920, 1080], "elements": list(elements.values()), "texts": []}
