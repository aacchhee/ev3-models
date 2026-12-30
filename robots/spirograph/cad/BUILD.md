# Two arms and a rotating sheet

Use model.ldr for the 92 rigid items and plan.json for step order, independent groups, captions, views, connections and lead routes. From the repository root run `python cad/step_plan.py robots/spirograph/cad`, then `python robots/spirograph/cad/render.py` for all images or append step numbers for selected images. Use `meta` for reader data alone. Run the catalogue and inventory generators after changes. Match the four printed captions to the reader. Original model and drawings by Andrey Chesnokov, CC BY-SA 4.0. See [idea sources](../SOURCES.md) and [part authors](../../../ldraw/AUTHORS.md).

## Plan view

A pitch is 8 mm. Look from the two large motor sockets towards the paper. Use x to the right, z to the front and y down. Treat x + iz as a plane. Hub axes are at 0 and 12. Table centre T = 7 + 11i. Red hubs are one pitch apart vertically. The smooth grey pins enter round holes on a radius of one pitch. At registration both are one pitch forward. The black upper rod goes over the lower red rod at P. Use the forward intersection of two ten-pitch circles.

    A = exp(i a)                         B = 12 + exp(i b)
    d = B − A                            P = (A + B)/2 + i d sqrt(100/|d|² − 1/4)
    U = (P − A)/10                       Q = A + (13 + i) U
    a = 90° − left φ                     b = 90° + right φ
    ink = (Q − T) exp(i table φ)

φ goes from zero to 360° with reduced whole-turn counts. The initial Q is 7 + 12i. This predicts the trace for clockwise left and table motion and counterclockwise right motion seen from above with paper ahead. Check polarity before inking. Rotating the paper back into its starting frame gives the screen preview. All three encoders have their own targets on the same phase. See [program notes](../PYTHON.md).

## Geometry and load

Pin spacing lies between 10 and 14 pitches. The included angle at P stays between 60° and 88.86°. The rods never straighten or fold. A crank can briefly give no motion along a rod, but both cranks are powered independently. The maximum tip radius in a 360 × 360 sweep of whole-degree pairs is 17.28 mm. A separate 360-pose mesh sweep uses a full 2, −3, 1 cycle. The horizontal arms stay in different layers. The lower arm is about 15.5 mm above the bare gear. Set the two smooth hub pins towards the table before joining.

On the 15-hole arm the first angle spans holes 11–15. Its short side is at 15. Alternate the next angle end for end and repeat. The black pin uses hole 12. The black 6L axle passes through hole 13 and four angles, the grey 5L through the opposite four layers only. Both leave half a pitch per end under the yellow rings. The centre of the square is one pitch sideways from hole 14. The four guide faces are 4.4 mm from the centre. An 8.0–8.3 mm barrel gives 0.5–0.8 mm total play. Across 16 mm between like faces that can move the nib about 1.6 mm. One degree of error on both arms can add 0.39 mm and one degree of table error 0.30 mm. Avoid clips, shoulders in the guide and tight tape around the barrel.

The 40-tooth gear is a platter only. The four smaller cross sockets are 8 mm from centre. Their lands are 0.88 mm below the central boss, so four equal 1 mm foam squares support the card just above it. Check the red axle stays below the card. Thin paper tabs start about 20 mm from centre. The card and tape must lie flat. Re-centre if the rim rises, the tip skips or the paper moves relative to the gear.

A 6–10 g pen gives 0.059–0.098 N down. For a design drag of 0.05 N, a moving guide mass of 30 g accelerating at 1 m/s² adds 0.03 N. Peak tip displacement derivatives around 12 and 10.6 mm per radian give about 1 mN m per arm and the table needs about 0.87 mN m for drag. These estimates exclude start friction, gears inside the motors, cable pull and shaft play. A 20 g overhang at 25 mm gives about 5 mN m bending moment. Test guide tilt, line continuity and repeatability with actual parts.

## Service

The four red stops hold the EV3. Fit the battery before lifting it in. Either lid comes out below and charging is accessible. The two large motors use 35 cm leads and the medium uses 25 cm. Estimated paths are 33.0, 33.8 and 23.4 cm respectively. Leave slack outside the swept area and below the rails, with no lead under a foot. Try plug removal, battery catches and USB reach with the actual cable boots. Unplug before repositioning the cranks. Keep the frame steady during service.
