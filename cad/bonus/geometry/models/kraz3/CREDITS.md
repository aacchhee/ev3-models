# KRAZ3

[Original KRAZ3 design, building and programming instructions](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_KRAZ3.pdf) © 2013 Marc-André Bazergui, made for The LEGO Group. Building instructions by Philippe “Philo” Hurbain. The design and original booklet retain their original rights.

Redrawn by Brick Studio. Guide redesign and drawings by Andrey Chesnokov. Our original artwork is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [LDraw.org parts](PARTS.md) are licensed under CC BY 2.0 and 4.0.

## How to use the drawings

The guide splits and reorders the booklet's boxes. It leaves out stickers, angles the small red wing teeth for clearance and aligns the hollow red pins with the blades. The neck closes before its two cross axles go in. The rear brace slides below the wings before it moves down. Details sometimes omit parts and cables to show an otherwise hidden connection.

The remote and stand form a separate assembly. Each continuous belt appears as 36 short sections in the model. The original mounts fit both battery options. Charge below ports 1–4. The last section shows how to change AA cells by taking out the EV3 with both wings still attached.

The two large motor cables loop clear of the head linkage. Run the touch cable outside the arm, a change from page 106. Page 118 does not give a length for port 3. Use the fourth 25 cm cable. As on page 119, lead it round the outside of motor B and under the EV3, clear of the track and the charging socket. The plug does not fit between the medium motor and a large motor once the sensor is in place.

## Regeneration

Edit the identified placements in `model.ldr` and the named actions and views in `plan.json`. The stable numeric suffixes on the original step IDs refer to the first edition. Use the array order for display numbers. The source booklet pages appear in `pages.csv`. Use Python 3.12, NumPy 2.3.5, Open3D CPU 0.19.0, Pillow 13.0.0 and Node 24. Use the checked LDraw 2026-11 archive. From the project root run

```sh
d=cad/bonus/geometry/models/kraz3
python ldraw/check.py "$d"
python cad/step_plan.py "$d"
mkdir -p build/lib
cp ldraw/used-parts.zip build/lib/ldraw-library.zip
python "$d/generate.py" --render build/lib --draft build/examples 17 17a
python "$d/generate.py" --render build/lib
python "$d/generate.py" --render build/lib --check
python "$d/import_guide.py"
```

The family tools draw the model in this directory and the individual plates in `steps/`. The local renderer also marks the centre hole of gear 3648b. The importer writes the guide for the reader in `robots/kraz3/guide/`.
