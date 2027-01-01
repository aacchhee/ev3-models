# EV3Lessons builds

All 27 designs on the [EV3Lessons Robot Designs page](https://ev3lessons.com/en/RobotDesigns.html)
have a Python class, a device profile and an offline lesson. The four extra
Enterprise and Discovery sensor options and two adaptations, Simple SuGO Standard
and Flipper Sumo Core, bring the total to 33 examples.
Use the links below for the designers' building guides. Please credit
the designers and EV3Lessons in class. The Python exercises are original
and do not require the designers' programs.

```powershell
python -m examples ev3lessons
python -m examples droidbot-2 --csv simulated-stripe.csv
python -m examples porter --steps
python -m examples quadcopter --csv simulated-mixer.csv
```

**Keep these exercises offline.** The commands above compile and trace
locally. They do not connect to an EV3. Each replay uses fixed samples from
[the catalog](examples/catalog.py). `--keys` takes one IR remote code for
Wytch3 and Flipper SumoBot. Try 0 for idle, 5 for forward or 9 for
the alternate action. Enter in the table means one simulated press of
the brick's center button. [CSV files](https://github.com/aacchhee/ev3-libs/blob/main/SENSORS.md) record synthetic data
here. If a lesson is later run on an EV3 it reads real inputs.

## Choose a chassis

Port assignments are project defaults, including where the guide leaves
cabling open. Unless indicated, the pair is B left and C right, both
large. Read `python -m examples ev3lessons` for the complete profiles.
An asterisk marks an optional device. Kit numbers describe the base set.
Extra parts and substitutions matter, even for builds with a named kit.

| Design and instructions | Lesson | What to inspect in the replay |
|---|---|---|
| [DroidBot 2.0](https://ev3lessons.com/RobotDesigns/instructions/droidbot2instructions.pdf) · Seshan brothers | `droidbot-2` | 45544 plus a second EV3 color sensor. Follow a stripe with 1 left and 3 right. |
| [COR3](https://ev3lessons.com/RobotDesigns/instructions/COR3.pdf) · Michael Buss Andersen | `cor3` | 45544. Direct drive B/C, geared A, button 1 and colour 4. Set the empty tool 34° forward. Enter rolls 30°, dips 15° and returns if the button is clear. |
| [DroidBot Jr](https://ev3lessons.com/RobotDesigns/instructions/DroidJR.pdf) · Seshan brothers | `droidbot-jr` | 31313. The IR sensor on 4 looks backwards. The PDF omits it, so our steps take it from the authors' digital model. Reverse in short moves and stop at relative proximity 25. It has no `drive_until_obstacle()` or `drive_until_proximity()`, since both drive forwards. |
| [HOMI3](https://ev3lessons.com/RobotDesigns/instructions/HOMI.pdf) · Markus Böge | `homi3` | 31313. Single color sensor on **1**. Compare five readings against a target of 45%. |
| [Enterprise](https://ev3lessons.com/RobotDesigns/instructions/Enterprise.pdf) · Seshan brothers | `enterprise` | 31313. Half-turn out and back. Add `-range` for IR or `-dual` for two color sensors. |
| [Endeavour](https://ev3lessons.com/RobotDesigns/instructions/Endeavour.lxf) · Seshan brothers | `endeavour` | 45544. Touch on 1, 200 mm or closer, or no echo on 4 ends the approach. |
| [Driving Bas3](https://ev3lessons.com/RobotDesigns/instructions/DrivingBas3.pdf) · Ahmad Sahar | `driving-bas3` | 31313. Enter checks the empty fork on A then reverses. In Brick Studio use [fork.py](robots/driving-bas3/fork.py). |
| [Discovery](https://ev3lessons.com/RobotDesigns/instructions/discovery.pdf) · Seshan brothers | `discovery` | 45544. Add `-range` for ultrasonic or `-dual` for two color sensors. |
| [Compact Bot](https://ev3lessons.com/RobotDesigns/instructions/compact-bot_ball-caster.lxf) · Brian Wheeler | `compact-bot` | [Build instructions](cad/lessons/geometry/models/compact-bot/BUILD.md). The 45544 set includes both studded 3L axles. Borrow a third large motor from another 45544 or 31313. B left, C right, A centre attachment, optional gyro 2. Enter checks reverse and the attachment. For a different layout pass `ports=CompactWiring(left_motor="D", gyro=None).ports()` to `robot_for` using `CompactWiring` from `ev3lessons`. |

See the [Enterprise and Discovery guide](MODELS.md#enterprise-and-discovery)
for measuring wheels, using the optional motor and interpreting steering.
The extra color sensor can come from your other set.

## Set up the classroom rovers

Looking forward from the brick, connect the large left and right drive
motors to B and C. Positive drive speed moves both wheels forward. Connect
the optional medium tool motor to A and the optional gyro to 2. The stock
wiring for sensors on 1, 3 and 4 depends on the lesson.

| Profile | Input 1 | Input 3 | Input 4 |
|---|---|---|---|
| `discovery` | Touch, optional | Right color, optional | Forward ultrasonic, optional |
| `discovery-range` | Touch, optional | Right color, optional | Forward ultrasonic, required |
| `discovery-dual` and `droidbot-2` | Left color, required | Right color, required | Forward ultrasonic, optional |
| `endeavour` | Front right touch, required | Center color, optional | Front left ultrasonic, required |

The two dual-color builds need a second EV3 color sensor. Unplug the touch
sensor before connecting the left color sensor. Both color sensors face the
floor. On Endeavour, use `center_color` for the downward sensor
on the chassis centerline. The lesson checks the bumper and range before each of five
150 ms forward moves. It brakes and stops on touch, a range of 200 mm or
less, no echo (2550 mm), or when all five moves have been used.

Before driving, compare the connected device types with the chosen profile
using `Rover.profile.mismatches(connected)`, where `connected` maps physical
socket names to EV3 device type numbers. Check for two large drive motors
and a medium tool motor if fitted. The runtime can detect a missing motor
or a mixed drive pair, but accepts two matching medium motors for the drive.
It also accepts a large motor on a tool output. Check left and right by hand.

Pass named socket assignments at setup. For example, this Endeavour uses D
and B for the drive, touch on 2 and range on 1. Use `None` for an optional role
you want to omit from the configuration.

```python
from models import robot_for
from robot import brick_lesson

Rover = robot_for("endeavour", left_motor="D", right_motor="B", tool_motor=None,
                  touch=2, gyro=None, ultrasonic=1)

@brick_lesson(robot=Rover)
def approach(robot):
    robot.mission()

print(*approach().steps(), sep="\n")
```

The built-in Python demos accept the same named assignments. For the dual-color
profiles use `left_color` and `right_color`. Their lessons use `left_reflection()`
and `right_reflection()` to keep the stripe readings in physical left-to-right
order when the cables are swapped. The `ports` map remains available in
`robot_for` and can be used on its own.

Call `robot_for` again to change a rover's wiring. Use `Rover.profile` to
inspect its physical wiring and `Rover.connections` to look up the physical
socket for a logical port. For example, if `tool_motor="C"`, a lesson's
`motor_to("A", 80)` still uses logical A for the tool. Its target and position
check in the preview use A. The encoder zero and drive lines show physical C.

### COR3 setup and stop checks

Use the [illustrated adaptation](cad/classroom/geometry/models/cor3/BUILD.md).
Face the tool from behind the brick. The left large motor is then the one on the
button side, and the right one is on the colour side. They drive the wheels
directly. The medium motor lowers the empty tool through two equal-ratio
gear pairs. Set all five roles in one place, for example with different sockets.

```python
from ev3lessons import Cor3Wiring
from models import robot_for

wiring = Cor3Wiring(left_motor="C", right_motor="D", tool_motor="B",
                    bumper=3, floor_sensor=2)
Rover = robot_for("cor3", ports=wiring.ports())
```

For the default wiring, follow the [adult setup and stop check](robots/cor3/START.md).
The program checks all three motor sizes on entry. A missing or wrong-size
motor gives the same “No motor” fault. Trace the large motors by hand.
The transfer command uses the default example only.

Compare the device types with `Rover.profile.wiring` before using the lesson.
Reading the encoders alone cannot confirm the motor sizes. With power off, set
the empty tool about 34° forward from vertical. Keep fingers away from the gears
and leave room to roll in both directions. The test samples Enter once, checks
all three encoders and reads the bumper. With the bumper free it logs the floor
reading and turns both wheels 30° forward. It samples the bumper again before
dipping the tool 15° and reversing the wheels 30°. Either contact ends the
sequence. The two samples do not provide continuous collision protection.

`attachment(degrees)` accepts a whole number from 1 to 15. It lowers the tool
and reverses the same distance. After a fault, switch off and reset the pose
by hand before retrying. The motors release at the end. Keep clear of the tool.

## NXT designs converted for the EV3

**All seven conversions require an EV3 brick.** They target the chassis
and sensor roles. An NXT brick cannot start these files. Use EV3 color in
place of NXT light/color and EV3 ultrasonic in place of NXT ultrasonic.
Touch inputs accept EV3 or NXT touch sensors. The inspector marks these
rows `NXT+EV3`.

Keep the NXT motors in Cyberbot, NXTBot, NXT Driving Base, NXT Camp Bot
and the Four-Wheel Drive Sumo Bot. By calculation, EV3 large motors do
not fit their mounts. In other designs, adapt the mounts and recheck gearing and direction after
changing motors.

| Design and instructions | Lesson | EV3 exercise |
|---|---|---|
| [Cyberbot](https://ev3lessons.com/RobotDesigns/instructions/cyberbot.lxf) · Seshan brothers | `cyberbot` | Touch on 1 overrides the floor sensor on 3, which takes the place of the front motor. |
| [NXT Rov3r](https://ev3lessons.com/RobotDesigns/instructions/NXTRov3r.pdf) · Ahmad Sahar | `nxt-rov3r` | Either bumper on 1 or 2 ends the approach and requests a short reverse. |
| [NXTBot](https://ev3lessons.com/RobotDesigns/instructions/NXTBot.lxf) · Tim, Team Cassapeia | `nxtbot` | Touch in front on 1 selects a reverse arc, touch at the back on 2 a forward arc. Both together hold still. |
| [NXT Driving Base](https://ev3lessons.com/RobotDesigns/instructions/NXTBase.pdf) · Muhannad Al-Khodari | `nxt-driving-base` | Compare half-turn travel with the Enterprise program. |
| [NXT Camp Bot](https://ev3lessons.com/RobotDesigns/instructions/campbotNXT.lxf) · Sam Last | `nxt-camp-bot` | Enter requests one 60° motor nudge. |
| [DomaBot](https://ev3lessons.com/en/RobotDesigns.html) · Damien Kee | `domabot` | Touch on 1 requests reverse with an orange indicator. |
| [Four-Wheel Drive Sumo Bot](https://ev3lessons.com/RobotDesigns/instructions/4WheelDriveSumoBot.lxf) · Sam Last | `four-wheel-sumo` | Edge on 3 has priority over ultrasonic approach on 4. |

## Sumo exercises

When updating a Triple Torque program, remove any compensation for the old
−3 ratio. The corrected ratio is +3. A single `reflection()` now defaults to
the left input 3. Use `reflection(1)` for the right side with the guide wiring.
Set the ports once with `TorqueWiring` before calling `at_edge()` or `mission()`.
Pass a literal threshold from 0 to 100, as in `r.at_edge(55)`. For a threshold
stored in a variable, use
`r.left_border_light() >= level or r.right_border_light() >= level`.

These short exercises use synthetic samples. Floor checks are not
continuous protection. No lesson simulates contact, another robot, an
elevated ring or a full competition round. Only use the light test objects
described in the individual ring programs on the floor.

| Design and instructions | Lesson | What to inspect |
|---|---|---|
| [Triple Torque Battlebot](https://ev3lessons.com/RobotDesigns/instructions/TripleTorqueBattlebot.lxf) · David Luders | `triple-torque` | [Build instructions](cad/lessons/geometry/models/triple-torque/BUILD.md). Use 45544 plus one large motor and one colour sensor from another 45544 or 31313. A lifts, B left, C right. Either edge (3 left, 1 right) triggers retreat. Use the [calibrated cardboard target](robots/triple-torque/PYTHON.md) and [ring.py](robots/triple-torque/ring.py). Inverted motors and one 12-to-36 mesh give +90 wheel degrees for +270 motor degrees. Use `ports=TorqueWiring(left_motor="D", left_edge=2).ports()` with `robot_for` and `TorqueWiring` from `ev3lessons`. The centre button arms a bounded approach. The drive creeps near the lip and checks the floor before ranging. The direct lift turns 5° twice, lowers and backs off. |
| [Simple SuGO with standard parts](https://ev3lessons.com/RobotDesigns/instructions/EV3SuGo.pdf) · Phil Malone, GEARS | `simple-sugo-standard` | [Build instructions](robots/simple-sugo-standard/BUILD.md). 45544. B left, C right, 3 left colour, 4 ultrasonic. Optional 1 right colour from another set and D flag. Positive travel moves the flag forward. |
| [Simple SuGo Bot](https://ev3lessons.com/RobotDesigns/instructions/EV3SuGo.pdf) · Phil Malone | `simple-sugo` | Large motors on **A and D**, color on **1 and 4**. Retreat from a bright edge. This exercise leaves the third-party SumoEyes interface unused. |
| [SamBot](https://ev3lessons.com/RobotDesigns/instructions/SamBot.pdf) · Anderson Harayashiki Moreira | `sambot` | Two EV3 ultrasonic sensors on 2 and 4. Scan a [single box](robots/sambot/PYTHON.md) from both sides before driving under its lip. [ring.py](robots/sambot/ring.py) expects a background echo. The separate face_nearer exercise only compares two ranges. |
| [Flipper Sumo Core](https://ev3lessons.com/RobotDesigns/instructions/Flipper.lxf) · David Luders | `flipper-sumo-core` | [Core Set 45544](robots/flipper-sumo-core/README.md). B and C drive 56 mm wheels 136 mm apart. A turns the equal gears 15°. Colour on 3 takes priority over ultrasonic range on 4. Use the [setup](robots/flipper-sumo-core/PYTHON.md) and [ring.py](robots/flipper-sumo-core/ring.py) for the guarded approach. |
| [Flipper SumoBot](https://ev3lessons.com/RobotDesigns/instructions/Flipper.lxf) · David Luders | `flipper-sumo` | 31313. Color on 3 overrides IR on 4. A bright edge reverses even on a flipper request. |

## Mechanisms and other builds

For the EV3 Porter build use the [motor-checked Porter.rbf procedure](robots/porter/FOLLOW.md). Its Studio file is for simulation only.

For Seesaw and I'm Possible Too, use the setup in Projects before opening the linked file in Brick Studio. These exercises add removable floor or contact materials. Check strokes with power off. Connect the EV3, choose Run on robot, then press and release the centre button. Keep hands and cables clear. Press Back immediately if the model jams, slides out of control or pulls a cable tight. Switch off and restore the start pose before every run.

| Design and instructions | Lesson | What to inspect |
|---|---|---|
| [Quadcopter](https://ev3lessons.com/RobotDesigns/instructions/Quadcopter.pdf) · Seshan brothers | `quadcopter` | Two 45544 sets cover the 185-piece display and optional 51-piece [controller](https://ev3lessons.com/RobotDesigns/instructions/Controller.pdf). Keep both EV3s off and all cables out. Four large motors on the airframe, one medium on the separate controller. The virtual mixer logs requests only. |
| [Wytch3](https://ev3lessons.com/RobotDesigns/instructions/wytch3.pdf) · Ahmad Sahar | `wytch3` | 31313 tracked base. IR on 4 selects a twirl or a short ride forwards. C is on the witch's left, B on her right. By calculation she looks away from the motors' positive direction, so forward power is negative. A turns the broom blades. |
| [Seesaw](https://ev3lessons.com/RobotDesigns/instructions/Seesaw.pdf) · Young-jun Yi | `seesaw` | 45544 + 45560. [rock.py](robots/seesaw/rock.py) alternates B (display end) and C five times. Tape a 100 × 80 × 19 mm block under each pair of shoes, centred 150 mm from the pivot. Start with both links 16° down (knee pins 13 mm below motor shafts). With power off check the full stroke to 48° and back, past level both ways. Keep clear of the pivot. |
| [Porter Robot](https://ev3lessons.com/RobotDesigns/instructions/Porter.pdf) · Young-jun Yi | `porter` | 31313 plus two 12L axles, one 4L axle and three bushes (3713). See [beacon setup](robots/porter/FOLLOW.md). Use [follow.py](robots/porter/follow.py) only in Simulate. Build Porter.rbf with the linked instructions. The physical setup needs the EV3 with the rechargeable pack or six AA cells in the cart, the tray lifted off and a channel 1 beacon. Fit 12 × 4 mm soft foam discs to the outer faces of the little wheels. On level rubber check ±87° by hand from rollers up (A). Only the lower pad should rub. Check a full turn of D each way the cart steers. Start with opposite horizontal cranks. IR on 4 adjusts steering every 60°. Four turns at most. A lost or out-of-range sample ends the run. |
| [I'm Possible Too](https://ev3lessons.com/RobotDesigns/instructions/impossible-too.pdf) · Stu Nicholls | `im-possible-too` | 31313 plus expansion and extra Technic parts. [walk.py](robots/im-possible-too/walk.py) runs five cycles on firm felt. Start with both soles straight. Under holes 2 and 6 of each 7L beam put 6 × 8 mm pads, 2 mm thick under static load. Check [directional compression](robots/im-possible-too/SUPPORT.md) first. Use directional lint brush cloth inside (slides towards the sensor, grips backwards), smooth pads outside. A drives both feet through 3:1 gears from centre to +15°, −15° and home. |
| [Roost3r](https://ev3lessons.com/RobotDesigns/instructions/ROOST3R.pdf) · Ahmad Sahar | `roost3r` | 31313. Nearby IR reading on 4 advances the large crank B. In Brick Studio use [walk.py](robots/roost3r/walk.py). |
| [East3r Bunny](https://ev3lessons.com/RobotDesigns/instructions/EAST3RBUNNY.pdf) · Ahmad Sahar | `east3r-bunny` | 31313. Enter exercises the head linkage on A and the paired legs on B and C. In Brick Studio use [dance.py](robots/east3r-bunny/dance.py). |

## Write your own variation

Save your lesson in a Python file so the compiler can read the source.
The preview below records the motion and prints the plan locally.

```python
from ev3lessons import DrivingBas3
from robot import brick_lesson

@brick_lesson(robot=DrivingBas3)
def inspect_fork(robot):
    if robot.button(2):
        robot.try_fork()
    else:
        robot.show("Press Enter")

print(*inspect_fork().steps(), sep="\n")
```

[Classes and port profiles](ev3lessons.py) are separate from the
[base lessons](examples/community.py) and [other exercises](examples/ev3lessons.py).
Before enabling motion, check the devices against your setup. With the guide's default
wiring, use `python inspect_model.py --usb --model compact-bot` or substitute the profile ID.
For reassigned sockets, compare the detected port types with `Build.profile.mismatches(connected)`
on the class returned by `robot_for`. Fix every mismatch. Omit absent accessories explicitly
in your setup. A mission can start moving before it first uses an attachment, and a
matching motor type cannot confirm the direction or travel limits. Check wheel direction
with the robot raised and keep moving parts clear. Test edge detection on a flat floor
away from drops.

### Simple SuGO with standard parts

For the base, use `robot_for("simple-sugo-standard")`. It uses B and C, colour sensor 3
and ultrasonic sensor 4. Select only connected accessories. For example, pass
`ports={1: 1}` for the second colour sensor alone or `ports={"D": "D"}` for the flag alone.
An empty mapping also selects the base. The full example below selects both accessories.
Check that each selected device is present before starting. A missing optional
device is allowed by the catalogue, but a lesson that uses it needs it connected.
The medium motor stays on the chassis even when its cable is left out.

```python
from ev3lessons import SumoWiring
from models import robot_for

layout = SumoWiring(left_motor="B", right_motor="C", edge_sensor=3, ultrasonic=4,
                    second_edge=1, flag_motor="D")  # Set either to None when disconnected.
Standard = robot_for("simple-sugo-standard", wiring=layout)
```

The base reads the left sensor. With both sensors, either bright reading triggers a retreat in
`mission()`. The original Simple SuGo Bot has its own wiring and guide.

Existing custom Simple SuGO programs with a flag must also start with `zero_flag()` before using `move_flag()`. With the flag connected, turn it straight up by hand before each run. The first command,
`zero_flag()`, reads the motor encoder at that hand-set position. Put it before any loops
or other commands.

```python
from robot import brick_lesson

@brick_lesson(robot=Standard)
def test_flag(robot):
    robot.zero_flag()
    robot.move_flag(-80)  # Lower behind the robot.
    robot.move_flag(80)   # Return to upright.
    robot.move_flag(30)   # Tilt towards the front.
    robot.move_flag(-30)  # Return to upright.
```

Each move is relative to the current encoder position. The lesson checks the current
and requested positions against −80° to +30° from upright and stops if either is outside
that range. Use `move_flag()` for every powered flag move.

The inspector can compare device types. A matching type cannot confirm
orientation, gear ratios, travel limits or a centered linkage. All angles
and thresholds are provisional. Bench validation is outstanding for every
build.


### Quadcopter on the desk

Keep the blades stationary. Check the four large motor mounts, gear alignment and
clearance by eye with the power off. The two external gear meshes give the small
output shaft the same direction as the motor axle and five times its speed.
The knob wheels turn the axis through 90°. Do not power or spin the assembly.

The simulated buttons change pitch or roll. Roll shows the left and right
requests. Pitch and neutral show the front and rear requests. The log keeps
all four values for each sample. Each opposite pair of logged requests
sums to twice the common setting. With 1–4 facing you, the default virtual labels
are front A, rear B, left C and right D. The gyro is part of the model, but
a program can leave out input 2. The mixer does not read it. No motor connection or controller link is needed.

```python
from ev3lessons import QuadcopterWiring
from models import robot_for

channels = QuadcopterWiring(front="D", rear="C", left="A", right="B", gyro=None)
Display = robot_for("quadcopter", ports=channels.ports())
```

Use `mix(thrust=20, pitch=5, roll=-5)` inside a simulated lesson with
`Display`. It logs 15, 25, 25 and 15 in front, rear, left, right order.
