# NXT Camp Bot drawing recipe

Sam Last’s design uses two NXT motors. The EV3 brick sits on the tower with the
lettered ports facing the wheels. See [CREDITS.md](CREDITS.md).

## Drawings

[The plan](plan.json) uses the part numbers of the type-1 rows in
[author.ldr](author.ldr). The rows in `fix` replace the corresponding parts.
Hubs are part of the motors in the tray. In the model they have separate rows
so that they can turn with the axles. Both axles extend about half a hole past
the inner face of the motor hub. The wheel detail shows the deep side facing
outwards.

Run these commands from the repository root with the drawing dependencies in
[DRAWINGS.md](../../../../../DRAWINGS.md).

```sh
d=cad/lessons/geometry/models/nxt-camp-bot
python tools/prepare_drawings.py
python "$d/../buildsteps.py" nxt-camp-bot
sed -i 's|](steps/|](../../../../../studio/guides/lessons/cad-tracked/|g' "$d/BUILD.md"
python "$d/../lead_views.py" nxt-camp-bot
python "$d/../lead_views.py" nxt-camp-bot --check
python "$d/camp_check.py"
python tools/routine-check/battery.py "$d/model.ldr"
python ldraw/check.py "$d"
```

To draw only some steps, add e.g. `--only 28 29 cover` to the drawing command.
Copy the step pictures from `build/nxt-camp-bot` to
`studio/guides/lessons/cad-tracked` and the cover to
`studio/guides/lessons/cad-covers/nxt-camp-bot.png`. Use the chapters from
[public.yml](public.yml) in the NXT Camp Bot entry of
`studio/guides/lessons/ev3lessons.yml`. Keep the credits and licence.

## Cables and battery

The plan describes two black 35 cm cables. B is blue in the pictures and goes
to the left motor. C is orange and goes to the right. The routes pass outside
the bent arms. During a battery change the ends at the EV3 come out first.
Move them to the rear before pulling the wheels and arms off. The motor ends
stay connected.

[The geometry check](camp_check.py) samples the flat cables and plugs, the
turning parts and the moves of the tower, wheels, arms and EV3. The nominal
8 mm charging plug touches the edge of the tower at the entrance. There is no
allowance for production tolerances there. Check the fit with the actual plug
before charging. If it catches, lift the brick as shown in steps 31–35.
