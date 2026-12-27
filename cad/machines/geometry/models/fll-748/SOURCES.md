# Sample Lab

Our own design, checked in CAD, not built yet. The idea of a bench that measures a balloon with a motor, a button and a distance sensor comes from [FLLCasts material 748](https://www.fllcasts.com/materials/748-laboratory-a-lego-mindstorms-ev3-experiment-robot). Our base, arm, tower and clip are different. The motor uses port A, the touch sensor port 1, the ultrasonic sensor port 4.

## Fit checks

1. **Arm.** Without a sample the front bar of the arm touches the button after about 30° down from level. Upwards it swings freely past the upper sensor (13 mm to spare) until it stands upright, 120° from the button. Swept in steps of 3° against all other parts: nothing in the way up to 75° beyond upright. The text stops at 140° from the button.
2. **Height.** One degree moves the front bar by 1.61 to 1.74 mm. After 45° there are 78 mm free above the button, so the text allows 6 cm.
3. **Line of sight.** The upper sensor sits 156 mm above the button. Rays from both eyes (x ±40, z 100, radius 16) against all parts: with the arm upright none of the straight rays and none within 20° meets the arm. A ball of 6 cm on the button takes all straight rays and 70 % of those within 10°. With the arm level 85 % of the straight rays meet the arm, so the text asks for the upright arm. Before, the sensor sat 56 mm lower and could only see the arm. The eyes look 12 mm behind the middle of the button.
4. **Clip.** The lever closes after about 10°. The blue pin stops it after 4° the other way. Whether it seals a balloon is not tested.
5. **Direction.** A positive speed on motor A lowers the arm.
6. **EV3.** The two long crossbars pass outside the battery, so the plain cover and the rechargeable battery both fit. The EV3 lifts straight off.
7. **Order.** The touch sensor and the head of the tower are built as loose units with their pins on the outside. The frames and the outer L beams go on last.
8. **Balance.** Calculated with estimated masses: the centre of mass lies 57 mm above the table (59 mm with the arm upright) and 38 mm inside the nearest edge.
9. **Leads.** The shortest ways are about 16 cm to port A, 12 cm to port 1 and about 40 cm from the upper sensor over the tower to port 4. The plug of the touch sensor has 29 mm of room below it.

The strength of the tower, real echoes and the accuracy with soft samples are not tested. The CAD leaves out leads, the battery and samples.

## Rebuild

From the parent folder, with the [pinned LDraw ZIP](../../../prepare.py) in SCRATCH, Python with NumPy, and Node:

```sh
python -B fll-748/assemble.py SCRATCH
python -B fll-748/fit.py
python -B ../check.py SCRATCH/ldraw-library.zip fll-748/model.ldr
python -B check_fieldguide.py --replay SCRATCH fll-748
quarto render fll-748/guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
