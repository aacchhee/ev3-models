# Radar System

Draft. Build without power. Do not operate until the assembly and cable paths have been checked.

Select a .py file under Model files. In Brick Studio choose Open code. Press and release the centre button to start. Press it again to stop.

Leave the 50 cm lead in a high loop behind the head. Turn by hand from −60° to +60°. Check slack at both ends and centre the head before every start.

sweep.py draws 13 rays. alarm.py sounds for valid readings up to 25 cm. Both return through 30° to zero after a complete scan.

measure.py shows angle and cm. Enable recording for A (degrees), index and cm at 100 ms for 45 s. Export CSV. Keep one settled sample at each index 0–12 and discard invalid ranges.

Place a book 30 cm ahead. Compare the middle reading with the two beside it. Which ray sees the edge first?
