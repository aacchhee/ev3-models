# Twin Ball Collector

Our own design, checked in CAD, not built yet. The idea of a robot that collects table tennis balls in two lanes comes from [FLLCasts material 159](https://www.fllcasts.com/materials/159-wro-better-robot-for-collecting-ping-pong-balls), [160](https://www.fllcasts.com/materials/160-wro-better-robot-attachment) and [tutorial 168](https://www.fllcasts.com/tutorials/168-contain-and-release-ping-pong-balls-wro-elementary-2015-part-3). Our chassis, lanes and paddle shaft are different. The balls stay on the floor. There are no belts and no raised container.

## Fit checks

1. **Paddles, steps 23 to 26.** In CAD the shaft turns through 360° without touching a wall, the divider, the stop beam or the EV3.
2. **Gears.** Two gears with 12 teeth turn through a full tooth without overlap. The shaft stands 15° off the upright position of the paddles for that. In step 32 the shaft is turned a little until the gears mesh.
3. **Balls.** A lane is 48 mm wide for a ball of 40 mm. A ball rolls from the front to the stop beam without touching another part. There the paddles pass it with at least 3 mm of room, so they can't jam it. A paddle that points down closes the lane.
4. **Side walls and divider.** Each wall hangs on four pins in two rows. The divider sits on two pins in the L beam, the L beam on two pins in the stop beam.
5. **Medium motor, steps 27 to 32.** Two pins hold it on two beams, four pins hold the beams on the frame, three pins hold the frame on the wall.
6. **Shaft.** The gear and a bush stop it on the outside of the walls. Bushes, paddles and the sleeve fill the space between the walls.
7. **Wheels, steps 13 to 15.** Each axle has a bush inside the motor and a bush outside the wheel. A third bush keeps the tyre 2 mm away from the motor.
8. **Direction.** A positive speed on ports B and C drives with the paddles first. This follows from the pose of the motors. A negative speed on port D rolls the balls in and a positive speed pushes them out. This follows from the two gears.
9. **Balance.** By calculation 25 % of the weight is on the steel ball. The robot tips forward at 0.45 g and backward at 1.3 g. The steel ball sits 3 mm higher than the wheels, so the robot leans back by 2°.
10. **Cables.** The large motors need about 26 cm each, so 35 cm. The medium motor needs about 15 cm, so 25 cm. All plugs have room. Ports 1–4 are free at the back.
11. **EV3.** The plain cover and the rechargeable battery both fit. The rear bar comes off straight back for a battery change.

The grip of the paddles and their best speed need a real build. Try the direction at low speed first.

## Rebuild

Use Python 3.11 or newer with NumPy, Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-159
python -B fit.py
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
