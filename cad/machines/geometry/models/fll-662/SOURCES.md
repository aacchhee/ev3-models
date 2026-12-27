# Open Rocker

Our own design, checked in CAD, not built yet. The idea of a machine that switches itself back comes from [FLLCasts material 662](https://www.fllcasts.com/materials/662-iftx-a-useless-machine-built-from-lego-mindstorms-ev3). Our frame, rocker and arm are different. One large motor on port A answers one touch sensor on port 1.

## Fit checks

1. **Rocker.** Free from 19° front end up, where the long end lies on the sensor, to 8° front end down, where the white arm meets the red button. At about 15° the button is fully in.
2. **Arm.** It starts straight up and turns freely to the rear as well. Moving down it meets the pressed rocker after about 38°. After 60° the rocker stands about 6° front end up and the button is free. After 67° the rocker lies on the sensor. That is the hard stop.
3. **Sensor lead.** The motor hub leaves 14 mm behind the plug. The lead must be in the sensor before the sensor goes in. It leaves to the side below the arms, which stay at least 6 mm above it even when they lie on the rocker.
4. **Feet.** Two beams under the EV3 bring it to the height of the motor. The two L beams carry the front. The beams go onto the bare EV3, which then slides sideways onto its two pins. The way was checked every 4 mm and touches nothing.
5. **Battery.** The plain cover and the rechargeable battery both fit. The tabs of the cover are on the side next to the motor, so the EV3 must come off its two pins first.
6. **Balance.** Calculated with estimated masses: at rest it tips at 1.6 g. A finger needs about 14 N at the very front to tip it forward.
7. **Leads.** Two 25 cm leads reach. Port A faces the rear like the motor socket, 80 mm away. Port 1 faces the front.

The force of the button, motor heat and wear are not tested. The CAD leaves out leads and the battery.

## Rebuild

From the parent folder, with the [pinned LDraw ZIP](../../../prepare.py) in SCRATCH, Python with NumPy, and Node:

```sh
python -B fll-662/assemble.py SCRATCH
python -B fll-662/fit.py
python -B ../check.py SCRATCH/ldraw-library.zip fll-662/model.ldr
python -B check_fieldguide.py --replay SCRATCH fll-662
quarto render fll-662/guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
