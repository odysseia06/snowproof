"""Links to the game's code: found where the thing is defined, in any language, and changed only by its own code."""

import unittest

from helpers import Game

CODE = {
    "ship.js": ("class Ship {\n  tick() { if (this.offers().a) { go(); } }\n  /** What is possible */\n  offers() {\n    const offers = {};\n    if (this.RULE) offers.a = 1;\n    return offers;\n  }\n  other() { return OTHER; }\n}\n", 4),
    "ship.cpp": ('#include "ship.h"\nvoid AShip::Tick() {\n  if (offers(2)) {\n    Go();\n  }\n}\nTArray<FName> AShip::offers(int n) const\n{\n  return RULE;\n}\nint OTHER;\n', 7),
    "ship.cs": ("class Ship {\n  void Update() { Draw(offers()); }\n  public bool offers() =>\n      RULE;\n  int x = OTHER;\n}\n", 3),
    "ship.gd": ("func _process(_d):\n\tif offers():\n\t\tgo()\n\nfunc offers() -> bool:\n\treturn RULE\n\nvar x = OTHER\n", 5),
    "ship.rs": ("fn tick(s: &Ship) {\n    if offers(s) { go(); }\n}\n\npub fn offers(s: &Ship) -> bool {\n    RULE\n}\nconst X: i32 = OTHER;\n", 5),
    "ship.lua": ("function tick()\n  if offers() then go() end\nend\nlocal function offers()\n  return RULE\nend\nx = OTHER\n", 4),
}


class Sources(Game):
    def test_short_methods_and_comments(self):
        from sp import sources
        self.put("post.js", "// What a flight would take\nclass Post {\n  go() { ask(flight(1)); flight(2); }\n  flight(town) { return town.km * 2; }\n}\n")
        self.assertEqual(sources.look(self.root, "post.js:flight")["line"], 4)
        self.put("state.py", "# the height of it all\nself = make()\nself.height = 4\n")
        self.assertEqual(sources.look(self.root, "state.py:height")["line"], 3)

    def test_a_call_on_its_own_line_is_not_the_definition(self):
        from sp import sources
        self.put("hand.gd", "func _input(event):\n\tmatch event:\n\t\tKEY_E: act(1)\n\t\t_:\n\t\t\tact(chosen())\n\t\t\tkit.act(2, {\"a\": 1})\n\nfunc act(id) -> void:\n\tpass\n")
        self.assertEqual(sources.look(self.root, "hand.gd:act")["line"], 8)
        self.put("hand.py", "def go():\n    act(\n        1)\n\ndef act(n):\n    pass\n")
        self.assertEqual(sources.look(self.root, "hand.py:act")["line"], 5)
        self.put("hand.cpp", "void Go()\n{\n  Hand(\n    2);\n}\nAHand::Hand(int a,\n    int b)\n{\n}\n")
        self.assertEqual(sources.look(self.root, "hand.cpp:Hand")["line"], 6)

    def test_the_definition_is_found_and_watched(self):
        from sp import sources
        for name, (code, line) in CODE.items():
            with self.subTest(name):
                self.put(name, code)
                before = sources.look(self.root, f"{name}:offers")
                self.assertEqual(before["line"], line)
                self.put(name, "// a new first line\n" + code.replace("OTHER", "CHANGED"))
                moved = sources.look(self.root, f"{name}:offers")
                self.assertEqual((moved["line"], moved["version"]), (line + 1, before["version"]))
                self.put(name, code.replace("RULE", "ANOTHER_RULE"))
                self.assertNotEqual(sources.look(self.root, f"{name}:offers")["version"], before["version"])


if __name__ == "__main__":
    unittest.main()
