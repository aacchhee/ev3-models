# Robots for the two standard EV3 sets

For editable building instructions see the [LDraw and JSON step plan standard](STEP-PLANS.md).

The five entries for 45544 cover the [LEGO Education Core Set models
and Robot Educator](https://education.lego.com/en-us/product-resources/mindstorms-ev3/downloads/building-instructions/).
The five entries for 31313 are the [main Home set builds](https://www.lego.com/en-gb/product/lego-mindstorms-ev3-31313).
See the [27 EV3Lessons designs](EV3LESSONS.md) for additional builds,
including [Enterprise and Discovery](#enterprise-and-discovery), or open
the [example catalog](examples/README.md).

**Offline development.** Every command in this section compiles a lesson
with Python and feeds simulated inputs to its EV3 instructions. Nothing
connects to the brick. The sensor and motor layouts have not been checked
on a physical build. Keep every motor and attachment lesson off the
brick pending review and supervised testing.

```powershell
python -m examples sets
python -m examples ev3lessons
python -m examples robotsquare
python -m examples fllcasts --find gyro
python -m examples puppy --steps
python -m examples gripp3r --steps
python -m examples color-sorter --csv simulated-sort.csv
python -m examples gyro-boy --csv simulated-balance.csv
```

Use the name in the first column with `python -m examples`. The
[standard classes](models.py) and [EV3Lessons classes](ev3lessons.py)
can also be used in your own decorated lessons.
Read the roles on the wiring table before choosing a program. A motor
on A can be a gripper, a leg or a steering mechanism.

## Education Core · 45544-1

| Name and class | Motor roles | Inputs | What the lesson demonstrates |
|---|---|---|---|
| `driving-base` · `DrivingBase` | B left, C right, optional A lift | Optional 1 touch, 2 gyro, 3 color, 4 ultrasonic | Straight segments and a 90° turn using wheel geometry. |
| `color-sorter` · `ColorSorter` | A medium feeder, D large conveyor | 1 home switch, 3 color | Run [two batches](robots/color-sorter/batch.py) in Brick Studio. The API example checks one piece. |
| `gyro-boy` · `GyroBoy` | D left, A right, C arms | 1 color, 2 gyro, 3 rear touch button, 4 ultrasonic | Record decisions for a PC balance simulation. The brick lesson leaves every motor idle. |
| `puppy` · `Puppy` | D left leg, A right leg, C head | 1 touch, 4 color | Stretch on a new pat and nod on a new colored treat. |
| `robot-arm` · `RobotArmH25` | A medium gripper, B large lift, C large swivel | 1 base switch, 3 elbow reference | Check unloaded motion first. A separate adult trial moves one soft foam block between two marks. |

Pass named connections at setup. Required roles default to the ports above.
List only the fitted Robot Educator accessories or use `None` to omit them.
The downward colour sensor projects about 4.5 mm beyond the touch button.
Use a narrow target in front of the left button or remove that sensor
before testing a wall stop. Check switch travel by hand with power off.
The lift replaces all front sensors. The rear gyro can stay. Inspect the connected types with
`class_name.profile.mismatches(devices)` before running a lesson. A scan
cannot tell which wheel is on the left or which way a sensor faces.

```python
from models import robot_for

Bare = robot_for("driving-base", roles=dict(left="B", right="C", lift=None,
                 touch=None, gyro=None, color=None, ultrasonic=None))
Sorter = robot_for("color-sorter", roles=dict(feeder="A", conveyor="D", index=1, color=3))
Passive = robot_for("gyro-boy", roles=dict(left="D", right="A", arms="C",
                    color=1, gyro=2, support=3, ultrasonic=4))
```

The [Education lessons](examples/core.py) use these starting assumptions.

- **Driving Base.** The nominal tyres are 56 mm across. Their centres are 300 LDraw units (120 mm) apart.
  Override `wheel_diameter` and `track_width` in metres for your build.
  Choose either the downward or the forward colour sensor. For the cuboid
  remove the front accessories and fit the lift. The port map lists the
  alternatives. One program cannot use both the lift and front sensors. The two knob wheels give
  a 1:1 ratio. Check the sign by hand first. Start with the long arms level
  as shown in the final lift drawing. Use `lift_cycle()` for one 45° rise
  and return. For a shorter stroke use `lift(30)`. Each call raises the forks
  by 1 to 45 whole degrees, pauses and returns by the same amount. There is
  no home sensor. With power off, check the level starting position before
  each run and after any interruption. Stop if the mechanism catches.
  The encoder must show the full rise both before and after the pause.
  Any difference ends the run before the reverse command. Check that the
  shaft returns to its initial reading and that the forks are level.
- **[Color Sorter](https://pybricks.com/ev3-micropython/examples/color_sorter.html).**
  For the two-batch program use [batch.py](robots/color-sorter/batch.py)
  and follow [the setup and stop procedure](robots/color-sorter/BATCH.md).
  The single-piece diagnostic in examples/core.py works as follows.
  Start with the carriage on its switch and the feeder indexed by hand.
  Check both motor types with the profile before starting. Hold one sample
  over the sensor with Enter released. When the bin number appears, put
  the sample in the chute. Clear both hands, then hold Enter. The example
  checks Enter after eight seconds and checks the home switch again.
  To cancel, leave Enter released. An unknown colour also skips movement. This is manual indexing. A pressed switch cannot establish
  the feeder position. The direct bin command checks the switch before
  travel, requires release before feeding and checks again between reverse
  steps. The return covers at most the outbound angle, in 18° increments
  followed by three 6° increments. An incorrect switch state ends the run.
  The program also checks signed encoder travel at the end of each
  stroke. Stop for an error greater than two counts from the original
  reference, or a missed click even inside that window. Two counts mean
  0.67 mm on D. Require at least 11 mm at the first click before running.
  A switch cannot interrupt an individual increment. After any fault, switch
  off and check both starting positions again. Check the cup by eye.
  At step 122, while the crank is exposed and disconnected, turn it
  halfway towards the yellow bushes and back down. After assembly, keep
  hands out of the mechanism. With power off, verify the cam points down
  and roll the empty carriage by hand as in steps 237 and 243. Stop at
  the first switch click or when the horizontal distance between the two
  marked centres reaches 10 mm (step 235), whichever comes first. Without a click,
  leave the power off and check the linkage.
  The nominal conveyor offsets from that click are 18°, 162°, 306° and
  450° (6 mm initial offset, then 48 mm per bin at 120 mm per turn).
  These estimates require calibration. Follow steps 240–242 to verify that
  positive D moves away from the switch and positive A turns the cam towards
  it. Start with the empty outlet 102 mm from the click. Run D for 36° at
  10 %, then A for 10° at 10 % and back at −10 %. Stop if either turns the
  wrong way. Check each bin empty before testing one sample. Stop and
  re-index by hand after any fault.

  For both mechanisms, check the encoder readings under supervision
  with an empty mechanism first. The Educator still checks exact travel.
  Verify physical tolerances separately.
  The encoder measures shaft rotation. Inspect the linkage and belt
  for slipping and check the actual end positions separately.
  The starting angle and full stroke must fit within ±32767°. An out-of-range
  reading or target ends the run. After checking the resting position by hand,
  you can set a software zero with `reset_motor_angle` before the sequence.
- **[Gyro Boy](https://pybricks.com/ev3-micropython/examples/gyro_boy.html).**
  Use the support stand. The sensor lesson logs angular rate, color,
  distance and a command every half second. Red or no echo requests
  stop. A nearby obstacle requests reverse. Green requests forward,
  blue right, yellow left and white reverse. The PC feeds the requests
  to a [simplified balance model](examples/control.py) with its own
  simulated tilt and rate. The measured gyro values are for inspection.
  **This cannot balance a physical Gyro Boy.** Real balancing requires
  continuous wheel feedback and fast motor updates. Normal lessons wait
  for motor actions to finish before reading sensors again.
- **[Puppy](https://pybricks.com/ev3-micropython/examples/puppy.html).**
  The short gestures assume a sitting puppy with a raised head, as in the last
  two steps of its guide. The nod converts five head degrees through the
  72-to-1 gearing. No hard-stop homing, speech, or full behavior simulation
  is attempted.
- **[Robot Arm H25](https://pybricks.com/ev3-micropython/examples/robot_arm.html).**
  With motor power off, set the empty gripper to the open pose with both
  crank pin pairs horizontal, set the links level with the yellow rings facing the colour sensor,
  and turn the base until its pointer presses the switch. Leave slack in
  the cables and clear the base sweep, the space beneath the lift and the finger pinch areas.
  Check the motor types against the profile before running the lesson.
  A high reading alone cannot establish that the links are level. The
  encoder checks alone cannot distinguish motor sizes. The lesson samples Enter
  once and requires the switch and at least 32% reflected light. If the reading
  at level is lower, stop and check the sensor and the reflector on the white beam. Never lift past
  level to seek a brighter reading or bypass the interlock.
  It checks all three motors before moving 10° away from the switch. If the switch
  releases, the base seeks back at 10% speed for at most 0.6 seconds and checks
  again after braking. Without confirmed contact the cycle ends before the other
  axes move. The lift then lowers 6°, the empty grip closes partway and opens,
  and the lift returns to level for another light reading. Completion brakes
  the motors before release. The lift may settle once released. Keep the gripper
  empty and hands clear throughout. The directions, clearance, switch travel,
  reference reading and release behavior still need a supervised bench check.
  The separate [adult foam trial](robots/robot-arm/START.md) uses
  `examples.core.arm_transfer` and the checked USB uploader's `--foam` option.
  Follow the empty, unpowered and loaded checks in that order as specified there.
  Motor A holds while B lifts, C slews 26° and B lowers to the second mark.
  The gripper opens before B lifts clear and C returns to the switch.
  Back stops the program. A fault or power loss can drop the arm and block.

## Home · 31313-1

| Name and class | Motor roles | Inputs | What the lesson demonstrates |
|---|---|---|---|
| `track3r` · `Track3r` | B+C tracks, optional A attachment | 4 infrared | Steering and beacon events. Try `claw`, `spinner`, `hammer` or `ball` for A. |
| `gripp3r` · `Gripp3r` | B+C tracks, A claw | 1 touch, 4 infrared | Drive on channel 1, open or close on channel 4, close by one increment on contact. |
| `ev3rstorm` · `Ev3rstorm` | B+C tracks, A tool | 1 touch, 3 color, 4 infrared | Drive and tool channels with a touch exit. Color is part of the profile and unused in this lesson. |
| `r3ptar` · `R3ptar` | A steering, B drive, D strike | 4 infrared | Steer, move and react once per approach. Switching sensor modes adds delay. |
| `spik3r` · `Spik3r` | A claws, B legs, D tail | 4 infrared, 1 touch for the package lesson | [Set both marks with the launcher empty](robots/spik3r/PYTHON.md). Confirm with Right. Walk, turn, grip and release or swing the tail once. |

These are [bounded adaptations](examples/robots.py) of the corresponding
[ev3dev examples](https://github.com/ev3dev/ev3dev-lang-python-demo/tree/99eb25392ff350a2f9a3c180c3892c29d1fa5a21/robots).
They use the port conventions shown above. Some build stages omit
equipment. The names `tracker`, `gripper`, `storm`, `snake` and `scorpion`
still work. Attachment motions are uncalibrated. Keep launchers empty.
Try `python -m examples hammer --keys 5 9 9 0 --steps` to inspect a
forward request followed by a single hammer cycle on a held beacon.

## Enterprise and Discovery

Sanjay and Arvind Seshan designed these modular bases. See the
[EV3Lessons parts notes](https://ev3lessons.com/en/RobotDesigns.html)
and the assembly guides below. The [six Python lessons](examples/community.py)
are original exercises for those builds.

| Kit and assembly guide | Bare base | With forward sensor on 4 | With two downward color sensors |
|---|---|---|---|
| 31313 · [Enterprise PDF](https://ev3lessons.com/RobotDesigns/instructions/Enterprise.pdf) | `enterprise` | `enterprise-range` · infrared | `enterprise-dual` |
| 45544 · [Discovery PDF](https://ev3lessons.com/RobotDesigns/instructions/discovery.pdf) | `discovery` | `discovery-range` · ultrasonic | `discovery-dual` |

**Project wiring.** The guides show the attachments and leave the cable
routing open. We use large motors on B (left) and C (right), looking
forward from the driver's position. On Enterprise the ports A to D face
the rear with C to the left of B, so these two cables cross. Optional connections are A for a
medium tool motor, 1 for touch, 2 for gyro, 3 for color and 4 for range.
The dual setup replaces touch on 1 with the **left** color sensor and
uses 3 for the **right** one. Each set supplies one color sensor, so
borrow the second from the other set for this exercise. A gyro on
Enterprise would also be an extra part. No lesson here needs the gyro
or tool.

```powershell
python -m examples enterprise --steps
python -m examples enterprise-range --csv simulated-ir.csv
python -m examples discovery-range --csv simulated-distance.csv
python -m examples discovery-dual --csv simulated-stripe.csv
```

1. **Bare base.** Both classes use the same Python function. Drive half
   a wheel rotation at 20%, pause for 0.3 seconds, reverse half a rotation.
   Wheel diameter and track width are deliberately unset. Supply a measured
   `wheel_diameter` in metres for `drive_straight` and also a measured
   `track_width` for `drive_turn`. The optional `robot.tool(degrees)`
   uses signed whole motor degrees from −180 to 180, excluding zero.
2. **Approach.** Sample and log before each of at most eight 0.2-second
   moves at 15%. Enterprise stops at infrared proximity 25 or lower.
   This is a relative scale. Discovery stops at 200 mm or closer, or on
   the ultrasonic no-echo reading of 2550 mm. Each move finishes before
   the next sample, so an object can be missed between readings.
3. **Follow a dark stripe.** Place the sensors near opposite edges of a
   broad stripe. Both classes share a proportional controller. A darker
   left reading calls for a left turn. For example, left 20 and right 30
   give steering +20. The controller limits steering to ±60 and requests
   at most eight 0.15-second moves at 20%. Two readings at or below 20,
   or two at or above 70, end the lesson with a `Check stripe` message.
   The last row then records zero speed and steering. No new move starts.

Open the simulated stripe CSV to compare `elapsed_ms,left,right,speed,steering`.
The last two fields are requests. The trace cannot verify the actual
path. Wheel direction, tool travel, stripe width and sensor thresholds
need calibration on each build. Keep these lessons offline for now.

## Write a class-based lesson

```python
from models import Puppy
from robot import brick_lesson

@brick_lesson(robot=Puppy)
def greet(robot):
    pet = robot.pressed(1)
    robot.log(pet)
    if pet:
        robot.stretch()
    else:
        robot.show("Waiting")

print(*greet().steps(), sep="\n")
```

The student chooses what happens with ordinary decisions. A class
method such as `stretch()` records several low-level actions at build
time. Use literal arguments for those commands. Hardware input decisions
belong in the decorated lesson. Each additional motor contributes to the
preview, feedback checks and release mask.

## Future read-only wiring check

The inspector accepts the ten standard names, all 33 EV3Lessons
lesson names, the [12 Home bonus builds](ROBOTSQUARE.md) and
[FLLCasts exercise identifiers](FLLCASTS.md) such as `fll-554`.
For example, `discovery` requires only B and C, while
`discovery-dual` also requires color sensors on 1 and 3. After the
offline phase, with the project environment active and the brick ID in
`$id`, `python -m inspect_model $id --model puppy` would compare current
device types with the Puppy profile using the existing two read requests.
It never launches a program or changes modes. Optional attachments are
marked with an asterisk. Missing optional devices are allowed. A wrong
device on an optional port is reported. NXT touch is compatible in a
touch position. For Color Sorter the profile requires a medium
feeder and large conveyor. Check the profile against a fresh device scan
before transfer. The stock individual motor opcode alone accepts either size.

Device types cannot establish orientation, cable swaps between identical
motors, sensor alignment, gearing or mechanism position. The inspector
is advisory. Compiled commands retain their own device checks. No
automatic model selection, upload or physical validation takes place.

## More designs

The [FLLCasts guide](FLLCASTS.md) lists selected complete robots by
material number and explains which mechanisms share a lesson. Check
each parts list for expansion pieces. The [Robotsquare guide](ROBOTSQUARE.md)
covers all twelve Home bonus models and their offline exercises.
