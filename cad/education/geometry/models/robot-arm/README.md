# Robot Arm H25 drawing recipe

[Build and picking list](BUILD.md) · [Design and licences](CREDITS.md)

## Inputs

[model.ldr](model.ldr) stores 284 placements with persistent part IDs. The 29 original mechanical groups are followed by a six-piece reflector. [plan.json](plan.json) specifies the 192 reader steps, detached units, insertion vectors, cameras, sections, cable routes, translations and references to LEGO Education PDF pages. A movable hub is drawn separately inside each large motor. Pick 282 physical parts plus five cables from one 45544 set. Keep the two sample loads separate.

The step IDs from the grouped build remain as chapter or operation anchors. The `steps` list determines display numbers. `pages` maps each ID to a PDF page. `sections` lists the parts in a final-depth view, with the first axle as the cutting axis. `spread` moves entire loose units apart for illustration. `routes` stores socket-centre paths in LDraw units and cable sizes in centimetres. `tilt` raises the upper link temporarily about the top axle so that it clears the white bent beam during insertion. In steps 3 and 195 it opens the battery and the lid by 40° about the hooks at the edge opposite the loudspeaker, and `clips` places the two arrows. `loose` identifies the detached sample loads.

In an orientation detail, `turn` and `move` apply only to the crossed-out example. `separate` opens a gap between the two loose L-beams in both examples. Camera directions and annotated points use model coordinates. In step 44 the free ends of both cables move with the swivel until the halves meet. The two views of the black panels use independent camera and visibility checks for #17 and #18. At step 118 the amber support and spacer are temporary workshop aids. Centre the padded top under the lower link, between holes 3 and 4 counting from the free end. At level this is about 157 mm above the table. The example has a 12 × 12 mm top and a stable 60 × 40 mm foot. Slip a soft 16 mm spacer between the beams directly above the pad. Check for stability and free ends before proceeding. The hand symbol identifies the motor casing a helper holds during steps 160–169. The inset rebuilds the assembled arm at the named step, including while the second link is loose on the table.

Step 183 reuses the dimensions from step 118. The first detail omits the cables to show where to support the motor casing. The second isolates the four links looking from the wrist towards the base. Both arrows point away from the EV3, across the arm towards the darker lower link fitted in step 164. Keep supporting the casing while a helper slides out the spacer and then the stand.

At level the lens centrelines in step 169 pass above the white tip. Steps 179–182 add a raised yellow reflector. The sight details omit the near link and, in step 182, the near black side so that both lens paths are visible. The lower axle keys into the tip and the crosses of both black beams. The yellow half bushes grip the upper axle between the beams, keeping that axle in place through the round holes. The PDF links from step 179 onward are for comparison only. The reflector and the unloaded exercise are Brick Studio additions.

## Changing the batteries

Step 3 takes the rechargeable battery or six AA batteries. `model.ldr` holds the rechargeable battery, 95656. On the finished robot it can be charged and also leaves the bay with everything in place. Only the wider AA lid, 99143, is blocked, by white beam 16 of the skid under ports 1–4. Steps 193–196 follow the 192 build steps as a section of their own, marked `optional` in the plan and listed under `extra` in the reader data. They add no parts and do not count as build steps.

The beam comes off with its two red feet, parts 17 and 18, in one straight pull. The two black pins and the grey corner connector stay on the robot, and all five cables stay plugged in. `spread` holds the beam and its way out. The drawings show the lid in place of the rechargeable battery. Six red feet remain, so an adult holds the robot while a helper works on the underside.

`check_pulls.py` takes the beam straight off over 48 mm, then swings the lid and the rechargeable battery open about their hooks and takes each away. Only the pins and pegs that slide in the beam's own joints may rub, and the two clips where they snap into the EV3. `check_routes.py` keeps all five cables out of both ways. Neither check can tell how hard the beam is to pull or how the robot feels in the hand.

| Input | SHA-256 |
|---|---|
| H25 manual | `0dae4c7683606edede0ca7269e7c44324a68d711430b3c64bf021547b38de760` |
| 45544 survey | `7449fb95fd65dd145d663159cce22d974c243d77e8b28f6ddfe1ef7980efe08a` |

## Regeneration

Run from the repository root. Use Python 3.12.14 with NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Open3D CPU 0.20.0, DejaVu Sans and a C++17 compiler (tested with g++ 14.2.0 on Linux). The CPU renderer compiles [raster.cpp](raster.cpp) in temporary storage. The shared drawing tools generate the trays, badges, camera projections, green marks and insertion arrows.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
h=cad/education/geometry/models/robot-arm
(cd ldraw && sha256sum -c used-parts.sha256)
python cad/step_plan.py "$h"
python "$h/plates_h25.py" --only stage-07,28-32 --output build/h25-review
python cad/step_plan.py "$h" --step mount-stop --output build/h25-review/mount-stop.ldr
```

Choose an unused filename for each exported partial assembly. The complete assembly is `finish`. The level side view in `set-level` shows the starting pose. For the unloaded exercise, check that the arm remains level unsupported in `hands-free`. Check the sensors in `first-check`. Transfer without motion in `send-only` and learn the moves of the test in `watch-return` and `watch-lift`. Clear the red area in `clear-path`. It surrounds the arm from the touch sensor to 10° away with a margin of 36 mm. Do this before the `start-empty` and `power-off` steps. To generate every plate, elevations and cover, review them in `build/h25`, then refresh the reader and booklet.

```sh
python "$h/plates_h25.py" --output build/h25
python "$h/assemble.py" --source build/h25
python cad/education/geometry/models/robot-arm/booklet.py
python cad/education/geometry/models/robot-arm/booklet.py --check
python "$h/assemble.py" --check
```

When only the text changes, use `python "$h/assemble.py" --captions` in place of the first two full render commands. This verifies the installed plate IDs and sources and rebuilds the reader text. Then rebuild and check the booklet and reader as above.

The installer trims excess white margins, updates the H25 section in `studio/guides/lessons/kits.yml` and writes the reader images to `studio/guides/lessons/cad-tracked/robot-arm-*.png`. The cover and three elevations also live beside the model. Use `--only` with `--output build/h25` for a targeted redraw after a full run. The booklet links directly to the installed images.

## Checks

```sh
v=build/verification/models/robot-arm
python "$h/check_fit.py"
python -O "$h/check_fit.py"
python "$h/check_routes.py"
python "$h/check_transfer.py"
python "$h/check_pulls.py"
python tools/routine-check/routine.py "$v/model.ldr" "$v/reader.json" --sets 45544 --library ldraw/used-parts.zip --json build/h25-checks.json
python tools/hole-marks/check_shapes.py
python ldraw/check.py cad
python "$h/../check_lego.py" --robot-arm
```

The reader check exports LDraw rows in installation order with matching per-step counts, pictures and translated actions. It remaps the documented joint exceptions from placement ordinals using the stable IDs. Steps 17 and 79 take complete large motors from the kit. A straight-insertion test of the captive rotors into their casings can flag both steps. The fit check verifies that each casing and rotor share a centre, an axis and a step. The parts list counts each complete motor once.

For the round swivel bearing in step 27, check the second hole beside the end cross hole. Fit the pointer against the white support and both bushes above it. The pointer must just operate the red button in step 78. The contact drawing uses the uncompressed button surface. At steps 26, 67, 82, 134 and 145, the sight test reports buried sockets down the same insertion path. Follow the entrance mark and the framed final-depth section. Each mirrored pair uses one representative section. At step 16 `covered` names the EV3, whose holes lie behind the white L-beams. The drawing marks only the holes in the L-beams and the section shows how far each pin goes in.

Use `check_pulls.py` to sample relative approaches including separated loose groups and the temporary rotation of the upper link. It tests the link at one-degree intervals as it lowers onto the arm. A sampled overlap test cannot establish fit by hand. Check that the base rests evenly on a flat surface and that the stop axle head does not drag as the arm turns.

`check_fit.py` locates both optical components in the LDraw sensor and projects their axes onto an inscribed disk in the yellow rims. It samples the parallel links at one-degree intervals over ±10°. This checks nominal alignment and clearance only. Light alone cannot establish level. A real EV3 must confirm the reflected-light reading.

`check_fit.py` also follows the sign of both large motors through the gears. Negative C leaves the touch sensor and swings the arm away from the EV3. Positive B lowers the arm. `initial_pose.py` draws the moves in steps 188 and 189, in the order the program makes them. Pale parts show the start, full colour shows the pose after the move, and blue arrows show motion. Green arrows always mean insertion. The program notices a motor that stands still, but no sensor sees which way a joint moves. An arm that swings the wrong way should keep the touch sensor pressed, which ends the test. The same goes for swapped B and C cables. A lift that moves the wrong way goes unnoticed, and the final reading can still pass. The open gripper sits at the end of its travel, so it closes by the same amount whichever way A turns. The adult must watch each first move.

`leads.py` draws each flat cable between two keyed 933c01 plugs, using [flat_cable.py](../../../../flat_cable.py). The cable section is 6.4 × 2.4 mm with rounded edges. `check_routes.py` checks the plug direction, the whole cable width, cable lengths, insertion paths and space around each latch. It then moves the devices through 69 sampled poses covering the empty check, the foam transfer and neighbouring positions. The loops between the plugs are assumed shapes. Real cables bend differently, so watch them on the bench. Leave the spare length in broad outside loops. Keep cable 1 clear of both red locking pins. At the motor ports keep C low, B outside the turntable and A above both. Place the colour sensor cable 3 above cable 1 on the other side. The bench check must cover cable flex, touch sensor release and return, light at level, lift direction, clearance and settling after release. Keep the gripper empty and all hands outside the travel area. A low light reading at level must stop the exercise. Never raise the arm to find a brighter reading.


## Separate foam trial

The [adult instructions](../../../../../robots/robot-arm/START.md) use the same
45544 assembly. Keep steps 183–192 unloaded. The block is a test material.
The foam path extends past the 10° empty check shown in step 190.

`check_transfer.py` uses the actual link length, four finger meshes, six loose
load pieces set aside and the eight foot centres. It evaluates ±2 shaft counts
and adds ±4° of crank play for the grip. It assumes soft material giving
0.20–0.75 N per side across the calculated gap and dry contact with friction
coefficient at least 0.20. The estimates use 0.08 Nm for A and 0.20 Nm for B
with 75% and 65% transmission efficiency respectively. These are running
assumptions. No static holding torque is guaranteed with the power off.
The mass and acceleration estimates in the script must be checked against
the assembled arm. Stop for any slip, sag, drag, cable pull or base movement.
