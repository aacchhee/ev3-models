# EV3 Clock 2.0

[EV3 Robots and More](https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-clock-2-0/) · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · [LDraw](../../../../../ldraw/AUTHORS.md)

Design by EV3 Robots and More. Redrawn by Brick Studio. Bracket moved one hole left, longer pins and four feet added. CC BY-NC-SA 4.0. LDraw.org (CC BY 2.0, 4.0).

The files listed in [SOURCES.md](SOURCES.md) describe the original draft. The current build uses the numbered placements in model.ldr and the assembly order, camera directions and cable paths in plan.json. A single motor or switch can have two moving pieces in the geometry. The two plugs belong to one cable.

Run from the repository root with the lesson drawing dependencies and the pinned parts archive.

```sh
python cad/step_plan.py cad/licensed/geometry/models/ev3ram-clock-2
python cad/licensed/geometry/models/ev3ram-clock-2/generate.py --render
python cad/licensed/geometry/models/ev3ram-clock-2/generate.py --package --output robots/ev3ram-clock-2/guide
python cad/licensed/geometry/models/ev3ram-clock-2/generate.py --check --output robots/ev3ram-clock-2/guide
```

Charge the battery in place. For six AA cells, follow Change the batteries. Support the clock while removing the rear motor.
