# Radar System

Motor A turns the head with the ultrasonic sensor on 4. The touch sensor on 2 stops it. The ready programs do not use the colour sensor on 1.

Put the robot on a table with ports 1 to 4 towards you. Turn the head by hand until the sensor looks straight ahead, away from you. Do this before every start, because the program counts from there.

Download sweep.py, alarm.py or measure.py from this folder. Open the file in Brick Studio with Open code. Start it and press the centre button. The head turns 60° to each side and back to the middle.

sweep.py draws up to 13 lines on the screen. The picture stays for 10 seconds. A short line means that something is near. alarm.py beeps and lights up red when something is 25 cm away or nearer. measure.py shows the angle and the distance in cm.

To stop, hold the centre button or press the touch sensor. The head also stops if something blocks it. The screen then shows Recenter. Turn the head back to the middle by hand before the next start.

Put a book 30 cm in front of the sensor and start sweep.py. Which line is the shortest? Move the book to the left and try again.

Charge the battery in the robot. For six AA batteries, follow Change the batteries.

Open [sweep.py](sweep.py), [alarm.py](alarm.py) or [measure.py](measure.py) in Brick Studio. Try Simulate before connecting the EV3.

With measure.py you can also record A, index and cm. Use one calm value for each index from 0 to 12 to draw a graph.
