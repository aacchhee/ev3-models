"""Simulated ball centres on a level floor. Lengths are in millimetres."""
from itertools import product
from math import cos, sin, radians, sqrt
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator, from_python
from models import robot_for


class Floor(Simulator):
    # D swings a row of three parallel 32140 beams per lane. Bound each
    # section at the four holes and the toe with a 3.6 mm radius shell.
    pads = ((8, 0), (16, 0), (24, 0), (24, -8))
    def __init__(self, rate=1, traction=1, radius=20, setup=0, fault=""):
        super().__init__()
        self.rate, self.grip, self.radius, self.setup, self.fault = rate, traction, radius, setup, fault
        self.car = 0
        self.z = [29.,31.]
        self.speed = [0.,0.]
        self.pushed = [False,False]
        self.blocked = [False,False]
        self.checks = []
        self.stuck = False
        self.peak = 0
        self.when = -1
        self.trip = None
        self.tap_at = None

    def display(self,op,args):
        super().display(op,args)
        if op=="led" and args[0]=="orange":
            self.when=self.now
            self.checks.append((self.car, tuple(self.z),self.position["D"]))

    def read(self,kind,port=0):
        if kind=="button":
            if self.tap_at is not None and self.tap_at <= self.now < self.tap_at+.05:
                return 1
            if self.fault=="tap" and self.trip is not None and self.trip <= self.now <= self.trip+.16:
                return 1
            if self.fault=="held":return 2
            if self.fault=="cancel" and self.now>1:return 1
            if self.fault=="one" and len(self.checks)==2:return 0
            if self.fault=="wait" and len(self.checks)==4:return 0
            if self.fault=="abort" and len(self.checks)==3:return 1
            if self.fault=="stale" and len(self.checks)==3:return 2
            if self.light=="orange" and .18<self.now-self.when<.35:
                if len(self.checks) in (2,3,4) and max(self.z)>-22:return 0
                return 2
            return 0
        return super().read(kind, port)

    def limit(self,deg):
        # Front is positive. The rear face is 60 mm behind the shaft.
        # The pitched chassis changes the effective shaft height. Allow
        # 1.5 mm of height variation and up to 6 degrees of indexing error.
        a=radians(deg+self.setup)
        below=54.5+self.setup*.25-self.radius
        front=10000.
        for y,z in self.pads:
            dy=below-y*cos(a)+z*sin(a)
            if abs(dy)<self.radius+3.6:
                front=min(front,y*sin(a)+z*cos(a)-sqrt((self.radius+3.6)**2-dy**2))
        return front

    def advance(self,seconds):
        initial=self.position.copy()
        super().advance(seconds)
        delta={}
        for p in "BCD":
            scale = 0 if self.fault==p else self.rate
            if p=="D" and self.fault=="wrong":scale *= -1
            if self.fault=="slip" and p=="D" and len(self.checks)>=2:
                self.position["D"]+=8
            delta[p]=scale*(self.position[p]-initial[p])
            self.position[p]=initial[p]+delta[p]
        if self.trip is None and self.position["D"] < -117 and self.fault in ("tap","nudge"):
            self.trip=self.now
            if self.fault=="nudge":
                self.position["B"]+=50
        if self.fault in ("skew","coast") and self.trip is None and self.position["B"]>91 and not self.running and seconds>0:
            self.trip=self.now
            self.position["B"]+=9
            if self.fault=="skew":
                self.position["C"]-=5
        if seconds<1e-8:return
        slices=max(1,int(seconds/.01+.9999))
        dt=seconds/slices
        dx=28*radians((delta["B"]+delta["C"])/2)*self.grip/slices
        for step in range(slices):
            self.car+=dx
            self.peak=max(self.peak,self.car)
            angle=120+initial["D"]+delta["D"]*(step+1)/slices
            bound=self.limit(angle)
            rear=-60+self.radius
            if bound<rear:self.stuck=True
            for i,v in enumerate(self.speed):
                z=self.z[i]+v*dt-dx
                # Rolling resistance 0.08 and 0.20 m/s², inelastic pushes.
                v=(1 if v>0 else -1)*max(0,abs(v)-(80+120*i)*dt)
                if z<rear:
                    z=rear
                    v=dx/dt
                # The shaft turns but one row has slipped out of mesh.
                missing = self.fault == "row"+str(i) and len(self.checks)>=2
                if z>bound and not missing:
                    if delta["D"]<0:self.pushed[i]=True
                    if dx<0:self.blocked[i]=True
                    z=bound
                    v=dx/dt
                self.z[i],self.speed[i]=z,v


class Collector(TestCase):
    @classmethod
    def setUpClass(cls):
        folder=Path(__file__).resolve().parents[1]/"robots/twin-ball-collector"
        cls.lessons={p.stem:Lesson(from_python(p.read_text(),wrapper_module="studio"))for p in folder.glob("*.py")}

    def play(self,name,floor,ok):
        result=Machine(self.lessons[name].program,floor).run(130)
        self.assertTrue(result["complete"])
        self.assertFalse(floor.running)
        self.assertEqual(floor.light,"orange" if ok else "red",(name,floor.checks,floor.fault))
        self.assertTrue(all(floor.stopped[p]=="brake" for p in "BCD"))

    def test_floor(self):
        for name,rate,grip,radius,setup in product(self.lessons,(.72,1.25),(.8,1),(19.8,20.2),(-6,6)):
            f=Floor(rate,grip,radius,setup)
            self.play(name,f,True)
            evidence=(name,rate,grip,radius,setup,f.checks,f.z)
            self.assertTrue(all(f.pushed) and all(f.blocked),evidence)
            self.assertFalse(f.stuck,evidence)
            self.assertEqual(len(f.checks),5)
            self.assertGreater(min(f.checks[1][0],f.checks[3][0]),60)
            self.assertGreater(f.checks[1][0],f.checks[2][0]+20)
            self.assertGreater(f.checks[3][0],f.checks[2][0]+30)
            for car,z,angle in f.checks[1:4]:
                self.assertLess(max(z),-22,evidence)
                self.assertLess(abs(angle+120),6)
                self.assertGreater(car,0)
            # 11L divider ends 28 mm forward of the shaft. Require both
            # rear surfaces of the balls beyond it, including 6 mm of play.
            self.assertGreater(min(f.z)-radius,34,evidence)
            self.assertLess(abs(f.position["D"]),6)
            self.assertGreater(f.peak-f.car,110)

    def test_retention_before_reseating(self):
        for name, fault in product(self.lessons, ("row0","row1","abort","stale")):
            with self.subTest(name=name,fault=fault):
                f=Floor(fault=fault)
                self.play(name,f,False)
                self.assertEqual(len(f.checks),3)
                self.assertAlmostEqual(f.car,f.checks[2][0])
                self.assertLess(f.position["D"],-110)
                if fault.startswith("row"):
                    side=int(fault[-1])
                    self.assertGreater(f.checks[2][1][side],-22)
                    self.assertLess(f.checks[2][1][1-side],-22)

    def test_faults(self):
        for fault in ("B","C","D","wrong","held","cancel","one","wait","slip"):
            f=Floor(fault=fault)
            self.play("carry",f,False)
            if fault in ("one","wait"):self.assertLess(f.position["D"],-110)

    def test_last_gate_pulse(self):
        for name in self.lessons:
            for fault in ("tap","nudge"):
                f=Floor(fault=fault)
                self.play(name,f,False)
                self.assertIsNotNone(f.trip)
                self.assertLess(f.peak,52)

    def test_settled_wheels_and_short_cancellation(self):
        for name in self.lessons:
            for fault in ("skew","coast"):
                f=Floor(fault=fault)
                self.play(name,f,False)
                self.assertIsNotNone(f.trip)
                self.assertEqual(f.position["D"],0)
            for at in (.245, .259, 1.44, 1.86, 2.105, 3.975, 5.067, 9.505):
                f=Floor()
                f.tap_at=at
                self.play(name,f,False)
                self.assertLess(f.now,at+2.15)

    def test_ports(self):
        self.assertEqual(set(self.lessons),{"collect","carry","retain"})
        self.assertEqual(robot_for("twin-ball-collector").profile.roles,{"left":"B","right":"C","paddles":"D"})
        for lesson in self.lessons.values():self.assertTrue(lesson.compile().startswith(b"LEGO"))
