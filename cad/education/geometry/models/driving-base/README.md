# Rebuilding Robot Educator

The [building instructions](BUILD.md) cover one 45544 set, using the rechargeable battery. Use the base [model.ldr](model.ldr) and [plan.json](plan.json) as a pair. Each module has its own pair. The sensor and lift placements share the base coordinate system. The cuboid stands on its own. Choose either colour mounting and add any other sensors, or take the lift with or without the rear gyro.

## Sources

[Credits](CREDITS.md) and each chapter link to the LEGO Education manual. The PDF page numbers include the cover. In the cuboid booklet, printed step 4 on PDF page 6 precedes printed step 5 on PDF page 5. For the gyro, leave the final side beam off while fitting the two remaining axles, then close the mast. Use one hand to hold the loose beam or connector when pressing a pin in.

Stable numbers in the LDraw files identify individual pieces. Edit `steps` to split an action or change the order. Preserve the step IDs and adjust `sourcePages`. A loose module joins the chassis when its `join` step leaves the table. The `illustrations` entries identify moulded pin seats, special assembly arrows and cutaways through the base axle of a mounted sensor. Their coordinates are in LDraw units. The green marks use the projected socket shapes. A side view shows the fitted shaft over its supports when a hole lies between two opaque faces.

Use `roll` in degrees to rotate a view in the image plane. Set `fullInset` to keep the whole loose unit and its sockets in the second view. The `close` direction centres the picture on the joint and adds an orientation view. Step 138 uses `opposite` to show both outer entries into the sleeves and a single section through the seated bar.

For a view through a covering part, list its IDs in `without`, turn the picture with `up` and set the visible area with `window` in LDraw units. Set `turned` to add the turn mark to a step that flips a loose unit.

The motor leads stay on once they are connected. Later views of the whole base draw them pale, and the finished models in their own colour. Views with `without` leave them out, and the caption says so.

For a cutaway, set `sectionView.eye` perpendicular to the shaft and `sectionView.up` towards the top of the inset. Step 69 looks up from the floor so that the sensor housing leaves the beam, sensor foot and lever visible around the axle.

## Leads

Each lead is a flat 6.4 × 2.4 mm ribbon between two keyed plugs with an offset catch. [leads.py](leads.py) seats a complete 933c01 plug in the sockets moulded into the chosen parts and sweeps the ribbon between them with the shared [flat cable](../../../../flat_cable.py). A route in `routes` names the `device` by part ID and the EV3 `port` by its label. `points` holds the waypoints between the two plugs. `mm` is the length of the LEGO lead with both plugs. Set `loose` to the end that is not connected yet, and `moved` to the offset of a device that is still waiting beside the robot. Use `roll` to turn the ribbon at a waypoint, in degrees.

List `device` or `port` under `plugs` in `illustrations` to add a close view of that plug before and after it clicks in. `plugEyes` turns the view of one end when its lead or a part is in the way. The direction is measured from the plug, with its cable towards +Z and its catch on +Y.

The side sensors and the gyro mast leave too little room for a plug and a finger once they are in place. The forward colour sensor and the touch sensor get their lead on the table at steps 76 and 83, and the gyro lead goes into port 2 at step 97 before the mast. To change the lead in port 2 or 3 later, pull the gyro mast off first.

## Changing the batteries

The last section, steps 161 to 170, is our own. [batteries.json](batteries.json) takes the finished base apart, one unit in each step, until the lid under the EV3 is free. Its steps are in no count of steps or parts. `off` lists the units that come off with the drawn offset, and `back` the one that returns. `ev3` holds the brick away from the base, and `leads` gives a lead that is held aside or moves with its module its own waypoints. `unplug` lists the ports whose plugs are drawn just pulled out, each in the colour that its cable has in the plan of its module. Write a step ID in braces for its number in the guide.

Only a robot with modules needs steps 162 and 163. The gyro mast comes off first, because it stands in front of ports 2 and 3. Then the module leads come out of the EV3. Step 161 sends the builder of the bare base straight to step 164.

Both wheels cover the lower ends of the white braces, and the braces hold the EV3 on its four pins. The two motor leads are long enough to stay plugged in while the EV3 is turned over. `fit.py --meshes` slides every unit out on the drawn line with all other modules in place, and checks the length, bend and clearance of both leads. It also slides the five module plugs straight out of their ports.

### Charging with the gyro

The charging plug reaches the rechargeable battery on the finished robot with every module except the gyro. The finished robot should leave 30 mm free in front of the charging socket. With the gyro only about 20 mm are free, because the middle bend of the mast stands behind the socket.

This is an accepted exception. The mast stands where LEGO puts it, on PDF pages 9 and 10 of the [gyro manual](https://assets.education.lego.com/v3/assets/blt293eea581807678a/bltc961107e6587a579/5f8801dd3b19d21d4a6085bf/ev3-gyro-sensor-driving-base.pdf?locale=en-us), and this guide keeps that place. The mast sits on two red pins and pulls off in one piece with its cable connected, so nothing else has to come apart. Steps 100 and 162 tell the builder to take it off before charging. The length of the real plug has not been measured.

## Regeneration

From the repository root, use Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Open3D CPU 0.19.0 and DejaVu Sans. [LDraw](../../../../../ldraw/README.md) is pinned by [used-parts.sha256](../../../../../ldraw/used-parts.sha256). The renderer reads this archive directly.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
model=cad/education/geometry/models/driving-base
python ldraw/check.py "$model"
python "$model/fit.py" --meshes
python -O "$model/fit.py"
python "$model/generate.py" --check
python "$model/generate.py" --images --output build/driving-base
python "$model/generate.py" --only right-shaft,23-26 --output build/driving-base-sample
python "$model/generate.py" --snapshot medium-ready --output build/driving-base-sample
```

The full build produces `model.json`, `cover.webp` and numbered WebP drawings for [the reader](../../../../../robots/driving-base/guide/model.json). Select a step by ID or a range by guide number. A snapshot exports the installed placements after the chosen step with no drawing offsets. The assembled module snapshots include the chassis, and the cuboid snapshot is separate.

Compare regenerated images and data before replacing the reader files. Run `python "$model/generate.py" --books --output build/driving-base` to update the [parts list](PARTS.md), BUILD.md and CREDITS.md files beside the plans. Run `--check` again after replacing files. It validates step references, captions, original page coverage, trays, the 52 supported set selections, reader data and filenames.

## Reading the visibility report

The shared renderer checks socket visibility before adding the cutaway. It reports buried holes on steps 32–33 (pins through the underside frame), 69, 77 and 84 (the sensor carrier), 119 and 130 (the axle between the two halves of the bracket), and 146–147 (the two latches on each side). Check the marked outer openings in the main view and the seated tip in the side cutaway. The two parallel pins on the same side take the same depth. Recheck the entrance and seated length after moving either the support or the shaft.

## Fit checks

The model uses a 0.4 mm LDraw unit and a 20-unit stud pitch. Its 56 mm tyres and steel ball share one floor. The crossbar is the datum for lift travel. Measure from the illustrated position with the long white arms parallel to the motor. The identical knob wheels give a nominal one-to-one ratio. Clockwise shaft rotation seen from the output raises the fork. For the unpowered check in step 149 start at 0° and lift only to 45°. Stop immediately at any resistance. The CAD clearance test samples a wider arc up to 90° to examine the gear mesh. Do not run it down past the illustrated position. The arms intersect the sensor mounts by 25 degrees below it. The simulation samples the gears and nearby supports. It cannot measure motor backlash, cable stiffness or how much load the fork can carry.

Before powering the model, verify that the ball rolls, the tyres spin without rubbing, the battery clicks in and the leads stay clear of all wheels. Check the gyro loop behind the mast and the downward sensor clearance. Move the unloaded fork gently to check the mesh and stop at any resistance.

The lift lead goes in before the motor. Steps 143 and 145 look down with the EV3 and pack hidden. They show the turn behind the left brace and the bend once the motor is seated.

With `--meshes`, `fit.py` compares every seated lead with every part and lead in the 52 supported builds. It then pushes the real plug straight into each socket in the order of the guide, with the other modules and their leads already in place, and keeps a line to each catch open. It slides the sensors, mast and lift on past the connected leads, passes the spare lift plug under the EV3 with its catch up, and swings the fork. The downward colour sensor has the least spare lead, about 6 mm. The drawn curves are one possible position. Measure the plugs and check the bend and slack on the build. Stop if a plug catches.
