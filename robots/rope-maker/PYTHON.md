# Rope Maker programs

Download [turns.py](turns.py), [travel.py](travel.py) or [compare.py](compare.py) under **Model files** at the bottom of the guide. In Brick Studio choose **Open code**. Use one program at a time. Tie hair back and keep sleeves and fingers clear. An adult watches both slides. Centre stops the motors. Switch off before touching the machine. Never lift loads with the cord.

| Name in the file | Port | Connection |
|---|---|---|
| HEAD | B | Medium motor behind the three eyes |
| SLED | C | Large motor at the single eye |
| FEED | D | Large motor with removable winding axle |
| RANGE | 1 | Ultrasonic sensor facing the sled card |
| GATE | 2 | Colour sensor looking down at the white tab |

Change the five names at the top together if you move plugs. For example, in the Python API use `robot_for("rope-maker", head="D", sled="A", feed="B", range_sensor=2, gate=3)`. Check the two large motors by eye. A duplicate motor or sensor port gives **Check ports**. Test the individual eye commands with no yarn fitted.

## Feed

Make eight drum turns take up exactly 237 mm before running. The sleeve grips the 8L axle under a light pull but must slip if the shoe hits the bar. The thread approaches the underside of the drum. It can go slack if the twist moves the shoe faster. Check that the thread winds onto D and stays below the strands. Centre immediately for a break, tip, catch, wrong direction or 48 mm total travel from the 360 mm starting span. A failed run needs fresh strands. With power off, remove the axle to unwind easily and set the pulley centre 88 mm from the single eye. Refit the axle and remove slack.

Film one run from above. Mark the closing point at successive turns of C. Enter the measured millimetres per turn in `MM_PER_TURN` in each lesson. Use 15–20 for this trial. The starting value 18 gives 18.52 mm per turn after rounding the EV3 speed to a whole percent. Set the pace just below the closing rate. D runs at 10% regulated speed and C at about 16%. Both start once. The program checks the angles every 25 ms and releases D after eight turns plus one degree for encoder rounding. The slip sleeve limits force. A speed setting alone cannot limit the torque of a stalled motor.

**Check flag** means the background is too bright before the run. **Check thread** means the white tab was missing when D finished. The gate needs a dark lid below 35% reflected light and a white tip at or above 35%. It checks arrival near the stop. A broken thread can run loose until that check, and a late break can go unseen. Check actual contact with the red bar and a gap of at most 25 mm to the twist. The 55 s phase limit, 34 s feed limit and quarter-second movement checks stop all outputs if a drive fails.

## Three projects

Press and release Right for 17 turns of B then 15 of C. In compare.py choose Left for 16/14 or Right for 18/16. The count lessons average the middle three of five settled echoes. **Check yarn** means less than 3 mm shortening during lay. A jump over 4 mm or a bad start reading stops the run.

For travel.py film the eye and card marks at the 1.5 s pause after 20 turns of B. C stops at three readings of at least 21 mm extra travel. **Turn cap** means it exhausted 18 turns. Echoes must start at 225–335 mm. Jumps over 3 mm during motion or 2 mm in the pause are suspect. Check the video against both scales. Each must have moved 19–23 mm since the pause, with no more than 2 mm difference. Confirm with Right only when the bar and gap checks also pass. Otherwise use Left or wait 20 seconds. No button restarts the motors.

Switch off. Bind twice within 9 mm of each end. An adult cuts outside the bindings and removes the scraps. Measure the sound cord between the ties after release. Aim for 200 mm. Check the three files offline from the repository root with `python -m unittest tests.test_rope_maker`.
