# EV3 Candy Machine

Original design © 2017 [EV3 Robots and More](https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-sweet-machine/). Adapted and redrawn by Brick Studio under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Guide redesign and drawings by Andrey Chesnokov. Parts from LDraw.org under CC BY 2.0 and 4.0. [Contributors and licences](../../../../../ldraw/AUTHORS.md).

## Changes to the designer's pages

See [source editions and reference positions](SOURCES.md). The 5L link and two crank arms are seated on their actual axes. The slider goes in before its upper bridge and red stops. The cable paths and example program are ours.

On pages 108–112 the AA lid is nearly level with the underside of the base. The rechargeable pack reaches 7.2 mm farther down. We raise the EV3, the touch sensor and the two blue pins that hold the sensor one hole (8 mm). At the T-beam move the lower black pin up one hole. On the opposite upright replace the lower long blue pin with a short black pin through both beams. The brick now fits over two black pins and one blue pin.

On the free side, move the lower red stop pin up one hole. Put a 5L beam under the two red heads and replace the 3L spacer behind the switch with a 9L beam. Both beams reach down to the table. Both battery types fit. Empty the machine and lay it on its side to remove the battery. The charging plug goes in below ports 1 to 4. [Parts and leads](parts.md)

## Crank position

The fitting position in the LDraw model leaves about 1 mm between each pair of red bushes. Before running, switch off and turn the crank about 3° towards the outlet to give 3–3.5 mm at each gap as in step 170. Never turn the crank all the way around. Its radius measures 40 mm, the link spans 32 mm and the guide runs 24 mm above the hub. The link would have to span at least 64 mm at the bottom. A 50° stroke from the marked position moves the slider about 35 mm by calculation.

## Packet guide

We advance the gate 9 mm along the support axles and add two red blocks at steps 102 and 114. Leave 17 mm of axle beyond each. This sets the opening for the removable 4 mm backing and flat packets described in the [setup and test instructions](../../../../../robots/ev3ram-candy-machine/PYTHON.md). The catch strip, backing and packet tests are our additions. Use the empty check first. The touch sensor requests a stroke. A change of 12 points in reflected light can block that request. The user must check each exit and return before allowing another stroke. The geometry and program have yet to be tested on a physical build.
