# Building the EV3 Card Dispenser guide

[Design and licence](CREDITS.md) · [Source revisions](SOURCES.md) · [Parts](parts.md)

The 312 final placements are in `model.ldr`. The 237 actions, four sets of captions, displacements, unit joins, camera positions, lead paths and source page references are in `plan.json`. The first 234 steps build and operate the dispenser. Steps 235–237 show a battery change. The original reconstruction in `geometry.json`, `steps.json`, `guide.qmd`, the PNGs and supporting files keeps the earlier stage numbering. Its scripts rebuild that version only.

## Regenerate

Run from the repository root with the [CAD dependencies](../../../../README.md) and the preserved LDraw archive. Versions used were Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Open3D 0.19.0 and Pillow 13.0.0. SHA-256 for `ldraw/used-parts.zip` was `c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb`.

```sh
m=cad/licensed/geometry/models/ev3ram-card-dispenser
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python cad/step_plan.py "$m"
python "$m/generate.py" --data
python "$m/generate.py"
python "$m/generate.py" --check
```

Output goes to `robots/ev3ram-card-dispenser/guide`. Use `--cover` for the cover alone, or `--only 188,lightjoin-271,228` to redraw selected plates and their close-ups. Rebuild the data after editing the plan. The renderer uses the shared sockets and visibility checks and follows both the separate and the moulded pins. The optional compiled pixel path and raster acceleration may give small edge differences.

## Geometry

The five three-hole spacers on the chute and the side rails are aligned to the two pin centres on each beam. The long sides of the bent beams follow a 4 to 3 slope. The two red links on each side remain parallel. The coupling in step 132 takes the long ends from below. In step 151 the loose five-hole beam takes the long end from above before the pair joins the support in step 153. In each case the collar rests on the entry face. The shorter end stays outside for the next connection.

The wiring at steps 230–233 follows page 104. Step 234 and the three service steps are additions. To skip the first deal, hold the touch sensor through the pause and release when the next turn begins.


The lower motor turns about the vertical through X = −230 and Z = 10. Its four hub holes receive two blue pins and two moulded pins. Leave the central through hole free all the way through placements 203, 204, 207, 208 and 218 for axle 61. Join the magazine to the hub at step 228.

The colour sensor plug in the earlier position crossed the long rail by about 1 mm. Move 271 up one stud to Y = −292.025 and move the centre of 279 back to Z = −130. Use a 3L axle at 269 and a black pin at 272. Leave out spacer 270. Keep the lens facing up. The two motor sockets follow the LXF. The sensor assignment follows page 104. Swapping just the EV3 ends on these paths gives about 26.4 cm for touch and 35.6 cm for colour. Keep C and 2 on the short leads, 1 on 35 cm and D on 50 cm. Insert device plugs before closing the supports.

From the roller end, the model gives a clear span of about 60 mm between the side rail and the cams just above the tyres. Try 57 × 88 mm cards inserted lengthways over both rollers. Motor D is upside down. Positive speed turns the hub about negative local X, so at the top of the tyres a negative command moves the card towards the chute at positive Z. A 245° feed at the nominal tyre diameter of 43.2 mm corresponds to about 92 mm of tread travel. Card slip and separation depend on the actual material. Centre the chute before starting. Keep each turn within 8° so the two upper cables can flex without winding around the base.

## Check

```sh
mkdir -p build
python "$m/parts.py" > build/dispenser-reader.json
python tools/routine-check/count_guide.py "$m/model.ldr" --sets 31313
python tools/routine-check/routine.py "$m/model.ldr" build/dispenser-reader.json --sets 31313 --library ldraw/used-parts.zip
python tools/routine-check/battery.py "$m/model.ldr"
python "$m/paths.py"
python "$m/motion.py"
python "$m/lid.py"
python tools/hole-marks/check_shapes.py
python ldraw/check.py cad
python -m unittest tests.test_card_dispenser
```

The reader export checks the four leads separately and supplies the rigid part counts to the LDraw checker. The parts card for joiner 75535 uses its alternate mould number 62462. The general insertion check reads a flat sequence. Use `paths.py` for separately assembled units, keyed plug insertion and the EV3 lift. It uses the exact step groups and checks loose placements from the six principal directions. The tyres stretch over the rims. Use `lid.py` to check floor clearance, the four leads as the EV3 lifts, and the full path of the AA lid in step 236. The clearance sweep in `motion.py` covers −10° through +10° in 1° steps, the rollers through a revolution in 2° steps and all four leads at each chute angle. It models flexible paths at constant length. These are geometric checks. They cannot predict friction, cable stiffness or motor backlash.
