# R3PTAR

Build from the [illustrated guide](../../../../../robots/r3ptar/guide/model.json). The [LEGO booklet](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_R3PTAR.pdf) gives the original design. Leave the stickers off. Keep the temporary red pin in the neck until the head is supported.

Use one Home Set 31313. The rechargeable EV3 battery (95656) comes with Education Core Set 45544. You can also use the Home Set lid (99143) and six AA cells. Switch the EV3 off and lift the frame to release either battery from below. Hold the body by its side beams.

## Clearance for charging

The steering and neck assembly sits two holes (16 mm) farther forward than in LEGO’s version. The EV3, rear drive and tail stay in their original positions. Two red 11-hole beams under the side rails and four black 2L pins bridge the extra distance. Four red bushes on the grey axles and the two 11-hole beams replace four short red connectors. Charge with the steering straight.

## Cables

| Port | Device | Length |
| --- | --- | --- |
| A | Medium steering motor | 35 cm |
| B | Large drive motor | 25 cm |
| D | Large neck motor | 35 cm |
| 4 | Infrared sensor | 50 cm |

Keep the cables clear of the gears, wheels and moving beams. Leave a little slack at each joint. The handheld infrared beacon needs no cable.

Before each run, centre the steering. One steering command turns motor A through 15° and the front through about 9°. The program allows two turns either way from centre. Support the head and align the empty locking holes before starting. In [remote.py](../../../../../robots/r3ptar/remote.py) one press of the beacon button turns D by 5° and back. The next press only gets it ready for another strike. The snake example in this repository strikes at each new approach below 30 instead. Leave the lower loop on 4 free to swing as the front turns. Stop if any cable pulls tight.

## Draw the steps

The editable inputs are [model.ldr](model.ldr) and [plan.json](plan.json). The plan uses stable part IDs and shows the two large motor assemblies, including the turned hub of the neck motor. Assemble the model with the hub in the orientation shown.

Use the [guide tools](../../../../../tools/README.md) with the [LDraw archive](../../../../../ldraw/README.md) from release 2026-11. These drawings use Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Open3D CPU 0.19.0, Pillow 13.0.0, DejaVu Sans Bold and Node.js 24.22.3. Run from the repository root.

```sh
guide=cad/bonus/geometry/models/r3ptar
python -B cad/step_plan.py "$guide"
python -B "$guide/draw.py" --output /tmp/r3ptar --check --images
python -B "$guide/site.py" /tmp/r3ptar /tmp/r3ptar/guide
```

For a preview, add `--only 80 81` to the drawing command to show just the battery and the first side of the EV3 frame. Publish only from a complete render.

After a complete render, copy the step pictures and reader data to the model folder and the WebP files and model.json to the robot folder. Step 244 supplies the cover. The numbered files are main views, with `-d` and `-d2` for extra views.

```sh
cp /tmp/r3ptar/steps/*.png "$guide/steps/"
cp /tmp/r3ptar/reader.json "$guide/"
cp /tmp/r3ptar/guide/* robots/r3ptar/guide/
python tools/routine-check/routine.py "$guide/model.ldr" --library ldraw/used-parts.zip --sets 31313
python ldraw/check.py cad
python tools/inventory.py --check
```
