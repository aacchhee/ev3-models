# Low Tower Crane

**Simulate only. For hand trials switch off and unplug A and D.** An adult supports the boom and sets up the stand. Keep hands out from under the arm. Face the screen. D on the right raises the front with negative turns. A opens the red gate with positive turns. No extra LEGO is required. The paper load and the test fixture are separate.

![73 · Handle, starting angle, one-way prop and wedge lift](lift.svg)

## Before loading

1. Fit both counterweights. Check both wheel bushes touch the hubs. Leave 4 mm of axle showing. Keep 20 cm clear on all sides. Check USB, charge port, keys and display before positioning the stand.
2. Clamp a **one-way roller support** to the bench. Position its centre 130 mm forward of the D axis and 56 mm towards the middle from the jaw centreline. Keep its width under 26 mm. Use a roller across the boom under the white A housing. It must not touch the moving red parts. Start level with the roller top at 112 mm above the table. Shim to the actual level case.
3. Use a guided rack with a positive pawl, at most 1 mm pitch, and free upward travel to 165 mm. A light take-up spring just follows the housing. Require 0–0.05 N net upward force over the whole stroke. A lab stand with a one-way slide meeting these limits works too. Mark a line across the slider and frame. Test **off the crane** with 210 g over the whole stroke. Require at most 1 mm settlement including play, with no further drift for a minute. Reject a friction lock, a jam or an untested support.
4. Follow the yellow triangle as an angle gauge. Lay the point at the A axle, align one edge with the gate at its closed stop and mark the other edge on a card. Open by 60° to that mark. Keep within 1°. The triangle is 60° at the bottom left independent of print scale. Use a level on the arm. The program takes these two positions as zero. It does not seek either mechanical stop.
5. Try the range by hand with the arm continuously supported. The roller must follow up to 23° and prevent any fall throughout. Do not force the arm down. Keep the 35 cm A lead loose outside the roller. Check the 25 cm D cable and release tabs. Release the pawl only after taking the weight of the unloaded arm. Lower it gently back to level.

## Lift and land

Fold an empty cup 30 mm tall and wide with a flat base. Tape a paper bridle across opposite sides. Give it a flexible 3 mm wide neck. Fold a stiff paper bar 18 mm across, 10 mm front to back and 5 mm high. Tape the neck underneath, centred from side to side and 4 mm forward of the middle. Check the front edge of the green beam is one hole behind both grey tips. Stretch out the neck. The distance from the base to the bottom of the bar should be 115 mm. Keep the assembly below 4 g. Check the bar and tape separately over the bench with a 12 g test load for one minute. Never put the test weight on the crane.

Put the cup between the open jaws on the table. With long tongs raise the bar through the open mouth, its centre 116 mm ahead of D. At a centre height of 116 mm slide the bar towards the tower until its centre is 99 mm ahead of D. Lower it onto both grey shelves. Keep the paper in the centre slot. Check both ends bear equally. Discard a bent bar. With the gate closed the neck must stay behind the moving red crosspiece.

For [cup.py](cup.py) tap Centre. For [load.py](load.py) tap Up. Release each key. The gate closes in short steps and must stop 57–63° from the gauge. **Check that both ends still rest on the shelves.** The encoder cannot see the cup. Only after checking the gate and stand, tap Right to lift. Hold Left to cancel. Red means keep supporting the arm and check the mechanism.

The first lift aims for 15°, the second for 10°. Watch the cup rise clear, then remain up without help. The program watches both shafts for two seconds. On “On tray?” slide a level 60 × 60 mm platform from the side under the actual cup. Use a remote handle or ruler 25 cm long. Use a guided platform with a sliding wedge underneath so the top can rise from 5 to 50 mm without tilting. Keep the platform clear of the stand. Raise it until the whole base rests flat and the neck hangs 6–8 mm slack. Lock the wedge. Only then tap Down. Do not rely on the elapsed time or a fixed box height. A missing confirmation leaves the gate closed. Allow 25 seconds per early prompt and 40 seconds to land.

Check the cup stays upright. With power isolated and the arm still supported, lift the bar clear of the shelves, slide it forward parallel to them, then down through the open mouth. Take the cup away. Support the arm before resetting the catch. On a fault, support the cup and arm first. Check slack, gate and catch before resetting by hand.

## Bounds and comparison

The paired shelves leave 8 mm in the middle. With an 18 mm bar and 2 mm combined centring and side play, 3 mm remains on each shelf. The neck allows 2.5 mm each way. At 8–23° the predicted lift after taking up 3 mm slack is 11–39 mm. The operator checks both suspension and landing. A loose handle or an empty stroke fails.

At level the arm requires about 20.7 N mm nose-up. The follower alone supplies at most 6.8 N mm. A 2 N catch at a conservative 122 mm carries 244 N mm against about 35.5 N mm including the cup and 10 N mm for uncertainty. Test the contact before relying on it. The 37 mm calculated static tipping margin still leaves 17 mm after allowing 20 mm for mass distribution, play and motion. We have no measured motor torque or rubber friction for this build.

For [balance.py](balance.py), remove the cup and the test stand. Hold the arm level with a helper. Compare the effort with both wheels and then with one. Left means heavy, Right means light. Removing the wheel makes the front heavier. Replace it and the bush immediately. This comparison never runs the motors.
