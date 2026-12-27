# Ball Ramp Carrier

Our own design, checked in CAD, not built yet. The idea of a tilted ball box with a motor at its outlet comes from [FLLCasts material 17](https://www.fllcasts.com/materials/17-wro-robot-with-large-ball-container) and its [tutorial 136](https://www.fllcasts.com/tutorials/136-contain-and-release-ping-pong-balls-wro-elementary-2015-part-1). Our ramp, gate and chassis are different. The balls lie in two single lanes instead of an open box.

## Fit checks

1. **Ball path.** Table tennis balls of 40 mm roll on two rows of beams. A lane is 48 mm wide, so two balls can't lie side by side. Two balls one behind the other could only wedge if friction were above 0.8. The lane is open above and as wide at the outlet as inside. The four rear cross beams stay below the balls.
2. **Slope.** 21° on the floor. The rows of beams have one joint each. Such a joint can hold a resting ball only below 13°. The joints of the two rows are not at the same place.
3. **Gate.** Closed, the white beam rests on the long blue pin and stands right in front of the balls. In CAD it turns freely from there to 195°. The program needs 90°.
4. **Ramp and posts, steps 31 and 32.** The four pins form a triangle of 12, 5 and 13 holes on each side. The posts, the L beams and the EV3 leave no joint that can fold.
5. **Wheels, step 7.** Each axle has a bush inside the motor and a bush outside the wheel. A third bush keeps the tyre 2 mm away from the motor.
6. **Direction.** A positive speed on ports B and C drives with the gate first. This follows from the pose of the motors. A negative speed on port D opens the gate and a positive speed closes it.
7. **Balance.** By calculation 44 % of the weight is on the steel ball. The robot tips forward at 0.6 g with eight balls and backward at 0.8 g. The steel ball sits 3 mm higher than the wheels, so the robot leans back by 2°.
8. **Cables.** The large motors need about 24 cm each, so 35 cm. The gate motor needs about 20 cm, so 25 cm. All plugs have room. Ports 1–4 are free at the back.
9. **EV3.** The plain cover and the rechargeable battery both fit. The rear bar comes off straight back for a battery change.

Friction, the speed of the balls and whether they roll over the joints by themselves need a real build. Try the direction of the gate at low speed first.

## Rebuild

Use Python 3.11 or newer with NumPy, Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-17
python -B fit.py
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
