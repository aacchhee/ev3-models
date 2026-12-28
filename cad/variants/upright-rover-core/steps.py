"""Turn the Core Set Rover's identified LDraw placements into reader and drawing inputs."""
from pathlib import Path
import sys

from connections import reference

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from step_plan import load, reader


def placement(row):
    fields = row.split()
    design, matrix = reference(fields)
    return Path(design).stem, int(fields[1]), matrix


PLAN, ROWS, FRAMES = load(HERE)
PARTS = {i: placement(row) for i, row in ROWS.items()}
GUIDE = reader(PLAN, ROWS)
