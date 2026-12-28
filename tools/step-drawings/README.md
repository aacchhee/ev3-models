# Step drawings by script

Made for the older guides, 2026-12-26, updated 2026-12-27. Goes over `studio/guides/cad/` of the CAD tree. Style: "pale and full colour" from `building-guide-rules.md`.

- `geometry/models/buildsteps.py MODEL --draw LIB [--views] [--only 3,7-9]`: from `author.ldr` and `plan.json` it writes the staged LDraw file, the texts, the parts boxes and all drawings. It stops when a part is missing, used twice, or a step has more than three lines. It prints new parts that can't be seen.
- `geometry/moves.py`: pulls new parts back along their pins and axles from the free side and aims the green arrows.
- `geometry/views.py` with `views.cjs`: tries about twenty cameras per step. Picks the one where new parts, arrows and seats show best and the robot turns little.
- `geometry/holetext.py LDRAW_ZIP MODEL...`: compares "holes 3 and 5" in the English texts with the joints that the step closes. Under a second per guide. Useful before every read-through.
- `renderer.cjs`: the shared renderer plus three options: `outline:'all'`, `over:false`, and no file (returns areas only).
- `planner/planlib.py`: writes the first `plan.json` of a guide from short lines and reuses old sentences by number in all four languages.
- **`plan.json` is the source.** The short scripts that wrote the first plans are gone, because later repairs went straight into `plan.json`. Edit that file. A script made with `planlib.py` would undo the repairs of a finished guide, so use it for new plans only.
- `checks/precheck.py YML MODELS MODEL...`: routine checks before somebody reads the guide, in about a second. Parts box of every step against the 3D model, more than 3 lines or 32 words, different numbers of lines or digits in the four languages, more than 12 new parts.
- `checks/bringin.py MODEL...`: copies texts and drawings into the site. Drawings become 256-colour PNGs, half the size with no visible difference, and keep their credit notes (the site refuses pictures without them).
- Six guides were made this way.

## Assembly checks
- **Collars.** `connections.py` knows the collar of pins and stop axles. `planner/ways.sh` (`buildsteps.py MODEL --check`) lists every part that can't come in along the drawn way, in half a minute for six guides. It found most wrong pin ends.
- **Parts that come off and go back** (options, changing batteries): `off`, `back`, `again`, `unplug` in the plan. Arrows then point away from the robot and the site says "Take off the pieces shown in full colour".
- **Wheels the right way round:** `turned` puts a small wheel with a green tick and one with a red cross beside the drawing.
- **The way of a cable:** a step with only `arrows` draws the robot pale. Leave out the brick (`away`) when the cables run under it.
- **Finished robot before the end:** `finished` names the step where the author's picture belongs, battery steps come after it.
- **Texts after a check:** in `planlib.py` the numbers are those of the checked version until `p.next()`. `re`, `before`, `sub`, `cut` change single lines. `show.py MODEL n` prints a step of today's plan, `brief.py MODEL 3-7` prints it in short.
- `checks/guidetext.cjs` writes a whole guide as text, `checks/shot.cjs` takes pictures of the real page, `checks/csheet.py` lays drawings out on one sheet.

## Rings and checked view
- `buildsteps.py MODEL --draw LIB --look`: checks every hole and new part of every step (`geometry/sight.py`, needs open3d) and writes `sights.json`. About 10 seconds per guide. `--draw` then draws the rings, zooms in where a ring would be too small and adds a second view in a green frame where a hole is hidden.
- `"alone": true` in a step keeps its view and skips the check.
- `planner/redo.sh MODEL 6 300` does all of it from `plan.json`: views, check, drawing of what changed, contact sheet. `auto.sh`, `draw.sh`, `redo.sh` and `view.sh` are for plans without `"format": "lessons"`. The others are drawn with `buildsteps.py MODEL --output FOLDER`.
