# Twin Trail

Our own design, checked in CAD, not built yet. The idea of a snow vehicle with a track and skis comes from [FLLCasts material 642](https://www.fllcasts.com/materials/642-skid00-the-lego-mindstorms-ev3-snowmobile-robot). Our frame, drive and steering are different. One large motor drives both tracks at the same speed. A medium motor turns both skis.

## Fit checks

1. **Frame, steps 7 to 10.** The four grey blocks are pinned to the two cross beams on the table. Both cross beams go on from above and the red axles lock them at once, so nothing is loose while the tracks are fitted.
2. **Tracks, steps 11 to 20.** Both axles run through both tracks, so the cross holes of the front and rear sprocket must stand at the same angle in both loops. A sprocket has 10 notches, so a random loop has five possible angles. Step 12 shows right and wrong, step 19 says how to correct it. Each loop is closed on the table with its two sprockets and then slides onto both axles. It has 22 links on two sprockets, 180 LDraw units apart. The loop closes in the [check](fit.py). The track passes the motor with 0.8 mm of room. The deck slopes by 5.3°, so on a hard floor only the rear end of each track touches.
3. **Teeth.** Some LDraw surfaces of sprocket 57519 and link 57518 cross near the drive wrap. Check the mesh and the tension by hand on real parts.
4. **Steering unit, steps 22 to 28 and 36.** Two blocks on the 5L axle turn both ski legs. The 3L axles and the red pins hold the motor in the front beams. The program limit is 20° to each side. The mesh check finds no contact up to 40°.
5. **Skis, steps 29 to 32.** Each ski tips on one smooth tan pin. A red beam in front of the leg and one behind it balance the ski and stop it after about 25° with the tip down and 35° with the tip up, so it cannot fold under. All pins go in from outside before the outer 7L beam.
6. **Small wheels, steps 33 to 35.** Flat smooth skis do not steer on a hard floor: friction pulls against the sliding, whichever way the ski points. Each leg therefore carries a wedge belt wheel 4185 with its tyre 2815 on a 4L axle, outside the ski. They reach 3.6 mm below the skis and carry the front, the deck then slopes by 4.3°. By calculation the turning radius is 0.56 m at 20°. Steering to 40° and a ski tipped by 24° touch nothing. For a deep carpet the wheels come off: pull off the inner bush.
7. **Leads.** The large motor uses a 35 cm lead along the left side into port B. The steering motor uses a 25 cm lead into port A. By calculation, positive speed on port B drives forward.
8. **EV3, step 37.** The plain cover and the rechargeable battery both fit. The gap under the rechargeable battery is 0.4 mm. Put the battery in first.

Track wear, grip and snow are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy, Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-642
python -B fit.py
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
