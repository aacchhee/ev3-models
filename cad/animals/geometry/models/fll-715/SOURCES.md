# Three-axis Grabber

Our own design, checked in CAD, not built yet.

Model inspired by FLLCasts. The [public description of material 715](https://www.fllcasts.com/materials/715-antares-a-simple-lego-mindstorms-ev3-scorpion-robot) by FLLCasts, 23 February 2019, suggested a scorpion with an ultrasonic head, two different grasping motions and a moving sting. The public page named no individual designer or open licence. The instructions require a subscription. We used only the public idea. All geometry, captions, illustrations and code are our own.

The [Scorpion DIY Project](https://ryandiyproject.weebly.com/) from NXT DIY, 18 June 2016, reports a moving linkage snagging a leg and a narrow stance tipping sideways. The page showed no full designer name or reuse licence. We kept four wide stationary feet and measured the space between the lifting finger and the nearest leg. Both pages accessed 30 December 2026. See [credits](CREDITS.md).

## Rechecking the draft

The starting model had 163 rigid pieces. One Core Set lacked 23 bushes, four half bushes, six 3 × 5 L beams, three double bends and two 11L beams. Even two sets lacked 13 full bushes. The four gripper pins, two-pin leg blocks, two-pin tail tip and lock across the jaw support worked. The single front beams, obscured display and unguarded jaw warranted changes.

The old side-jaw post centres were 16.0 mm apart at rest, 11.46 mm at 15° in, 25.49 mm at 20° out and 44.82 mm at 60° out. Subtract about 7.2 mm for the bush diameters. The clearance figures in the draft were reasonable. The closest approach is near 19.4° in, with no arrest there. The old finger first met the beam at 9.5° up and reached the table at 29.5° down in the mesh test. The claimed clearance at 30° down did not hold. The tail met the motor at about 27° forward. A 96-unit straight space between sockets did not guarantee a usable cable turn.

The original balance calculation could not be reproduced. With the masses below and the original front toes 120 LDraw units ahead of the centre, our estimated forward and rear margins were 0.44 g and 0.48 g, below the stated 0.49 g and 0.52 g. The old tail drive obscured most of the display. Its underside lies 32 units above the top of the display housing in the model.

## Current mechanism

An LDraw unit is 0.4 mm. The design uses [two Core Sets](kit.md). Twelve coloured 3L beams double as spacers and ties. The 10L cross shafts carry the eyes and tail on separate rails. The tail motor sits 64 mm farther back. Twin side frames leave the display and keypad between them. Double white bends enclose each 9L foot on two long pins. Moving the four mounts down one hole cleared the right USB socket. Each 5L shaft engages three cross holes between its two bushes.

- A raises the finger at positive speed. A shorter bend puts the first upper contact at 20°. The lower limit is the floor at about 29.5° down. The program backs off 19° from the upper stop and lifts through 12°.
- B opens the left jaw at positive speed. The short post under the fixed jaw limits closure at about 2.5° in, well before the nearest point. The open setting is 28° from the stop. The two rollers keep their ends captive. Try a soft paper tube 11–13 mm across. The tube stays on the table.
- C sends the tail backwards at positive speed. The program finds the front stop and backs off 27°. The warning adds 30° and returns. Start upright, with an empty grip. Keep the tail within 65° back and its front stop when moving it by hand. A forced backwards turn beyond 199° reaches the B lead before the bare tip would meet the structure at about 263°. The normal stroke stays clear of all leads.
- Port 4 looks for a card at eye level. The paper is below the beam. Each program first seeks the stops slowly, checks progress and limits each motion by encoder travel and elapsed time. A blocked mechanism can imitate an end stop. Test empty first.

## Checks and limits

We checked full LDraw surfaces and keyed holes, including the seated body, moving groups and insertion from the directions in the plan. We sampled the rigid motions in 0.5° increments to first contact in both directions, including against the floor and cable solids. The moving finger, tail and jaw occupy separate swept regions. With the motor outputs fixed, a linear joint calculation left only spin of round pins and captive shaft stacks. The calculation assumes fully seated pins, keyed fits and axial retention. It cannot predict loosening.

Foot centres are at x = ±260 and z = ±80 on the plane y = 270. With four 8 g leads, estimated part masses, a 3 g load at the jaw and an EV3 including battery of 249 or 288 g, estimated totals are 691 and 730 g. Over the working range the centre projects within 13 units sideways and 4 units fore or aft of the middle. The smallest edge distance divided by centre height is about 0.33 forward, 0.34 rearward and 1.05 sideways. These are static estimates. The model trades some fore and aft margin for the clear screen and four equally braced legs.

The four 25 cm lead paths measure 23.5, 23.4, 24.2 and 24.3 cm for A, B, C and 4 respectively. The narrowest estimated cable-to-part gap is 4.1 mm. Keyed plugs clear a 20 mm withdrawal path. Display, buttons and both USB approaches remain clear. The 8 mm charging probe clears 30 mm at the jack under ports 1–4. Both batteries fit. After unplugging A and B and lifting off the moving jaw unit, either pack can leave the inverted EV3. The fixed jaw can stay.

Check connector latches, slack, flex, grip force, tipping, speed signs and the three stop positions on real hardware. The model does not establish tested load limits.
