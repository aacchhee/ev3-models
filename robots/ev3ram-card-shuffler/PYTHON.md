# EV3 Card Shuffler

[Set up the marked cards before loading · EN / NB / RU / DE](FEED.md)

Face the touch sensor. A drives the left rollers and D drives the right ones.

The rails are 64.8 mm apart. A 63 × 88 mm card fits by calculation. Try one on each side first.

Fit the gates as in FEED.md. Load two marked cards per side from above. Press the centre button. The motors take turns twice each.

To skip one turn, hold the touch sensor on 4 until the next motor starts. Let one turn start with the sensor released before trying again. Card friction affects the feed.

Charge the battery in place. For six AA cells, follow Change the batteries.

For an AA change, hold the cradle down and lift the EV3 off all four pins.

Open [the blocks](blocks.json) or [the Python lesson](lesson.py) in Brick Studio. Before starting Simulate, select the centre button and set touch 4. Released gives four turns, pressed skips the first. Simulate reads the inputs once. Try a later skip only on the real machine.
