# Volume Meter

Our own design, checked in CAD, not built yet. The idea of a robot that measures a room comes from [FLLCasts material 761](https://www.fllcasts.com/materials/761-voli-lego-mindstorms-ev3-robot-measuring-volume). Our chassis and the direct tilt axle are different. The ultrasonic sensor uses port 4. The medium motor on port A tilts it, the large motors drive on ports B (left) and C (right).

## Fit checks

1. **Tilt.** The sensor turns freely at every angle, checked every 5°. It passes beside the ends of the white beams with 4.4 mm to spare. The lead limits the travel, so stay between forward and up. The sensor measures up to 2.5 m, so the guide names rooms up to 5 m long and 2.6 m high.
2. **Numbers in the text.** Looking forward the eyes are 14.0 cm above the floor and the face of the sensor is 1.98 cm ahead of the wheel axle. Looking up the face is 15.98 cm above the floor. Turning on the spot keeps the wheel axle in place, so two opposite readings need 2 × 1.98 cm more.
3. **Stops.** A grey bush between the post and the motor holds the sensor axle. A yellow half bush inside each motor hub holds the wheel axle.
4. **Motors.** The medium motor sits on four pins. The large motors hang on two pins each at the front and are tied together at the rear.
5. **Battery.** The plain cover and the rechargeable battery both fit and the battery can be charged in the robot. Both are 64 mm wide and lie on the two white beams, so they come out only when the two white beams with the red ones are pulled off.
6. **Balance.** Calculated with estimated masses: the centre of mass lies 49 mm above the floor and 44 mm inside the line through the wheels.
7. **Direction.** A positive speed on B and C drives forward. That a positive speed on A lifts the eyes is not measured, so the text tells how to test it.
8. **Leads.** The shortest ways are about 15 cm for A, 24 cm for B and C and 24 cm for port 4 with a loop for the tilt.

The zero point of the sensor, echoes, tyre squash and the bending of the long sensor axle are not tested. The CAD leaves out leads and the battery.

## Rebuild

From the parent folder, with the [pinned LDraw ZIP](../../../prepare.py) in SCRATCH, Python with NumPy, and Node:

```sh
python -B fll-761/assemble.py SCRATCH
python -B fll-761/fit.py
python -B ../check.py SCRATCH/ldraw-library.zip fll-761/model.ldr
python -B check_fieldguide.py --replay SCRATCH fll-761
quarto render fll-761/guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
