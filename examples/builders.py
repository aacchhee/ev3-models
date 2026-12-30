"""A finite offline challenge for each additional build."""

from builders import Rudolph
from builders import EggDecorator, EggDecoratorCore, FormulaEV3, LavaR3x, Sk3tchBot, Snatch3r
from robot import brick_lesson


@brick_lesson(robot=EggDecoratorCore)
def three_dots(r):
    if r.button(2):
        r.pen(12)
        for _ in range(3):
            r.pen(-12)
            r.wait(0.2)
            r.pen(12)
            r.rotate_egg(45)


@brick_lesson(robot=EggDecorator)
def decorate(r):
    if r.button(2):
        r.reset_motor_angle("B")
        r.pen(10)
        r.wave(2)
        r.pen(-10)
        rotation = r.motor_angle("B")
        r.log(rotation)


@brick_lesson(robot=FormulaEV3)
def race(r):
    for _ in range(4):
        r.race_step()
        r.wait(0.1)


@brick_lesson(robot=Sk3tchBot)
def sketch(r):
    r.center()
    x = 89
    y = 64
    for _ in range(10):
        r.wait(0.1)
        column = r.dial_x()
        row = r.dial_y()
        r.line(x, y, column, row)
        r.log(column, row)
        x = column
        y = row


@brick_lesson(robot=Snatch3r)
def fetch(r):
    if r.button(2):
        if r.seek():
            r.grip_step()
        else:
            r.show("Beacon not reached")


@brick_lesson(robot=LavaR3x)
def walk(r):
    key = r.remote()
    if key == 5:
        r.walk_cycle()
    elif key == 9:
        r.look(15)
        r.show("Hello")
        r.look(-15)


@brick_lesson(robot=Rudolph)
def nod(r):
    while not r.button(2):
        r.wait(0.05)
    r.tilt(6)
    r.wait(0.3)
    r.tilt(-12)
    r.wait(0.3)
    r.tilt(6)


def cases(demo):
    yield "ev3ram-rudolph", demo(nod, "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-rudolpf-the-rendeer/",
                                 "Tilt the antlers and return to the starting angle", buttons=(2,))
    book = "https://robotsquare.com/books/ev3discovery/"
    yield "egg-decorator-core", demo(three_dots, "https://www.youtube.com/watch?v=1yc62Ku6-4I",
                                      "Draw three dots one eighth of a turn apart", buttons=(2,))
    yield "egg-decorator", demo(decorate, "https://www.youtube.com/watch?v=1yc62Ku6-4I",
                                 "Two alternating pen sweeps", buttons=(2,))
    yield "formula-ev3", demo(race, book, "Steer, advance and recenter", {4: (33, (1, 5, 3, 0))})
    yield "sk3tchbot", demo(sketch, book, "Draw using two passive motor encoders")
    yield "snatch3r", demo(fetch, book, "Seek a beacon and test the grabber limit",
                           {1: (16, (0,)), 4: (33, ((-12, 55), (3, 31), (1, 12)))}, (2,))
    yield "lava-r3x", demo(walk, book, "Alternating leg gestures with a switch interlock",
                           {1: (16, (0, 0)), 4: (33, (5,))})
