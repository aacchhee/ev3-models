# Sources and changes

Consulted 30 December 2026. Designer and publisher [EV3 Robots and More](https://ev3robotsandmore-en.jimdofree.com/ev3-projects/). The [project page](https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-coin-pusher/) links the [files](https://drive.google.com/drive/folders/1_v-OE-Mn0AycRAEXWYOCvPIGO1N-T0eG) and carries the site notice © 2014-2020 EV3 robots and more and [CC BY-NC-SA 4.0](http://creativecommons.org/licenses/by-nc-sa/4.0/). The PDF information below is recorded separately. No conflicting licence was found in the individual archives. They did not each restate the site licence. Preserve attribution, noncommercial use and share-alike for the adapted geometry, text and drawings. LDraw parts retain their [contributors’ licences](https://www.ldraw.org/legal-info/CAreadme.html).

[Channel](https://www.youtube.com/@ev3robotsandmore359) and [demonstration, 2017-12-22](https://www.youtube.com/watch?v=sIZcLsZOi9c). Video text and publication details were accessible through the search index. No motion or clearance is inferred from unseen frames. No reproducible fit or load test was found in accessible builder comments. [Chun Hei, Coin Dozer](http://chunheilego.weebly.com/coin-dozer.html) provides another moving-shelf example. Its coin data would not determine the opening here. Comparison only. No rights assumed for third-party images, text or footage.

## File record

PDF • © Copyright 2017, final page 124. LPub file modified 15 December 2020.

The LEGO project metadata carries 2016 in its copyright-year field. This field is not a licence or evidence for a design publication year. The CAD files have no independently verified publication year. The dates above distinguish the demonstration, manual and application metadata. Original programs were inspected as archives for behaviour and ports. No original binary, manual page, screenshot or photo is redistributed.

| Original file | Use | SHA-256 |
|---|---|---|
| [Compressed archive Coin Pusher.ev3](https://drive.google.com/open?id=1Yl8yTA5MBD3C_iN6pQyR82zL2qomyDrU) | Ports and sequence | 7bf40cf7526d72d5e50672bd10b8d1aa136aaf575eec7581a69278ab5a66ff89 |
| [Binary Coin Pusher.ldr](https://drive.google.com/open?id=11ci2OQfTDzvd1_lALcz-6TXT4RVQeGR8) | Flat placement reference | 375b23bb0676e0ad87c33265158b076fa07f9cf764454161e7837d23f17528c6 |
| [Binary Coin Pusher.mpd](https://drive.google.com/open?id=13Eyi8gdH6RRrKYKmmJ82rJcQLl63AKJf) | Subassembly reference | 31479fd5a224922600327302c144181ac9e83b8230612b2b4ae49c2ac626c321 |
| [Compressed archive Coin_Pusher.lxf](https://drive.google.com/open?id=1bIJNaH7x2q4uLOca5l2RORka9b5lBkDn) | Assembly and part reference | 5ecfcf06f266068fc58c9089c048d757652d6eaceb3b9ccb7b4845ddde6a4bfe |
| [PDF EV3_Coin_Pusher.pdf](https://drive.google.com/open?id=1aacmEmf1VcMy67peixjrsEN4uHK8JNGT) | Order and credit | a9331a5d67e2ec8e128b1989435d7e8273279f8c1cd7d5bcb0168dc24973041d |

## Adaptation by Brick Studio

Rebuilt from MPD placements. Retain Home geometry and the D, 1, 2 port assignment. Our code uses one limited push in place of sustained running. No denomination or specified coin size was verified in the original page, parts, program or accessible video text. All placements have stable identifiers. Step grouping, lead paths, diagrams, translations and classroom programs are new.

The [play disk exercise](COINS.md) uses only white cards. The lane and retrieval check are new. The fixed deck and crank geometry are unchanged. For the three corrected beam views run `python cad/licensed/geometry/models/ev3ram-coin-pusher/pins.py` at the repository root in the drawing environment. The editable lane.svg gives dimensions in millimetres.

## Mechanical changes and attribution

Guide redesign, CAD adaptation, drawings and classroom program by Andrey Chesnokov for Brick Studio. Adapted design, model, guide, diagrams and translations under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Preserve the original notice **EV3 Robots and More · © Copyright 2017**. The repository's program licence applies to code.

- Kept one Home 31313 layout, front forks, right-hand EV3 and D, 1 and 2 assignments. Seated the transverse 87082 pins and changed the incompatible axle pins at the shelf and side panels. Insert the fork spacers progressively on the 7L and 6L axles.
- Centred the shelf in its guides. Rebuilt the side walls, roof, detector, motor blocks and complete rods as separate assemblies. Install interior fasteners before closing the frames. Leave the two front-slot beams parallel.
- Aligned the medium motor, 87408 bracket, 12-tooth pinion, 20-tooth follower and crankshaft. The follower's flat back sits against the inside of the right arm. Phase both 36-tooth cranks together with their grey pins 8 mm off centre. Redesigned both rods with 3L and 5L axles seated in a central sleeve, 72 mm between eyes. Added a 5L tie through the rear posts.
- Added six feet, including two under the outside of the EV3, for pack and switch-plug clearance. Routed two 35 cm leads and one 50 cm lead around the slot, stroke and screen. Added individual plug views, battery service views and size calculations. No recycled third-party picture or page is included.
- Replaced continuous running with a single guarded stroke. Calibration, reflected-light threshold, cancellation, power limit, timeout, stall detection and the 600° motor target belong to this adaptation. All clearances are nominal CAD results pending a physical build.
