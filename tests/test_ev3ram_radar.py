"""Exercise the three published programs and the cables without an EV3."""
import json
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from models import PROFILES
from tests.test_profiles import snippet

ROOT = Path(__file__).parents[1]
FOLDER = ROOT / 'robots/ev3ram-radar'
PROGRAMS = {name: Lesson(from_python((FOLDER / f'{name}.py').read_text(encoding='utf8'), wrapper_module='studio'))
            for name in ('sweep', 'alarm', 'measure')}
MODEL = PROFILES['ev3ram-radar']
START = {'button0': [[.3, 2], [.5, 0]]}


class RadarTests(TestCase):
    def run_program(self, name, **inputs):
        data = PROGRAMS[name].simulate({**START, **inputs}, seconds=60)
        self.assertTrue(data['complete'])
        self.assertTrue(PROGRAMS[name].compile().startswith(b'LEGO'))
        return data, [e[2:] for e in data['events'] if e[1] == 'line'], [e for e in data['events'] if e[1] == 'write']

    def test_profile(self):
        self.assertEqual(MODEL.roles, {'head': 'A', 'light': '1', 'stop': '2', 'distance': '4'})
        self.assertTrue(snippet(MODEL.configure(), ['r.signal_switch()']).compile().startswith(b'LEGO'))
        self.assertTrue(MODEL.mismatches({'A': 8}))

    def test_wait(self):
        for lesson in PROGRAMS.values():
            data = lesson.simulate({'button0': 0}, seconds=3)
            self.assertFalse(data['complete'])
            self.assertFalse(any(e[1] == 'power' for e in data['events']))

    def test_sweep(self):
        """Minus degrees look to the right as seen from the sensor ports, and so do the lines."""
        for tenths in (200, 900, 2400):
            _, lines, messages = self.run_program('sweep', distance4=tenths)
            self.assertEqual(len(lines), 13)
            self.assertFalse(messages)
            ends = [line[2] for line in lines]
            self.assertEqual(ends, sorted(ends, reverse=True))
            self.assertGreater(ends[0], 89)
            self.assertLess(ends[-1], 89)
        self.assertFalse(self.run_program('sweep', distance4=2550)[1])

    def test_alarm(self):
        tones = lambda tenths: sum(e[1] == 'tone' for e in self.run_program('alarm', distance4=tenths)[0]['events'])
        self.assertEqual([tones(250), tones(260)], [13, 0])
        # The light turns green again when the thing is gone, also when nothing at all is in range.
        events = self.run_program('alarm', distance4=[[0, 200], [2, 2550]])[0]['events']
        lights = [e[2] for e in events if e[1] == 'led']
        self.assertEqual(lights, ['red']*3+['green']*10+['off'])

    def test_stop(self):
        for name in PROGRAMS:
            for stop in ({'touch2': [[0, 0], [2, 1]]}, {'button0': [[.3, 2], [.5, 0], [2, 2], [4, 0]]}):
                data, _, messages = self.run_program(name, distance4=2550, **stop)
                self.assertIn('Recenter', str(messages))
                self.assertLess(max(e[0] for e in data['events'] if e[1] == 'power'), 2.2)

    def test_cables(self):
        """Every cable has two plugs on the model, and only the head turns with the sensor."""
        plan = json.loads((ROOT / 'cad/licensed/geometry/models/ev3ram-radar/plan.json').read_bytes())
        cables = [step for step in plan['steps'] if step.get('cables')]
        self.assertEqual([len(step['refs']) for step in cables], [2] * 4)
        self.assertEqual({key: plan['routes'][key]['cm'] for key in '12A4'}, {'1': 25, '2': 25, 'A': 35, '4': 50})
        self.assertIn(79, plan['head'])
        self.assertNotIn(21, plan['head'])
