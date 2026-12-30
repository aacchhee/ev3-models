"""Drive and fault traces for the relay, reversed paddles and rolling steering."""
import unittest
from ev3libs.testing import simulate
from examples.__main__ import replay
from examples.catalog import DEMOS
from examples.encoder_samples import encoder_counts
from examples.fllcasts import steering_samples


def exercise(key, **kwargs):
    return simulate(DEMOS['fll-'+key].lesson(), **kwargs)[0]


def outputs(events):
    return [e for e in events if e[0] in ('sync', 'time', 'step', 'step_sync')]


class DrivingExercises(unittest.TestCase):
    def test_handoff_only_after_stable_stop_and_lift(self):
        def lane(values, floor=(44,)*40, touch=(100, 0)):
            return exercise('relay', inputs={1: (16, touch), 3: (29, floor), 4: (30, values)})
        approach = (225, 224, 211, 201, 190, 178, 177)
        done = ('show', 'Pass baton', 0)
        for change in (45, 60, 75):
            run = lane(approach + (177, 177) + (177+change,)*3, (25, 65, 45, 45, 45))
            self.assertIn(done, run)
            self.assertEqual([e[4] for e in outputs(run)], [-40, 40, 0, 0])
        for invalid in [(2550,), (60,), (0,), (180,), (600,), (300, 2550), (320, 150),
                        (220, 270), (228,)*31, approach[:6]+(230,),
                        approach+(2550,), approach+(177,)*30, approach+(232, 232, 2550)]:
            self.assertNotIn(done, lane(invalid))
        self.assertFalse(outputs(lane((2550,))))
        self.assertFalse(outputs(lane((225,), touch=(100, 100))))
        self.assertLess(len(outputs(lane((300,)*31, (5,)*30))), 4)

    def test_heading_signs_from_the_compiled_instructions(self):
        for sign in (-1, 1):
            gyro = (20, 20, 20+5*sign, 21, 20, 20, 20, 26, 32, 32, 32, 26, 20, 20, 20)
            result = exercise('paddle', inputs={2: (32, gyro)})
            first = outputs(result)[0]
            self.assertEqual(first[3:5], (-7, -200*sign))
            self.assertIn(('show', 'Back at zero', 0), result)
            for n in (750, 794):
                self.assertEqual(outputs(replay('fll-'+str(n)).events)[0][3:5], (15, -2))
        for data in ((20, 23), (0, 0, 41), (0,)*30):
            trace = exercise('paddle', inputs={2: (32, data)})
            self.assertNotIn(('show', 'Back at zero', 0), trace)
            self.assertLessEqual(len(outputs(trace)), 4)

    def test_both_bends_are_powered_and_exit_straight(self):
        for key, speed in [('trail', 16), ('shaft', -13)]:
            run = replay('fll-'+key)
            angles = [r[2] for r in run.data.rows]
            self.assertEqual((min(angles), max(angles), angles[-1]), (-8, 8, 0))
            moves = outputs(run.events)
            self.assertEqual(moves[0][2:4], (2, speed))
            self.assertEqual(moves[-1][2:4], (2, -speed))
            for i, move in enumerate(moves):
                if move[2] == 1:
                    self.assertEqual(moves[i-1][2:4], (2, speed))
                    self.assertEqual(move[5], moves[i-1][5])
            for jam in ('A','B'):
                samples = [s for s in steering_samples(key) if s[1]!=jam]+[(0,jam,0)]
                trace = exercise(key, counts=encoder_counts(samples), motor_types={0: 8, 1: 7})
                self.assertFalse(any(m[2:4] == (2, -speed) for m in outputs(trace)))
