# Rope Maker geometry and drawings

Edit model.ldr and plan.json here. Each axle is supported by the two bearing bars one gear width apart. The two vertical black spacers set that gap. The four 16-tooth gears use a 40 LDU pitch distance and the three outer gears start half a tooth out of phase. One input turn gives one reverse turn at each eye. Turn the unpowered head before attaching B. If it binds, check the spacers and release any pressure from the rear bushes.

Three different colours make the lay visible. Cut 480 mm each. The eye gap of 340 mm leaves 140 mm for hitches, tails, threading and trimming. Tie each strand independently and pull-test every hitch. Remove loose tails before winding. Compare 14/10 with 20/16. The middle setting is 16/12 and travel uses 20/16 as a ceiling.

For three equal strands of diameter d, the centres have radius d/√3. For input length L and N turns the ideal laid length is √(L² − (2πNd/√3)²). At L = 340 mm and d = 2 mm, 10, 12 and 16 turns leave 332, 329 and 320 mm. Allow 12 mm of pre-twist take-up, 35 mm for the open fan, 10 mm at the single eye and 2.2 mm cotton. On 283 mm of usable input, subtract another 18 mm for two bindings and 5% after release. The estimates become 241, 236 and 223 mm. Even at the 48 mm total travel limit this allowance gives (340 − 48 − 35 − 10 − 18) × 0.95 = 217.55 mm. This requires the separator to reach the marked last 35 mm and the knots to hold. Inspect all three strands and measure between the ties after release.

With 0.6 N of assumed slide resistance, each eye pulls about 0.22 N at 16 turns. The three knots acting at 5.4 mm radius would add at most 3.6 mN m before friction and fibre torsion. Actual drag, yarn stiffness, tracking of the separator, backlash and available torque at 16–24% duty need a physical trial. The three marked holes of the pulley serve as enclosed grooves. Its bush forms a short nose toward the three separate strands.

Run from the repository root with Python 3.12, NumPy, Open3D CPU 0.19, Pillow and DejaVu Sans. Use the verified 2026-11 parts subset in ldraw/used-parts.zip. See [source record](../SOURCES.md) and [drawing terms](../../../DRAWINGS.md).

```sh
python ldraw/check.py robots/rope-maker/cad
python cad/step_plan.py robots/rope-maker/cad
python robots/rope-maker/cad/render.py
python robots/rope-maker/cad/render.py 8 16
python tools/routine-check/routine.py robots/rope-maker/cad/model.ldr build/rope-maker/reader.json --sets 45544 --library ldraw/used-parts.zip
python tools/routine-check/battery.py robots/rope-maker/cad/model.ldr
```

The renderer updates guide/model.json, guide/*.webp and build/rope-maker/reader.json with its PNGs. A list of step numbers selects pictures after a full build. The keyed leads have separate picture trays. Check the 35, 50 and 35 cm lengths independently of the 80 LDraw components. The sliding units are named under loose. The card and yarn are illustrative.

## Two straight tracks

The 80 parts keep their IDs. The 1 mm base raises the 21 sled parts 2.5 LDU. The movable bases lie between 2 mm high guides. Each 0.5 mm lid overhangs by 3 mm. With 1 mm total side play at least 2 mm remains captured even when pressed to one side. The 130 × 100 mm base first touches diagonally at about 0.58°, from 130 cos θ + 100 sin θ = 131. The corresponding shift across the 74.8 mm eye-to-target offset is below 0.76 mm. Bed clearance under the card target is 5 mm. The guide and cap leave 2.5 mm. At 48 mm travel there are still 7 mm to the short track end.

For the separator the same equation with 60 and 20 mm gives about 3.1°. The 60 mm wide shoe cannot leave the channel by rolling. Keep both feet horizontal. The fold lies about 66.6 mm ahead of the eye. The trailing edge starts inside the channel, which begins 55 mm ahead. At 35 mm from the other end the shoe still has room before the track ends 15 mm from the head. Test both slides under gentle load before running. Stop if the yarn bunches. Do not feed by hand.

With 10 mm of yarn converging from a radius of 8 mm, the bend angle is β = atan(8/10). Estimated forward force before foot drag is T(1 − cos β exp(μβ)) for tension T and yarn friction μ. At T = 0.3 N and μ = 0.14 this is 0.043 N against about 0.006 N at a 4 g shoe with a sliding coefficient of 0.15. A rough fibre or shallow bend can reverse this margin. Observe actual travel and cohesion. A coherent 200 mm sample is the test.

The C cable bends outwards during motion. Samples every 12 mm from 0 to 48 mm need 46.55 cm or less including plugs. Keep the outside loop free to expand with no tape on the wire. The sensor lead uses 34.18 cm. Check both latches before powering up. The reader labels the two scales independently. Measure only travel after pre-twist for the distance project. The target starts 5.2 mm ahead of the single eye.

Rebuild the revised bench pictures with python robots/rope-maker/cad/render.py and the step numbers 39 through 53. Use a full render when changing any of the kit assemblies.


The 60 × 44 mm blank has a 6 × 24 mm notch in the middle of each short end. Only the flat feet reach full width. A full-width upright would intersect each overhang by 2.5 mm. The 48 mm web now clears the two lids by 3.5 mm per side when centred, or 3 mm when pushed against one rail. At 3.1° yaw even a 2 mm thick web adds under 0.06 mm to the half width. Keep tape clear of the notches. Each 60 mm foot remains under at least 2 mm of lip when displaced to the other side.
