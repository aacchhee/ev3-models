# Geared Mantis

Our own design, checked in CAD, not built yet.

Download a Python file from **Model files** below the guide. Choose **Open code** in Brick Studio, select that file and check the ports. Transfer the program to the EV3. It can then run on the brick without the computer.

| Program | How to try it |
|---|---|
| [snap.py](snap.py) | Leave the pads empty. Mark a line 5 cm ahead. The mantis opens its arms, drives towards the line and snaps. |
| [catch.py](catch.py) | Leave the robot still. Roll a loose 32–34 mm paper ball between the open pads on folded paper. Withdraw the paper. Show a card to the eyes from 5–18 cm away within eight seconds. The eyes look over the ball. With no signal the arms stay open. |
| [carry.py](carry.py) | Leave 20 cm clear behind. Put the ball centre 38 mm ahead of the pad centres, halfway across the gap. Leave a thin 15 cm paper tail pointing forward. Include it in the 2 g limit. |

The head points forward. Looking from behind, C drives the left wheel and B the right wheel. Positive wheel speed drives towards the head. The ultrasonic sensor is on 4. The medium motor on A turns the right gear. One tooth pushes the other gear in the opposite direction.

With power off, set the right arm straight ahead as in step 63 before **each** run. Measure across the two centres of the two front yellow rings with a ruler. Aim for 38 mm. If the spacing is wrong, check the gear timing before setting zero. The other 38 mm in step 91 is the distance forward to the ball. Use a smooth, level floor. Keep fingers, hair and leads clear of the gears. Try without a load first. If the arms bind, stop and check the gear phase. Use softer paper if the ball slips. These arms have no lift axis.

Start each lesson with the pads empty. Check the straight arm first, then press and release Centre. Hold Left to stop. If the last run left the pads open, switch off and align them again before starting. See the top view in step 91 for the ball and tail.

In carry.py the mantis starts braking at +3°. It accepts +3° to +7° after settling. It opens to −7° and rolls forward. It closes slowly to −5°, then uses 9% power. It checks a 230 ms timer between samples. A last wait can take this to 240 ms in the simulator. Actual timing depends on the brick. A reading of +3° or more during the squeeze, just before braking or while settling cancels the return. So does a jam before −1°. A brief rebound between readings can escape detection. A reading alone cannot tell a jam from a ball.

On orange, pull gently on the far end of the tail. Both pads must dent the paper and the ball must stay still. Let go. Wait for Right if yes. Only then tap the right EV3 button within eight seconds. An early tap stops the run. Keep clear while the jaws are checked again for 0.4 seconds. Step clear. If it slips, leave the button alone. On red, switch off and reset the arms before another try. Never reach between them.

The controller checks for drift before moving and during the 118° return. Both wheels must agree within 6°. After opening, it backs clear another 65°. Mark the ball position on the floor. It must travel at least 40 mm and stay behind when released. Try three balls of each size. The eyes detect the card in catch.py only.

## Offline example

Run `python -m examples geared-mantis` for the profile example with a simulated card. The shorter `snap()` API example uses a pair of 70 ms pulses for empty arms. The three files above include encoder feedback. To change the arm port for a Python profile use `robot_for("geared-mantis", arms="D")` from `models`. For a downloaded program change only the named ports to match.
