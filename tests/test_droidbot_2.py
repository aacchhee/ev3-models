"""Check the physical layout independently of camera positions and captions."""
from collections import Counter
from math import dist
import json
from pathlib import Path
from unittest import TestCase

from cad.step_plan import load

ROOT = Path(__file__).resolve().parents[1]
MODEL = 'droidbot-2'
PLAN, ROWS, FRAMES = load(ROOT / 'cad/classroom/geometry/models' / MODEL)
PROFILE = json.loads((ROOT / 'robots' / MODEL / 'profile.json').read_text())['profiles'][0]


def point(key, local=(0, 0, 0)):
    origin = list(map(float, ROWS[key].split()[2:5]))
    rotation = list(map(float, ROWS[key].split()[5:14]))
    return tuple(origin[i] + sum(rotation[3*i+j] * x for j, x in enumerate(local))
                 for i in range(3))


class DroidBotAssembly(TestCase):
    def test_inventory(self):
        self.assertEqual(set(ROWS), set(range(1, 219)) - {6, 35, 81, 143})
        self.assertCountEqual(FRAMES[-1].assembled, ROWS.keys())
        self.assertCountEqual(PLAN['cover']['refs'], ROWS.keys())
        devices = Counter(r.split()[-1] for r in ROWS.values())
        self.assertEqual([devices[f'{p}.dat'] for p in
                          (95658, 99455, 95646, 95650, 99380, 95652, 95648)],
                         [2, 1, 1, 2, 1, 1, 1])
        self.assertEqual(devices['2780.dat'], 57)
        self.assertEqual(point(218), (-210, -80, -100))

    def test_sensor_spacing_and_orientation(self):
        # LED and receiver origins from 95650.dat, in LDraw units (0.4 mm).
        for local, mm in [((0, 0, 0), 128), ((0, -46.5, -52), 90.8),
                          ((0, -33.5, -56), 101.2), ((0, -40, -54), 96)]:
            left, right = point(203, local), point(127, local)
            self.assertEqual(left[:2], right[:2])
            self.assertGreater(left[2], right[2])
            self.assertAlmostEqual(dist(left, right) * .4, mm)
        for key in (203, 127):
            x, y, z = point(key)
            self.assertEqual(point(key, (0, 0, -1)), (x, y + 1, z))
            self.assertEqual(point(key, (0, 0, 1)), (x, y - 1, z))
            self.assertEqual(z > -100, key == 203)
        # Blue pin from behind, two grey connectors, rail and flush 3L axle.
        for pin, axle, z in ((204, 200, 80), (126, 129, -280)):
            self.assertEqual(point(pin, (30, 0, 0))[:2], (200, -110))
            self.assertEqual(point(axle), (150, -90, z))

    def test_wheels_and_frame(self):
        self.assertEqual(dist(point(1), point(137)) * .4, 104)
        for sign, tyre, rim, axle, motor, pins in [
                (1, 1, 2, 3, 7, (41, 170, 38)), (-1, 137, 136, 133, 80, (82, 146, 144))]:
            self.assertEqual(point(tyre), point(rim))
            self.assertEqual(point(rim, (0, 0, 1))[2], point(rim)[2] + sign)
            for key in (tyre, rim, axle, motor):
                self.assertEqual(point(key)[:2], (50, -70))
            self.assertEqual([point(p)[0] for p in pins], [-10, 10, 70])
        for pin in (74, 149):
            self.assertEqual(point(pin, (30, 0, 0))[1], -240)
        for pin in (87, 102, 104, 107):
            self.assertEqual(point(pin, (30, 0, 0))[0], -140)

    def test_brace_and_sonar_contacts(self):
        steps = {s['id']: s for s in PLAN['steps']}
        lock = steps['t-lock']
        self.assertTrue({48, 50, 46, 169}.issubset(lock['draw']))
        self.assertIn(169, steps['brace-pins']['refs'])
        approach = PLAN['drawings']['line-up-sonar']
        slide = steps['mount-sonar']
        self.assertEqual(approach['offset'], [20, 125, 0])
        self.assertEqual(approach['unit'], slide['join'])
        self.assertEqual(slide['pull'], [[slide['join'], [20, 0, 0]]])
        self.assertTrue({34, 7, 80, 86}.issubset(approach['support']))
        # Show the free lead leaving the loose bracket and passing on the
        # same side of the frame as the final run, even when inverted.
        start = PLAN['routes']['sonar']['points'][0]
        self.assertLess(dist(approach['feed']['points'][0], [a+b for a, b in zip(start, approach['offset'])]), 8)
        self.assertIn(86, approach['side'])
        self.assertLess(approach['feed']['points'][-1][0], -160)
        for lead in (approach['feed']['points'], PLAN['routes']['sonar']['points']):
            crossing = [y for x, y, z in lead if -160 <= x <= -60]
            self.assertTrue(crossing)
            self.assertLess(max(crossing), -84)

    def test_roller_collars(self):
        steps = {s['id']: s for s in PLAN['steps']}
        rear = steps['tail-rollers']['pull']
        self.assertEqual([group for group, _ in rear], [[213], [215], [214]])
        # The axle pin comes down from above. The pulley and bush
        # start farther up the shaft, beyond its cross-shaped end.
        pin, pulley, bush = [delta[1] for _, delta in rear]
        self.assertLess(pin, -20)
        self.assertLess(pulley, pin - 20)
        self.assertLess(bush, pulley - 10)
        self.assertGreater(steps['nose-rollers']['pull'][0][1][1], 20)

    def test_colour_sensor_insertion_order(self):
        steps = {s['id']: n for n, s in enumerate(PLAN['steps'])}
        def stage(key):
            return PLAN['steps'][steps[key]]

        # The cross sockets must already be seated on the fixed blue axles.
        # Sliding forward engages the round holes before the rear axles lock.
        self.assertLess(steps['lock-sensors'], steps['slide-sensors'])
        self.assertLess(steps['slide-sensors'], steps['rear-axles'])
        self.assertCountEqual(stage('lock-sensors')['refs'], [125, 205])
        self.assertCountEqual(stage('rear-axles')['refs'], [129, 200])
        group, pull = stage('slide-sensors')['pull'][0]
        self.assertTrue(set(group) <= set(stage('slide-sensors')['join']))
        self.assertEqual(pull[1:], [0, 0])
        self.assertLess(pull[0], -20)
        for front, pin, hinge in ((125, 124, 126), (205, 206, 204)):
            x, y, z = point(front)
            self.assertEqual(point(pin), (x, y+10, z))
            self.assertEqual(point(hinge), (x-20, y, z + (20 if z < 0 else -20)))

    def test_front_beam_and_roller_contacts(self):
        def from_end(pin):
            return 8 - abs(point(pin)[2] - point(14)[2]) / 20

        for pair in ((15, 190), (185, 186)):
            self.assertCountEqual([from_end(k) for k in pair], [6, 7])
        captions = next(s['text'] for s in PLAN['steps'] if s['id'] == 'attach-blocks')
        for actions in captions:
            self.assertRegex(actions[1], r'6 (and|og|и|und) 7')
        # The centre hole is occupied by the pulley axle. Only the two
        # black pins at either side have a free socket to enter.
        contacts, = PLAN['drawings']['fit-front-rails']['contacts']
        self.assertEqual(contacts[0], 12)
        self.assertCountEqual(contacts[1], [point(k)[0] for k in (11, 198)])
        self.assertNotIn(point(210)[0], contacts[1])

    def test_rail_holes(self):
        for bearing, upper, lower in ((8, 9, 10), (114, 113, 115)):
            # The bearing's moulded pins are two studs apart.
            x, y, z = point(bearing)
            self.assertEqual(point(upper), (x + 60, y - 20, z))
            self.assertEqual(point(lower), (x - 120, y + 20, z))
            for hole in (1, 3):
                self.assertIn(point(upper)[0] - 80 + (hole - 1)*20, (x-20, x+20))
                self.assertIn(point(lower)[0] + 140 - (hole - 1)*20, (x-20, x+20))
        centre = point(67)[0]
        self.assertEqual(point(68)[0], centre - 100)
        self.assertEqual(point(66)[0], centre + 80)
        for beam, fork, end_pin in ((24, 184, 188), (25, 18, 180)):
            x, _, z = point(beam)
            self.assertEqual(point(end_pin)[0], x - 20)
            self.assertLess((point(fork)[2] - z) * (point(end_pin)[2] - z), 0)

    def test_wiring(self):
        devices = {'tool': ('A', 34, 'medium'), 'leftDrive': ('B', 7, 'large'),
                   'rightDrive': ('C', 80, 'large'), 'leftColour': ('1', 203, 'color'),
                   'gyro': ('2', 37, 'gyro'), 'rightColour': ('3', 127, 'color'),
                   'sonar': ('4', 21, 'ultrasonic')}
        self.assertEqual(PROFILE['ports'], {p: kind for p, _, kind in devices.values()})
        self.assertEqual(PROFILE['drive'], ['B', 'C'])
        self.assertCountEqual(PROFILE['optional'], 'A24')
        routes = PLAN['routes']
        self.assertCountEqual([name for step in PLAN['cables'].values() for name in step], devices.keys())
        self.assertCountEqual(FRAMES[-1].step['routes'], devices.keys())
        self.assertEqual(Counter(r['cm'] for r in routes.values()), {25: 4, 35: 2, 50: 1})
        for name, (port, key, _) in devices.items():
            route = routes[name]
            self.assertEqual((route['from'], route['to']), (key, [73, port]))
            self.assertEqual(route['part'], {25: '11145-0', 35: '11146-0', 50: '11147-0'}[route['cm']])
            points = route['points']
            self.assertLess(sum(map(dist, points, points[1:])) * .04, route['cm'])
            if port.isdigit():
                end = point(73, (-57 + 38 * (int(port)-1), 20, -139))
            else:
                end = point(73, (-57 + 28 * 'ABC'.index(port), 20, 139))
            self.assertLess(dist(points[-1], end), 8)
