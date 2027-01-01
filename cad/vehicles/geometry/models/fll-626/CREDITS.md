# Relay Rover

Model inspired by Fllcasts. [Umjaho, material 626](https://www.fllcasts.com/materials/626-umjaho-the-relay-line-following-robot-built-with-lego-mindstorms-ev3) · FLLCasts.

Brick Studio designed the frame, caster with rear push button, sensor mounts, wiring, assembly sequence, flag exercise and programs. The red 2×4 elbows replace the taller bent mast arms. The ball and button sit two holes further back so the charger reaches the socket below ports 1–4. The guide contains only independent drawings, no FLLCasts instructions.

Drawn by Brick Studio · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This applies to our own drawings. The source owner retains rights in the original. LDraw.org parts use CC BY 2.0 and 4.0. See [authors and licences](../../../../../ldraw/AUTHORS.md).

## Assembly and wiring

Use the [parts list](../../../../../robots/relay-rover/PARTS.md). The brick counts once. The rechargeable pack is shown in the drawings. The LDraw assembly uses the flat AA cover. The cover can come out without taking off either motor or the caster. Fit the two 35 cm motor leads at step 32. To remove them, first lift the two masts and lower the colour module in reverse order. Clip the cables into the sockets before replacing the module.

Build steps 18–21 separately. The 7L rail crosses the switch and ball holder only in the final position. In step 22 align all four tips and press straight in from the side. The step plan keeps the loose group separate. A flat scan that assumes final positions during step 21 sees pins from the first side too soon.

## Range and grip

The [course](../../../../../robots/relay-rover/PYTHON.md) uses an ordinary paper baton passed by hand. The flag belongs to the parked receiver. The robot checks a reply after stopping. It cannot identify a robot by shape or tell a fake signal from a genuine one. A static wall or a lost echo alone cannot give the reply.

The 56 mm tyres and 18 mm rear ball give about 1.27° pitch. The colour lens clears the floor by 9.27 mm. The transducer centres are about 118 mm up. The slight upward pitch raises the beam by another 6 mm over 250 mm. At 250 mm even a 3° tilt changes height by 13 mm against 60 mm of card on either side of the centre. A 116 mm card centre keeps this nominal beam well inside the target. The floor sensor sits roughly 66 mm forward of the wheel axis.

The straight-lane calculation uses 170 rpm at full speed, 6.4–9.2 V, 0–25% slip and an additional 0–32% reduction in effective travel for acceleration and load. It allows opposite wheel biases up to 4%, start errors of ±1° and ±1.5 mm, and an assumed 8 reflection points per millimetre at the edge. Check the actual edge and card readings each time. With 0–100 ms of starting delay in each 200 ms pulse, both steering laws take 5–25 moves and leave at least 166 mm. At 200 rpm and 14%, one full pulse covers 16.5 mm. A frozen reading stops travel in at most four further pulses, under 66 mm. Allow 30 mm for coast and measurement error. Even with 181 mm left at the last good reading this leaves 85 mm. Use a clear floor away from drops and stop with Back if anything shifts.

## Drawings

Use the repository drawing environment and [pinned part archive](../../../../../ldraw/README.md). From the repository root run

```sh
d=cad/vehicles/geometry/models/fll-626
python tools/prepare_drawings.py
python cad/step_plan.py "$d"
python "$d/battery.py" build/vehicles/relay-rover/battery
python cad/vehicles/generate.py relay-rover --images
python cad/vehicles/generate.py relay-rover --check --visibility
python "$d/check_fit.py"
```

Inspect the covers and all steps before updating the source. Service pages come from robots/relay-rover/battery. Run check_lane.py in the offline Brick Studio Python environment to exercise the complete Studio file and the two steering calculations.
