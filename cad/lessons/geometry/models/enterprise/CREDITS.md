# Enterprise

Original design by Sanjay Seshan and Arvind Seshan, © 2020 EV3Lessons.com.
Redrawn by Brick Studio with parts from LDraw.org. The guide and drawing adaptations
retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The original pages retain the authors' credit. The revised sequence, additional
views, translations and wiring are described in the [drawing recipe](README.md).

- [Original instructions](https://ev3lessons.com/RobotDesigns/instructions/Enterprise.pdf)
  SHA-256 `d8384c7cde030a6c0729cef77d08ccf19905d6fc6d8db0613214d3a58f8f573e`
- [Original LXF](https://ev3lessons.com/RobotDesigns/instructions/enterprise.lxf)
  SHA-256 `ab0214eb6ac32cc4d64e0ab34d467e27dbddf71d6842347b60d4c60cd060fc0f`
- [LDraw library credits](../../../../../ldraw/AUTHORS.md), CC BY 2.0 and 4.0
  · `ldraw/used-parts.zip` SHA-256 `c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb`

## Changes from the original

[assembly.ldr](assembly.ldr) and [model.ldr](model.ldr) share the same 118 placements. The design follows the LXF except for the gyro support. The drawings, assembly order, battery choices, program versions, captions and wiring are Brick Studio adaptations.

The original gyro can turn on one round pin. To keep its direction fixed, we put a grey 3L axle 4519 through the central cross hole instead of the blue 6558 at placement 112. Two light grey 32039 connectors take the place of the red 32034 arms at 110 and 114. A black three-hole beam 32523 (new ID 122) spaces them from the front frame. Two dark tan 6587 axles with studs (LDraw 28) replace the blue 43093 pins at 111 and 115. Their stops face forwards. All six pieces come from 31313. The sensor itself stays in the same position.

At 74 stop half a stud short. This leaves room to lower the connected gyro from underneath in step 75. Seat the axles from the front only after aligning both sockets. The two cutaways show the difference in depth.

### Representation and parts

* The converted LXF uses LDraw geometry, axes, units and colours. Black,
  blue, red, yellow, light grey and dark grey are LDraw 0, 1, 4, 14, 71
  and 72. Each electric device uses the complete LDraw assembly in white
  with its built-in details. Those details simplify the original materials.
  Captive motor hubs and the touch button count with their devices. LDraw
  32123a supplies the six yellow half bushes called 32123 in the LXF.
* The base tally on page 2 says 82. The model through printed step 17
  contains **84**, including both front L-brackets and their four pins.
  The revised gyro support brings the original **117** up to **118**. Packing
  lists count solid parts, leads and power choices separately.
* The guide shows the EV3 with rechargeable pack (LDraw 95646c01) in the
  same position as the source brick 95646. The latter stays in the model
  and kit tray and represents the alternative six AA cells and lid. The
  rechargeable battery and charger are separate from Home Set 31313.
  The battery views also show 99141c01 without the lid and 99143 separately.
* The printed cover shows the fully equipped robot. The three new covers
  show the minimum wired builds for their programs. Enterprise uses the
  base alone. Enterprise Range adds the six parts of the left infrared
  unit. Enterprise Dual adds the six parts of the two downward colour
  units. Both versions have 90 solid parts. One 31313 supplies the base
  and Range. Dual needs an extra 95650 and the optional gyro is 99380.
  One Education Core Set 45544 supplies both of those extras.
* The optional fully equipped view keeps the touch unit on the right,
  unplugged, with two colour sensors. Leaving that touch unit off gives
  112 pieces. Keeping touch connected and omitting the left colour unit
  gives 115. The assembly drawings isolate individual options by hiding
  unrelated options. No second set of base parts is required.

### Sequence and illustrations

The redrawn build has **101 steps**. The PDF has 24 numbered positions,
with the rear view on page 6 unnumbered. The plan uses 18 for that view.
The original pages remain available for comparison. The following table
maps the printed steps to the new instructions.

| Printed | New | Change |
|---|---|---|
| 1–3 | 1–11, 17 | Join the motors and large frame upside down. Separate both red pin pairs and their blue axle pins. Isolate the four hidden frame openings above the sections. Build the rear beam and left upright on the table. |
| 4–6 | 12–16, 19–30 | Prepare the left bent support before fitting the upright and EV3. Support the EV3 until step 20. Build each bent support separately, feeding each long blue pin to its collar before adding the bent beam. Show the four simultaneous connections and the second upright. |
| 7–8, 10–12 | 31–46 | Make both red pivots before adding the rollers. Show the short axle in the round hole of 32013, its free cross socket and the long connector. Fit each bare rim, stopped axle and bush to its L-beam before joining it to the upright and long connector. |
| 9, 16–17 | 47–56 | Install the small front frame first, then each rail and its bracket while the drive wheels are out of the way. |
| 13–15 | 57–66 | Fit one complete drive wheel at a time. Show the axle depth, which rim face goes out and where the bushes stop. |
| Rear view | 67–70, 101 | Add drive wiring, a base check, routes through the options, the equipped comparison and wheel and motor tests. |
| 22 | 18, 71–76 | Put the flat gyro lead between the motors before the brick goes on. Build and plug in the gyro before fitting it from below. |
| 23 | 77–84 | Build both sides of the medium motor mount and insert its plug before attaching the unit. Check clearance under the motor. |
| 19–20 | 85–94 | Fit touch on the right and infrared on the left after the underside modules. Show the attachment holes, the direction of each sensor and one cable at a time. |
| 21, 24 | 95–100 | Fit the downward colour sensors last. Show the left plug entering from the side above the sensor and check that the two lenses are level. |

* New instructions in English, Norwegian Bokmål, Russian and German
  accompany the views, part trays, option links, program descriptions
  and packing lists. The drawing colours distinguish new parts from
  earlier ones. Green targets and arrows, alternate angles, close-ups,
  cutaways and orientation comparisons show how joints fit together.
* The source geometry has no flexible wiring. The new drawings use
  LDraw 933c01 plugs, flat lead models and coloured paths to trace the
  black EV3 leads. B goes to the left drive, C to the right and A to the
  medium motor. Ports 2, 3 and 4 serve the gyro, right colour sensor
  and infrared sensor. Touch and the left colour sensor share port 1
  and one 25 cm lead. The full example uses four 25 cm, two 35 cm and
  one 50 cm lead. The diagrams show suggested slack loops.
* The separate **Change the batteries** chapter adds no parts to the
  build. It shows where to charge, how to release a tight cable, remove
  the side supports and rear uprights as units, lift out the EV3, open
  and close the AA lid and put everything back. The pictures use the
  common base. Touch and infrared can stay on the side supports.

The geometry, wiring, clearances and removal paths have been checked
in the digital model. No physical build or charger fit test is claimed.
