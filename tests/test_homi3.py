"""Run the actual Studio lesson bodies with a differential chassis and an optical spot."""
import ast
import math
from pathlib import Path
from unittest import TestCase

HERE = Path(__file__).resolve().parents[1] / 'robots/homi3'


def run(name, table):
    tree = ast.parse((HERE / f'{name}.py').read_text())
    function = next(x for x in tree.body if isinstance(x, ast.FunctionDef))
    function.decorator_list = []
    function.args.args[0].annotation = None
    env = {'ClassroomRobot': object}
    exec(compile(ast.Module([function], type_ignores=[]), name, 'exec'), env)
    env['lesson'](table)


class Track:
    def __init__(self, offset=0, black=10, white=80, slip=0, radius=0, direction=1):
        self.x, self.y, self.theta = 62 + offset, -40, 0
        self.samples = [black, white]
        self.radius, self.direction = radius, direction
        self.slip, self.elapsed, self.moves = slip, 0, 0
        self.halt, self.fault, self.stripes = False, False, False
        self.beeped = 0
        self.screen, self.braked = {}, set()

    def spot(self):
        return (self.x - 62*math.cos(self.theta) + 40*math.sin(self.theta),
                self.y + 62*math.sin(self.theta) + 40*math.cos(self.theta))

    def error(self):
        x, y = self.spot()
        if not self.radius:
            return x
        return x - self.direction*(self.radius - math.sqrt(self.radius**2-y**2))

    def wheels(self, a, b):
        self.pair = a, b

    def wait_button(self, key, state):
        pass

    def button_is(self, key):
        return self.halt

    def write(self, text, line):
        self.screen[line] = text

    def reset_timer(self):
        self.elapsed = 0

    def timer(self):
        return self.elapsed

    def wait(self, seconds):
        self.elapsed += seconds

    def motor_stop(self, motor):
        self.braked.add(motor)

    def beep(self, hz, seconds):
        self.beeped += 1
        self.wait(seconds)

    def reflection(self, sensor):
        if sensor != 1:
            raise ValueError(sensor)
        if self.samples:
            return self.samples.pop(0)
        if self.fault:
            return -1
        if self.stripes:
            return 10 if 30 <= self.spot()[1] % 75 < 50 else 80
        return max(10, min(80, 45 - 8*self.error()))

    def color_is(self, sensor, color):
        return sensor == 1 and color == 'red' and 262 <= self.spot()[1] <= 310

    def drive(self, turn, amount, unit, speed):
        if self.pair != ('B', 'C') or unit != 'degrees':
            raise ValueError('Check wheel roles and distance')
        distance = math.radians(amount) * 21.6
        left = distance * (1 + min(0, turn)/50) * (1-self.slip)
        right = distance * (1 - max(0, turn)/50)
        yaw = (left-right)/128
        self.x += .5*(left+right)*math.sin(self.theta+yaw/2)
        self.y += .5*(left+right)*math.cos(self.theta+yaw/2)
        self.theta += yaw
        self.moves += 1
        self.elapsed += amount/(speed*7)


class FloorTests(TestCase):
    def test_edge_both_sides(self):
        for offset in (-2, 2):
            for slip in (0, .05, .1):
                floor = Track(offset, slip=slip)
                run('edge', floor)
                self.assertEqual(floor.moves, 5)
                self.assertLess(abs(floor.error()), abs(offset))
                self.assertGreater(floor.spot()[1], 19)

    def test_bends_and_bay(self):
        for direction in (-1, 1):
            for slip in (0, .07):
                floor = Track(2, radius=1000, direction=direction, slip=slip)
                run('road', floor)
                self.assertLess(abs(floor.error()), 4)
                self.assertEqual(floor.screen[6], 'Red')
                self.assertGreaterEqual(floor.spot()[1], 262)
                self.assertEqual(floor.braked, {'B', 'C'})

    def test_count_once_per_stripe(self):
        floor = Track()
        floor.stripes = True
        run('stripes', floor)
        self.assertEqual(floor.beeped, 3)
        self.assertTrue(180 <= floor.spot()[1] < 200)

    def test_contrast_stop_and_fault(self):
        for name in ['edge', 'road', 'stripes']:
            for case in ('halt', 'fault', 'contrast'):
                floor = Track(white=29 if case == 'contrast' else 80)
                setattr(floor, case, True)
                run(name, floor)
                self.assertEqual(floor.moves, 0)


class GuideTests(TestCase):
    def test_assembly_and_service(self):
        import json
        root = HERE.parents[1]
        plan = json.loads((root / json.loads((HERE/'robot.json').read_text())['plan']).read_text())
        reader = json.loads((HERE / 'guide/model.json').read_text())
        self.assertEqual([a['id'] for a in plan['steps'] if a.get('optional')],
                         ['disconnect', 'release', 'lift'])
        self.assertEqual([a['parts'] for a in reader['steps'][-3:]], ['', '', ''])
        self.assertEqual(reader['extra'][0][0], 'Change the batteries')
        for n, (a, b) in enumerate(zip(plan['steps'], reader['steps'], strict=True), 1):
            self.assertEqual(['\n'.join(x) for x in a['text']], b['text'])
            self.assertTrue((HERE / 'guide' / f'{n}.webp').is_file())
        self.assertEqual({r['port']: r['device'] for r in plan['routes'].values()},
                         {'A': 148, 'B': 2, 'C': 6, '1': 221})
