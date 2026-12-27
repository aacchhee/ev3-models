# Rocking Gorilla

Our own design, checked in CAD, not built yet. The idea of a gorilla that rocks on its arms comes from [FLLCasts material 647](https://www.fllcasts.com/materials/647-gorillabot-a-lego-mindstorms-ev3-gorilla-robot). Frame, arms, crank links, legs and head are our own.

## Fit checks

Lengths are LDraw units (0.4 mm).

1. **Arms.** Each large motor is a forearm. It swings on a long tan pin at the top of two 11L beams. A crank pin 20 units from the motor axis pulls two 7L links to a fixed point on the body, 120 units away. A full motor turn swings the arm from −19.3° to +1.3°.
2. **Full turn.** The mesh check moves arms, hubs and links through 360° in steps of 5°, with the plain cover and with the rechargeable battery. Nothing touches.
3. **Legs.** White beams form a rigid triangle with sides of 7, 9 and 14 studs.
4. **Balance.** The robot stands on the front soles of the hands and on both rear tips. The body rocks by 5.7° in one turn. The calculated margin is 0.32 g to the front, 0.77 g to the rear and at least 0.30 g to the side. Masses are estimates. The hands and the rear tips move 67 mm apart and together in each turn, so one pair slides. The guide asks for a flat, smooth floor.
5. **Phase.** Both cranks must point the same way. The balance is calculated for equal arms only.
6. **Batteries.** The plain cover and the rechargeable battery both fit. The bottom of the EV3 stays open.
7. **Leads.** The motor sockets sit 123 units above the floor, inside the open frames. The 35 cm leads leave to the rear between the frames.

Friction, play and rocking on a real floor are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy (and python-fcl for the last check), Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../kit.py fll-647
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-647
python -B ../check_animal_fit.py SCRATCH/ldraw-library.zip --ids 647
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
