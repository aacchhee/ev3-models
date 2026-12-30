# Roost3r · Sources and rebuilding

[Ahmad Sahar / Tomafuwi Productions](https://ev3lessons.com/RobotDesigns/instructions/ROOST3R.pdf) · © 2020 EV3Lessons.com · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

Redrawn by Brick Studio. The adaptation keeps the same licence. Parts from [LDraw.org](https://www.ldraw.org/) under CC BY 2.0 and 4.0. See [individual authors and terms](../../../../../ldraw/AUTHORS.md).

The EV3, tail and wings stand one hole higher. Four black three-hole beams (32523) and six black pins (2780) leave the middle open for the charging plug. The shanks, neck and motor stay at their original heights. The toe pieces on pages 60 and 85 sit one hole lower. The grey blocks sit one hole higher in each leg to leave the holes for the red pins clear. The two black side beams on pages 104–114 use a 3L axle through the top cross holes and blue axle pins at the bottom. The round holes for the eyes take black pins. On page 146 we moved a blue pin three holes along the sloping beam. On pages 175 and 180 a red bush sits behind each blade mount to tilt it away from the wing. The black pin that joins each red connector to its long panel is left out there, so the guide uses six black pins per wing instead of seven. Fit the sensor before the cross axle on page 34 so that the plug on page 98 has room. We used the visible gear holes on pages 61 and 86 to time the legs half a turn apart. The hidden ends of the neck shaft on pages 129–131 and the angles of the tail links on pages 148–168 are reconstructed from their anchor holes.

## Rebuild from the repository root

Edit placements in [model.ldr](model.ldr) and the sequence, source pages, languages, cameras, cables and cutaways in [plan.json](plan.json). The final section shows how to reach the six AA cells. The reader uses [numbered WebP drawings and model.json](../../../../../robots/roost3r/guide). The drawing code uses the Wytch3 views and the preserved LDraw library.

Tested with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0 and Open3D 0.20.0. The optional C++17 library speeds up full runs. Omit the compiler command and the raster option to use Python alone.

```sh
d=cad/classroom/geometry/models/roost3r
mkdir -p build
g++ -O3 -std=c++17 -shared -fPIC "$d/quick.cpp" -o build/roost3r.so
python "$d/buildbook.py" --images --raster build/roost3r.so
python "$d/buildbook.py" --only 1-3 --raster build/roost3r.so
python "$d/buildbook.py" --check
python cad/step_plan.py "$d"
```

Use the script without arguments to update only the reader data. A selected run writes only the requested pictures.
