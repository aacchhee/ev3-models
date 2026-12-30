# Trunk Lifter

Our own design, checked in CAD, not built yet.

The eyes on port 4 face front. B is the large motor under them. Negative B lifts the trunk. A is the large motor on the forehead. It waves both ears with one axle.

Under **Model files** in the guide, download a file. Choose **Open code** in Brick Studio. Open the file, check the ports, transfer it and run it on the EV3. It runs on its own.

**Before every start** set the long grey trunk beams horizontal and both ear roots vertical by hand as in step 104. Both encoders start at zero in that pose. Check the cable loops by moving the ears and trunk gently through a small arc. Stand the elephant on a level table away from the edge. Keep hands clear and try without a load first.

| Program | Try it |
|---|---|
| [greet.py](greet.py) | Within ten seconds bring a book to 20 cm at eye height. The elephant greets a visitor at 7–25 cm with a raised trunk and a wave of both ears. |
| [lift.py](lift.py) | After a short pause the trunk lowers 18°, rises to 19° above level and holds for two seconds before returning. With power off, feed a 2 mm wide paper strip through the middle hole of the hanging tip. Join its ends to make a tiny leaf loop no deeper than 8 mm, under 2 g. Check the clearance by hand. Reset the pose and try again. |
| [statue.py](statue.py) | Stand a book 40 cm away. Start, wait two seconds and move the book 7 cm. The first echo between 7 and 100 cm sets the reference. Two consecutive changes of at least 5 cm from that reference wake the ears, then the trunk. With a still book the program ends quietly after twelve seconds. |

A motor moves at a setting of at most 6 for at most 1.2 seconds per stroke. Each stroke checks for progress and stops at its encoder target. Check the pose after a jam. The programs turn both motors off at the end. Test drift, real paper clearance and the direction of each movement with bricks.

The offline example `python -m examples trunk-lifter` demonstrates a short timed greeting from the same starting pose. For other ports, use `robot_for("trunk-lifter", ears="C", trunk="D", ultrasonic=2)` from `models` or edit the constants in a downloaded file.
