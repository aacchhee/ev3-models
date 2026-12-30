# Geared Mantis

Our own design, checked in CAD, not built yet.

Download a Python file from **Model files** below the guide. Choose **Open code** in Brick Studio, select that file and check the ports. Transfer the program to the EV3. It can then run on the brick without the computer.

| Program | How to try it |
|---|---|
| [snap.py](snap.py) | Leave the pads empty. Mark a line 5 cm ahead. The mantis opens its arms, drives towards the line and snaps. |
| [catch.py](catch.py) | Leave the robot still. Roll a loose 32–34 mm paper ball between the open pads on folded paper. Withdraw the paper. Show a card to the eyes from 5–18 cm away within eight seconds. The eyes look over the ball. With no signal the arms stay open. |
| [carry.py](carry.py) | Leave 20 cm clear behind. Place the same ball during the five-second pause using the paper ramp. The pads bring it back about 5 cm at floor level, let go and back away. Use at most 2 g. |

The head points forward. Looking from behind, C drives the left wheel and B the right wheel. Positive wheel speed drives towards the head. The ultrasonic sensor is on 4. The medium motor on A turns the right gear. One tooth pushes the other gear in the opposite direction.

With power off, set the right arm straight ahead as in step 63 before **each** run. Use a smooth, level floor. Keep fingers, hair and leads clear of the gears. Try without a load first. If the arms bind, stop and check the gear phase. Use softer paper if the ball slips. These arms have no lift axis.

The programs sample the encoders as they run. A opens at −4 until −7°, then closes at +4 to the starting reading. Each stroke has a 0.22 s limit. The wheels run at speed 12 or −12 with limits of 100° on either encoder and 1.6 s per move. Each file explicitly stops all three motors. Travel and stopping distance depend on friction, battery and encoder response.

## Offline example

Run `python -m examples geared-mantis` for the profile example with a simulated card. The shorter `snap()` API example uses a pair of 70 ms pulses for empty arms. The three files above include encoder feedback. To change the arm port for a Python profile use `robot_for("geared-mantis", arms="D")` from `models`. For a downloaded program change the named ports and the final stop group to match.
