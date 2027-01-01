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
        self.assertEqual((lines[0], lines[1], lines[3]), ("---", "name: snowproof", "---"))
        description = lines[2].removeprefix("description: ")
        self.assertLess(len(description), 500)
        self.assertNotIn(": ", description)  # It would end the YAML value early.

    def test_files_named_in_the_text_exist(self):
        for page in SKILL.rglob("*.md"):
            for name in re.findall(r"(?:reference|scripts)/[\w-]+\.(?:md|py|gd)", page.read_text(encoding="utf-8")):
                self.assertTrue((SKILL / name).exists(), f"{page.name} names {name}")

    def test_links_in_the_docs(self):
        for page in (*ROOT.glob("*.md"), *(ROOT / "demo").glob("*.md")):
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
