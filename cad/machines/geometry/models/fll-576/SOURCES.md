# Low Tower Crane

Our own design, checked in CAD, not built yet. The idea of a crane with a counterweight comes from [FLLCasts material 576](https://www.fllcasts.com/materials/576-cron-lego-mindstorms-ev3-crane) and its [lesson on balance](https://www.fllcasts.com/tutorials/1012-balancing-the-jib-of-the-crane). Our tower, arm and gripper are different. The EV3 is the tower. A large motor tilts the whole arm. There is no winch and the crane does not turn.

## Fit checks

1. **Arm.** It weighs about 125 g. Its centre of mass is 1.4 cm in front of the hub, so the motor holds little weight. The two wheels are the counterweight.
2. **Travel of the arm.** In CAD the arm moves freely from 70° down to 45° up. The program limit is 40° down and 20° up. There the gripper is 3.4 cm and 13.9 cm above the table. The arm has no stops. Low down the gripper hangs over the left foot, so a cup of 7 to 9 cm is placed under it while the arm is level.
3. **Travel of the gripper.** The drawings show it closed. It opens freely to 130°. The limit is 90°. When it closes 25° further, it meets the grey fixed half. That is the stop.
4. **Direction.** A positive speed on port A turns the front of the arm down. A negative speed on port D opens the gripper. This follows from the pose of the motors.
5. **Balance.** By calculation the crane tips sideways at 0.32 g or more, with the arm at any allowed angle and a load of 50 g. The feet are 12 cm long and stand 10 cm apart.
6. **Wheels, steps 18 to 20.** Each wheel sits between two bushes and can't slide off.
7. **Gripper, steps 21 to 26.** Two pins hold the red 3L beam. The axle runs in both front L beams and in the motor. The outer bush and the filled space between the L beams keep it in place.
8. **Cables.** Two of 25 cm. The gripper cable needs 11 cm to 16 cm plus the plugs. The plug of the large motor points down and has 4 cm of room. Ports 1–4 face the table and stay unused.
9. **EV3.** The plain cover and the rechargeable battery both fit. The back stays open.

Grip, friction, the strength of the motor and the slack in the gripper cable need a real build.

## Rebuild

Use Python 3.11 or newer with NumPy, Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-576
python -B fit.py
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
