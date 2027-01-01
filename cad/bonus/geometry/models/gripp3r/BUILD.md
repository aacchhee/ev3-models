# GRIPP3R

[Build from the start](../../../../../robots/gripp3r/README.md) · [LEGO instructions](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_GRIPP3R.pdf)

Use one LEGO MINDSTORMS EV3 Home Edition set 31313. Use the rechargeable battery or six AA cells. Both rear EV3 hinge pins go one hole nearer the battery than on LEGO page 51. The other ends of the support links stay on their original ball joints. This changes the tilt of the brick from 51° to 44° and leaves room for the rechargeable battery. Turn each red 42003 shoulder block over, with the end round hole on the long axle and the cross hole on the short axle. That lets the block swing to match the new tilt. Centre each short red axle with about 4 mm showing between the wrist socket and the bush so the arms reach the crossbar. For removal, the two chest teeth swivel 40° towards the wide panel ends. Set the shoulder covers at 5° to the long axis of the EV3. These four parts turn on their existing pins. The grey rim goes on the other side of the crest beam to clear the two red blade holders. To take the battery out, follow **Change the batteries**.

## Editing the guide

Use [model.ldr](model.ldr) for part positions and [plan.json](plan.json) for step order, views, cable paths and captions in English, Norwegian Bokmål, Russian and German. Each step has a source page. The short wiring test on LEGO page 23 is optional and the guide shows permanent connections only.

Count each segmented rubber belt as one part. The touch sensor also counts as one. Its housing 99385c01 and captive button 99386 are drawn separately to show the red button released. The button slides inside its housing without a pin. A static connection graph can report it as a loose part. The tyre bore has a radius of 13.6 mm. The upright reaches about 12.5 mm. Centre the stack by hand before taping the collar. Check alignment again after the pull.

The tan bevel gear on the claw motor has its teeth towards the yellow half bush, as on LEGO page 6. [check_claw.py](check_claw.py) turns the motor from fully open to fully closed, about 160 degrees, and looks for parts in the way. `--step 1` checks every degree.

## Rebuilding the pictures

From the repository root use Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Open3D CPU 0.19.0, Node.js 24.22.3 and DejaVu Sans. Start with empty output directories.

```sh
model=cad/bonus/geometry/models/gripp3r
python ldraw/library.py
python cad/step_plan.py "$model"
python "$model/generate.py" --images --only 1 2 --output build/gripp3r-sample
python "$model/generate.py" --images --check --output build/gripp3r
python "$model/site.py" build/gripp3r build/gripp3r-guide
diff -qr build/gripp3r-guide robots/gripp3r/guide
python "$model/check_claw.py"
python tools/routine-check/battery.py "$model/model.ldr"
python tools/routine-check/routine.py "$model/model.ldr" build/gripp3r/reader.json --sets 31313 --library ldraw/used-parts.zip
python ldraw/check.py cad
```

## Credits

Design by LEGO. Redrawn by Andrey Chesnokov for Brick Studio with the hinge and wrist adjustments described above and the [front touch sensor mount](CREDITS.md). Drawings [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Parts from [LDraw.org](https://www.ldraw.org/), CC BY 2.0 and 4.0.
