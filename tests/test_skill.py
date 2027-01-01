"""The skill's own files: what the tools read, and links that lead somewhere."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
SKILL = ROOT / "skills" / "snowproof"


class Skill(unittest.TestCase):
    def test_header(self):
        lines = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("\n")
        self.assertEqual((lines[0], lines[1], lines[4]), ("---", "name: snowproof", "---"))
        self.assertTrue(lines[3].startswith("argument-hint: "))
        description = lines[2].removeprefix("description: ")
        self.assertLess(len(description), 500)
        self.assertNotIn(": ", description)  # It would end the YAML value early.

    def test_words_are_the_same_everywhere(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        hint = re.search(r'argument-hint: "\[([^\]]+)\]', text)[1].split(" | ")
        self.assertEqual(hint, re.findall(r"^\| `(\w+)` \|", text.split("## Commands")[1].split("\n## ")[0], re.M))
        self.assertEqual(hint, re.findall(r"^\| `(\w+)(?: hud)?` \|", (ROOT / "README.md").read_text(encoding="utf-8"), re.M))

    def test_every_word_that_refines_has_its_part_in_the_guide(self):
        words = re.findall(r"^\| `(\w+)` \|", (SKILL / "SKILL.md").read_text(encoding="utf-8").split("### Refine")[1].split("\n## ")[0], re.M)
        guide = (SKILL / "reference" / "refine.md").read_text(encoding="utf-8")
        self.assertEqual(words, re.findall(r"^\| `(\w+)` \|", guide, re.M))
        self.assertEqual(words, re.findall(r"^## (\w+)$", guide, re.M))

    def test_files_named_in_the_text_exist(self):
        for page in SKILL.rglob("*.md"):
            for name in re.findall(r"(?:reference|scripts|adapters)/[\w/-]+\.(?:md|py|gd|cs|h|cpp)", page.read_text(encoding="utf-8")):
                self.assertTrue((SKILL / name).exists(), f"{page.name} names {name}")

    def test_commands_named_in_the_text_exist(self):
        import helpers  # noqa: F401  Puts the tool on the path.
        import snowproof
        known = set(re.findall(r'add\("(\w+)"', Path(snowproof.__file__).read_text(encoding="utf-8")))
        for page in (*SKILL.rglob("*.md"), ROOT / "README.md"):
            for name in re.findall(r"snowproof\.py (\w+)", page.read_text(encoding="utf-8")):
                self.assertIn(name, known, f"{page.name} names the command {name}")

    def test_guides_named_by_their_bare_name_exist(self):
        for page in (SKILL / "reference").glob("*.md"):
            for name in re.findall(r"`(\w+\.md)`", page.read_text(encoding="utf-8")):
                if name not in ("GAME.md", "AGENTS.md", "CLAUDE.md", "art.md", "system.md", "direction.md", "pictures.md"):
                    self.assertTrue((SKILL / "reference" / name).exists(), f"{page.name} names {name}")

    def test_links_in_the_docs(self):
        for page in (*ROOT.glob("*.md"), *ROOT.glob("examples/*/*.md")):
            for link in re.findall(r"\]\(([^)#]+)\)|src=\"([^\"]+)\"", page.read_text(encoding="utf-8")):
                link = link[0] or link[1]
                if "://" not in link:
                    self.assertTrue((page.parent / link).exists(), f"{page.name} links {link}")

    def test_manifests_agree(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], market["plugins"][0]["name"])
        self.assertIn(f"## {plugin['version']}", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
