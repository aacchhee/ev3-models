# Paddle Skiff

[Illustrated steps in four languages](../../../../../robots/paddle-skiff/BUILD.md) · [Kit](kit.md) · [Source](SOURCES.md) · [Python](../../../../../robots/paddle-skiff/PYTHON.md)

## Fit

Look along the runners from the gyro to the EV3. Use B on the left and C on the right. The four tips on the two 9L crossbars support the EV3. The upper two bars come after the four lock pins. The cable clip comes off for service. Release the plugs at the EV3 only, then lift the EV3 with the two clip pins still attached. The AA lid and the rechargeable pack both fit the gap. Charge under ports 1–4 without taking anything off. The mini USB socket above the left motor now has a straight approach for a 16 × 12 mm grip 40 mm long.

The 40-tooth gears serve as keyed carriers. They mesh with nothing. Each motor turns just its own paddles. The two red feet on each wheel stand one above the other at the start. The arms start 52 mm out from the centre plane, outside the tips of the two transverse axles at 48 mm. The three flat leads stay inside the arm sweep. Seat the 8L axle flush with the outer bush. The inner bush rests at the gear, with three holes of axle in the motor. Reset the feet by hand with power off.

## Turn

Use only a dry, flat surface. The thin strip provides grip at the driving feet. Keep it away from the black sliding shoes. With a hub height of about 52 mm and shoe contact 44 mm below the axle at 120 mm ahead, the body pitch starts near 4°. At 30° rotation of a foot, the vertical drop from the upright position is about 6.4 mm. The orthogonal blue foot remains above the floor during a normal heading exercise.

The model in check_heading.py treats the rounded end as a 4 mm radius on a 48 mm arm. It uses a 56–64 mm half track, ±5° starting pitch allowance, a 170 rpm reference, 6.4–9.2 V, 0–25% slip, an additional 0–32% pulse travel reduction for load and acceleration, 0–1.5° lost motion on reversal, ±5° initial heading offsets and up to 1° of sensor drift in either direction per 24 intervals (1.125° in 27 intervals). The 13,122 cases include 0, 40 and 100 ms of delay per pulse. They return within 28 readings, with peak shaft travel 30.2° and final error below 3.5° including quantisation and drift. At 200 mm that is about 12 mm either side of centre. Check both shafts for 16° of travel without a 2° improvement. Stop on six unproductive attempts or a 4° increase in error.

These estimates assume the shoes slide freely. For a front load fraction of 0.30, shoe friction 0.25 and paddle grip 0.55, front resistance about the yaw axis is about 0.009 N m per newton of weight. Available drive traction at the narrowest track gives about 0.022 N m per newton. At a front fraction of 0.40 these become 0.012 and 0.018. Binding shoes, smooth paddles on a bare floor or excessive motor dead band can defeat the correction. Check the real turn against the paper marks. Stop if the band lifts or a foot jams.

## Drawings and offline checks

Use the repository's pinned LDraw archive and drawing setup. From the repository root run

```sh
d=cad/chassis/geometry/models/fll-747
python tools/prepare_drawings.py
python cad/step_plan.py "$d"
python "$d/check_fit.py"
python "$d/battery.py" build/vehicles/paddle-skiff/battery
python cad/vehicles/generate.py paddle-skiff --images
python cad/vehicles/generate.py paddle-skiff --check --visibility
```

The model and plan are the inputs. The service views live in robots/paddle-skiff/battery. Install inspected service views before regenerating the reader. Run check_heading.py in the offline Brick Studio environment. Use the guide's programs only on this build.
