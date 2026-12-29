"""Check the final placements with the guitar mechanism's travel measurements."""
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[3]
sys.path.insert(0, str(CAD))
import step_plan


def verify(library):
    source = CAD / "mechanisms/geometry/models" / HERE.name
    mechanism = runpy.run_path(str(source / "check_fit.py"))
    lib = mechanism["Library"](library)
    load = mechanism["model"]
    original = load(lib, source / "model.ldr")
    ids = [i for i, _ in step_plan.part_rows((HERE / "model.ldr").read_text().splitlines())]
    actual = dict(zip(ids, load(lib, HERE / "model.ldr"), strict=True))
    if set(actual) != set(range(1, 252)) or actual[247][1] != "85544.dat":
        raise ValueError("Expected 250 rigid parts and the return band")

    # The mechanism references each rigid piece by its original stage and
    # index. Keep the new transforms, expressed at the same slider position.
    ordered = []
    for i, (stage, part, reference) in enumerate(original, 1):
        _, name, pose = actual[i]
        if i in (23, 87):
            part = "32073.dat"
        if name != part:
            raise ValueError(f"Part {i} should be {part}, got {name}")
        pose = pose.copy()
        if 195 <= i <= 215:
            pose[0, 3] += 80  # Four holes from the assembly position toward the EV3.
        if i in (23, 87, 112, 114):
            # Both bent beams now sit on the motor port side.
            reference = reference.copy()
            reference[2, 3] += 60 if i == 112 else 20
        if i in (23, 87):
            # Straight 5L axles take the place of two collared pins.
            reference[:3, :3] = original[113][2][:3, :3]
        np.testing.assert_allclose(pose, reference, atol=1e-5, err_msg=f"Part {i}")
        ordered.append((stage, name, pose))
    for i, anchor in enumerate((23, 87, 23, 87), 248):
        _, name, pose = actual[i]
        if name != "3713.dat":
            raise ValueError(f"Part {i} should be a bush, got {name}")
        reference = actual[anchor][2].copy()
        reference[:3, :3] = np.eye(3)
        reference[2, 3] = -20 if i < 250 else 60
        np.testing.assert_allclose(pose, reference, atol=1e-5, err_msg=f"Bush {i}")
    mechanism["verify"](lib, ordered)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable the mechanism assertions.")
    verify(Path(sys.argv[1] if len(sys.argv) > 1 else "ldraw/used-parts.zip"))
