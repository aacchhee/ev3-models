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

## Selected steps

Render a few views from the same recipe used by a full build. Use a fresh output folder for each review.

```sh
python cad/variants/generate.py simple-sugo-standard --only 5,7,27-29,36 --output build/review
python cad/variants/generate.py frame-clock-home --only 1,3 --output build/review
```

The selector accepts one-based step numbers and inclusive ranges. It checks the saved CAD and tray counts first. It writes only the requested numbered WebP files below `build/review/<id>/`. It leaves the cover, saved geometry, captions and other steps untouched. For Simple SuGO Standard the source is `simple-sugo-standard/` with `design.py`, `steps.py`, `pictures.py`, `draw.py` and `sight.py`. For other variants use `sets/` and each model’s `cameras.json`. The reader step data lives under `robots/<id>/guide/model.json`.

Review the visibility output, including any hidden attachment or fixed view, and compare every changed image with the reader at phone and desktop widths. Include the inset views. Only copy reviewed assets to the guide folder. Keep any unresolved finding open in the work record. Use a full rebuild when a change affects every step.

In Simple SuGO Standard step 36 the long beam hides the socket of the medium motor in the main view. Keep the green circle on the beam, the cross and circle on the black two-hole liftarm, and one side cutaway with the axle fully seated in the red hub. The visibility report covers the main view, so inspect the cutaway separately. The CAD check verifies both the axle path and the support pin four studs from the long beam. Rebuild with `python cad/variants/generate.py simple-sugo-standard --only 36 --output build/review`.

## Credits

Compact Maze Rover, Frame Clock, Twin-track Sled and Upright Rover are Brick Studio designs inspired by Fllcasts. Simple SuGO is adapted from [Phil Malone and GEARS](https://ev3lessons.com/RobotDesigns/instructions/EV3SuGo.pdf), © 2020 EV3Lessons.com. Redrawn by Brick Studio for core set parts under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The drawings use [LDraw.org parts](../../ldraw/AUTHORS.md) under CC BY 2.0 and 4.0.
