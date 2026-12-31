"""Offline cup transfer with a positive gate stop and a simulated operator."""
from pathlib import Path
from math import sin, cos, radians, hypot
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
        self.lost = self.removed = False
        self.deck = self.slack = 0
        self.phases = []

    @staticmethod
    def withdrawal(angle, slack, neck=80):
        """Unused flexible neck with a stationary cup. Local axes follow the shelves."""
        a = radians(angle)
        spare = neck
        # Lift normal to the shelves, move out along them, then lower clear.
        # Include 2 mm of lateral play and sample every 0.1 mm.
        path = ([(0,i/10) for i in range(21)]
                + [(i/10,2) for i in range(201)]
                + [(20,2-i/10) for i in range(301)])
        for travel, lift in path:
            dy = lift*cos(a) + travel*sin(a)
            dz = abs(travel*cos(a) - lift*sin(a)) + 2
            spare = min(spare, neck-hypot(neck-slack+dy,dz))
        return spare

    def extract(self):
        """Simulated operator raises and locks the wedge again before pulling out."""
        if not self.on_tray or self.gate or self.running or self.lost:
            return False
        self.deck += 12
        self.slack += 12
        angle = -self.position["D"]
        self.removed = (5 <= self.deck <= 65 and 18 <= self.slack <= 20
                        and 8 <= angle <= 23 and self.withdrawal(angle, self.slack) > 0)
        return self.removed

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
                if "On tray?" in page and self.on_tray and self.fault != "key":
                    return 5
        return super().read(kind, port)

    def advance(self, seconds):
        page = str(self.screen)
        if not self.phases or self.phases[-1] != page:
            self.phases.append(page)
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
        self.gate = self.fault != "missing" and -64 <= self.position["A"] <= -56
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
        if "On tray?" in page and self.held and self.mass and self.fault != "tray" and self.gate:
            # A 5 mm deck first slides under the base. The wedge then takes
            # up 7 mm beyond contact. Down is allowed only after the landing.
            if height > 5 and 5 <= height + 7 <= 65:
                self.deck = height + 7
                self.slack = self.deck - height
                self.on_tray = 6 <= self.slack <= 8
        if self.high and not self.gate and not self.on_tray:
            self.lost=True


def trial(name, fault=""):
    source = Path(__file__).resolve().parents[5] / "robots" / "low-tower-crane" / (name + ".py")
    lesson = Lesson(from_python(source.read_text(encoding="utf8"), wrapper_module="studio"))
    lesson.compile()
    rig = Lift(fault=fault)
    result = Machine(lesson.program, rig).run(110)
    landed = (rig.on_tray and rig.held and not rig.gate and not rig.lost and rig.high > 10
              and "Check tray" in str(rig.screen) and rig.light=="orange" and rig.extract())
    print(name, fault or "normal", round(rig.high, 1), "mm", "landed" if landed else
          "load insecure" if rig.lost else "stopped", rig.screen)
    if rig.running or not result["complete"] or rig.lost:
        raise RuntimeError("Uncontrolled load or unfinished movement")
    if not fault:
        if not landed:
            raise RuntimeError("Cup did not land and separate")
        return
    if landed or rig.light!="red" or "Support arm" not in str(rig.screen):
        raise RuntimeError("Missing fault indication")
    phases = " ".join(rig.phases)
    expected = {"missing": (False,False,False), "drop": (True,True,False),
                "tray": (True,True,True)}
    if (rig.gate, rig.held, "On tray?" in phases) != expected[fault] or "Opening" in phases:
        raise RuntimeError("Unexpected gate or stop phase")


if __name__ == "__main__":
    for mode in ("cup", "load"):
        for problem in ("", "missing", "drop", "tray"):
            trial(mode, problem)
