# SH3LL Game

Design by Ricardo Oliveira for LEGO MINDSTORMS EV3 Home Edition (31313).

[LEGO building instructions, EV3 GAME](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_EV3%20GAME.pdf)

Design, building and programming instructions ©2013 Ricardo Oliveira, made for The LEGO Group.

Redrawn by Brick Studio from the booklet and our earlier SH3LL Game model.
Parts from LDraw.org under CC BY 2.0 and 4.0. See the ldraw directory for
individual authors and licences.

## Building notes

The axle pauses flush with the fork so the black gear can drop in from above. Fit the claw upright with the jaws closed and let the gears turn as you lower it. The open position leaves clearance between the bent beam and the bush. These steps use the original parts.

The steps in `plan.json` point to the booklet pages. The red elbows from page
12 go on before the claw. The white panels from page 32 go on the supports
while they are still loose. Fit both supports to the EV3 on the table before
lowering them together onto the motors. These changes leave room to insert
the pins. The two turning bars are built separately.

We set the EV3 at about 23° from horizontal on the blue pivot pins in place
of the steeper angle of our earlier model. This keeps the charging socket
accessible above the beam. The pivot holes stay the same. With the power
off and all five plugs out of the EV3, lift the supports slightly as you
tip it up on the same pins. This gives the lower corner room to pass the
medium motor. Release the clips and remove the pack or the AA cover.

We chose the cable lengths and loops for this layout. Use 35 cm for A and
25 cm each for B, C, 1 and 4. Facing the screen, B turns the left bar beside
the touch sensor and C turns the right one beside the infrared sensor. The
example program uses the motors and EV3 buttons. You can use the two sensors
in your own programs.

## Regenerate from the repository root

```sh
python tools/prepare_drawings.py
python cad/bonus/geometry/models/sh3ll-game/generate.py --render build/lib
python cad/bonus/geometry/models/sh3ll-game/generate.py --check
```

The editable placements and step plan are in `model.ldr` and `plan.json`.
Run the commands with Python 3.12, Node.js 24, NumPy 2.3, SciPy 1.17,
Open3D CPU 0.19 and Pillow 13. Use the checked-in `ldraw/used-parts.zip`.
The full render writes the step pictures in `steps/` and the three
overall views, reader data and build notes in this folder. Add
`--draft build/sh3ll-game 36 36a` to the render command for selected
pictures. Add `--check` to a full render to compare all generated files.
To refresh the website guide and parts card, run

```sh
python tools/draw_parts.py 6575a-0
python tools/import_lego.py cad/bonus/geometry/models . build/parts/out sh3ll-game
python cad/bonus/geometry/models/sh3ll-game/add_credit.py
```

Brick Studio's original drawing work is available under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
The design and booklet retain their original rights.
