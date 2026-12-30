# One sweet per press

Open [dispense.py](dispense.py) with **Open code** in Brick Studio. In the guide, look for **Model files** at the bottom of the page. Connect the large motor to D, the touch sensor to 1 and the colour sensor to 4. Use a level table with steady lighting. Leave the coin slot empty. Get an adult to supervise.

## Before running

Keep the EV3 off while adjusting, loading or clearing the machine. Never turn the crank all the way round. Keep hands clear of moving parts when powered. Press **Back** to stop. If anything catches, the motor strains, either mark is missed, the count is wrong or you see a fault, switch off before touching the mechanism. Never force it or run it backwards to free a jam. Unload and start the checks again.

1. Leave 17 mm of each axle beyond the red block in steps 102 and 114. Set both red bush gaps to 3–3.5 mm as in [step 170](guide/170.webp). Mark the crank and frame here. Using a protractor, mark the point 50° ahead in the direction that **opens** the gaps. Check the empty slider slowly by hand between the marks and back.
2. Unclip the two black links at the top and pull the gate straight off the projecting axles, reversing [step 137](guide/137.webp). Cut a stiff, smooth backing 72 mm wide and 50 mm tall. Cut out 44 × 10 mm at the bottom centre as shown in step 170. Tape it over the rear uprights against the bed with the notch over the slider. Aim for 4 mm total thickness, including tape, within 0.25 mm. Refit the gate against the stops and click both links home. The gate must stay there.
3. Centre a stiff smooth strip 300 × 96 × 1–2 mm below the outlet. Tuck 15 mm under the lip. Leave 40 mm vertically between the lip and strip. Tape the strip to two supports in front of the EV3, falling 18 mm per 100 mm towards a separate tray. Start with the top surface about 50 mm above the table at 150 mm from the lip and 32 mm at 250 mm. Check the drop with a ruler. Keep at least 3 mm clear of the cables under load. Keep the screen, Back and the other buttons accessible.
4. Check the empty path by hand again. Power up, connect in Brick Studio and run the program. Press and release **Centre** for one dry stroke. Release the switch. On green, press it and hold through the return to check there is no second stroke. The gaps must open first. Check both marks, both gaps on return and no overshoot past either mark by more than 1°. Use slow-motion video if needed. Repeat twice, checking for drift. If uncertain, stop here.

## Choose and test the load

Use one soft, flat wrapped sweet per packet. A snug smooth sleeve around an individually wrapped fruit chew can help. Fold and tape all seams flush. Reject tails, sticky surfaces, rounded ends, loose filling and bulges. Measure the **finished packet**, including wrapping.

- Aim for 80 mm across the bed (79–81 mm), 31 mm along the bed (30.5–31.5 mm) and 13–13.5 mm thick, even under two more packets. Maximum mass is 12 g each. Use square, evenly filled packets that balance within half a millimetre of their centre along the bed.
- Tilt a second packet and a smooth LEGO beam by 25 mm per 100 mm of horizontal run. The packet must slide freely on each. On the catch strip it must slide at 16 mm per 100 mm. Check the gate stands 42–43 mm from the backing and the nose retracts behind the backing. Keep the slider, backing and packets clear of the side supports.
- Test **one** marked packet, then **three** numbered from the bottom. Before powering each load, remove the gate as above. Lay the packets flat, long edge across, centred against the backing. Refit the gate. With the EV3 off, turn slowly from mark to mark and back for each packet. Require one clear exit to the tray per stroke, a free return and the next packet dropping flat. Check that nothing shifts, snags or touches the leads. Only proceed after a clean hand test. Reload the same way with the power off.

## Run, confirm and repeat

Run the program with the crank at home. Choose **Centre** for one, **Up** for two or **Right** for three. Release all buttons. On green press the switch for half a second and release. The crank pushes 50° at 8% and returns to the same encoder zero at 6%. Watch the tray and gate yourself. Before each further stroke, check that exactly one packet arrived, the next lies flat and the crank returned freely. Only then press and release **Centre**. Wait for green and make a fresh press. After the last packet check the empty bed and the count in the tray. Repeat with three packets for three stacks. Hold the first press through one return. It must never deliver a second sweet.

You have ten seconds per selection, press or confirmation. Allow a moment after release or press for six stable readings. Taps may be ignored. A reflected light change of 12 points or more from the start inhibits a new press. The sensor cannot verify payment or delivery. A timeout or a target missed by over one count ends the sequence. After stopping, power off, remove the packets, restore both gaps and repeat the empty check. The calculations assume the stated shape, balance and friction. The powered trials are still needed.

## Simulation and ports

Brick Studio uses the inputs you set before you press **Simulate**. Try a held switch or an idle timeout there. To replay three separate presses with no EV3 connected, install the Brick Studio Python package and save this example next to `dispense.py`. Run the example in Python.

```python
from dispense import lesson

trial = lesson.simulate({
    "button0": [[0, 3], [0.15, 0], [3.5, 2], [3.8, 0], [8, 2], [8.5, 0]],
    "touch1": [[0, 0], [0.5, 1], [1, 0], [4.5, 1], [5, 0], [9, 1], [10, 0]],
    "reflection4": 40,
}, seconds=40)
print([event[3][0] for event in trial["events"] if event[1] == "move"])
print(trial["angles"]["D"])
```

The first list sets Right at the start, then Centre twice to confirm. The second list presses and releases the touch sensor three times. Expect `[8.0, -6.0, 8.0, -6.0, 8.0, -6.0]` and a final angle of `0.0`. Only a physical test can show whether one packet actually clears on each push.

The three assignments at the top are CRANK on D, SWITCH on 1 and CHUTE on 4. Change them with the cables. The Python profile also accepts named assignments, for example `robot_for("ev3ram-candy-machine", crank="A", switch=2, chute=3)`. Its `dispense()` method checks one **empty** stroke from the manually indexed start. The catalog diagnostic samples Enter at launch, waits for release and a fresh sustained touch, then runs this single check. For a loaded stack use the Studio program above.
