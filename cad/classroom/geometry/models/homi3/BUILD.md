# HOMI3 · Home Set 31313

[Markus Böge, Team SAPfinity](https://ev3lessons.com/RobotDesigns/instructions/HOMI.pdf) · © 2020 EV3Lessons.com. Redrawn by Brick Studio. Guide redesign and drawings by Andrey Chesnokov. The order, captions, cable routes and battery views are new. [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · [LDraw contributors](../../../../../ldraw/AUTHORS.md), CC BY 2.0 and 4.0.

Use [the guide](../../../../../robots/homi3/guide/model.json) and [parts list](../../../../../robots/homi3/PARTS.md). Pull the two black side braces out to lift the EV3. The battery can charge in place. The 12-tooth bevel drives a 20-tooth bevel, so five turns of A give three turns at the empty output shaft. Leave it unloaded.

## Rebuild

The rigid assembly is in model.ldr. IDs follow the original placement numbers. The plan holds captions, build order, views, keyed cable routes and a reference page per step. The original page for the finished shape of a subassembly can follow the page for its first pieces. The service views reverse the build.

From the repository root use Python 3.12, NumPy, SciPy, Pillow, Open3D CPU 0.20 and the repository's verified LDraw 2026-11 subset.

```sh
H=cad/classroom/geometry/models/homi3
python ldraw/check.py "$H"
python cad/step_plan.py "$H"
python "$H/check_fit.py" ldraw/used-parts.zip
python "$H/render.py" meta
python "$H/render.py" lead-a 75
python "$H/render.py"
python tools/routine-check/battery.py "$H/model.ldr"
```

Outputs are numbered WebP views, cover.webp and model.json in robots/homi3/guide. At steps 8–15, 24–30, 35–42 and 47–57, work on the loose assemblies until the joining view. Cable traces identify the plugs. The leads themselves are black.

## Working height

The drive tyres reach 54 LDraw units below the axle. The rear roller reaches the same plane 280 units behind. The rail and colour sensor housings end at 30, leaving 9.6 mm on a flat board. For a conservative fit check allow 2 mm tyre compression, 0.5 mm axle play, 1 mm frame droop and 0.5 mm raised tape. Even at a front corner 150 units ahead and 210 to one side, the loss from two loaded wheels is at most 2.5 × (1 + 150/280) = 3.84 mm. The extreme roll case with one wheel unloaded loses less there, since 210/160 < 1 + 150/280. This leaves 4.26 mm. The two roller cheeks reach 49 units below the axle and have just 2 mm of clearance. Check them on the actual board. Avoid ridges and joints.

The ground check assumes both battery masses stay within that compression allowance. Measure the actual black and white readings under the fitted battery. A different floor or tyre can change the contrast. Allow at least 25 points. The 20° pulses give at most 7.54 mm per outer wheel before slip. B is left and C right when facing the gear end. A bright spot steers right toward black, a dark spot left toward white. The Studio files use negative for left. The Python profile uses positive for left. Keep the wheel order unchanged.

Seat the medium motor end before fitting the EV3. The plug latch is tucked under the rechargeable pack once mounted. In steps 62–65 let the free end pass between the left posts and behind the brace. The temporary path in the drawing uses about 24.4 cm including both plugs. In 66 bring it round the brace before the white panels go on.

The nominal paths with both keyed ends are 23.90 cm (A), 31.90 cm (B), 30.53 cm (C) and 24.33 cm (1). Let slack bow out above the wheels. Keep the loop from B above the lead from 1. Check that neither is taut and that the charger and USB plug can be inserted without pushing a cable against the wheel.

## Bridge retention

Keep the 4L stops beneath the short member as drawn. The holes above them are round. Step 41 adds two yellow half bushes from the Home Set above the nine-hole beams. This is a retention adaptation to the original assembly on pages 32–34. Each cross shaft ends at y = −50 LDU. A 10 LDU bush against the face at −30 leaves another 10 LDU outside. Both shafts are now captured before the bridge moves. At service only about one stud of sideways motion is needed to clear the pins. Lift each brace past the white panels.
