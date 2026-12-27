# Through Shaft

[Model inspired by Fllcasts](https://www.fllcasts.com/materials/404-small-boomer-lego-mindstorms-car-with-two-wheel-drive-with-one-large-motor)

One large motor drives both rear wheels on a common axle. A medium motor steers the front axle. The frame, build order, pictures and text are our own. All checks here are made on the CAD model. No model has been built with bricks yet. LDraw units (LDU) are 0.4 mm, 20 to a hole.

## Drive

- The 12L axle runs through the red hub and shows 90 LDU on each side. Two bushes set the distance to each wheel. A yellow half bush outside each wheel touches its hub.
- Both rear wheels turn together, so they scrub a little in curves.

## Frame

- Two 5 × 7 frames stand on two long blue pins through the upper motor tab. Two grey 7L beams tie the frames and the white beams together at step 10 and carry the EV3.
- Those two pins take all sideways load at the rear. Step 27 asks for a sideways check by hand.
- The rechargeable pack and the plain cover both fit above the white beams. Ports A–D have 37 mm of free space to the steering motor.
- The steering motor stands in front of the white beams. A black T beam on each side holds it with two pins and joins the grey 9L beam with two more. The lower ends of the T beams stay 21 LDU away from the front tyres in the steering range.

## Steering

The two front wheels share an axle in three round bores. The steering shaft holds the front cross of the middle block. The wheel axle sits 20 LDU behind the shaft, so the front wheels trail. The wheels roll together and scrub a little on grippy floors. The program must limit the travel to 12 degrees, because the frame has no hard stop. `python -B clearance.py SCRATCH/ldraw-library.zip` turns both front wheels from -12 to 12 degrees, including the angles between the samples. The nearest fixed part stays more than 12.6 LDU away. It also checks that each wheel hub touches its outer stop.

The steering shaft reaches one hole length into the medium motor and is held by grip. Step 23 asks for a pull test by hand.

## Balance

Weights used: EV3 270 g, large motor 82 g, medium motor 36 g. The calculated mass is about 509 g without cables. The centre of mass is 86 mm above the floor, with 47 % of the weight on the front wheels. The calculated side tipping angle is about 22 degrees.

Two 25 cm cables and the battery are not in the parts list.

## Rebuild

Use the ZIP pinned by [prepare.py](../../../prepare.py) in a scratch folder as ldraw-library.zip. From this directory run the following.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-404
python -B clearance.py SCRATCH/ldraw-library.zip
quarto render guide.qmd --to html
```

[Steps](BUILD.md) · [Parts](parts.md) · [Kit comparison](kit.md) · [LDraw authors and licences](credits.json)
