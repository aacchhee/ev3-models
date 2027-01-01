# Follow one marble

Use one Core Set. Connect the large motor to A and the colour sensor to 1. The same two port names are at the start of each lesson. The small crank example in the catalogue is for an empty mechanism. After that example set the starting position again with power off.

## Each launch

1. Follow [the hand checks](GUIDE.md) at 73, 87, 118 and 128–130. Check the six towers and tape. The marble must reach the black step twice without a push. Keep small children away from the marble.
2. Start as in 134–136. With power off turn the grey crank pin straight down. The first tread sits low. Choose the file in Brick Studio with Open code. Switch on, send and run.
3. At Empty leave tread 1 clear and tap Right. At Marble release it from the high bend as in 128. Wait for it to settle against step 2 by itself. Tap Right. At Step 1 leave it there for a loaded run. Keep clear and tap Right again. Hold centre to stop during motion. Switch off before touching the machine.
4. If it never starts, check both plugs, the pin position, unwanted shadows and the marble. The empty reading must be at least 2 and the marble must add at least 12 points. At Step 1 read Empty and Marble on the display. Empty too low means less than 2. Gap below 12 means the marble did not add enough light. If black is too dark, switch off, unplug A and remake the top from matte dark grey card of the same thickness. Repeat 117–118 and both laps at 128–130. Restore A at 131 and check both leads through 133 before 134. Never lower the threshold to make a failing trial start.

## What to try

- [count.py](count.py) starts at five. Set goal to an integer from 1 to 6. The first stop after departure must have a clear seat. On a later stop the sensor must see the marble steadily for about a third of a second. A waiting marble counts just once. A late return can use a third crank turn. Count the actual returns independently. Stop if they differ.
- [pace.py](pace.py) uses the same launch. Set target from 3 to 4 returns per minute. The program schedules the next departure by elapsed time. A late marble shortens the next wait. A third turn increases the drive rate. The first rate is zero. From the third return the display uses the two most recent intervals together. Time those two laps and divide 120 by their total seconds.
- [release.py](release.py) also works with a marble. For the empty trial remove the ball **after** the Marble reading and **before** tapping Right at Step 1. Step away. Never jam the machine. Expect one short retreat and one retry, followed by Stopped with zero. Backed off means the encoder confirmed a settled 28–40° retreat. Check reverse means that confirmation failed. Turn off before inspecting a stopped model.

## Limits

Forward power is capped at 27%. A lag above 26° or less than 3° progress in a 0.36 s window triggers the motion check. The last 16° use a slower approach. A stopped seat must remain near the same index on every turn. The program limits each lap to 36 seconds, total travel to 8500° and the run to 150 seconds. Only release.py may reverse. It requires a clear seat, limits reverse power to 16%, brakes at about 32° and monitors settling before one retry. The optical sensor cannot diagnose every blockage. Disconnect power before an adjustment.

Call the average empty reading D and the average marble reading W. A bright reading is at least D + 0.60 × (W − D). Only a reading below D + 0.35 × (W − D) clears an early flash. For 8 and 58 the two limits are 38 and 25.5. A reading of 30 after a flash is still suspect.

On turn two, light must wait for the brake and for 1.06 s from the last reading before 270°. Early light remains suspect until dark, even across the stop. Without a clear reading for 0.32 s the program stops. About three seconds after parking, a clear seat permits an extra turn. A slow marble can still land during the first 100° of that turn. The program brakes to confirm it and keeps the same crank index. Between 100° and 252° a new bright reading is suspect. Later a marble waiting at the low outlet may roll on as the tread comes back down. A reflection starting inside a possible return window can still imitate a marble. Count every actual arrival too.
