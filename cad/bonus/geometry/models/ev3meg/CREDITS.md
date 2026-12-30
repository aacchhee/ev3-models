# EV3MEG

[Original EV3MEG design, building and programming instructions](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_EV3MEG.pdf) © 2013 Martyn Boogaarts, made for The LEGO Group. The design and original booklet retain their original rights.

Redrawn by Brick Studio. Guide redesign and drawings by Andrey Chesnokov. Our original artwork is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [LDraw.org parts](PARTS.md) are licensed under CC BY 2.0 and 4.0.

## How to use the drawings

The medium motor is shown wired on page 84. The booklet labels the drive motors B and C but gives no visible letter for the medium motor. This guide uses A and leaves D free. Route the sensor leads clear of the EV3 while seating it, then connect them from below. The original EV3 mounting holes are unchanged.

We regrouped steps, changed the order of the gearbox, panel and arm connections, left out stickers and added battery changes. The motor, drive and grip design remains as in the booklet. Rock the large gear only through the short free travel. Stop at the first resistance.

## Regeneration

Edit the identified placements in `model.ldr` and the named actions and views in `plan.json`. The stable numeric suffixes on the original step IDs refer to the first edition. Use the array order for display numbers. The source booklet pages appear in `pages.csv`. Use Python 3.12, NumPy 2.3.5, Open3D CPU 0.19.0, Pillow 13.0.0 and Node 24. Use the checked LDraw 2026-11 archive. From the project root run

```sh
d=cad/bonus/geometry/models/ev3meg
python ldraw/check.py "$d"
python cad/step_plan.py "$d"
mkdir -p build/lib
cp ldraw/used-parts.zip build/lib/ldraw-library.zip
python "$d/generate.py" --render build/lib --draft build/examples 6 6a
python "$d/generate.py" --render build/lib
python "$d/generate.py" --render build/lib --check
python "$d/import_guide.py"
```

The family tools draw the model in this directory and the individual plates in `steps/`. The local renderer also marks the centre hole of gear 3648b. The importer writes the guide for the reader in `robots/ev3meg/guide/`.
