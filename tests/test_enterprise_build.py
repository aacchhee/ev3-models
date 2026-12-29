"""Check the Enterprise plan against its source, options and API profiles."""
from collections import Counter
import json
from pathlib import Path
from unittest import TestCase

from cad.step_plan import load

ROOT = Path(__file__).resolve().parents[1]
ROBOT = ROOT/'robots/enterprise'


class EnterpriseBuild(TestCase):
    @classmethod
    def setUpClass(cls):
        record = json.loads((ROBOT/'robot.json').read_text())
        cls.folder = (ROOT/record['plan']).parent
        cls.plan, cls.parts, cls.frames = load(cls.folder)
        cls.steps = {step['id']:step for step in cls.plan['steps']}
        cls.positions = {key:n for n,key in enumerate(cls.steps,1)}
        profiles = json.loads((ROBOT/'profile.json').read_text())['profiles']
        cls.profiles = {row['id']:row for row in profiles}

    def placement(self, ref):
        return list(map(float, self.parts[ref].split()[2:14]))

    def test_every_original_placement_once(self):
        model = (self.folder/'model.ldr').read_text().splitlines()
        self.assertCountEqual(self.parts.values(), [line for line in model if line.startswith('1 ')])
        self.assertCountEqual(self.frames[-1].assembled, self.parts.keys())
        self.assertCountEqual([ref for s in self.steps.values() for ref in s['refs']], self.parts.keys())
        self.assertEqual(len(self.parts), 118)
        for step in self.steps.values():
            self.assertLessEqual(len(step['refs']), 3)
            self.assertEqual(len(step['text']), 4)
            for actions in step['text']:
                self.assertIn(len(actions), (1,2,3))

    def test_minimum_and_equipped_options(self):
        counts = Counter()
        for name, step in self.steps.items():
            counts[self.plan['printedStep'][name]] += len(step['refs'])
        base = sum(counts[n] for n in range(1,18))
        self.assertEqual((base, base+counts[20], base+counts[21]+counts[24]), (84,90,90))
        self.assertEqual([counts[n] for n in range(19,25)], [6,6,3,7,9,3])
        self.assertEqual((counts.total()-counts[24], counts.total()-counts[19]), (115,112))
        self.assertEqual(self.profiles['enterprise-dual']['kit'], '31313 + 95650')
        self.assertEqual(self.profiles['enterprise-range']['kit'], 31313)
        self.assertEqual(self.profiles['enterprise']['kit'], 31313)

    def test_gyro_uses_the_keyed_hole_and_two_studded_axles(self):
        self.assertEqual(self.placement(112)[:3], self.placement(113)[:3])
        self.assertTrue(self.parts[112].endswith('4519.dat'))
        for arm, axle in ((110, 111), (114, 115)):
            self.assertTrue(self.parts[arm].endswith('32039.dat'))
            self.assertTrue(self.parts[axle].endswith('6587.dat'))
            self.assertEqual(self.placement(arm)[1:3], self.placement(axle)[1:3])
            self.assertEqual(self.placement(arm)[0] - self.placement(112)[0], 20)
        self.assertEqual(self.placement(122)[:3], [170, -94, 60])
        self.assertEqual(self.plan['details']['gyro-pins']['offset'], [10, 0, 0])
        self.assertLess(self.positions['gyro-plug'], self.positions['gyro-pins'])
        self.assertLess(self.positions['brace-pins-left'], self.positions['mount-brick'])
        self.assertEqual(self.positions['mount-brick'] + 1, self.positions['brace-left'])

    def test_sensor_and_drive_sides(self):
        # Facing the red hubs, +X is forward, +Z left and +Y down.
        left, right = self.placement(72), self.placement(118)
        self.assertEqual(left[:2], right[:2])
        self.assertAlmostEqual((left[2]-right[2])*.4, 64, delta=.01)
        for sensor in (left, right):
            self.assertEqual(sensor[5::3], [0,-1,0])  # Plug up, lens down.
        for key in (34, 107):
            self.assertEqual(self.placement(key)[5::3], [-1,0,0])  # Socket to rear.
        routes = self.plan['routes']
        self.assertEqual([routes[k]['part'] for k in ('left','right','B','C')], [72,118,59,1])
        self.assertGreater(self.placement(59)[2], self.placement(1)[2])

    def test_profiles_match_wiring(self):
        routes = self.plan['routes']
        self.assertCountEqual(sum(self.plan['trays'].values(), []), routes.keys())
        self.assertEqual(routes['left']['port'], routes['touch']['port'])
        self.assertEqual(routes['left']['cm'], routes['touch']['cm'])
        for suffix, required in [('', 'BC'), ('-range','BC4'), ('-dual','BC13')]:
            profile = self.profiles['enterprise'+suffix]
            self.assertEqual(profile['drive'], ['B','C'])
            self.assertEqual(set(profile['ports'])-set(profile['optional']), set(required))
            types = {'A':'medium', 'B':'large', 'C':'large', 'right':'color',
                     'gyro':'gyro', 'range':'infrared'}
            types.update({'left':'color'} if suffix=='-dual' else {'touch':'touch'})
            self.assertEqual({routes[k]['port']:v for k,v in types.items()}, profile['ports'])
            self.assertEqual(Counter(routes[k]['cm'] for k in types), {25:4,35:2,50:1})

    def test_long_pin_collars(self):
        # A 6558 collar sits 10 LDU towards local -X. Its long end
        # enters the three-hole beam before the bent support caps it.
        for side, ident, short, bent in [('left',76,77,26), ('right',102,101,24)]:
            pin = self.placement(ident)
            self.assertEqual(pin[2], self.placement(short)[2])
            self.assertEqual(pin[2]+20*pin[9], self.placement(bent)[2])
            first, second = 'long-pin-'+side, 'bend-'+side
            self.assertLess(self.positions[first], self.positions[second])
            self.assertLess(self.steps[first]['pull'][0][1][2] * pin[9], 0)
            self.assertEqual(self.steps[first]['refs'], [ident])
            self.assertEqual(self.steps[second]['refs'], [bent])
            self.assertEqual(self.plan['details'][first]['shaft'], ident)

    def test_dual_shows_both_sensors_and_reuses_input_one(self):
        pair = self.steps['colour-left-cable']
        self.assertEqual(pair['routes'], ['right','left'])
        # The right cable stays plugged in from its own step, so it is pale and has no label.
        self.assertEqual(pair['fixedRoutes'], ['right'])
        self.assertEqual(pair['tags'], ['left'])
        self.assertFalse({72,118}.intersection(pair.get('away', [])))
        complete = self.plan['comparisons']['final']
        self.assertCountEqual(complete['routes'], ['A','B','C','range','gyro','left','right'])
        self.assertIn(107, self.frames[-1].assembled)  # Fitted, with no lead.

    def test_prewired_modules(self):
        for earlier, later in [('gyro-lead','mount-brick'), ('gyro-plug','gyro'), ('tool-plug','tool')]:
            self.assertLess(self.positions[earlier], self.positions[later])
        for mount, cable, part in [('gyro','gyro',113), ('tool','A',12)]:
            self.assertEqual(self.steps[mount+'-plug']['routes'], [cable])
            self.assertEqual(self.steps[mount]['routes'], [cable])
            self.assertIn(part, self.steps[mount]['join'])
            self.assertEqual(self.plan['routes'][cable]['part'], part)

    def test_rear_link_pivots_in_round_hole(self):
        # The 32013 round bore lies along local X, the cross socket along Z.
        for name, connector, axle, pin in (('rear-link-right',49,47,48), ('rear-link-left',90,88,89)):
            block, shaft, support = map(self.placement, (connector,axle,pin))
            self.assertEqual(block[:2], shaft[:2])
            self.assertEqual(abs(block[2]-shaft[2]), 10)
            self.assertEqual(abs(block[9]), 1)  # local X along world Z
            self.assertEqual(abs(shaft[9]), 1)
            self.assertEqual(abs(block[5]), 1)  # local Z along world X
            self.assertEqual(support[1:3], block[1:3])
            for actions, bore, socket in zip(self.steps[name]['text'],
                    ('round hole', 'runde hullet', 'круглое отверстие', 'runde Loch'),
                    ('cross socket', 'krysshullet', 'крестообразное отверстие', 'Kreuzloch'), strict=True):
                self.assertIn(bore, actions[0])
                self.assertIn(socket, actions[1])

    def test_translated_jump_targets(self):
        jumps = {'base': ('final','range-block','right-pins'),
                 'options': ('gyro-lead','gyro-mount','tool-mount','touch-block','range-block','right-pins','final'),
                 'gyro-plug': ('gyro-lead',), 'range-cable': ('final',),
                 'touch-block': ('range-block','right-pins','touch'),
                 'colour-right-cable': ('final',)}
        for key, targets in jumps.items():
            for actions in self.steps[key]['text']:
                for target in targets:
                    self.assertRegex(' '.join(actions), rf'\b{self.positions[target]}\b')

    def test_covers_follow_minimum_profiles(self):
        frames = {f.step['id']:f for f in self.frames}
        self.assertEqual(self.plan['portraits'].keys(), self.profiles.keys())
        for name, photo in self.plan['portraits'].items():
            version = self.profiles[name]
            required = set(version['ports']) - set(version['optional'])
            parts = frames[photo['frame']].before
            self.assertEqual(len(parts), 84 if name == 'enterprise' else 90)
            routes = [self.plan['routes'][key] for key in photo['routes']]
            self.assertCountEqual((r['port'] for r in routes), required)
            self.assertTrue(all(r['part'] in parts for r in routes))
            self.assertTrue((ROOT/'studio/guides/lessons/cad-covers'/(name+'.png')).is_file())

    def test_service_is_optional_and_reuses_the_complete_build(self):
        first = self.positions['charge-pack']
        self.assertEqual(self.positions['final']+1, first)
        self.assertEqual(self.plan['reader']['extra'], [self.plan['chapters']['charge-pack']['title']])
        frames = self.frames[first-1:]
        self.assertEqual([f.step['id'] for f in frames], list(self.plan['service']))
        for f in frames:
            self.assertEqual(f.step['optional'], 1)
            self.assertEqual(f.step['refs'], [])
            self.assertNotIn(f.step['id'], self.plan['trays'])
            self.assertCountEqual(f.assembled, self.parts.keys())
        for text in self.steps['mount-brick']['text']:
            self.assertIn('AA', text[0])
        for text in self.steps['fresh-cells']['text']:
            self.assertIn(str(self.positions['refit-ev3']), text[0])

    def test_power_options_and_reverse_moves(self):
        power = self.plan['power']
        self.assertEqual((power['default'],power['alternative']), ('95646c01','95646'))
        self.assertEqual(power['groups']['ev3'], [power['brick']])
        self.assertTrue(self.parts[power['brick']].endswith(power['alternative']+'.dat'))
        sequence = list(self.plan['service'].values())
        def moves(kind):
            return [(s['group'],s['offset']) for s in sequence if s['kind']==kind]
        removal = moves('detach')
        self.assertEqual(removal[::-1], moves('refit'))
        self.assertCountEqual((g for g,v in removal), power['groups'])
        self.assertEqual(removal[-1][0], 'ev3')
        removed = [k for g,v in removal for k in power['groups'][g]+power['attached'].get(g,[])]
        self.assertEqual(len(removed),len(set(removed)))
        self.assertIn(107,power['attached']['brace-right'])  # Touch goes with its support.
        self.assertIn(34,power['attached']['brace-left'])    # Infrared goes with its support.
        self.assertFalse(set(removed)&{1,6,12,19,59,65,72,113,118})

    def test_every_route_has_two_keyed_insets(self):
        views = [(self.steps[name]['routes'][-1], end)
                 for name, ends in self.plan['plugs'].items() for end in ends]
        self.assertCountEqual(views, [(name, end) for name in self.plan['routes']
                                      for end in ('device', 'brick')])
