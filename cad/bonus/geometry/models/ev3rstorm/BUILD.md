# EV3RSTORM

[Drawing index](../../../../../robots/ev3rstorm/README.md) · [Instructions and parts by step](reader.json) · [Source and credits](CREDITS.md) · [Editing the plan](../../../../../STEP-PLANS.md)

Steps 1–425 build the tracks, torso, tools and beacon car. Steps 426–441 show charging and battery changes. The four text columns are English, Norwegian Bokmål, Russian and German. Green rings and crosses mark the holes to use. Small sections show insertion depths.

The [LDraw file](model.ldr) gives each placement a stable ID. Use the [plan](plan.json) for assembly order, intermediate positions and leads. The rotor is shown beside the robot in the file because it comes off before the launcher goes on. The car is a separate model. Each track uses 36 sections to draw one rubber belt. The red band is a single part in the file. The drawings show it stretched between the two ball pins.

The launcher follows pages 104–116. It hangs on one light grey pin in the rear hole of each red fork, and the crank rocks it. [check_launcher.py](check_launcher.py) turns the crank a full circle with the magazine, balls, arm and frame in place. `--step 1` checks every degree. The gears turn 3:1, so three motor turns are one shot.

## Rebuild the pictures

From the repository root, with the [CAD dependencies](../../../../README.md) installed, run

```sh
robot=cad/bonus/geometry/models/ev3rstorm
python ldraw/check.py "$robot"
python cad/step_plan.py "$robot"
python "$robot/check_launcher.py"
python "$robot/draw.py"
python "$robot/site.py" "$robot" robots/ev3rstorm/guide
```

Use `python "$robot/draw.py" --check` to compare all drawings and reader data with a fresh render. Pass `--only 72 73` to draw just the two steps where the bridge goes on. A partial draw updates the whole reader file.

LDraw release 2026-11, [offline archive](../../../../../ldraw/used-parts.zip), SHA-256 `c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb`.
