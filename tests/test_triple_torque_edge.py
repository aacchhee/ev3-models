"""The final forward stroke can reach white even when progress is very slow."""
from unittest import TestCase

from ev3libs.machine import Machine
from ev3libs.testing import simulate

from examples.catalog import DEMOS
from outcomes import Result
from tests.test_models import moves
from tests.test_ring_missions import TORQUE, Lane, program


class LastEdge(TestCase):
    def test_last_move_checks_each_edge(self):
        steps = 30
        for edge in (1, 3):
            for final, backs in ((25, 0), (80, 3)):
                dark = [25] * (steps + 4)
                inputs = {1: (29, dark), 3: (29, dark),
                          4: (30, [200 - 3*i for i in range(steps)])}
                inputs[edge] = (29, [25]*steps + [final, 20, 20, 20])
                events, status, _ = simulate(DEMOS[TORQUE].lesson(), inputs=inputs, buttons=[2])
                self.assertEqual(status[-1], Result.DONE)
                travel = moves(events)
                self.assertEqual(len(travel), steps + backs)
                self.assertTrue(all(mask == 6 for mask, _, _ in travel))
                self.assertTrue(all(speed > 0 for _, speed, _ in travel[:steps]))
                self.assertTrue(all(speed < 0 for _, speed, _ in travel[steps:]))

                streams = {port: iter(values) for port, (_, values) in inputs.items()}

                class Slow(Lane):
                    def read(self, kind, port=0):
                        if kind in ("reflection", "distance"):
                            return next(streams[port])
                        return super().read(kind, port)

                lane = Slow(TORQUE, 200)
                self.assertTrue(Machine(program(TORQUE).program, lane).run(60)["complete"])
                self.assertFalse(lane.clearance)
                self.assertFalse(lane.running)
                self.assertEqual([x > 0 for x in lane.strokes], [True]*steps + [False]*backs)
