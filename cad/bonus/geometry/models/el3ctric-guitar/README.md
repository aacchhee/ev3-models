# EL3CTRIC GUITAR and stand

[Building instructions](BUILD.md) · [Parts and credits](PARTS.md) · [Design](CREDITS.md)

Steps 1–160 build the guitar. Steps 161–180 make the stand and show how to
set the guitar on it. Steps 181–188 give access to the AA compartment.
The model uses 251 parts including the red rubber band and the 28 parts of
the stand, plus three 25 cm cables. One Home Set 31313 supplies all of them.
Choose a rechargeable battery or six AA cells before attaching the EV3.

| Device | Port | Drawing colour | Steps |
| --- | --- | --- | --- |
| Infrared sensor | 4 | Yellow | 25, 32 |
| Medium motor | D | Blue | 95 |
| Touch sensor | 1 | Red | 159 |

At the rear of the motor frame, both bent beams go on the side of ports
A to D. This leaves room for the touch sensor plug. Steps 82–87 show the
two 5L axles, four bushes and the position of the 3L axle. The EV3 stays
in the same place. Leave the charging socket on the opposite edge clear.

## Editing and drawing

Edit [model.ldr](model.ldr) and [plan.json](plan.json) together using the
[step plan conventions](../../../../../STEP-PLANS.md). The model preserves the
piece numbers of the [mechanism](../../../../mechanisms/geometry/models/el3ctric-guitar).
The slider sits four holes closer to the tip while the neck is assembled.
The stand is independent. Its placement under the guitar is a view in
step 180. The rubber band is relaxed in the parts list and LDraw model.
The drawings stretch it between the two ball pins.

Run these commands in the project root with the [CAD tools](../../../../README.md)
and part drawings prepared.

```sh
folder=cad/bonus/geometry/models/el3ctric-guitar
python cad/step_plan.py "$folder"
python "$folder/check_motion.py"
python "$folder/draw.py" --render build/lib
python "$folder/draw.py" --check
python tools/import_lego.py cad/bonus/geometry/models . build/parts/out el3ctric-guitar
```

Use `--render build/lib --check` together to compare regenerated drawings.
The motion check maps the part IDs back to the mechanism stages and checks
the slider travel, strum lever, motor handle and housing attachments.

The source PNGs go in this folder and its `steps/` directory. For selected
views, run `python "$folder/draw.py" --render build/lib --draft "$PWD/build/guitar" 31 31a`.
The site import writes WebP files and `model.json` in
`robots/el3ctric-guitar/guide/`.

Tool versions for this edition are Python 3.12.14, Node.js 24.22.3,
Open3D 0.20.0, NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0.
The source library is `ldraw/used-parts.zip`, SHA-256
`c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb`.
