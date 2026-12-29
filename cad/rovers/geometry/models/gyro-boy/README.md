# Gyro Boy · LEGO Education 45544

Use the [illustrated guide](BUILD.md) or the [reader data](../../../../../robots/gyro-boy/guide/model.json).
[Credits and source](CREDITS.md) include the 119-page LEGO guide. Each new step
links to the corresponding PDF page. This sequence builds small units separately,
fits the two sensor carriers before their long pins, and routes cables in stages.

From step 66 a helper holds the robot upright with both tyres on the table.
Grip a drive motor housing at a yellow mark in the detail, clear of loose
cables, moving parts and pins. Keep holding during separate table builds,
while using the stand at 137–147 and after removing it for the arms.

At steps 73 and 79, hold the carrier against the motor tabs and push both long
blue pins all the way in from outside. LEGO starts the pins on page 41 and
finishes them on pages 43 and 45. Here the carrier goes in first so the
holes can be aligned before the long tips enter.

At steps 93–97, hold leads 2 and 3 straight up above the gyro while fitting
the long axle in front of them. At 98, bring both forwards over the axle
between the blocks. Hold the ends up as the blue beam and both tread links
go on. At 101, swing the ends high over the hinge and down the front.
LEGO page 77 shows both leads hanging behind the second tread link. Here they
lie over it. Keep both leads clear of the knob wheels. At 125 and 130 drape the drive
leads over the red collars, inside the posts. Keep any spare cable in loose
curves away from the tyres. The coloured cables show positions for the leads
as you work, including the two changes of grip before the joins.

Every step that connects a lead has a close-up of the open socket with the
plug in line and its offset latch in view. Slide the plug in
straight until the latch clicks. Press the latch to release it. When a
caption names a lead, the picture labels it with its port. Step 202 labels
all seven.

At steps 149–153 and 175–179, fit the black ring from inside the opening,
then snap on the fork. LEGO pages 84–85 and 100–101 show the red stop started
early. Here it stays loose until the frame is on the shoulder, so its tip
can enter the grey beam directly.

LEGO finishes the robot's left side before the EV3 goes on and the right side
after it. This guide does the reverse at steps 134–137 and 144–147, and fits
the red bars to the left post first at 125. The LEGO pages linked there show
the same work on the opposite side. The two posts at 115–122 and 126–133 link
to the pages for their own side.

## Parts and ports

Build the stand from 48 pieces and the body from 235, including the EV3 and
rechargeable pack counted separately. All come from one 45544 set. The seven
black leads are counted separately. The colours in the guide tell the routes
apart, and the port labels let you follow them without relying on colour.
The paths show one way to leave a loop clear of the mechanisms.

| Port | Device | Length |
| --- | --- | --- |
| A | Right large motor, yellow beam and colour sensor side | 25 cm |
| D | Left large motor, gyro and ultrasonic side | 25 cm |
| C | Medium motor driving the two shoulders | 50 cm |
| 1 | Colour sensor on the right arm | 35 cm |
| 2 | Gyro on the left motor, socket up and arrows facing right | 25 cm |
| 3 | Rear touch sensor | 25 cm |
| 4 | Ultrasonic sensor on the left arm | 35 cm |

Directions use the robot's left and right as it faces forward. Keep B free.
The yellow beam is on the robot's right and the gyro on its left, as on LEGO
pages 43 and 45. The printed arrows face right, so the sensor turns about the
wheel axle line. Turning it around would reverse the sign of its reading.
This guide connects the left drive to D first, then the right drive to A.
Keep the leads on their own sides.
The historical step IDs with left and right in their names identify the
subassemblies as viewed from the front. Use the directions above for wiring.
Fit the rechargeable battery shown on page 78. Six AA cells under their own
cover are the backup. They change the mass distribution and need a separate
balance check.

## Change the batteries

The rechargeable battery is charged in the finished robot, with one exception
to the rule that the way in front of the socket stays free for 30 mm and 8 mm
wide. The second tread link from step 101 hangs in it, as in LEGO's guide. At
the drawn angle 21 mm is free, and 22 mm when the link hangs straight down.
Behind that the plug meets the clip of the link on its hinge, so swinging does
not help. Folded back, the link would lie in the first link and its pins.

The link unclips forwards or downwards past all other parts, and then the way
is free for at least 50 mm. Clip it on again after charging. Leads 2 and 3 pass
4 mm from the middle of the plug, so push them aside first. The overview says
both, and step 203 repeats what to do with the link. The length of the real
plug has not been measured. If it needs no more than 21 mm, the link can stay.

The motors and the frame between them cover the lid for AA cells. The last
section, steps 203 to 208, is our own. It takes the white L beam and the grey
bent beam off the left side, slides the EV3 to the left off its two pins and
lays it screen down in front of the robot. Leads 1 and 4 are long enough to
stay plugged in. A, C, D, 2 and 3 come out of the EV3 first. These steps are in
no count of steps or parts.

The section stands under batteries in plan.json, drawn by
[batteries.py](batteries.py). In each step off names the placements that move,
after the steps whose parts are already away, pull the drawn offset and to the
place of the EV3 under places. The lid replaces the rechargeable battery there.
Its routes hold the leads that are moved aside or travel with the EV3. Leads
under unplug or move are drawn in colour, plugs under stay remain in the EV3.

## Checks with the EV3 off

1. Hold the robot on a level surface with both tyres touching it. Place the
   stand behind the wheels with the red pair nearest the wheels. Keep a hand on
   the robot and let the rear sensor housing settle on the black block between
   the white beams. The red button remains free. At exact vertical the model
   leaves 0.4 mm below the case at the block and 0.8 mm at the white beams.
2. Check both wheels turn without rubbing. Check the two knob-wheel pairs mesh.
   The arms must clear the tyres and the leads must stay slack as the shoulders
   move. Keep the touch button, screen and keys accessible.
3. Check the loop from C passes under the rubber link without touching the
   red button. Move both arms gently through a short arc and make sure the
   black panels stay in place. Check that the rechargeable pack clears both
   motor leads and that each plug sits straight in its socket.
4. Keep the robot still during gyro calibration. The sound and button prompts
   on LEGO page 119 belong to its original program. These drawings do not
   validate an autonomous balancing program.

## Regenerate

Use Python 3.12.14 with NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0,
Open3D CPU 0.19.0 and DejaVu Sans regular and bold. The repository's
[parts archive](../../../../../ldraw/README.md) is pinned by
[SHA-256](../../../../../ldraw/used-parts.sha256). From the repository root run

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
m=cad/rovers/geometry/models/gyro-boy
python tools/prepare_drawings.py
python cad/step_plan.py "$m"
python "$m/build.py" --images --routine-inputs
python "$m/build.py" --only 48,gyro-carrier,165-166 --output build/preview
python "$m/build.py" --only cover --output build/preview
```

Edit placements in model.ldr. Its numbered placement IDs remain stable while
plan.json controls the 202 building steps. The LDraw STEP separators group
mechanical checks independently of the assembly order. The plan also holds
captions, pages, camera directions, pulls, sections and cable control points.
[leads.py](leads.py) seats a moulded plug in each socket and draws the flat
cable between the two plugs with [flat_cable.py](../../../../flat_cable.py).
A route may set the direction of the flat face at a control point under flat.
Under level it may set the up direction for the latch of a loose plug.
The renderer uses the common drawing and socket tools. The optional Quarto
manual includes the generated four-language _steps.qmd. After importing
the checked drawings and step text, run the following from the repository
root with Quarto 1.9.35. Render in the source folder to embed the local
illustrations. Select a language before printing the overview and steps.

```sh
(cd cad/rovers/geometry/models/gyro-boy && quarto render manual.qmd)
mv cad/rovers/geometry/models/gyro-boy/manual.html build/gyro-boy/
```

Compare the scratch output in build/gyro-boy before replacing the three text
files here and model.json, cover.webp, N.webp and N-d.webp in robots/gyro-boy/guide.
Where separate in the plan names a step, its close-up has two pictures, N-d.webp
and N-d2.webp. Step 203 has one for each row of ports. Keep to two, since the
reader draws every step smaller once one step has three.
The selected-step command writes only its requested plates. To verify the
saved reader, parts trays and connected components, run

```sh
python "$m/build.py" --check --routine-inputs
python -O "$m/build.py" --check
python "$m/clearance.py"
python tools/check_education.py gyro-boy
python ldraw/check.py "$m"
python tools/hole-marks/check_shapes.py
python tools/routine-check/count_guide.py robots/gyro-boy/guide/model.json --sets 45544
for unit in stand body
do
  python tools/routine-check/routine.py "build/gyro-boy/$unit/models/gyro-boy/model.ldr" --sets 45544
done
```

The stand and body rest against each other. Check each separately. The body
report starts at step 35 of the guide. Each part-ids.json maps the checker’s
one-based placement numbers to stable LDraw IDs. The eight bush contacts in
joint-exceptions.json require the coaxial axle tips verified by checks.py.
The flexible link 45590 has a 20 LDU physical width. One of its socket
primitives extends beyond that width into the neighbouring connector.

The collar check projects each 6558 stop onto its socket axis during
insertion. It checks all three layers on each of the 23 pins, including
the loose stand pads and the later shoulder frames. The wheel and arm
check compares swept radii about parallel axes.

At step 140, keep A and D against the motors and drape them over the rear
bars. Rest 2 and 3 over the front tread links and spread 1 and 4 on the table.
Watch the edge of the battery as you slide the EV3 into place at step 141.
Stop if a cable catches.

The cable check follows each flat ribbon, 6.4 mm wide and 2.4 mm thick, from
plug to plug every 2 LDU (0.8 mm). It reports the length from tip to tip, the
least bend radius over the flat face and on edge, the gap to every part in
place at that step and any crossing with a part or another lead. The limits
are the stock length, 3.5 mm over the flat and 8 mm on edge. These are working
limits for the drawings, since LEGO publishes no bend radius for these leads.
Both plug housings of each loose lead are included in the table height.

The plug check slides each of the 14 connected housings 60 LDU (24 mm) along
its socket past the parts in place at that step. It also measures the room
beside the seated latch. Reach past nearby parts with a fingertip or a thin
tool still needs a trial on the kit.

The join check moves the incoming solids against the held leads at intervals
of at most 2 LDU (0.8 mm) along each modelled insertion. The four changes of
hold after 97, 101 and 125 use 51 poses between adjacent paths, interpolated
at matching fractions of their lengths. The extra forward arc at 101 takes
the free plugs over the new hinge. These poses describe the route and can
shorten the drawn span as the free end travels. Real slack, stiffness and the
force needed to clip the hinge are outside this check. It checks the loose
brick separately, with the battery flat on the table.

The battery check takes the finished robot apart in the order of steps 203 to
208. It slides the five plugs out of the EV3, moves each unit along its drawn
offset every 4 LDU (1.6 mm) and compares the shared volume with every part
still in place. It lifts the lid 44 mm from the EV3 on the table. Every lead of
each drawing gets the cable check above with the units on their way out and
the tabletop. How the leads move from one drawing to the next is not modelled.

For a short arm sweep the check moves the plug and the first three cable
points with each sensor, allows the next point to move halfway and holds the rest
fixed. It samples opposite shoulder angles from −20° to +20° every 5°.
Check plug access, cable flex, grip, gear backlash, stand contact and
balance on the actual kit before attempting powered motion.
