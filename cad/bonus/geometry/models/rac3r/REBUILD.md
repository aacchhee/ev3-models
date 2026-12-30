# RAC3R drawings

Edit the 276 placements in model.ldr and the steps, routes and views in plan.json.
Keep each ID with its part. The adapter assemble.py passes the resolved rows to the
31313 renderer. In views the DETAILS ranges are zero-based and end before the last
index. The two movements of each half bush at rear-shafts combine a slide with the
offset of the loose pair.

Use Python 3.11+, NumPy, SciPy, Open3D CPU 0.19, Pillow 13, Node.js 24,
DejaVu Sans and the bundled LDraw 2026-11 subset. In a separate checkout, from
the repository root, run

```sh
model=cad/bonus/geometry/models/rac3r
python tools/prepare_drawings.py
python cad/step_plan.py "$model"
python "$model/../bonus.py" rac3r 56 56a 56b 92 92a --render build/lib --draft "$PWD/build/preview"
python "$model/../bonus.py" rac3r --render build/lib
python "$model/../bonus.py" rac3r --render build/lib --check
python tools/import_lego.py cad/bonus/geometry/models . studio/guides/own/parts rac3r
python tools/inventory.py --check
```

The full render replaces the CAD views, steps and reader here. The last two
commands refresh robots/rac3r/guide and check the model inventory.
