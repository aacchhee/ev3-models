# Set variants

Each folder contains a base assembly and a generated `model.ldr`. The set recipes in [sets](sets) build four variants from those assemblies. [Simple SuGO](simple-sugo-standard) has its own recipe and includes a separate second sensor option. The [guide files](../../robots) provide the translated instructions and counts for each parts tray.

| Model | Folder | Steps | Parts |
| --- | --- | ---: | ---: |
| Compact Maze Rover | [compact-maze-rover-home](compact-maze-rover-home) | 34 | 102 |
| Frame Clock | [frame-clock-home](frame-clock-home) | 22 | 64 |
| Simple SuGO | [simple-sugo-standard](simple-sugo-standard) | 38 | 138 |
| Twin-track Sled | [twin-track-sled-core](twin-track-sled-core) | 25 | 152 |
| Upright Rover | [upright-rover-core](upright-rover-core) | 32 | 100 |

Simple SuGO uses 111 parts through step 30. The six parts for the second colour sensor in steps 31–33 are in `second-sensor.ldr`, in the same coordinate system as the main model. The 21 parts for the optional flag follow the step break in `model.ldr`.

## Rebuild

Run the commands from the repository root. CAD generation needs Python 3.10 or newer and NumPy. The [preserved parts](../../ldraw) work offline. Pass any folder name from the table to the generator.

```sh
python cad/variants/generate.py upright-rover-core
python cad/variants/generate.py upright-rover-core --check
python ldraw/check.py cad/variants
```

The generator checks each set variant against the part counts in the guide. Simple SuGO is checked separately for the main assembly, sensor and flag. The default output is `build/variants/<folder>`. With `--check`, the generator compares the result with the saved CAD and leaves the originals intact.

## Drawings

For pictures on Linux, use Python 3.12 with DejaVu Sans regular and bold, NumPy, Pillow and Open3D. The commands below use the versions used for the original comparison.

```sh
python -m pip install numpy==2.3.5 Pillow==13.0.0 open3d-cpu==0.19.0
python cad/variants/generate.py frame-clock-home --cover
python cad/variants/generate.py simple-sugo-standard --images
```

`--cover` renders just the cover. `--images` draws the cover and every guide step. Use `--output DIRECTORY` to choose a different parent folder. The renderer works on the CPU and can take several minutes per model.

## Credits

Compact Maze Rover, Frame Clock, Twin-track Sled and Upright Rover are Brick Studio designs inspired by Fllcasts. Simple SuGO is adapted from [Phil Malone and GEARS](https://ev3lessons.com/RobotDesigns/instructions/EV3SuGo.pdf), © 2020 EV3Lessons.com. Redrawn by Brick Studio for core set parts under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The drawings use [LDraw.org parts](../../ldraw/AUTHORS.md) under CC BY 2.0 and 4.0.
