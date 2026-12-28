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

    def test_gear_shaft_stops_before_inner_bushes(self):
        steps = self.plan['steps']
        first = next(i for i, s in enumerate(steps) if s['id']=='gear-wheel')
        names = ('gear-wheel','gear-shaft','gear-bushes','gear-seat','outside-bushes')
        self.assertEqual([s['id'] for s in steps[first:first+5]], list(names))
        self.assertEqual([s['refs'] for s in steps[first:first+5]],
                         [[54], [51], [53,52], [], [55,50]])
        stages = self.plan['stages']
        offset = stages['gear-shaft']['end']
        self.assertEqual(offset, stages['gear-bushes']['held'])
        self.assertEqual(offset, stages['gear-seat']['push'])
        self.assertEqual(offset, self.plan['details']['gear-shaft']['offset'])
        self.assertEqual(stages['gear-shaft']['supports'], [48,54])
        self.assertEqual(stages['gear-seat']['supports'], [53,52,32])
        # The first stroke ends at the wheel's far face. The second leaves
        # two studs outside each of the two angle blocks before capping.
        def x(k):
            return float(self.parts[k].split()[2])
        tip = x(51) + 90 + offset[0]
        self.assertAlmostEqual(tip, x(54) + 10)
        self.assertAlmostEqual(tip, x(53) - 10)
        self.assertAlmostEqual(x(48) - 10 - (x(51) - 90), 40)
        self.assertAlmostEqual(x(51) + 90 - (x(32) + 10), 40)

    def test_touch_pins_go_into_the_connectors_on_the_table(self):
        steps = {s['id']: s for s in self.plan['steps']}
        order = [s['id'] for s in self.plan['steps']]
        names = ['touch-axle', 'touch-ends', 'touch-plug', 'touch', 'touch-pins', 'touch-cable']
        self.assertEqual(order[order.index('touch-axle'):][:6], names)
        # The collar of 2780 is thicker than a hole, so no pin may enter the bar before its connector.
        self.assertCountEqual(steps['touch-plug']['refs'], [148, 154])
        self.assertTrue({152, 153} <= set(steps['touch-plug']['only']))
        unit = steps['touch']['join']
        self.assertCountEqual(unit, [148, 149, 151, 152, 153, 154])
        self.assertEqual(steps['touch-pins']['refs'], [])
        stages = self.plan['stages']
        self.assertCountEqual(stages['touch']['parts'], unit)
        self.assertCountEqual(stages['touch-pins']['parts'], unit)
        rest = stages['touch']['end']
        self.assertEqual(rest, stages['touch-pins']['push'])
        self.assertEqual(rest, self.plan['details']['touch']['offset'])
        self.assertEqual(steps['touch']['pull'][0][1][2], rest[2])

        def z(k):
            return float(self.parts[k].split()[4])
        # The pins must clear the front bar, 20 LDU thick and with its middle 60 LDU before that of the frame.
        back = z(34) - 60 + 10
        for pin in (148, 154):
            self.assertLess(z(pin) - 20, back)
            self.assertGreaterEqual(z(pin) - 20 + rest[2], back)

    def test_covers_follow_minimum_profiles(self):
        frames = {f.step['id']: f for f in self.frames}
        self.assertEqual(self.plan['portraits'].keys(), self.profiles.keys())
        for name, photo in self.plan['portraits'].items():
            version = self.profiles[name]
            required = set(version['ports']) - set(version['optional'])
            parts = frames[photo['frame']].before
            self.assertEqual(len(parts), {'discovery': 92, 'discovery-range': 99, 'discovery-dual': 106}[name])
            routes = [self.plan['routes'][key] for key in photo['routes']]
            self.assertCountEqual((r['port'] for r in routes), required)
            self.assertTrue(all(r['from'] in parts for r in routes))
            self.assertTrue((ROOT/'studio/guides/lessons/cad-covers'/(name+'.png')).is_file())

    def test_cable_plugs_move_with_modules(self):
        steps = {s['id']: s for s in self.plan['steps']}
        routes = self.plan['routes']
        for mount, lead in [('fit-module','A'), ('touch','touch'), ('range','range')]:
            step = steps[mount]
            group, shift = step['pull'][0]
            self.assertEqual(group, step['join'])
            route, = step['routes']
            before = routes[route]
            after = routes[lead]
            self.assertEqual(before['points'][0], [a+b for a,b in zip(after['points'][0],shift)])
            self.assertEqual((before['cm'],before['port']), (after['cm'],after['port']))
        # The sensor slides forward with its plug.
        rest = self.plan['stages']['touch']['end']
        self.assertEqual(routes['touchLoose']['points'][0],
                         [a+b for a,b in zip(routes['touch']['points'][0], rest)])
        self.assertIn('touchLoose', steps['touch-pins']['routes'])
        self.assertCountEqual(steps['check-under']['routes'], steps['check-top']['routes'])

    def test_translated_jump_targets(self):
        positions = {s['id']: n for n,s in enumerate(self.plan['steps'],1)}
        jumps = {'base': ('final','choose'), 'medium-motor': ('gyro-beam',),
                 'tool-cable': ('gyro-beam',), 'gyro-beam': ('choose',),
                 'choose': ('colour-right-axle','final'), 'range-cable': ('final',),
                 'colour-right-cable': ('final',), 'final': ('range-cable','colour-left-cable')}
        for name, targets in jumps.items():
            for actions, word in zip(self.plan['steps'][positions[name]-1]['text'],
                                     ('step','trinn','шаг(?:у|ом)?','Schritt')):
                for target in targets:
                    self.assertRegex(' '.join(actions), rf'{word} {positions[target]}\b')

    def test_battery_chapter_keeps_the_build_and_kit_counts(self):
        steps = self.plan['steps']
        self.assertEqual(steps[107]['id'], 'check-top')
        service = [s['id'] for s in steps[108:]]
        self.assertEqual(service, list(self.plan['batteryMoves']))
        self.assertEqual(self.plan['chapters'][service[0]]['title'][0], 'Change the batteries')
        for step in steps[108:]:
            self.assertEqual(step['refs'], [])
            self.assertFalse(self.plan['trays'].get(step['id']))
            self.assertIsNone(self.plan['printedStep'][step['id']])

    def test_battery_moves_keep_both_drive_axles_and_all_leads(self):
        moves = self.plan['batteryMoves']
        self.assertEqual([key for key, move in moves.items() if move.get('off')], ['lift-uprights'])
        self.assertCountEqual(moves['lift-uprights']['move'][0][0], [82, 86, 103, 123])
        for side, mount, motor in [(0, 'fit-wheel-left', 6), (1, 'fit-wheel-right', 8)]:
            unit, delta = moves['slide-wheels']['move'][side]
            wheel = next(step for step in self.plan['steps'] if step['id'] == mount)
            self.assertCountEqual(unit, wheel['join'])
            self.assertEqual(delta, [30 if motor == 6 else -30, 0, 0])
        unit, rise = moves['lift-ev3']['move'][0]
        self.assertTrue({75, 79, 101, 125} <= set(unit))  # brick, gyro and spacers
        self.assertEqual(rise, [0, -125, 0])
        for pose in self.plan['batteryPoses'].values():
            self.assertCountEqual(pose, sum(self.plan['trays'].values(), []))
            for name, points in pose.items():
                self.assertEqual(len(points), len(self.plan['routes'][name]['points']))
