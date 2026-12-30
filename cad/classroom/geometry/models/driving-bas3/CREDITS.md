# Driving Bas3 · Sources and rebuilding

[Ahmad Sahar / Tomafuwi Productions](https://ev3lessons.com/RobotDesigns/instructions/DrivingBas3.pdf) · © 2020 EV3Lessons.com · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

Redrawn by Brick Studio. The adaptation keeps the same licence. Parts from [LDraw.org](https://www.ldraw.org/) under CC BY 2.0 and 4.0. See [individual authors and terms](../../../../../ldraw/AUTHORS.md).

The two cross axles meet the centre axle in two red sleeves on page 47. Stop each at the internal divider. The four red pins on page 48 sit with the bushes outside the motor lugs. The two 12-tooth double bevel gears (32270) replace the knob wheels shown on pages 93 and 111. Mesh them with the fork tilted, one half tooth out of phase. Turn the fork gently and allow a little play. Fit the medium motor plug before sliding the lift through the frame. Slide each drive wheel over the outer beam until its hub almost touches it. About one hole of axle then sticks out past the tyre, as on pages 73–83, and the white tip fits on fully. The lift uses both pairs of red pins as on pages 130–131. Fit the two drive leads last and keep both loops close to the EV3, behind the moving fork.

## Rebuild from the repository root

Edit placements in [model.ldr](model.ldr) and the sequence, source pages, languages, cameras, cables and cutaways in [plan.json](plan.json). The final section shows how to reach the six AA cells. The reader uses [numbered WebP drawings and model.json](../../../../../robots/driving-bas3/guide). The drawing code uses the Wytch3 views and the preserved LDraw library.

Tested with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0 and Open3D 0.20.0. The optional C++17 library speeds up full runs. Omit the compiler command and the raster option to use Python alone.

```sh
d=cad/classroom/geometry/models/driving-bas3
mkdir -p build
g++ -O3 -std=c++17 -shared -fPIC "$d/quick.cpp" -o build/driving-bas3.so
python "$d/buildbook.py" --images --raster build/driving-bas3.so
python "$d/buildbook.py" --only 1-3 --raster build/driving-bas3.so
python "$d/buildbook.py" --check
python cad/step_plan.py "$d"
```

Use the script without arguments to update only the reader data. A selected run writes only the requested pictures.
