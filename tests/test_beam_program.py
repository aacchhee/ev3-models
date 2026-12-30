"""Offline checks for the beam counter of MR. B3AM."""
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python

ROOT = Path(__file__).parents[1]
LESSON = Lesson(from_python((ROOT / 'robots/mr-b3am/measure.py').read_text(encoding='utf8'), wrapper_module='studio'))


class BeamProgramTests(TestCase):
    def run_with(self, light, press=((.5, 2), (.8, 0)), seconds=60):
        return LESSON.simulate({'button0': [list(p) for p in press], 'reflection3': light}, seconds=seconds)

    def test_waits_for_the_button(self):
        data = self.run_with(70, press=((.2, 1), (.6, 0)), seconds=3)
        self.assertFalse(data['complete'])
        self.assertFalse(any(e[1] == 'move' for e in data['events']))

    def test_counts_bright_steps_and_feeds_forward(self):
        self.assertTrue(LESSON.compile().startswith(b'LEGO'))
        for light, count in ((5, 0), (39, 0), (40, 22), (70, 22)):
            data = self.run_with(light)
            self.assertTrue(data['complete'])
            self.assertEqual(data['angles']['A'], 22 * 106)
            self.assertEqual([e[2] for e in data['events'] if e[1] == 'write'][-1], count)
            self.assertTrue(all(e[2] == 'A' and e[3][0] > 0 for e in data['events'] if e[1] == 'move'))

    def test_a_beam_that_passes(self):
        times = [e[0] for e in self.run_with(70)['events'] if e[1] == 'move']
        # Bright from the fourth step to the twelfth, as a beam with nine holes would be.
        data = self.run_with([[0, 5], [times[3], 70], [times[12], 5]])
        self.assertEqual([e[2] for e in data['events'] if e[1] == 'write'][-1], 9)

    def test_travel_fits_the_model(self):
        rows = [line.split() for line in (ROOT / 'cad/bonus/geometry/models/mr-b3am/model.ldr').read_text(encoding='utf8').splitlines()]
        tyres = sorted({float(r[4]) for r in rows if r[:1] == ['1'] and r[14] == '44309.dat'})
        (sensor,) = [float(r[4]) for r in rows if r[:1] == ['1'] and r[14] == '95650.dat']
        self.assertEqual((tyres, sensor), ([-60, 60], 0))
        # Holes are 20 units apart. A beam with 15 has left the front tyres after 22 steps, one with seven always touches a pair.
        self.assertGreaterEqual(22 * 20, 15 * 20 + tyres[1] - tyres[0])
        self.assertGreater(7 * 20, tyres[1] - tyres[0])
