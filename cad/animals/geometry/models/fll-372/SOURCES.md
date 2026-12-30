# Six-foot Crawler

Our own design, checked in CAD, not built yet.

Model inspired by FLLCasts. We consulted these public pages on 30 December 2026. Only the ideas listed here informed this design. No third-party geometry, instructions, art or programs are included.

* [FLLCasts material 372](https://www.fllcasts.com/materials/372-anty-lego-mindstorms-robot-that-behaves-like-an-ant), FLLCasts, 2017. No named designer or open licence on the public description. An ant that gets along without wheels. We used our own draft for the gearing and rebuilt the head and its supports.
* [Insect Walker v2](https://frankvandermost.com/mocs/insect-walker-v2/), Frank van der Most, 2018. No open licence identified. Simpler, lighter feet suggested putting the extra detail on the head and leaving the moving bars light.
* [Hexapod](https://qbotics.wordpress.com/coursework/lego-nxt-hexapod/), Qbotics, 2012. No individual designer or reuse licence identified. The experience with lost gear timing led us to show a one-tooth mistake and compare the two sides before running.

## What changed

The 100-piece draft needed 12 full bushes and eight 3 × 5 L beams, two too many of each. A trial frame across the centre supports obstructed the hub and the long post. We kept the braced fixed grey soles, changed spacers to short ties, used straight 13L rails at the front and lowered the eyes 8 mm for cable room under the battery. Tall white feelers with dark tips mark the front. All 120 rigid pieces and three 25 cm leads fit a single 45544. See [inventory](parts.md) and [kit](kit.md).

## Checks on the rebuilt model

One LDraw unit is 0.4 mm.

* **Drive.** The 40-tooth driver is 32 mm from each 24-tooth wheel. Both small wheels on one side need the same crank angle. A 7.5° tooth offset gives clearance. Across one tooth pitch sampled every quarter degree the closest gear surfaces were about 0.09–0.12 mm apart. The 13L bar stays parallel as its pins describe circles of radius 5.66 mm. Both sides completed a turn in 1° mesh samples without unintended contact.
* **Constraint and assembly.** With the motors and gear trains locked, the remaining free rotations are on pins and a captured round bearing. Two supports hold each fixed sole. We swept the approach to each joint and the removals for service with full part surfaces, allowing for the mating ends. Short assemblies are built on the table before they meet the frame. Check real pin pressure and backlash, especially the paired cranks.
* **Stance.** We estimated the mass of each piece, 8 g per lead and 249 or 288 g for the loaded EV3. Total estimates are 611 and 650 g. We sampled the sides independently at 5° intervals including aligned, staggered and single-sided motion on a level plane. The narrowest forward support margin is about 19 mm, rear about 28 mm and lateral about 44 mm. Maximum roll is about 2.7°. The lowest estimated static tipping acceleration is 0.27 g. These estimates replace the previous margins. Compliance can change which foot touches first.
* **Direction.** Facing the eyes from behind, C drives the left pair and B the right. Negative shaft speed turns the low part of the moving foot path towards the tail. The reaction should move the frame towards the head. One cycle takes 216° at the motor. One pair has an ideal stroke of 11.3 mm, or 18.9 mm of stroke per motor turn. Travel depends on drag, rocking and floor grip. The earlier figures of 15 mm and 5° of yaw are unverified. Measure both on a mat.
* **Access.** Both packs fit. Fit the battery first. Screen, keys, USB openings and charger have clear approaches. To change packs, unplug at the EV3, take two half bushes off the left and draw the whole left side straight off. Slide the brick off the remaining pins. Reverse steps 89–91 to rebuild and check crank timing.
* **Leads.** With room for the plugs and bends, estimated routes are 24.3 cm left, 24.3 cm right and 23.6 cm to input 4. Keep the rear loops away from the feet and the head loop below the screen. We checked a 20 mm plug withdrawal. The old 11–12 cm distances omitted the bends. Check actual plug boots and cable stiffness by hand.

[Regeneration](BUILD.md) · [Credits and licences](CREDITS.md)
