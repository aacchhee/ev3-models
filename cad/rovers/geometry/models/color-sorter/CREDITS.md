# Color Sorter

Original design by LEGO Education. [LEGO Education EV3 Core Set 45544, Color Sorter, 115 pages](https://assets.education.lego.com/v3/assets/blt293eea581807678a/bltc07cd1e69ab4c867/5f8801f31e95ad78fa1e8bac/ev3-model-core-set-color-sorter.pdf?locale=en-us). The original manual and its illustrations belong to the LEGO Group.

Redrawn by Brick Studio, with parts from [LDraw.org](https://www.ldraw.org/) under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [individual authors and licences](../../../../../ldraw/AUTHORS.md).

The independent drawings and captions are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The build order, cable paths, manual switch check, cup positions and single-sample procedure are Brick Studio’s interpretation. Source links give the first relevant page in the original PDF. LEGO shows the eight samples on a flat surface and illustrates scanning and loading on its final page. Cup spacing and encoder angles are trial settings for this guide.

## Rebuild

From the repository root, use the Python dependencies specified in [the step plan standard](../../../../../STEP-PLANS.md), the pinned LDraw library, a C++17 compiler and DejaVu Sans. Run the following commands in a POSIX shell.

```sh
D=cad/rovers/geometry/models/color-sorter
python tools/prepare_drawings.py
python cad/step_plan.py "$D"
python "$D/illustrate.py" --only motor-mount,67
python "$D/illustrate.py" --images
python "$D/verify.py"
python "$D/verify.py" --full
```

The illustrator writes to `build/color-sorter/`. After inspecting a complete render copy `BUILD.md` into the model folder and `model.json` plus the WebP images into `robots/color-sorter/guide/`. Then run both checks against the saved guide. To inspect the geometry after a named step run `python cad/step_plan.py "$D" --step gate-close --output build/gate.ldr`. All placement numbers in the model and exceptions are stable IDs. The checker maps them to the order of insertion for the routine report.

The original 29-stage drawing helper `guide.py` is still imported by Puppy. Color Sorter uses `illustrate.py` and the shared parts box and socket marker code. For the reader and drawings, `95646c01` is one unit comprising the brick and the rechargeable pack. The view at step 17 separates those two pieces for installation.
