# Short Reach

Our own design, checked in CAD, not built yet. The idea of a lift that keeps a cup upright comes from [FLLCasts material 976](https://www.fllcasts.com/materials/976-cup-up-and-away-lego-mindstorms-cup-lifting-robot). Our frame, arms and cup are different. One large motor on port A turns the upper pair of arms.

## Fit checks

1. **Arms.** All four arms are 220 LDraw units (88 mm) long between their pivots, and both pivot pairs have the same offset. The cup keeps its angle over the whole travel.
2. **Travel.** The arm tips reach the table at 10° below level. The upper and lower arms touch at about 42° above level. That is 52° of travel and 74 mm of lift. The program limit is 45° from the table.
3. **Order.** The outer arms go on last. The smooth pins have a collar in the middle, so they cannot be pushed through an arm.
4. **Feet.** Two beams under the EV3 bring it to the height of the motor. The long front beam reaches under the arms. The beams go onto the bare EV3, which then slides sideways onto its two pins. The way was checked every 4 mm and touches nothing.
5. **Battery.** The plain cover and the rechargeable battery both fit between the feet. The cover overlaps the white foot by about 1 mm on its way out, so the grey foot comes off first.
6. **Load.** The cup is open at the side, not at the top. Its window is 24 mm wide and 24 mm high, and the load lies on the lower beam and the lower edges of the frames.
7. **Balance.** Calculated with estimated masses: the empty lift tips at 1.6 g to the front, with 100 g in the cup at 0.5 g. The guide allows 50 g.
8. **Lead.** The motor socket and port A both face the rear, 88 mm apart. A 25 cm lead reaches.

Motor heat, play in the pins and wear are not tested. The CAD leaves out the lead and the battery.

## Rebuild

From the parent folder, with the [pinned LDraw ZIP](../../../prepare.py) in SCRATCH, Python with NumPy, and Node:

```sh
python -B fll-976/assemble.py SCRATCH
python -B fll-976/fit.py
python -B ../check.py SCRATCH/ldraw-library.zip fll-976/model.ldr
python -B check_fieldguide.py --replay SCRATCH fll-976
quarto render fll-976/guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
