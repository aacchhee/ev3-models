"""Check the actual student entry points, including a held key on reload."""
from pathlib import Path
from unittest import TestCase

from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator


class RestartTests(TestCase):
    def test_held_key_and_cancel(self):
        root = Path(__file__).parents[1]/"robots"
        for robot in ["chebyshev-walker", "chebyshev-wheelchair", "spirograph"]:
            for file in (root/robot).glob("*.py"):
                with self.subTest(path=file):
                    program = from_python(file.read_text(), wrapper_module="studio")
                    for key in ([1, 3] if file.stem=="compare" else [3]):
                        # Allow for the full preview before releasing RIGHT.
                        release = 12 if robot == "spirograph" else .4
                        sim = Simulator({"button0":[[0,key],[release,0],[release+2,2]],"distance2":700})
                        result = Machine(program,sim).run(40)
                        self.assertTrue(result["complete"])
                        self.assertFalse(sim.running)
                        self.assertFalse(any(e[1]=="power" for e in result["events"]))

    def test_shorter_stride_does_not_change_the_trial(self):
        root = Path(__file__).parents[1]/"robots"/"chebyshev-walker"
        for file,turns in [("distance",3),("cup",2)]:
            text = (root/(file+".py")).read_text().replace("stride_mm = 128","stride_mm = 105")
            sim = Simulator({"button0":[[.1,3],[.3,0]]})
            result = Machine(from_python(text,wrapper_module="studio"),sim).run(75)
            self.assertTrue(result["complete"])
            self.assertAlmostEqual(sim.position["B"],turns*360,delta=2)
