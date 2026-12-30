# MR. B3AM

Design by Kenneth R. Madsen

https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_MR%20B3AM.pdf

Redrawn by Brick Studio. Parts from LDraw.org under CC BY 2.0 and 4.0. See the ldraw directory for individual authors and licences.

MR-B3AM design, building and programming instructions ©2013 Kenneth R. Madsen, made for The LEGO Group.
The yellow half bush in the preview on page 53 fills the gap below the large tan gear, although it is missing in the parts box on page 55. Fit the side panels to the loose EV3 before mounting it to clear the tray. Keep the tray tipped slightly while inserting the guide in two stages. The battery change sequence, cable paths and gear checks are additions by Brick Studio. Drawing licence and attribution are in [DRAWINGS.md](../../../../../DRAWINGS.md).

## Rebuild from the repository root

Edit [model.ldr](model.ldr) and [plan.json](plan.json), including placements, four languages, exploded views, cutaways, cable routes and battery steps. Use Python 3.12, NumPy, SciPy, Pillow, Open3D and Node 24 with the verified LDraw 2026-11 archive. Run in a scratch checkout.

```sh
python tools/prepare_drawings.py
models=cad/bonus/geometry/models
python "$models/bonus.py" mr-b3am 75 76 76a --render build/lib --draft "$PWD/build/mr-b3am"
python "$models/mr-b3am/generate.py" --render build/lib
python "$models/mr-b3am/generate.py" --render build/lib --check
python tools/import_lego.py "$models" . build/parts/out mr-b3am
python cad/bonus/geometry/models/mr-b3am/add_credit.py
```

The complete run writes the model, reader data, assembly captions, parts credits, BUILD.md, numbered PNGs under steps and three finished views beside this file. The importer writes the reader in robots/mr-b3am/guide.
