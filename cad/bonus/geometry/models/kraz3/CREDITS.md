# KRAZ3

Design by Marc-André Bazergui

https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_KRAZ3.pdf

Redrawn by Brick Studio. Parts from LDraw.org under CC BY 2.0 and 4.0. See the ldraw directory for individual authors and licences.

## How to use the drawings

The guide follows the 2013 booklet. The multipart boxes are split into smaller steps. The remote and its holder are a separate assembly. The two continuous rubber tracks are represented by 36 short sections each. The drawings leave out the stickers.

The brick stays in its original mounting holes with either battery. Steps 145–150 show how to remove the brick with the two wings still attached to reach the AA lid. The charging socket opens downwards below ports 1–4.

The cable paths in these drawings are examples. Step 117 leaves a loop outside the left arm so the touch lead can follow the hand throughout its stroke. This changes the path shown on page 106. The length on page 118 is unmarked. The colour sensor takes the fourth 25 cm lead. In step 132 this lead runs past the motor on the right as you face the display. Keep it off the track and clear of the charging socket. Leave room for the head and hand to move.

## Files

From the project root, regenerate the LDraw model, printed guide, reader data and pictures with
`python cad/bonus/geometry/models/kraz3/generate.py --render build/lib`. This runs the family renderer with a centre hole added to the socket list for gear 3648b. The folder must contain the pinned `ldraw-library.zip`.
Check the generated guide with `python cad/bonus/geometry/models/bonus.py kraz3 --check`.
