# Paddle Skiff

Our own design, checked in CAD, not built yet. The idea of a robot that walks on two paddle wheels comes from [FLLCasts material 747](https://www.fllcasts.com/materials/747-gen-lego-mindstorms-ev3-pedalo-robot). The [teacher's note](https://www.fllcasts.com/tutorials/1201-teacher-s-note-the-tasks-and-main-points-in-lesson-1-level-d2) describes first tasks. Our frame and paddle wheels are different. Each large motor turns one wheel of crossed 13L beams. The gyro sensor measures the heading.

## Fit checks

1. **Frame, steps 1 to 14.** Both motors and both runners are built on the table and are the same left and right. The gyro sensor and two 3L beams are threaded onto the two 12L axles before the left motor, because they do not fit between two joined motors. Two 9L beams under each motor hold two grey blocks on 4L axles. Yellow half bushes lock the axles. The white 15L runners hang on the blocks and leave room for the rechargeable battery.
2. **Paddle wheels, steps 21 to 29.** Both wheels are the same and are built on the table with their 8L axle. They go into the motor hubs last. The 40-tooth gears only hold the arms and mesh with nothing. Two 2L axles and two 3L axles key each gear to both beams. LEGO's element surveys list two 40-tooth gears, element 4285634, in [45544](https://assets.education.lego.com/v3/assets/blt293eea581807678a/bltd9e811d9ff83b385/5f8801d5887a311d8fa19812/45544_element_survey.pdf) and two in [45560](https://stemrobotics.cs.pdx.edu/sites/default/files/EV3%20Expansion%20set%20%20parts%20list_1.pdf). No extra gear is needed. The [check](fit.py) turns both wheels at unequal speeds. The closest points are the upright arms and the ends of the 12L axles, 5.7 mm apart.
3. **Lift.** Each foot lifts the body by up to 8 mm and lets it down again.
4. **EV3, steps 15 and 16.** Ports A–D face the motors. The plain cover and the rechargeable battery both fit. Put the battery in and plug in both motor cables first. For a new battery the three cables come out of the motors and the sensor, and the EV3 lifts straight up with both wheels on. The left motor stands 20 mm in front of the USB port, too close for a cable.
5. **Leads.** The left motor uses port B and the right motor port C, each with a 25 cm lead. By calculation, positive speed on B and C walks backwards, the gyro sensor first. The gyro sensor uses port 2 and a 35 cm lead. Steps 19 and 20 add a clip that keeps this lead away from the right wheel.

Grip, rocking and gyro drift are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy, Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-747
python -B fit.py
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
