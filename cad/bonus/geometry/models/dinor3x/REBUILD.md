# DINOR3X drawings

Use Python 3.12, NumPy 2.3.5, Pillow 13.0, Open3D CPU 0.19, Node.js 22 and DejaVu Sans. In this folder edit the placements in model.ldr and the sequence, languages, views and cable routes in plan.json. Keep every existing part ID with its placement. The numbered suffix of a step ID refers to its original number. The adapter translates part IDs into drawing rows. In DETAILS the pale list and the half-open range of fresh rows use zero-based positions in the resolved order.

From the repository root, with the catalogue changes applied, run

```sh
model=cad/bonus/geometry/models/dinor3x
mkdir -p build/lib
cp "$(python ldraw/library.py)" build/lib/ldraw-library.zip
python cad/step_plan.py "$model"
python "$model/generate.py" --render build/lib --draft "$PWD/build/preview" --only 34 34a 35 140
python "$model/generate.py" --render build/lib
python "$model/generate.py" --render build/lib --check
python tools/import_lego.py cad/bonus/geometry/models . studio/guides/own/parts dinor3x
python cad/bonus/geometry/models/dinor3x/add_credit.py
python studio/guides/lengths.py ldraw/used-parts.zip
python tools/inventory.py --check
```

The full render writes the model, reader, three views and steps here. The importer writes the web pictures and numbered actions under robots/dinor3x/guide.
