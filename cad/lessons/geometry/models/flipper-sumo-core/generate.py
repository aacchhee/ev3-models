"""Rebuild the Core assembly and the reader from the shared Home source and Core changes."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
HOME = HERE.with_name("flipper-sumo")
ROOT = HERE.parents[4]
ROBOT = ROOT / "robots" / HERE.name
sys.path[:0] = [str(HOME), str(HERE.parent), str(ROOT / "cad"), str(ROOT)]
from step_plan import part_rows, load


def combine():
    change = json.loads((HERE / "core.json").read_bytes())
    plan = json.loads((HOME / "plan.json").read_bytes())
    base = dict(part_rows((HOME / "model.ldr").read_text().splitlines()))
    for key in change["omit"]:
        del base[key]
    base.update(part_rows((HERE / "changes.ldr").read_text().splitlines()))
    header = (HOME / "model.ldr").read_text().splitlines()[:7]
    header[0] = "0 Flipper Sumo Core - Brick Studio adaptation for 45544"
    header += ["0 // Two large wheels, lower rollers, triangular fork supports, paired 12T bevels and ultrasonic sensor."]
    rows = header + [line for i, row in base.items() for line in (f"0 !BRICKSTUDIO ID {i}", row)]
    (HERE / "model.ldr").write_text("\n".join(rows) + "\n")
    plan["cover"]["refs"] = list(base)
    plan["reader"]["credit"] = change["credit"]
    plan["retired"].extend(change["omit"])
    plan["fork"]["motorDegrees"] = -15
    steps = plan["steps"]
    assert [steps[i]["id"] for i in (35,46,49,55,69,87)] == [
        "fork-block","rear-pins-left","roller-axle","shelf-pins","wheel-axle-left","top-beam"]
    steps = (steps[:35] + change["fork"] + steps[46:49] + change["rear"] +
             steps[55:69] + change["wheels"] + steps[87:])
    plan["steps"] = [change["changes"].get(s["id"],s) for s in steps]
    assert steps[100]["id"] == "ready" and steps[-1]["id"] == "reseat-brick"
    plan["routes"].update(change["routes"])
    plan["steps"].append(change["finish"])
    (HERE / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1)+"\n")
    load(HERE)


if __name__ == "__main__":
    combine()
