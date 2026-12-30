"""Height estimates from a loaded specimen and consecutive echo bursts."""
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator

SOURCE = Path(__file__).resolve().parents[1] / 'robots/sample-lab/height.py'


class Bench(Simulator):
    """Static compression under a mass. No actuator in the weighing path."""

    def __init__(self, a=16, b=40, mass=100, stiffness=.49,
                 datum=164, gain=1, error=0, fault=''):
        super().__init__()
        compression = mass * .00981 / stiffness
        heights = [12, 36, a-compression, b-compression, a-compression, b-compression, 12]
        self.echo = [round(datum-gain*h) for h in heights]
        self.echo[2] += error
        self.echo[3] -= error
        self.echo[4] -= error
        self.echo[5] += error
        self.fault = fault
        self.count = 0
        self.labels = []

    def read(self, kind, port=0):
        if kind == 'button':
            if self.fault == 'held':
                return 3
            if self.fault == 'cancel' and self.now > 2:
                return 2
            return 3 if .2 < self.now % .95 < .46 else 0
        if kind == 'distance':
            phase, k = divmod(self.count, 15)
            if not k:
                self.labels.append((self.screen["0,0"][0], self.screen["0,10"][0]))
            self.count += 1
            if self.fault == 'lost':
                return 2550
            if self.fault == 'floor':
                return 182
            if self.fault == 'flat':
                return 152
            if self.fault == 'tilt' and phase == 2:
                return self.echo[phase] + k
            offset = 5 if (phase, self.fault) in [(4, 'creep'), (6, 'moved')] else 0
            return self.echo[phase] + offset + (k % 3) - 1
        return super().read(kind, port)


class Thickness(TestCase):
    def exercise(self, **case):
        prog = from_python(SOURCE.read_text(), wrapper_module='studio')
        self.assertTrue(Lesson(prog).compile().startswith(b'LEGO'))
        bench = Bench(**case)
        result = Machine(prog, bench).run(135)
        self.assertTrue(result['complete'])
        if len(bench.labels) == 7:
            names = ["12 mm block", "36 mm block", "Sample A", "Sample B",
                     "Sample A", "Sample B", "12 mm block"]
            self.assertEqual(bench.labels, [(label, "Load 100 g") for label in names])
        if any("thicker" in str(t) for t in bench.screen.values()):
            self.assertEqual(bench.screen["0,0"][0], "100 g / mm")
        self.assertFalse(any(e[1] == 'power' for e in result['events']))
        return [e[2] for e in result['events'] if e[1] == 'write'], result['variables']

    def test_loaded(self):
        for mass in (99, 101):
            for gain in (.97, 1.03):
                for datum in (158, 170):
                    for a, b, expected in [(16,40,'B thicker'),(40,16,'A thicker')]:
                        out,v = self.exercise(a=a,b=b,mass=mass,gain=gain,datum=datum,error=1)
                        self.assertIn(expected, out)
                        self.assertAlmostEqual(v['a'],a-2,delta=2)
                        self.assertAlmostEqual(v['b'],b-2,delta=2)

    def test_reject(self):
        for fault in ('held','cancel','lost','floor','flat','tilt','creep','moved'):
            with self.subTest(fault=fault):
                out,_ = self.exercise(fault=fault)
                self.assertFalse(any('thicker' in str(x) for x in out))
        for case in (dict(a=16,b=16),dict(a=16,b=29),dict(a=8),dict(b=47)):
            out,_ = self.exercise(**case)
            self.assertFalse(any('thicker' in str(x) for x in out))
