# Four-wheel Sumo

[Design and licence](CREDITS.md). The original NXT motors drive all four
wheels. The middle holes of the EV3 side mounts let the battery clear the
motor cases. To change it, disconnect the four cables at the EV3, remove
the two front pins and two rear axles and lift out the brick.

## Drawing the guide

Run from the repository root with Python 3.12, NumPy, Open3D, Pillow,
Node and the verified LDraw archive.

```sh
d=cad/lessons/geometry/models
python tools/prepare_drawings.py
python "$d/buildsteps.py" four-wheel-sumo
python "$d/lead_views.py" four-wheel-sumo --check
python "$d/lead_views.py" four-wheel-sumo
python "$d/four-wheel-sumo/check_leads.py"
python tools/routine-check/battery.py "$d/four-wheel-sumo/model.ldr"
```

The plan refers to type-1 rows of author.ldr, counted from 1. It includes
the EV3 replacements, changes to wheel spacing, captions, cutaways and
cable paths. Camera choices also use views.json and sights.json.
Use `--only 55 56 60 61 cover` on the drawing command to select views.
Copy step PNGs from build/four-wheel-sumo into studio/guides/lessons/cad-tracked
and cover.png into cad-covers as four-wheel-sumo.png. Copy public.yml into
the four-wheel-sumo entry in ev3lessons.yml and change steps/ in the picture
links of BUILD.md to ../../../../../studio/guides/lessons/cad-tracked/.

Two 35 cm cables connect the motors to B and C. The colour sensor uses
a 25 cm cable to 3 and the ultrasonic sensor a 25 cm cable to 4.
The colours distinguish black cables. Measurements are based on geometry.
