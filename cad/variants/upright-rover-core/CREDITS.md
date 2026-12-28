# Upright Rover, one core set

Brick Studio designed the rover and drew the guide. [Space Explorer by Fllcasts](https://www.fllcasts.com/materials/377-space-explorer-lego-mindstorms-robot-for-exploring-the-space) inspired the design. The comparisons below use Brick Studio’s own two source files. The Fllcasts instructions were unavailable for a part-by-part comparison.

The drawings and instructions use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [LDraw part authors and licences](../../../ldraw/AUTHORS.md) cover the part geometry under CC BY 2.0 and 4.0. Philippe Hurbain’s [EV3 cable parts](https://philohome.com/nxtcables/nxtcable.htm) supply the keyed plug geometry.

## Changes from the local design sketch

The [original sketch](base.ldr) groups 101 placements into 20 stages. The Core Set adaptation uses 100 placements in 32 steps. A stud is 20 LDraw units. Directions assume a view from behind the rover.

| Area | Change |
| --- | --- |
| Power, steps 1–2 | Use the EV3 with the deeper rechargeable pack, 95646c01, in place of the AA version, 95646. Move the EV3 and its eight black pins one stud forward to clear both red hubs. The six-cell AA option uses the same new position. |
| Nose frame, steps 16–17 | Replace two black 11954 elements, two joining pins, eight long blue pins and four black 3L beams with one grey 5×7 frame, four long blue pins, two upright black 3L beams and two upright grey 5L beams. |
| Nose rails, steps 18–19 | Use six black pins from the back, four above and two below. Lower the upper 9L beam by one stud. The lower beam, ball holder and ball keep their positions. |
| Ultrasonic mount, steps 22–24 | Move both blue pins, all four cross blocks, the sensor and both 3L axles one stud right and one stud down. |
| Nose attachment, steps 25–26 | On each side move the higher frame pin down three studs, past the other pin. Use white 3×5 L beams at the nose so both grey ones remain available for the motors. |
| Cable guide, steps 30–31 | Move the 12L axle and its two yellow stops two holes forward to leave port 4 accessible. |

The motors, wheels and other rigid placements are unchanged. Three 25 cm leads connect the left motor to B, the right motor to C and the ultrasonic sensor to 4. Negative shaft speeds drive the rover forward.

## Changes from the earlier Core Set guide

The [earlier Core Set model](https://github.com/aacchhee/ev3-models/blob/0487ca08e4b3dc301307158df4ef725769a1a791/cad/variants/upright-rover-core/model.ldr) already contained the structural adaptation. This edition keeps all 100 positions, rotations, part numbers and step assignments. The only part colour changes are the two white 32526 beams at step 26. The editable model adds placement IDs. [The plan](plan.json) records cameras, separate assemblies, movements, four-language actions and ports for this build.

- The new cover and all 32 views use the edited model. Green rings and crosses identify round and axle holes. Close-ups show both sides of the motor and nose brackets, sensor placement before the axles, axle depths, wheel orientation and the short ends of the long blue pins.
- The cable illustrations now use flat runs and keyed plugs. They show the loose end at step 29, both stops on the cable guide, connector latches, slack and routing clear of the buttons, wheels and floor.
- The captions clarify the rear view, hole positions, axle projections, flush ends, power options, charging access and slow starts. The separate [battery chapter](../../../robots/upright-rover-core/battery.json) shows the drive moving as one unit with all three leads connected. It marks both pairs of pins and the battery latch recesses, follows the same cable twist in both directions and checks all three routes in a dedicated final view.
