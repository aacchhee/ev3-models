# Chebyshev Wheelchair

One 45544, 176 moving and fixed pieces, 12 pieces for removable tools, three 25 cm leads and one 35 cm lead. One pitch is 8 mm. In the drawing +z points forward and +y down. In the side plane (z,y), take the axle A = (0,0), rocker pin D = (7,−4), motor C = (3,−11) and wheel crank pin B = 2(cos θ, sin θ).

The white 3 × 5 bend fixes a right angle between holes 4 and 8 of the rear upright and the two holes at level 8. Two straight crossbars could rack together. A 1.5° lean shifts the motor centre by 11 × 8 × sin(1.5°) = 2.30 mm, enough to change the two half-turn distances. Seat all five pins before loading the frame.

## From a wheel angle to the hand

Intersect radius 6 circles around B and D to locate the middle hinge M on the upper branch. Continue along BM to grip T. With (u,v) = D − B this gives T = D + (v,−u) √(144/(u²+v²) − 1), M = (B+T)/2. Centre distance varies from 6.06 to 10.06, inside the 12-pitch toggle. This is the same family as the Walker. Here the fixed pin sits up and ahead and the handle follows a rounded triangle.

With a 1-pitch wheel crank and level spacing of 7 the original trial gave only 16.6 × 16.0 mm of travel. The 2, 10.5, 7.5, 7.5+7.5 alternative needs half-pitch hinges. The present 2, √65, 6, 6+6 construction gives 34.0 × 31.4 mm. See the [film comparison](../SOURCES.md). The grip runs 11.18–20.94 mm from C. A 26-link tread at about 1.7 pitches per joint would have a pitch diameter near 113 mm before adding the tread. The 56 mm tyres are stiffer, simpler and leave the links visible.

## The hand drives the wheel

CQ and QT are separate two-pitch links. For r = |T−C| in pitches the red crank angle φ is the unwrapped angle of T−C plus acos(r/4). At B = (2,0), φ ≈ −107.41°. Point the short red crank up and slightly rearward. Turn each motor hub to match the cross before fitting the shaft. The LDraw motor has a factory socket angle. The overlap indicated at each 6L axle is inside that movable hub. Recess both crank shaft ends by about 1 mm. The adjacent beams sweep across them.

The upper arm pivots on a fixed axle at S = (−9,−19). Its lower end E is the lower, rearward intersection of circles of radii 8 and 10 around S and T. The elbow pin joins E to the red forearm. The long tan grip pin passes through the black link, long rod and red forearm. The shoulder to grip distance runs from 11.97 to 15.88 pitches, inside the allowable interval 2–18. The elbow angle varies from 82.6° to 123.4°. The grey diagonal on the inside braces the shoulder. It stays fixed.

A 0.1° sweep gives continuous opposite rotation with wheel to motor speed ratio −3.276 to −0.651. One wheel turn is 56π mm. One extra outside turn with an 88 mm track gives 56π/88 radians, about 115°. At the fast phase small shaft errors matter. One degree of input slack alone could allow about 1.6 mm at the tyre. At steps 74 and 104 turn the short red crank slowly through both extremes. Watch the elbow, grip and crank tips. Repeat after fitting the leads.

## Compare speeds

The software interpolates φ(0) − φ(θ) at 15° wheel intervals for the second revolution. Maximum ideal rolling error from interpolation is about 0.56 mm. At a 45°/s target wheel rate the motor reaches about 69°/s. Over the first four seconds with constant motor speed expect about 57 and 41 mm in two equal windows, then about 44 and 44 mm at constant wheel speed. Start with both wheel cranks level and forward. Compare repeated readings because the echo timing, bearing play, tyres and motor response vary.

## Balance and leads

A 1° sweep of the moving meshes found contacts at the fitted joints and motor hubs. The moving layers lie at 7, 8, 9 and 10 pitches from the centreline. The forearm covers the handle from the outside. The upper arm and main rod share a layer and remain over eight pitches apart at their centrelines. The first three leads use about 20.5 cm on 2, 24.2 cm on B and 20.5 cm on C including plug allowances. The gyro on 3 uses 30.67 cm including the plug ends, leaving 4.33 cm spare. The mounted sensor faces up with its socket to the rider’s left. Keep the motor loops behind the elbows and tape slack to the fixed body away from the charging groove, latch tabs and display. The B diagram shows the loose loop, leaving about 8 mm adjustment. Open bends as far as the spare length permits. Check for rubbing through a complete turn.

The wheel centres stand 28 mm above the floor. The steel ball radius is 9 mm. Its centre is 16 mm down and 128 mm aft of the front axle. The nominal pitch is about 1.34°. A temporary 3 mm shim below the ball levels the wheel cranks on hard tyres. With power off fit both 4L handles down through the central vertical pin holes on the two 32184 cranks into the paired 3L guides below. Both stacks are 16 mm high, noses towards the ultrasonic sensor. Put the rear holes directly below the main wheel axles. The two vertical gauges then intersect the cranks 8 mm forward of each axle. A reversed crank misses its gauge by 16 mm. A tool inserted at 10° instead of vertical shifts by 2.82 mm across 16 mm. Even with 0.4 mm total lateral play that is too far. Clearance of 0.4 mm alone allows about 1.4° and 0.5 mm tyre compression changes pitch by 0.22°. Check both handles stand square. Remove both and both guides before moving the wheels. The model includes these temporary parts in the locked position at 129. Steps 131–133 and the cover omit them.

For a total mass of 0.89–0.97 kg with the two battery options, take the centre 51–70 mm aft. At 70 mm the support triangle leaves (128 − 70) × 44 / 135.35 = 18.85 mm from centre to side. Allow another 4 mm transverse error. At a 100 mm centre height the resulting static tip angle is about 8.4°. Even 40 g added at 240 mm to an 850 g chassis with an 85 mm centre shifts it up only 7 mm. Check actual balance with the taller head and leads.

## Turning under load

Let L be ball setback, a the centre of mass setback and W the weight. The ball carries Wa/L. Each tyre carries W(L−a)/(2L) on level ground. An inside-wheel pivot requires force at the outer tyre equal to ball drag times √(L²+44²)/88, before scrub. At tyre friction 0.4 the limiting ball drag coefficient becomes 0.4(L−a)44/(a√(L²+44²)). At a = 51, 58 and 70 mm this improves from 0.162, 0.124 and 0.076 to 0.196, 0.157 and 0.108. Even if tyre friction falls to 0.32 the adverse new case allows about 0.086. A seized ball can still break traction.

At 0.9 kg, a = 58 mm and a ball drag coefficient of 0.08, ball drag falls from 0.394 to 0.320 N. The new wheel force is 0.493 N. At peak amplification 3.276 and 60% efficiency this takes about 75 mNm at the hand. Compare an illustrative 106 mNm fresh and 80 mNm with 25% loss before other loads. Bearing friction, a weak battery and impact can erase the margin. Clean the ball and check that it rolls in every direction. The longer rails each use two anchoring pins plus the seat rods, with the two cross axles passing through five layers of spacers and socket between them.

The right-hand turn of the crank uses the 15° wheel table during the left pivot. A constant 36°/s wheel target limits ideal tread speed to 17.6 mm/s versus about 72 at 45°/s constant hand speed. If the gyro falls 4° behind, slow the wheel target to 24°/s. Both motors brake before each reading. Keep both hands indexed at the end. Six percent slip on the outside tyre gives 107.7°, and 16% gives only 96.2°. Reject a lag over 13°, a lead over 9° or final yaw outside 104–123°. Never keep turning the crank to hide a short turn. Check physical travel against the marks on the floor.

## Rebuild

Use Python 3.12 with NumPy, Open3D CPU 0.19, Pillow, DejaVu Sans and the repository LDraw library. The plan references stable IDs in the model. Run these from the repository root. Give render.py a list of step numbers for a selection, or meta for the reader and cover alone.

```sh
python ldraw/check.py robots/chebyshev-wheelchair/cad
python cad/step_plan.py robots/chebyshev-wheelchair/cad
python robots/chebyshev-wheelchair/cad/render.py
python tools/routine-check/routine.py robots/chebyshev-wheelchair/cad/model.ldr build/chebyshev-wheelchair/reader.json --sets 45544 --library ldraw/used-parts.zip
python tools/routine-check/battery.py robots/chebyshev-wheelchair/cad/model.ldr
```

For battery service follow 132–133. Release the leads, lift the EV3 just over the pins, then pull it backwards. Both power options clear the frame on this path. See [drawing terms](../../../DRAWINGS.md).


At 45°/s a split after two seconds falls at 90° of ideal wheel rotation on the compensated turn. A degree of shaft error there costs about 0.46 mm versus 1.55 mm at 45°. Use the same four seconds on each turn. Brake before the range read. The wall run starts from a measured 500 mm and rejects an initial echo outside 470–530 mm.

During the turn C can settle at 358–366° after ten readings at the forward index. Only B is driven. Its own encoder and gyro progress are checked. The acceptance interval is 104–123° of actual yaw. With 15% lost travel the ideal 114.55° becomes 97.37°. Rolling the inside wheel forward reduces yaw further. A fault is expected there. Test sideways rolling before power since the ball travels 128/44 times as far sideways as forward in a pivot.
