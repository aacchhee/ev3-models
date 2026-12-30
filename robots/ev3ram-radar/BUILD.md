# Radar System

**Draft. Build without power. Do not operate until the assembly and cable paths have been checked.**

© 2014-2020 EV3 robots and more · © EV3 Robots and More · 2016 · Redrawn by Brick Studio. Core head on two bent beams. · LDraw.org CC BY 2.0 / 4.0 · CC BY-NC-SA 4.0

https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-radar-system/

## Build

Motor A turns the ultrasonic sensor on port 4 through a 120° arc.

The two round windows face forward at zero. The rear switch on 2 stops the scan.

The colour sensor on 1 is available for a light experiment.

Fit the rechargeable pack before mounting the EV3. Use six AA cells as a backup. Keep the charging socket below 1–4 and the USB port clear.

Unplug the leads. Separate the motor side at the four connectors of step 30. Hold the EV3 and pull the rear beam and front frame straight down off the six pins from steps 15, 16 and 18. Refit in reverse order.

Use the numbered pictures in guide with the matching step in guide/model.json. The inventory is in parts.csv.

Select a .py file under Model files. In Brick Studio choose Open code. Press and release the centre button to start. Press it again to stop.

Leave the 50 cm lead in a high loop behind the head. Turn by hand from −60° to +60°. Check slack at both ends and centre the head before every start.

sweep.py draws 13 rays. alarm.py sounds for valid readings up to 25 cm. Both return through 30° to zero after a complete scan.

measure.py shows angle and cm. Enable recording for A (degrees), index and cm at 100 ms for 45 s. Export CSV. Keep one settled sample at each index 0–12 and discard invalid ranges.

Place a book 30 cm ahead. Compare the middle reading with the two beside it. Which ray sees the edge first?
