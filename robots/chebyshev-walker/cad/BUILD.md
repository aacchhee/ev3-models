# Chebyshev Walker

All dimensions use 8 mm pitches. In the side view, forward is +z and down is +y. The motor body extends toward the sensor from its output, rotated half a turn about the vertical from the Robot Educator wheel mounting. Positive B therefore moves the lower crank point toward the eyes at its lowest point. At the start check that the feet move back relative to the frame.

## Geometry

For one linkage A = (0, 0), D = (4, 0) and B = (2 cos t, 2 sin t). Here B denotes the crank pin. The midpoint M of a 10-pitch link BT sits 5 pitches from D. Put (u,v) = D − B. Then T = D + (v,−u) √(100/(u²+v²) − 1) and M = (B+T)/2. The upper branch lets the feet clear the floor. With t decreasing from 270° to 90° the tip moves 64 mm toward the rear, varying by 0.156 mm in height. During return it rises by up to 14.38 mm.

Two copies 12 pitches apart move in phase on each side. One bar joins the crank pins, another joins the tips. In a 0.1° sweep their longitudinal derivatives never vanished together. The minimum combined magnitude was 1.63 pitches per radian. The angle at M ranges from 23° to 74°. The closest crank and rocker envelopes in the same layer have 7.67 mm to spare. The other moving layers occupy successive beam widths, so check for rubbing and seat the bushes flush without pinching the links. With 0.05 mm perturbations of each pivot coordinate and half length, first-order vertical error reaches 0.42 mm.

The opposite side is half a turn out of phase. Its fore and aft links follow the same translated paths. Both supporting feet exchange with the opposite pair at 90 and 270 degrees. The two strokes advance 128 mm per crank turn without slip. Only the 13L sole and the pads reach the crossing. They span two pitches in the direction of travel. Opposing inner toes now stop two pitches past the centre. The 3L axle and bent heel stay on their own side. The upright clears the crank bush by 8 mm. The lowest fixed part is the EV3 on its long edge. Its nominal clearance above the highest returning shoe is 9.6 mm. Test for lateral twist and scuffing before applying power. Even half a millimetre difference in leg height could shift the transfer by about 25 degrees.

## Load check

The contact line of the rear foot lies 3 pitches behind T. The front lies 13 pitches ahead. Each upright carries a 5 by 7 frame pinned between a 13L beam and the long leg of a bent beam. The 42003 blocks have vertical cross holes. The flat rim at the toe is level with the heel frame, 0.4 mm below the long beams. The inner pad reaches 2 pitches past the centre. At mid-stroke both feet of one side bear the load. One end takes more load near transfer.

For the loaded brick assume 265 or 330 g. Include a 90 g large motor, 24 g each for gyro and stop, 31 g for eyes, 56 g for leads, 5 g for card and empty cup. Estimate remaining weights from part size and phase-dependent centres. At 0.1 degree intervals, for each support pair compare the weighted centre of all parts to the inner pad and to both contact lines. The previous 0.931 to 0.996 kg estimate gave minimum margins of 24.4 mm rear, 38.5 mm front and 23.0 mm transverse. Narrowing the overlap costs 8 mm of transverse margin. Allow ±24 g for the symmetric change in shoes and pins. Even displacing all 24 g by 110 mm changes the centre by less than 3 mm. Reserve another 4 mm for placement error. The remaining margins are 17, 31 and 8 mm respectively. A 1.02 kg total with 82% on a single foot puts up to 8.21 N at a nominal 72 mm offset, about 592 N mm bending moment. The estimated gravitational drive torque peaks near 30.3 mNm from the rate of change of gravitational potential with crank angle. It excludes friction, inertia, starting load and contact impact. Confirm motion and level support under both loads on real bricks.

## Side bending and twist

The main 15L post takes two long pins through the red bracket into a 9L beam. The second black 15L beam overlaps both the 9L and the 11L extension. The seams are at different heights. The outer layer faces away from the cranks.

Each 11L link carries a 7L rear or 5L front beam on the outside. Counting from the crank, the covered intervals are holes 3–9 and 5–9. The long smooth tan hinge at 6 passes through the rocker and both beams. Friction pins tie only the two beams together. Never lock the rocker. The braces end before both rails. With 8 mm wide envelopes at 0.1 degree intervals the smallest gap is 1.6 mm.

For a first estimate, consider lateral bending under an end moment with simple supports at 0 and 40 mm, loaded at 80 mm. Relative rotation is proportional to the integral of min(x/40, 1)² divided by bending stiffness. Assume the two beams share curvature between the outer fixed pins and use twice the single stiffness there. Relative rotation is 0.66 with the rear brace and 0.71 with the front brace. Real pin clearance, twist, compliance of the supports and slip between beams are unknown. This is a comparison of the beams alone. It cannot predict the tilt of the whole walker.

One shaft keeps both sides timed. The peak stance displacement per radian is about 21.4 mm. Adding hypothetical horizontal resistance of 10% of the total weight to the peak gravity estimate gives about 51 mNm before bearing losses and impact. At step 144 check the loaded changeovers by hand. Check for a gap between paired beams, bending at the tan pins, ankle twist, scuffing and free rotation. Stop on binding. Do not force a tight linkage with more motor power.

The motor and sensor cables sit between the walking sides. The red rear button stays above the legs. Allow the wall test generous stopping room for the cable in front. Keep the cup card between the top rails. Maximum cup diameter is 32 mm. Keep both sides and their bushes fitted. For a battery change follow steps 152–154 and Battery exit below. Leave the mast and gyro together.

## Foot contact

One planted pair translates together. Static grip on a level floor can resist a horizontal load up to approximately μs times 9.77 N for the heavier battery. A steady 1 N drag would require μs about 0.10 if the pair bears all the weight. A planted sole that slides backwards shortens the stride. Check each foot against a stationary ruler while the other pair is clear. See the distance project. A short stride alone could also come from lost motion or an incomplete turn.

At exchange both pairs have the same fore-aft velocity. Away from exchange their separation changes. Let h be the difference in sole heights, δ the assumed settling under the full load and W the weight. For equal linear compliance on a level floor the lighter pair bears W max(1 − h/δ, 0)/2. Assuming it slides while the heavier pair sticks, multiply that load by the sliding coefficient and the absolute derivative of relative horizontal position in mm per radian. With δ = 0.5 mm this gives a two-pair window of about ±25°, 5.87 mm total relative movement per exchange, and peak extra torque about 9.2 mNm at μ = 0.3 or 24.5 mNm at μ = 0.8. Gravity and rubbing peak at different angles. These coefficients and compliance are examples, not measurements. Sticking, uneven feet, soft tape and sudden motor starts can increase the force.

Try a clean flat surface first. Only test grip tape if there is visible stance slip. Use equal thickness on all contact pads, trim every edge and turn under load by hand before plugging in. Remove it if the feet catch, the assembly twists or the taped result is worse.

## Check the loaded walker

Switch off and mark each shaft end and bush before testing. Check the flush bushes allow free rotation. Set the screen-side crank pins aft and the battery-side pins forward. Check one revolution suspended, then one with the full weight on a level floor, steadying only against a fall. Inspect both exchanges and all four heel and toe contacts. Stop on a hitch, rocking back onto the departing foot, changing phase, creeping bushes or visible rubbing between soles.

The new inward tip reaches 96 mm from the ankle. See Passing under load below. The calculated 5.16 mm gap loses 0.35 mm to the assumed height mismatch. To keep 4 mm, allow 0.81 mm for twist. That is about 0.48° of relative roll. At 592 N mm this would need about 70 N m per radian if one ankle takes all the twist. Stiffness is unknown. Require at least 4 mm actual clearance in both loaded crossings before trying power. Compare to a half bush beside the gap with the motor unplugged. Remove the gauge before turning again. The gyro cannot see a twisting shoe. A 2° phase error can cause extra reversals of relative sole height in one changeover even with ample clearance. Mark both ends of the common shaft and check again after each trial.

For the same 0.35 mm mismatch the model's peak rubbing torque rises to about 18 mNm at μ = 0.3 or 48 mNm at μ = 0.8. A hypothetical 300 mNm stall motor scaled linearly to 48% gives 144 mNm at rest. Adding the separate peaks for gravity, 10% horizontal resistance and rubbing gives 69 or 99 mNm. This leaves 75 or 45 mNm for all other losses at rest. Running torque, voltage, pin friction and impacts need a real check. Stop on hesitation or heating.

Before mounting the red stop, click in its lead and check that it releases. Leave slack behind the gyro and test the latch and bend again after fitting. Check the red button can be reached from above, clear of both moving sides. Run the eyes lead flat with its broad face against the battery side of the motor. Tape spare loops only to fixed parts. Bow lead 1 towards the rear and keep lead 2 in the space below the gyro. Keep both loops between the legs and above the lower edge of the EV3. If either loop drops after the hand turn, move the slack back up and secure it before repeating the turn. Pay special attention to tension on the short motor lead and keep the charger clear. Repeat the hand revolution with all cables fitted, then with the dry cup before its first run. Check the two tape strips have full contact and do not catch the eyes lead. At 6° tilt a 4 g cup exerts about 4 mN along the card, before acceleration or vibration.

## Reproduce the pictures

Use the repository's verified LDraw library, Python 3.12, NumPy, Pillow, Open3D CPU 0.19 and DejaVu Sans. The editable model and plan sit together here. The renderer uses the shared CAD tools. Step IDs remain stable when actions without new parts are inserted. The loose walls at 20–25 and 37–39 and the loose sides at 54–96 and 99–141 are built separately. The insertion pass on the combined file tests some of them against the main frame. For the crank approaches, run the same check on each 43-step side file by itself. The free ends of the rockers engage when the sides meet the main frame at 97 and 142.

```sh
python ldraw/check.py robots/chebyshev-walker/cad
python cad/step_plan.py robots/chebyshev-walker/cad
python robots/chebyshev-walker/cad/render.py
python tools/routine-check/routine.py robots/chebyshev-walker/cad/model.ldr build/chebyshev-walker/reader.json --sets 45544x2 --library ldraw/used-parts.zip
python tools/routine-check/battery.py robots/chebyshev-walker/cad/model.ldr
```

Supply step numbers to redraw a selection. Keep the linkages supported for a pack change. The cover, card and cup are illustrative. See [sources](../SOURCES.md) and [drawing terms](../../../DRAWINGS.md).


## Passing under load

Sweep the two linkage tips in 0.01° increments. Compare height whenever the fore-aft distance is no larger than both half widths plus the effect of 0.25° of opposing yaw on each tip. With the old 24 mm width and 104 mm reach the minimum vertical gap is 3.72 mm. With 16 mm and 96 mm it is 5.16 mm. At 2.3° relative roll the old gap becomes negative. The new gap retains 1.31 mm before allowing 0.35 mm height bias. At 3.4° even these soles can catch. These are sensitivity cases. Test both transfers with B unplugged before applying power.

Each ankle has two through pins 16 mm apart and a third pin 16 mm lower. The two longer pins cross both upright layers. At 592 N mm the outer pair 32 mm apart must react about 19 N as a couple. The toe pads have paired pins and the third tie 8 mm beyond the outer pad connects the sole to the bent beam. At 110 mm horizontal lever even a 0.5° slope changes height by nearly 1 mm. Reject any click or lifting pin before the loaded trial.

For 1.02 kg allow about 32 mNm gravity torque plus 22 mNm for 10% horizontal resistance. Adding the level, high-friction example (24.5 mNm) gives about 79 mNm before bearings. With the 0.35 mm mismatch (48 mNm) allow 102 mNm instead. At 65% efficiency and 75% battery torque the sums of the separate peaks would require about 162 and 209 mNm equivalent fresh torque. Even 48% of a hypothetical 300 mNm gives only 144 mNm. The peaks occur at different angles. Check the actual result under load. Discard a run ending in Stopped mm, even after six exchanges. The measured stride and the stall limit are essential. With 10% sole slip the 128 mm stroke per turn becomes 115 mm. Use the actual distance project result after any change of surface or battery.

At the two static test positions in step 144 the crank arms are horizontal. Here the centres differ by 14.38 mm. The 8 mm pads leave 6.38 mm. A local twist of 4° over the 92 mm from heel pin to toe could use all of it. Compare against a 4 mm half bush held clear of the feet. This is a warning at those two positions. Sweep the full cycle as well, since the moving gap can be smaller. Repeat after securing the leads and after fitting any tape.

## Battery exit

Support the frame with the legs clear. Disconnect only at the EV3. Look at the screen. Starting with both pins toward the rear, lift the outer bush centre by about 6 mm. Use equal end gaps to set the final position. Hold the cranks still. Do not lever against the feet or shafts.

The screen-side opening moves with the feet. At the starting pose the front foot frame overlaps the straight path by 3.6 mm. With the bush 6 mm higher, the clearance from the two frames to either EV3 body along the exit is about 4.2 and 4.6 mm. Across 5 to 7 mm lift the smaller ideal gap stays above 2.7 mm. The four pins release in the same direction as the fitting in 53. Keep the loose plugs clear of the ends. Support the EV3 until all four pins engage again. Repeat the hand checks before power.
