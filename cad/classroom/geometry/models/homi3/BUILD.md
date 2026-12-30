# HOMI3 · Home Set 31313

[Markus Böge, Team SAPfinity](https://ev3lessons.com/RobotDesigns/instructions/HOMI.pdf) · © 2020 EV3Lessons.com. Redrawn by Brick Studio. Guide redesign and drawings by Andrey Chesnokov. The order, captions, cable routes and battery views are new. [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · [LDraw contributors](../../../../../ldraw/AUTHORS.md), CC BY 2.0 and 4.0.

Use [the guide](../../../../../robots/homi3/guide/model.json) and [parts list](../../../../../robots/homi3/PARTS.md). Pull the two black side braces out to lift the EV3. The battery can charge in place. The 12-tooth bevel drives a 20-tooth bevel, so five turns of A give three turns at the empty output shaft. Leave it unloaded.

## Rebuild

The rigid assembly is in model.ldr. IDs follow the original placement numbers. The plan holds captions, build order, views, keyed cable routes and a reference page per step. The original page for the finished shape of a subassembly can follow the page for its first pieces. The service views reverse the build.

From the repository root use Python 3.12, NumPy, SciPy, Pillow, Open3D CPU 0.20 and the repository's verified LDraw 2026-11 subset.

```sh
H=cad/classroom/geometry/models/homi3
python ldraw/check.py "$H"
python cad/step_plan.py "$H"
python "$H/check_fit.py" ldraw/used-parts.zip
python "$H/render.py" meta
python "$H/render.py" lead-a 75
python "$H/render.py"
python tools/routine-check/battery.py "$H/model.ldr"
```

Outputs are numbered WebP views, cover.webp and model.json in robots/homi3/guide. At steps 8–15, 24–30, 35–42 and 47–57, work on the loose assemblies until the joining view. Cable traces identify the plugs. The leads themselves are black.
