# Egg Decorator Core

The program [patterns.py](patterns.py) draws four patterns. The machine follows [Filipp Sudanov’s EV3 design](https://www.youtube.com/watch?v=1yc62Ku6-4I) and the [RoboCamp mechanism](https://www.robocamp.eu/en/robotic-egg-decorator-mindstorms-ev3/). The program is our own. See [credits and changes](../../cad/variants/egg-decorator-core/CREDITS.md).

It passed simulator tests as Python and as Blocks. Nobody has tried it on a built machine yet, so watch the first drawing closely.

| Output | Motor | Cable | Motor degrees | Movement |
| --- | --- | --- | --- | --- |
| A | Large, turns the egg | 35 cm | 0 to 364 per line | one turn and a little more |
| B | Medium, lifts the pen | 25 cm | 12 up, −4 on the egg | tip about 5 mm above the shell |
| C | Large, swings the arm | 25 cm | −36 to 36 | tip about 8 mm to each side |

The port letters stand together at the top of the program. To use other sockets, change them there in Python. In Blocks, every motor block has its own letter, so change it on each block that uses that motor.

## Before every start

Practise on a plastic or hard-boiled egg, 50 to 57 mm long. Use a round felt pen, 8 to 15 mm thick, and two rubber bands.

1. Turn the arm by hand until the pen stands upright over the middle of the egg.
2. Let the tip just touch the shell. Slide the pen, or lower the lifted pen by hand after an earlier run.
3. Turn the egg once by hand. If it wobbles, fit it again.

The program takes this position as zero. It moves nothing until you press the centre button.

## Buttons

| Button | In the menu | While drawing |
| --- | --- | --- |
| Left, right | choose Stripes, Waves, Zigzag or Dots | |
| Centre | draw the pattern | |
| Down | | hold it to lift the pen, centre the arm and return to the menu |
| Back | end the program, the pen is already up | avoid it, the motors stop at once and the pen stays on the egg |

If the program or the battery stops in the middle of a drawing, lift the pen by hand and start again with the three steps above.

## The patterns

- **Stripes** · five rings, about 4 mm apart
- **Waves** · four soft waves around the egg
- **Zigzag** · six sharp teeth around the egg
- **Dots** · three rows of twelve dots, the middle row between the others

Small and large eggs change the distances slightly. The short lesson in the model profile draws only three dots and is a separate exercise.
