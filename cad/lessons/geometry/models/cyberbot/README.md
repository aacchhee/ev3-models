# CyberBot drawing recipe

The Seshans’ CyberBot uses an NXT brick. Our guide builds it with an EV3 brick,
EV3 sensors and the three NXT motors. See [CREDITS.md](CREDITS.md) for the
design and drawing credits. The adaptation follows [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

The part references in the legacy [plan](plan.json) refer to the type-1 rows of
[author.ldr](author.ldr), followed by the additions in the plan. Each entry of
`fix` replaces one row of the author and says why. `without` lists the rows that
the EV3 build leaves out. The front motor build ends at step 59. Steps 60–69 fit
the colour sensor instead. Both use the same battery access. The drawings of
steps 70–74 show the colour sensor build.

## Cables

`leads` in the plan holds one entry for each cable: its length in cm, its colour
in the drawings, the two sockets and the points that it passes. `loose` is the
path while the end at the EV3 brick is still free, `out` the path with the
EV3 brick beside the motor. The real cables are black. All six are in set 45544.
Cable A goes up between the two bent beams of the front motor in every step.

| Port | Cable | Colour in the drawings | Step |
| --- | --- | --- | --- |
| A | 25 cm | olive | 44, 47 |
| B | 35 cm | blue | 35, 45 |
| C | 35 cm | orange | 35, 45 |
| 1 | 25 cm | pink | 28, 57 |
| 4 | 25 cm | green | 28, 57 |
| 3 | 50 cm | purple | 68 |

A step names its cables in colour with `routes`, the faded ones with
`fixedRoutes`, the letters with `tags` and the close-ups of open sockets with
`sockets`. The paths are calculated, not tried with real cables. Cables 1 and 4
pass the drive motors with 0.5 mm of space.

## Rebuild

Run from the repository root in a scratch checkout. The drawings use
Python 3.12.14, NumPy 2.3.5, Open3D 0.19.0, Node.js 24.22.3 and the pinned
LDraw 2026-11 archive. The plan contains the captions, moves and main cameras.
See [views.json](views.json) and [sights.json](sights.json) for the saved views.

```sh
d=cad/lessons/geometry/models/cyberbot
python tools/prepare_drawings.py
python "$d/cyberbot_views.py"
python "$d/cyberbot_views.py" --check
python "$d/cyberbot_check.py"
python ldraw/check.py "$d"
```

[cyberbot_views.py](cyberbot_views.py) draws every step and the cover through the
shared lesson renderer. Add `--only 28 45 cover` for selected drawings. Its
pictures go to `build/cyberbot`. Its `--check` names each step where the camera
misses a hole or the tip of a pin. In steps 2, 10, 46, 49, 61, 66, 67 and 70 only
tips are turned away, in steps 55 and 58 the back of the rim. The marks of all
receiving holes can be seen. Any other step in the list needs a new view. [cyberbot_check.py](cyberbot_check.py) measures the length, the bends and
the space around every cable, the way of each plug and of the charging plug, and
the moves of the front motor and the EV3 brick. [cyberbot_leads.py](cyberbot_leads.py)
turns the plan into cables for both.

Compare the images before copying the reviewed ones to
`studio/guides/lessons/cad-tracked/cyberbot-step-NN.png` and `cover.png` to
`studio/guides/lessons/cad-covers/cyberbot.png`.

For captions only, run `python "$d/../buildsteps.py" cyberbot`.
The legacy generator also writes the staged models. Keep the option comment
at steps 60–69 and point the generated Markdown to the published pictures.

```sh
sed -i 's/option of steps 60 to 74/option of steps 60 to 69/' "$d/option.ldr"
sed -i 's|](steps/|](../../../../../studio/guides/lessons/cad-tracked/|g' "$d/BUILD.md"
git diff --exit-code -- "$d/model.ldr" "$d/option.ldr"
```

Use the chapters of `public.yml` for the CyberBot entry in
`studio/guides/lessons/ev3lessons.yml`. Keep the source credits and page count.
