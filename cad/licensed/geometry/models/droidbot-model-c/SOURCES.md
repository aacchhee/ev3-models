# DroidBot Model C · source, changes and fit

**Design by Sanjay and Arvind Seshan / FLL Tutorials.** [DroidBot Model C, 18 June 2018](https://flltutorials.com/en/robotgame/building/one%20kit%20build/2018/06/18/DroidBot-Model-C.html). Please credit the designers and source in competition presentations and journals, as the designers request.

The FLL Tutorials page lists both files under the design and links its [CC BY-NC-SA 4.0 licence](https://creativecommons.org/licenses/by-nc-sa/4.0/). Both downloads are on the same site. Neither PDF contains separate terms. This reconstruction relies on that source-page licence. Brick Studio reconstructed the poses, regrouped the steps, wrote and translated the instructions, and made new illustrations. These adaptations share the design’s **CC BY-NC-SA 4.0** terms. Preserve attribution, indicate changes and use the same licence for adaptations. The terms limit use to noncommercial purposes. See [LDraw authors and part licences](credits.json) for the part library. The repository’s software licence applies separately to code.

## Editions compared

The links below identify the editions used. The Last-Modified headers for both downloads gave 28 October 2026 at 17:58:01 GMT. The hashes are SHA-256. The original PDFs and their illustrations remain at the source.

- [Base instructions v1.01](https://flltutorials.com/translations/en-us/RobotGame/DroidBotModelCBuildInstructions1.01.pdf), Qt 5.9.2 PDF dated 2 September 2018, 111 pages, 21,268,985 bytes. `44aa3ef96ce2841d959f2f1cb4e6142e68c81cdd45f542b1eefe438e42b02bab`
- [Separate attachment](https://flltutorials.com/translations/en-us/RobotGame/DroidBotModelCAttachment.pdf), Qt 5.9.2 PDF dated 21 July 2018, 26 pages, 5,820,035 bytes. `a232de7346d1de3092e7247776911aa90da5f67b9658cc9e8e624ce23049ccf0`

Page references count the cover as page 1. From base page 3 onward subtract one for the printed number. Page 1 identifies the edition and page 2 records the caster revision. Pages 3–111 contain 98 panels with new parts and 11 assembly views with no new parts (9, 12, 13, 17, 21, 44, 61, 65, 86, 92 and 97). The sourcePages table in plan.json maps build steps to physical pages. A page may serve two steps when parts go into separate modules.

Base page 111 ends at step 52 with the two front dark grey wall rollers and yellow half bushes. Pages 72–73 show the rear pair. Separate attachment pages 1, 3, 11, 18 and 24–25 show three connected frames, a geared mechanism and two yellow couplings, each with two blue pins. The [229-piece inventory](parts.md) covers the base alone. See [the comparison with set 45544](kit.md) for the extra motor, colour sensor and additional cable.

## How the joints were inferred

Step numbers below refer to the earlier 44-step reconstruction. Use physical PDF pages for comparison with the current guide.

All positions are inferred from consecutive views, part counts and hole alignment. The original drawings contain no coordinate table. One hole pitch equals 20 LDraw units (LDU), nominally 8 mm. The origin lies halfway between the large motor output centres. Positive X points toward the touch switch, positive Y down and positive Z toward the lettered EV3 motor ports. Viewed from the colour sensors looking toward the switch, the lettered side is on the left and the numbered side on the right.

- **Steps 1–7, pages 3–21.** The vented AA cover is visible from below on pages 30, 33 and 35. Part 95646 includes that cover. The two 55615 elbows and white arms face opposite drive housings on pages 7–13. Compare pages 14–17 with 18–21. The 8L stop axle goes through one end of 48989. Its other end hole is forward. Each wheel centre sits 130 LDU from the midplane. The hollow inner lip of rim 56908 reaches 110 LDU. The inner 3713 spans 90–110 LDU and the outer one 150–170 LDU. This seats the wheel between the motor and the four-pin block without sinking a bush into the rim.
- **Steps 8–18, pages 37–65.** The two downward optical windows are 14 studs apart. Compare the T-beam holes on pages 50–55 with the reverse faces on 57–60. The black and blue pins on each 60484 locate a split 41678. The neighbouring 6536 eye sits on the cup pin. The reverse red axles centre at Y = 10 LDU, half a pitch below the forward pair at Y = 0. The ball centre is at Y = 50 LDU. Its nominal low point at 72.5 LDU is 2.5 LDU below the tyre tangent at 70 LDU. Ground contact would pitch the chassis by about 0.51° over a 280 LDU span, before tyre compression. Fit the four red pins to the uprights before bringing the sensor and caster unit forward from the rear.
- **Steps 19–24, pages 22–36.** The mirrored sets of four long pins at pages 22 and 26 locate the upper side rails. The pegs projecting above and below each 48989 locate the upper and lower rails. Fit the pins before lowering the upper rails. The red corner beams engage the EV3 tabs from below.
- **Steps 25–28, pages 66–76.** On pages 66–68 and 69–71 the upper white arm passes through each 7×5 frame window. The mirrored dark tan 6587 studs face up. The inferred Y origin is −122 LDU so the 2 LDU shoulder sits outside the Y = −150 face of bent beam 6629. The shaft reaches Y = −92.5, giving 17.5 LDU of engagement in the white arm.
- **Steps 29–33, pages 77–86 and 90–92.** Compare the undersides on pages 78, 82 and 84 with the red outputs on pages 86–88 and 111. Both red outputs face up at X = 40, Y = −250 and Z = ±80 LDU, eight studs apart. Both sockets face down. Pins 160 and 161 in the frame and pins 162 and 168 in the uprights (layout rows) meet the motor side bores at Y = −240 and X = 20 or 60. The loose pin on page 78 enters the first upright on page 79. Install the touch sensor and its two side blocks before passing the 7L axle through the feet, then seat the whole assembly on the spine.
- **Step 34, pages 87–88.** Insert the four 5L axles along their own axes. The four axles (layout rows 178–181) enter from opposite sides at X = 0 and Y = −220 or −180. Each passes through the outer and inner sides of its motor bracket and reaches the black connector at the centre. The upper pair also passes through the grey blocks fitted in step 28.
- **Steps 35–44, pages 89 and 93–111.** Pages 94–97 show the axle through the two red end bushes and the grey centre eye. Fit the paired end connectors on the bench before attaching to the upper bumper. Compare pages 84 and 97–98 with the side view on page 111. Counting from the front, hole 1 of each 5L guide beam takes a red tip. Holes 3 and 5 take the black pins. The 4L button shaft on pages 103–105 passes through the eye toward the touch switch. Check for free return on the actual build.

### Changes for the two plugs and charger

The original 5-hole guides on page 98 overlap the inner sides of both keyed 933c01 plugs by 2.5 LDU (1 mm). The sockets point down. Each centre is 80 LDU from the midplane, and each plug is 25 LDU wide. The guides extend to 70 LDU. Keep the front three holes of each guide at X = 100, 80 and 60. Replace both 5-hole guides with blue 3-hole beams, IDs 202 and 203. Omit the two black rear pins at X = 20, IDs 171 and 173. Each short guide still connects the upright and the front red pin. Fit the cables before adding the uprights. Leave both motor shafts where the designers put them.

The middle white 15-hole rail on the numbered side blocks access to the charging socket. Replace it with two grey 7-hole beams, IDs 35 and 230, omitting hole 8 from the rear at X = −160. Add a blue 3L pin through all three layers at X = −120, hole 10 of the old rail. The EV3 stays in place. The rechargeable pack and AA cover have a clear exit below the robot.

Two parts point another way than in the original. The gyro’s cable socket faces the motor ports, where the original drawings turn it to the numbered ports. The spokes of the second drive wheel face outwards like those of the first. Both parts keep their places and their fastenings.

The title page and page 2 identify the revised caster design. Page 2 does not specify a pitch or ground clearance. The ball and two drive tyres can all touch a level floor with the rear raised by about 1 mm. This geometric estimate assumes round, uncompressed tyres. The four small grey pulleys on the corners are horizontal wall rollers.

The [wiring](kit.md), assembly order, instructions, illustrations and docking program are Brick Studio adaptations. The two exceptions in [joint-exceptions.json](joint-exceptions.json) describe the open bush ends on pages 94–96. They use placement numbers from the new LDraw order, with original IDs 195, 198 and 200 in the explanations. The bushes and middle eye accept the same 3L axle.

## Rebuild

Use [model.ldr](model.ldr) for the poses and [plan.json](plan.json) for the step order, four translations, cable routes, module joins, offsets and detail views. Stable IDs follow the source pages, with 171 and 173 retired and 230 and 231 added. Keep these IDs when editing. From the repository root with the [CAD dependencies](../../../../README.md) installed, run the following.

```sh
d=cad/licensed/geometry/models/droidbot-model-c
python cad/step_plan.py "$d"
python "$d/render.py" --data
python "$d/render.py"
python "$d/render.py" --check
python "$d/fit.py"
python tools/routine-check/battery.py "$d/model.ldr"
python tools/inventory.py
```

Use `--only 5,17` for selected drawings or `--cover` for the cover alone. For faster rendering with a C++17 compiler, run `python cad/variants/native_pixels.py` and set `EV3_NATIVE_PIXELS=1`. This also enables the local orthographic depth buffer in project.cpp. CAD cannot establish latch flexibility, tyre compression, switch travel or friction. Check on real parts before running the robot.
