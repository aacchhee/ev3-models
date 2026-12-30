# Three-axis Grabber

Our own design, checked in CAD, not built yet.

Under **Model files** below the guide, download a file. In Brick Studio choose **Open code**, select the file and check the ports. Transfer it and run it on the EV3. It runs by itself.

The eyes on 4 face front. From behind, the motor on the right lifts the finger (A), the one below moves the left jaw (B) and the one behind the display swings the tail (C). Positive commands lift, open and swing back respectively. Leave a clear space of 15 cm around the robot. Never push the tail past 65° backwards by hand. Start empty with tail upright, finger level and jaws nearly closed as drawn. Keep hands away from the moving parts.

| File | What to try |
|---|---|
| [calm.py](calm.py) | Watch the three motors touch their stops and back off. Run it again from the resulting position. Check that the same gap opens. |
| [grab.py](grab.py) | Wait for the tail to settle. Slide an upright, soft paper tube between the posts with a long strip of card. Use a roll 11–13 mm across, about 6 cm high and up to 3 g. Within eight seconds show a card 5–18 cm from the eyes. The jaw closes, pauses and releases. |
| [warn.py](warn.py) | Repeat the same test. Look for a separate backwards tail flick before the finger rises. Try it again without a card. |

Each file begins with the same start sequence. Each motor has a time and angle limit. Two consecutive samples without movement end the search for each stop. A jam can resemble a stop. If any part binds, stop the program and check the empty mechanism before another run. The scorpion stays where it stands. The paper rests on the table.

For the offline profile example run `python -m examples three-axis-grabber`. Its short `warn()` gesture starts from upright. With `robot_for` from `models`, use `robot_for("three-axis-grabber", jaw="D")` to move the jaw to D. In a downloaded file change the port constants at the top. The sensor is needed for both catching programs.
