"""The four-pattern program of the Egg Decorator Core, played on virtual motors."""

from math import ceil
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator

SOURCE = (Path(__file__).parents[1] / "robots/egg-decorator-core/patterns.py").read_text(encoding="utf8")
PROGRAM = from_python(SOURCE, wrapper_module="studio")
NAMES = ["Stripes", "Waves", "Zigzag", "Dots"]
CENTRE, RIGHT, DOWN = 2, 3, 5
UP, TOUCH, SIDE = 12, -4, 36


class Shafts(Simulator):
    """Record the time and the three shafts every 20 ms."""

    def __init__(self, buttons):
        super().__init__({"button0": buttons})
        self.path = []

    def advance(self, seconds):
        for _ in range(ceil(seconds / .02) or 1):
            super().advance(seconds / (ceil(seconds / .02) or 1))
            self.path.append((self.now, *(round(self.position[p], 2) for p in "ABC")))


def draw(pattern, stop=None, seconds=80):
    """Start the program, choose a pattern and draw it. Returns the path and the time of the start."""
    buttons, now = [[.5, CENTRE], [.8, 0]], 1.2
    for _ in range(pattern):
        buttons += [[now, RIGHT], [now + .2, 0]]
        now += .4
    buttons += [[now, CENTRE], [now + .2, 0]]
    if stop:
        buttons += [[now + stop, DOWN], [now + stop + 1.2, 0]]
    shafts = Shafts(buttons)
    events = Machine(PROGRAM, shafts, 1).run(seconds if stop is None else now + stop + 7)["events"]
    return shafts.path, now, [e[2] for e in events if e[1] == "write" and e[2] in NAMES]


class Patterns(TestCase):
    def test_compiles(self):
        self.assertTrue(Lesson(PROGRAM).compile().startswith(b"LEGO"))

    def test_waits_for_the_centre_button(self):
        shafts = Shafts([[.2, RIGHT], [.4, 0], [.6, DOWN], [.9, 0]])
        Machine(PROGRAM, shafts, 1).run(3)
        self.assertEqual({p[1:] for p in shafts.path}, {(0, 0, 0)})

    def test_four_different_drawings(self):
        lines = []
        for pattern, name in enumerate(NAMES):
            with self.subTest(name):
                path, start, shown = draw(pattern)
                self.assertEqual(shown[-1], name)
                self.assertTrue(all(TOUCH <= b <= UP and abs(c) <= SIDE + .5 for _, _, b, c in path))
                self.assertEqual(path[-1][2], UP)
                self.assertAlmostEqual(path[-1][3], 0, delta=.51)
                if name in ("Stripes", "Dots"):
                    self.assertTrue(all(p[2] == UP for p, q in zip(path, path[1:]) if p[3] != q[3]))
                lines.append([(a, c) for t, a, b, c in path if t > start and b <= 0])
        rows = [sorted({round(c) for _, c in line}) for line in lines]
        self.assertEqual(rows[0], [-36, -18, 0, 18, 36])
        self.assertEqual(rows[3], [-24, 0, 24])
        self.assertEqual([len({round(a) for a, c in lines[3] if round(c) == row}) for row in rows[3]], [12] * 3)
        crossings = [sum((c > 0) != (d > 0) for (_, c), (_, d) in zip(line, line[1:])) for line in lines]
        self.assertEqual([crossings[1] // 2, crossings[2] // 2], [4, 6])

    def test_down_lifts_the_pen_and_returns_to_the_menu(self):
        for pattern in range(4):
            for stop in (.3, 2.3, 7.9):
                with self.subTest(pattern=pattern, stop=stop):
                    path, start, _ = draw(pattern, stop)
                    rest = [p[1:] for p in path if p[0] > start + stop + 6]
                    self.assertEqual(len(set(rest)), 1)
                    self.assertEqual(rest[0][1], UP)
                    self.assertAlmostEqual(rest[0][2], 0, delta=.51)
