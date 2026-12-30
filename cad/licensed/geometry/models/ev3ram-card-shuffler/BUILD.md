# EV3 Card Shuffler

[EV3 Robots and More](https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-card-shuffler/) · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · [LDraw](../../../../../ldraw/AUTHORS.md)

© 2018 EV3 Robots and More · Brick Studio redrew and split the steps and added wiring, battery instructions and the program. CC BY-NC-SA 4.0. LDraw.org (CC BY 2.0, 4.0).

The files listed in [SOURCES.md](SOURCES.md) describe the original draft. The current build uses the numbered placements in model.ldr and the assembly order, camera directions and cable paths in plan.json. A single motor or switch can have two moving pieces in the geometry. The two plugs belong to one cable.

Run from the repository root with the lesson drawing dependencies and the pinned parts archive.

```sh
python cad/step_plan.py cad/licensed/geometry/models/ev3ram-card-shuffler
python cad/licensed/geometry/models/ev3ram-card-shuffler/generate.py --render
python cad/licensed/geometry/models/ev3ram-card-shuffler/generate.py --package --output robots/ev3ram-card-shuffler/guide
python cad/licensed/geometry/models/ev3ram-card-shuffler/generate.py --check --output robots/ev3ram-card-shuffler/guide
```

Charge the battery in place. For six AA cells, follow Change the batteries. For an AA change, hold both rails down and lift the EV3 off all four pins.
