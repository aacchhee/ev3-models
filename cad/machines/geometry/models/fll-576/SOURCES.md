# Low Tower Crane

Our own design, checked in CAD, not built yet.

Model inspired by FLLCasts. The public descriptions below were consulted on 30 December 2026. No outside geometry, illustrations, program or instructions were used.

* [Material 576](https://www.fllcasts.com/materials/576-cron-lego-mindstorms-ev3-crane) and [lesson 1012](https://www.fllcasts.com/tutorials/1012-balancing-the-jib-of-the-crane), FLLCasts, 2018. No named designer or open licence in the public descriptions. A counterweight can relieve the lifting motor. We used the idea to compare the hand force with two wheels and one.
* [Mobile Crane 14x8x10](https://sariel.pl/2008/12/mobile-crane-14x8x10/), Paweł Kmieć (Sariel), built in 2007 and described in 2008. No reuse licence identified. Reported turntable loading and the use of outriggers prompted a support and clearance check with the load far from the tower.

## From the draft to one Core set

The 74-piece draft used eight 3 × 5 L beams, two more than one 45544 supplies. The lift motor also covered the side USB opening. The paired arm rails and captive wheels worked. We put the lift on the other side, reversed the medium motor, added a green contact bar and used two rigid frames with paired 5L struts. The 15L feet are 112 mm apart on centre. There are [87 rigid pieces](parts.md) and two leads in [one 45544](kit.md).

We tested a lower turning stage with the 28-tooth table, a 12-tooth drive and the spare large motor at 32 mm centres. At 15° and 30° to either side the drive intersected the crossmembers. Mounting the motor below the tower took at least 56 mm more height before adding a base. That loses the low pick-up point and introduces a moving lead across the bearing. The finished crane keeps the fixed tower. There is no winding cable or winch. The jaw travels outwards and up in an arc.

## Measurements

One LDraw unit is 0.4 mm. We checked triangle surfaces in addition to the hole and pin tests. The flexible tyres have to stretch onto the rims.

* **Travel.** In half-degree samples the original arm first reached the table near 63.5° down and the motor case near 39° up. The original claim of 70° down and 45° up would not clear. On the rebuilt crane the white bracket meets the frame about 45.5° down and the rear beams approach the case about 39° up. The programs find the lower stop gently and work between about 24° down and 10° up. The estimated pinch point rises from 64 to 123 mm and moves from about 81 to 114 mm forward of the pivot. The old heights referred to a different point.
* **Jaw.** The draft met its fixed sides around 25° past vertical. The new green and red bars meet about 8.5° past vertical. The other mechanical limit is about 145.5° open. The programs open only about 38° from the closed stop. Positive A opens and positive D lowers. The two changes of direction are deliberate consequences of the mounting faces.
* **Restraint.** Four tower pins, two pins per leg strut and two hub pins per rail keep the stand and the locked arm rigid. The remaining rotations in the joint calculation are pins and the retained wheel shaft. The grip shaft passes through two white arms, both red crosses and a central bush into the hub. Support the loose jaw and bush until it is in.
* **Balance.** The estimated moving mass is 149 g, about 14 mm forward of the pivot at level. The same calculation on the draft gave 148 g and 13 mm. The old 125 g estimate was low. Removing a 28 g wheel 104 mm behind the pivot increases estimated nose-down torque from 2.1 to 4.9 N cm. With estimated 249 or 288 g loaded bricks, 8 and 11 g leads, half-degree arm steps and six jaw positions, the projection stays at least 37 mm inside the support lines with 4 g in the jaw. The estimated tipping threshold is at least 0.40 g. A 50 g comparison gave 0.34 g or more. This is a static calculation. Use a paper load under 4 g only.
* **Access and wiring.** Both batteries fit and come out through the open back. Unplug D and move the loop aside first. Support the tower on its side to charge from below. Screen, buttons and both USB approaches are clear. Plug withdrawal was checked over 20 mm. D uses 24.7 cm of a 25 cm lead. Keep it snug behind the brick. A uses a 35 cm lead in a wide loop clear of the front. Sampled moving paths use about 34.4 cm across the arm sweep. The old short estimate did not allow for the return loop. Real slack, brakes, slipping, cup swing, polarity and the repeatability of the stopping points still need a physical test.

[Regeneration](BUILD.md) · [Credits and licences](CREDITS.md)

## Supported cup exercise

The old powered homing and pinch exercise is superseded by the level gauge, two fixed shelves, captive paper neck, one-way support and adjustable tray in [the cup exercise](../../../../../robots/low-tower-crane/PYTHON.md). The green crosspiece and its two blue pins now stand upright between the side brackets. The bar rests against the green stop about 94.1 mm ahead of D. Centre the paper neck before marking. The 24.71° inward swing from the illustrated pose is measured at red side contact. The two flat side faces slide past each other before that. The red gate stops on the grey tips. Use the arm, jaw and lead envelope figures above for the unloaded limits only. The working arm now rises from level up to 23° including allowance. The red jaw starts 60° from its closed stop. The revised controls and fixture have no physical confirmation.

### Withdrawal at the landing

Raise the wedge another 12 mm **after** fully opening the gate. Keep the cup flat on the deck throughout. A 2 mm lift normal to the ledges followed by a 20 mm parallel slide uses at most 9.66 mm of height up to 23°. The deck now provides at least 18 mm slack. Keep 80 mm or more of the neck flexible. With a 22 mm horizontal offset the required free length is under 76 mm. Stop for any tightening. The terminal 30 mm descent releases the head. The last two panels in lift.svg show this sequence.

The stand model separates wedge contact from the Down key. A simulated gate slip while aloft counts as an insecure load even after a red stop. The stop cannot guarantee a catch once the gate moves. Keep supporting both cup and arm during fault recovery.
