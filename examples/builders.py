"""A finite offline challenge for each additional build."""

from builders import (
    CableCar,
    BallStaircase, CandyMachine, CardDispenser, CardShuffler, ChebyshevWalker,
    ChebyshevWheelchair, ClockTwo, DroidBotModelC, EggDecorator, EggDecoratorCore,
    Ev3RamCoinPusher, Ev3RamNeverEndingGame, Ev3RamNeverEndingGameCore, Ev3RamRadar,
    Ev3RamTableTennis, FormulaEV3, HandWheel, LavaR3x, Mechanism, OneMotorRover, OpenRocker,
    RopeMaker, Rudolph, SampleLab, Sk3tchBot, Snatch3r, Spirograph)
from robot import brick_lesson


@brick_lesson(robot=BallStaircase)
def check_stair_crank(r):
    r.try_crank()


@brick_lesson(robot=ChebyshevWalker)
def check_crank(r):
    if r.button(3):
        r.test_crank()


@brick_lesson(robot=RopeMaker)
def empty_eyes(r):
    if r.button(3):
        r.test_head()
        r.test_sled()


@brick_lesson(robot=OneMotorRover)
def check_selector(r):
    r.try_selector()


@brick_lesson(robot=ChebyshevWheelchair)
def check_hands(r):
    r.test_hands()


@brick_lesson(robot=Spirograph)
def check_table_turn(r):
    r.try_table()


@brick_lesson(robot=CandyMachine)
def candy(r):
    """Empty test only. Hold Enter at start and release before pressing the switch."""
    if r.button(2):
        empty = r.reflection()
        released = 0
        pressed = 0
        ticks = 0
        while ticks < 100:
            r.wait(0.1)
            ticks += 1
            if r.button(2) or abs(r.reflection() - empty) >= 12:
                released = 0
                pressed = 0
            elif not r.pressed():
                released += 1
                pressed = 0
            elif released >= 3:
                pressed += 1
                if pressed == 3:
                    break
            else:
                released = 0
        if pressed == 3:
            r.dispense()


@brick_lesson(robot=DroidBotModelC)
def test_sockets(r):
    blocked = r.pressed()
    while not r.button(2):
        r.wait(0.1)
    while r.button(2):
        r.wait(0.05)
    if not blocked:
        r.dock()
    else:
        r.show("Check bumper")
        r.stop_all()


@brick_lesson(robot=CardDispenser)
def deal(r):
    while not r.button(2):
        r.wait(0.05)
    r.deal_pair()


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


@brick_lesson(robot=ClockTwo)
def fifty_seconds(r):
    while not r.button(2):
        r.wait(0.05)
    r.fifty_seconds()


@brick_lesson(robot=CardShuffler)
def shuffle_cards(r):
    while not r.button(2):
        r.wait(0.05)
    r.alternate(2)


@brick_lesson(robot=Rudolph)
def nod(r):
    while not r.button(2):
        r.wait(0.05)
    r.tilt(6)
    r.wait(0.3)
    r.tilt(-12)
    r.wait(0.3)
    r.tilt(6)


@brick_lesson(robot=Ev3RamRadar)
def ev3ram_radar(r):
    if r.pressed(2):
        r.signal_switch()
    else:
        r.wait(0.1)


@brick_lesson(robot=Ev3RamNeverEndingGame)
def ev3ram_never_ending_game(r):
    if r.pressed(1):
        r.signal_switch()
    else:
        r.wait(0.1)


@brick_lesson(robot=Ev3RamNeverEndingGameCore)
def ev3ram_never_ending_game_core(r):
    if r.pressed(1):
        r.signal_switch()
    else:
        r.wait(0.1)


@brick_lesson(robot=SampleLab)
def sample_lab_echo(r):
    if r.distance_mm(4) < 165:
        r.signal_echo()
    else:
        r.wait(0.1)


@brick_lesson(robot=OpenRocker)
def open_rocker_contact(r):
    if r.pressed(1):
        r.signal_contact()
    else:
        r.wait(0.1)


@brick_lesson(robot=Mechanism)
def check_paper_scanner(r):
    if r.button(3):
        r.led("green")
    r.wait(0.2)
    r.led("off")


@brick_lesson(robot=Mechanism)
def check_light_follower(r):
    if r.button(3):
        r.led("green")
    r.wait(0.2)
    r.led("off")


@brick_lesson(robot=Mechanism)
def check_paper_conveyor(r):
    if r.button(3):
        r.led("green")
    r.wait(0.2)
    r.led("off")


@brick_lesson(robot=HandWheel)
def check_wave_driver(r):
    if r.button(3):
        r.led("green")
    r.wait(0.2)
    r.led("off")


@brick_lesson(robot=Mechanism)
def check_sorting_carousel(r):
    if r.button(3):
        r.led("green")
    r.wait(0.2)
    r.led("off")


@brick_lesson(robot=Mechanism)
def check_farmers_ferry(r):
    if r.button(3):
        r.led("green")
    r.wait(0.2)
    r.led("off")


@brick_lesson(robot=Ev3RamCoinPusher)
def ev3ram_coin_pusher(r):
    if r.pressed(2):
        r.signal_switch()
    else:
        r.wait(0.1)


@brick_lesson(robot=Ev3RamTableTennis)
def ev3ram_table_tennis(r):
    if r.pressed(1):
        r.signal_switch()
    else:
        r.wait(0.1)


@brick_lesson(robot=CableCar)
def cable_car(r):
    if r.pressed(1):
        r.signal_switch()
    else:
        r.wait(0.1)


def cases(demo):
    yield "cable-car", demo(cable_car, "https://github.com/aacchhee/ev3-models", "Show a green light for the touch input", {1: (16, [1])})
    yield "paper-scanner", demo(check_paper_scanner, "https://github.com/aacchhee/ev3-models/tree/main/robots/paper-scanner", "Check the centre button without moving the mechanism")
    yield "light-follower", demo(check_light_follower, "https://github.com/aacchhee/ev3-models/tree/main/robots/light-follower", "Check the centre button without moving the mechanism")
    yield "paper-conveyor", demo(check_paper_conveyor, "https://github.com/aacchhee/ev3-models/tree/main/robots/paper-conveyor", "Check the centre button without moving the mechanism")
    yield "wave-driver", demo(check_wave_driver, "https://github.com/aacchhee/ev3-models/tree/main/robots/wave-driver", "Check the centre button without moving the mechanism")
    yield "sorting-carousel", demo(check_sorting_carousel, "https://github.com/aacchhee/ev3-models/tree/main/robots/sorting-carousel", "Check the centre button without moving the mechanism")
    yield "farmers-ferry", demo(check_farmers_ferry, "https://github.com/aacchhee/ev3-models/tree/main/robots/farmers-ferry", "Check the centre button without moving the mechanism")
    yield "ball-staircase", demo(check_stair_crank, "https://github.com/aacchhee/ev3-models/tree/main/robots/ball-staircase",
                                  "Take the marble out before the crank test")
    yield "sample-lab", demo(sample_lab_echo, "https://www.fllcasts.com/materials/748-laboratory-a-lego-mindstorms-ev3-experiment-robot",
                           "Fit the loaded 12 mm gauge and check for green below 165 mm", {4: (30, [152])})
    yield "open-rocker", demo(open_rocker_contact, "https://www.fllcasts.com/materials/662-iftx-a-useless-machine-built-from-lego-mindstorms-ev3",
                           "Unplug the motor. Check for green when the switch closes", {1: (16, [1])})
    yield "ev3ram-radar", demo(ev3ram_radar, "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-radar-system/", "Show a green light for the touch input", {2: (16, [1])})
    yield "ev3ram-never-ending-game-core", demo(ev3ram_never_ending_game_core, "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-never-ending-game/", "Show a green light for the touch input", {1: (16, [1])})
    yield "ev3ram-never-ending-game", demo(ev3ram_never_ending_game, "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-never-ending-game/", "Show a green light for the touch input", {1: (16, [1])})
    yield "ev3ram-coin-pusher", demo(ev3ram_coin_pusher, "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-coin-pusher/", "Show a green light for the touch input", {2: (16, [1])})
    yield "ev3ram-table-tennis", demo(ev3ram_table_tennis, "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-tabel-tennis-robot/", "Show a green light for the touch input", {1: (16, [1])})
    yield "ev3ram-clock-2", demo(fifty_seconds, "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-clock-2-0/",
                                 "Advance the hands by 50 seconds", buttons=(2,))
    yield "droidbot-model-c", demo(test_sockets, "https://flltutorials.com/en/robotgame/building/one%20kit%20build/2018/06/18/DroidBot-Model-C.html",
                                "Dock at 5 cm, back off and turn both empty sockets",
                                {4: (16, [0] * 23 + [100, 100, 0, 0, 0])}, buttons=(2, 0))
    yield "ev3ram-card-dispenser", demo(deal, "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-card-dispenser/",
                                       "Feed two cards and centre the chute", {1: (29, [60, 55]), 2: (16, [0, 0])}, (2,))
    yield "ev3ram-card-shuffler", demo(shuffle_cards, "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-card-shuffler/",
                                 "Alternate the rollers twice", {4: (16, [0, 0, 0, 0])}, (2,))
    yield "ev3ram-rudolph", demo(nod, "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-rudolpf-the-rendeer/",
                                 "Tilt the antlers and return to the starting angle", buttons=(2,))
    book = "https://robotsquare.com/books/ev3discovery/"
    yield "chebyshev-walker", demo(check_crank, "https://en.tcheb.ru/plantigrade-machine/",
                                  "Set the walker on a clear level floor. Keep hands away", buttons=(3,))
    yield "rope-maker", demo(empty_eyes, "https://ropesandpoles.blogspot.com/2016/12/lego-machines-to-make-rope.html",
                             "Test the empty eyes with the right button", buttons=(3,))
    yield "one-motor-rover", demo(check_selector, "https://rebrickable.com/mocs/MOC-35999/Will_Heredia/single-motor-line-follower-with-ev3/",
                                  "Hold the wheels clear for the selector test")
    yield "chebyshev-wheelchair", demo(check_hands, "https://en.tcheb.ru/wheelchair/",
                                  "Hold the wheels clear for the hand test")
    yield "spirograph", demo(check_table_turn, "https://www.bartneck.de/2017/07/18/easy-lego-mindstorms-spirograph/",
                                  "Remove the pen before the table test")
    yield "ev3ram-candy-machine", demo(
        candy, "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-sweet-machine/",
        "One empty stroke after a new press", {1: (16, (0, 0, 0, 100, 100, 100)), 4: (29, (40,) * 7)},
        (2, 0, 0, 0, 0, 0, 0), ((620, "D", 50), (940, "D", -50)))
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
