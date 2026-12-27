# Three-axis Grabber

Our own design, checked in CAD, not built yet. The idea of an animal with grippers and a raised tail comes from [FLLCasts material 715](https://www.fllcasts.com/materials/715-antares-a-simple-lego-mindstorms-ev3-scorpion-robot). Legs, frame, gripper, finger and tail are our own. The robot stands on four fixed legs. The large motor below turns the side jaw. The medium motor lifts the finger. The large motor on top swings the tail.

## Fit checks

Lengths are LDraw units (0.4 mm).

1. **Legs.** Each cross block sits on two pins and takes the axle in its cross hole. Bushes keep the legs on the axles.
2. **Gripper frame.** Two L beams hang on four pins below the front edge of the EV3. The 2 x 4 L beam locks the stop beam. The 3L beam locks the long front beam.
3. **Side jaw.** The two posts stand 9 mm apart in the drawn pose, 4 mm at 15° closed, 18 mm at 20° open and 37 mm at 60° open. The nearest point is at 18° closed. Beyond it the jaw swings past.
4. **Finger.** It meets the stop at 10° up. At 30° down it is 20 units above the table.
5. **Tail.** It meets its motor at 28° forward. Two pins on each side lock the tip to the arms.
6. **Balance.** The calculated margin is at least 0.49 g to the front and 0.52 g to the rear for any tail angle from 60° back to 30° forward. Masses are estimates.
7. **Batteries.** The plain cover and the rechargeable battery both fit. Both halves of the gripper come off downwards.
8. **Leads.** The sockets of the sensor and the tail motor face each other with 96 units between them.
9. **Screen.** The tail motor hangs 32 units above the screen and hides most of it from the front. From low down at the side it can be read.
10. **Direction.** Positive speed lifts the finger, opens the side jaw and swings the tail back. This follows from the motor poses.

Friction and grip are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy (and python-fcl for the last check), Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../kit.py fll-715
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-715
python -B ../check_animal_fit.py SCRATCH/ldraw-library.zip --ids 715
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
