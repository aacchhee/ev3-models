# One push

Open [dispense.py](dispense.py) in the Brick Studio Python editor. Switch to blocks or run Simulate. Start with an empty machine and the crank in the [home position](../../cad/licensed/geometry/models/ev3ram-candy-machine/CREDITS.md#crank-position).

Press the centre button. Within ten seconds, tap the touch sensor or change the reflection reading by at least 12 points. The large motor moves 50° and comes back once. With no input the program ends without moving. The reflection threshold is for experimenting. It cannot tell a coin from another object.

The three assignments at the top are CRANK on D, SWITCH on 1 and CHUTE on 4. Change them together when moving a cable. The model API also accepts named assignments, for example `robot_for("ev3ram-candy-machine", crank="A", switch=2, chute=3)`. The `dispense()` command performs one push and return from home.
