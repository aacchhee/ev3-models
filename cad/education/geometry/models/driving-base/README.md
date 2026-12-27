# Rebuilding Robot Educator

The [building instructions](BUILD.md) cover one 45544 set, using the rechargeable battery. Use the base [model.ldr](model.ldr) and [plan.json](plan.json) as a pair. Each module has its own pair. The sensor and lift placements share the base coordinate system. The cuboid stands on its own. Choose either colour mounting and add any other sensors, or take the lift with or without the rear gyro.

## Sources

[Credits](CREDITS.md) and each chapter link to the LEGO Education manual. The PDF page numbers include the cover. In the cuboid booklet, printed step 4 on PDF page 6 precedes printed step 5 on PDF page 5. For the gyro, leave the final side beam off while fitting the two remaining axles, then close the mast. Use one hand to hold the loose beam or connector when pressing a pin in.

Stable numbers in the LDraw files identify individual pieces. Edit `steps` to split an action or change the order. Preserve the step IDs and adjust `sourcePages`. A loose module joins the chassis when its `join` step leaves the table. The `illustrations` entries identify moulded pin seats, special assembly arrows and cutaways through the base axle of a mounted sensor. Their coordinates are in LDraw units. The green marks use the projected socket shapes. A side view shows the fitted shaft over its supports when a hole lies between two opaque faces.

Use `roll` in degrees to rotate a view in the image plane. Set `fullInset` to keep the whole loose unit and its sockets in the second view. The `close` direction centres the picture on the joint and adds an orientation view. Step 134 uses `opposite` to show both outer entries into the sleeves and a single section through the seated bar.

For a cutaway, set `sectionView.eye` perpendicular to the shaft and `sectionView.up` towards the top of the inset. Step 69 looks up from the floor so that the sensor housing leaves the beam, sensor foot and lever visible around the axle.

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

The shared renderer checks socket visibility before adding the cutaway. It reports buried holes on steps 32–33 (pins through the underside frame), 69, 75 and 81 (the sensor carrier), 115 and 126 (the axle between the two halves of the bracket), and 140–141 (the two latches on each side). Check the marked outer openings in the main view and the seated tip in the side cutaway. The two parallel pins on the same side take the same depth. Recheck the entrance and seated length after moving either the support or the shaft.

## Fit checks

The model uses a 0.4 mm LDraw unit and a 20-unit stud pitch. Its 56 mm tyres and steel ball share one floor. The crossbar is the datum for lift travel. Measure from the illustrated position with the long white arms parallel to the motor. The identical knob wheels give a nominal one-to-one ratio. Clockwise shaft rotation seen from the output raises the fork. For the unpowered check in step 143 start at 0° and lift only to 45°. Stop immediately at any resistance. The CAD clearance test samples a wider arc up to 90° to examine the gear mesh. Do not run it down past the illustrated position. The arms intersect the sensor mounts by 25 degrees below it. The simulation samples the gears and nearby supports. It cannot measure motor backlash, cable stiffness or how much load the fork can carry.

Before powering the model, verify that the ball rolls, the tyres spin without rubbing, the battery clicks in and the leads stay clear of all wheels. Check the gyro loop behind the mast and the downward sensor clearance. Move the unloaded fork gently to check the mesh and stop at any resistance.

The lift lead goes in before the motor. At step 138 the top view hides the EV3 and pack to show the turn behind the left brace. Step 139 shows the seated bend. The clearance check samples a nominal 11.2 × 9.6 × 19.2 mm box as it slides through the frame and turns over the left motor. Measure the real plug with its latch and check the bend and slack on the build. Stop if the plug catches.
