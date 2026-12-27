"""WYTCH3. Unpowered adaptation of the 97-page photographic guide. See CREDITS.md."""
from math import radians, sin, cos, acos, atan2, degrees, hypot
from pathlib import Path

ROOT = Path(__file__).parent
lines = [
    "0 WYTCH3 - unpowered adaptation, see CREDITS.md and the four-language guide.",
    "0 Name: model.ldr",
    "0 Author: Brick Studio after Ahmad Sahar and Philippe Hurbain",
    "0 !LICENSE CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/",
    "0 // Original design by Ahmad Sahar (Tomafuwi Productions), EV3Lessons.com",
    "0 // https://ev3lessons.com/RobotDesigns/instructions/wytch3.pdf",
    "0 // Adapted base by Philippe Hurbain [Philo], CC BY 2.0, see ../tracked-base/chassis.ldr",
    "0 // https://library.ldraw.org/omr/sets/1018",
]
lines.extend("""0 // Join the two small grey frames with the central connector. Insert four black pins on each side.
1 71 0 0 80 1 0 0 0 1 0 0 0 1 64179.dat
1 71 0 0 0 0 -1 0 1 0 0 0 0 1 48989.dat
1 71 0 0 -80 1 0 0 0 1 0 0 0 1 64179.dat
1 0 -50 0 40 1 0 0 0 1 0 0 0 1 2780.dat
1 0 -50 0 80 1 0 0 0 1 0 0 0 1 2780.dat
1 0 -50 0 -40 1 0 0 0 1 0 0 0 1 2780.dat
1 0 -50 0 -80 1 0 0 0 1 0 0 0 1 2780.dat
1 0 50 0 80 1 0 0 0 1 0 0 0 1 2780.dat
1 0 50 0 40 1 0 0 0 1 0 0 0 1 2780.dat
1 0 50 0 -40 1 0 0 0 1 0 0 0 1 2780.dat
1 0 50 0 -80 1 0 0 0 1 0 0 0 1 2780.dat
0 STEP
0 // Bridge the end frames with four double connectors.
1 71 100 0 0 1 0 0 0 1 0 0 0 1 64178.dat
1 71 -100 0 0 1 0 0 0 1 0 0 0 1 64178.dat
1 71 100 0 40 0 -1 0 1 0 0 0 0 1 48989.dat
1 71 100 0 -40 0 -1 0 1 0 0 0 0 1 48989.dat
1 71 -100 0 40 0 -1 0 1 0 0 0 0 1 48989.dat
1 71 -100 0 -40 0 -1 0 1 0 0 0 0 1 48989.dat
0 STEP
0 // Seat the first large motor and add the four upright pins for the brick.
1 15 -160 0 140 0 0 -1 0 1 0 1 0 0 95658.dat
1 4 20 0 120 0 0 -1 0 1 0 1 0 0 32054.dat
1 4 -20 0 120 0 0 -1 0 1 0 1 0 0 32054.dat
1 0 -120 -10 40 0 0 -1 1 0 0 0 -1 0 2780.dat
1 0 -120 -10 -40 0 0 -1 1 0 0 0 -1 0 2780.dat
1 0 120 -10 40 0 0 -1 1 0 0 0 -1 0 2780.dat
1 0 120 -10 -40 0 0 -1 1 0 0 0 -1 0 2780.dat
0 STEP
0 // Seat the other large motor. Align the EV3 with the four pins.
1 4 20 0 -120 0 0 -1 0 -1 0 -1 0 0 32054.dat
1 4 -20 0 -120 0 0 -1 0 -1 0 -1 0 0 32054.dat
1 15 -160 0 -140 0 0 -1 0 1 0 1 0 0 95658.dat
1 15 0 -100 0 0 0 1 0 1 0 -1 0 0 95646c01.dat
0 STEP
0 // Left track. Pin two short beams to the long rail.
1 0 -40 0 -260 0 0 -1 -1 0 0 0 1 0 41239.dat
1 0 60 0 -250 0 0 -1 0 1 0 1 0 0 2780.dat
1 0 -140 0 -250 0 0 -1 0 1 0 1 0 0 2780.dat
1 1 20 0 -240 0 0 -1 0 1 0 1 0 0 6558.dat
1 0 80 0 -240 0 0 -1 1 0 0 0 -1 0 32523.dat
1 0 -160 0 -240 0 0 -1 1 0 0 0 -1 0 32523.dat
0 STEP
0 // Insert the two long axles. Fit one rim, a half bush and the two black spacers.
1 72 -160 0 -190 0 0 -1 0 -1 0 -1 0 0 55013.dat
1 0 -160 0 -220 0 1 0 1 0 0 0 0 -1 56145.dat
1 14 -160 0 -195 0 1 0 1 0 0 0 0 -1 32123b.dat
1 0 0 0 -240 0 0 1 1 0 0 0 1 0 74695.dat
1 0 0 0 -220 0 0 1 1 0 0 0 1 0 74695.dat
1 72 0 0 -190 0 0 -1 0 -1 0 -1 0 0 55013.dat
0 STEP
0 // Fit the third black spacer. Seat both large gears on the middle axle with the red bush between them.
1 0 0 0 -200 0 0 1 1 0 0 0 1 0 74695.dat
1 0 20 0 -190 0 0 1 0 1 0 -1 0 0 2780.dat
1 71 -60 0 -220 0 0 1 0 1 0 -1 0 0 32073.dat
1 0 -60 0 -240 0 -1 0 -1 0 0 0 0 -1 32498.dat
1 4 -60 0 -220 0 -1 0 -1 0 0 0 0 -1 3713.dat
1 0 -60 0 -200 0 -1 0 -1 0 0 0 0 -1 32498.dat
0 STEP
0 // Insert the remaining grey axle and half bush. Seat the second rim.
1 71 80 0 -220 0 0 1 0 1 0 -1 0 0 32073.dat
1 14 80 0 -195 0 1 0 1 0 0 0 0 -1 32123b.dat
1 0 80 0 -220 0 1 0 1 0 0 0 0 -1 56145.dat
0 STEP
0 // Close the second rail. Stretch one rubber belt over the rims and gears. Fit the track to the motor.
1 0 -40 0 -180 0 0 -1 -1 0 0 0 1 0 41239.dat
1 0 -20 0 -170 0 0 -1 0 1 0 1 0 0 2780.dat
0 // One continuous rubber tread (36 segments).
1 256 80 0 -220 -1 0 0 0 1 0 0 0 -1 53992k02.dat
1 256 80 0 -220 -0.866 -0.5 0 -0.5 0.866 0 0 0 -1 53992k02.dat
1 256 80 0 -220 -0.5 -0.866 0 -0.866 0.5 0 0 0 -1 53992k02.dat
1 256 80 0 -220 0 -1 0 -1 0 0 0 0 -1 53992k02.dat
1 256 80 0 -220 0.5 -0.866 0 -0.866 -0.5 0 0 0 -1 53992k02.dat
1 256 80 0 -220 0.866 -0.5 0 -0.5 -0.866 0 0 0 -1 53992k02.dat
1 256 -160 0 -220 1 0 0 0 -1 0 0 0 -1 53992k02.dat
1 256 -160 0 -220 0.866 0.5 0 0.5 -0.866 0 0 0 -1 53992k02.dat
1 256 -160 0 -220 0.5 0.866 0 0.866 -0.5 0 0 0 -1 53992k02.dat
1 256 -160 0 -220 0 1 0 1 0 0 0 0 -1 53992k02.dat
1 256 -160 0 -220 -0.5 0.866 0 0.866 0.5 0 0 0 -1 53992k02.dat
1 256 -160 0 -220 -0.866 0.5 0 0.5 0.866 0 0 0 -1 53992k02.dat
1 256 -145.727 -1.36267 -220 -1.00371 0.111469 0 0.112584 0.993768 0 0 0 -1 53992k01.dat
1 256 -125.653 -3.61434 -220 -1.00371 0.111469 0 0.112584 0.993768 0 0 0 -1 53992k01.dat
1 256 -105.579 -5.86601 -220 -1.00371 0.111469 0 0.112584 0.993768 0 0 0 -1 53992k01.dat
1 256 -85.5049 -8.11768 -220 -1.00371 0.111469 0 0.112584 0.993768 0 0 0 -1 53992k01.dat
1 256 -70 -9 -220 -1 0 0 0 1 0 0 0 -1 53992k01.dat
1 256 -50 -9 -220 -1 0 0 0 1 0 0 0 -1 53992k01.dat
1 256 -13.4933 -6.92252 -220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
1 256 6.64982 -5.40795 -220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
1 256 26.793 -3.89338 -220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
1 256 46.9361 -2.37881 -220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
1 256 67.0792 -0.864242 -220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
1 256 -33.437 -8.4221 -220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
1 256 -145.727 1.36267 -220 -1.00371 0.111469 0 -0.112584 -0.993768 0 0 0 1 53992k01.dat
1 256 -125.653 3.61434 -220 -1.00371 0.111469 0 -0.112584 -0.993768 0 0 0 1 53992k01.dat
1 256 -105.579 5.86601 -220 -1.00371 0.111469 0 -0.112584 -0.993768 0 0 0 1 53992k01.dat
1 256 -85.5049 8.11768 -220 -1.00371 0.111469 0 -0.112584 -0.993768 0 0 0 1 53992k01.dat
1 256 -70 9 -220 -1 0 0 0 -1 0 0 0 1 53992k01.dat
1 256 -50 9 -220 -1 0 0 0 -1 0 0 0 1 53992k01.dat
1 256 -13.4933 6.92252 -220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
1 256 6.64982 5.40795 -220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
1 256 26.793 3.89338 -220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
1 256 46.9361 2.37881 -220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
1 256 67.0792 0.864242 -220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
1 256 -33.437 8.4221 -220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
0 STEP
0 // Right track. Pin two short beams to the long rail.
1 0 -40 0 260 0 0 -1 1 0 0 0 -1 0 41239.dat
1 0 60 0 250 0 0 -1 0 -1 0 -1 0 0 2780.dat
1 0 -140 0 250 0 0 -1 0 -1 0 -1 0 0 2780.dat
1 1 20 0 240 0 0 -1 0 -1 0 -1 0 0 6558.dat
1 0 80 0 240 0 0 -1 -1 0 0 0 1 0 32523.dat
1 0 -160 0 240 0 0 -1 -1 0 0 0 1 0 32523.dat
0 STEP
0 // Insert the two long axles. Fit one rim, a half bush and the two black spacers.
1 72 -160 0 190 0 0 -1 0 1 0 1 0 0 55013.dat
1 0 -160 0 220 0 1 0 -1 0 0 0 0 1 56145.dat
1 14 -160 0 195 0 1 0 -1 0 0 0 0 1 32123b.dat
1 0 0 0 240 0 0 1 -1 0 0 0 -1 0 74695.dat
1 0 0 0 220 0 0 1 -1 0 0 0 -1 0 74695.dat
1 72 0 0 190 0 0 -1 0 1 0 1 0 0 55013.dat
0 STEP
0 // Fit the third black spacer. Seat both large gears on the middle axle with the red bush between them.
1 0 0 0 200 0 0 1 -1 0 0 0 -1 0 74695.dat
1 0 20 0 190 0 0 1 0 -1 0 1 0 0 2780.dat
1 71 -60 0 220 0 0 1 0 -1 0 1 0 0 32073.dat
1 0 -60 0 240 0 -1 0 1 0 0 0 0 1 32498.dat
1 4 -60 0 220 0 -1 0 1 0 0 0 0 1 3713.dat
1 0 -60 0 200 0 -1 0 1 0 0 0 0 1 32498.dat
0 STEP
0 // Insert the remaining grey axle and half bush. Seat the second rim.
1 71 80 0 220 0 0 1 0 -1 0 1 0 0 32073.dat
1 14 80 0 195 0 1 0 -1 0 0 0 0 1 32123b.dat
1 0 80 0 220 0 1 0 -1 0 0 0 0 1 56145.dat
0 STEP
0 // Close the second rail. Stretch one rubber belt over the rims and gears. Fit the track to the motor.
1 0 -40 0 180 0 0 -1 1 0 0 0 -1 0 41239.dat
1 0 -20 0 170 0 0 -1 0 -1 0 -1 0 0 2780.dat
0 // One continuous rubber tread (36 segments).
1 256 80 0 220 -1 0 0 0 -1 0 0 0 1 53992k02.dat
1 256 80 0 220 -0.866 -0.5 0 0.5 -0.866 0 0 0 1 53992k02.dat
1 256 80 0 220 -0.5 -0.866 0 0.866 -0.5 0 0 0 1 53992k02.dat
1 256 80 0 220 0 -1 0 1 0 0 0 0 1 53992k02.dat
1 256 80 0 220 0.5 -0.866 0 0.866 0.5 0 0 0 1 53992k02.dat
1 256 80 0 220 0.866 -0.5 0 0.5 0.866 0 0 0 1 53992k02.dat
1 256 -160 0 220 1 0 0 0 1 0 0 0 1 53992k02.dat
1 256 -160 0 220 0.866 0.5 0 -0.5 0.866 0 0 0 1 53992k02.dat
1 256 -160 0 220 0.5 0.866 0 -0.866 0.5 0 0 0 1 53992k02.dat
1 256 -160 0 220 0 1 0 -1 0 0 0 0 1 53992k02.dat
1 256 -160 0 220 -0.5 0.866 0 -0.866 -0.5 0 0 0 1 53992k02.dat
1 256 -160 0 220 -0.866 0.5 0 -0.5 -0.866 0 0 0 1 53992k02.dat
1 256 -145.727 1.36267 220 -1.00371 0.111469 0 -0.112584 -0.993768 0 0 0 1 53992k01.dat
1 256 -125.653 3.61434 220 -1.00371 0.111469 0 -0.112584 -0.993768 0 0 0 1 53992k01.dat
1 256 -105.579 5.86601 220 -1.00371 0.111469 0 -0.112584 -0.993768 0 0 0 1 53992k01.dat
1 256 -85.5049 8.11768 220 -1.00371 0.111469 0 -0.112584 -0.993768 0 0 0 1 53992k01.dat
1 256 -70 9 220 -1 0 0 0 -1 0 0 0 1 53992k01.dat
1 256 -50 9 220 -1 0 0 0 -1 0 0 0 1 53992k01.dat
1 256 -13.4933 6.92252 220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
1 256 6.64982 5.40795 220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
1 256 26.793 3.89338 220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
1 256 46.9361 2.37881 220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
1 256 67.0792 0.864242 220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
1 256 -33.437 8.4221 220 -1.00716 -0.074979 0 0.075729 -0.997185 0 0 0 1 53992k01.dat
1 256 -145.727 -1.36267 220 -1.00371 0.111469 0 0.112584 0.993768 0 0 0 -1 53992k01.dat
1 256 -125.653 -3.61434 220 -1.00371 0.111469 0 0.112584 0.993768 0 0 0 -1 53992k01.dat
1 256 -105.579 -5.86601 220 -1.00371 0.111469 0 0.112584 0.993768 0 0 0 -1 53992k01.dat
1 256 -85.5049 -8.11768 220 -1.00371 0.111469 0 0.112584 0.993768 0 0 0 -1 53992k01.dat
1 256 -70 -9 220 -1 0 0 0 1 0 0 0 -1 53992k01.dat
1 256 -50 -9 220 -1 0 0 0 1 0 0 0 -1 53992k01.dat
1 256 -13.4933 -6.92252 220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
1 256 6.64982 -5.40795 220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
1 256 26.793 -3.89338 220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
1 256 46.9361 -2.37881 220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
1 256 67.0792 -0.864242 220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
1 256 -33.437 -8.4221 220 -1.00716 -0.074979 0 -0.075729 0.997185 0 0 0 -1 53992k01.dat
0 STEP
0 // Place the two red pins above the drive motors.
1 4 -120 -60 -140 0 0.988 0.156 0 -0.156 0.988 1 0 0 32054.dat
1 4 -120 -60 140 0 -0.988 -0.156 0 -0.156 0.988 -1 0 0 32054.dat
0 STEP
0 // Thread a grey axle through the medium motor and attach the first pair of red angled connectors.
1 15 -266 -148 0 0 0 1 0 1 0 -1 0 0 99455.dat
1 71 -216 -108 0 0 0 1 0 1 0 -1 0 0 32073.dat
1 1 -196 -108 30 0 0 -1 0 1 0 1 0 0 43093.dat
1 1 -196 -108 -30 0 0 -1 0 -1 0 -1 0 0 43093.dat
1 4 -196 -108 60 0 -1 0 -1 0 0 0 0 -1 32034.dat
1 4 -196 -108 -60 0 -1 0 -1 0 0 0 0 -1 32034.dat
1 0 -196 -118 -60 0 -1 0 -1 0 0 0 0 -1 2780.dat
1 0 -196 -118 60 0 -1 0 -1 0 0 0 0 -1 2780.dat
1 1 -196 -108 90 0 1 0 0 0 -1 -1 0 0 43093.dat
1 1 -196 -108 -90 0 1 0 0 0 1 1 0 0 43093.dat
0 STEP
0 // Mirror the connectors and add the outer blue axle pins.
1 4 -216 -108 60 0 -1 0 -1 0 0 0 0 -1 32034.dat
1 4 -216 -108 -60 0 -1 0 -1 0 0 0 0 -1 32034.dat
1 0 -216 -118 -60 0 -1 0 -1 0 0 0 0 -1 2780.dat
1 0 -216 -118 60 0 -1 0 -1 0 0 0 0 -1 2780.dat
1 1 -216 -108 90 0 1 0 0 0 -1 -1 0 0 43093.dat
1 1 -216 -108 -90 0 1 0 0 0 1 1 0 0 43093.dat
0 STEP
0 // Thread the cross axle through the red bushes and the two axle joiners.
1 71 -236 -108 0 0 0 -1 0 1 0 1 0 0 44294.dat
1 4 -236 -108 -40 -1 0 0 0 1 0 0 0 -1 3713.dat
1 4 -236 -108 40 1 0 0 0 1 0 0 0 1 3713.dat
1 4 -236 -108 -70 1 0 0 0 1 0 0 0 1 59443.dat
1 4 -236 -108 70 1 0 0 0 1 0 0 0 1 59443.dat
0 STEP
0 // Add the bent supports and white teeth at each end.
1 71 -236 -108 -100 0 0 -1 0 1 0 1 0 0 4519.dat
1 71 -236 -108 100 0 0 -1 0 1 0 1 0 0 4519.dat
1 0 -236 -108 -100 0 0 1 1 0 0 0 1 0 32348.dat
1 0 -236 -108 100 0 0 1 1 0 0 0 1 0 32348.dat
1 0 -152 -76 -110 0 0 1 0 -1 0 1 0 0 2780.dat
1 0 -152 -76 110 0 0 1 0 -1 0 1 0 0 2780.dat
1 15 -236 -108 -120 0 0 -1 -1 0 0 0 1 0 41669.dat
1 15 -236 -108 120 0 0 -1 1 0 0 0 -1 0 41669.dat
0 STEP
0 // Brace the motor and fit it to the chassis.
1 0 -80 -60 -120 0 0 -1 -1 0 0 0 1 0 32348.dat
1 1 -176 -108 -110 0 0.8 -0.6 0 -0.6 -0.8 -1 0 0 43093.dat
1 0 -80 -60 120 0 0 -1 -1 0 0 0 1 0 32348.dat
1 1 -176 -108 110 0 0.8 0.6 0 -0.6 0.8 1 0 0 43093.dat
0 STEP
0 // Seat the two retaining axles and red bushes.
1 28 -80 -60 -142 0 0 1 0 1 0 -1 0 0 6587.dat
1 4 -80 -60 -160 0 1 0 -1 0 0 0 0 1 3713.dat
1 4 -80 -60 160 0 -1 0 -1 0 0 0 0 -1 3713.dat
1 28 -80 -60 142 0 0 -1 0 1 0 1 0 0 6587.dat
0 STEP
0 // Build the rear sensor bracket around its transverse axle.
1 0 220 -60 20 0 0 -1 1 0 0 0 -1 0 32140.dat
1 71 220 -60 0 0 -1 0 0 0 1 -1 0 0 4519.dat
1 1 200 -60 0 0 -1 0 0 0 1 -1 0 0 6558.dat
1 1 160 -60 0 0 -1 0 0 0 1 -1 0 0 6558.dat
0 STEP
0 // Seat the infrared sensor facing away from the medium motor and attach the bracket.
1 0 160 -40 0 -1 0 0 0 0 -1 0 -1 0 74695.dat
1 15 220 -60 0 0 0 -1 0 1 0 1 0 0 95654.dat
1 0 220 -60 -20 0 0 -1 1 0 0 0 -1 0 32140.dat
1 71 160 -40 0 0 0 -1 0 1 0 1 0 0 32073.dat
1 4 160 -20 40 0 0 -1 0 1 0 1 0 0 42003.dat
1 4 160 -20 -40 0 0 -1 0 1 0 1 0 0 42003.dat
1 4 160 0 -40 -1 0 0 0 1 0 0 0 -1 32054.dat
1 4 160 0 40 -1 0 0 0 1 0 0 0 -1 32054.dat""".splitlines())
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
B, R, G, W, U = 0, 4, 71, 15, 1
sides = [-1, 1]


def scale(a, p):
    return tuple(a*v for v in p)


def add(p, *points):
    return tuple(sum(v) for v in zip(p, *points))


def cross(x, y):
    return (x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2], x[0]*y[1]-x[1]*y[0])


def vec(a):
    return cos(radians(a)), sin(radians(a)), 0


def part(pid, colour, p, x=X, y=Y):
    z = cross(x, y)
    for v in x, y, z:
        if abs(sum(k*k for k in v)-1)>1e-6:
            raise ValueError((pid, v))
    values = (*p, *(a for row in zip(x,y,z) for a in row))
    lines.append("1 "+str(colour)+" "+" ".join(format(round(v,6)+0, ".8g") for v in values)+f" {pid}.dat")


def along(pid, colour, p, direction, normal=Z):
    part(pid, colour, p, cross(normal, direction), normal)


def rod(pid, colour, p, axis=Z):
    part(pid, colour, p, axis, Y if axis != Y else Z)


def beam(length, p, angle=0, col=B, normal=Z):
    along({2:60483,3:32523,5:32316,7:32524,9:40490,11:32525,13:41239,15:32278}[length],
          col, p, vec(angle), normal)


def stage(text):
    lines.extend(["0 STEP", "0 // " + text])


# Lower axle enters 99455 from its front face at x=-266. Its side sockets are 2L apart.
stage("3-4. Fit the red 2L axle and pulley. Put a pin in each high and low motor hole.")
rod(32062,R,(-266,-148,0),X)
along("4185a",G,(-271,-148,0),X,Y)
for s in sides:
    for y in (-168,-128):
        rod(2780,B,(-256,y,s*30))



# The shaft stop occupies the 2-LDU counterbore at the inboard end of the second eye.
stage('5-7. Slide the two grey bearings onto the 4L stopped axle from the handle end.')
for x in (-256,-236):
    part(87082,G,(x,-228,0),Z,X)
rod(87083,72,(-266,-228,0),X)
stage('5-7. Slide the first pulley against the front eye.')
along('4185a',G,(-271,-228,0),X,Y)
stage('5-7. Hold the top axle four pitches above the lower one. Loop the band around both grooves.')
part("belt4544143",R,(-271,-228,0))
stage('5-7. Fit the second disc outside the band.')
along('4185a',G,(-281,-228,0),X,Y)
for x,start in [(-291,0),(-301,180)]:
    stage('5-7 adapted. Seat three blades on the outer keys of a thin rotor.')
    along(44374,G,(x,-228,0),(0,-1 if start==0 else 1,0),X)
    for offset in (0,120,240):
        a=radians(start+offset)
        radial=(0,-cos(a),-sin(a))
        tangent=(0,-sin(a),cos(a))
        seat=add((x+15,-228,0),scale(40,radial))
        part('98568p02',R,seat,tangent,radial)
    stage('6-7 adapted. Lock each root with a half bush and fit the rotor to the shaft.')
    for offset in (0,120,240):
        a=radians(start+offset)
        radial=(0,-cos(a),-sin(a))
        tangent=(0,-sin(a),cos(a))
        seat=add((x+10,-228,0),scale(40,radial))
        part('32123a',14,seat,tangent,radial)

stage("7. Put one 3L beam on either side of the front eye. Insert a pair of black pins.")
for s in sides:
    beam(3,(-256,-208,20*s),90)
    rod(2780,B,(-256,-208,30*s))
stage("7. Use both long pins at the end of the first 15L beam to attach the near T.")
beam(15,(-76,-228,0))
for x in (-216,-196):
    rod(6558,U,(x,-228,0))
along(60484,B,(-216,-188,-20),scale(-1,Y),Z)
stage("7-8. Add the far T. Its last crossbar hole receives the second grey eye pin.")
along(60484,B,(-216,-188,20),scale(-1,Y),Z)
for s,page in ((-1,8),(1,9)):
    stage(f"{page}. Put black pins in the second long-arm hole from the corner and the free short tip.")
    rod(2780,B,(-256,-188,30*s))
    rod(2780,B,(-216,-208,30*s))
    stage(f"{page+1}. Seat this 3x5 L against the T, the 3L beam and the two matching motor pins.")
    part(32526,B,(-256,-128,40*s),X,Z)
stage("11-13. Put two long pins at the ends of a 7L beam and a third at the far end of the 15L beam.")
beam(7,(-116,-228,-20))
for x in (-176,-56,64):
    rod(6558,U,(x,-228,0))
stage("14. Cover the two pins with the second 7L beam.")
beam(7,(-116,-228,20))
stage("15-16. Start the first outside 15L beam immediately after the 7L.")
beam(15,(104,-228,-20))
for x in (-36,84,244):
    rod(6558,U,(x,-228,0))
stage("17-18. Butt the second centre 15L beam against the end of the first one.")
beam(15,(224,-228,0))
stage("19. Close the four-pin splice with the remaining outside 15L beam.")
beam(15,(104,-228,20))

# WYTCH3 pp.20-39
# Two handle sockets 5 pitches apart, a 3-pitch link from hip to lower pin,
# 4.6 longitudinal + .8 normal from the short arm pivot to the shared hip.
ax,ay=-76,-228
rx=(4.6**2+.8**2+5**2-3**2)/10
ry=-(4.6**2+.8**2-rx**2)**.5
theta=degrees(atan2(ry,rx)-atan2(.8,4.6))
legAngle=degrees(atan2(-ry,5-rx))
u,v=vec(theta),vec(theta+90)
f,dn=vec(legAngle-90),vec(legAngle)
hip=(ax+20*rx,ay+20*ry,0)
def up(x,y,z):return add(hip,scale(x*20,u),scale(y*20,v),(0,0,z*20))
def leg(x,y,z):return add(hip,scale(x*20,f),scale(y*20,dn),(0,0,z*20))
stage('20-21. The long centre beam has a single empty hole between long pins.')
part(32009,B,up(11,0,0),scale(-1,v),scale(-1,Z))
for k in (6,8): rod(6558,U,up(k,0,0))
stage('22. Slide both 9L rails over holes 1 and 3, leaving their ends free.')
for s in sides:beam(9,up(4,0,s),theta)
for s in sides:
    stage('23-24. Join a bent outer rail to the second 9L hole and the penultimate 7L hole.')
    part(32271,B,up(2,0,s*2),scale(-1,v),Z)
    rod(2780,B,up(1,0,1.5*s))
    rod(2780,B,(ax,ay,s*30))
for s in sides:
    stage(('25-27' if s<0 else '30-32')+'. Fit the small L corner and the centre mounting pin to the 5L beam.')
    beam(5,leg(0,3,2*s),legAngle)
    part(32140,B,leg(-3,5,3*s),scale(-1,dn),scale(-1,Z))
    rod(2780,B,leg(0,5,2.5*s))
    rod(2780,B,leg(0,4,2.5*s))
    rod(2780,B,leg(0,3,1.5*s))
    stage(('28-29' if s<0 else '33-34')+'. Fit the 3L hip axle and twin pins before closing the knee.')
    part(32009,B,leg(0,4,3*s),scale(-1,dn),scale(-1,Z))
    for q in (1,2): rod(2780,B,leg(0,q,2.5*s))
    part(4519,G,leg(0,0,2*s),Z,dn)
    stage(('25-28' if s<0 else '30-33')+'. Start the two opposed blue pins in the 3-hole red piece. Place the elbow on the outer key.')
    def shoe(x,y,z):return add(leg(-8,4,z*s),(x*20,y*20,0))
    part(42003,R,shoe(1,0,4),Y,scale(-1,X))
    part(43093,U,shoe(0,0,3.5),scale(-s,Z),f)
    part(43093,U,shoe(1,0,4.5),scale(s,Z),Y)
    part(6536,R,shoe(1,0,5),Z,Y)
    stage(('27-29' if s<0 else '32-34')+'. Join the tooth and the free key to the twin block. Slide the red axle through the elbow and into the block. Fit at the ankle.')
    part(32291,R,shoe(2.5,1,5),X,scale(-s,Z))
    for q in (2,3):part(43093,U,shoe(q,.5,4),scale(-1,Y),X)
    part(41669,R,shoe(3,0,4),Z,Y)
    rod(32062,R,shoe(2,1,5),X)
for s in sides:
    stage(('35-36' if s<0 else '37-39')+' adapted. Pivot the 3L beam on the second round hole of the straight lower leg. Fit the two ball pins and clip both ends of the 9L link.')
    # Additional 3L rocker. Solve exact circles about the free pin and lower ball.
    # Blind fit sweep in rocker.py. Selecting f=-3 clears both motor bodies.
    pivot=leg(-3,4,4*s)
    rod(2780,B,leg(-3,4,3.5*s))
    centre=leg(-3,4,5*s)
    b=(80,-60,100*s)
    delta=add(b,scale(-1,centre))
    length=hypot(*delta)
    x=(length**2+40**2-160**2)/(2*length)
    y=-(40**2-x**2)**.5
    a=add(centre,scale(x/length,delta),scale(y/length,cross(Z,delta)))
    radial=scale(1/40,add(a,scale(-1,centre)))
    along(32523,B,add(pivot,scale(20,radial)),radial)
    for p in (a,b):rod(6628,B,add(p,(0,0,-10*s)),scale(-s,Z))
    dist=hypot(*add(b,scale(-1,a)))
    lo=scale(1/dist,add(b,scale(-1,a)))
    right=cross(Z,lo)
    right=scale(1/hypot(*right),right)
    down=cross(lo,right)
    part(32293,B,a,scale(-s,right),scale(-s,down))



# A pair of right angles ties each shoulder to the swept upper rails.
for s in sides:
    stage('40-43. Join two L beams at the two free holes of the short arm.')
    part(32526,B,up(7,-1,s),scale(-1,u),scale(-1,Z))
    for h in (-1,-2):rod(2780,B,up(7,h,1.5*s))
    part(32526,B,up(3,0,2*s),scale(-1,v),scale(-1,Z))
    stage('44-47. Pin the long arm to the 9L at holes 4 and 8 counting from the hip.')
    for k in (3,7):rod(2780,B,up(k,0,1.5*s))
    stage('43-47. Mount the black 2L shoulder spacer on an axle pin and a long pin, with the key towards the hip.')
    part(43093,U,up(4,0,2.5*s),scale(s,Z),u)
    rod(6558,U,up(5,0,3*s),scale(s,Z))
    along(60483,B,up(4,0,3*s),u)

# Two exact circle intersections set each elbow. Both wrists share the same axle.
stage('48-50. Put the 9L axle through the second hole in from the end pin. Add the red hands.')
wx=204
rod(60485,G,(wx,-228,0))
for s in sides:part(6536,R,(wx,-228,40*s),Z,Y)
sh=up(5,0,0)
grip=(wx,-228,0)
delta=add(grip,scale(-1,sh))
length=hypot(*delta)
h=(length**2+160**2-80**2)/(2*length)
rise=(160**2-h**2)**.5
elbow=add(sh,scale(h/length,delta),scale(rise/length,cross(Z,delta)))
for s in sides:
    stage('49-51. Slide a 5L forearm onto the wrist. Keep the free end slightly below the handle. Add the red bush.')
    arm=scale(1/80,add(grip,scale(-1,elbow)))
    along(32316,B,add(elbow,scale(40,arm),(0,0,60*s)),arm)
    part(3713,R,(wx,-228,80*s))
    stage('51-52. Pin the elbow. Connect the 9L upper arm to the free elbow and shoulder pins.')
    rod(3673,G,add(elbow,(0,0,70*s)))
    arm=scale(1/160,add(elbow,scale(-1,sh)))
    along(40490,B,add(sh,scale(80,arm),(0,0,80*s)),arm)

for s in sides:
    stage('53-55. Fit two black pins on the 7L.')
    for x in (-156,-136):rod(2780,B,(x,-228,30*s))
    stage('53-55. Press the panel onto both pins.')
    part(11946 if s>0 else 11947,W,(-196,-228,40*s),scale(-s,Y),scale(-s,Z))

# Rear panel carrier with three original red 11L rails.
stage('56-57. Place two long pins in the third and fourth holes of a 5L beam. Add the 11L centre rail.')
beam(5,up(2,-5,-1),theta)
for k in (2,3):rod(6558,U,up(k,-5,0))
beam(11,up(-2,-5,0),theta,R)
stage('57-58. Close with the other 5L beam. Put two black pins on each side.')
beam(5,up(2,-5,1),theta)
for s in sides:
    for k in (0,4):rod(2780,B,up(k,-5,1.5*s))
for s in sides:
    stage('58-60. Place two pins in the top L. Fit an 11L rail over these and the two pins on the centre unit.')
    for k in (5,7):rod(2780,B,up(k,-5,1.5*s))
    beam(11,up(4,-5,2*s),theta,R)
    stage('53-61. Insert two black pins in holes 7 and 9 from the head end of the 11L.')
    for k in (1,3):rod(2780,B,up(k,-5,2.5*s))
    stage('59-61. Press the long white panel onto both pins with its tip towards the rotor.')
    part(64681 if s>0 else 64393,W,up(5,-5,3*s),scale(s,v),scale(-s,Z))


# The line from the 32009 elbow hole to the near end of its diagonal slot
# is one pitch, 45 degrees to the main run. Both points register the head.
A,D=vec(theta+45),vec(theta+135)
def head(x,y,z=0):
    return add(up(11,-2,0),scale(20*x,A),scale(20*y,D),scale(20*z,Z))

stage('62-64. Push three long pins through the grey block. Put the 3L axle through the key.')
part(63869,G,head(2,1),D,scale(-1,A))
for h in (0,1,2):rod(6558,U,head(1,h))
part(4519,G,head(2,1),D,A)
stage('62-64. Put two red blocks on the short ends of the top blue pins. Fit the two neck pins beside them.')
for h in (0,1):
    part(42003,R,head(0,h,-1),D,A)
    rod(6558,U,head(0,h))
stage('65. Insert both blue ends through the bend and slot, then fit the opposite red blocks.')
for h in (0,1):part(42003,R,head(0,h,1),D,A)
stage('66-68. Make two red cheeks. Key the teeth upwards. Press each elbow onto the lower blue pin.')
for s in sides:
    part(6536,R,head(1,3,s),A,scale(-1,D))
    part(32062,R,head(1.5,3,s),A,D)
    part(41669,R,head(2,3,s),Z,A)
stage('69-70. Slide the chin up the lower shaft. Point the long red nose forwards on the upper end.')
part(32192,R,head(2,3),scale(-1,Z),scale(-1,A))
part(41669,R,head(2,0),Z,D)
stage('71-73. Thread the 5L shafts through the sockets into the paired rear keys.')
for s in sides:
    part(32039,G,head(0,-1,s),D,Z)
    part(32073,G,head(-1,-1,s),D,A)
stage('74-75. Make the eyes. Slide a yellow half bush onto each 3L axle, flush at the front.')
part(32184,R,head(1.5,-1),A,Z)
for s in sides:
    part(4519,G,head(1,-1,s),A,D)
    part('32123a',14,head(2.25,-1,s),Z,D)
stage('76-78. Pin the red elbow above the eyes. Insert both eye shafts into the grey sockets.')
part(2780,B,head(1.5,-1.5),D,A)
part(6536,R,head(.5,-2),Z,A)
stage('79-81. Key the two extra red rails to the shafts. The blue pin tips point up.')
for s in sides:
    part(32184,R,head(0,-2,s),D,A)
    part(43093,U,head(1,-2.5,s),D,A)


# Hat with parallel brim rails and interlocked ribs. Top-to-top pitch 2L.
stage('82-83. Place two 9L beams across the blue tips and the rear axles.')
for x in (-1,1):along(40490,B,head(x,-3),Z,D)
for s in sides:
    stage('89-91. Put four pins in a 7L beam. Fit the two middle pins onto the ends of the 9L beams.')
    along(32524,B,head(0,-4,4*s),A,D)
    for x in (-3,-1,1,3):part(2780,B,head(x,-3.5,4*s),D,A)
stage('92-94. Close the brim from underneath. Press on the two remaining 9L beams.')
for x in (-3,3):along(40490,B,head(x,-3),Z,D)
for s in sides:
    stage('82-84. Set four pins upright in the two middle rails, two per rail.')
    for x in (-1,1):
        for k in (2,3):part(2780,B,head(x,-3.5,s*k),D,A)
stage('84-85. Set two white panels side by side. Pass the long pins through from inside.')
for a in (-1,1):
    part(64391 if a<0 else 64683,W,head(a*2,-4,-1),A,Z)
    rod(6558,U,head(2*a,-6))
stage('85-87. Connect the tips of the two 7L ribs with a 3L cap. Leave both lower ends free.')
high=-6-35**.5
beam(3,head(0,high,1),theta+45)
for a in (-1,1):
    slope=add(scale(a/6,A),scale(35**.5/6,D))
    along(32524,B,head(a*1.5,(-6+high)/2),slope)
    rod(2780,B,head(a,high,.5))
stage('87-97. Join the ribs to the first pair of panels. Add both remaining panels and lower the crown onto the eight pins.')
for a in (-1,1):
    part(64391 if a>0 else 64683,W,head(a*2,-4,1),scale(-1,A),scale(-1,Z))


# One deformed elastic, element 4544143. Round section from 85544.
# R = 27.5 LDU at the groove floor + 1.5 LDU at the belt centreline.
def write_belt():
    text=['0 Red drive belt 4544143 in fitted pose (85544)',
          '0 Name: belt4544143.dat', '0 Author: Brick Studio',
          '0 !LICENSE CC BY 4.0 https://creativecommons.org/licenses/by/4.0/',
          '0 // Original routing mesh. Reference dimensions from LDraw.org 85544 and 4185a.']
    rings=[]
    for centre,offset in [(0,0),(80,180)]:
        for i in range(25):
            angle=radians(offset+i*7.5)
            ring=[]
            for k in range(12):
                phi=radians(k*30)
                r=27.5/cos(radians(3.75))+1.5*(1+cos(phi))
                ring.append((1.5*sin(phi),centre-r*sin(angle),r*cos(angle)))
            rings.append(ring)
    for a,b in zip(rings,rings[1:]+rings[:1]):
        for k in range(12):
            text.append('4 16 '+' '.join(f'{v:.5f}' for point in (a[k-1],a[k],b[k],b[k-1]) for v in point))
    (ROOT/'belt4544143.dat').write_text('\n'.join(text)+'\n',encoding='ascii',newline='\n')
write_belt()


(ROOT/'model.ldr').write_text('\n'.join(lines)+'\n',encoding='ascii',newline='\n')
