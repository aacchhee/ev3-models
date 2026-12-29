# EV3 Clock 2.0 · sources

© 2017 EV3 Robots and More. [Original design](https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-clock-2-0/) · [designer’s downloads](https://drive.google.com/drive/folders/15CisJVjHAOgaVHoS1y2GV59UUQdqwbWm) · [licence and use notes](https://ev3robotsandmore-en.jimdofree.com/home/). The design, placement data, new drawings, translations and adapted instructions are distributed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Commercial use requires separate permission. Project software retains its existing licence. No original PDFs, author photos, executable projects, LDraw meshes or conversion tables are bundled.

The project includes the designer’s copyright credit. LEGO and MINDSTORMS are trademarks of the LEGO Group, which does not sponsor, authorize or endorse this work. [LDraw](https://library.ldraw.org/) is a trademark of James Jessiman. [Part authors and licences](../../../../../ldraw/AUTHORS.md). See [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Source revisions

- [EV3_Clock_2_0.pdf](https://drive.google.com/file/d/1-s0ouANuFKMPzV0ZWr9t-D_FqPCbVM3L/view) · Tue, 15 Dec 2020 19:41:37 GMT · SHA-256 13b4f5b915c22148c14d5243e91f490377f9799d6397f1fdda6c92aada871e1c
- [Clock_2_0.mpd](https://drive.google.com/file/d/1OpEmacCY7Az0dVwb5P-0wjLqdEPqcgbL/view) · Fri, 27 Apr 2018 14:01:43 GMT · SHA-256 55f550a5bb6e0e06e97fc500d448be7afb147bda669118071f0d348928237455
- [Clock_2_0.ldr](https://drive.google.com/file/d/1p_RFUVEcTssMfSKpXegz7dz7IjONzVXW/view) · Fri, 27 Apr 2018 14:01:44 GMT · SHA-256 b77ace64704f8611c2b03a6ff19a48077cec42102efd0dde64985e3bbe814e7d

## Geometry and checks

The publisher’s MPD defines the geometry, colours and ordering. Nested transforms are multiplied in file order, including each repeated instance. The independent LDR expansion gives identical part and colour counts with under 0.001 LDraw unit of position difference. One stud is 20 LDraw units. The PDF page references use the cover as page 1. No video or inferred mirrored placements were used.

PDF pp. 11–17 show the two worm shafts and the first 24-tooth gear. Pages 19–28 cover the front frame, 28-tooth turntable, 5L centre axle and second 24-tooth gear. The 20-tooth double-bevel gear is added on p. 29. The medium motor assembly and 12T / 20T bevel pair are on pp. 33–45. The large motor support is fitted on pp. 46–67. The stand, touch sensor and dial frame follow on pp. 72–86. The short black and long red indicators share a centre. Compare the turntable, through axle and retaining connectors before enclosing the mechanism.

Recorded correction. On pp. 26–27 the five-piece red indicator fits the axle. The source transform at MPD line 336 places its connector centre 1.0001 LDU above the axle in lines 295–300 and the gear in line 306. The adaptation translates the entire group, placements 78–82, by +1 LDU on Y with the original angle and lengths. The residual is less than 0.001 LDU. The correction is inferred from the mating geometry. The two identical rails on p. 77 are counted separately. The section named farbsensor contains a touch sensor. PDF p. 89 gives ports A, B and 1. Pages 87–88 list parts. The project’s supplemental diagram specifies 4652236 and 4652235. Inventory comparison also finds 10 red bushes against nine in 31313.

On PDF pp. 13–14 the author’s MPD line 120 locates the 7L shaft group about 0.71 LDU off centre. The keyed openings of the two red bushes on lines 125–126 also differ in rotation from the shaft. The adaptation seats placements 36–40 and 83 on X = −20, Y = −130 through the 5L beam 16 and the centre block 53. The 7L axle gives the common cross angle of approximately 24.6°. This is an inferred alignment of the original six parts. The first 24T gear remains behind beam 16, with one bush on the gear side and two on the front side. The 20T gear goes onto the exposed shaft at p. 29.

The assembly order, the cable paths and the page of the original for each step are in [plan.json](plan.json). All fit checks are calculated. Nothing was tested on a physical build.
