# Sources and changes

Consulted 30 December 2026. Designer and publisher [EV3 Robots and More](https://ev3robotsandmore-en.jimdofree.com/ev3-projects/). The [project page](https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-tabel-tennis-robot/) links the [files](https://drive.google.com/drive/folders/1X1Rc418WcV0cFbc4luqSdwQvJLEzo35_) and carries the site notice © 2014-2020 EV3 robots and more and [CC BY-NC-SA 4.0](http://creativecommons.org/licenses/by-nc-sa/4.0/). The PDF information below is recorded separately. No conflicting licence was found in the individual archives. They did not each restate the site licence. Preserve attribution, noncommercial use and share-alike for the adapted geometry, text and drawings. LDraw parts retain their [contributors’ licences](https://www.ldraw.org/legal-info/CAreadme.html).

[Channel](https://www.youtube.com/@ev3robotsandmore359) and [demonstration, 2016-08-09](https://www.youtube.com/watch?v=I0XNVcEb6po). Video text and publication details were accessible through the search index. No motion or clearance is inferred from unseen frames. No reproducible fit or load test was found in accessible builder comments. [Bingobricks, PONG3R](https://rebrickable.com/mocs/MOC-101147/Bingobricks/pong3r-the-ultimate-ping-pong-robot/) is a separate ball-handling mechanism. Comparison only. No rights assumed for third-party images, text or footage.

## File record

PDF • Malte, 3 August 2016. 174 LDD pages, 173 steps and 369 bricks. No separate 2017 or 2018 copyright found.

The LEGO project metadata carries 2014 in its copyright-year field. This field is not a licence or evidence for a design publication year. The CAD files have no independently verified publication year. The dates above distinguish the demonstration, manual and application metadata. Original programs were inspected as archives for behaviour and ports. No original binary, manual page, screenshot or photo is redistributed.

| Original file | Use | SHA-256 |
|---|---|---|
| [Compressed archive tt-robot 1-0.ev3](https://drive.google.com/open?id=1tniXsbYwz0Ix7eY5YkgUO1wgnyoddcyS) | Ports and sequence | 059fbea76d3bd3ec50bc9a010a5ec201dfa245ccc24e739790dfe501c9643ca9 |
| [Compressed archive tt-robot.lxf](https://drive.google.com/open?id=1qQqYOWw_PicnTIAqvor4_bd6a8quaSwW) | Assembly and part reference | 8c17218da4fe43101064bd7dd4d3c5bd6abecd3c45dfe0ba81f11dd077b4957e |
| [PDF TT-ROBOTER-ANLEITUNG .pdf](https://drive.google.com/open?id=1hT73einp1u9nHXCiOxsQqnmV7aPm7q8d) | Order and credit | 5ff543958d0f66f00123b267359ad4cf108fe423f733ebdb1cde70ed0b1cec50 |

## Adaptation by Brick Studio

Guide redesign and drawings: Andrey Chesnokov

The illustrated Home 31313 adaptation retains the two large motors, medium swivel motor, touch switch and infrared sensor. Their ports remain A, D, B, 1 and 4 respectively. No footage or original manual illustration is included.

- Rebuilt the instructions as 352 small assembly, joining and wiring steps. New translations, parts trays, hole marks, sectional views, connector details and battery service illustrations accompany the guide. Stable placement identifiers refer to the adapted geometry.
- Clocked each red hub independently of the large motor case. The two pairs are complete motors. Corrected D crank closure and the order of the offset pins, pivot links and side braces. Reordered support axles, half bushes, EV3 rails and their underside pins. Install the brick on four pins after fitting the battery.
- Pre-fit both opposed connectors before closing the carriage frames. Fit the uprights from inside, then capture the gear before threading its axle. Route the short ends of the eight outlet bends outwards or downwards. Shift and reorient the two 3L cross-axles at their tips.
- Removed three single-point trim panels (64393, 64681 and 64683) and four 2780 pins. Added two 32525 runners, two 32316 beams, two 32523 feet, eight 2780 pins and four 6558 pins. The net increase is eleven rigid parts. The Home kit's 3713 bush fits the 6590 positions.
- Replaced all five cable routes, including a 25 cm lead beneath B. The new support plane raises the working assembly one stud. Battery service lifts the complete brick with the switch still attached.
- Wrote a single-cycle program. B and D stay disconnected. Only A moves the carriage. Added a removable fork, supports, a padded closed receiver, clear guard and external hold switch. Added infrared settling, touch debounce, centre and beacon cancellation, angular, time and progress limits and shutdown. There is no automatic repeat. The static calculations and prescribed ball paths require physical verification.

The adapted geometry, drawings and guide text are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). LDraw component licences remain with their contributors.

The revised sequence keeps both loose end connectors supported while the channel closes. The two bridge plates identify just the two mounting pins. The program checks the trigger again at the end of settling, rechecks time and encoder limits on stopping and requires the external button to be held during motion. Fix the pitch mechanically. The program cannot sense head drift. Wiring pictures show future routes only. Keep the motors unplugged.
