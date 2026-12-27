# Gyro Boy · LEGO Education 45544

Use the [illustrated guide](BUILD.md) or the [reader data](../../../../../robots/gyro-boy/guide/model.json).
[Credits and source](CREDITS.md) include the 119-page LEGO guide. Each new step
links to the corresponding PDF page. This sequence builds small units separately,
fits the two sensor carriers before their long pins, and routes cables in stages.

## Parts and ports

Build the stand from 48 pieces and the body from 235, including the EV3 and
rechargeable pack counted separately. All come from one 45544 set. The seven
black leads are counted separately. The coloured paths in the guide identify
connections. They show one way to leave a loop clear of the mechanisms.

| Port | Device | Length |
| --- | --- | --- |
| A | Right large motor, ultrasonic side | 25 cm |
| D | Left large motor, colour side | 25 cm |
| C | Medium motor driving the two shoulders | 50 cm |
| 1 | Colour sensor on the left arm | 35 cm |
| 2 | Gyro, socket up and rotation axis parallel to the wheel axles | 25 cm |
| 3 | Rear touch sensor | 25 cm |
| 4 | Ultrasonic sensor on the right arm | 35 cm |

Directions use the robot's left and right as it faces forward. Keep B free.
Fit the rechargeable battery shown on page 78. AA cells and their cover
change the mass distribution and need a separate balance check.

## Checks with the EV3 off

1. Hold the robot on a level surface with both tyres touching it. Place the
   stand behind the wheels with the red pair nearest the wheels. Keep a hand on
   the robot, with the touch sensor supported over the white top of the stand.
2. Check both wheels turn without rubbing. Check the two knob-wheel pairs mesh.
   The arms must clear the tyres and the leads must stay slack as the shoulders
   move. Keep the touch button, screen and keys accessible.
3. Keep the robot still during gyro calibration. The sound and button prompts
   on LEGO page 119 belong to its original program. These drawings do not
   validate an autonomous balancing program.

## Regenerate

Use Python 3.12.14 with NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0,
Open3D CPU 0.19.0 and DejaVu Sans regular and bold. The repository's
[parts archive](../../../../../ldraw/README.md) is pinned by
[SHA-256](../../../../../ldraw/used-parts.sha256). From the repository root run

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
m=cad/rovers/geometry/models/gyro-boy
python tools/prepare_drawings.py
python cad/step_plan.py "$m"
python "$m/build.py" --images --routine-inputs
python "$m/build.py" --only 48,gyro-carrier,164-165 --output build/preview
python "$m/build.py" --only cover --output build/preview
```

Edit placements in model.ldr. Its numbered placement IDs remain stable while
plan.json controls the 201 reader steps. The LDraw STEP separators group
mechanical checks independently of the assembly order. The plan also holds
captions, pages, camera directions, pulls, sections and cable control points.
The renderer uses the common drawing and socket tools. The optional Quarto
manual includes the generated four-language _steps.qmd.

Compare the scratch output in build/gyro-boy before replacing the three text
files here and model.json, cover.webp, N.webp and N-d.webp in robots/gyro-boy/guide.
The selected-step command writes only its requested plates. To verify the
saved reader, parts trays and connected components, run

```sh
python "$m/build.py" --check --routine-inputs
python -O "$m/build.py" --check
python "$m/clearance.py"
python ldraw/check.py "$m"
python tools/hole-marks/check_shapes.py
python tools/routine-check/count_guide.py robots/gyro-boy/guide/model.json --sets 45544
for unit in stand body
do
  python tools/routine-check/routine.py "build/gyro-boy/$unit/models/gyro-boy/model.ldr" --sets 45544
done
```

The stand and body rest against each other. Check each separately. The body
report starts at step 35 of the guide. Each part-ids.json maps the checker’s
one-based placement numbers to stable LDraw IDs. The eight bush contacts in
joint-exceptions.json require the coaxial axle tips verified by checks.py.
The flexible link 45590 has a 20 LDU physical width. One of its socket
primitives extends beyond that width into the neighbouring connector.

The wheel and arm check compares swept radii about parallel axes. The cable
check samples the displayed curves in the parked pose, excluding the plugs
from the surface-distance calculation. The computed space between parts
does not establish clutch, backlash, flexible cable motion or balance.
Verify these with the actual kit before a powered test.
