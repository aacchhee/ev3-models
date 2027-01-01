# Twin Trail

[Illustrated build](../../../../../robots/twin-trail/BUILD.md) · [Kit](kit.md) · [Origin](SOURCES.md) · [Program](../../../../../robots/twin-trail/PYTHON.md)

## Fit

With the skis ahead, A is the medium steering motor and B drives both tracks. The left-hand 35 cm lead rises above the belt. Both leads disconnect at the EV3. Hold the two crossbars and lift the brick off its pins for the cover. The charger can stay accessible on the frame. Disconnect USB before driving.

Prepare each flexible loop on the table and slide both sprockets on together. Ten teeth give a 12 mm pitch and about 120 mm of progress per turn before slip. The 72 mm centres take six pitches along each straight run. The two half wraps together take ten more. Align both axle crosses first. If a loop fits only one axle, ease the sprockets towards each other, lift the links off the teeth and align both crosses again. The belt edge is nominally 0.8 mm beyond the motor and the 11L beams. Allow no sideways wobble that makes it rub. The tooth and link meshes in LDraw overlap locally. Check the actual engagement, tension and side clearance by turning the full loop by hand with power off.

Each ski has a pivot on a tan pin, stops in front of and behind its leg and a tyre outside. Keep the rubber in the pulley groove. On hard ground the tyre reaches 3.6 mm below the level runner. The two independent rollers are the steering contacts. Both must turn without rubbing. Short 5L legs keep the deck at about 1.8° on the rollers. Across the 76 mm roller span the height difference at 8° lock is about 0.33 mm. Check contact with paper under each tyre. The 20° clearance exercise is by hand only.

## Turning

The rear tracks scrub a little in every bend. A 198 mm wheelbase and 8° of lock give an ideal radius of 1.41 m. The track centres are 80 mm apart, so the inner and outer treads each slip about 2.8% relative to the centre. The short rear contact and the hard plastic tread on a smooth dry surface matter. Carpet or rubber matting can stop the turn.

For a conservative force check, let the front carry 30% of the weight and put the other 70% on the rear contacts. At a tyre friction coefficient of 0.45, front steering moment per newton of total weight can reach 0.30 × 0.45 × 198 = 26.7 N mm. For sliding plastic at 0.30 and a 45 mm effective rear lever including the contact length, the opposing limit is 9.5 N mm per newton. At a total mass of 1 kg the extreme rear force at the 19.4 mm pitch radius would require 0.040 N m. These are assumptions for a smooth floor. Compare the two directions with the drift on a straight push. If both rollers slide sideways the model has missed its goal.

The 140 ms B and A pulses share a start. A motor can start up to 0.1 s late, so one pulse steers 2 to 6°. The program accepts 6 to 12° in a bend and up to 3° straight ahead. Between corrections B runs for 460 ms with A braked. The program measures the actual encoder positions and checks the hold in each bend. Yaw and forward progress are external observations. Neither can be inferred from the shaft alone.

Run check_fit.py and check_turn.py with the model root and ev3-libs on the Python path. The latter replays the actual program for six steering increments of 1.8–6.3°, three voltage cases from 6.4 to 9.2 V and 75–100% drive response. The floor model allows up to 25% slip, 1.5° steering play, 35% turning loss and 0.4° drift per 100 mm in either direction. The 864 combinations give opposite arcs of 1.06–13.81° and 253–739 mm forward travel. Each arc exceeds twice the assumed drift over the same distance. The smallest is hard to see. Mark the floor next to the front and rear at the first change of steering. Eleven injected faults finish without reverse. These include stalled, reversed and excessive B travel in the last interval. A medium and large motor swap stops before any powered move. Reversed B counts stop the exercise before A moves. The program leaves existing measurements alone. Actual load, grip, speed regulation and backlash still need a floor trial.

## Drawings

Use cad/vehicles/generate.py twin-trail --images from the repository root. The plan uses the numbered placements in model.ldr. For the six service pictures run battery.py with the output folder as its argument. Copy the web images to the robot battery folder before rebuilding the complete guide.
