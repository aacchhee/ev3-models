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

The EV3 assembly counts as one piece, including its battery. Count each of the three leads separately from the 156 physical pieces. The egg, bands and pen are separate reference shapes. The large sweep motor has two LDraw references with one centre, the fixed case 99550c01 and the hub 99617c01. Count one 95658 in the tray. Step 15 aligns the shaft with that hub and step 16 meshes the pinion. The hub and shaft turn together by 15° from the library rest position, half a tooth of the 12-tooth pinion. The sweep arm turns a third as far as the drive shaft in the opposite direction. The lift uses a 1:1 bevel pair and a 12-tooth gear driving 20 teeth.
