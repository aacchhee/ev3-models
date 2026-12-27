# Twin-belt Collector

Our own design, checked in CAD, not built yet. The idea of a robot that collects boxes with a motorised intake comes from [FLLCasts material 185](https://www.fllcasts.com/materials/185-wro-box-collecting-robot) and its [tutorial 196](https://www.fllcasts.com/tutorials/196-wro-junior-high-2015-treasure-hunt-part-1-collection-boxes). Our chassis, belts and drive are different. Two upright belts grip a box on the floor and pull it in. There is no ramp and no hatch.

## Fit checks

1. **Belts, steps 33 to 43.** Each belt has 18 links on two sprockets with ten pockets. In CAD the links pass all fixed parts at four positions between two links without overlap. The belts stay 6.6 mm away from the tyres.
2. **Gears.** Four gears with 12 teeth and one cross shaft make the belts run in opposite directions. The pair of gears turns through a full tooth without overlap when the cross shaft is turned 15° against the uprights. In steps 33 and 34 the cross shaft is turned a little until the gears mesh.
3. **Path of the box.** The gap between the belts is 46 mm. A test box of 45 mm width, 50 mm height and 60 mm length passes from the front to the two stop beams without touching a fixed part. The straight part of the belts is 48 mm long. 44 mm of it lie in front of the stop.
4. **Medium motor, steps 38 to 40.** Two pins hold it on the 7L beam, two pins hold the beam on the frame. The axle is the third point.
5. **Uprights.** A bush above and two bushes below the lower frame keep each axle at its height.
6. **Wheels, steps 13 to 15.** Each axle has a bush inside the motor and a bush outside the wheel. A third bush keeps the tyre 2 mm away from the motor.
7. **Direction.** A positive speed on ports B and C drives with the belts first. This follows from the pose of the motors. A positive speed on port D pulls the box in and a negative speed pushes it out. This follows from the gears.
8. **Balance.** By calculation the robot dips forward at 0.29 g. Then it stands on the two feet, which end 3 mm above the floor. It falls over forward or backward only above 1.5 g. The steel ball sits 3 mm higher than the wheels, so the robot leans back by 2°.
9. **Cables.** The large motors need about 26 cm each, so 35 cm. The medium motor needs about 16 cm, so 25 cm. All plugs have room. Ports 1–4 are free at the back.
10. **EV3.** The plain cover and the rechargeable battery both fit. The rear bar comes off straight back for a battery change.

The grip and the tension of the belts and the best box width need a real build. Try the direction of port D at low speed first.

## Rebuild

Use Python 3.11 or newer with NumPy, Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-185
python -B fit.py
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
