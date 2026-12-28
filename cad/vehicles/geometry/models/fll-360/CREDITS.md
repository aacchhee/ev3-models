# Raised-load Cart

Author: Brick Studio

Model inspired by Fllcasts. The public [Inertia Bot preview](https://www.fllcasts.com/materials/360-inertia-bot-lego-mindstorms-robot-with-a-large-inertia-cargo) and [lesson](https://www.fllcasts.com/course_sections/367) supplied the idea of a raised EV3, the side support layout and the inertia experiment. FLLCasts retains its rights in the preview and teaching materials.

## What Brick Studio changed

The preview names sets 45544 and 45560 and leaves the wheels to the builder. This independent reconstruction uses one EV3 Education Core Set 45544. Brick Studio chose 56 mm tyres on a 120 mm track, two large motors and a rear ball caster. The small front rollers sit 1–2 mm above a level floor. Hard braking can tip the cart forward onto those rollers. The full FLLCasts instructions are subscription material, so the exact part layout and sequence cannot be compared with those pages.

The [assembly plan and drawings](BUILD.md) retain all 90 placements and their order from Brick Studio’s earlier 30-step wheel version. One named step plan replaces the separate stage lists. Brick Studio rewrote the captions, drew the assembly views, added green hole marks, shaft sections and a wheel orientation comparison, and checked the clearances in CAD. Two 25 cm leads connect the left motor to B and the right motor to C as seen from behind. The coloured paths and plug details explain how to route the two black leads.

Brick Studio drew the rechargeable pack on the cart throughout the guide. The [battery chapter](../../../../../robots/raised-load-cart/battery.json) also shows the flat lid for the six AA backup cells. The EV3 counts once with either power source. Charge the pack on the assembled cart under ports 1–4.

The new service pictures show the two EV3 plugs coming out, the leads resting behind the motors, four supports coming off and two blue pins lifting clear. The full cable paths appear in the rear and lift views. The side details crop the far ends. Separate pictures show the release tabs, the opening and closing motions and each return step. For the pack and AA fitting procedure, see *Installing Batteries* in the [LEGO Education EV3 User Guide](https://le-www-live-s.legocdn.com/sc/media/files/user-guides/ev3/ev3_user_guide_en-20dff91180424fe8a9148052f5288c82.pdf).

Run [service.py](service.py) after the drawing setup in [BUILD.md](BUILD.md) to reproduce the battery illustrations. Run [check_service.py](check_service.py) to sample the charging, removal and reassembly clearances.

Drawn by Brick Studio under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This licence covers our own illustrations. Parts from LDraw.org under CC BY 2.0 and 4.0. See the [individual authors and licences](../../../../../ldraw/AUTHORS.md).
