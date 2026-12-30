# EV3D4

[Original EV3D4 design, building and programming instructions](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_EV3D4.pdf) © 2013 Vassilis Chryssanthakopoulos, made for The LEGO Group. Building instructions by Philippe “Philo” Hurbain. The design and original booklet retain their original rights.

Redrawn by Brick Studio. Guide redesign and drawings by Andrey Chesnokov. Our original artwork is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [LDraw.org parts](PARTS.md) are licensed under CC BY 2.0 and 4.0.

## How to use the drawings

Two black 7L beams bring the EV3 forward one stud (8 mm) to let the charger pass the centre foot. Omit the two blue axle pins at the bottom. Use six more black pins and the original upper mounts. This change uses only parts in set 31313. Fit the rechargeable pack first. Charge below ports 1–4 with the EV3 attached. The last section also shows how to take it off to change six AA cells.

The head uses the axle and pin seats on pages 102 to 104. Align the short axle with the motor hub and the pins with the frame. Following the apparent one-hole offset in the side view would miss these seats. The drawings show how the gears mesh, the shoulder of the vertical axle supports the head and the bent brackets clear the frame.

We split and reordered the booklet's boxes, chose cable lengths, routed the cables around the new mounts and added service steps. Some details omit nearby parts or cables to show a connection. The handheld remote forms a separate assembly.

## Regeneration

Edit the identified placements in `model.ldr` and the named actions and views in `plan.json`. The stable numeric suffixes on the original step IDs refer to the first edition. Use the array order for display numbers. The source booklet pages appear in `pages.csv`. Use Python 3.12, NumPy 2.3.5, Open3D CPU 0.19.0, Pillow 13.0.0 and Node 24. Use the checked LDraw 2026-11 archive. From the project root run

```sh
d=cad/bonus/geometry/models/ev3d4
python ldraw/check.py "$d"
python cad/step_plan.py "$d"
mkdir -p build/lib
cp ldraw/used-parts.zip build/lib/ldraw-library.zip
python "$d/generate.py" --render build/lib --draft build/examples 11 11a
python "$d/generate.py" --render build/lib
python "$d/generate.py" --render build/lib --check
python "$d/import_guide.py"
```

The family tools draw the model in this directory and the individual plates in `steps/`. The local renderer turns the medium motor output with the pinion. The importer writes the guide for the reader in `robots/ev3d4/guide/`.
