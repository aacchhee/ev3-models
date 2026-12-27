# Twin Deck

[Model inspired by Fllcasts](https://www.fllcasts.com/materials/403-boomer-car-with-two-driving-large-motors-built-with-lego-mindstorms-ev3)

Two large motors each drive one rear wheel. A medium motor steers the front axle. The frame, build order, pictures and text are our own. All checks here are made on the CAD model. No model has been built with bricks yet. LDraw units (LDU) are 0.4 mm, 20 to a hole.

## Drive

- The motor centres stand at x = ±80. Each 8L axle has a bush on both sides of the red hub, so it cannot slide out. The two axle ends stay 60 LDU apart in the middle.
- A bush outside each wheel touches its hub.

## Frame

- Two grey 7L beams join the left and right halves at step 11 and carry the EV3. They stand twelve holes apart.
- The EV3 stands on four pins. The rechargeable pack and the plain cover both fit above the white beams. Ports A–D have 37 mm of free space to the steering motor.
- The steering motor stands in front of the white beams. A black T beam on each side holds it with two pins and joins the grey 9L beam with two more. The lower ends of the T beams stay 21 LDU away from the front tyres in the steering range.
- The sockets of the drive motors have 38 mm of free space to the front tyres at 12 degrees. The cables have to go straight up there.

## Steering

The two front wheels share an axle in three round bores. The steering shaft holds the front cross of the middle block. The wheel axle sits 20 LDU behind the shaft, so the front wheels trail. The wheels roll together and scrub a little on grippy floors. The program must limit the travel to 12 degrees, because the frame has no hard stop. `python -B clearance.py SCRATCH/ldraw-library.zip` turns both front wheels from -12 to 12 degrees, including the angles between the samples. The nearest fixed part stays more than 12.6 LDU away. It also checks that each wheel hub touches its outer stop.

The steering shaft reaches one hole length into the medium motor and is held by grip. Step 24 asks for a pull test by hand.

## Balance

Weights used: EV3 270 g, large motor 82 g, medium motor 36 g. The calculated mass is about 592 g without cables. The centre of mass is 80 mm above the floor, with 44 % of the weight on the front wheels. The calculated side tipping angle is about 31 degrees.

Three 25 cm cables and the battery are not in the parts list.

## Rebuild

Use the ZIP pinned by [prepare.py](../../../prepare.py) in a scratch folder as ldraw-library.zip. From this directory run the following.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-403
python -B clearance.py SCRATCH/ldraw-library.zip
quarto render guide.qmd --to html
```

[Steps](BUILD.md) · [Parts](parts.md) · [Kit comparison](kit.md) · [LDraw authors and licences](credits.json)
