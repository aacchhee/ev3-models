# Sample Lab

Model inspired by Fllcasts.

[Build steps](../../../../../robots/sample-lab/GUIDE.md) · [Parts](../../../../../robots/sample-lab/PARTS.md) · [CAD](model.ldr) · [Credits](SOURCES.md)

Use one 45544. Assemble the second side of the tower separately and fit it to the ties as shown. Keep the deck free under the two eyes. Connect the ultrasonic sensor to 4 with the 50 cm lead.

The centre of each eye is 16 mm from the middle. With the face 183.8 mm above the paper and a 20 mm box on a 12 or 36 mm gauge the nominal gaps are 151.8 and 127.8 mm. Centre the box within 1 mm. For a 152 mm gap the straight footprint from either centre has at least 31 mm to the near edge, about 11 degrees. A sloping or unstable face can spoil the echo. Check the centre and the top with a ruler. Test real echoes before using the readings.

The four 6 mm stops belong on the paper, clear of the 60 mm square. Check all four corners with paper each time. Lift off if any corner touches. A 100 ± 1 g mass under gravity supplies 0.981 ± 0.010 N, approximately 273 ± 3 Pa over a full 60 mm square. That pressure assumes even contact across both faces. Keep the box height within 1 mm, the gauges within 0.25 mm and use smooth, parallel faces. The same lid stays on for every measurement. Only gravity presses on the sample. No motor, clamp or switch is required.

The program measures the echo change between the two blocks. A common sensor offset cancels. A 1.5 mm error at each end could change a 24 mm span by 3 mm. Recheck the low gauge at the end and compare the two measurements for each sample. This is a coarse comparison of foam under load. It cannot certify absolute thickness, detect a steady false echo or correct for hand pressure or foam creep. Check that the samples recover and repeat with their labels exchanged.


## Setup and timing

The sensor shell projects 7.6 mm beyond the left side. Use a flat book at least 10 mm thick with the sensor beyond its edge. Support the grey beam and hold the sensor steady until its axle enters. Lift off the book before fitting the long foot axles.

The two eye centres in the sensor assembly are at x = ±40, y = −40 in local LDraw units. In the tower both project onto z = 0. The midpoint of the front axle is at z = 160. Mark 64 mm forward at right angles to that axle. The box extends 48 mm towards the tower, leaving about 12 mm to the front of the feet. Keep the ruler outside the box footprint.

The first button selects which unloaded height belongs to A. The software rejects estimates under 10 mm or more than 3 mm over the selected free height. This catches a 38 mm false echo from the nominally 16 mm sample. A false echo inside those limits can still pass. Check the ruler and the stops on every trial. The half-second key limit keeps long holds from moving the five-second settling period. Delay in the echo call adds to the 60 ms sample spacing. The seven-second upper bound includes settling and the final pause.
