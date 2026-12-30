# Rope Maker geometry and drawings

Edit model.ldr and plan.json here. Each axle is supported by the two bearing bars one gear width apart. The two vertical black spacers set that gap. The four 16-tooth gears use a 40 LDU pitch distance and the three outer gears start half a tooth out of phase. One input turn gives one reverse turn at each eye. Turn the unpowered head before attaching B. If it binds, check the spacers and release any pressure from the rear bushes.

For three equal strands of diameter d, the centres sit at a radius d/√3. On unwinding an ideal helix into a right triangle, its height is √(L² − (2πNd/√3)²). For a 280 mm span after pre-twist, 8, 12 and 16 winding turns give 28.6, 42.9 and 57.1 turns per metre of input. With 2 mm cotton, expect about 6, 14 or 25 mm of travel. Real yarn also stretches, compresses and shortens during pre-twist. The two end knots and short open sections change the measured length.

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

## Guided sled and separator

The 80 kit parts keep their IDs and the same joints. The 1 mm card raises all 21 parts in the first loose assembly by 2.5 LDU. In layout.py, surfaces() models the non-kit base, guides and folded separator support. Use flat stock. The 100 mm long base has 1 mm total side play. At a 130 mm width, 130 cos θ + 100 sin θ = 131 gives the first contact at about 0.58°. That limits the one-sided yaw error across 74.8 mm to about 0.76 mm with straight rigid edges. A loose target, a lifted corner or a bent guide defeats this estimate. Mark each side independently. The target clears the 3 mm strip by 2 mm. A 36 mm slide leaves 9 mm beyond the leading edge. Press centre at 36 mm of total sled travel from the original 280 mm span, including pre-twist. The separator needs a much longer free run.

The pulley centre sits approximately 20 mm above the table on a 60 mm wide anti-roll shoe. Fit the tape below the three working holes. The 12 mm fold is below their lower edges at roughly 13.6 mm. At the 18 mm separator setting the shoe clears the base by about 6 mm. A twist can push the convergence point nearer the pulley, increasing the force available to slide it. For a simple 10 mm axial cone with 8 mm hole radius, total tension T, yarn friction μ and cone angle β = atan(8/10), an estimate of forward drive before table drag is T(1 − cos β exp(μβ)). A shallow bend or rough yarn can still stall the shoe. Check for lift, knots and shoe drag throughout winding. Stop first, then switch off. Never help it by hand during motion.

To repeat the pictures from the first setup change use `python robots/rope-maker/cad/render.py 39 40 41 42 43 44 45 46 47 48 49 50 51`. For all PNGs and the complete routine check run the full render above. The two paper scales in the overhead view indicate displacement. Align each zero separately. The target starts 5.2 mm ahead of the single eye. For the distance experiment subtract the readings after pre-twist from the final readings. Judge the bound, released sample separately from the echo and the two encoders.
