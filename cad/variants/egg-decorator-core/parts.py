"""Read the single identified assembly, using the guide release's shared renderers."""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = Path(os.environ.get('EV3_GUIDE_TOOLS', ROOT))
sys.path[:0] = [str(d / loc) for loc in ('cad', 'cad/variants', 'tools/hole-marks', 'tools')
                for d in (TOOLS, ROOT)]
import assembly
import step_plan

def placement(line):
    fields = line.split()
    design, matrix = assembly.reference(fields)
    return design[:-4], int(fields[1]), matrix

plan, rows, frames = step_plan.load(HERE)
parts = {key: placement(line) for key, line in rows.items()}
