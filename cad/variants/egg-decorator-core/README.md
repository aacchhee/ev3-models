# Egg Decorator Core drawings

Edit stable placements in [model.ldr](model.ldr) and steps, credits, views and cable routes in [plan.json](plan.json). See [the reference and changes](CREDITS.md) and the [program notes](../../../robots/egg-decorator-core/PATTERNS.md). The old Egg Decorator has a different wiring layout.

Use the shared CAD dependencies including Open3D, SciPy, NumPy and Pillow. Run from the repository root.

```sh
python ldraw/check.py cad/variants/egg-decorator-core
python cad/step_plan.py cad/variants/egg-decorator-core
python cad/variants/egg-decorator-core/render.py --data
python cad/variants/egg-decorator-core/render.py
python tools/inventory.py
python cad/variants/egg-decorator-core/render.py --check
python tools/inventory.py --check
```

Use `--only worm-shaft,pen-height` to redraw selected steps or `--cover` for the overview. For faster rendering first build the optional filter with `python cad/variants/native_pixels.py` and set `EV3_NATIVE_PIXELS=1`.

The EV3 assembly counts as one piece, including its battery. Count each of the three leads separately from the 168 physical pieces. The egg, bands and pen are separate reference shapes. The large arm motor has two LDraw references with one centre, the fixed case 99550c01 and the hub 99617c01. Count one 95658 in the tray. The hub and its axle turn together by 15° from the library rest position, half a tooth of the 12-tooth pinion.

| Movement | Gears | Motor | Result |
| --- | --- | --- | --- |
| Egg | direct | A 360° | one turn |
| Pen | bevel gears 1:1, then 12:20 | B 12° | fork 7.2°, tip about 5 mm up |
| Arm | 12:36 | C ±36° | arm ±12°, tip about 8 mm to each side |

The arm turns about an axle 40 LDU (16 mm) below the axis of the egg, so the tip follows the shell along the curve. The reference egg is 56 × 43 mm and the reference pen 10 mm thick.
