"""The three layers: what is checked, what is approved, and what a change makes worth another look."""

import unittest

from helpers import Game


class Files(Game):
    def test_a_sound_design_passes(self):
        self.assertIn("0 wrong, 0 worth a look", self.run_tool("check"))

    def test_an_element_without_a_place_or_a_look_is_wrong(self):
        self.change("ui/hud/semantics.yaml", "elements:\n", "elements:\n  time: {kind: text, says: The hour, appears: always, source: none yet}\n")
        output = self.run_tool("check", code=1)
        self.assertIn("time has no place", output)
        self.assertIn("time has no treatment", output)

    def test_a_region_with_a_wrong_field_or_value(self):
        self.change("ui/hud/layout.yaml", "size: [420, 110]", "size: [420, 110]\n    align: middle\n    colour: red")
        output = self.run_tool("check", code=1)
        self.assertIn("corner: `align` should be one of centre, end, start, stretch", output)
        self.assertIn("corner: no field `colour`", output)

    def test_the_looks_may_not_add_anything(self):
        self.change("ui/hud/art.md", "elements:\n", "elements:\n  germs: {component: plate}\n")
        self.assertIn("germs is drawn, but layer 1 doesn't have it", self.run_tool("check", code=1))

    def test_a_key_is_not_an_input_action(self):
        self.change("ui/hud/semantics.yaml", "input: use", "input: E")
        self.assertIn("'E' is a key", self.run_tool("check", code=1))

    def test_a_source_that_is_gone_is_wrong_and_names_its_line(self):
        self.change("game.py", "water = 0.0", "drink = 0.0")
        self.change("game.py", "global water\n    water", "global drink\n    drink")
        output = self.run_tool("check", code=1)
        self.assertRegex(output, r"ui/hud/semantics.yaml:8: water: no water in game.py")

    def test_an_unstaged_reason_is_pointed_out(self):
        self.change("ui/hud/scenarios/stream.yaml", ", blocked: no-cloth", "")
        self.assertIn("blocked reason no-cloth is never staged", self.run_tool("check"))

    def test_a_token_without_braces_is_wrong(self):
        self.put("ui/shared/components.yaml", "plate: {is: A plain plate, uses: [paper]}\n")
        self.assertIn('plate: write "{paper}" under `uses`', self.run_tool("check", code=1))

    def test_a_moment_knows_the_steps_that_lead_to_it(self):
        self.put("ui/hud/scenarios/stream.yaml", "steps:\n- {step: one, state: {press: look}, shows: {water: 0 l}}\n- {step: two, state: {press: look}, shows: {strain: {says: Strain}}}\n- {step: new, anew: true, state: {wait: 5}}\n")
        self.assertEqual([[s["state"] for s in m["steps"]] for m in self.project().moments("hud")], [[{"press": "look"}], [{"press": "look"}, {"press": "look"}], [{"wait": 5}]])

    def test_an_unknown_token_is_wrong(self):
        self.change("ui/hud/art.md", "{ink}", "{gold}")
        self.assertIn("no token gold", self.run_tool("check", code=1))

    def test_broken_yaml_names_the_line(self):
        self.change("ui/hud/layout.yaml", "safe: 40", "safe: [40")
        self.assertRegex(self.run_tool("check", code=1), r"layout.yaml:\d+ is not valid YAML")


    def test_a_step_can_start_anew(self):
        self.put("ui/hud/scenarios/end.yaml", "scenario: end\nsteps:\n- {step: won, shows: {water: 2 l}}\n- {step: lost, anew: true, shows: {strain: {says: Strain the water}}}\n")
        self.assertEqual([list(m["shows"]) for m in self.project().moments("hud") if m["scenario"] == "end"], [["water"], ["strain"]])


class Approval(Game):
    def states(self, layer, surface="hud"):
        from sp.approvals import Approvals
        return {part: state for part, (state, _) in Approvals(self.project()).status(surface, layer).items()}

    def test_layers_are_approved_in_order(self):
        self.assertIn("rests on semantics water, which is new", self.run_tool("approve", "hud", "layout", "--said", "yes", code=1))
        self.approve_all()
        self.assertEqual(set(self.states("art").values()), {"approved"})
        self.assertIn("nothing waits for the owner", self.run_tool("status"))

    def test_an_open_question_holds_the_approval_back(self):
        self.change("ui/hud/semantics.yaml", "elements:", "open:\n- about: strain\n  question: May it take the last cloth?\nelements:")
        self.assertIn("Still open: strain", self.run_tool("approve", "hud", "semantics", "--said", "yes", code=1))
        self.run_tool("approve", "hud", "semantics", "--only", "water", "--said", "yes")
        self.assertEqual(self.states("semantics"), {"water": "approved", "strain": "open", "(scenario stream)": "new"})

    def test_what_a_moment_says_is_part_of_the_meaning(self):
        self.approve_all()
        self.change("ui/hud/scenarios/stream.yaml", "scenario: stream", "scenario: stream\nlight: dusk")
        self.assertEqual(self.states("semantics")["(scenario stream)"], "approved")
        self.change("ui/hud/scenarios/stream.yaml", "water: 2 l", "water: 3 l")
        self.assertEqual(self.states("semantics")["(scenario stream)"], "changed")
        self.assertIn("~ full.shows.water.says: 2 l -> 3 l", self.run_tool("diff"))
        self.assertIn("then moments stream.no-cloth, stream.ready, stream.full", self.run_tool("impact"))
        self.run_tool("restore", "hud", "semantics")
        self.assertIn("water: 2 l", (self.root / "ui/hud/scenarios/stream.yaml").read_text(encoding="utf-8"))

    def test_a_changed_meaning_reaches_the_later_layers(self):
        self.approve_all()
        self.change("ui/hud/semantics.yaml", "in litres", "in litres, and if it is clean")
        self.assertEqual(self.states("semantics")["water"], "changed")
        self.assertEqual(self.states("layout"), {"corner": "look again", "hands": "approved", "(frame)": "approved"})
        self.assertEqual(self.states("art"), {"water": "look again", "strain": "approved", "(text)": "approved"})
        output = self.run_tool("impact")
        self.assertIn("hud.water  semantics: changed", output)
        self.assertNotIn("hud.strain", output)

    def test_moving_the_wiring_leaves_the_later_layers_alone(self):
        self.approve_all()
        self.change("ui/hud/semantics.yaml", "command: game.py:strain", "command: game.py:can_strain")
        self.assertEqual(self.states("semantics")["strain"], "changed")
        self.assertEqual(self.states("layout")["hands"], "approved")

    def test_a_changed_rule_in_the_game_asks_for_another_look(self):
        self.approve_all()
        self.change("game.py", 'bottle == "empty" and cloth', "cloth")
        output = self.run_tool("impact")
        self.assertIn("hud.strain  semantics: look again, its source changed: game.py:can_strain", output)
        self.assertNotIn("hud.water", output)

    def test_a_token_reaches_what_is_drawn_with_it(self):
        self.approve_all()
        self.change("ui/shared/tokens.yaml", "#101010", "#202020")
        self.assertEqual(self.states("art")["strain"], "look again")
        self.assertEqual(self.states("art")["water"], "approved")
        self.assertIn("hud.strain", self.run_tool("impact", "ink"))

    def test_difference_reopen_and_restore(self):
        self.approve_all()
        before = (self.root / "ui/hud/layout.yaml").read_text(encoding="utf-8")
        self.change("ui/hud/layout.yaml", "[420, 110]", "[500, 110]")
        self.assertIn("~ size: [420, 110] -> [500, 110]", self.run_tool("diff"))
        self.run_tool("restore", "hud", "layout")
        self.assertEqual((self.root / "ui/hud/layout.yaml").read_text(encoding="utf-8"), before)
        self.assertIn("[500, 110]", (self.root / ".snowproof/replaced/hud-layout.yaml").read_text(encoding="utf-8"))
        self.run_tool("reopen", "hud", "layout", "corner", "--because", "the warning does not fit")
        self.assertEqual(self.states("layout")["corner"], "reopened")
        self.run_tool("approve", "hud", "layout", "--said", "yes, wider")
        self.assertEqual(self.states("layout")["corner"], "approved")


class Scope(Game):
    def test_a_change_outside_the_scope_is_shown(self):
        self.run_tool("scope", "calmer plates", "--may", "hud:art")
        self.change("ui/hud/art.md", "{component: plate, colour", "{component: plate, edge: none, colour")
        self.assertIn("+ edge: none", self.run_tool("scope"))
        self.change("ui/hud/scenarios/stream.yaml", "hides: [strain]", "hides: []")
        self.change("ui/hud/layout.yaml", "[700, 90]", "[640, 90]")
        output = self.run_tool("scope", code=1)
        outside = output.split("OUTSIDE the scope")[1]
        self.assertIn("hud.hands  layout", outside)
        self.assertIn("hud.moment stream.full  semantics", outside)
        self.assertNotIn("art", outside)
        self.assertIn("outside the agreed scope", self.run_tool("status"))

    def test_only_files_can_be_the_scope(self):
        import subprocess
        for command in (["init", "-q"], ["add", "-A"]):
            subprocess.run(["git", "-C", str(self.root), *command], check=True, capture_output=True)
        self.run_tool("scope", "build it", "--files", "game.py, hud.py")
        self.put("hud.py", "draw = 1\n")
        self.change(".snowproof/config.yaml", "keys: {use: E}", "keys: {use: F}")
        output = self.run_tool("scope", code=1)
        self.assertLess(output.index("file hud.py"), output.index("OUTSIDE"))
        self.assertGreater(output.index("file .snowproof/config.yaml"), output.index("OUTSIDE"))

    def test_one_element_can_be_the_scope(self):
        self.run_tool("scope", "clearer water", "--may", "hud.water:semantics")
        self.change("ui/hud/semantics.yaml", "in litres", "in cups")
        self.run_tool("scope")
        self.change("ui/hud/semantics.yaml", "verb: Strain the water", "verb: Filter it")
        self.run_tool("scope", code=1)


if __name__ == "__main__":
    unittest.main()
