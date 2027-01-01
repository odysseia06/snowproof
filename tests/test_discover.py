"""What the tool finds in code it has never seen, for each engine, and the tokens it writes for them."""

import unittest

from helpers import Game

CODE = {
    "unity": ("ProjectSettings/ProjectVersion.txt", "Assets/Boat.cs", "public class Boat {\n  public event Action Sunk;\n  [SerializeField] float lift = 1f;\n  void Update() { if (Input.GetButtonDown(\"Anchor\")) {} }\n}\n", ("Sunk", "lift", "Anchor")),
    "unreal": ("Boat.uproject", "Source/Boat.h", "DECLARE_DYNAMIC_MULTICAST_DELEGATE(FSunk);\nUPROPERTY(BlueprintReadOnly)\nfloat Lift = 1.f;\nTObjectPtr<UInputAction> AnchorAction;\n", ("FSunk", "Lift", "AnchorAction")),
    "godot": ("project.godot", "boat.gd", "signal sunk\nvar lift := 1.0\nfunc _process(_d):\n\tif Input.is_action_just_pressed(\"anchor\"): pass\n", ("sunk", "lift", "anchor")),
    "bevy": ("Cargo.toml", "src/boat.rs", "#[derive(Event)]\npub struct Sunk;\n#[derive(Component)]\npub struct Lift(f32);\nfn a(k: Res<ButtonInput<KeyCode>>) { k.pressed(KeyCode::KeyQ); }\n", ("Sunk", "Lift", "KeyQ")),
    "love": ("main.lua", "boat.lua", "player.lift = 1\nif love.keyboard.isDown(\"q\") then end\n", ("lift", "q")),
    "gamemaker": ("Boat.yyp", "boat.gml", "lift = 1;\nif (keyboard_check_pressed(ord(\"Q\"))) {}\n", ("lift", "Q")),
    "web": ("package.json", "boat.js", "let lift = 1;\nif (event.code === 'KeyQ') bus.emit('sunk');\n", ("lift", "KeyQ", "sunk")),
    "dotnet": ("Boat.csproj", "Boat.cs", "public event Action Sunk;\npublic float Lift = 1f;\nif (state.IsKeyDown(Keys.Q)) {}\n", ("Sunk", "Lift", "Q")),
}


class Discover(Game):
    def test_each_engine_is_recognised_and_read(self):
        from sp import discover
        for engine, (sign, file, code, names) in CODE.items():
            with self.subTest(engine):
                self.put(f"{engine}/{sign}", "{}")
                self.put(f"{engine}/{file}", code)
                root = self.root / engine
                self.assertEqual(discover.detect(root)[0], engine)
                self.put(f"{engine}/.snowproof/config.yaml", f"design: ui\nengine: {engine}\n")
                import contextlib, io, snowproof
                heard = io.StringIO()
                with contextlib.redirect_stdout(heard):
                    snowproof.main(["--in", str(root), "discover"])
                for name in names:
                    self.assertRegex(heard.getvalue(), rf"\b{name}\b")

    def test_tokens_for_every_engine(self):
        from sp import tokens
        for form in tokens.FORMS:
            with self.subTest(form):
                output = self.run_tool("tokens", "--as", form)
                self.assertIn("12", output)
                self.assertRegex(output, r"101010|16, 16, 16|0\.0627")


class Words(Game):
    def test_rules_and_words_are_suggested(self):
        from sp import discover
        self.put("kiln/Kiln.csproj", "{}")
        self.put("kiln/Kiln.cs", 'public string? FeedRefusal() => Logs == 0 ? "no-wood" : null;\npublic bool CanFeed() => true;\nlook = hot ? "dull red" : "cherry";\nDraw("%d");\n')
        found = discover.search(self.root / "kiln", "dotnet")
        self.assertLessEqual({"FeedRefusal", "CanFeed"}, set(found["rules"]))
        self.assertLessEqual({"no-wood", "dull red"}, set(found["phrases"]))


if __name__ == "__main__":
    unittest.main()
