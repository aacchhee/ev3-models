# Three-light Door

Our own design, checked in CAD, not built yet. The idea of a door with a sensor comes from [FLLCasts material 641](https://www.fllcasts.com/materials/641-securitydoor-robot-door-built-with-lego-mindstorms-ev3). Our frame, door and sensor mount are different. The door has three windows and no motor.

## Fit checks

1. **Frame, steps 1 to 7 and 23 to 26.** A white L beam locks each corner with two pins on each arm. A 13L beam ties both posts in the middle.
2. **Hinge, steps 21, 22 and 25.** Two smooth pins on one line carry the door. The door rests on the lower frame and slides on it. In CAD it turns freely from closed to 220° open. Then the handle meets the left post.
3. **Sensor, steps 6 to 9.** The axle sits in the cross hole of the red L beam and in two cross blocks, so the sensor can't turn. The rear block leans on the 13L beam when the door pushes.
4. **Closing, steps 20 and 27.** The half bush leans on the door frame and the two grey bushes on the white beam, so the button can't push the handle axle back. At 0° the yellow half bush touches the red button. At 3° past that it has pressed the button by 2 mm. The button sticks out 4 mm. The sensor is the stop. The drawings show the door 35° open. The closed door covers x 90 to 230 of an opening from 10 to 210. The gap of 80 LDU (32 mm) on the right is where the sensor sits.
5. **EV3, steps 10 to 15.** The pins sit in the middle hole of each upper row of three, on both sides. It lies flat between two frames, with 0.8 mm of room under the rechargeable battery and 8 mm under the plain cover. Ports 1–4 point to the front, A–D and the USB port to the back. All are free.
6. **Cable, step 16.** 35 cm from the back of the sensor around the right post to port 1. The path is about 27 cm long and stays outside the door's swing.
7. **Balance.** By calculation the weight lies at least 4.6 cm inside the feet to every side.

Friction, the click point of the button and the feel of the hinge need a real build.

## Rebuild

Use Python 3.11 or newer with NumPy, Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-641
python -B fit.py
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
