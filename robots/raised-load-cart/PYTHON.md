# Raised-load Cart · Python

The 45544 build uses a left large motor on B and a right large motor on C. The tyres are 56 mm across and the wheel centres are 120 mm apart across the axle. The cart drives without sensors.

Run the example offline and list the available commands from an EV3 Models checkout with `ev3-libs==1.1.1` installed.

```sh
python -m examples raised-load-cart --steps
python -m examples raised-load-cart --api
```

The example rolls forward 10 cm at 10% motor speed. Secure the load and keep the cart slow on a level surface. Hard braking can tip it onto its front rollers.

Set the two sockets to match your cables. This example remaps both drive motors and builds a preview. Save it as a Python file and run it from the checkout.

```python
from models import robot_for
from robot import brick_lesson

left_motor, right_motor = "D", "A"
Cart = robot_for("raised-load-cart", left=left_motor, right=right_motor)

@brick_lesson(robot=Cart)
def lesson(robot):
    robot.drive_straight(0.10, speed=10)

print(*lesson().steps(), sep="\n")
```

## Before a powered run

Fit two EV3 large motors, trace the left and right cables to their assigned sockets, and clear the route. Check the types on the suggested sockets with `python inspect_model.py --model raised-load-cart`. For the remapped setup, call `Cart.profile.mismatches(read_ports(brick))` with `read_ports` from `ev3libs.transport` and an idle EV3 connection. Resolve every reported mismatch before enabling motion.

`compile_with_ports()` gives a host the exact motor sizes to check. `run_live()` and standalone `.rbf` files rely on the pinned runtime's drive checks. For a synchronized move the EV3 rejects missing motors and a mixed large/medium pair. It accepts a matched pair of medium motors, so check both large motors on the host before running.

[Example source](../../classroom_vehicles/raised_load_cart.py) · [Python API](../../ROBOT_API.md)
