# Trunk Lifter

Our own design, checked in CAD, not built yet.

## Ideas

Model inspired by FLLCasts. All three public pages below were consulted on 30 December 2026. The idea was an elephant with a working trunk. The construction, illustrations, words and code are our own.

- [FLLCasts material 674](https://www.fllcasts.com/materials/674-elephant-lego-mindstorms-ev3-robot-that-looks-like-an-elephant) credits LEGO for the original instructions. No individual designer, year or reuse licence was shown on the public page.
- [Haslett Robotics Club, 2013](https://haslettrobotics.com/2013/10/20/the-new-ev3-bot-in-elephant-form/) describes a late discovery of an early assembly error and the benefit of keeping the head and legs intact. We split the legs into separate modules and show the head pins before closing the cheeks. No individual model designer or reuse licence shown.
- [Molex, 2021](https://bversion.com/WordPress/2021/02/03/lego-mindstorm-elephant/) describes the risk of starting at an unknown angle. We use the visible straight rails and upright ear roots to set zero by hand, then limit each stroke by feedback and time. The post identifies its author. No separate design credit or reuse licence was visible.

## Rechecking the 119 pieces

One 45544 was short ten full bushes, four 6536 blocks, three 11L beams, two rims and one frame each of 5 × 7 and 5 × 11. The two opposed L beams did hold the lower motor. Both battery options fitted and the brick could lift off. The rim supports were captured by bushes but four rims were unavailable. The old flat tip first reached the table around 23.5° down and the eyes around 24.5° up in half-degree mesh samples. Even 24° each way was too much. With estimated masses for the brick, leads and a 2 g load the old forward margin was about 0.12 g. We could not reproduce 0.39 g. The two nominal leads had no drawn paths.

## Changes and checks

One LDraw unit is 0.4 mm. [Inventory](kit.md) lists the 180 rigid pieces. The 25 cm sensor and trunk leads and the 35 cm ear lead are separate.

- **Legs.** White pillars with two pins in each T carry the weight to red toes. The rear blocks use a spare axle hole. Two pins hold each foot and a blue tie against the pillar. Widening the support towards the head with 9L rails moved the front toes forward 24 mm. The two frames now brace the ear motor. The four EV3 pins stay on top.
- **Balance.** The heavier forehead initially left only about 16 mm forward. With the shifted feet the limiting calculated margin is about 39 mm, or 0.26 g horizontally. Estimates include a 249 or 288 g loaded brick, two 76 g motors, a 29 g sensor, three leads at 8, 8 and 11 g and up to 2 g at the tip. Sampled the trunk every half degree to ±24° and the ears every 3° to ±30°. Total estimated mass is 655–694 g with the load. These are static estimates.
- **Movement.** The hanging tip now leaves a free hole through all three layers. The first contacts were near 29° down at the floor and 49° up at the eye spacers. With B at −19° and +18° the centre of the paper loop rises by about 46 mm between positions. Estimated peak trunk torque is about 1 N cm. A moves both bent ear outlines together, normally within 22° of upright. Without leads the first contacts were the frames near −130° and +146.5°. Keep within the working arcs. The ear shaft runs through both posts, with grey bushes inside, two half bushes on each outer shoulder and another at each end. A separate 8L axle and two pins secure the motor.
- **Fit.** Checked full triangulated part surfaces and sampled insertion paths at most 2 LDU apart. The motor pins go through its rib before the L beams, both cheeks seat from outside and the back lowers onto four blocks. Fit the tusks before adding the front legs. The joint constraint calculation with motors locked left pin rotations and spin of the captive round eye axle. The two 7L shafts have paired spacers between the eye tab and both cheeks. Check end play and stiffness on a real build.
- **Access.** Moving the forehead and eyes forward cleared the sensor plug and charging path. Both batteries fit. Unplug at the EV3 and lift off the brick to change them. Screen, keys, both USB openings and an 8 × 30 mm charging approach are clear in the model. Keyed plug withdrawal was sampled through 20 mm. The drawn lengths to ports 4, B and A are 24.3, 24.4 and 33.6 cm. Minimum modeled cable clearance to rigid parts is about 1.3 mm. Both moving groups clear the leads through ±24° at B and ±40° at A. Check finger access, slack, bending and charger fit before powering up.

[Rebuild and checks](BUILD.md) · [Credits and licences](CREDITS.md)
