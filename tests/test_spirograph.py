"""Check the LCD preview and the three independent drives offline."""
import math
import re
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator
from models import PROFILES
from tests.test_profiles import snippet

KEY = 'spirograph'
ROOT = Path(__file__).parents[1] / 'robots' / KEY


class Plot(Simulator):
    preview = None

    def log(self, *event):
        self.trace.append([self.now, *event])

    def advance(self, seconds):
        before = self.position.copy()
        super().advance(seconds)
        for port, gain in self.inputs.get('gain', {}).items():
            self.position[port] = before[port] + gain * (self.position[port] - before[port])

    def display(self, op, args):
        if op == 'clear' and '0,10' in self.screen:
            self.preview = self.screen.copy()
        super().display(op, args)


class SpirographTests(TestCase):
    def test_roles(self):
        cls = PROFILES[KEY].configure(table='B', left_crank='A', right_crank='D')
        self.assertEqual(cls.profile.wiring, {'A': 'large', 'B': 'medium', 'D': 'large'})
        self.assertEqual(snippet(cls, ['r.try_table()']).motor_mask, 2)

    def draw(self, name='numbers', edits=(), **inputs):
        source = (ROOT / (name + '.py')).read_text()
        for old, new in edits:
            self.assertIn(old, source)
            source = source.replace(old, new)
        program = from_python(source, wrapper_module='studio')
        self.assertTrue(Lesson(program).compile().startswith(b'LEGO'))
        sim = Plot({'button0': [[12, 3], [12.4, 0]], **inputs})
        result = Machine(program, sim).run(70)
        self.assertTrue(result['complete'])
        for port in set(re.findall(r'^[ ]*(?:LEFT|RIGHT|TABLE) = "(.)"', source, re.M)):
            events = [e for e in result['events'] if e[1] in ('power','stop') and e[2] == port]
            self.assertEqual(events[-1][1], 'stop')
            for event in events:
                if event[1] == 'power':
                    self.assertGreaterEqual(event[0], 12.4)
                    self.assertTrue(0 < event[3][0] <= 35)
        return sim

    def check_preview(self, sim, expected=None):
        self.assertEqual(sim.screen['0,0'][0], 'Lift pen')
        ratios = [int(sim.preview['0,'+str(y)][0]) for y in (10,40,70)]
        if expected:
            self.assertEqual(ratios, expected)
        self.assertEqual(math.gcd(*ratios), 1)
        self.assertTrue(all(1 <= k <= 7 for k in ratios))
        for k, p in zip(ratios, 'ADC'):
            self.assertAlmostEqual(sim.position[p], 360*k, delta=1.5)
        lines = [e for e in sim.trace if e[1] == 'line']
        self.assertEqual(len(lines), 420)
        self.assertEqual(lines[0][2:4], lines[-1][4:6])
        for _, _, _, _, x, y in lines:
            self.assertTrue(54 <= x < 178 and 0 <= y < 128)

    def test_completed(self):
        for name, turns in [('clover',[3,3,1]),('rosette',[4,4,7]),('orbit',[2,5,3]),
                            ('numbers',[2,3,5]),('surprise',None)]:
            with self.subTest(name=name):
                self.check_preview(self.draw(name), turns)

    def test_first_return_and_slower_table(self):
        self.check_preview(self.draw(edits=[('right = 3','right = 4'),('table = 5','table = 6')],
                                     gain={'C': .55}), [1,2,3])

    def test_invalid(self):
        for bad in ['0', '8', '2.5']:
            sim = self.draw(edits=[('table = 5','table = '+bad)])
            self.assertEqual(sim.screen['0,0'][0], 'Stopped')
            self.assertFalse(any(e[1] == 'power' for e in sim.trace))

    def test_faults(self):
        for fault in [{'gain': {p: 0}} for p in 'ADC'] + [
            {'gain': {'D': -1}}, {'gain': {'C': .025}},
            {'button0': [[12,3],[12.4,0],[13,2]]}]:
            with self.subTest(fault=fault):
                sim = self.draw(**fault)
                self.assertEqual(sim.screen['0,0'][0], 'Stopped')
                self.assertLess(max(e[0] for e in sim.trace if e[1] == 'power'),13.5)

    def test_port_edits(self):
        edits = [('LEFT = "A"', 'LEFT = "D"'), ('RIGHT = "D"', 'RIGHT = "C"'),
                 ('TABLE = "C"', 'TABLE = "A"')]
        for name in ['clover','rosette','orbit','numbers','surprise']:
            for change in edits:
                with self.subTest(name=name, edit=change):
                    sim = self.draw(name, edits=[change])
                    self.assertEqual(sim.screen['0,0'][0], 'Stopped')
                    self.assertIsNone(sim.preview)
                    self.assertFalse(any(e[1] == 'power' for e in sim.trace))
        sim = self.draw(edits=edits)
        self.assertEqual(sim.screen['0,0'][0], 'Lift pen')
        for port, turns in zip('DCA', (2,3,5)):
            self.assertAlmostEqual(sim.position[port], 360*turns, delta=1.5)
        for invalid in ['2','AD','']:
            with self.assertRaises(ValueError):
                self.draw(edits=[('LEFT = "A"', f'LEFT = "{invalid}"')])


def ink(a, d, c):
    """Nib location in mm from the two crank centres and equal 80 mm rods."""
    import cmath
    left = 8j*cmath.exp(-1j*math.radians(a))
    right = 96+8j*cmath.exp(1j*math.radians(d))
    axis = right-left
    wrist = (left+right)/2 + 1j*axis/abs(axis)*math.sqrt(80**2-abs(axis)**2/4)
    nib = left + (wrist-left)*(104+8j)/80
    return (nib-56-88j)*cmath.exp(1j*math.radians(c))


class Paper(Plot):
    def __init__(self, start=(0,0), table=1, gap=8.5, barrel=8.1, mass=8, brake=0):
        super().__init__({"button0":[[12,3],[12.4,0]],"gain":{"A":.94,"D":.90,"C":.8}})
        self.start, self.table = start, table
        # 24 mm bearing spacing and overhang, guide/nib drag 0.25/0.4.
        self.pressure = mass*.00981/(1+.25*.4*3) if gap > barrel else 0
        self.dots = []
        self.brake = brake

    def advance(self, seconds):
        if not self.running and self.position["C"] >= 1078.5 and self.brake:
            self.position["C"] += self.brake
            self.brake = 0
        super().advance(seconds)
        if self.now >= 12.4:
            a,d,c = [self.position[p] for p in "ADC"]
            self.dots.append(ink(a+self.start[0],d+self.start[1],c*self.table))

    def quality(self):
        preview = [complex(x-114,58-y)/3 for _,op,*rest in self.trace if op=="line"
                   for x,y in [rest[2:4]]]
        # Sampled two-way separation catches missing lobes and stray strokes.
        trace = self.dots[::3]+self.dots[-1:]
        def directed(a,b):
            return max(min(abs(p-q) for q in b) for p in a)
        error = max(directed(trace,preview),directed(preview,trace))
        closure = abs(self.dots[-1]-self.dots[0])
        return closure,error,max(map(abs,self.dots)),self.pressure

    def matches(self):
        closure,error,radius,pressure = self.quality()
        return closure <= .8 and error <= 1.7 and radius < 25 and pressure >= .04


class InkTests(TestCase):
    def plot(self, file, paper, ratios=None):
        s = (ROOT/(file+".py")).read_text()
        if ratios:
            for k,v in zip(["left","right","table"],ratios):
                s = re.sub(rf"    {k} = \d+\n", f"    {k} = {v}\n", s, count=1)
        result = Machine(from_python(s, wrapper_module="studio"),paper,seed=17).run(75)
        self.assertTrue(result["complete"])
        self.assertFalse(paper.running)
        return paper.screen["0,0"][0]

    def test_ink(self):
        for file in ("clover","orbit","rosette","numbers","surprise"):
            paper = Paper()
            self.assertEqual(self.plot(file,paper),"Lift pen")
            self.assertTrue(paper.matches(), (file,paper.quality()))
            lost = Paper(table=0)
            self.assertEqual(self.plot(file,lost),"Lift pen")
            self.assertFalse(lost.matches())
        for ratios in [(7,1,1),(1,7,6)]:
            paper = Paper()
            self.assertEqual(self.plot("numbers",paper,ratios),"Lift pen")
            self.assertTrue(paper.matches(),paper.quality())

    def test_reset_and_contact(self):
        for paper in (Paper(start=(32.47,24.44)), Paper(gap=8.3,barrel=8.3)):
            self.assertEqual(self.plot("orbit",paper),"Lift pen")
            self.assertFalse(paper.matches())
        self.assertEqual(self.plot("orbit",Paper(brake=8)),"Stopped")
        repeat = Paper(mass=6,barrel=8.3)
        self.assertEqual(self.plot("orbit",repeat),"Lift pen")
        self.assertTrue(repeat.matches())

    def test_layer_marks_and_drag(self):
        # Two anchors opposite each other, one on each side of a diameter.
        # Treat adhesive strength as an input, not an observed material value.
        load = .05 * 21 + .1
        self.assertGreater(2 * .03 * 20, load)
        self.assertLess(2 * .02 * 20, load)
        self.assertGreater(23 - 17.28 - 1.6 - .78 - 1, 2)
        for hub, card, sheet in [(0, 0, 0), (5, 5, 5), (0, 2, 2), (0, 0, 2)]:
            def offset(angle, radius):
                return abs(2 * radius * math.sin(math.radians(angle) / 2))
            self.assertEqual(offset(card - hub, 21) > .5, hub != card)
            self.assertEqual(offset(sheet - card, 26) > .5, sheet != card)
        for ratio in (.98, 1.):
            paper = Paper(table=ratio, gap=8.3, barrel=8.1, mass=6)
            self.assertEqual(self.plot("clover", paper), "Lift pen")
            self.assertEqual(paper.matches(), ratio == 1.)

    def test_outer_stays(self):
        import json
        model = json.loads((ROOT / "cad/plan.json").read_text())
        positions = {}
        for row in (ROOT / "cad/model.ldr").read_text().splitlines():
            if row.startswith("0 !BRICKSTUDIO ID "):
                key = int(row.split()[-1])
            if row.startswith("1 "):
                positions[key] = tuple(map(float, row.split()[2:5]))
        for suffix, free in (("a", 4), ("d", 12)):
            steps = {s["id"]: [positions[k] for k in s["refs"]] for s in model["steps"]}
            x,y,z = steps["long-tie-"+suffix][0]
            for step in ("blocks", "support-ring", "lock-tie"):
                for a,b,c in steps[step+"-"+suffix]:
                    self.assertEqual((a,c), (x,z))
            self.assertEqual(y+120, steps["blocks-"+suffix][-1][1]+10)
            self.assertEqual((steps["lock-tie-"+suffix][0][1]-5-y+120)*.4, free)
            self.assertGreater(math.pi**2 * 1000 * math.pi * 3**4 / (64*56**2), 12)
