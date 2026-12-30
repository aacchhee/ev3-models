# SPIK3R

[Original design and instructions by LEGO](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_SPIK3R.pdf), Home Set 31313. [LDraw assembly by Philippe Hurbain (Philo)](https://library.ldraw.org/omr/sets/1018), adapted under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). Redrawn by Brick Studio with [LDraw parts](../../../../../ldraw/AUTHORS.md) under CC BY 2.0 and 4.0. Guide redesign and drawings by Andrey Chesnokov. [Original drawings under CC BY-SA 4.0](../../../../../DRAWINGS.md).

Starting from the [earlier static assembly](../../../../rovers/geometry/models/spik3r), the guide separates the units and insertions, changes the short steering links to the 32005 mould in this set and shows the cable routes. The front red pins go into the lowest pair of holes on the sides of the EV3, one hole below the position on page 62. The tail pivots stay in place. This raises the front of the EV3 by 5.55° to leave space for the charging plug. No extra parts. Stickers are optional and omitted.

The body and hub in placements 4 and 5 form one large motor. Never take it apart. The beacon bug is a separate model. Store all three balls separately. Keep the launcher empty during assembly and operation. Never aim it at a person or animal.

Use the 35 cm lead for port A, in place of the shorter lead on page 34. The extra length lets all four leads stay plugged in while the EV3 is lifted for an AA change. Ports B, D and 4 use 25 cm leads. Cable colours in the drawings identify the runs. A close-up may leave out surrounding parts and leads. Port 1 stays free. A hand-held touch sensor there is optional and separate from the LEGO build. [remote.py](../../../../../robots/spik3r/remote.py) does not use it. The `scorpion` lesson in [examples/robots.py](../../../../../examples/robots.py) reads it to close the claws.

## Regenerating the drawings

Use Python with the drawing dependencies in the [CAD instructions](../../../../README.md), Node.js and the pinned library produced by `python tools/prepare_drawings.py`. From the repository root run

```sh
python cad/step_plan.py cad/bonus/geometry/models/spik3r
python cad/bonus/geometry/models/spik3r/guide.py --render build/lib
python cad/bonus/geometry/models/spik3r/guide.py --check
python tools/import_lego.py cad/bonus/geometry/models . build/parts/out spik3r
```

Edit `plan.json` and `model.ldr` together. Each identifier belongs to a placement even when it is assembled off the robot. The `parked` offsets apply from the first named step up to, but excluding, the second. Each `views` entry adds another picture of a joint. Each cable in `leads` has routes beginning at the named steps. The battery sequence uses the translation in `lift`. Use `--only seat-axles` to render one joint. The four long links use the poses in `swings` with one socket engaged. The steps listed in `tailIndex` and the cover show the empty tail at its operating mark. The white tip comes off for inspection in `removeForCheck`. The first picture of step 402 shows only the EV3 unit already lifted out by a helper. Limit this lift to 38 mm to protect the screen.

The reader also supplies `imageCopyright` for the WebP copies. To compare new pictures without replacing the working guide, use an empty scratch destination in place of `.` with a copy of `studio/guides/own/parts` in it.

The source drawings go into `steps/` beside this file. The cover is `spik3r-reference.png`. Software used for this edition includes Python 3.12.14, Node.js 24.22.3, Open3D 0.20.0 (0.19.0 CPU for the revised plates), NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0.
