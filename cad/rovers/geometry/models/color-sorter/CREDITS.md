# Color Sorter

Original design by LEGO Education. [LEGO Education EV3 Core Set 45544, Color Sorter, 115 pages](https://assets.education.lego.com/v3/assets/blt293eea581807678a/bltc07cd1e69ab4c867/5f8801f31e95ad78fa1e8bac/ev3-model-core-set-color-sorter.pdf?locale=en-us). The original manual and its illustrations belong to the LEGO Group.

Redrawn by Brick Studio, with parts from [LDraw.org](https://www.ldraw.org/) under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [individual authors and licences](../../../../../ldraw/AUTHORS.md).

The independent drawings and captions are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The build order, cable paths, manual switch check, cup positions and single-sample procedure are Brick Studio’s interpretation. Source links give the first relevant page in the original PDF. LEGO shows the eight samples on a flat surface and illustrates scanning and loading on its final page. Cup spacing and encoder angles are trial settings for this guide.

## Rebuild

The [step plan standard](../../../../../STEP-PLANS.md) describes the editable assembly format. This recipe was tested with CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Open3D CPU 0.19.0, Pillow 13.0.0, GNU C++ 14.2.0 with C++17 support and DejaVu Sans. Install the fonts and compiler first. From a POSIX shell at the repository root with an active Python environment, run the following commands. The SHA-256 digest of `ldraw/used-parts.zip` is `c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb`.

```sh
D=cad/rovers/geometry/models/color-sorter
python -m pip install numpy==2.3.5 scipy==1.17.0 open3d-cpu==0.19.0 pillow==13.0.0
python tools/prepare_drawings.py
python cad/step_plan.py "$D"
python "$D/illustrate.py" --only motor-mount,67
python "$D/illustrate.py" --images
python "$D/verify.py"
python "$D/verify.py" --full
```

The illustrator writes to `build/color-sorter/`. After inspecting a complete render copy `BUILD.md` into the model folder and `model.json` plus the WebP images into `robots/color-sorter/guide/`. Then run both checks against the saved guide. To inspect the geometry after a named step run `python cad/step_plan.py "$D" --step gate-close --output build/gate.ldr`. All placement numbers in the model and exceptions are stable IDs. The checker maps them to the order of insertion for the routine report.

The original 29-stage drawing helper `guide.py` is still imported by Puppy. Color Sorter uses `illustrate.py` and the shared parts box and socket marker code. In the parts file, `95646c01` combines the programmable brick and rechargeable pack. The view at step 17 separates those two pieces for installation.

## What the checks cover

The quick check compares the plan with the saved captions, pages, trays and parts. It checks pin collars against the approach side, the rocker holes in all four languages, the named exceptions and the double-pin connector arrows. For buried sockets, see the matching sections in steps 130, 140 and 175. The outer holes are also shown before alignment at step 139.

The full check replays moves in their loose assemblies. It treats the eight samples as separate builds, checks the slide as a captive ten-piece group and distinguishes the unconnected cover picture from the numbered views. The rocker rises from below. The chute pivots through 30° on the lower peg. The black panels approach from the sides before sliding 14 mm along their pins.

For the belt, feed the 25-link strip from the end away from the motor. Keep it above the two foot ties and raise it into mesh. The sweep checks a tread along the entire straight path, the approach to the teeth, one pitch of the straight run and five pitches around the switch wheel at 3° intervals. Neighbouring clip lips need to flex at the final snap. The rigid mesh check distinguishes contacts within 12 LDraw units of those fitted hinge axes from obstructions by other parts.

The input 1 drawing assumes a straight exposed plug length of 5.2 mm and a 4.8 mm bend radius. Check the actual latch, plug and bend beside the white frame before pressing down on the EV3. Stop if the wire is pinched. The feeder cable keeps a 350 mm centreline and straight plug ends as the upper loop opens and closes. Check the real cable stiffness, slack and balance at both ends of the stroke. No programme runs during the manual trials. Before a powered lesson verify direction, switch click, braking distance, free gate return and discharge with a supervisor.
