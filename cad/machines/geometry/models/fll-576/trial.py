"""Offline cup transfer with a positive gate stop and a simulated operator."""
from pathlib import Path
from math import sin, cos, radians, hypot, tan
import sys
from ev3libs import Lesson, Machine, Simulator, from_python


class Lift(Simulator):
    """A transverse paper head, two shelves and a one-way arm support."""
    def __init__(self, rate=1, delay=0, mass=4, fault="", pulse_delay=0, settlement=.70):
        super().__init__()
        self.rate, self.delay, self.mass, self.fault = rate, delay, mass, fault
        self.started = {}
        self.pulse_delay = pulse_delay
        self.settlement = settlement
        self.pending = {}
        self.open_pulses = 0
        self.open_peak = -60.0
        self.locked = self.pinned_open = False
        self.original = None
        self.slide_loss = self.cup_loss = 0.
        self.pin_load = self.released = False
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

    @staticmethod
    def support(deg):
        a = radians(deg)
        return 147.6 + 130*tan(a) - 36/cos(a)

    @staticmethod
    def rise(deg):
        a = radians(deg)
        return 94.1*sin(a) + 36.4*(1-cos(a)) - 2.8

    @staticmethod
    def edge(angle, error=3):
        a = radians(angle)
        centre = 94.1*cos(a) + 36.4*sin(a)
        return 30 - 15 - abs(centre - 97.5) - abs(error)

    @staticmethod
    def entry(rise, offset=25.9, neck=80):
        # Bar underside 113.75 mm, stretched handle at least 113.75 mm.
        return neck - hypot(neck - rise, offset)

    def seat(self):
        # The tooth pitch, seating play and elastic deflection are lengths.
        # Solve for the arm angle instead of treating one degree as one mm.
        self.original = -self.position["D"]
        target = self.support(self.original) - self.settlement
        lo, hi = 0., self.original
        for _ in range(35):
            mid = (lo + hi) / 2
            if self.support(mid) > target:
                hi = mid
            else:
                lo = mid
        self.position["D"] = -lo
        self.held = True

    def witness(self):
        if self.original is None:
            return False
        a = -self.position["D"]
        self.slide_loss = self.support(self.original) - self.support(a)
        self.cup_loss = self.rise(self.original) - self.rise(a)
        return (abs(self.slide_loss) <= 1.000001 and abs(self.cup_loss) <= 1.000001
                and self.fault != "creep")

    def extract(self):
        """Both leads out. Check the two witnesses and lock the open gate."""
        if (self.removed or not self.on_tray or self.locked or self.running
                or self.lost or not self.witness() or self.fault == "no_pin"):
            return False
        # Gate stroke is measured from the physical closing stop, -60.
        if not 60 <= self.position["A"] + 60 <= 68:
            return False
        angle = -self.position["D"]
        actual = self.deck - self.rise(angle)
        if not (6 <= actual <= 8 and 0 <= self.deck <= 48 and 8 <= angle <= 23):
            return False
        # Simulated operator returns the gate by hand to the 60 degree hole.
        self.position["A"] = 0
        self.pinned_open = True
        self.deck += 12
        self.slack = self.deck - self.rise(angle)
        if self.fault == "rebound":
            self.position["A"] = -30
        self.removed = (self.pinned_open and abs(self.position["A"]) <= 1.5
                        and 18 <= self.slack <= 20 and self.withdrawal(angle, self.slack) > 0)
        return self.removed

    def motor(self, ports, speeds, duration, power=False):
        super().motor(ports, speeds, duration, power)
        for p in ports:
            self.pending[p] = self.pulse_delay
            if p == "A" and "Opening" in str(self.screen):
                self.open_pulses += 1

    def display(self, op, args):
        super().display(op,args)
        if op=="led" and args[0]=="orange":
            self.key_time=self.now

    def read(self, kind, port=0):
        if kind == "button":
            page = str(self.screen)
            if self.held and (not self.witness() or self.pin_load):
                return 1
            if self.fault == "held":
                return 2 if "center" in page else 4
            if self.fault == "cancel" and "Lifting" in page:
                return 1
            if self.light == "orange" and .20 < self.now-self.key_time < .36:
                if "Bar in?" in page:
                    return 2 if "center" in page else 4
                if "Seated?" in page and self.gate and self.fault != "empty":
                    if self.fault == "no_lock":
                        return 0
                    self.locked = True
                    return 3
                if "On tray?" in page and self.on_tray and self.fault != "key":
                    if self.locked and self.witness() and 6 <= self.slack <= 8:
                        self.locked = False
                        self.released = True
                    return 5 if self.released else 0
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
            elapsed = min(seconds, max(0, end - (self.now - seconds)))
            pause = min(elapsed, self.pending.get(p, 0))
            self.pending[p] = self.pending.get(p, 0) - pause
            if elapsed > 0:
                delta *= (elapsed - pause) / elapsed
            if p == "A" and "Opening" in page:
                if self.fault == "jamopen" or self.locked:
                    delta = 0
                if self.fault == "backopen" and self.open_pulses > 1:
                    delta = -abs(delta)
            if self.now-self.started[label] <= self.delay or p == self.fault:
                delta=0
            self.position[p] = pos[p]+delta*self.rate
        if self.fault=="reverse":
            self.position["D"]=abs(self.position["D"])
        if self.fault!="missing":
            limit=-34 if self.fault=="jam" else -60
            self.position["A"]=max(limit,self.position["A"])
        if "Opening" in page:
            self.open_peak = max(self.open_peak, self.position["A"])
        if "Check catch" in page and not self.held:
            if self.fault == "drop":
                self.settlement = 5.
            self.seat()
            if self.fault == "slip":
                self.position["A"] += 6
        if self.locked and self.position["A"] > -58.5:
            # Contact at the play limit. The observer cancels on a loaded pin.
            self.position["A"] = -58.5
            self.pin_load = True
        if "Check tray" in page and self.fault == "backslide":
            self.position["A"] = -30
        self.gate = self.fault != "missing" and -64 <= self.position["A"] <= -56
        height = self.rise(-self.position["D"])
        if self.gate and self.mass and not self.on_tray and self.locked:
            self.high = max(height,self.high)
        if "On tray?" in page and self.held and not self.on_tray and self.witness() and self.mass and self.fault != "tray" and self.gate:
            # The tray stays below the cup. The 5 mm board top is zero.
            # Reserve another 12 mm for withdrawal after locking open.
            if height > 10 and height + 7 + 12 <= 60 and self.edge(-self.position["D"]) > 0:
                self.deck = height + 7
                self.slack = self.deck - height
                self.on_tray = 6 <= self.slack <= 8
        if self.on_tray:
            self.slack = self.deck - height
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
    if fault == "key":
        if not (rig.on_tray and rig.locked and rig.gate and not rig.open_pulses):
            raise RuntimeError("Opened without Down")
        return
    if fault in ("jamopen","backopen"):
        if not (rig.on_tray and rig.held and rig.gate and 1 <= rig.open_pulses <= 4):
            raise RuntimeError("Unprotected or prolonged opening jam")
        return
    expected = {"missing": (False,False,False), "drop": (True,True,False),
                "tray": (True,True,True)}
    if (rig.gate, rig.held, "On tray?" in phases) != expected[fault] or "Opening" in phases:
        raise RuntimeError("Unexpected gate or stop phase")


if __name__ == "__main__":
    for mode in ("cup", "load"):
        for problem in ("", "missing", "drop", "tray", "jamopen", "backopen", "key"):
            trial(mode, problem)
