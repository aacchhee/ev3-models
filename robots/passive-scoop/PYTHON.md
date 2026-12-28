# Passive Scoop · Python

The 45544 build uses a left large motor on B, a right large motor on C and a high forward-facing ultrasonic sensor on input 4. The tyres are 56 mm across and the wheel centres are 168 mm apart across the axle. Forward wheel motion carries the fixed scoop through loose cargo.

Run the example with simulated inputs and list the available commands from an EV3 Models checkout with `ev3-libs==1.1.1` installed.

```sh
python -m examples passive-scoop --steps
python -m examples passive-scoop --api
```

The example takes one reading. With a valid echo of 301–2549 mm, it advances 8 cm without taking another reading. On no echo or a closer reading it stays still. The high sensor can miss small cargo. Check the floor and cargo by eye before choosing the route.

Set the three sockets to match your cables. This example remaps both drive motors and the range sensor, then builds a preview. Save it as a Python file and run it from the checkout.

```python
from models import robot_for
from robot import brick_lesson

left_motor, right_motor, range_sensor = "D", "A", 2
Scoop = robot_for("passive-scoop", left=left_motor, right=right_motor,
                  ultrasonic=range_sensor)

@brick_lesson(robot=Scoop)
def lesson(robot):
    robot.mission()

print(*lesson().steps(), sep="\n")
```

## Before a powered run

Fit two EV3 large motors, trace the left and right cables to their assigned sockets, and clear the route. Check the types on the suggested sockets with `python inspect_model.py --model passive-scoop`. For the remapped setup, call `Scoop.profile.mismatches(read_ports(brick))` with `read_ports` from `ev3libs.transport` and an idle EV3 connection. Resolve every reported mismatch before enabling motion.

`compile_with_ports()` gives a host the exact motor sizes to check. `run_live()` and standalone `.rbf` files rely on the pinned runtime's drive checks. For a synchronized move the EV3 rejects missing motors and a mixed large/medium pair. It accepts a matched pair of medium motors, so check both large motors on the host before running.

[Example source](../../classroom_vehicles/passive_scoop.py) · [Python API](../../ROBOT_API.md)
