"""Cross-check the Discovery guide's physical options against its profiles."""
from collections import Counter
import json
from pathlib import Path
from unittest import TestCase

from cad.step_plan import load

ROOT = Path(__file__).resolve().parents[1]
ROBOT = ROOT/'robots/discovery'


class DiscoveryBuild(TestCase):
    @classmethod
    def setUpClass(cls):
        record = json.loads((ROBOT/'robot.json').read_text())
        cls.plan, cls.parts, cls.frames = load((ROOT/record['plan']).parent)
        profiles = json.loads((ROBOT/'profile.json').read_text())['profiles']
        cls.profiles = {row['id']: row for row in profiles}

    def test_assembly_uses_original_placements_once(self):
        model = ROOT/json.loads((ROBOT/'robot.json').read_text())['model']
        original = (model.parent/'model.ldr').read_text().splitlines()
        self.assertCountEqual(self.parts.values(), [line for line in original if line.startswith('1 ')])
        self.assertEqual(set(self.parts), set(self.frames[-1].assembled))
        self.assertEqual(len(self.parts), 153)
        self.assertTrue(self.parts[36].endswith('99543.dat'))

    def test_minimum_and_equipped_options(self):
        counts = Counter()
        for step in self.plan['steps']:
            n = self.plan['printedStep'][step['id']]
            counts[n] += len(set(step['refs']) - {36})  # Captive rotor
        base = sum(counts[n] for n in range(1,14))
        dual = base + counts[18] + counts[19]
        self.assertEqual((base, base + counts[17], dual), (92,99,106))
        self.assertEqual(counts.total() - counts[19], 145)
        self.assertEqual(counts.total() - counts[15], 146)
        self.assertEqual(counts.total(), 152)

    def test_front_frame_and_crossbeam_holes(self):
        steps = {s['id']: s for s in self.plan['steps']}
        def x(part):
            return float(self.parts[part].split()[2])

        # The long edge of 64179 has four front-facing sockets at 2-stud pitch.
        frame = steps['front-frame']['refs']
        pins = sorted((i for i in frame if i != 28), key=x)
        self.assertEqual([self.parts[i].split()[-1] for i in pins],
                         ['6558.dat', '2780.dat', '2780.dat', '6558.dat'])
        for pin, offset in zip(pins, (-3, -1, 1, 3)):
            self.assertAlmostEqual(x(pin) - x(28), 20 * offset)

        # The three holes facing up are staggered by one stud.
        top = sorted(steps['frame-top']['refs'], key=x)
        self.assertEqual([round(x(k) - x(28)) for k in top], [-40, 40])

        # The centre socket of the 15L beam is hole 8. Both outer pins carry it.
        beam, = steps['crossbeam']['refs']
        holes = [8 + round((x(pin) - x(beam)) / 20) for pin in (pins[0], pins[-1])]
        self.assertEqual(holes, [5, 11])
        for actions in steps['crossbeam']['text']:
            for hole in holes:
                self.assertRegex(actions[-1], rf'\b{hole}\b')

    def test_sensor_and_drive_sides(self):
        # From behind, decreasing Z is forward, positive Y is down and
        # increasing X points toward the USB socket on the robot's left.
        def placement(key):
            fields = self.parts[key].split()
            return list(map(float,fields[2:14]))
        self.assertEqual((placement(4)[0] - placement(22)[0])*.4, 118)
        left, right = placement(138), placement(145)
        self.assertAlmostEqual((left[0]-right[0])*.4,96)
        routes = self.plan['routes']
        for part, role in [(left,'left'), (right,'right')]:
            self.assertEqual(part[5::3], [0,-1,0])  # local +Z toward the plug
            self.assertAlmostEqual(part[0], routes[role]['points'][0][0], delta=.02)
            self.assertLess(routes[role]['points'][0][1], part[1])
        self.assertEqual([routes[k]['port'] for k in ('left','right')], ['1','3'])
        self.assertGreater(routes['B']['points'][0][0], routes['C']['points'][0][0])

    def test_profiles_match_wiring(self):
        routes = self.plan['routes']
        self.assertEqual(routes['left']['port'], routes['touch']['port'])
        self.assertEqual(routes['left']['cm'], routes['touch']['cm'])
        for suffix, required in [('', 'BC'), ('-range','BC4'), ('-dual','BC13')]:
            profile = self.profiles['discovery'+suffix]
            self.assertEqual(profile['drive'], ['B','C'])
            self.assertEqual(set(profile['ports'])-set(profile['optional']), set(required))
            types = {'A':'medium', 'B':'large', 'C':'large', 'right':'color',
                     'gyro':'gyro', 'range':'ultrasonic'}
            types.update({'left':'color'} if suffix=='-dual' else {'touch':'touch'})
            self.assertEqual({routes[k]['port']:v for k,v in types.items()}, profile['ports'])
            self.assertEqual(Counter(routes[k]['cm'] for k in types), {25:4,35:2,50:1})
