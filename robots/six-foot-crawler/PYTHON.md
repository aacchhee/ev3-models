# Six-foot Crawler

Our own design, checked in CAD, not built yet.

The eyes on port 4 face front. From behind, C drives the left feet and B the right ones. Each big gear turns two smaller ones the other way. Negative motor speed moves the low feet backwards so the ant can shuffle towards its head.

Download a file under **Model files** in the guide. In Brick Studio choose **Open code**, open the file and check the ports. Transfer it and run it on the EV3. It runs on its own.

| File | What to try |
|---|---|
| [walk.py](walk.py) | Put the ant on a flat mat with room on every side. Mark its nose position. Watch for three circles of the feet. Measure the shuffle towards the eyes. |
| [turn.py](turn.py) | Stand a book upright about 18 cm ahead. The ant takes a short walk. When it sees the book within 16 cm, only C runs to turn it right. The ant stops if it gets no useful echo. |
| [phase.py](phase.py) | Start with the crank pins on opposite corners as in step 84. Watch two cycles, then a short move on the right. Compare the next two cycles with the first two. Does the body rock less? The last right move aims to restore the starting pattern. |

A foot cycle takes 216° at the motor. The right motor turns 108° to change the timing by half a cycle. Check the pin positions again between experiments. The shafts can drift apart. Every run has speed, time and angle limits. A stalled shaft ends the move. Keep fingers out of the gears. Try a different surface if the white feet slip.

Run the offline example with `python -m examples six-foot-crawler`. The commands `forward()` and `turn_right()` use short timed movements. To change a port, edit the constants in the downloaded file or use `robot_for("six-foot-crawler", left="D")` with `robot_for` from `models`.
