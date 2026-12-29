# NXT Driving Base

[Design and licence](CREDITS.md). The two NXT motors stay in the chassis.
The EV3 brick sits on the two posts. Fit it to the right post first, then
attach the complete left side. The guide uses the rechargeable pack.
Steps 37 to 41 show how to reach the AA lid or remove the pack.

## Drawing the guide

Run from the repository root with Python 3.12, NumPy 2.3.5, Open3D 0.19.0,
Pillow 13.0.0, Node 24 and the repository's verified LDraw archive.

```sh
d=cad/lessons/geometry/models
python tools/prepare_drawings.py
python "$d/nxt-driving-base/assemble.py"
python "$d/buildsteps.py" nxt-driving-base
python "$d/lead_views.py" nxt-driving-base --check
python "$d/lead_views.py" nxt-driving-base
python "$d/nxt-driving-base/check_leads.py"
python tools/routine-check/battery.py "$d/nxt-driving-base/model.ldr"
```

The placement source is assemble.py. Each reference in plan.json is a
type-1 row of assembly.ldr, counted from 1. The plan stores the captions,
cutaways and cable paths. The cameras are in the plan, views.json and
sights.json. Use `--only 34 35 cover` on the drawing command to select views.
Compare build/nxt-driving-base with studio/guides/lessons/cad-tracked
and copy the step pictures there. The cover goes in cad-covers as
nxt-driving-base.png. Replace the chapters in ev3lessons.yml with public.yml
and change the local steps/ links in BUILD.md to
../../../../../studio/guides/lessons/cad-tracked/.

Both 35 cm cables are in set 45544. B runs from the left motor and C
from the right. The blue and orange drawings distinguish the black cables.
The two loose paths are used before connection and during battery changes.
Lengths and clearances are calculated from the model.
