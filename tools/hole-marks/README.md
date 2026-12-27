# Hole marks and hole check (2026-12-27)

Keep camera, pull and inset settings in the [editable step plan](../../STEP-PLANS.md).

The user could not tell from the arrows which hole a pin goes into (Simple SuGO steps 9, 13, 14) and found holes hidden in step 18.

- **Hole shape.** Use a green circle for round holes and a green cross for axle sockets. [The shared helper](../socket_marks.py) reads the receiving hole’s LDraw geometry, including rotated subparts. Mark all visible holes used, even on a two-hole part that uses both. For hidden depth, show the seated part in one [side cutaway](../../BUILDING-GUIDE-RULES.md#2-drawings). A top-down view with a green cross can clarify a choice of axle sockets. Validate any custom geometry manually.
- **Arrows** start behind the new part they belong to, not on top of it.
- **Check:** `sight.check(library, rows, moves, old, eye)` casts rays from the circle or cross at each hole mouth to the viewer. A hole counts as seen when one mouth is three quarters free, a new part when half of what it shows alone is free.
- **Connecting pins:** when a finished unit is mounted, or a part goes onto pins that are already there, the piece of each pin or axle that goes into a hole must be half free too (`tips`). `hidden` and `left` then hold holes; hidden pins come after the new parts in the second list of `hidden`.
- **Fix:** keeps the wished view if all is seen, else the nearest view where it is, else adds a second view. `left` lists holes seen in neither: check the cause. If only the depth is hidden, verify a cutaway against the assembled geometry. Otherwise change the view or split the step.
- **Close-up:** when a ring would be under about 56 px across in a 1500 px picture, zoom in on the new parts, rings and arrows, and put the whole robot small in a free corner.

`sight.py` needs numpy and open3d (pip) and `pull.py` with `connections.py` beside it. About 0.2 s per step.
`renderer.cjs` is the shared renderer of step-drawings (2026-12-27) plus the option `rings`; with rings, arrows hide behind new parts. Samples drawn with it: sample-step-13.png, sample-step-18.png. `draw-reference.py` is the whole drawing code of Simple SuGO (Python), with second view and corner picture in `auto`.

Run `python tools/hole-marks/check_shapes.py` from the repository root with NumPy to test both kinds of hole on a single liftarm and an axle passing through a round beam hole into a motor. The test reads the preserved LDraw archive.

## Length numbers in the parts box (rule 2.6)
`lengths.py`: `of(parts_folder, '32278')` gives `'15'`, or `None` where no number belongs (bent beams, frames, short beams, pins). `badge(draw, x, y, n, font)` draws the blue number in a white square with a black border on a PIL drawing, below the count.
Test: `python lengths.py path/to/ldraw/parts`. Use it only where the parts box is inside the picture. Where the website makes the box, the website shows the number.
