# NXTBot drawing recipe

This adaptation of Tim’s model for Team Cassapeia uses the EV3 brick, two EV3
touch sensors and the EV3 colour sensor. The motor cases and orange hubs are
the two halves of each NXT motor in LDraw. See [CREDITS.md](CREDITS.md).

The references in [plan.json](plan.json) count the type-1 rows of
[author.ldr](author.ldr) starting at 1. The plan supplies the EV3 placements,
the assembly order, the four sets of captions and the cable routes. Distances
in the placements are in LDraw units, 20 per hole. The robot faces positive
X. Its left is positive Z.

## Cables

The real cables are black. The drawings distinguish them with colours.
All five come from set 45544. Each cable has a path with a free plug
(`loose`) and a path with both plugs in place. The first socket stays
connected when the EV3 brick comes out at step 72.

| Device | Port | Colour | Length | Steps |
| --- | --- | --- | --- | --- |
| Left motor | B | blue | 35 cm | 37, 46 |
| Right motor | C | orange | 35 cm | 37, 46 |
| Front touch | 1 | pink | 25 cm | 34, 47 |
| Rear touch | 2 | green | 25 cm | 19, 47 |
| Colour | 3 | purple | 25 cm | 27, 47 |

The rechargeable battery fits between the motors and can charge in the robot.
The AA lid also fits. Steps 66–74 free the brick to take either one off.
The side arms move one hole out, two holes forwards and then upwards.
Step 66 also draws the grey 3-hole axle that pushes out the wheel axles. It
stands under `tools` in the plan, because it is no part of the robot.

## Rebuild

Run from the repository root. The drawings used Python 3.12.14, NumPy
2.3.5 and Node 24.22.3.

```sh
d=cad/lessons/geometry/models/nxtbot
python tools/prepare_drawings.py
python "$d/../buildsteps.py" nxtbot --draw build/lib --check
sed -i 's|](steps/|](../../../../../studio/guides/lessons/cad-tracked/|g' "$d/BUILD.md"
python "$d/../lead_views.py" nxtbot
python "$d/../lead_views.py" nxtbot --check
python "$d/nxtbot_check.py"
python tools/routine-check/battery.py "$d/model.ldr"
```

Use `--only 46 47 cover` on the drawing command to select pictures.
Copy the step pictures from `build/nxtbot` to
`studio/guides/lessons/cad-tracked` and its `cover.png` to
`studio/guides/lessons/cad-covers/nxtbot.png`. Update the NXTBot chapters
in `studio/guides/lessons/ev3lessons.yml` from `public.yml`.

The visibility test includes both faces of a through hole. The wheel in step
5 has a separate section showing the axle inside. The frame covers the far
side of the arm holes at step 69 until the arms lift out in step 70.
In step 66 the axles have moved out by two holes, and their inner ends are still
in the wheels.
The cable check samples the plug approaches, latch space, charging path,
turning parts and the movements needed to remove the brick.
