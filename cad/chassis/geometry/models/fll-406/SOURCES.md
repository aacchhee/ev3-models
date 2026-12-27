# Long Frame

[Model inspired by Fllcasts](https://www.fllcasts.com/materials/406-drag-car-lego-mindstorms-ev3-car)

One large motor drives a long car in a straight line. It has no steering. The frame, build order, pictures and text are our own. All checks here are made on the CAD model. No model has been built with bricks yet. LDraw units (LDU) are 0.4 mm, 20 to a hole.

## Drive

- The motor axle and the rear axle run in the two white rails, 16 mm apart. The 20-tooth gear turns the 12-tooth gear in the opposite direction. The rear wheels make five turns for three motor turns.
- Grey bushes stand between the rails and the wheels at x = ±80. The wheel hubs touch them. The outer ends of the 12L axle are held by grip, so step 23 asks for a pull test by hand.
- By calculation, positive speed on port B drives the car forward: the motor turns its axle backwards and the gear pair reverses it. The motor direction comes from the CAD model.

## Frame

- Overlapping grey 5L beams join the rear and front rails. The 5 × 7 frame keeps the front rails apart.
- Each white nose arm sits on a long blue pin in the rail and is tied to the post by a grey 5L beam on three pins. The arm cannot turn.
- The front pulleys run without tyres. Their 12 mm radius and the 28 mm radius of the rear tyres differ by two holes, and the front axle sits two holes lower. The wheelbase is 272 mm.

## Battery, cable and balance

- Fit the battery before step 15. Step 26 changes it: put a box under the frame, take off the left front grey 5L beam and then the two grey 7L beams on the left. Without the 5L beam the nose arm hangs on one pin only, so the box carries the nose.
- The motor socket has 33 mm of free space for the plug once the EV3 is in. Step 17 plugs in the motor end before that.

Weights used: EV3 270 g, large motor 82 g, medium motor 36 g. The calculated mass is about 444 g without cables. The centre of mass is 52 mm above the floor, with 55 % of the weight on the front wheels. The calculated side tipping angle is about 40 degrees.

One 25 cm cable and the battery are not in the parts list.

## Rebuild

Use the ZIP pinned by [prepare.py](../../../prepare.py) in a scratch folder as ldraw-library.zip. From this directory run the following.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-406
python -B fit.py
quarto render guide.qmd --to html
```

[Steps](BUILD.md) · [Parts](parts.md) · [Kit comparison](kit.md) · [LDraw authors and licences](credits.json)
