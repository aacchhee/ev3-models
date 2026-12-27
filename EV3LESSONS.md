# EV3Lessons builds

All 27 designs on the [EV3Lessons Robot Designs page](https://ev3lessons.com/en/RobotDesigns.html)
have a Python class, a device profile and an offline lesson. The four extra
Enterprise and Discovery sensor options bring the total to 31 examples.
Use the links below for the designers' building guides. Please credit
the designers and EV3Lessons in class. The Python exercises are original
and do not require the designers' programs.

```powershell
python -m examples ev3lessons
python -m examples droidbot-2 --csv simulated-stripe.csv
python -m examples porter --keys 9 --steps
python -m examples quadcopter --csv simulated-mixer.csv
```

**Keep these exercises offline.** The commands above compile and trace
locally. They do not connect to an EV3. Each replay uses fixed samples from
[the catalog](examples/catalog.py). `--keys` takes one IR remote code for
Porter, Wytch3 and Flipper SumoBot. Try 0 for idle, 5 for forward or 9 for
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
| [COR3](https://ev3lessons.com/RobotDesigns/instructions/COR3.pdf) · Michael Buss Andersen | `cor3` | 45544. Enter moves the geared base briefly, dips medium A and returns. |
| [DroidBot Jr](https://ev3lessons.com/RobotDesigns/instructions/DroidJR.pdf) · Seshan brothers | `droidbot-jr` | 31313. The IR sensor on 4 looks backwards. Build it with our three extra steps, because the PDF omits it. Reverse in short moves and stop at relative proximity 25. |
| [HOMI3](https://ev3lessons.com/RobotDesigns/instructions/HOMI.pdf) · Markus Böge | `homi3` | 31313. Single color sensor on **1**. Compare five readings against a target of 45%. |
| [Enterprise](https://ev3lessons.com/RobotDesigns/instructions/Enterprise.pdf) · Seshan brothers | `enterprise` | 31313. Half-turn out and back. Add `-range` for IR or `-dual` for two color sensors. |
| [Endeavour](https://ev3lessons.com/RobotDesigns/instructions/Endeavour.lxf) · Seshan brothers | `endeavour` | 45544. Touch on 1, 200 mm or closer, or no echo on 4 ends the approach. |
| [Driving Bas3](https://ev3lessons.com/RobotDesigns/instructions/DrivingBas3.pdf) · Ahmad Sahar | `driving-bas3` | 31313. Enter checks the empty fork on A then reverses. |
| [Discovery](https://ev3lessons.com/RobotDesigns/instructions/discovery.pdf) · Seshan brothers | `discovery` | 45544. Add `-range` for ultrasonic or `-dual` for two color sensors. |
| [Compact Bot](https://ev3lessons.com/RobotDesigns/instructions/compact-bot_ball-caster.lxf) · Brian Wheeler | `compact-bot` | 45544 plus a third large motor on A. Enter checks reverse and an attachment. The two EV3 wheel variants share the profile. |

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

These are single decisions on synthetic samples. Floor checks are not
continuous protection. No lesson simulates contact, another robot, an
elevated ring or a full competition round. Leave mechanisms empty.

| Design and instructions | Lesson | What to inspect |
|---|---|---|
| [Triple Torque Battlebot](https://ev3lessons.com/RobotDesigns/instructions/TripleTorqueBattlebot.lxf) · David Luders | `triple-torque` | 45544 plus a third large motor and a second color sensor. Edge on 1 or 3 inhibits motion. Ultrasonic on 4 selects approach or an Enter-gated tool test. One 12-to-36 mesh means −270 motor degrees for +90 wheel degrees. |
| [Simple SuGo Bot](https://ev3lessons.com/RobotDesigns/instructions/EV3SuGo.pdf) · Phil Malone | `simple-sugo` | Large motors on **A and D**, color on **1 and 4**. Retreat from a bright edge. This exercise leaves the third-party SumoEyes interface unused. |
| [SamBot](https://ev3lessons.com/RobotDesigns/instructions/SamBot.pdf) · Anderson Harayashiki Moreira | `sambot` | Two EV3 ultrasonic sensors on 2 and 4. Turn toward the nearer reading outside a 50 mm deadband. Missing echoes or less than 150 mm inhibit turning. Physical interference needs testing. |
| [Flipper SumoBot](https://ev3lessons.com/RobotDesigns/instructions/Flipper.lxf) · David Luders | `flipper-sumo` | 31313. Color on 3 overrides IR on 4. A bright edge reverses even on a flipper request. |

## Mechanisms and other builds

| Design and instructions | Lesson | What to inspect |
|---|---|---|
| [Quadcopter](https://ev3lessons.com/RobotDesigns/instructions/Quadcopter.pdf) · Seshan brothers | `quadcopter` | 45544 plus two more large motors. A tabletop mixer experiment only. Brick buttons vary four logged requests while each opposite pair still sums to 40. No motor commands, flight control or [separate controller](https://ev3lessons.com/RobotDesigns/instructions/Controller.pdf) link. |
| [Wytch3](https://ev3lessons.com/RobotDesigns/instructions/wytch3.pdf) · Ahmad Sahar | `wytch3` | 31313 tracked base. IR on 4 selects a twirl or forward motion. |
| [Seesaw](https://ev3lessons.com/RobotDesigns/instructions/Seesaw.pdf) · Young-jun Yi | `seesaw` | 45544 + 45560. Enter lets the rider on B push off, then the one on C. Raise both legs by hand first. By calculation they swing only from about 10° to 65° below level. |
| [Porter Robot](https://ev3lessons.com/RobotDesigns/instructions/Porter.pdf) · Young-jun Yi | `porter` | 31313. IR on 4 selects the leg crank on D or steering on A. |
| [I'm Possible Too](https://ev3lessons.com/RobotDesigns/instructions/impossible-too.pdf) · Stu Nicholls | `im-possible-too` | 31313 plus expansion and additional Technic parts. Enter turns the single medium motor A by 240° and back, one step with each foot. The first 120° only lean the robot over (calculated). |
| [Roost3r](https://ev3lessons.com/RobotDesigns/instructions/ROOST3R.pdf) · Ahmad Sahar | `roost3r` | 31313. Nearby IR reading on 4 advances the large crank B. |
| [East3r Bunny](https://ev3lessons.com/RobotDesigns/instructions/EAST3RBUNNY.pdf) · Ahmad Sahar | `east3r-bunny` | 31313. Enter exercises the head linkage on A and the paired legs on B and C. |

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
The inspector can compare device types. A matching type cannot confirm
orientation, gear ratios, travel limits or a centered linkage. All angles
and thresholds are provisional. Bench validation is outstanding for every
build.
