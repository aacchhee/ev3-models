# Low Tower Crane

Our own design, checked in CAD, not built yet.

Face the screen. The gripper is at the front. D on the right tilts the arm. Positive D lowers the front. A in front moves the red jaw. Positive A opens it. Download a file from **Model files** in the guide. Choose **Open code** in Brick Studio. Check the two ports, transfer the file and run it on the EV3.

## Before a lift

Fit both wheels and their bushes. Keep 20 cm free on all sides. Start empty, arm level and red jaw hanging straight down. Try the motions gently by hand first. Check both leads throughout the arc. The first two programs touch the green jaw stop and the lower frame stop briefly to find their starting positions. The empty jaw then waits about 6 cm above the table. If it stops elsewhere, switch off and check for binding.

For a first load use an empty paper cup about 30 mm wide and 30 mm high. Tape a narrow paper loop across its mouth. Fold the top into a soft ridge about 5 mm thick, 62–65 mm above the base. Keep the whole load under 4 g. Rest the cup on a long thin card. Wait for the prompt, then slide the ridge between the red and green tips. Keep fingers clear. The arm lifts the cup about 6 cm and carries it roughly 3 cm farther from the tower. Slide a 5 cm high box in from the side using a ruler while the arm is still. Leave space for the jaw to open. Test empty before using the cup.

| File | What to do |
|---|---|
| [cup.py](cup.py) | Press the centre button at the prompt. The jaw closes and the arm rises. Slide the box under the cup during the six-second pause. The jaw opens automatically. |
| [load.py](load.py) | Press Up to grip and lift. Press Down to open above the box. Each prompt waits up to 12 seconds. If it times out with the cup still held, support the cup, switch off and open by hand. |
| [balance.py](balance.py) | Use no load. This program leaves both motors off. Hold the arm level by hand. Rate how hard it is to support the front. Press Left for heavy or Right for light. Have a helper remove the outer bush and wheel from steps 58–59. Keep supporting the arm and rate it again. Refit the wheel and bush before either motor program. |

The back pulls down less with one wheel off, so the front should feel heavier. Motor friction can mask this change. The comparison records what you feel. There is no force sensor.

The powered files limit speed, shaft travel and time. From level the arm must travel at least 34° down before the program accepts the stop. An obstruction close to the stop can still look like a stop. Check the mechanism before restarting. Test holding and release over a soft surface. Grip, brake drift and the landing point still need a real build.

The offline example `python -m examples low-tower-crane` starts level with the jaw hanging down. It uses a short `tilt()` and `open_jaw()`. For different ports use `robot_for("low-tower-crane", gripper="B", arm="C")` from `models` or edit the constants in the downloaded file.
