# CyberBot drawing recipe

The Seshans’ CyberBot uses an NXT brick. See [CREDITS.md](CREDITS.md) for the
design and drawing credits. The adaptation follows [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

The part references in the legacy [plan](plan.json) refer to the type-1 rows of
[author.ldr](author.ldr), followed by the additions in the plan. The front motor
build ends at step 59. Steps 60–69 fit the colour sensor instead. Both use the
same battery access. The drawings of steps 70–74 show the colour sensor build.
The NXT and the EV3 use different packs. With the EV3, omit pins 19 and 20 as
in step 31. Check cable slack on the robot. The drawings show the plugs only.

## Rebuild

Run from the repository root in a scratch checkout. The service drawings use
Python 3.12.14, NumPy 2.3.5, Open3D 0.19.0, Node.js 24.22.3 and the pinned
LDraw 2026-11 archive. The plan contains the captions, moves and main cameras.
See [views.json](views.json) and [sights.json](sights.json) for the saved views.

```sh
d=cad/lessons/geometry/models/cyberbot
python tools/prepare_drawings.py
python "$d/../buildsteps.py" cyberbot --draw build/lib --only 1-69
python "$d/cyberbot_service.py"
python "$d/cyberbot_service.py" --check
python ldraw/check.py "$d"
```

For just the service pages, omit the first command that uses `buildsteps.py`.
Run `python "$d/cyberbot_service.py" --only 71 73` for selected drawings.
[cyberbot_service.py](cyberbot_service.py) uses the shared lesson renderer with the moulded
corner pegs and separates the AA lid inside LDraw assembly 53788 for step 73.
Its pictures go to `build/cyberbot`. The earlier drawings go to `$d/steps`.
Compare the images before copying the reviewed ones to
`studio/guides/lessons/cad-tracked/cyberbot-step-NN.png`.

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
