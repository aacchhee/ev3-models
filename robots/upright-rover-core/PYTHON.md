# Upright Rover, one core set · Python

The 45544 build uses a left large motor on B, a right large motor on C and a forward-facing ultrasonic sensor on input 4. The tyres are 56 mm across and the wheel centres are 128 mm apart across the axle.

Run the example with simulated inputs and list the available commands from an EV3 Models checkout with `ev3-libs==1.1.1` installed.

```sh
python -m examples upright-rover-core --steps
python -m examples upright-rover-core --api
```

The example takes up to four short, slow moves toward a tall target, checking range before each move. It stops on a close reading or no echo. Positive `move()` speed and positive `drive_straight()` distance go nose first. Use a negative `drive()` speed for nose-first travel in raw shaft coordinates.

Set the three sockets to match your cables. This example remaps the left and right drives and the range sensor, then builds a preview from the same mission. Save it as a Python file and run it from the checkout.

```python
from models import robot_for
from robot import brick_lesson

left_motor, right_motor, range_sensor = "D", "A", 2
Rover = robot_for("upright-rover-core", left=left_motor, right=right_motor,
                  ultrasonic=range_sensor)

@brick_lesson(robot=Rover)
def lesson(robot):
    robot.mission()

print(*lesson().steps(), sep="\n")
```

## Before a powered run

Fit two EV3 large motors, trace the left and right cables to their assigned sockets, and clear the route. Check the types on the suggested sockets with `python inspect_model.py --model upright-rover-core`. For the remapped setup, call `Rover.profile.mismatches(read_ports(brick))` with `read_ports` from `ev3libs.transport` and an idle EV3 connection. Resolve every reported mismatch before enabling motion.

`compile_with_ports()` gives a host the exact motor sizes to check. `run_live()` and standalone `.rbf` files rely on the pinned runtime's drive checks. For a synchronized move the EV3 rejects missing motors and a mixed large/medium pair. It accepts a matched pair of medium motors, so check both large motors on the host before running.

[Example source](../../classroom_vehicles/upright_rover_core.py) · [Python API](../../ROBOT_API.md)
