# Rebuilding SamBot

The 16 reference groups in [BUILD.md](BUILD.md) use the placements in
[model.ldr](model.ldr). The reader uses [plan.json](plan.json) and the finer
order in [STEPS.md](STEPS.md). The part numbers in the plan count type 1 lines
of the model from 1. Keep the existing placement numbers when extending the model. In the legacy plan move each entry in stepIds together with its step. The routine export pairs each name with its step. Check the IDs with sambot_reader.py --check.

Run from the repository root with the drawing dependencies. The cable views
also use the C++17 rasterizer in the Discovery folder and the standard
`cad/keyed_leads.py` and `cad/ribbon.py` geometry. The reader command updates
only SamBot in the shared `ev3lessons.yml`.

```sh
S=cad/lessons/geometry/models/sambot
P=studio/guides/lessons/cad-tracked
python "$S/assemble.py"
python tools/prepare_drawings.py
python "$S/../buildsteps.py" sambot --draw build/lib --only 4,7,37-41,43,45-49,51-54,56-57,60-61,63,65
python "$S/sambot_depth.py"
python "$S/sambot_views.py" --arm "$S/steps/sambot-step-38.png" --output "$S/steps"
python "$S/sambot_views.py" --only 4 7 43 --output "$S/steps"
mv "$S"/steps/sambot-step-*.png "$P/"
python "$S/sambot_views.py"
python "$S/sambot_views.py" --references
python "$S/sambot_reader.py"
python "$S/sambot_reader.py" --check
python "$S/sambot_check.py"
python "$S/sambot_check.py" --mount
python tools/routine-check/battery.py "$S/model.ldr"
```

Use `--only 1-65` in the first drawing pass for a whole rebuild. Apply the seated axle sections once to fresh plates 53, 54 and 56. The arm
inset needs the plain picture from step 38. The second pass produces 66–71
and accepts a subset such as `--only 66 67`. The views of the motor and sensor
sockets pull each 933c01 plug 62 LDU out along its own axis. The short pieces
of flat cable in these views have closed ends. An optional extra cable at 38
and 66 goes to A only with a custom program. The stock program uses B, C, 2
and 4. C passes behind B, and 4 passes in front of 2.

## What the checks cover

The arms have opposing pins. Either arm hits the ultrasonic sensor on
its own side within a 7 LDU outward movement, before the pins can slide
free. Leave the speaker side with its touch sensor alone. The right
ultrasonic sensor comes off with its L-beam as one piece. Its two
vertical pins stay in the motor. Keep the EV3 supported while removing the
right arm with all four of its pins. The EV3 and touch sensor slide right
together, then lift towards the scoop. The access pictures use the AA version.
The deeper rechargeable battery fits in the same mount and can charge in
place. Both lids are blocked in normal use, which is why the reader ends
with battery access.

* The mount test uses the routine check's swept volume allowance. It tries
  both battery shells, the revised attachments and the removal translations.
  The support test finds a common plane on the tyres and the eight scoop
  tips, then measures clearance to the deeper pack.
* The cable test uses the larger shell and checks the AA lid too. It samples
  the seven named poses in the plan and three intermediate poses per move.
  Each plug follows its socket. The test measures tip-to-tip length, bend
  radii and distances to parts and other leads, including the optional A.
  It samples the sweep of the arm and lid separately. The seated check also
  probes beside each latch and checks the charging passage.
* These are geometric samples. Real parts must still confirm pin fit, hand
  access, balance, cable stiffness, available slack and how the loose loops
  move when the EV3 is lifted. Support the brick and guide the loops by hand.

See [CREDITS.md](CREDITS.md) for the source and the reason for moving the EV3.
