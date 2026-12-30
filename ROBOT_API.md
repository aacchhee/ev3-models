# Choose a robot for a Python lesson

Every current build has a class you can use directly or subclass. It combines
the original mechanism commands, reusable [sensor methods](NAVIGATION.md)
for the declared wiring and a `mission()` that runs the catalog exercise.
All of these compile to the same EV3 instruction set as a handwritten lesson.
**Use offline only during review.** No device is contacted by the examples below.

```powershell
python -m examples sets
python -m examples ev3lessons
python -m examples robotsquare
python -m examples fllcasts --find gyro
python -m examples ev3dev2
python -m examples fll-554 --api
python -m examples bobb3e --api
```

```python
from models import robot_for
from robot import brick_lesson, brick_method

class Loader(robot_for("bobb3e")):
    @brick_method
    def deliver(self):
        if self.drive_until_proximity(20, timeout=2):
            self.forks(-20)
        else:
            self.show("No delivery")

@brick_lesson(robot=Loader)
def lesson(robot):
    if robot.button(2):
        robot.deliver()

print(*lesson().steps(), sep="\n")
image = lesson().compile()
```

## What fits each build

Use `robot_for("name")` or `PROFILES["name"].configure()`. Call `.api()` on
the returned class to list its lesson methods, or `.signature("reflection")`
for one signature with the correct logical default. The original classes
remain available for existing lessons. The configured class checks the
wiring and adds the behaviors below. See [four more examples](examples/profile.py)
and the [complete method implementations](behaviors.py).

| Build | Try | What the brick does |
|---|---|---|
| `driving-base` | `lift(30)` | Raise and return the fitted lift |
| `robot-arm` | `at_home()`, `mission()`, `transfer_foam()` | Check the switch, reflector and unloaded motion. The adult foam trial is separate. |
| `color-sorter` | `bin_number()`, `sort_if_home()` | Resolve a color to a slot and guard the feeder |
| `gripp3r`, `track3r-claw` | `grip_on_contact()`, `engage()` | Act on contact or move the selected attachment |
| `enterprise-dual`, `discovery-dual` | `follow_line_dual(2)`, `align_to_line()` | Steer on the two readings and square up |
| `sambot`, `triple-torque` | `face_nearer(60)`, `at_edge()` | Compare two ranges or check either side of the ring |
| `rac3r`, `robodoz3r` | `bend(25, 800)`, `blade(20)` | Recenter a linkage or move the blade |
| `wack3m`, `mr-b3am` | `try_paddle(2)`, `feed_until_mark()` | Check clearance or index until a dark mark |
| `plott3r` | `pen(180)`, `move_x(20)`, `move_y(20)` | Lift the pen with half a turn, move the carriage or feed the paper |
| `fll-554`, `fll-354` | `drive_until_intersection()`, `path_clear()` | Check two outside sensors or all three echoes |
| `fll-1059`, `fll-404` | `move_x(10)`, `bend(10, 45)` | Index a plate or steer and return |
| `fll-788`, `fll-748` | `scan_strip()`, `count_marks()` | Read a color sequence or count button edges |
| `explor3r`, `mindcub3r`, `balanc3r` | `path_clear()`, `scan_sticker(0)`, `vibrating()` | Test a bumper and range, log RGB or check gyro rate |

The [profile index](studio/guides/INVENTORY.md) lists the families offered in
Brick Studio. Legacy Python exercises remain available for compatibility.
Only the entries in the index appear in the build catalogue.

## Wiring, drive geometry and direction

Start by matching each role to the cables on your EV3. Set sockets once
and pass the configuration into the model. For example, this Simple SuGO
layout has one edge sensor, a range sensor and an optional flag.

```python
from models import robot_for
from ev3lessons import SumoWiring

wiring = SumoWiring(left_motor="B", right_motor="C", edge_sensor=3,
                    ultrasonic=4, flag_motor="D")
Sumo = robot_for("simple-sugo", wiring=wiring)
```

Omit the flag or range sensor if absent. Use `second_edge` for a second
colour sensor. The original two-sensor build remains the default.
With a flag connected, set the flag upright by hand before each run and call
`zero_flag()` as the first lesson command. Use `move_flag(degrees)` for relative
travel within −80° to +30° of upright. The encoder guard checks cumulative
travel during the lesson. See [the flag example](EV3LESSONS.md#simple-sugo-with-standard-parts).

For other models, open **Map ports** in the Brick Studio editor’s EV3 robot menu. Select the model and copy the Python snippet into your EV3 Models program. The static build guide shows the suggested wiring.
For example, on Enterprise with only wheels and a colour sensor attached,

```python
from models import robot_for

left_motor, right_motor, line_sensor = "D", "B", 1
ports = {"A": None, "B": left_motor, "C": right_motor,
         1: None, 2: None, 3: line_sensor, 4: None}
Build = robot_for("enterprise", ports=ports,
                  wheel_diameter=0.056, track_width=0.120)
print(Build.profile.ports())
```

The example dimensions are placeholders. Supply measured values in metres.
The port map goes from logical names in your lesson to physical sockets.
Map both sides of a swap. Defaults, explicit arguments, waits, motion guards
and attachment commands all use that map. `.profile` describes the resulting
physical wiring for the device checker. Optional roles still require the
device when a program uses them. A raw `stop_all()` explicitly brakes all
four outputs wherever available. On completion or a reported fault, the lesson
releases the outputs in its compiled motor mask, including motors in branches
it skipped. Calling `stop_all()` includes all four outputs in that mask.
For example, the standard Discovery drive uses B and C. Endeavour
calls `stop_all()` before reporting its result.

- `drive` uses the original shaft coordinates. `move` uses body-forward
  speed on a differential chassis, with time, motor degrees or rotations.
  `drive_straight` and `drive_turn` use the effective wheel diameter.
  A signed `gear_ratio` is motor revolutions per forward wheel revolution.
  The default is 1, with +3 for Triple Torque and -1 for Wytch3, BOBB3E,
  DINOR3X, EV3D4, EV3MEG, KRAZ3, ROBODOZ3R, DroidBot Model C and Upright Rover, one core set, whose
  motors drive backwards on positive power. Frankenstein and Strange Bot additionally reverse the left shaft
  for body-relative commands.
  On tracks use an effective rolling diameter and measure turn slip.
- Ready-made wheel moves and `mission()` use the sign of the configured
  gearing, including remote control, steering and sensor-triggered moves.
  Reversing the sign reverses wheel motor speeds and leaves steering
  linkages and attachments alone. Fixed travel stays in motor units.
  For example, Triple Torque's `quarter_wheel()` still requests 270 motor
  degrees, which gives a quarter wheel turn with the original 3:1 gearing.
  Calls to `drive()`, `motor()` and `motors()` in your own lessons and
  methods keep their raw motor directions.
- RAC3R has a steering linkage. Start straight and use `mark_straight()`
  before `steer_to(-25)` for left or `steer_to(25)` for right. Its
  `bend()` also drives and returns to centre. The default logical roles
  are steering A, left B, right C and infrared 4. Remap them with
  `robot_for("rac3r", roles={"steering": "D", "infrared": 1})`.
  Walkers and paired
  linkages retain bounded shaft commands. Stationary mechanisms expose
  their individual axes. Input-only builds reject motor and brake actions.
- `mission()` expands the existing exercise inline, preserving the tighter
  of its own and the caller's while-loop limits. A combined lesson still has
  one log schema and the existing step, loop, drive and row limits.
  The same original warnings apply to short drives and positioning.

### Robot Arm H25

Set the five sockets together. For example, this build moves the swivel to D,
the base switch to input 4, and the elbow reference to input 2.

```python
from models import robot_for

grip_motor, lift_motor, swivel_motor = "A", "B", "D"
base_switch, elbow_reference = 4, 2
Arm = robot_for("robot-arm", ports={"A": grip_motor, "B": lift_motor,
                                  "C": swivel_motor, 1: base_switch,
                                  3: elbow_reference})
```

For the default wiring, follow the [adult setup and stop check](robots/robot-arm/START.md).
The program checks all three motor sizes on entry. A missing or wrong-size
motor gives the same “No motor” fault. Trace the large motors by hand.
The checked uploader uses only the default wiring. Leave the unused output
empty, including on remapped builds. The final stop covers all four outputs.

The profile requires the medium gripper motor, both large motors, the touch
switch and the colour sensor. `at_home()` checks the switch and 32% reflected
light from the two yellow rings on the white bracket. Level the links by eye
first. Reflected light alone cannot determine the angle. Set the mechanical start pose by hand as described in the [model
notes](MODELS.md#education-core--45544-1). `index_arm()` records software zeros
and confirms that all three encoders are accessible without moving the arm.
After `index_arm()` and `swivel(10)`, check that the switch has released.
Only then call `home_base()`. It requires −30 ± 2 shaft counts and takes up to
four steps of at most eight counts with a 150 ms deadline each. It checks
contact between steps and requires both the switch and the original count
within two degrees after braking. The empty check reads both sensors again
after the elbow and fingers return.

The axis commands are relative jogs. Base `swivel(degrees)` allows up to 30°
per call through the 12-to-36 gear pair. Positive joint travel moves away from
the switch at negative shaft speed. Lift `elbow(degrees)` allows up to 10° per
call through the 8-to-40 gear pair. Positive joint travel lifts at negative
shaft speed. Keep cumulative travel within 30° of base home and within 10° below level.
Each jog stops with a fault if the motor does not turn or drops out. It does not
compare the sign of the count or the direction of the joint. After a reversed base
or swapped large motors the switch should stay pressed, so the mission ends before
it uses the lift and gripper. Nothing on the robot detects a reversed lift. The
jaws close first from the open pose whichever way A turns. Watch the first move of
each motor as shown in the [adult check](robots/robot-arm/START.md).
Never raise past level to seek a brighter reading. Stop if the 32% reference
is absent there. The unloaded `lift_object()` check lowers the arm before
closing and reopening the fingers, then returns to level. The underlying
`empty_stroke(6)` checks only that the motors turn. Use it only after confirming
the same start pose, empty fingers and full clearance. `grasp()` closes the empty
gripper 35 motor degrees at positive
speed, and `open_grip()` reverses that stroke. The catalogue `mission()`
is the unloaded check.

Only after the [adult preflight](robots/robot-arm/START.md), the separate
`examples.core.arm_transfer` example calls `transfer_foam()`. It requires
Enter at launch, then Enter released and Up held. It verifies all three
signed shaft angles to ±2 counts at each pose, including the two
holding axes. It checks switch state and requires at least 32% reflection
at the raised positions. It cannot detect a slipping jaw or a missed gear.
Motor B targets +30 at pickup, +2 in transit and +34 at placement.
After opening, B returns to its original zero. A reading above level aborts.
C targets −78 during placement. From 10° clear, C approaches the original
index in up to four steps of at most 8 motor degrees (150 ms per step).
The switch and index must agree after braking. A stays at +35 until set-down.
Release of Up is sampled between moves only. Use Back to stop immediately.
Power loss or a fault can release the arm and load. Follow the full reset
procedure before any restart.

## Limits of the offline evidence

The [catalog tests](tests/test_profiles.py) compare original and reusable
mission bytes, replay all input and output ports in reverse order, exercise
the public methods and try invalid bindings. The fixtures cannot establish
actual wire routing, home positions, clearances, calibration or stopping
distances. The PLOTT3R guide wires the carriage (X) to A, the pen lift to B and the
paper feed (Y) to C.
Confirm axis assignments before use. See [standard sets](MODELS.md),
[EV3Lessons](EV3LESSONS.md), [Robotsquare](ROBOTSQUARE.md) and
[FLLCasts](FLLCASTS.md) for the original assumptions and design credits.

Only devices represented in the profiles are supported. The passive
profiles retain their restrictions. Balance and rotor exercises use
simulation or logging. Cube scanning requires manual sticker presentation
and the PC solver. Panel stand-ins count or display inputs. There is no
automatic balancing, rotor operation, catapult actuation or powered cube
solving in this draft. NXT chassis entries require an EV3 conversion.
