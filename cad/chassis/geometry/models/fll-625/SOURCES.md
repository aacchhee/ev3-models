# Three Arm

Our own design, checked in CAD, not built yet. The idea of a long race car with a steering motor in the nose comes from [FLLCasts material 625](https://www.fllcasts.com/materials/625-comet-a-lego-mindstorms-ev3-formula-1-racing-car) and its [program notes](https://www.fllcasts.com/programs/692hkz-comet-program). Our frame, drive and steering are different. Each rear wheel has its own large motor. By calculation, positive speed on ports B and C drives the car backwards. A medium motor moves both front wheels through three parallel arms. The wheelbase is 264 mm.

## Fit checks

1. **Rear axles, step 7.** Each 7L axle runs in the red hub and in the white rail outside it. A full grey bush stops the wheel, so the tyre stays 2 mm away from the rail.
2. **Steering unit, steps 15 to 26.** The unit is built on the table. The EV3 comes down onto its rails from above and the left uprights tie both together. Sideways the unit can't go in: the rechargeable battery hangs 6.8 mm down between the rails. EV3 and steering unit then go onto the car together from the left. Two black 5L beams tie the motor to the white rails. They leave room for the rechargeable battery below the EV3.
3. **Linkage, steps 27 to 32.** The front axle is built on the table and goes up from below. Three hole pitches separate each pivot from the tie rod. Five pitches separate neighbouring arms. The [check](fit.py) moves the linkage to 12° on each side in quarter-degree steps. The mesh check leaves 0.4 mm between tyre and frame at 20°. There are no stops, so the program must keep the limit. Parallel steering makes the tyres slide a little in a turn.
4. **Leads.** The infrared sensor uses port 1 and a 50 cm lead that runs under the EV3. The large motors use ports B and C. The steering lead runs over the right edge of the EV3 into port A. These three leads are 25 cm long. Without the infrared sensor steps 8 to 14 and step 36 fall away, no later step needs those parts.
5. **EV3, steps 21 to 26.** The plain cover and the rechargeable battery both fit. Put the battery in first. To change it, all four uprights come off and the EV3 goes straight up, see step 39. With the rechargeable battery it can't go out sideways. The sweeps of steps 22, 23, 25, 26 and 39 are free with both batteries.

Pin friction, axle play, steering force and the stiffness of the long frame are not tested.

## Additional items

The EV3 Infrared Sensor 45509 and the Infrared Beacon 45508 are outside [45544](https://assets.education.lego.com/v3/assets/blt293eea581807678a/bltd9e811d9ff83b385/5f8801d5887a311d8fa19812/45544_element_survey.pdf?locale=en-us) and [45560](https://assets.education.lego.com/v3/assets/blt293eea581807678a/blt2d5a6a3dbe648199/5f8801d6b74e541ab55846d2/45560_element_survey.pdf?locale=en-us). The sensor is part 95654 in the CAD. The beacon, batteries and leads are not drawn.

## Rebuild

Use Python 3.11 or newer with NumPy, Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-625
python -B fit.py
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
