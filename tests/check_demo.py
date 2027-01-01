"""Check the demo's captures: python tests/check_demo.py <captures>

The faulty HUD must show the faults in demo/FAULTS.md that a script can find, and the repaired one
none. Run capture.gd and measure.py first.
"""

import json
import sys
from pathlib import Path

failed = False


def expect(truth, what):
    global failed
    failed = failed or not truth
    print(("ok    " if truth else "WRONG ") + what)


folders = [p.parent for p in Path(sys.argv[1]).glob("*/measure.json")]
if not folders:
    sys.exit(f"No measure.json under {sys.argv[1]}.")
for folder in sorted(folders):
    found = {r["moment"]: r for r in json.loads((folder / "measure.json").read_text(encoding="utf-8"))}
    print(folder.name)
    problems = {t["text"]: t["problems"] for t in found["snow_faulty"]["texts"]}
    weak = [t for t in found["snow_faulty"]["texts"] if "weak throughout" in t["problems"]]
    expect(any("Bleeding" in (t["text"] or "") for t in weak), "the warning is weak on snow")
    expect(sum(t["text"] is None for t in weak) == 2, "both drawn readings are weak on snow")
    expect("cut" in problems["Holds grandmother's waxed travelling cloak"], "the long name is cut")
    expect("small" in problems["1 of 12 things"], "the count is too small")
    expect(found["snow_faulty"]["covered_middle"] > 25, "the panel covers the middle")
    expect(not any("weak" in p for t in found["night_faulty"]["texts"] for p in t["problems"]), "nothing is weak at night")
    for light in ("day", "night", "snow"):
        repaired = found[f"{light}_repaired"]
        expect(len(repaired["texts"]) >= 10 and not any(t["problems"] for t in repaired["texts"]), f"the repaired HUD is clean, {light}")
        expect(repaired["covered_middle"] == 0, f"the repaired HUD leaves the middle free, {light}")
sys.exit(1 if failed else 0)
