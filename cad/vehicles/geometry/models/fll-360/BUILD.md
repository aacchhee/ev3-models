# Raised-load Cart

The EV3 brick is the raised load. Use one Core Set 45544, including the 56 mm tyres and two 25 cm motor leads. With the cart facing away, the left motor connects to B and the right to C. The axle centres are 120 mm apart. Begin at low speed. Hard braking may tip the cart forward onto its rollers.

## Editing and rebuilding

Keep placements in [model.ldr](model.ldr) and edit the 30 steps, detailed views, captions and cable paths in [plan.json](plan.json). Steps 12, 14 and 17 attach completed units. The last two steps connect the cables and check the finished cart. These five steps take no new rigid parts. The guide counts 90 rigid parts in total. The two black cables have separate labels and coloured paths in the drawing.

The [battery plan](../../../../../robots/raised-load-cart/battery.json) defines the eleven service actions in four languages. Its step IDs refer to assembly steps through `source` and to earlier service moves through `reverse`. The `lift-ev3` pull lists the parts that stay together. The `park` path gives the right motor lead points and the free plug exit in X and Z. [service.py](service.py) mirrors those points on the left and sets the height and latch orientation from the work surface. The service drawings add no tray pieces.

From the repository root, follow the [drawing setup](../../../../README.md#regenerating-pictures). The drawings use Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Open3D CPU 0.19.0, Pillow 13.0.0 and [LDraw 2026-11](../../../../../ldraw/README.md). The offline parts archive has SHA-256 `c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb`.

```sh
d=cad/vehicles/geometry/models/fll-360
export EV3_NATIVE_PIXELS=1
python tools/prepare_drawings.py
python cad/variants/native_pixels.py
python cad/step_plan.py "$d" --step mount-motors --output build/motors.ldr
python "$d/service.py"
# Review the service pictures before copying them into the reader source.
cp build/vehicles/raised-load-cart/battery/*.webp robots/raised-load-cart/battery/
python cad/vehicles/generate.py raised-load-cart --images
python cad/vehicles/generate.py raised-load-cart --check --visibility
PYTHONPATH=tools/routine-check python cad/vehicles/geometry/check.py ldraw/used-parts.zip "$d/model.ldr"
python tools/routine-check/routine.py "$d/model.ldr" "$d/reader.json" --sets 45544 --library ldraw/used-parts.zip
python cad/check_vehicle_leads.py raised-load-cart
python "$d/check_fit.py"
python tools/routine-check/battery.py "$d/model.ldr"
python "$d/check_service.py"
```

The generator writes to `build/vehicles/raised-load-cart`. Its `cad` directory contains the pictures, reader and introduction for this directory. The `guide` directory supplies the [web reader](../../../../../robots/raised-load-cart/guide). For one drawing use `--only drive-axles` in place of `--images`. Use `--cover` for the front and back views.

Run `python "$d/service.py" --only unplug-ev3 reconnect-ev3` for the two wiring pictures or use `--covers` for opening and closing the bay. The service output is in `build/vehicles/raised-load-cart/battery`. The vehicle generator appends these actions to the assembly reader as steps 31–41. Its `--check` compares all eleven service files with their copies in the installed guide.

## Geometry checks

The fit check runs with both the AA cover and the rechargeable pack. It sweeps the loose motor, T-beam, brace and roller assemblies along their insertion axes. It measures the axial stack and clearance of the spinning tyres, then fits a plane to both tyres and the steel ball to estimate the front roller gap. LDraw uses 0.4 mm per unit.

The plug check samples the insertion path and approach to the release tab with adjacent plugs seated. The lead check uses the plug exits and the fitted flat cable paths. These are geometric estimates. On a real build, check access to the clips, free movement of the cables and wheels, and the roller gap before driving.

The service check tests both covers, the two tabs and the charging plug. Blocks 21 and 22 prevent direct removal of either cover. The straight lift needs both white braces and both T-beams off. Each would catch on either the top or the base if left in place. Their pins stay with them. The two long blue pins under the EV3 remain in the 7L beam.

The EV3 unit goes upside down in front of the base. With just 40 mm for hands, the projected span including the plugs exceeds 258 mm for each 250 mm lead. Disconnect only the EV3 ends. The check uses real plug meshes, the flat cable section and the plane tangent to the tyres and caster. It measures bend, twist, spare length and floor clearance. It bounds the gap between the parked leads and the entire path of each moving group. Reassembly follows the same paths in reverse. These results apply to this straight lift and work position. Check actual lead drape, tab pressure and balance by hand.
