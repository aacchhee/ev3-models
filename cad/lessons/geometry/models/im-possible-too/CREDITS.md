# I'm Possible Too

Original design by [Stu Nicholls](https://ev3lessons.com/RobotDesigns/instructions/impossible-too.pdf), © 2020 EV3Lessons.com.
Redrawn by Brick Studio with [parts from LDraw.org](../../../../../ldraw/AUTHORS.md) under CC BY 2.0 and 4.0.
This adaptation retains the [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) licence.

## Changes to the build

The EV3 sits one hole higher than in the original. Two extra 5-hole beams (32316) lift it 8 mm, so the rechargeable battery fits above the white rails. Four long blue pins (6558) replace the four short black pins. The additional beams and pins are in the two sets listed in [the guide](BUILD.md). The motor plugs into A. The infrared sensor uses port 4 if connected. The program uses only the medium motor. The coloured paths show where to lay the two black cables before fitting the beams. The EV3 lifts off on its own once the cables are unplugged at the brick.

## Rebuild the drawings

[model.ldr](model.ldr) holds the final placements and [plan.json](plan.json) the assembly sequence, views, cable poses and captions. Each cable has two plug placements. A partially inserted axle is shown at the depth reached in that step. Steps 90–93 show how to change the batteries.

Run from the repository root with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Open3D 0.19.0, Pillow 13, PyYAML, DejaVu Sans Bold and Node.js 24.22.3. The LDraw 2026-11 parts archive has SHA-256 c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb.

```sh
m=cad/lessons/geometry/models
d="$m/im-possible-too"
out=build/walker/draw/im-possible-too
python tools/prepare_drawings.py
python cad/step_plan.py "$d"
python "$m/buildsteps.py" im-possible-too --draw build/lib --output "$out"
python "$d/draw_options.py" build/lib "$out"
python "$m/buildsteps.py" im-possible-too --draw build/lib --output "$out" --visibility
python "$m/buildsteps.py" im-possible-too --check
python "$d/check_build.py"
python tools/routine-check/battery.py "$d/model.ldr"
```

Add `--only 31,83-93,cover` to the drawing command for a partial run. The reader uses the numbered pictures from `steps` in `studio/guides/lessons/cad-tracked`, the cover in `cad-covers` and the contents of `public.yml` under `im-possible-too` in `ev3lessons.yml`. Run the generator without options to refresh BUILD.md and public.yml.
