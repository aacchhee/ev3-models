# Egg Decorator Core

This adaptation of [Filipp Sudanov’s EV3 design](https://www.youtube.com/watch?v=1yc62Ku6-4I) follows the [RoboCamp mechanism](https://www.robocamp.eu/en/robotic-egg-decorator-mindstorms-ev3/). See [credits and changes](../../cad/variants/egg-decorator-core/CREDITS.md). The model needs a physical build test. Use the simulator for now.

## Preparation

Use one Education Core Set 45544. Fit the rechargeable pack before attaching the EV3. The socket under inputs 1–4 stays clear. For six AA cells, use the matching lid. With power off and the egg removed, support the frame on its side to open the lid.

| Output | Motor | Cable | Motor targets |
| --- | --- | --- | --- |
| A | Large, turns egg | 35 cm | 0 to 360° per ring |
| B | Medium, lifts pen | 25 cm | 0° raised, 4° toward egg |
| C | Large, swings arm | 25 cm | −12° to +12° |

The cable colours in the pictures distinguish three black leads. Leave the loop at B loose. Check the 12-tooth pinion at step 16. Turn the hub half a tooth pitch to mesh it with the 36-tooth gear.

Practise on a plastic or hard-boiled egg. For the starting pose, centre the fork with the marker upright. Use two elastic bands to hold a fine felt pen against the yellow bars. The illustration assumes a barrel about 6 mm wide and an egg about 54 mm long and 35 mm across. Set the point 1 mm clear of the shell at its closest approach. Turn the egg a full revolution by hand to check. If the egg wobbles, the arm binds or the tip cannot lift free, stop and readjust.

## Patterns

Open [patterns.py](patterns.py) in Brick Studio and switch between Python and Blocks. The short two-dot lesson in the model profile is a separate practice example. The pattern program takes its zero positions from the initial pose.

Use Left and Right to select Stripes, Waves, Zigzag or Dots on the display. Press and release Centre to start. Hold Down to lift the tip and exit at the next check. A forced stop can cut power before the tip rises. Lift it by hand before resetting the starting pose.
