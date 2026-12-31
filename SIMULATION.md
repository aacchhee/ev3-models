# Robot profiles for the simulator

Studio collects each supported robot’s `simulation.yml` from its pinned model checkout.
The simulator needs no connection to the repository or to the brick. Quarto lessons can
use the same small file and select one key. Keep each entry beside its model and set
`"simulation": true` in the owning `robot.json`. Use the IDs from `profile.json`.
For a worked example see [BOBB3E](robots/bobb3e/simulation.yml).

| Key | Meaning |
| --- | --- |
| ports | Left and right motor letters in that order, facing the front |
| sign | 1 for positive motor speed forward, −1 for negative |
| diameter | Wheel diameter in mm, or equivalent track pitch diameter |
| spacing | Wheel or track centre separation in mm |
| sensors | Inputs 1 through 4, with an empty string for an unused port |
| driveRatio | Wheel revolutions per motor revolution, default 1 |
| rangeOffset | Distance from axle to the range sensor, forward in mm, default 80 |
| colorOffset, sideOffset | Position of the middle of the colour sensors relative to the axle, forward and right in mm, defaults 60 and 0 |
| colorOrder, colorSpacing | Colour ports from left to right and spacing in mm, defaults port order and 64 |

The first five keys are required. A profile defines one virtual build. Optional
sensors may be left off. Confirm real ports separately. The field, program and
recordings stay independent. Layout coordinates use millimetres. Divide LDraw
dimensions by 2.5. Distinguish model geometry from measurements on a floor.

## When a model changes

The person making a model or wiring change updates its simulation in the same
branch. Check wheel axes and gear teeth, front and left/right roles, sensor
orientation and offsets against the new assembly. Recalculate affected estimates.
Run a straight drive, mirrored turns and a reading on each mounted sensor.
After reviewing the changed values, run `python tools/simulation.py --reviewed bobb3e`
with the appropriate robot ID. The check covers the record, wiring, assembly,
plans and simulation data. It detects changes since review, including a deleted
profile. CI runs `python tools/simulation.py`. Have a second person compare
the profile to the assembly before promoting it and updating the Studio pin.

Travel and sensor placement are idealised. The model uses a circular collision
envelope, one forward range ray and downward colour sensors. Range offsets are
limited to the body radius. A moving head or rear-facing range sensor needs a
different model. Track slip, braking, fork loads and infrared response still need
physical trials. A passing simulator check never changes the guide’s build status.
