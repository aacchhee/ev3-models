"""Offline cup transfer with a positive gate stop and a simulated operator."""
from pathlib import Path
import sys
from ev3libs import Lesson, Machine, Simulator, from_python


class Lift(Simulator):
    """A transverse paper head, two shelves and a one-way arm support."""
    def __init__(self, rate=1, delay=0, mass=4, fault=""):
        super().__init__()
        self.rate, self.delay, self.mass, self.fault = rate, delay, mass, fault
        self.started = {}
        self.gate = self.on_tray = self.held = False
        self.high = self.key_time = 0
        self.lost = False

    def display(self, op, args):
        super().display(op,args)
        if op=="led" and args[0]=="orange":
            self.key_time=self.now

    def read(self, kind, port=0):
        if kind == "button":
            page = str(self.screen)
            if self.fault == "held":
                return 2 if "center" in page else 4
            if self.fault == "cancel" and "Lifting" in page:
                return 1
            if self.light == "orange" and .20 < self.now-self.key_time < .36:
                if "Bar in?" in page:
                    return 2 if "center" in page else 4
                if "Seated?" in page and self.gate and self.fault != "empty":
                    return 3
                if "On tray?" in page and self.held and self.fault != "tray":
                    self.on_tray = True
                    return 5
        return super().read(kind, port)

    def advance(self, seconds):
        from math import radians, sin, cos
        active = dict(self.running)
        pos = self.position.copy()
        super().advance(seconds)
        for p,(v,end) in active.items():
            label = (p,v>0)
            self.started.setdefault(label,self.now-seconds)
            delta=self.position[p]-pos[p]
            if self.now-self.started[label] <= self.delay or p == self.fault:
                delta=0
            self.position[p] = pos[p]+delta*self.rate
        if self.fault=="reverse":
            self.position["D"]=abs(self.position["D"])
        if self.fault!="missing":
            limit=-34 if self.fault=="jam" else -60
            self.position["A"]=max(limit,self.position["A"])
        self.gate = self.position["A"] <= -56
        angle=radians(-self.position["D"])
        # The flexible neck takes up 3 mm before lifting the light cup.
        height=96*sin(angle)+36*(1-cos(angle))-3
        if self.gate and self.mass and not self.on_tray:
            self.high=max(height,self.high)
        if "Check catch" in str(self.screen):
            if not self.held:
                self.position["D"] += 1 if self.fault!="drop" else 5
                if self.fault=="slip":
                    self.position["A"]+=6
            self.held=True
        if self.high and not self.gate and not self.on_tray:
            self.lost=True


def trial(name, fault=""):
    source = Path(__file__).resolve().parents[5] / "robots" / "low-tower-crane" / (name + ".py")
    lesson = Lesson(from_python(source.read_text(encoding="utf8"), wrapper_module="studio"))
    lesson.compile()
    rig = Lift(fault=fault)
    result = Machine(lesson.program, rig).run(110)
    landed = rig.on_tray and rig.held and not rig.gate and not rig.lost and rig.high > 10
    print(name, fault or "normal", round(rig.high, 1), "mm", "landed" if landed else "stopped", rig.screen)
    if rig.running or not result["complete"] or landed == bool(fault):
        raise RuntimeError("Check the simulated load and motor stops")


if __name__ == "__main__":
    for mode in ("cup", "load"):
        for problem in ("", "missing", "drop", "tray"):
            trial(mode, problem)
