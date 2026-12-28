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

The EV3 assembly counts as one piece, including its battery. Count each of the three leads separately from the 156 rigid placements. The egg, bands and pen are separate reference shapes. The large motor shortcut 95658 shows the rotor in a fixed pose. In step 16 turn the hub by 15° to match shaft 34 and pinion 33. For articulated geometry hold 99550c01 fixed and turn 99617c01 about the shaft. The sweep arm turns a third as far in the opposite direction. The lift uses a 1:1 bevel pair and a 12-tooth gear driving 20 teeth.
