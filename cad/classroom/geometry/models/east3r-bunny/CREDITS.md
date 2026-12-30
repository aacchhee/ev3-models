# East3r Bunny · Sources and rebuilding

[Ahmad Sahar / Tomafuwi Productions](https://ev3lessons.com/RobotDesigns/instructions/EAST3RBUNNY.pdf) · © 2020 EV3Lessons.com · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

Redrawn by Brick Studio. The adaptation keeps the same licence. Parts from [LDraw.org](https://www.ldraw.org/) under CC BY 2.0 and 4.0. See [individual authors and terms](../../../../../ldraw/AUTHORS.md).

The cover of the photo guide calls this rabbit CA3RBANNOG. The EV3 sits one hole higher on two five-hole beams (32316). Four long pins (6558) replace the short pins. The head uses a 12-tooth bevel with a 20-tooth bevel. On pages 2–6 we fitted a grey 3L axle and timed the two gears with the head at 63° to the frame. Two black 5L side bearings with L supports and short black links and red 2L axles replace the fork, its two axle pins and both red bushes. That adds thirteen pieces from 31313. We seat the small bevel about 0.3 mm closer to the motor to clear the teeth. Set the spacing by hand and turn the gears before applying power. We left out the rigid stays so it can nod. The ear supports on pages 28–38 are our adaptation. The ball links brace the ears so they move with the head. On pages 54–66 we fitted the long rails before pushing in the tan axles. We turned both leg hubs 20° from the original drawing to leave room for the return stroke. On pages 91–98 a red 2L axle joins the end cross holes of the two leg beams. We use a blue axle pin in the second hole of the black beam (32009) instead. Feed the medium motor cable between the rails before you fit the EV3.

## Rebuild from the repository root

Edit placements in [model.ldr](model.ldr) and the sequence, source pages, languages, cameras, cables and cutaways in [plan.json](plan.json). The final section shows how to reach the six AA cells. The reader uses [numbered WebP drawings and model.json](../../../../../robots/east3r-bunny/guide). The drawing code uses the Wytch3 views and the preserved LDraw library.

Tested with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0 and Open3D 0.20.0. The optional C++17 library speeds up full runs. Omit the compiler command and the raster option to use Python alone.

```sh
d=cad/classroom/geometry/models/east3r-bunny
mkdir -p build
g++ -O3 -std=c++17 -shared -fPIC "$d/quick.cpp" -o build/east3r-bunny.so
python "$d/buildbook.py" --images --raster build/east3r-bunny.so
python "$d/buildbook.py" --only 1-3 --raster build/east3r-bunny.so
python "$d/buildbook.py" --check
python cad/step_plan.py "$d"
```

Use the script without arguments to update only the reader data. A selected run writes only the requested pictures.
