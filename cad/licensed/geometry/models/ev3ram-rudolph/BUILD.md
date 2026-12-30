# Rudolph the Reindeer

[EV3 Robots and More](https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-rudolpf-the-rendeer/) · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · [LDraw](../../../../../ldraw/AUTHORS.md)

© 2014–2020 EV3 Robots and More. Brick Studio redrew and reordered the steps, lowered the rear uprights one hole, put two L beams under the back of the EV3, reversed four blue pins and used longer leads on A, D and B. CC BY-NC-SA 4.0. LDraw.org (CC BY 2.0, 4.0).

The files listed in [SOURCES.md](SOURCES.md) and inventory.json describe the original draft. [parts.md](parts.md) counts the current build. The current build uses the numbered placements in model.ldr and the assembly order, camera directions and cable paths in plan.json. A single motor or switch can have two moving pieces in the geometry. The two plugs belong to one cable.

Run from the repository root with the lesson drawing dependencies and the pinned parts archive.

```sh
python cad/step_plan.py cad/licensed/geometry/models/ev3ram-rudolph
python cad/licensed/geometry/models/ev3ram-rudolph/generate.py --render
python cad/licensed/geometry/models/ev3ram-rudolph/generate.py --package --output robots/ev3ram-rudolph/guide
python cad/licensed/geometry/models/ev3ram-rudolph/generate.py --check --output robots/ev3ram-rudolph/guide
```

Charge the battery in place. For six AA cells, follow Change the batteries. Unplug 4, 1, D and A at the EV3. Leave B in. Hold down the two black beams under it and lift it off with its side panels.

The guide names Rudolph’s legs from his own side. A is his right front leg and D his left.
