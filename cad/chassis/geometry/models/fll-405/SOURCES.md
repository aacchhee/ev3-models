# Open Differential

[Model inspired by Fllcasts](https://www.fllcasts.com/materials/405-francesco-simple-lego-ev3-car-with-differential-rear-wheel-drive)

A medium motor drives the rear wheels through an open differential. A large motor steers the front axle. The frame, build order, pictures and text are our own. All checks here are made on the CAD model. No model has been built with bricks yet. LDraw units (LDU) are 0.4 mm, 20 to a hole.

## Drive

- The 20-tooth input gear turns the 28-tooth ring of the differential case. The case makes 5/7 of a turn for each motor turn. With the motor held, the two rear wheels turn in opposite directions.
- Each rear 9L axle starts in its side gear and runs through the frame and a grey 5L beam. The bush at x = ±60 sits between them, so the axle cannot leave its side gear.
- At step 5 the CAD teeth of 32269 and 62821 overlap by up to 0.88 LDU (0.35 mm). Gear faces in the library are simplified. Step 6 asks for one full turn by hand.
- By calculation, positive speed on port B drives forward and positive speed on port A steers to the right. The motor directions come from the CAD model.

## Frame

- Four 11L posts and two frames form a cage around the differential. A 7L beam on each side braces the posts.
- The large steering motor hangs on two 8L axles. Bushes above and below both 5L beams and the motor tabs stop it in both directions. The front wheels press the motor up in front, so the top bushes carry load by grip. Step 37 asks for a look at them after the first drive.
- The rechargeable pack and the plain cover both fit under the EV3. Nothing stands in front of ports A–D.

## Steering

The two front wheels share an axle in three round bores. The steering shaft holds the front cross of the middle block. The wheel axle sits 20 LDU behind the shaft, so the front wheels trail. The wheels roll together and scrub a little on grippy floors. The program must limit the travel to 12 degrees, because the frame has no hard stop. `python -B clearance.py SCRATCH/ldraw-library.zip` turns both front wheels from -12 to 12 degrees, including the angles between the samples. The nearest fixed part stays more than 12.6 LDU away. It also checks that each wheel hub touches its outer stop.

The 12L steering shaft runs through the whole red hub. The bush on top holds the front axle when the car is lifted.

## Balance

Weights used: EV3 270 g, large motor 82 g, medium motor 36 g. The calculated mass is about 537 g without cables. The centre of mass is 104 mm above the floor, with 44 % of the weight on the front wheels. The calculated side tipping angle is about 24 degrees. The EV3 sits high, so take curves slowly.

Two 35 cm cables and the battery are not in the parts list.

## Rebuild

Use the ZIP pinned by [prepare.py](../../../prepare.py) in a scratch folder as ldraw-library.zip. From this directory run the following.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-405
python -B clearance.py SCRATCH/ldraw-library.zip
quarto render guide.qmd --to html
```

[Steps](BUILD.md) · [Parts](parts.md) · [Kit comparison](kit.md) · [LDraw authors and licences](credits.json)
