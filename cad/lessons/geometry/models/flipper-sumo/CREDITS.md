# Flipper SumoBot

[David Luders’ original model and building sequence](https://ev3lessons.com/RobotDesigns/instructions/Flipper.lxf) © 2020 EV3Lessons.com. Redrawn by Brick Studio with [parts from LDraw.org](../../../../../ldraw/AUTHORS.md) under CC BY 2.0 and 4.0. This adaptation retains [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

## Changes from the source

The [101-step build](BUILD.md) follows David Luders’ design with a new construction order and these changes. Part IDs below refer to [model.ldr](model.ldr). The [plan](plan.json) records the source stages for each action.

* **Order and instructions.** The LXF has 121 robot part placements, a separate handset and a nested sequence. This guide splits and reorders the placements. It starts at the centre beam, lowers both drives onto the chassis together, builds the fork separately and seats the bevel gears before the transverse axle. The rear rollers turn on a studded axle. The lift motor and colour sensor get their cable ends while the sockets are exposed. Port labels, cable routes, four-language captions, insertion arrows, hole marks, sections, orientation comparisons, finished checks and the optional battery chapter are new.
* **Wheels.** Both drive axles, outer rims, outer tyres and end bushes (34, 38–41, 45–47) move 2 mm outwards on their own side. The inner wheels stay in place. This opens a gap between each pair of tyres.
* **Fork.** The lift motor rotor, axle, half bush and 12-tooth pinion (67, 70–72) rotate together by 8.33° about the forward axis to phase the bevel teeth. The motion detail at 101 shows a further 25° reverse input, 15° of unloaded lift and the starting position.
* **Front rail.** Both red 42003 connectors (112, 117) turn 180° about the forward axis and shift one stud inwards, putting their upright sockets on the inside. Their 2L axles (111, 116) shift three studs inwards. This clears the colour cable beside the rail.
* **EV3 support.** To clear the rechargeable battery above both drive motors, the EV3 rises one stud (8 mm). New black cross beams have seven holes at the rear (123, 32524) and three at the front (124, 32523). Six blue 3L pins (125–130, 6558) replace black 2L pins 103, 104, 120, 121, 13 and 119 respectively. Their short ends go into the chassis. The long ends pass through the new beams into the EV3.
* **Side beams and infrared sensor.** The two black bent beams and their upper pins, studded axle and sensor (1, 89–91, 93–98) rise with the EV3. Omit the two bottom pins (88 and 92, 2780) so this unit lifts straight off. The infrared sensor (95) also moves one stud forward to engage the brace axle through its centre cross socket. Use the dark tan 6587 axle with stud for 94 as for the roller, in place of the source’s tan one.
* **Power.** The default drawing uses the EV3 with rechargeable battery (95646c01 including 95656). The AA alternative uses the same brick with the 99143 flat cover. The tray counts one 95646 in both cases. After the build, optional steps 102–110 show charging, opening the compartment and reassembly. This procedure is our addition. Turn the robot over with a helper. Hold the EV3 and the infrared bracket clear of the table. Raise the chassis by about 7 cm with the six blue pins. All five leads can stay on. Steps 103–106 are independent fallback views if any short lead pulls tight. Lower the chassis before releasing that plug at the brick. Slide the lid or pack sideways after lifting it clear of both black beams.
* **Wiring.** The table shows every port change. Each cable keeps its original pair of ends. All ten plugs are centred and keyed to the LDraw sockets, including the raised brick and relocated infrared sensor. The flexible runs are new. The pictures shorten free ends and leave out excess slack. The five trace colours identify paths. The supplied leads are black. Loop spare cable behind the EV3, away from the wheels, fork, battery and infrared eyes.

| Device | Source port | Guide port | Plug IDs, device / EV3 | Length | Trace |
|---|---|---|---|---|---|
| Lift motor | B | A | 10 / 9 | 25 cm | Red |
| Left drive | D | B | 8 / 7 | 25 cm | Blue |
| Right drive | A | C | 3 / 2 | 25 cm | Orange |
| Downward colour sensor | 4 | 3 | 12 / 11 | 25 cm | Yellow |
| Forward infrared sensor | 2 | 4 | 6 / 5 | 35 cm | Green |

The conversion snaps numerical drift to the stud grid and principal axes. LDraw provides the moulds and multicolour electronic assemblies. Each motor uses a case and hub (74042 and 54725 become 99550c01 and 99617c01, 74043 and 59158 become 99535c01 and 99543). Cable ends use 933c01 with black cable exits for 60410. The pulleys, half bushes and larger bevel gear use the library variants 4185a, 32123a and 32198a. The handset (122) stays separate.

Home Set 31313 supplies the 108 rigid pieces and five leads. Add a charged rechargeable battery and its charger, or use six AA cells and the flat cover. Fit the battery before mounting the EV3 at step 63. The infrared remote (72156) takes two AAA batteries.

## Editable sources and reproduction

The original Flipper.lxf has SHA-256 `07e25135cf7680b9e4682387d4bb4ef2c4cc36e7228e42222c728d03ff6e2009`. IDs through 122 are the original Part refID plus one. IDs 123–130 belong to the new support. Each step in [plan.json](plan.json) names the original source stages under the robot group. Its nested stage 7 contains four subassemblies. The 121 LDraw rows include a case and rotor for each motor and two plugs for each cable.

Run from the repository root with the [drawing tools](../../../../../cad/README.md). Reference versions are Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Open3D CPU 0.19.0, Pillow 13.0.0, PyYAML 6.0.5 and Node.js 24.22.3. The offline LDraw 2026-11 archive has SHA-256 `c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb`.

```sh
model=cad/lessons/geometry/models/flipper-sumo
generator=cad/lessons/geometry/models/buildsteps.py
out=build/run/inspect/flipper-sumo
python tools/prepare_drawings.py
python cad/step_plan.py "$model"
python cad/step_plan.py "$model" --step hinge-axle --output "$(mktemp -d)/hinge.ldr"
python "$generator" flipper-sumo --output build/detail --draw build/lib --only hinge-axle
python "$generator" flipper-sumo --output "$out" --draw build/lib --only cover,1-101
python "$model/fork_views.py" --output "$out" --draw build/lib
python "$model/service_views.py" --output "$out" --draw build/lib
python "$generator" flipper-sumo --output "$out" --draw build/lib --visibility
python "$generator" flipper-sumo --check
python ldraw/check.py "$model"
python tools/hole-marks/check_shapes.py
python cad/lessons/geometry/check.py ldraw/used-parts.zip "$model/model.ldr"
python tools/routine-check/battery.py "$model/model.ldr"
python "$model/check_build.py" "$out"
python tools/routine-check/routine.py "$out/order.ldr" "$out/reader.json" --library ldraw/used-parts.zip --sets 31313
```

[service_views.py](service_views.py) adds an enlarged underside to a fresh step 63 and draws the ten optional steps from the service poses. For a single service drawing, pass its number with `--only` to this script. The service steps consume no new parts.

To redraw just step 101, add `--only ready` to the full drawing command, then run [fork_views.py](fork_views.py) once on that fresh output. It uses the same drawing library and cable geometry. The `fork` entry in plan.json specifies the side camera, drive and lift groups, pivot and motor turn. The two side views share a pivot and grid scale of one stud per square. The angles show the unloaded fork’s travel from its starting position. A 25° reverse turn of the motor rotates the hub, axle, pinion and half bush. The 20-tooth gear, axle, fork arms and tip axle turn together by 15°. The frame, plugs and cables stay fixed.

To compare every source stage and part ID to the author’s file, pass `--source /path/to/Flipper.lxf` to [check_build.py](check_build.py). The file is optional for reproduction.

Keep the exported BUILD.md and public.yml with the editable sources. Copy the steps from `$out/steps` to `studio/guides/lessons/cad-tracked` and the cover from `$out/flipper-sumo.png` to `studio/guides/lessons/cad-covers`. Use public.yml for the Flipper SumoBot block in the lessons reader.

Once the reader and drawings are in place, regenerate [the packing list](../../../../../robots/flipper-sumo/PARTS.md), the four illustrated Markdown editions and their parts trays. The second command verifies that they match the reader.

```sh
python tools/plate_guide.py flipper-sumo
python tools/plate_guide.py flipper-sumo --check
```

## Interpreting the checks

The routine checker sees separate motor cases and hubs at 1, 21 and 22. These arrive assembled. It recognises no electrical joints for the ten plugs at 17, 35 and 93–100. The build check verifies motor pairs, plug orientations and the count in every tray. The fork pivot reported at 43 is intentional. The count at 63 compares the complete rechargeable assembly to the EV3 tray ID. Steps 72 and 75 each start a fresh wheel with the same black rim viewed from the same side.

The charging approach is 30 mm long and 8 mm wide. The battery check reports both fits and the charging approach free. Both batteries are blocked from sliding down while the unit is on the robot. The build check verifies the four optional plug withdrawals and the default lift with all leads retained. The service drawings use the additional cable paths in the plan. In chassis coordinates the EV3 moves −180 LDU in Y. The cover or pack travels +125 LDU from its seat in Y, then +320 in Z. Test the real cable loops, grip and hand access before changing cells. It samples solids every 1.6 mm with 0.8 mm voxels. The lower bounds for the two motor gaps in this geometry are 1.2 mm with the rechargeable pack and 8.4 mm with the AA cover.

The build check samples the flat lead surfaces, insertion paths and latch access. It uses the 933c01 cable section and a narrow probe above the tab. Its clearances are estimates. The gear check uses pitch and phase. A reverse turn of 25° at A lifts the unloaded fork through 15°. The movement check samples the fork at one-degree intervals above the tangent plane of the main tyres. The rear pulleys sit about 1.6 mm above this plane before the robot settles. Check the fork height on the floor, free movement, cable slack and grip, and the actual border readings on a physical build.
