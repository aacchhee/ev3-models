"""KRAZ3 by Marc-André Bazergui. Coordinates in studs, +Z toward the display, +Y down.

The origin is midway between the two drive hubs. +X is on the left as you look at the display.
One step for each numbered step of the LEGO booklet, more for a yellow box with many parts.
"""
import sys
from math import acos, atan2, cos, degrees, dist, hypot, radians, sin, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import part

SITE = dict(title='KRAZ3', designer='Marc-André Bazergui', cables={'25 cm': 4, '35 cm': 1, '50 cm': 1}, ports={
    'A': ['medium motor, head and arms', 'mellomstor motor, hode og armer', 'средний мотор, голова и руки', 'mittlerer Motor, Kopf und Arme'],
    'B': ['large motor, left track as you look at the display', 'stor motor, venstre belte sett mot skjermen', 'большой мотор, левая гусеница, если смотреть на экран', 'großer Motor, linke Kette beim Blick auf das Display'],
    'C': ['large motor, right track', 'stor motor, høyre belte', 'большой мотор, правая гусеница', 'großer Motor, rechte Kette'],
    '1': ['touch sensor', 'trykksensor', 'датчик касания', 'Berührungssensor'],
    '3': ['colour sensor', 'fargesensor', 'датчик цвета', 'Farbsensor'],
    '4': ['infrared sensor', 'infrarød sensor', 'инфракрасный датчик', 'Infrarotsensor']})
SHA256 = '3c12bd55982a7344feea1a7c29e05b4c1aaffff06bc188e3201c5c7e3fe15f9d'
# The booklet shows the robot from these corners, 23 degrees from above. LEFT and RIGHT are seen towards the display.
FRONT_LEFT, FRONT_RIGHT, BACK_LEFT, BACK_RIGHT = [1, -.6, 1], [-1, -.6, 1], [1, -.6, -1], [-1, -.6, -1]
BEHIND = [-.7, -.6, -1]
EYE = FRONT_RIGHT
STEPS = []
FOCUS, DETAILS, PULL, ARROWS, ZOOM, POSE, PARKED, CABLES = {}, {}, {}, {}, {}, {}, {}, {}  # See bonus.py.
BLACK, BLUE, RED, YELLOW, WHITE, TAN, DARK_TAN, GREY, DARK = 0, 1, 4, 14, 15, 19, 28, 71, 72
BOX, MORE = 'box', 'more'
sides = 1, -1
WAY = 0, 0, 0
TURN = []  # Turns of every part placed while a subassembly is tilted: (from axis, to axis, degrees, centre).
unit = None  # First step of the unit on the table.
docked = ()  # The #n of the unit that dock() moved last.


def stage(first, last, eye, text, table=False):
    """Pages of the booklet, camera side and one line of text per language.

    On the table only the unit in work is drawn, with table=BOX only the parts of this step,
    as in the small yellow box of the booklet. table=MORE goes on with the parts in the box.
    """
    global rows, unit
    rows = []
    STEPS.append((first, last, text.strip().split('\n'), rows, eye))
    n = len(STEPS)
    unit = table and (unit or n)
    if table:
        FOCUS[n] = {BOX: n, MORE: FOCUS.get(n-1)}.get(table, unit)
    way()


def label(n=None):
    return f'{n or len(STEPS):02}'


def count():
    return sum(len(step[3]) for step in STEPS)


def since(step):
    """The #n of all parts from this step on."""
    return range(1+sum(len(s[3]) for s in STEPS[:step-1]), count()+1)


def turned(point, turns):
    point = list(point)
    for i, j, angle, centre in turns:
        c, s = cos(radians(angle)), sin(radians(angle))
        u, v = point[i]-centre[i], point[j]-centre[j]
        point[i], point[j] = centre[i] + c*u - s*v, centre[j] + s*u + c*v
    return point


def aim(x, y, z):
    """A direction in studs of the tilted subassembly as a world vector in LDU."""
    return tuple(20*(p-q) for p, q in zip(turned((x, y, z), TURN), turned((0, 0, 0), TURN)))


def spot(x, y, z):
    return tuple(20*v for v in turned((x, y, z), TURN))


def way(x=0, y=0, z=0):
    """Draw the next parts of this step pulled back by this much."""
    global WAY
    WAY = x, y, z


def move(parts, x=0, y=0, z=0):
    """Draw these #n pulled back too. Without a shift they only keep their full colour."""
    PULL.setdefault(label(), []).append((parts, aim(x, y, z)))


def dock(x=0, y=0, z=0, start=None):
    """The unit from the table goes in now, or all parts from step start on. It has its full colour."""
    global docked
    if start or FOCUS.get(len(STEPS)-1):
        docked = since(start or FOCUS[len(STEPS)-1])
    move(docked, x, y, z)


def arrow(*points):
    """An arrow through these places in studs."""
    ARROWS.setdefault(label(), []).append([spot(*p) for p in points])


def pose(parts, i, j, angle, centre, shift=(0, 0, 0), n=None):
    """Draw these #n in another place, turned from axis i to axis j of the subassembly and then shifted."""
    middle, moved = spot(*centre), aim(*shift)
    axes = [[v/20 for v in aim(*(int(k == a) for k in range(3)))] for a in range(3)]

    def spin(v):
        own = [sum(p*q for p, q in zip(axis, v)) for axis in axes]
        own = turned(own, [(i, j, angle, (0, 0, 0))])
        return [sum(p*axis[k] for p, axis in zip(own, axes)) for k in range(3)]

    def there(pos, m):
        pos = spin([p-q for p, q in zip(pos, middle)])
        columns = [spin(m[k::3]) for k in range(3)]
        return [p+q+r for p, q, r in zip(pos, middle, moved)], [columns[k][r] for r in range(3) for k in range(3)]
    POSE.setdefault(label(n), []).append((set(parts), there))


def second(eye, zoom=0, alone=False):
    """Draw the step a second time from another side, with alone=True without the parts of earlier steps."""
    n = len(STEPS)
    base = count()-len(rows)
    start = 1+sum(len(s[3]) for s in STEPS[:FOCUS.get(n, 1)-1])
    DETAILS[n] = [(eye, range(base if alone else start-1, base), base, count())]
    for table in (PULL, ARROWS, POSE):
        if label() in table:
            table[label()+'a'] = table[label()]
    if zoom:
        ZOOM[label()+'a'] = zoom


def alone(eye, *moves, zoom=0):
    """A small picture with only the parts of this step. moves name them from 1 on in this step."""
    n, base = len(STEPS), count()-len(rows)
    DETAILS[n] = [(eye, range(0), base, count())]
    PULL[label()+'a'] = [([base+i for i in ids], aim(*shift)) for ids, shift in moves]
    if zoom:
        ZOOM[label()+'a'] = zoom


def near(distance=150):
    """Frame the new parts with this much of the robot around them."""
    ZOOM[label()] = distance


def cross(a, b):
    return [a[i-2]*b[i-1] - a[i-1]*b[i-2] for i in range(3)]


def put(pid, colour, point, axes):
    """Add a part whose three local axes are given as vectors, after the current turns."""
    at = turned(point, TURN)
    ends = [turned([p+q for p, q in zip(point, axis)], TURN) for axis in axes]
    columns = [[p-q for p, q in zip(end, at)] for end in ends]
    part(rows, pid, colour, *(20*p for p in at), sum(zip(*columns), ()))
    if any(WAY):
        move([count()], *WAY)


def place(pid, colour, x, y, z, axes='xy', pitch=0, roll=0, yaw=0):
    """First two local axes fix the third by the right hand rule."""
    a, b = ([(1 if k.islower() else -1) * int(c == k.lower()) for c in 'xyz'] for k in axes)
    own = [(1, 2, pitch, (0, 0, 0)), (0, 1, roll, (0, 0, 0)), (2, 0, yaw, (0, 0, 0))]
    put(pid, colour, (x, y, z), [turned(v, own) for v in (a, b, cross(a, b))])


def rod(pid, a, b, y, give=1e-4):
    """Snap a link on two balls. Its length is fixed, so a wrong pose stops the build."""
    span, length = dist(a, b), {32005: 5, 32293: 8}[pid]
    assert abs(span - length) < give, (pid, span)
    z = [(q-p)/span for p, q in zip(a, b)]
    x = cross(y, z)
    x = [v/hypot(*x) for v in x]
    put(pid, BLACK, [p + v*(span-length)/2 for p, v in zip(a, z)], [x, cross(z, x), z])


def meet(a, r, b, s, side):
    """Point at distance r from a and s from b in the YZ plane."""
    d = dist(a, b)
    angle = atan2(b[1]-a[1], b[0]-a[0]) + side*acos((r*r + d*d - s*s)/(2*r*d))
    return a[0] + r*cos(angle), a[1] + r*sin(angle)


def pin(x, y, z, direction='x', pid=2780, colour=None, **turn):
    """Pins and axles. The direction is that of local +X, the cross end of a blue axle pin."""
    if colour is None:
        colour = {2780: BLACK, 43093: BLUE, 6558: BLUE, 32054: RED, 32062: RED, 3706: BLACK, 3673: GREY, 4519: GREY,
                  6628: BLACK, 2736: GREY, 32073: GREY, 6587: DARK_TAN, 32209: DARK, 55013: DARK, 87083: DARK,
                  99008: TAN}[pid]
    place(pid, colour, x, y, z, direction+('z' if direction.lower() == 'y' else 'y'), **turn)


def beam(length, x, y, z, line='z', hole='x', colour=BLACK):
    pid = {3: 32523, 5: 32316, 7: 32524, 9: 40490, 11: 32525, 13: 41239, 15: 32278}[length]
    # Local Z follows the beam, local Y is its hole axis. Reversing the line has no effect.
    first = next(c for c in 'xyz' if c not in (line, hole))
    place(pid, colour, x, y, z, first+hole)


def outward(side):
    return 'x' if side > 0 else 'X'


def half_bush(x, y, z, axes='yz'):
    place('32123a', YELLOW, x, y, z, axes)


# Pages 2-13. Three motors. The red latches lean forward until the rear frame stands on the motors (page 58).
stage(2, 2, BACK_LEFT, """
Stand the medium motor on its cable socket. Push two blue pins, round end first, into the top holes on one side. Slide a red double block onto them. Push a third blue pin, cross end first, into the cross hole of the tab below.
Still den mellomstore motoren på kabelkontakten. Skyv to blå pinner inn i hullene øverst på den ene siden med den runde enden først. Skyv en rød dobbeltkloss på dem. Skyv en tredje blå pinne inn i krysshullet i festet under med kryssenden først.
Поставьте средний мотор на гнездо кабеля. С одной стороны вставьте в верхние отверстия два синих штифта круглым концом. Наденьте на них красный двойной блок. Третий синий штифт вставьте крестовым концом в крестовое отверстие ушка ниже.
Stelle den mittleren Motor auf die Kabelbuchse. Stecke auf einer Seite zwei blaue Stifte mit dem runden Ende in die oberen Löcher. Schiebe einen roten Doppelblock darauf. Stecke einen dritten blauen Stift mit dem Kreuzende in das Kreuzloch der Lasche darunter.
""")
place(99455, WHITE, 0, -9.5, 2, 'xZ')


def shoulder(s):
    way(x=3*s)
    for z in (1, 3):
        pin(1.5*s, -9, z, outward(s), 43093)
    pin(1.5*s, -7, 0, outward(-s), 43093)
    way(x=5.2*s)
    place(32184, RED, 2*s, -9, 2, 'xz')


shoulder(1)
stage(3, 3, FRONT_RIGHT, """
Turn the motor and do the same on the other side.
Snu motoren og gjør det samme på den andre siden.
Поверните мотор и сделайте то же с другой стороны.
Drehe den Motor und mache dasselbe auf der anderen Seite.
""")
shoulder(-1)

LATCH = -45  # Degrees that the red latches lean forward.
latches = {}


def drive(page, s, texts):
    """One large motor, pages 4-6 and 9-11."""
    eye = BACK_LEFT
    stage(page, page, eye, texts[0], BOX)
    place(95658, WHITE, 3*s, 0, 0, 'Xz')
    way(x=4.6*s)
    pin(3.5*s, -4, -3, outward(-s), 99008)
    way(x=-3*s)
    place(32184, RED, 2*s, -3, -3, 'xy')
    stage(page+1, page+1, eye, texts[1], MORE)
    way(x=3.6*s)
    place(32184, RED, 4*s, -3, -3, 'xy')
    way(3.6*s, 0, -2.6)
    pin(4*s, -3, -3.5, 'z')
    way(z=-2.6)
    pin(2*s, -3, -3.5, 'z')
    stage(page+2, page+2, FRONT_RIGHT, texts[2], MORE)
    way(x=-3.2*s)
    pin(2*s, -9, 0, outward(s), 32054)
    pin(1.5*s, -8, 0, outward(s), 43093)
    way()
    place(42003, RED, 3*s, -10, 0, 'zy')
    n = count()
    way(y=2.6*sin(radians(LATCH)), z=-2.6*cos(radians(LATCH)))
    pin(3*s, -11, -.5, 'z', 43093)
    latches[s] = n, n+1
    pose(latches[s], 1, 2, LATCH, (0, -9, 0))


drive(4, 1, ["""
Build the left large motor on the table. Left and right are as you look at the display. Push the tan 4L axle through the upper hole of the lower tab, smooth part in the tab. Slide a red double block onto its inner end.
Bygg den venstre store motoren på bordet. Venstre og høyre gjelder når du ser mot skjermen. Skyv den lysebrune 4L-akselen gjennom det øverste hullet i det nedre festet med den glatte delen i festet. Skyv en rød dobbeltkloss på den indre enden.
Соберите на столе левый большой мотор. Левая и правая сторона указаны, если смотреть на экран. Проденьте бежевую ось 4L через верхнее отверстие нижнего ушка, гладкая часть в ушке. Наденьте на её внутренний конец красный двойной блок.
Baue den linken großen Motor auf dem Tisch. Links und rechts gelten beim Blick auf das Display. Schiebe die beige 4L-Achse durch das obere Loch der unteren Lasche, glatter Teil in der Lasche. Schiebe einen roten Doppelblock auf ihr inneres Ende.
""", """
Slide the second red double block onto the other end of the axle. Push a black pin into the middle hole of each block from behind. The tan axle sticks out one stud on the outer side.
Skyv den andre røde dobbeltklossen på den andre enden av akselen. Skyv en svart pinne inn i midthullet i hver kloss bakfra. Den lysebrune akselen stikker ett hull ut på utsiden.
Наденьте второй красный двойной блок на другой конец оси. Сзади вставьте в среднее отверстие каждого блока чёрный штифт. С наружной стороны бежевая ось выступает на один модуль.
Schiebe den zweiten roten Doppelblock auf das andere Ende der Achse. Stecke von hinten in das mittlere Loch jedes Blocks einen schwarzen Stift. Die beige Achse steht außen ein Loch weit heraus.
""", """
Turn the motor around. Push a blue pin, cross end first, into the cross hole of a long red block. Fix the block between the upper tabs with a red stop pin from the inner side. Push another blue pin into the cross hole below.
Snu motoren. Skyv en blå pinne inn i krysshullet i en lang rød kloss med kryssenden først. Fest klossen mellom de øvre festene med en rød stoppepinne fra innsiden. Skyv en blå pinne til inn i krysshullet under.
Поверните мотор. Вставьте синий штифт крестовым концом в крестовое отверстие длинного красного блока. Закрепите блок между верхними ушками красным штифтом с упором с внутренней стороны. Ещё один синий штифт вставьте в крестовое отверстие ниже.
Drehe den Motor um. Stecke einen blauen Stift mit dem Kreuzende in das Kreuzloch eines langen roten Blocks. Befestige den Block zwischen den oberen Laschen mit einem roten Anschlagstift von der Innenseite. Stecke einen weiteren blauen Stift in das Kreuzloch darunter.
"""])
stage(7, 8, FRONT_LEFT, """
Press the medium motor and the left motor together. The two blue pins between them go into the round holes opposite. The long red block stays tipped forward for now.
Trykk den mellomstore motoren og den venstre motoren sammen. De to blå pinnene mellom dem går inn i de runde hullene rett overfor. Den lange røde klossen blir liggende forover foreløpig.
Прижмите друг к другу средний и левый моторы. Два синих штифта между ними входят в круглые отверстия напротив. Длинный красный блок пока остаётся наклонённым вперёд.
Drücke den mittleren und den linken Motor zusammen. Die zwei blauen Stifte dazwischen gehen in die runden Löcher gegenüber. Der lange rote Block bleibt vorerst nach vorn gekippt.
""")
dock(x=5)

drive(9, -1, ["""
Build the right large motor as a mirror image. Push the tan 4L axle through the upper hole of the lower tab until the smooth part sits in the tab. Slide a red double block onto the inner end.
Bygg den høyre store motoren som et speilbilde. Skyv den lysebrune 4L-akselen gjennom det øverste hullet i det nedre festet til den glatte delen sitter i festet. Skyv en rød dobbeltkloss på den indre enden.
Соберите правый большой мотор зеркально. Проденьте бежевую ось 4L через верхнее отверстие нижнего ушка, пока гладкая часть не окажется в ушке. Наденьте на внутренний конец красный двойной блок.
Baue den rechten großen Motor als Spiegelbild. Schiebe die beige 4L-Achse durch das obere Loch der unteren Lasche, bis der glatte Teil in der Lasche sitzt. Schiebe einen roten Doppelblock auf das innere Ende.
""", """
Add the second red double block and a black pin from behind in each block. The tan axle sticks out one stud on the outer side.
Sett på den andre røde dobbeltklossen og en svart pinne bakfra i hver kloss. Den lysebrune akselen stikker ett hull ut på utsiden.
Наденьте второй красный двойной блок и сзади вставьте в каждый блок чёрный штифт. С наружной стороны бежевая ось выступает на один модуль.
Setze den zweiten roten Doppelblock und von hinten in jeden Block einen schwarzen Stift ein. Die beige Achse steht außen ein Loch weit heraus.
""", """
Turn the motor around. Push a blue pin, cross end first, into the cross hole of the second long red block. Fix the block between the upper tabs with a red stop pin from the inner side. Push another blue pin into the cross hole below.
Snu motoren. Skyv en blå pinne inn i krysshullet i den andre lange røde klossen med kryssenden først. Fest klossen mellom de øvre festene med en rød stoppepinne fra innsiden. Skyv en blå pinne til inn i krysshullet under.
Поверните мотор. Вставьте синий штифт крестовым концом в крестовое отверстие второго длинного красного блока. Закрепите блок между верхними ушками красным штифтом с упором с внутренней стороны. Ещё один синий штифт вставьте в крестовое отверстие ниже.
Drehe den Motor um. Stecke einen blauen Stift mit dem Kreuzende in das Kreuzloch des zweiten langen roten Blocks. Befestige den Block zwischen den oberen Laschen mit einem roten Anschlagstift von der Innenseite. Stecke einen weiteren blauen Stift in das Kreuzloch darunter.
"""])
stage(12, 13, FRONT_RIGHT, """
Press the right motor onto the medium motor. The heads of the two red stop pins face each other in the middle. All four black pins point backwards.
Trykk den høyre motoren på den mellomstore motoren. Hodene på de to røde stoppepinnene vender mot hverandre i midten. Alle fire svarte pinnene peker bakover.
Прижмите правый мотор к среднему. Упоры двух красных штифтов смотрят друг на друга в середине. Все четыре чёрных штифта направлены назад.
Drücke den rechten Motor an den mittleren Motor. Die Köpfe der zwei roten Anschlagstifte zeigen in der Mitte zueinander. Alle vier schwarzen Stifte zeigen nach hinten.
""")
dock(x=-5)


# Pages 14-45. Two tracks, each built from the outer rail inwards. Hole 1 is at the rear end.
def belt(s):
    """One flexible belt, drawn as 36 links along a line 1.9 studs outside its three corners."""
    wheels = [(0, 0), (3, -6), (9, 0)]      # Z, Y
    runs = [(a, b, atan2(b[1]-a[1], b[0]-a[0])) for a, b in zip(wheels, wheels[1:]+wheels[:1])]
    corners = [(q[2]-p[2]) % radians(360) for p, q in zip(runs, runs[1:]+runs[:1])]
    pitch = (sum(dist(a, b) for a, b, _ in runs) + 1.9*sum(corners)) / 36
    at = pitch/2
    for (a, b, angle), corner in zip(runs, corners):
        while at < dist(a, b):
            place('53992k01', 256, 8*s, a[1]+at*sin(angle), a[0]+at*cos(angle), 'zy', -degrees(angle))
            at += pitch
        at -= dist(a, b)
        while at < 1.9*corner:
            place('53992k02', 256, 8*s, b[1], b[0], 'zy', -degrees(angle+at/1.9))
            at += pitch
        at -= 1.9*corner


def pod(s, first, begin, join):
    outer, inner = outward(s), outward(-s)
    inside, outside = (FRONT_RIGHT, BACK_LEFT)[::s]

    def step(page, eye, text, last=None):
        stage(first+page-14, first+(last or page)-14, eye, text, BOX if page == 14 else MORE)

    step(14, inside, begin)
    beam(11, 10*s, 0, 4, colour=RED)
    way(x=-2.6*s)
    for z in (-1, 1, 3, 8):
        pin(9.5*s, 0, z)
    way(x=-3.2*s)
    pin(9*s, 0, 5, inner, 6558)

    step(15, inside, """
Press a 3L beam onto the two rear pins and another onto the front pin. The front one sticks out one hole. Stand the 3×5 L beam between them, on the black pin in hole 5 and the blue pin, long arm up.
Trykk en 3L-bjelke på de to bakerste pinnene og en på den fremste pinnen. Den fremste stikker ett hull ut. Sett 3×5-vinkelbjelken mellom dem på den svarte pinnen i hull 5 og den blå pinnen, med den lange armen opp.
Наденьте балку 3L на два задних штифта и ещё одну на передний штифт. Передняя выступает на одно отверстие. Между ними на чёрный штифт в отверстии 5 и синий штифт поставьте угловую балку 3×5 длинным плечом вверх.
Drücke einen 3L-Träger auf die zwei hinteren Stifte und einen auf den vorderen Stift. Der vordere steht ein Loch über. Stelle den 3×5-Winkelträger dazwischen auf den schwarzen Stift in Loch 5 und den blauen Stift, langer Arm nach oben.
""")
    way(x=-5.4*s)
    for z in (0, 9):
        beam(3, 9*s, 0, z)
    place(32526, BLACK, 9*s, -4, 3, 'zx')

    step(16, inside, """
Push two long blue pins into the two holes above the corner of the L beam, short end first. Push a black pin into the middle hole of its foot.
Skyv to lange blå pinner inn i de to hullene over hjørnet på vinkelbjelken med den korte enden først. Skyv en svart pinne inn i midthullet i foten.
Вставьте в два отверстия над углом угловой балки два длинных синих штифта коротким концом. В среднее отверстие её основания вставьте чёрный штифт.
Stecke zwei lange blaue Stifte mit dem kurzen Ende in die zwei Löcher über der Ecke des Winkelträgers. Stecke einen schwarzen Stift in das mittlere Loch seines Fußes.
""")
    way(x=-3.2*s)
    for y in (-2, -1):
        pin(8*s, y, 3, inner, 6558)
    way(x=-2.6*s)
    pin(8.5*s, 0, 4)

    step(17, inside, """
Press a 7L beam upright onto the two upper blue pins. Press a 3L beam onto the pins at the foot.
Trykk en stående 7L-bjelke på de to øverste blå pinnene. Trykk en 3L-bjelke på pinnene ved foten.
Наденьте вертикально балку 7L на два верхних синих штифта. На штифты у основания наденьте балку 3L.
Drücke einen 7L-Träger aufrecht auf die zwei oberen blauen Stifte. Drücke einen 3L-Träger auf die Stifte am Fuß.
""")
    way(x=-4.8*s)
    beam(7, 8*s, -4, 3, 'y')
    beam(3, 8*s, 0, 4)

    step(18, inside, """
Push two long blue pins into both holes of the short foot of a 2×4 L beam, short end first. Press the L beam onto the two blue pins, long arm up with its cross hole at the top.
Skyv to lange blå pinner inn i de to hullene i den korte foten på en 2×4-vinkelbjelke med den korte enden først. Trykk vinkelbjelken på de to blå pinnene med den lange armen opp og krysshullet øverst.
Вставьте в два отверстия короткого основания угловой балки 2×4 два длинных синих штифта коротким концом. Наденьте угловую балку на два синих штифта длинным плечом вверх, крестовое отверстие сверху.
Stecke zwei lange blaue Stifte mit dem kurzen Ende in die zwei Löcher im kurzen Fuß eines 2×4-Winkelträgers. Drücke den Winkelträger auf die zwei blauen Stifte, langer Arm nach oben, Kreuzloch oben.
""")
    way(x=-3.2*s)
    place(32140, BLACK, 7*s, -3, 3, 'zx')
    way(x=-6.2*s)
    for z in (3, 4):
        pin(6*s, 0, z, inner, 6558)

    step(19, outside, """
Turn the frame around. Push three axles in from the outer side, stops outside. The 8L with stop goes into hole 2 of the red beam, the 6L into hole 11. The 4L with stop goes into hole 2 of the upright, counted from the top.
Snu rammen. Skyv inn tre aksler fra utsiden med stoppene ytterst. 8L med stopp skal i hull 2 i den røde bjelken, 6L i hull 11. 4L med stopp skal i hull 2 i den stående bjelken, talt ovenfra.
Поверните раму. Вставьте снаружи три оси, упоры остаются снаружи. Ось 8L с упором идёт в отверстие 2 красной балки, 6L в отверстие 11. Ось 4L с упором идёт в отверстие 2 стойки, считая сверху.
Drehe den Rahmen um. Schiebe drei Achsen von außen ein, Anschläge außen. Die 8L mit Anschlag kommt in Loch 2 des roten Trägers, die 6L in Loch 11. Die 4L mit Anschlag kommt in Loch 2 des stehenden Trägers, von oben gezählt.
""")
    way(x=8.7*s)
    pin(6.5*s, 0, 0, outer, 55013)
    way(x=6.7*s)
    pin(7.5*s, 0, 9, outer, 3706)
    way(x=4.7*s)
    pin(6.5*s, -6, 3, outer, 87083)

    step(20, inside, """
Turn the frame around. Pull the thin rubber ring onto the grey wheel. Slide the black rims onto the two lower axles and the grey wheel onto the upper one. Push the grey pin from the outer side into the top hole of the upright.
Snu rammen. Trekk den tynne gummiringen på det grå hjulet. Skyv de svarte felgene på de to nederste akslene og det grå hjulet på den øverste. Skyv den grå pinnen inn i det øverste hullet i den stående bjelken fra utsiden.
Поверните раму. Наденьте тонкое резиновое кольцо на серое колесо. На две нижние оси наденьте чёрные диски, на верхнюю серое колесо. Снаружи вставьте серый штифт в верхнее отверстие стойки.
Drehe den Rahmen um. Ziehe den dünnen Gummiring auf das graue Rad. Schiebe die schwarzen Felgen auf die zwei unteren Achsen und das graue Rad auf die obere. Stecke den grauen Stift von außen in das oberste Loch des stehenden Trägers.
""")
    for z, shift in ((0, 9.2), (9, 7.2)):
        way(x=-shift*s)
        place(56145, BLACK, 8*s, 0, z, 'yz' if s > 0 else 'yZ')
    way(x=-5.7*s)
    place('4185a', GREY, 7.25*s, -6, 3, 'yz')
    place(2815, BLACK, 7.25*s, -6, 3, 'yz')
    way(x=2.6*s)
    pin(8.5*s, -7, 3, outer, 3673)

    step(21, inside, """
Slide a yellow half bush onto each axle, up to the wheel.
Skyv en gul halvbøssing på hver aksel, helt inn til hjulet.
На каждую ось наденьте жёлтую полувтулку вплотную к колесу.
Schiebe auf jede Achse eine gelbe Halbbuchse bis an das Rad.
""")
    for y, z, shift in ((0, 0, 5.4), (0, 9, 3.4), (-6, 3, 3.4)):
        way(x=-shift*s)
        half_bush(6.75*s, y, z)

    step(22, inside, """
Slide the second red 11L beam onto the two lower axles and the two long blue pins. Push black pins into holes 1 and 3, on both sides of the rear axle.
Skyv den andre røde 11L-bjelken på de to nederste akslene og de to lange blå pinnene. Skyv svarte pinner inn i hull 1 og 3, på hver side av den bakre akselen.
Наденьте вторую красную балку 11L на две нижние оси и два длинных синих штифта. В отверстия 1 и 3 по обе стороны задней оси вставьте чёрные штифты.
Schiebe den zweiten roten 11L-Träger auf die zwei unteren Achsen und die zwei langen blauen Stifte. Stecke schwarze Stifte in Loch 1 und 3, beiderseits der hinteren Achse.
""")
    way(x=-6.2*s)
    beam(11, 6*s, 0, 4, colour=RED)
    way(x=-9.8*s)
    for z in (-1, 1):
        pin(5.5*s, 0, z)

    step(23, inside, """
Slide a double-bent beam onto the rear axle, the black pins and the long blue pins. Its short arm points up at the rear. Slide the 13L beam with hole 5 onto the upper axle and lock it with a red bush.
Skyv en dobbeltbøyd bjelke på den bakre akselen, de svarte pinnene og de lange blå pinnene. Den korte armen peker opp bak. Skyv 13L-bjelken med hull 5 på den øverste akselen, og lås den med en rød bøssing.
Наденьте дважды изогнутую балку на заднюю ось, чёрные и длинные синие штифты. Её короткое плечо сзади смотрит вверх. На верхнюю ось наденьте отверстием 5 балку 13L и закрепите её красной втулкой.
Schiebe einen doppelt gebogenen Träger auf die hintere Achse, die schwarzen und die langen blauen Stifte. Sein kurzer Arm zeigt hinten nach oben. Schiebe den 13L-Träger mit Loch 5 auf die obere Achse und sichere ihn mit einer roten Buchse.
""", 24)
    way(x=-4.8*s)
    place(32009, BLACK, 5*s, 0, -3, 'YX')
    way(x=-3.2*s)
    beam(13, 6*s, -6, 5)
    way(x=-4.8*s)
    place(3713, RED, 5*s, -6, 3, 'yz')

    step(24, inside, """
Push a blue pin, cross end first, into the cross hole in the short arm of the second double-bent beam. Push black pins into the hole beside it and into hole 2 of the long arm. Press the beam onto the front end, long arm up.
Skyv en blå pinne inn i krysshullet i den korte armen på den andre dobbeltbøyde bjelken med kryssenden først. Skyv svarte pinner inn i hullet ved siden av og i hull 2 i den lange armen. Trykk bjelken på fremenden med den lange armen opp.
Вставьте синий штифт крестовым концом в крестовое отверстие короткого плеча второй дважды изогнутой балки. Вставьте чёрные штифты в соседнее отверстие и в отверстие 2 длинного плеча. Наденьте балку спереди длинным плечом вверх.
Stecke einen blauen Stift mit dem Kreuzende in das Kreuzloch im kurzen Arm des zweiten doppelt gebogenen Trägers. Stecke schwarze Stifte in das Loch daneben und in Loch 2 des langen Arms. Drücke den Träger auf das vordere Ende, langer Arm nach oben.
""")
    way(x=-4.6*s)
    place(32009, BLACK, 5*s, 0, 11, 'ZX')
    pin(5.5*s, 0, 7, inner, 43093)
    pin(5.5*s, 0, 8)
    pin(5.5*s, -6, 11)
    alone(outside, ([2, 3, 4], (2.6*s, 0, 0)))

    step(24, inside, """
Push black pins into holes 2 and 4 of the 13L beam. Press the second 3×5 L beam onto them, long arm up at the rear. Push two black pins into holes 2 and 4 of this arm, counted from the top.
Skyv svarte pinner inn i hull 2 og 4 i 13L-bjelken. Trykk den andre 3×5-vinkelbjelken på dem med den lange armen opp bak. Skyv to svarte pinner inn i hull 2 og 4 i denne armen, talt ovenfra.
Вставьте чёрные штифты в отверстия 2 и 4 балки 13L. Наденьте на них вторую угловую балку 3×5 длинным плечом вверх сзади. В отверстия 2 и 4 этого плеча, считая сверху, вставьте два чёрных штифта.
Stecke schwarze Stifte in Loch 2 und 4 des 13L-Trägers. Drücke den zweiten 3×5-Winkelträger darauf, langer Arm hinten nach oben. Stecke zwei schwarze Stifte in Loch 2 und 4 dieses Arms, von oben gezählt.
""", 25)
    way(x=-2.4*s)
    for z in (0, 2):
        pin(5.5*s, -6, z)
    way(x=-7.2*s)
    place(32526, BLACK, 5*s, -10, 0, 'zx')
    way(x=-10.2*s)
    for y in (-9, -7):
        pin(4.5*s, y, 0)

    step(26, outside, """
Turn the frame around. Pull the rubber belt over the outer red beam and lay it around the two rims and the upper wheel. Turn the wheels by hand, the belt must run along.
Snu rammen. Trekk gummibeltet over den ytre røde bjelken og legg det rundt de to felgene og det øverste hjulet. Drei hjulene for hånd, beltet skal følge med.
Поверните раму. Перетяните резиновую гусеницу через наружную красную балку и уложите её на два диска и верхнее колесо. Поверните колёса рукой, гусеница должна двигаться вместе с ними.
Drehe den Rahmen um. Ziehe das Gummiband über den äußeren roten Träger und lege es um die zwei Felgen und das obere Rad. Drehe die Räder von Hand, das Band muss mitlaufen.
""")
    belt(s)

    step(27, outside, """
Pull the small tyre onto the small grey wheel. Press the wheel onto the grey pin at the top.
Trekk det lille dekket på det lille grå hjulet. Trykk hjulet på den grå pinnen øverst.
Наденьте маленькую шину на маленькое серое колесо. Наденьте колесо на серый штифт сверху.
Ziehe den kleinen Reifen auf das kleine graue Rad. Drücke das Rad auf den grauen Stift oben.
""")
    way(x=2.8*s)
    place(42610, GREY, 9*s, -7, 3, 'yz')
    place(50951, BLACK, 9*s, -7, 3, 'yz')

    for page, eye, text in join:
        stage(page, page, eye, text)
        if page in (28, 44):
            dock(x=4.6*s)
        else:
            way(x=5.4*s)
            pin(3.5*s, -2, -3, outer, 87083)


pod(1, 14, """
Build the left track on the table, seen from the inner side. Push four black pins into holes 1, 3, 5 and 10 of a red 11L beam. Hole 1 is at the rear. Push a long blue pin into hole 7, short end first.
Bygg det venstre beltet på bordet, sett fra innsiden. Skyv fire svarte pinner inn i hull 1, 3, 5 og 10 i en rød 11L-bjelke. Hull 1 er bak. Skyv en lang blå pinne inn i hull 7 med den korte enden først.
Соберите на столе левую гусеницу, вид с внутренней стороны. Вставьте четыре чёрных штифта в отверстия 1, 3, 5 и 10 красной балки 11L. Отверстие 1 находится сзади. В отверстие 7 вставьте длинный синий штифт коротким концом.
Baue die linke Kette auf dem Tisch, von der Innenseite gesehen. Stecke vier schwarze Stifte in Loch 1, 3, 5 und 10 eines roten 11L-Trägers. Loch 1 ist hinten. Stecke einen langen blauen Stift mit dem kurzen Ende in Loch 7.
""", [(28, BACK_LEFT, """
Push the finished track straight onto the left motor. The 8L axle goes through the red hub, the two black pins at the top go into the motor.
Skyv det ferdige beltet rett inn på den venstre motoren. 8L-akselen går gjennom det røde navet, og de to svarte pinnene øverst går inn i motoren.
Наденьте готовую гусеницу прямо на левый мотор. Ось 8L проходит через красную ступицу, два чёрных штифта сверху входят в мотор.
Schiebe die fertige Kette gerade an den linken Motor. Die 8L-Achse geht durch die rote Nabe, die zwei schwarzen Stifte oben gehen in den Motor.
"""), (29, BACK_LEFT, """
Push a 4L axle with stop from the outer side through the rear bent beam, both red double blocks and the motor tab. The stop touches the beam.
Skyv en 4L-aksel med stopp fra utsiden gjennom den bakre bøyde bjelken, begge de røde dobbeltklossene og motorfestet. Stoppen ligger inntil bjelken.
Снаружи проденьте ось 4L с упором через заднюю изогнутую балку, оба красных двойных блока и ушко мотора. Упор прилегает к балке.
Schiebe eine 4L-Achse mit Anschlag von außen durch den hinteren gebogenen Träger, beide roten Doppelblöcke und die Motorlasche. Der Anschlag liegt am Träger an.
""")])
pod(-1, 30, """
Build the right track as a mirror image of the left one. Push four black pins into holes 1, 3, 5 and 10 of a red 11L beam. Hole 1 is at the rear. Push a long blue pin into hole 7, short end first.
Bygg det høyre beltet som et speilbilde av det venstre. Skyv fire svarte pinner inn i hull 1, 3, 5 og 10 i en rød 11L-bjelke. Hull 1 er bak. Skyv en lang blå pinne inn i hull 7 med den korte enden først.
Соберите правую гусеницу зеркально к левой. Вставьте четыре чёрных штифта в отверстия 1, 3, 5 и 10 красной балки 11L. Отверстие 1 находится сзади. В отверстие 7 вставьте длинный синий штифт коротким концом.
Baue die rechte Kette als Spiegelbild der linken. Stecke vier schwarze Stifte in Loch 1, 3, 5 und 10 eines roten 11L-Trägers. Loch 1 ist hinten. Stecke einen langen blauen Stift mit dem kurzen Ende in Loch 7.
""", [(44, BACK_RIGHT, """
Turn the right side of the model to you. Push the right track onto the right motor, the axle through the red hub and the two black pins into the motor.
Snu høyre side av modellen mot deg. Skyv det høyre beltet på den høyre motoren, akselen gjennom det røde navet og de to svarte pinnene inn i motoren.
Поверните модель правой стороной к себе. Наденьте правую гусеницу на правый мотор, ось через красную ступицу, два чёрных штифта в мотор.
Drehe die rechte Seite des Modells zu dir. Schiebe die rechte Kette an den rechten Motor, die Achse durch die rote Nabe, die zwei schwarzen Stifte in den Motor.
"""), (45, BACK_RIGHT, """
Push the second 4L axle with stop from the outer side through the bent beam, both red double blocks and the motor tab.
Skyv den andre 4L-akselen med stopp fra utsiden gjennom den bøyde bjelken, begge de røde dobbeltklossene og motorfestet.
Снаружи проденьте вторую ось 4L с упором через изогнутую балку, оба красных двойных блока и ушко мотора.
Schiebe die zweite 4L-Achse mit Anschlag von außen durch den gebogenen Träger, beide roten Doppelblöcke und die Motorlasche.
""")])

# Pages 46-49. The cross beam lies on the two inner red rails.
stage(46, 47, [-.2, -.7, 1], """
Put a grey connector over each end of a 15L beam. Push two red 2L axles through the connector and the last two holes of the beam. Push a red stop pin a little way into the round hole of each connector, head outwards.
Sett en grå kobling over hver ende av en 15L-bjelke. Skyv to røde 2L-aksler gjennom koblingen og de to siste hullene i bjelken. Skyv en rød stoppepinne et lite stykke inn i det runde hullet i hver kobling med hodet utover.
Наденьте на каждый конец балки 15L серый соединитель. Проденьте через соединитель и два последних отверстия балки две красные оси 2L. В круглое отверстие каждого соединителя немного вставьте красный штифт с упором, упором наружу.
Setze über jedes Ende eines 15L-Trägers einen grauen Verbinder. Schiebe zwei rote 2L-Achsen durch den Verbinder und die zwei letzten Löcher des Trägers. Stecke in das runde Loch jedes Verbinders ein Stück weit einen roten Anschlagstift, Kopf nach außen.
""", True)
beam(15, 0, -1, 6, 'x', 'z')
ties = []
for s in sides:
    way()
    place(92907, GREY, 7*s, 0, 6, 'zY' if s > 0 else 'ZY')
    way(z=2.8)
    for x in (6, 7):
        pin(x*s, -1, 6, 'z', 32062)
    way(x=1.8*s)
    pin(7*s, 0, 6, outward(-s), 32054)
    ties.append(count())
    PARKED[count()] = len(STEPS)+2, (20*s, 0, 0)
stage(48, 48, FRONT_RIGHT, """
Turn the front to you. Lower the beam from above between the two tracks, onto the two inner red beams. The grey connectors hang down on the outer side of these beams.
Snu fremsiden mot deg. Senk bjelken ovenfra mellom de to beltene, ned på de to indre røde bjelkene. De grå koblingene henger ned på utsiden av disse bjelkene.
Поверните модель передом к себе. Опустите балку сверху между двумя гусеницами на две внутренние красные балки. Серые соединители свисают с наружной стороны этих балок.
Drehe die Vorderseite zu dir. Senke den Träger von oben zwischen die zwei Ketten auf die zwei inneren roten Träger. Die grauen Verbinder hängen an der Außenseite dieser Träger herab.
""")
dock(y=-3)
near(110)
stage(49, 49, FRONT_RIGHT, """
Push both red stop pins home from the outer side, into hole 8 of the inner red beams.
Skyv begge de røde stoppepinnene helt inn fra utsiden, inn i hull 8 i de indre røde bjelkene.
Снаружи вставьте до конца оба красных штифта с упором в отверстие 8 внутренних красных балок.
Schiebe beide roten Anschlagstifte von außen ganz ein, in Loch 8 der inneren roten Träger.
""")
for s in sides:
    arrow((9.6*s, -1, 6), (7.6*s, -1, 6))
near(110)


# Pages 50-58. The rear frame stands crosswise on the two large motors.
stage(50, 50, FRONT_RIGHT, """
Stand a grey frame on its long side. Push four black pins into the end holes of the top edge from behind, two on each side. Leave the middle hole empty.
Sett en grå ramme på langsiden. Skyv fire svarte pinner inn i de ytterste hullene i den øvre kanten bakfra, to på hver side. La midthullet være tomt.
Поставьте серую раму на длинную сторону. Сзади вставьте в крайние отверстия верхнего края четыре чёрных штифта, по два с каждой стороны. Среднее отверстие оставьте пустым.
Stelle einen grauen Rahmen auf die lange Seite. Stecke von hinten vier schwarze Stifte in die äußeren Löcher der oberen Kante, zwei auf jeder Seite. Das mittlere Loch bleibt leer.
""", BOX)
place(64179, GREY, 0, -13, -1, 'yz')
way(z=-2.6)
for x in (3, 1, -1, -3):
    pin(x, -15, -1.5, 'z')
stage(51, 51, FRONT_RIGHT, """
Push two long blue pins through the top edge from below, so that one third sticks out above and one third below. Push two black pins into the bottom edge from below.
Skyv to lange blå pinner nedenfra gjennom den øvre kanten, slik at en tredel stikker ut over og en tredel under. Skyv to svarte pinner inn i den nedre kanten nedenfra.
Проденьте снизу через верхний край два длинных синих штифта так, чтобы треть выступала сверху и треть снизу. Снизу вставьте в нижний край два чёрных штифта.
Stecke von unten zwei lange blaue Stifte durch die obere Kante, sodass ein Drittel oben und ein Drittel unten heraussteht. Stecke von unten zwei schwarze Stifte in die untere Kante.
""", MORE)
for x in (2, -2):
    way()
    pin(x, -15, -1, 'Y', 6558)
    pose([count()], 1, 2, 0, (0, 0, 0), (0, 2.1, 2.6))
    arrow((x, -14.6, 1.6), (x, -14.6, .4), (x, -14, -.8), (x, -14.2, -1), (x, -14.9, -1))
    way(y=2.6)
    pin(x, -10.5, -1, 'y')
stage(52, 52, FRONT_RIGHT, """
Press a 7L beam onto the two blue pins. Push two black pins into holes 3 and 5 from above.
Trykk en 7L-bjelke på de to blå pinnene. Skyv to svarte pinner inn i hull 3 og 5 ovenfra.
Наденьте на два синих штифта балку 7L. Сверху вставьте в отверстия 3 и 5 два чёрных штифта.
Drücke einen 7L-Träger auf die zwei blauen Stifte. Stecke von oben zwei schwarze Stifte in Loch 3 und 5.
""", MORE)
way(y=-2.6)
beam(7, 0, -16, -1, 'x', 'y')
way(y=-5)
for x in (1, -1):
    pin(x, -16.5, -1, 'y')
stage(53, 53, BACK_LEFT, """
Turn the frame around. Push a blue pin into the cross hole of each grey 3-hole block, cross end first. Press the blocks onto the two black pins, cross holes outwards and blue pins to the rear.
Snu rammen. Skyv en blå pinne inn i krysshullet i hver grå 3-hulls kloss med kryssenden først. Trykk klossene på de to svarte pinnene med krysshullene utover og de blå pinnene bakover.
Поверните раму. Вставьте в крестовое отверстие каждого серого блока с 3 отверстиями синий штифт крестовым концом. Наденьте блоки на два чёрных штифта крестовыми отверстиями наружу, синими штифтами назад.
Drehe den Rahmen um. Stecke in das Kreuzloch jedes grauen 3-Loch-Blocks einen blauen Stift mit dem Kreuzende. Drücke die Blöcke auf die zwei schwarzen Stifte, Kreuzlöcher nach außen, blaue Stifte nach hinten.
""", MORE)
for s in sides:
    way(y=-3)
    place(63869, GREY, 2*s, -17, -1, 'zx' if s < 0 else 'zX')
    way(y=-3, z=-2.6)
    pin(2*s, -17, -1.5, 'z', 43093)
stage(54, 54, BACK_LEFT, """
Press a black T-beam onto the pins at the back of each side, foot down. The blue pin goes into the top hole, two black pins go into the foot.
Trykk en svart T-bjelke på pinnene bak på hver side med foten ned. Den blå pinnen går inn i det øverste hullet, to svarte pinner går inn i foten.
Сзади с каждой стороны наденьте на штифты чёрную Т-образную балку основанием вниз. Синий штифт входит в верхнее отверстие, два чёрных в основание.
Drücke hinten auf jeder Seite einen schwarzen T-Träger mit dem Fuß nach unten auf die Stifte. Der blaue Stift geht in das obere Loch, zwei schwarze Stifte gehen in den Fuß.
""", MORE)
way(z=-3.4)
for x in (2, -2):
    place(60484, BLACK, x, -17, -2, 'xZ')
stage(55, 55, [-.35, -.6, 1], """
Turn the frame around. Push two blue pins from below into the cross holes of each red double block, cross end first. Press the double blocks onto the front and rear holes of the grey blocks.
Snu rammen. Skyv to blå pinner nedenfra inn i krysshullene i hver røde dobbeltkloss med kryssenden først. Trykk dobbeltklossene ned i de fremre og bakre hullene i de grå klossene.
Поверните раму. Снизу вставьте в крестовые отверстия каждого красного двойного блока два синих штифта крестовым концом. Вставьте двойные блоки в передние и задние отверстия серых блоков.
Drehe den Rahmen um. Stecke von unten in die Kreuzlöcher jedes roten Doppelblocks zwei blaue Stifte mit dem Kreuzende. Drücke die Doppelblöcke in die vorderen und hinteren Löcher der grauen Blöcke.
""", MORE)
for z in (0, -2):
    way(y=-5.2 if z == 0 else -7.2)
    place(32184, RED, 0, -18, z, 'yx')
    way(y=-2.7 if z == 0 else -4.2)
    for s in sides:
        pin(s, -17.5, z, 'Y', 43093)
stage(56, 56, FRONT_RIGHT, """
Lower the frame from above. The two black pins at the bottom go into the top holes of the two large motors, the red double blocks stay on top.
Senk rammen ned ovenfra. De to svarte pinnene nederst går ned i hullene på toppen av de to store motorene, de røde dobbeltklossene er øverst.
Опустите раму сверху. Два чёрных штифта внизу входят в верхние отверстия двух больших моторов, красные двойные блоки остаются наверху.
Senke den Rahmen von oben. Die zwei schwarzen Stifte unten gehen in die oberen Löcher der zwei großen Motoren, die roten Doppelblöcke bleiben oben.
""")
dock(y=-4)
near(150)
stage(57, 58, FRONT_RIGHT, """
Swing both long red blocks up until they stand upright. Their blue pins snap into the lower corners of the frame. Now the frame can't tip.
Sving begge de lange røde klossene opp til de står rett. De blå pinnene smekker inn i de nedre hjørnene på rammen. Nå kan ikke rammen vippe.
Поверните оба длинных красных блока вверх, чтобы они встали вертикально. Их синие штифты защёлкиваются в нижних углах рамы. Теперь рама не наклоняется.
Schwenke beide langen roten Blöcke hoch, bis sie aufrecht stehen. Ihre blauen Stifte rasten in die unteren Ecken des Rahmens ein. Jetzt kann der Rahmen nicht kippen.
""")
for s in sides:
    move(latches[s])
    arrow(*((3*s, -9-3*cos(radians(a)), 3*sin(radians(a))) for a in (62, 48, 34, 20)))
near(110)
for n in range(1, len(STEPS)+1):
    for s in sides:
        if label(n) not in POSE or n > 9:
            pose(latches[s], 1, 2, LATCH, (0, -9, 0), n=n)

# Pages 59-68. The gear frame. All black gears turn together, driven by the medium motor from below.
GEARS = [-.3, -.25, 1]
stage(59, 59, GEARS, """
Turn the second grey frame so that its long sides lie flat and its holes face you. Push two black pins into the top edge, two into the bottom edge and one into each short side, in the hole above the middle.
Snu den andre grå rammen slik at langsidene ligger flatt og hullene vender mot deg. Skyv to svarte pinner inn i den øvre kanten, to i den nedre kanten og en i hver kortside, i hullet over midten.
Поверните вторую серую раму так, чтобы длинные стороны лежали горизонтально, а отверстия смотрели на вас. Вставьте по два чёрных штифта в верхний и нижний края и по одному в короткие стороны, в отверстие над средним.
Drehe den zweiten grauen Rahmen so, dass die langen Seiten waagerecht liegen und die Löcher zu dir zeigen. Stecke zwei schwarze Stifte in die obere Kante, zwei in die untere und je einen in jede kurze Seite, in das Loch über der Mitte.
""", BOX)
place(64179, GREY, 0, -12, 2, 'yz')
for s in sides:
    way(y=-2.6)
    pin(2*s, -14.5, 2, 'y')
    way(y=2.6)
    pin(2*s, -9.5, 2, 'y')
    way(x=2.6*s)
    pin(3.5*s, -13, 2)


def shaft(page, s, text):
    stage(page, page, GEARS, text, MORE)
    way(x=6.8*s)
    pin(3.5*s, -12, 2, 'x', 3706)
    way()
    half_bush(2.25*s, -12, 2)
    place(32269, BLACK, 1.5*s, -12, 2, 'yz')
    half_bush(.75*s, -12, 2)


shaft(60, 1, """
Hold a yellow half bush, a black gear with 20 teeth and another half bush inside the frame. Push a black 6L axle through the middle hole of the left side and through all three. The axle sticks out three studs on the outside.
Hold en gul halvbøssing, et svart tannhjul med 20 tenner og en halvbøssing til inne i rammen. Skyv en svart 6L-aksel gjennom midthullet i venstre side og gjennom alle tre. Akselen stikker tre hull ut på utsiden.
Держите внутри рамы жёлтую полувтулку, чёрную шестерню на 20 зубьев и ещё одну полувтулку. Проденьте чёрную ось 6L через среднее отверстие левой стороны и через все три детали. Снаружи ось выступает на три модуля.
Halte im Rahmen eine gelbe Halbbuchse, ein schwarzes Zahnrad mit 20 Zähnen und noch eine Halbbuchse. Schiebe eine schwarze 6L-Achse durch das mittlere Loch der linken Seite und durch alle drei. Die Achse steht außen drei Löcher weit heraus.
""")
shaft(61, -1, """
Do the same on the right side. Both shafts must turn easily and stay apart in the middle.
Gjør det samme på høyre side. Begge akslene skal gå lett rundt og ha avstand i midten.
Сделайте то же с правой стороны. Обе оси должны легко вращаться и не касаться друг друга в середине.
Mache dasselbe auf der rechten Seite. Beide Achsen müssen sich leicht drehen und in der Mitte Abstand haben.
""")
stage(62, 62, GEARS, """
Hold the tan gear with its teeth down on both black gears and a yellow half bush below it. Push a black 6L axle down through the middle hole of the top edge and both parts, level with the bottom of the half bush.
Hold det lysebrune tannhjulet med tennene ned på begge de svarte tannhjulene og en gul halvbøssing under. Skyv en svart 6L-aksel ned gjennom midthullet i den øvre kanten og begge delene, jevnt med undersiden av halvbøssingen.
Держите бежевую шестерню зубьями вниз на обеих чёрных шестернях, а под ней жёлтую полувтулку. Проденьте сверху через среднее отверстие верхнего края и обе детали чёрную ось 6L вровень с низом полувтулки.
Halte das beige Zahnrad mit den Zähnen nach unten auf beide schwarzen Zahnräder und darunter eine gelbe Halbbuchse. Schiebe eine schwarze 6L-Achse von oben durch das mittlere Loch der oberen Kante und beide Teile, bündig mit der Unterseite der Halbbuchse.
""", MORE)
way(y=-6.2)
pin(0, -14.5, 2, 'y', 3706)
upright = count()
PARKED[upright] = len(STEPS), (0, -20, 0)
way()
place('32198a', TAN, 0, -13.35, 2, 'xz')
half_bush(0, -12.75, 2, 'xZ')
stage(63, 63, GEARS, """
Hold a red joiner under the half bush. Push the black axle down one stud into it. Push a grey 3L axle up from below through the frame into the joiner.
Hold en rød kobling under halvbøssingen. Skyv den svarte akselen ett hull ned i den. Skyv en grå 3L-aksel opp nedenfra gjennom rammen og inn i koblingen.
Держите под полувтулкой красную муфту. Опустите в неё чёрную ось на один модуль. Снизу через раму вставьте в муфту серую ось 3L.
Halte einen roten Verbinder unter die Halbbuchse. Schiebe die schwarze Achse ein Loch weit hinunter in ihn. Schiebe von unten eine graue 3L-Achse durch den Rahmen in den Verbinder.
""", MORE)
place(59443, RED, 0, -11.5, 2, 'xZ')
way(y=3.6)
pin(0, -10, 2, 'y', 4519)
move([upright])
arrow((0, -21, 2), (0, -18.8, 2))
stage(64, 64, FRONT_RIGHT, """
Slide a 2×4 L beam onto each side axle and black pin, long arm to the rear. The axle goes through the round hole at the corner.
Skyv en 2×4-vinkelbjelke på hver sideaksel og svarte pinne med den lange armen bakover. Akselen går gjennom det runde hullet i hjørnet.
С каждой стороны наденьте на ось и чёрный штифт угловую балку 2×4 длинным плечом назад. Ось проходит через круглое отверстие в углу.
Schiebe auf jeder Seite einen 2×4-Winkelträger auf Achse und schwarzen Stift, langer Arm nach hinten. Die Achse geht durch das runde Loch an der Ecke.
""", MORE)
for s in sides:
    way(x=4.4*s)
    place(32140, BLACK, 4*s, -12, -1, 'Yx')
stage(65, 65, FRONT_RIGHT, """
Slide a 7L beam down over the upright axle onto the two black pins. Push two blue pins into holes 3 and 5, round end down.
Skyv en 7L-bjelke ned over den stående akselen på de to svarte pinnene. Skyv to blå pinner inn i hull 3 og 5 med den runde enden ned.
Опустите балку 7L через вертикальную ось на два чёрных штифта. В отверстия 3 и 5 вставьте два синих штифта круглым концом вниз.
Schiebe einen 7L-Träger über die senkrechte Achse auf die zwei schwarzen Stifte. Stecke zwei blaue Stifte mit dem runden Ende nach unten in Loch 3 und 5.
""", MORE)
way(y=-4)
beam(7, 0, -15, 2, 'x', 'y')
way(y=-6.4)
for s in sides:
    pin(s, -15.5, 2, 'Y', 43093)
stage(66, 66, FRONT_RIGHT, """
Press the black fork down onto the axle and the two blue pins. Slide the small black gear with 12 teeth onto the axle between the fork arms.
Trykk den svarte gaffelen ned på akselen og de to blå pinnene. Skyv det lille svarte tannhjulet med 12 tenner på akselen mellom gaffelarmene.
Наденьте сверху чёрную вилку на ось и два синих штифта. Между плечами вилки наденьте на ось малую чёрную шестерню на 12 зубьев.
Drücke die schwarze Gabel von oben auf die Achse und die zwei blauen Stifte. Schiebe das kleine schwarze Zahnrad mit 12 Zähnen zwischen den Gabelarmen auf die Achse.
""", MORE)
way(y=-3.4)
place(87408, BLACK, 0, -15.5, 2, 'Zy')
way(y=-6)
place(32270, BLACK, 0, -17, 2, 'xZ')
stage(67, 67, FRONT_RIGHT, """
Hold the red straight connector lengthways between the fork arms. Hold the small tan gear on its right, teeth on the black gear. Push a grey 5L axle through fork, gear and the round hole of the connector, equally far out on both sides.
Hold den rette røde koblingen på langs mellom gaffelarmene. Hold det lille lysebrune tannhjulet til høyre for den, med tennene mot det svarte. Skyv en grå 5L-aksel gjennom gaffel, tannhjul og det runde hullet i koblingen, like langt ut på begge sider.
Держите прямой красный соединитель вдоль модели между плечами вилки. Справа от него держите малую бежевую шестерню зубьями на чёрной. Проденьте серую ось 5L через вилку, шестерню и круглое отверстие соединителя, поровну с обеих сторон.
Halte den geraden roten Verbinder längs zwischen die Gabelarme. Halte rechts daneben das kleine beige Zahnrad, Zähne auf dem schwarzen. Schiebe eine graue 5L-Achse durch Gabel, Zahnrad und das runde Loch des Verbinders, auf beiden Seiten gleich weit heraus.
""", MORE)
# The axle runs in the round hole of the connector and stands at the angle of the cranks.
way(x=-5.7)
pin(0, -18, 2, 'x', 32073, pitch=45)
way()
place(32034, RED, 0, -18, 2)
place(6589, TAN, -.65, -18, 2, 'yZ', 45)
stage(68, 68, FRONT_RIGHT, """
Press a 2L beam with its cross hole onto each end of the axle. The left one points down and back, the right one down and forward, a quarter turn apart. Push a red 2L axle into the front of the red connector.
Trykk en 2L-bjelke med krysshullet på hver ende av akselen. Den venstre peker ned og bakover, den høyre ned og fremover, en kvart omdreining fra hverandre. Skyv en rød 2L-aksel inn foran i den røde koblingen.
Наденьте на каждый конец оси крестовым отверстием балку 2L. Левая смотрит вниз и назад, правая вниз и вперёд, между ними четверть оборота. Вставьте спереди в красный соединитель красную ось 2L.
Drücke auf jedes Ende der Achse einen 2L-Träger mit dem Kreuzloch. Der linke zeigt nach unten und hinten, der rechte nach unten und vorn, eine Vierteldrehung auseinander. Schiebe vorn in den roten Verbinder eine rote 2L-Achse.
""", MORE)
for s in sides:
    way(x=3*s)
    place(60483, BLACK, 2*s, -18, 2, 'yX', 225 if s > 0 else -45)
way(z=2.6)
pin(0, -18, 3.5, 'z', 32062)

# Pages 69-72. The two white side panels and the gear frame go on the motors.
frame = len(STEPS)-9


def skirt(s, text):
    stage(69, 69, FRONT_RIGHT, text, BOX)
    beam(5, 3*s, -10, 1, 'x', 'z')
    way(z=2.6)
    for x in (1, 3):
        pin(x*s, -10, 1.5, 'z')
    way(z=2.4)
    for x in (4, 5):
        pin(x*s, -10, 1.5, 'z')
    way(z=5.4)
    place(64391 if s > 0 else 64683, WHITE, 5*s, -10, 2, 'XY')


skirt(1, """
Push four black pins into holes 1, 3, 4 and 5 of a 5L beam. Press the white panel onto the pins in holes 4 and 5, its tip pointing forward.
Skyv fire svarte pinner inn i hull 1, 3, 4 og 5 i en 5L-bjelke. Trykk det hvite panelet på pinnene i hull 4 og 5 med spissen forover.
Вставьте в отверстия 1, 3, 4 и 5 балки 5L четыре чёрных штифта. На штифты в отверстиях 4 и 5 наденьте белую панель остриём вперёд.
Stecke vier schwarze Stifte in Loch 1, 3, 4 und 5 eines 5L-Trägers. Drücke auf die Stifte in Loch 4 und 5 die weiße Verkleidung, Spitze nach vorn.
""")
skirt(-1, """
Build the other side as a mirror image with the other white panel. Hole 1 is at the inner end again.
Bygg den andre siden som et speilbilde med det andre hvite panelet. Hull 1 er igjen i den indre enden.
Соберите другую сторону зеркально с другой белой панелью. Отверстие 1 снова на внутреннем конце.
Baue die andere Seite als Spiegelbild mit der anderen weißen Verkleidung. Loch 1 ist wieder am inneren Ende.
""")
stage(69, 69, BACK_LEFT, """
Turn the gear frame around. Press both beams onto the lower edge of the gear frame. The two free pins of each beam go into the holes beside the middle.
Snu girrammen. Trykk begge bjelkene på den nedre kanten av girrammen. De to ledige pinnene i hver bjelke går inn i hullene ved siden av midten.
Поверните раму с шестернями. Прижмите обе балки к нижнему краю рамы с шестернями. По два свободных штифта каждой балки входят в отверстия рядом со средним.
Drehe den Getrieberahmen um. Drücke beide Träger an die untere Kante des Getrieberahmens. Die zwei freien Stifte jedes Trägers gehen in die Löcher neben der Mitte.
""")
FOCUS[len(STEPS)] = frame
move(since(frame+10), z=-3.4)
stage(70, 71, FRONT_RIGHT, """
Turn the gear frame around again and lower it onto the medium motor. The grey axle goes into the red hub, the two black pins into the red double blocks. Turn the hub a little if the axle doesn't fit.
Snu girrammen igjen og senk den ned på den mellomstore motoren. Den grå akselen går inn i det røde navet, de to svarte pinnene i de røde dobbeltklossene. Drei navet litt hvis akselen ikke passer.
Снова поверните раму с шестернями и опустите её на средний мотор. Серая ось входит в красную ступицу, два чёрных штифта в красные двойные блоки. Если ось не входит, немного поверните ступицу.
Drehe den Getrieberahmen wieder um und senke ihn auf den mittleren Motor. Die graue Achse geht in die rote Nabe, die zwei schwarzen Stifte in die roten Doppelblöcke. Drehe die Nabe ein wenig, wenn die Achse nicht passt.
""")
dock(y=-4, start=frame)
near(100)
stage(72, 72, BACK_RIGHT, """
Turn the model around. Take two dark tan 3L axles with stop. On each side push one from the inside of the rear frame through its middle hole and the end hole of the L beam. The stops stay inside.
Snu modellen. Ta to mørkebeige 3L-aksler med stopp. Skyv en på hver side fra innsiden av den bakre rammen gjennom midthullet og endehullet i vinkelbjelken. Stoppene blir på innsiden.
Поверните модель. Возьмите две тёмно-бежевые оси 3L с упором. С каждой стороны проденьте по одной изнутри задней рамы через её среднее отверстие и крайнее отверстие угловой балки. Упоры остаются внутри.
Drehe das Modell um. Nimm zwei dunkelbeige 3L-Achsen mit Anschlag. Schiebe auf jeder Seite eine von der Innenseite des hinteren Rahmens durch sein mittleres Loch und das Endloch des Winkelträgers. Die Anschläge bleiben innen.
""")
for s in sides:
    pin(4*s, -12, -1, outward(-s), 6587)
    pose([count()], 1, 2, 0, (0, 0, 0), (-2.2*s, 0, -3))
    arrow((3.1*s, -12, -3.7), (1.6*s, -12, -2.2), (1.4*s, -12, -1.2), (2.4*s, -12, -1))
near(110)
stage(73, 73, BACK_RIGHT, """
Slide a red double block and then two short red blocks onto two black 6L axles. The double block is level with the front ends. Hold the group in the rear frame from behind and push it up onto the two long blue pins.
Skyv en rød dobbeltkloss og så to korte røde klosser på to svarte 6L-aksler. Dobbeltklossen er jevn med de fremre endene. Hold gruppen inn i den bakre rammen bakfra og skyv den opp på de to lange blå pinnene.
Наденьте на две чёрные оси 6L красный двойной блок, а затем два коротких красных блока. Двойной блок стоит вровень с передними концами. Заведите узел сзади в заднюю раму и поднимите его на два длинных синих штифта.
Schiebe auf zwei schwarze 6L-Achsen einen roten Doppelblock und dann zwei kurze rote Blöcke. Der Doppelblock ist bündig mit den vorderen Enden. Halte die Gruppe von hinten in den hinteren Rahmen und schiebe sie hoch auf die zwei langen blauen Stifte.
""")
way(y=1.7)
place(32184, RED, 0, -14, 0, 'zx')
bars = []
for s in sides:
    pin(s, -14, 1.5, 'z', 3706)
    bars.append(count())
    PARKED[count()] = len(STEPS)+1, (0, 0, -80)
    place(6536, RED, s, -14, -1, 'z'+outward(s))
near(110)
stage(74, 75, [1.4, -.6, .25], """
Hold the second red double block between the two frames. Push both axles forward through it and through the gear frame until they stick out two studs at the front.
Hold den andre røde dobbeltklossen mellom de to rammene. Skyv begge akslene forover gjennom den og gjennom girrammen til de stikker to hull ut foran.
Держите между двумя рамами второй красный двойной блок. Продвиньте обе оси вперёд через него и через раму с шестернями, чтобы спереди они выступали на два модуля.
Halte den zweiten roten Doppelblock zwischen die zwei Rahmen. Schiebe beide Achsen nach vorn durch ihn und durch den Getrieberahmen, bis sie vorn zwei Löcher weit herausstehen.
""")
place(32184, RED, 0, -14, 1, 'zx')
for s in sides:
    arrow((s, -14, -8.6), (s, -14, -5.9))
near(110)
stage(76, 76, FRONT_RIGHT, """
Turn the front to you. Press the grey connectors with their pins into the upper corners of the gear frame. The axle ends go through their cross holes.
Snu fremsiden mot deg. Trykk de grå koblingene med pinnene inn i de øvre hjørnene på girrammen. Akselendene går gjennom krysshullene.
Поверните модель передом к себе. Вставьте серые соединители штифтами в верхние углы рамы с шестернями. Концы осей проходят через их крестовые отверстия.
Drehe die Vorderseite zu dir. Drücke die grauen Verbinder mit ihren Stiften in die oberen Ecken des Getrieberahmens. Die Achsenden gehen durch ihre Kreuzlöcher.
""")
for s in sides:
    way(z=4)
    place(32068, GREY, 2*s, -14, 2.5, 'yz' if s > 0 else 'Yz')
near(110)
stage(77, 77, FRONT_RIGHT, """
Push a long blue pin through the end hole of a long red block, up to the collar. Press another long red block onto each side, lower end two holes further down. All cross holes are at the outer ends and face forward.
Skyv en lang blå pinne gjennom endehullet i en lang rød kloss, helt til kragen. Trykk en lang rød kloss til på hver side, den nedre enden to hull lenger ned. Alle krysshullene er i de ytre endene og vender forover.
Проденьте длинный синий штифт через крайнее отверстие длинного красного блока до буртика. С каждой стороны наденьте ещё по длинному красному блоку, нижним концом на два отверстия ниже. Все крестовые отверстия находятся на внешних концах и смотрят вперёд.
Schiebe einen langen blauen Stift durch das Endloch eines langen roten Blocks bis zum Bund. Drücke auf jede Seite einen weiteren langen roten Block, das untere Ende zwei Löcher tiefer. Alle Kreuzlöcher sind an den äußeren Enden und zeigen nach vorn.
""", BOX)
place(42003, RED, 0, -17, 4, 'zy')
way(x=-3.6)
pin(0, -16, 4, 'x', 6558)
for s in sides:
    way(x=s*(3.4 if s > 0 else 6.4))
    place(42003, RED, s, -15, 4, 'zY')
stage(77, 77, FRONT_RIGHT, """
Press the group onto the front. The upper cross hole goes onto the red axle, the two lower ones onto the black axles.
Trykk gruppen på fremsiden. Det øverste krysshullet går på den røde akselen, de to nederste på de svarte akslene.
Наденьте узел спереди. Верхнее крестовое отверстие садится на красную ось, два нижних на чёрные оси.
Drücke die Gruppe vorn auf. Das obere Kreuzloch geht auf die rote Achse, die zwei unteren auf die schwarzen Achsen.
""")
dock(z=4.4)
near(110)


# Pages 78-90. The head nods on the grey 3L axle in the neck and wags on the neck pin.
# Both angles solve the two five-stud links for cranks a quarter turn apart.
WAG = 0, 1, -.4758928, (0, -18, -1)
NOD = 1, 2, 4.70888595, (0, -20, -1)
TURN = [NOD, WAG]
stage(78, 78, FRONT_RIGHT, """
Build the head on the table. Push a grey 3L axle through the front hole of the tab under the infrared sensor and a long blue pin through the hole behind it. Both stick out on both sides.
Bygg hodet på bordet. Skyv en grå 3L-aksel gjennom det fremre hullet i festet under IR-sensoren og en lang blå pinne gjennom hullet bak. Begge stikker ut på begge sider.
Соберите голову на столе. Проденьте серую ось 3L через переднее отверстие ушка под инфракрасным датчиком, а длинный синий штифт через отверстие за ним. Оба выступают с двух сторон.
Baue den Kopf auf dem Tisch. Schiebe eine graue 3L-Achse durch das vordere Loch der Lasche unter dem Infrarotsensor und einen langen blauen Stift durch das Loch dahinter. Beide stehen auf beiden Seiten heraus.
""", BOX)
head = len(STEPS)
place(95654, WHITE, 0, -22, 1, 'Xy')
way(x=-3.6)
pin(0, -22, 1, 'x', 4519)
pin(0, -22, 0, 'x', 6558)
stage(79, 79, BEHIND, """
Turn the head around. Slide holes 1 and 2 of a 7L beam onto the axle and the blue pin on the far side of the picture. Press the grey block with four pins into holes 4 and 6 from the inside.
Snu hodet. Skyv hull 1 og 2 i en 7L-bjelke på akselen og den blå pinnen på den andre siden i bildet. Trykk den grå klossen med fire pinner inn i hull 4 og 6 fra innsiden.
Поверните голову. С дальней на рисунке стороны наденьте балку 7L отверстиями 1 и 2 на ось и синий штифт. С внутренней стороны вставьте в отверстия 4 и 6 серый блок с четырьмя штифтами.
Drehe den Kopf um. Schiebe Loch 1 und 2 eines 7L-Trägers auf der hinteren Seite im Bild auf die Achse und den blauen Stift. Drücke den grauen Block mit vier Stiften von innen in Loch 4 und 6.
""", MORE)
way(x=3)
beam(7, 1, -22, -2)
way(x=-1.8)
place(48989, GREY, 0, -22, -3, 'yz')
stage(80, 80, BEHIND, """
Press the second 7L beam onto the axle, the blue pin and the grey block. Push a long blue pin, short end first, from above into the front hole of the grey block. Push a black pin from below into its rear hole.
Trykk den andre 7L-bjelken på akselen, den blå pinnen og den grå klossen. Skyv en lang blå pinne ovenfra inn i det fremre hullet i den grå klossen med den korte enden først. Skyv en svart pinne nedenfra inn i det bakre hullet.
Наденьте вторую балку 7L на ось, синий штифт и серый блок. Сверху вставьте в переднее отверстие серого блока длинный синий штифт коротким концом. Снизу вставьте в его заднее отверстие чёрный штифт.
Drücke den zweiten 7L-Träger auf die Achse, den blauen Stift und den grauen Block. Stecke von oben einen langen blauen Stift mit dem kurzen Ende in das vordere Loch des grauen Blocks. Stecke von unten einen schwarzen Stift in sein hinteres Loch.
""", MORE)
way(x=-3.4)
beam(7, -1, -22, -2)
way(y=-3.6)
pin(0, -22, -2, 'y', 6558)
way(y=2.6)
pin(0, -21.5, -4, 'y')
stage(81, 81, BEHIND, """
Press the red straight connector crosswise onto the upright blue pin. Push a grey 5L axle through hole 5 of both beams and the cross hole of the grey block.
Trykk den rette røde koblingen på tvers på den stående blå pinnen. Skyv en grå 5L-aksel gjennom hull 5 i begge bjelkene og krysshullet i den grå klossen.
Наденьте поперёк на вертикальный синий штифт прямой красный соединитель. Проденьте серую ось 5L через отверстие 5 обеих балок и крестовое отверстие серого блока.
Drücke den geraden roten Verbinder quer auf den senkrechten blauen Stift. Schiebe eine graue 5L-Achse durch Loch 5 beider Träger und das Kreuzloch des grauen Blocks.
""", MORE)
way(y=-2.8)
place(32034, RED, 0, -23, -2, 'yz')
way(x=-5.8)
pin(0, -22, -3, 'x', 32073)
stage(82, 82, BEHIND, """
Push a black pin into the round hole of each short red connector. Press the connectors onto the ends of the 5L axle so that the pins point up.
Skyv en svart pinne inn i det runde hullet i hver korte røde kobling. Trykk koblingene på endene av 5L-akselen slik at pinnene peker opp.
Вставьте в круглое отверстие каждого короткого красного соединителя чёрный штифт. Наденьте соединители на концы оси 5L так, чтобы штифты смотрели вверх.
Stecke in das runde Loch jedes kurzen roten Verbinders einen schwarzen Stift. Drücke die Verbinder so auf die Enden der 5L-Achse, dass die Stifte nach oben zeigen.
""", MORE)
for s in sides:
    way(x=2.8*s)
    place(32013, RED, 3*s, -22, -3, 'yz' if s > 0 else 'yZ')
    way(x=2.8*s, y=-2.6)
    pin(3*s, -22.5, -3, 'y')

stage(83, 83, FRONT_RIGHT, """
Build the neck. Slide a red double block onto two black 6L axles, one stud from the front ends. Press a red bush onto each front end and a short red block onto each axle from behind, round hole down.
Bygg halsen. Skyv en rød dobbeltkloss på to svarte 6L-aksler, ett hull fra de fremre endene. Trykk en rød bøssing på hver fremre ende og en kort rød kloss på hver aksel bakfra med det runde hullet ned.
Соберите шею. Наденьте на две чёрные оси 6L красный двойной блок, отступив один модуль от передних концов. Спереди на каждую ось наденьте красную втулку, а сзади короткий красный блок круглым отверстием вниз.
Baue den Hals. Schiebe einen roten Doppelblock auf zwei schwarze 6L-Achsen, ein Loch weit von den vorderen Enden. Drücke auf jedes vordere Ende eine rote Buchse und von hinten auf jede Achse einen kurzen roten Block, rundes Loch nach unten.
""", BOX)
place(32184, RED, 0, -21, 0, 'zx')
for s in sides:
    way(z=-4.8)
    pin(s, -21, -1.5, 'z', 3706)
    way(z=2.4)
    place(3713, RED, s, -21, 1)
    way(z=-9.4)
    place(6536, RED, s, -21, -1, 'zy')
stage(83, 83, FRONT_RIGHT, """
Hold a long red block, cross hole up, between the two short blocks and push a grey 3L axle through all three. From behind, slide a double block, a 5L beam and another double block onto the axles. Push black pins into both ends of the 5L beam from the front.
Hold en lang rød kloss med krysshullet opp mellom de to korte klossene, og skyv en grå 3L-aksel gjennom alle tre. Skyv en dobbeltkloss, en 5L-bjelke og en dobbeltkloss til på akslene bakfra. Skyv svarte pinner inn i begge ender av 5L-bjelken forfra.
Держите длинный красный блок крестовым отверстием вверх между двумя короткими и проденьте через все три серую ось 3L. Сзади наденьте на оси двойной блок, балку 5L и ещё один двойной блок. Спереди вставьте чёрные штифты в оба конца балки 5L.
Halte einen langen roten Block, Kreuzloch oben, zwischen die zwei kurzen Blöcke und schiebe eine graue 3L-Achse durch alle drei. Schiebe von hinten einen Doppelblock, einen 5L-Träger und noch einen Doppelblock auf die Achsen. Stecke von vorn schwarze Stifte in beide Enden des 5L-Trägers.
""", MORE)
TURN = [WAG]
place(42003, RED, 0, -19, -1)
way(x=-3.6)
pin(0, -20, -1, 'x', 4519)
TURN = [NOD, WAG]
way(z=-3.6)
place(32184, RED, 0, -21, -2, 'zx')
way(z=-5.6)
beam(5, 0, -21, -3, 'x', 'z')
for s in sides:
    way(z=-3)
    pin(2*s, -21, -2.5, 'z')
way(z=-7.6)
place(32184, RED, 0, -21, -4, 'zx')
stage(83, 83, FRONT_RIGHT, """
Push a red 2L axle into the cross hole of two long red blocks, half way. Press the blocks with their end holes onto the two black pins, axles inwards, and lean both a little outwards.
Skyv en rød 2L-aksel halvveis inn i krysshullet i to lange røde klosser. Trykk klossene med endehullene på de to svarte pinnene med akslene innover, og legg begge litt utover.
Вставьте до половины красные оси 2L в крестовые отверстия двух длинных красных блоков. Наденьте блоки крайними отверстиями на два чёрных штифта осями внутрь и немного наклоните оба наружу.
Schiebe in das Kreuzloch von zwei langen roten Blöcken je eine rote 2L-Achse, halb hinein. Drücke die Blöcke mit den Endlöchern auf die zwei schwarzen Stifte, Achsen nach innen, und neige beide etwas nach außen.
""", MORE)
flaps = {}
for s in sides:
    way(z=3)
    place(42003, RED, 2*s, -22, -2)
    pin(1.5*s, -23, -2, 'x', 32062)
    flaps[s] = count()-1, count()
    pose(flaps[s], 0, 1, 32*s, (2*s, -21, 0))
neck = len(STEPS)-2
stage(83, 83, FRONT_RIGHT, """
Turn the sensor to you again. Push the neck up under the head. The long blue pin and the black pin go into the middle holes of the second and third double block.
Snu sensoren mot deg igjen. Skyv halsen opp under hodet. Den lange blå pinnen og den svarte pinnen går inn i midthullene i den andre og tredje dobbeltklossen.
Снова поверните датчик к себе. Вставьте шею снизу под голову. Длинный синий и чёрный штифты входят в средние отверстия второго и третьего двойных блоков.
Drehe den Sensor wieder zu dir. Schiebe den Hals von unten an den Kopf. Der lange blaue Stift und der schwarze Stift gehen in die mittleren Löcher des zweiten und dritten Doppelblocks.
""", MORE)
FOCUS[len(STEPS)] = head
docked = since(neck)
move(docked, y=3.4)
for s in sides:
    pose(flaps[s], 0, 1, 32*s, (2*s, -21, 0))
stage(84, 84, BEHIND, """
Turn the head around. Swing the two long red blocks inwards. The red axles go into the ends of the red connector and lock head and neck together.
Snu hodet. Sving de to lange røde klossene innover. De røde akslene går inn i endene på den røde koblingen og låser hode og hals sammen.
Поверните голову. Поверните два длинных красных блока внутрь. Красные оси входят в концы красного соединителя и скрепляют голову с шеей.
Drehe den Kopf um. Schwenke die zwei langen roten Blöcke nach innen. Die roten Achsen gehen in die Enden des roten Verbinders und verriegeln Kopf und Hals.
""", MORE)
for s in sides:
    move(flaps[s])
    pose(flaps[s], 0, 1, 32*s, (2*s, -21, 0))
    arrow(*((s*(2+3.1*sin(radians(a))), -21-3.1*cos(radians(a)), -2) for a in (62, 48, 34, 20)))

# Pages 85-88. The cheeks tip down onto the two upright pins.
cheeks = {}
TIP = -15


def cheek(s, page, texts):
    c, n = cos(radians(29)), sin(radians(29))

    def at(d):
        return s*(2+d*c), -25-d*n
    inner = [-1.6*s, -.6, .8]
    stage(page, page, inner, texts[0], BOX)
    first = len(STEPS)
    place(64391 if s > 0 else 64683, WHITE, 3*s, -23, 1, 'Xy')
    way(z=3.2)
    for y in (-25, -24):
        pin(2*s, y, 1.5, 'z')
    way(z=-3.4)
    place(98568, RED, *at(1), .5, roll=-29*s)
    way()
    pin(*at(1), 1, 'z', 32054)
    way(z=8.8)
    place(61070 if s > 0 else 61071, WHITE, *at(1), 2, 'zy' if s > 0 else 'Zy', roll=-29*s)
    stage(page, page, inner, texts[1], MORE)
    way(z=2.6)
    pin(*at(2), 2.5, 'z')
    for z, angle, shift in ((2.75, 75, 4.8), (3.25, 40, 7.6)):
        way(z=shift)
        place(98347, WHITE, *at(2), z, 'zx' if s > 0 else 'ZX', roll=angle*s)
    stage(page, page, FRONT_LEFT if s > 0 else FRONT_RIGHT, texts[2], MORE)
    FOCUS[len(STEPS)] = head
    cheeks[s] = since(first)
    move(cheeks[s], y=-.9, z=-3.4)
    arrow((2*s, -24.75, -.8), (2*s, -23.95, 2.2))
    for part_, side in cheeks.items():
        pose(side, 1, 2, TIP, (0, -24, 2))


cheek(1, 85, ["""
Build the left cheek. Push black pins into the two upper front holes of the white panel. Push the red blade into the hollow end of a red stop pin. This pin goes from behind through the middle hole of the curved panel, the panel onto the upper black pin.
Bygg det venstre kinnet. Skyv svarte pinner inn i de to øverste hullene foran på det hvite panelet. Skyv det røde bladet inn i den hule enden på en rød stoppepinne. Denne pinnen går bakfra gjennom midthullet i det buede panelet, og panelet går på den øverste svarte pinnen.
Соберите левую щеку. Вставьте чёрные штифты в два верхних отверстия спереди на белой панели. Вставьте красное лезвие в полый конец красного штифта с упором. Этот штифт проходит сзади через среднее отверстие изогнутой панели, а панель садится на верхний чёрный штифт.
Baue die linke Wange. Stecke schwarze Stifte in die zwei oberen Löcher vorn an der weißen Verkleidung. Stecke die rote Klinge in das hohle Ende eines roten Anschlagstifts. Dieser Stift geht von hinten durch das mittlere Loch der gebogenen Verkleidung, und sie kommt auf den oberen schwarzen Stift.
""", """
Push a black pin into the free hole of the curved panel. Press two white claws onto it, one steep and one flat.
Skyv en svart pinne inn i det ledige hullet i det buede panelet. Trykk to hvite klør på den, en bratt og en flat.
Вставьте в свободное отверстие изогнутой панели чёрный штифт. Наденьте на него два белых когтя, один круто, другой полого.
Stecke einen schwarzen Stift in das freie Loch der gebogenen Verkleidung. Drücke zwei weiße Krallen darauf, eine steil und eine flach.
""", """
Hold the cheek behind the sensor, its rear end raised a little. Push the lower black pin into the round boss on the left side of the sensor.
Hold kinnet bak sensoren med den bakre enden litt hevet. Skyv den nederste svarte pinnen inn i den runde tappen på venstre side av sensoren.
Держите щеку позади датчика, немного приподняв её задний конец. Вставьте нижний чёрный штифт в круглую втулку с левой стороны датчика.
Halte die Wange hinter den Sensor, das hintere Ende etwas angehoben. Stecke den unteren schwarzen Stift in die runde Hülse an der linken Seite des Sensors.
"""])
cheek(-1, 86, ["""
Build the right cheek as a mirror image. Two black pins go into the panel. The blade goes into the stop end of the red pin. This pin goes through the curved panel from behind, and the curved panel goes onto the upper black pin.
Bygg det høyre kinnet som et speilbilde. To svarte pinner går inn i panelet. Bladet går inn i stoppenden på den røde pinnen. Denne pinnen går gjennom det buede panelet bakfra, og det buede panelet går på den øverste svarte pinnen.
Соберите правую щеку зеркально. Два чёрных штифта входят в панель. Лезвие входит в конец красного штифта с упором. Этот штифт проходит сзади через изогнутую панель, а она садится на верхний чёрный штифт.
Baue die rechte Wange als Spiegelbild. Zwei schwarze Stifte gehen in die Verkleidung. Die Klinge geht in das Anschlagende des roten Stifts. Dieser Stift geht von hinten durch die gebogene Verkleidung, und sie kommt auf den oberen schwarzen Stift.
""", """
Push a black pin into the free hole of the curved panel. Press two white claws onto it, one steep and one flat.
Skyv en svart pinne inn i det ledige hullet i det buede panelet. Trykk to hvite klør på den, en bratt og en flat.
Вставьте в свободное отверстие изогнутой панели чёрный штифт. Наденьте на него два белых когтя, один круто, другой полого.
Stecke einen schwarzen Stift in das freie Loch der gebogenen Verkleidung. Drücke zwei weiße Krallen darauf, eine steil und eine flach.
""", """
Push the lower black pin into the boss on the right side of the sensor, the rear end raised a little again.
Skyv den nederste svarte pinnen inn i tappen på høyre side av sensoren, igjen med den bakre enden litt hevet.
Вставьте нижний чёрный штифт во втулку с правой стороны датчика, снова немного приподняв задний конец.
Stecke den unteren schwarzen Stift in die Hülse an der rechten Seite des Sensors, das hintere Ende wieder etwas angehoben.
"""])
stage(87, 88, FRONT_RIGHT, """
Push both cheeks fully forward and press their rear ends down. The two upright black pins go into the round holes of the white panels.
Skyv begge kinnene helt frem og trykk de bakre endene ned. De to stående svarte pinnene går inn i de runde hullene i de hvite panelene.
Сдвиньте обе щеки до конца вперёд и прижмите их задние концы вниз. Два вертикальных чёрных штифта входят в круглые отверстия белых панелей.
Schiebe beide Wangen ganz nach vorn und drücke ihre hinteren Enden nach unten. Die zwei senkrechten schwarzen Stifte gehen in die runden Löcher der weißen Verkleidungen.
""", MORE)
FOCUS[len(STEPS)] = head
for s in sides:
    move(cheeks[s])
    pose(cheeks[s], 1, 2, TIP, (0, -24, 2))
    arrow(*((4.8*s, -24-7*sin(radians(a)), 2-7*cos(radians(a))) for a in (36, 28, 20, 12)))

links = {}


def link(s, page, eye, texts):
    """Ball, link and ball pin that move the head, pages 89 and 90."""
    global TURN
    TURN = [NOD, WAG]
    stage(page, page, eye, texts[0], BOX)
    place(59443, RED, 1.5*s, -22, 2, 'yz')
    if s > 0:
        way(x=-3.4)
        pin(0, -22, 2, 'x', 4519)
    way(x=2*s)
    pin(2.5*s, -22, 2, outward(-s), 2736)
    ball = turned((3*s, -22, 2), TURN)
    TURN = []
    y, z = -18+sqrt(.5), 2-s*sqrt(.5)       # outer holes of the two cranks
    way(x=5*s)
    rod(32005, ball, (3*s, y, z), (1, 0, 0))
    way(x=1.8*s)
    pin(2.5*s, y, z, outward(-s), 6628)
    links[s] = count()-1, count()
    for u, v, w in (ball, (0, y, z)):
        arrow((7.4*s, v, w), (5.5*s, v, w))
    TURN = [NOD, WAG]
    stage(page, page, eye, texts[1], MORE)
    FOCUS[len(STEPS)] = head
    dock_ = since(len(STEPS)-1)
    move(dock_, x=3.4*s)


HEAD_ON = [0, -.2, 1]
link(1, 89, HEAD_ON, ["""
Push a grey ball with axle into one end of a red joiner and a grey 3L axle into the other. Snap a short black link onto the ball and a black ball pin into its lower end, pin pointing inwards.
Skyv en grå kule med aksel inn i den ene enden av en rød kobling og en grå 3L-aksel inn i den andre. Klikk en kort svart stang på kulen og en svart kulepinne inn i den nederste enden med pinnen innover.
Вставьте в один конец красной муфты серый шарик с осью, а в другой серую ось 3L. Защёлкните на шарике короткую чёрную тягу, а в её нижний конец чёрный шаровой штифт, штифтом внутрь.
Stecke eine graue Kugel mit Achse in ein Ende eines roten Verbinders und eine graue 3L-Achse in das andere. Raste eine kurze schwarze Stange auf die Kugel und in ihr unteres Ende einen schwarzen Kugelstift, Stift nach innen.
""", """
Push the axle from the left through the small hole at the front, below the window of the sensor.
Skyv akselen fra venstre gjennom det lille hullet foran, under vinduet på sensoren.
Проденьте ось слева через маленькое отверстие спереди под окном датчика.
Schiebe die Achse von links durch das kleine Loch vorn unter dem Fenster des Sensors.
"""])
link(-1, 90, HEAD_ON, ["""
Build the second link with a red joiner, a grey ball, a short link and a black ball pin. It has no axle of its own.
Bygg den andre stangen med en rød kobling, en grå kule, en kort stang og en svart kulepinne. Den har ingen egen aksel.
Соберите вторую тягу: красная муфта, серый шарик, короткая тяга и чёрный шаровой штифт. Своей оси у неё нет.
Baue die zweite Stange mit einem roten Verbinder, einer grauen Kugel, einer kurzen Stange und einem schwarzen Kugelstift. Sie hat keine eigene Achse.
""", """
Press the joiner onto the free end of the grey axle from the right. Both links must swing freely.
Trykk koblingen på den ledige enden av den grå akselen fra høyre. Begge stengene skal svinge fritt.
Наденьте муфту справа на свободный конец серой оси. Обе тяги должны свободно качаться.
Drücke den Verbinder von rechts auf das freie Ende der grauen Achse. Beide Stangen müssen frei schwingen.
"""])
TURN = []


def spread():
    """The two links hang outside the cranks until their ball pins are pushed in."""
    for s in sides:
        pose(links[s], 0, 1, -22*s, tuple(turned((3*s, -22, 2), [NOD, WAG])))


stage(91, 91, FRONT_RIGHT, """
Lower the head onto the robot. The long red block at the bottom goes between the two red double blocks, the two links hang outside the cranks.
Senk hodet ned på roboten. Den lange røde klossen nederst går ned mellom de to røde dobbeltklossene, de to stengene henger utenfor sveivene.
Опустите голову на робота. Длинный красный блок внизу входит между двумя красными двойными блоками, обе тяги висят снаружи от кривошипов.
Senke den Kopf auf den Roboter. Der lange rote Block unten geht zwischen die zwei roten Doppelblöcke, die zwei Stangen hängen außen an den Kurbeln.
""")
docked = since(head)
move(docked, y=-3.5)
spread()
arrow((0, -20.2, -1), (0, -18.7, -1))
near(110)
stage(91, 91, BACK_LEFT, """
Turn the model around. Press a red bush onto the short end of the dark grey axle with stop. Push the axle from behind through the rear double block, the neck and the front double block into the red connector.
Snu modellen. Trykk en rød bøssing på den korte enden av den mørkegrå akselen med stopp. Skyv akselen bakfra gjennom den bakre dobbeltklossen, halsen og den fremre dobbeltklossen inn i den røde koblingen.
Поверните модель. На короткий конец тёмно-серой оси с упором наденьте красную втулку. Сзади проденьте ось через задний двойной блок, шею и передний двойной блок в красный соединитель.
Drehe das Modell um. Drücke eine rote Buchse auf das kurze Ende der dunkelgrauen Achse mit Anschlag. Schiebe die Achse von hinten durch den hinteren Doppelblock, den Hals und den vorderen Doppelblock in den roten Verbinder.
""")
way(z=-6)
pin(0, -18, -1.125, 'z', 32209)     # The tip rests on the wall in the middle of the red connector.
way(z=-8)
place(3713, RED, 0, -18, -3.5)
spread()
near(110)
stage(92, 92, FRONT_RIGHT, """
Turn the front to you. Press the black ball pins of the two links into the outer holes of the cranks. Turn a black side axle slowly by hand, the head must nod and wag without jamming.
Snu fremsiden mot deg. Trykk de svarte kulepinnene på de to stengene inn i de ytre hullene i sveivene. Drei en svart sideaksel sakte for hånd, hodet skal nikke og vugge uten å henge.
Поверните модель передом к себе. Вставьте чёрные шаровые штифты обеих тяг во внешние отверстия кривошипов. Медленно поверните рукой чёрную боковую ось: голова должна кивать и качаться без заеданий.
Drehe die Vorderseite zu dir. Drücke die schwarzen Kugelstifte der zwei Stangen in die äußeren Löcher der Kurbeln. Drehe eine schwarze Seitenachse langsam von Hand, der Kopf muss ohne Klemmen nicken und wackeln.
""")
spread()
for s in sides:
    move(links[s])
    y, z = -18+sqrt(.5), 2-s*sqrt(.5)
    arrow((4.6*s, y-.9, z), (3.9*s, y-.4, z), (2.7*s, y, z))
near(110)

# Pages 93-94. Four leads go in before the brick closes the front.


def lead(first, last, eye, length, text, *points):
    stage(first, last, eye, text)
    CABLES[len(STEPS)] = {length: 1}
    arrow(*points)


lead(93, 93, [-.6, .45, 1], '25 cm', """
Plug a 25 cm cable into the medium motor from below. Lead it up in front of the motor. The free end comes later into port A.
Koble en 25 cm-kabel til den mellomstore motoren nedenfra. Før den opp foran motoren. Den ledige enden skal senere i port A.
Снизу подключите к среднему мотору кабель 25 см. Проведите его вверх перед мотором. Свободный конец позже пойдёт в порт A.
Stecke ein 25-cm-Kabel von unten in den mittleren Motor. Führe es vor dem Motor nach oben. Das freie Ende kommt später in Anschluss A.
""", (2.3, -15, 9), (2, -16.5, 7), (1.2, -9, 5), (.6, -1, 4.5), (.2, .8, 3.2), (0, -.4, 2.2))
lead(93, 93, FRONT_LEFT, '25 cm', """
Plug the second 25 cm cable into the top of the left large motor. Lead it forward past the neck. Its free end is for port B.
Koble den andre 25 cm-kabelen til toppen av den venstre store motoren. Før den forover forbi halsen. Den ledige enden er til port B.
Подключите второй кабель 25 см сверху к левому большому мотору. Проведите его вперёд мимо шеи. Свободный конец для порта B.
Stecke das zweite 25-cm-Kabel oben in den linken großen Motor. Führe es am Hals vorbei nach vorn. Das freie Ende ist für Anschluss B.
""", (1, -15, 9), (2.5, -17, 7), (5, -17, 2), (4, -16.5, -2.5), (3, -13.2, -3))
lead(93, 93, FRONT_RIGHT, '25 cm', """
Plug the third 25 cm cable into the top of the right large motor. Lead it down beside the motor and up again at the front. Its free end is for port C.
Koble den tredje 25 cm-kabelen til toppen av den høyre store motoren. Før den ned ved siden av motoren og opp igjen foran. Den ledige enden er til port C.
Подключите третий кабель 25 см сверху к правому большому мотору. Проведите его вниз рядом с мотором и спереди снова вверх. Свободный конец для порта C.
Stecke das dritte 25-cm-Kabel oben in den rechten großen Motor. Führe es neben dem Motor nach unten und vorn wieder hoch. Das freie Ende ist für Anschluss C.
""", (-.5, -15, 9), (-1, -16.5, 7.5), (-2, -8, 6), (-4.5, -7, 4.5), (-5, -13.5, 0), (-3, -13.2, -3))
lead(94, 94, BACK_LEFT, '50 cm', """
Turn the model around. Plug the 50 cm cable into the back of the infrared sensor. Leave a loop for the head and lead the cable down between the two large motors, then forward under the robot. The free end is for port 4.
Snu modellen. Koble 50 cm-kabelen til baksiden av IR-sensoren. La det være en bue til hodet, og før kabelen ned mellom de to store motorene og så forover under roboten. Den ledige enden er til port 4.
Поверните модель. Подключите кабель 50 см сзади к инфракрасному датчику. Оставьте петлю для движения головы и проведите кабель вниз между двумя большими моторами, затем вперёд под роботом. Свободный конец для порта 4.
Drehe das Modell um. Stecke das 50-cm-Kabel hinten in den Infrarotsensor. Lass eine Schlaufe für den Kopf und führe das Kabel zwischen den zwei großen Motoren nach unten, dann nach vorn unter den Roboter. Das freie Ende ist für Anschluss 4.
""", (0, 2.2, 3), (0, 1, -2), (0, -5, -6), (.5, -14, -7), (0, -24, -7), (0, -24.4, -1.2))

# Pages 95-97. The brick stands upright, its display to the front.
stage(95, 95, BACK_LEFT, """
Put the batteries into the EV3. Stand it upright, ports A to D on top, and turn its back to you.
Sett batteriene i EV3-en. Still den på høykant med portene A til D øverst, og snu baksiden mot deg.
Вставьте батарейки в EV3. Поставьте его вертикально портами A–D вверх и поверните к себе задней стороной.
Lege die Batterien in den EV3 ein. Stelle ihn aufrecht, Anschlüsse A bis D oben, und drehe die Rückseite zu dir.
""", BOX)
place(95646, WHITE, 0, -8, 11, 'XZ')
brick = len(STEPS)


def wing(s, eye, text):
    stage(96, 96, eye, text, BOX)
    beam(5, 4*s, -14, 6, 'x', 'z')
    way(z=2.6)
    for x in (2, 3):
        pin(x*s, -14, 6.5, 'z')
    way(z=-2.6)
    for x in (4, 6):
        pin(x*s, -14, 5.5, 'z')
    way(z=-5.4)
    place(64681 if s > 0 else 64393, WHITE, 4*s, -15, 5, 'YX' if s > 0 else 'yx')
    way(z=-2.7)
    # LEGO draws the tooth about 8 degrees steeper, 3 LDU into the beam. Here it rests on the beam.
    pin(4*s, -15, 5.5, 'z', 43093, roll=9*s)
    way(z=3)
    place(41669, RED, 4*s, -15, 6, 'Yz' if s > 0 else 'yz', roll=9*s)


wing(-1, [-1, -1.1, -1], """
Push black pins into a 5L beam, holes 1 and 2 from the front, holes 3 and 5 from behind. Press the long white panel onto the rear pins, tip pointing back. Push a blue pin, round end first, into its upper corner and press a red tooth onto it.
Skyv svarte pinner inn i en 5L-bjelke, i hull 1 og 2 forfra og i hull 3 og 5 bakfra. Trykk det lange hvite panelet på de bakre pinnene med spissen bakover. Skyv en blå pinne inn i det øvre hjørnet med den runde enden først, og trykk en rød tann på den.
Вставьте чёрные штифты в балку 5L, в отверстия 1 и 2 спереди, в отверстия 3 и 5 сзади. На задние штифты наденьте длинную белую панель остриём назад. В её верхний угол вставьте синий штифт круглым концом и наденьте на него красный зуб.
Stecke schwarze Stifte in einen 5L-Träger, in Loch 1 und 2 von vorn, in Loch 3 und 5 von hinten. Drücke auf die hinteren Stifte die lange weiße Verkleidung, Spitze nach hinten. Stecke in ihre obere Ecke einen blauen Stift mit dem runden Ende und drücke einen roten Zahn darauf.
""")
wing(1, [1, -1.1, -1], """
Build the second wing as a mirror image with the other long panel.
Bygg den andre vingen som et speilbilde med det andre lange panelet.
Соберите второе крыло зеркально с другой длинной панелью.
Baue den zweiten Flügel als Spiegelbild mit der anderen langen Verkleidung.
""")
stage(96, 96, BACK_LEFT, """
Press the two free pins of each wing into the holes at the top of the back of the EV3. The wings point backwards.
Trykk de to ledige pinnene på hver vinge inn i hullene øverst på baksiden av EV3-en. Vingene peker bakover.
Вставьте два свободных штифта каждого крыла в отверстия вверху задней стороны EV3. Крылья направлены назад.
Drücke die zwei freien Stifte jedes Flügels in die Löcher oben an der Rückseite des EV3. Die Flügel zeigen nach hinten.
""", MORE)
FOCUS[len(STEPS)] = brick
move(since(brick+1), z=-3.4)
stage(97, 97, FRONT_RIGHT, """
Turn the display to you. Push the EV3 between the two front uprights, up to the cross beam. Pull the free cable ends up on the way and pinch none of them.
Snu skjermen mot deg. Skyv EV3-en inn mellom de to fremre stolpene, helt til tverrbjelken. Trekk de ledige kabelendene opp underveis, og klem ingen av dem.
Поверните экран к себе. Вставьте EV3 между двумя передними стойками до поперечной балки. При этом вытяните свободные концы кабелей вверх и не зажмите их.
Drehe das Display zu dir. Schiebe den EV3 zwischen die zwei vorderen Pfosten bis an den Querträger. Ziehe dabei die freien Kabelenden nach oben und klemme keines ein.
""")
docked = since(brick)
move(docked, z=5.5)
arrow((2.6, -.4, 17.6), (2.6, -.4, 13.4))
near(110)
stage(97, 97, FRONT_RIGHT, """
Push a red stop pin from the outside through hole 4 of each upright into the EV3, counted from the top.
Skyv en rød stoppepinne fra utsiden gjennom hull 4 i hver stolpe inn i EV3-en, talt ovenfra.
Снаружи проденьте в EV3 через отверстие 4 каждой стойки, считая сверху, красный штифт с упором.
Schiebe von außen durch Loch 4 jedes Pfostens, von oben gezählt, einen roten Anschlagstift in den EV3.
""")
for s in sides:
    way(x=3.4*s)
    pin(5*s, -4, 11, outward(-s), 32054)
near(110)
stage(97, 97, FRONT_RIGHT, """
Plug the free ends in at the top: medium motor into A, left large motor into B, right large motor into C. Port D stays empty.
Koble til de ledige endene øverst: mellomstor motor i A, venstre store motor i B, høyre store motor i C. Port D er tom.
Подключите свободные концы сверху: средний мотор к A, левый большой мотор к B, правый большой мотор к C. Порт D остаётся пустым.
Stecke die freien Enden oben ein: mittlerer Motor in A, linker großer Motor in B, rechter großer Motor in C. Anschluss D bleibt leer.
""")
for x in (2.4, .8, -.8):
    arrow((x, -18, 9.3), (x, -15.2, 9.3))
near(110)
stage(97, 97, [-1, .8, 1], """
Tip the robot back a little. Plug the cable of the infrared sensor from below into port 4.
Vipp roboten litt bakover. Koble kabelen fra IR-sensoren nedenfra til port 4.
Немного наклоните робота назад. Снизу подключите кабель инфракрасного датчика к порту 4.
Kippe den Roboter etwas nach hinten. Stecke das Kabel des Infrarotsensors von unten in Anschluss 4.
""")
arrow((-1, 2.4, 3), (-1.6, 2.6, 7), (-2.4, 2.2, 9.3), (-2.4, -.8, 9.3))


# Pages 98-112. Arms with hands that rock when the ball pin on the 24-tooth gear goes round.
def arm(s, crank, first, eye, texts):
    y, z = -12+sqrt(.5)*cos(radians(crank)), 2+sqrt(.5)*sin(radians(crank))
    v, w = meet((-12, 9), 2, (y, z), sqrt(63), -1)
    tilt = degrees(atan2(9-w, -12-v))

    def hand(along, up):
        c, n = cos(radians(tilt)), sin(radians(tilt))
        return -12-c*up-n*along, 9-n*up+c*along
    texts = iter(texts)
    stage(first, first, eye, next(texts), BOX)
    start = len(STEPS)
    beam(13, 5*s, -12, 4)
    way(x=3.6*s)
    pin(5*s, -12, 0, outward(-s), 32054)
    way(x=-3.6*s)
    pin(5*s, -12, 10, outward(s), 6558)
    way(x=2.6*s)
    pin(5.5*s, -12, 8)
    stage(first+1, first+1, eye, next(texts), MORE)
    way(x=3*s)
    place(32271, BLACK, 6*s, -12, 7, 'Yx')
    way(x=5.6*s)
    pin(6.5*s, -12, 9, outward(s), 43093, pitch=tilt)
    way(x=.4*s)
    pin(5.5*s, -13.6, 14.2, 'x', 32062, pitch=53.130102)
    stage(first+2, first+2, eye, next(texts), MORE)
    way(x=-2.4*s)
    place(6536, RED, 5*s, -13.6, 14.2, pitch=143.130102)
    way(x=4.2*s)
    place(32348, BLACK, 7*s, -12, 9, 'zX', tilt)
    way(x=6.8*s)
    pin(7.5*s, *hand(2.4, 4.8), 'x', 32062, pitch=tilt+121)
    way(x=1.8*s)
    pin(6.5*s, *hand(.8, 3.6))
    stage(first+3, first+3, eye, next(texts), MORE)
    way(x=2.4*s)
    place(6536, RED, 8*s, *hand(2.4, 4.8), pitch=tilt+121)
    pin(7.5*s, *hand(0, 2), outward(-s), 6628)
    c, n = cos(radians(tilt-9)), sin(radians(tilt-9))
    v, w = hand(.8, 3.6)
    way(x=-2.4*s)
    place(42003, RED, 6*s, v-c, w-n, 'zy' if s > 0 else 'Zy', tilt-9)
    page = first+4
    if s > 0:
        way(x=2.4*s)
        for point in ((0, 3), (1.6, 4.2)):
            pin(7.5*s, *hand(*point))
        stage(page, page, eye, next(texts), MORE)
        way(x=7*s)
        place(95648, WHITE, 8*s, *hand(.8, 3.6), 'Xy', tilt+36.869898)
        page += 1
    stage(page, page+(s > 0), eye, next(texts))
    dock(x=4.6*s, start=start)
    near(110)
    page += 1+(s > 0)
    stage(page, page, eye, next(texts))
    way(x=3.4*s)
    place('3648b', DARK, 6*s, -12, 2, 'yz')
    way(x=5.6*s)
    pin(6.5*s, y, z, outward(-s), 6628)
    way(x=7.6*s)
    rod(32293, (7*s, y, z), (8*s, *hand(0, 2)), (-s, 0, 0))
    arrow((13.4*s, y, z), (12.9*s, y, z))
    near(110)


arm(1, 225, 98, BACK_LEFT, ["""
Build the left arm. Push a long blue pin into hole 1 of a 13L beam, it sticks out on both sides. Push a black pin into hole 3. Push a red stop pin into hole 11, head on the side of the black pin.
Bygg den venstre armen. Skyv en lang blå pinne inn i hull 1 i en 13L-bjelke, den stikker ut på begge sider. Skyv en svart pinne inn i hull 3. Skyv en rød stoppepinne inn i hull 11 med hodet på samme side som den svarte.
Соберите левую руку. Вставьте в отверстие 1 балки 13L длинный синий штифт, он выступает с двух сторон. В отверстие 3 вставьте чёрный штифт. В отверстие 11 вставьте красный штифт с упором, упор с той же стороны, что и чёрный штифт.
Baue den linken Arm. Stecke einen langen blauen Stift in Loch 1 eines 13L-Trägers, er steht auf beiden Seiten heraus. Stecke einen schwarzen Stift in Loch 3. Stecke einen roten Anschlagstift in Loch 11, Kopf auf der Seite des schwarzen Stifts.
""", """
Press the long bent beam onto the blue and the black pin, its short arm pointing forward and up. Push a blue pin into the hole between them, round end first. Push a red 2L axle into the cross hole at the tip, one stud out on the inner side.
Trykk den lange bøyde bjelken på den blå og den svarte pinnen med den korte armen skrått opp og forover. Skyv en blå pinne inn i hullet mellom dem med den runde enden først. Skyv en rød 2L-aksel inn i krysshullet ytterst, ett hull ut på innsiden.
Наденьте на синий и чёрный штифты длинную изогнутую балку коротким плечом вперёд и вверх. В отверстие между ними вставьте синий штифт круглым концом. В крестовое отверстие на конце вставьте красную ось 2L, с внутренней стороны она выступает на модуль.
Drücke den langen gebogenen Träger auf den blauen und den schwarzen Stift, kurzer Arm schräg nach vorn oben. Stecke in das Loch dazwischen einen blauen Stift mit dem runden Ende. Stecke in das Kreuzloch an der Spitze eine rote 2L-Achse, sie steht innen ein Loch weit heraus.
""", """
Press a short red block onto the red axle on the inner side. Press the short bent beam with its end cross hole onto the blue pin. Push a red 2L axle into its other cross hole from the outside. Push a black pin from the inner side into the second hole below it.
Trykk en kort rød kloss på den røde akselen på innsiden. Trykk den korte bøyde bjelken med krysshullet i enden på den blå pinnen. Skyv en rød 2L-aksel inn i det andre krysshullet fra utsiden. Skyv en svart pinne fra innsiden inn i det andre hullet under.
С внутренней стороны наденьте на красную ось короткий красный блок. Крайним крестовым отверстием наденьте на синий штифт короткую изогнутую балку. В её другое крестовое отверстие снаружи вставьте красную ось 2L. Во второе отверстие под ним вставьте изнутри чёрный штифт.
Drücke innen auf die rote Achse einen kurzen roten Block. Drücke den kurzen gebogenen Träger mit dem Kreuzloch am Ende auf den blauen Stift. Schiebe in sein anderes Kreuzloch von außen eine rote 2L-Achse. Stecke in das zweite Loch darunter von innen einen schwarzen Stift.
""", """
Press a short red block onto the red axle and a long red block onto the inner black pin. From the outside push a black ball pin into the second hole above the blue pin. Push black pins into the two holes for the sensor.
Trykk en kort rød kloss på den røde akselen og en lang rød kloss på den indre svarte pinnen. Skyv fra utsiden en svart kulepinne inn i det andre hullet over den blå pinnen. Skyv svarte pinner inn i de to hullene til sensoren.
Наденьте на красную ось короткий красный блок, а на внутренний чёрный штифт длинный красный блок. Снаружи вставьте чёрный шаровой штифт во второе отверстие над синим штифтом. Вставьте чёрные штифты в два отверстия для датчика.
Drücke auf die rote Achse einen kurzen roten Block und auf den inneren schwarzen Stift einen langen roten Block. Stecke von außen einen schwarzen Kugelstift in das zweite Loch über dem blauen Stift. Stecke schwarze Stifte in die zwei Löcher für den Sensor.
""", """
Press the touch sensor onto the two black pins, red button forward and up.
Trykk trykksensoren på de to svarte pinnene med den røde knappen forover og opp.
Наденьте датчик касания на два чёрных штифта красной кнопкой вперёд и вверх.
Drücke den Berührungssensor auf die zwei schwarzen Stifte, roter Knopf nach vorn oben.
""", """
Slide hole 9 of the arm onto the black side axle on the left. The red stop pin goes into the L beam, the long blue pin into the side of the EV3.
Skyv hull 9 i armen på den svarte sideakselen til venstre. Den røde stoppepinnen går inn i vinkelbjelken, den lange blå pinnen inn i siden på EV3-en.
Наденьте руку отверстием 9 на левую чёрную боковую ось. Красный штифт с упором входит в угловую балку, длинный синий в боковую сторону EV3.
Schiebe Loch 9 des Arms auf die linke schwarze Seitenachse. Der rote Anschlagstift geht in den Winkelträger, der lange blaue Stift in die Seite des EV3.
""", """
Push a black ball pin into a round hole of the grey 24-tooth gear and snap a long black link onto it. Slide the gear onto the side axle with the ball pin at the top rear. Snap the other end of the link onto the ball on the hand.
Skyv en svart kulepinne inn i et rundt hull i det grå tannhjulet med 24 tenner, og klikk en lang svart stang på den. Skyv tannhjulet på sideakselen med kulepinnen øverst bak. Klikk den andre enden av stangen på kulen på hånden.
Вставьте в круглое отверстие серой шестерни на 24 зуба чёрный шаровой штифт и защёлкните на нём длинную чёрную тягу. Наденьте шестерню на боковую ось так, чтобы шаровой штифт был вверху сзади. Другой конец тяги защёлкните на шарике кисти.
Stecke in ein rundes Loch des grauen Zahnrads mit 24 Zähnen einen schwarzen Kugelstift und raste eine lange schwarze Stange darauf. Schiebe das Zahnrad so auf die Seitenachse, dass der Kugelstift oben hinten steht. Raste das andere Ende der Stange auf die Kugel an der Hand.
"""])
lead(106, 106, BACK_LEFT, '35 cm', """
Plug the 35 cm cable into the touch sensor. Leave some slack for the hand and lead the cable down between the two large motors, then forward under the EV3 to port 1.
Koble 35 cm-kabelen til trykksensoren. La det være litt slakk til hånden, og før kabelen ned mellom de to store motorene og så forover under EV3-en til port 1.
Подключите кабель 35 см к датчику касания. Оставьте запас для движения кисти, проведите кабель вниз между двумя большими моторами и вперёд под EV3 к порту 1.
Stecke das 35-cm-Kabel in den Berührungssensor. Lass etwas Spiel für die Hand und führe das Kabel zwischen den zwei großen Motoren nach unten, dann nach vorn unter den EV3 zu Anschluss 1.
""", (8, -17.6, 6.6), (8, -16, 1), (4, -14.8, -6), (.8, -13.5, -6.5), (.4, -7, -6), (.4, -1, -3))

arm(-1, 135, 107, FRONT_RIGHT, ["""
Build the right arm as a mirror image. Push a long blue pin into hole 1 of a 13L beam, a black pin into hole 3 and a red stop pin into hole 11. The head of the red pin is on the same side as the black pin.
Bygg den høyre armen som et speilbilde. Skyv en lang blå pinne inn i hull 1 i en 13L-bjelke, en svart pinne i hull 3 og en rød stoppepinne i hull 11. Hodet på den røde pinnen er på samme side som den svarte pinnen.
Соберите правую руку зеркально. Вставьте в отверстие 1 балки 13L длинный синий штифт, в отверстие 3 чёрный, в отверстие 11 красный с упором. Упор красного штифта с той же стороны, что и чёрный штифт.
Baue den rechten Arm als Spiegelbild. Stecke einen langen blauen Stift in Loch 1 eines 13L-Trägers, einen schwarzen Stift in Loch 3 und einen roten Anschlagstift in Loch 11. Der Kopf des roten Stifts ist auf derselben Seite wie der schwarze Stift.
""", """
Press the long bent beam onto the blue and the black pin, its short arm pointing forward and up. Push a blue pin into the hole between them, round end first, and a red 2L axle into the cross hole at the tip.
Trykk den lange bøyde bjelken på den blå og den svarte pinnen med den korte armen skrått opp og forover. Skyv en blå pinne inn i hullet mellom dem med den runde enden først, og en rød 2L-aksel i krysshullet ytterst.
Наденьте на синий и чёрный штифты длинную изогнутую балку коротким плечом вперёд и вверх. В отверстие между ними вставьте синий штифт круглым концом, а в крестовое отверстие на конце красную ось 2L.
Drücke den langen gebogenen Träger auf den blauen und den schwarzen Stift, kurzer Arm schräg nach vorn oben. Stecke in das Loch dazwischen einen blauen Stift mit dem runden Ende und in das Kreuzloch an der Spitze eine rote 2L-Achse.
""", """
Press a short red block onto the red axle on the inner side. Press the short bent beam with its end cross hole onto the blue pin. Push a red 2L axle into its other cross hole and a black pin from the inner side into the second hole below it.
Trykk en kort rød kloss på den røde akselen på innsiden. Trykk den korte bøyde bjelken med krysshullet i enden på den blå pinnen. Skyv en rød 2L-aksel inn i det andre krysshullet og en svart pinne fra innsiden i det andre hullet under.
С внутренней стороны наденьте на красную ось короткий красный блок. Крайним крестовым отверстием наденьте на синий штифт короткую изогнутую балку. В её другое крестовое отверстие вставьте красную ось 2L, а во второе отверстие под ним изнутри чёрный штифт.
Drücke innen auf die rote Achse einen kurzen roten Block. Drücke den kurzen gebogenen Träger mit dem Kreuzloch am Ende auf den blauen Stift. Schiebe in sein anderes Kreuzloch eine rote 2L-Achse und in das zweite Loch darunter von innen einen schwarzen Stift.
""", """
Press a short red block onto the red axle and a long red block onto the inner black pin. From the outside push a black ball pin into the second hole above the blue pin. There is no sensor on this hand.
Trykk en kort rød kloss på den røde akselen og en lang rød kloss på den indre svarte pinnen. Skyv fra utsiden en svart kulepinne inn i det andre hullet over den blå pinnen. Denne hånden har ingen sensor.
Наденьте на красную ось короткий красный блок, а на внутренний чёрный штифт длинный красный блок. Снаружи вставьте чёрный шаровой штифт во второе отверстие над синим штифтом. На этой кисти нет датчика.
Drücke auf die rote Achse einen kurzen roten Block und auf den inneren schwarzen Stift einen langen roten Block. Stecke von außen einen schwarzen Kugelstift in das zweite Loch über dem blauen Stift. An dieser Hand ist kein Sensor.
""", """
Slide hole 9 of the arm onto the right side axle. The red stop pin goes into the L beam, the long blue pin into the side of the EV3.
Skyv hull 9 i armen på den høyre sideakselen. Den røde stoppepinnen går inn i vinkelbjelken, den lange blå pinnen inn i siden på EV3-en.
Наденьте руку отверстием 9 на правую боковую ось. Красный штифт с упором входит в угловую балку, длинный синий в боковую сторону EV3.
Schiebe Loch 9 des Arms auf die rechte Seitenachse. Der rote Anschlagstift geht in den Winkelträger, der lange blaue Stift in die Seite des EV3.
""", """
Fit the second gear with ball pin and long link in the same way, but with the ball pin at the top front. So the hands move in turn. Turn both gears once all the way round by hand, nothing may rub or jam.
Sett på det andre tannhjulet med kulepinne og lang stang på samme måte, men med kulepinnen øverst foran. Da beveger hendene seg etter tur. Drei begge tannhjulene en hel runde for hånd, ingenting skal gni eller henge.
Так же установите вторую шестерню с шаровым штифтом и длинной тягой, но шаровой штифт вверху спереди. Тогда кисти движутся по очереди. Поверните обе шестерни рукой на полный оборот, ничто не должно тереть или заедать.
Setze das zweite Zahnrad mit Kugelstift und langer Stange ebenso ein, aber mit dem Kugelstift oben vorn. So bewegen sich die Hände abwechselnd. Drehe beide Zahnräder von Hand einmal ganz herum, nichts darf reiben oder klemmen.
"""])

# Pages 113-117. The rear yoke holds the two large motors together at the top.
stage(113, 113, FRONT_RIGHT, """
Build the rear yoke. Push four black pins from below into holes 1, 3, 7 and 9 of a 9L beam.
Bygg bakstykket. Skyv fire svarte pinner nedenfra inn i hull 1, 3, 7 og 9 i en 9L-bjelke.
Соберите заднюю перемычку. Снизу вставьте в отверстия 1, 3, 7 и 9 балки 9L четыре чёрных штифта.
Baue das hintere Joch. Stecke von unten vier schwarze Stifte in Loch 1, 3, 7 und 9 eines 9L-Trägers.
""", BOX)
beam(9, 0, -11, -5, 'x', 'y')
way(y=2.6)
for x in (4, 2, -2, -4):
    pin(x, -10.5, -5, 'y')
stage(114, 114, FRONT_RIGHT, """
Press two grey blocks with four pins on top, into holes 2 and 4 and into holes 6 and 8.
Trykk to grå klosser med fire pinner på toppen, i hull 2 og 4 og i hull 6 og 8.
Сверху вставьте два серых блока с четырьмя штифтами в отверстия 2 и 4 и в отверстия 6 и 8.
Drücke oben zwei graue Blöcke mit vier Stiften ein, in Loch 2 und 4 und in Loch 6 und 8.
""", MORE)
way(y=-2.6)
for s in sides:
    place(48989, GREY, 2*s, -12, -5, 'zx')
stage(115, 115, BACK_LEFT, """
Turn the yoke around. Press a 3×5 L beam onto each grey block, the long arm along the block. The short arms are at the outer ends and point forward. Push black pins from below into both end holes of each short arm.
Snu bakstykket. Trykk en 3×5-vinkelbjelke på hver grå kloss med den lange armen langs klossen. De korte armene er ytterst og peker forover. Skyv svarte pinner nedenfra inn i begge endehullene i hver korte arm.
Поверните перемычку. На каждый серый блок наденьте угловую балку 3×5 длинным плечом вдоль блока. Короткие плечи находятся снаружи и смотрят вперёд. Снизу вставьте чёрные штифты в оба крайних отверстия каждого короткого плеча.
Drehe das Joch um. Drücke auf jeden grauen Block einen 3×5-Winkelträger, langer Arm entlang des Blocks. Die kurzen Arme sind außen und zeigen nach vorn. Stecke von unten schwarze Stifte in beide Endlöcher jedes kurzen Arms.
""", MORE)
for s in sides:
    way(y=-4)
    place(32526, BLACK, s, -13, -5, 'zY' if s > 0 else 'zy')
    way(y=0)
    for z in (-5, -3):
        pin(5*s, -12.5, z, 'y')
stage(116, 116, [.6, -.6, -1], """
Press a white panel from below onto the two pins at each end. The tips point down, the smooth sides face outwards.
Trykk et hvitt panel nedenfra på de to pinnene i hver ende. Spissene peker ned, og de glatte sidene vender utover.
Снизу на два штифта с каждого конца наденьте белую панель. Острия смотрят вниз, гладкие стороны наружу.
Drücke an jedem Ende eine weiße Verkleidung von unten auf die zwei Stifte. Die Spitzen zeigen nach unten, die glatten Seiten nach außen.
""", MORE)
way(y=3.6)
for s in sides:
    place(64391 if s > 0 else 64683, WHITE, 6*s, -12, -3, 'Xz')
stage(117, 117, BACK_LEFT, """
Press the yoke from above onto the backs of the two large motors. The four black pins go into the holes behind the cable sockets. The cables to the head and the hand run up in front of the yoke.
Trykk bakstykket ovenfra på bakkanten av de to store motorene. De fire svarte pinnene går inn i hullene bak kabelkontaktene. Kablene til hodet og hånden går opp foran bakstykket.
Наденьте перемычку сверху на заднюю часть двух больших моторов. Четыре чёрных штифта входят в отверстия позади гнёзд кабелей. Кабели к голове и кисти идут вверх перед перемычкой.
Drücke das Joch von oben hinten auf die zwei großen Motoren. Die vier schwarzen Stifte gehen in die Löcher hinter den Kabelbuchsen. Die Kabel zu Kopf und Hand laufen vor dem Joch nach oben.
""")
dock(y=-3.4)
near(110)

# Pages 118-120. The colour sensor looks at the floor between the tracks.
stage(118, 118, BACK_LEFT, """
Stand the colour sensor with its lens down and its tab to the rear. Push grey 3L axles through the upper and the lower hole of the tab. Press a red double block onto the axles on each side.
Still fargesensoren med linsen ned og festet bakover. Skyv grå 3L-aksler gjennom det øvre og det nedre hullet i festet. Trykk en rød dobbeltkloss på akslene på hver side.
Поставьте датчик цвета линзой вниз и ушком назад. Проденьте серые оси 3L через верхнее и нижнее отверстия ушка. С каждой стороны наденьте на оси красный двойной блок.
Stelle den Farbsensor mit der Linse nach unten und der Lasche nach hinten. Schiebe graue 3L-Achsen durch das obere und das untere Loch der Lasche. Drücke auf jeder Seite einen roten Doppelblock auf die Achsen.
""", BOX)
place(95650, WHITE, 0, -3, -3, 'XZ')
for y in (-4, -2):
    way(x=3.8)
    pin(0, y, -3, 'x', 4519)
for s in sides:
    way(x=6.6 if s > 0 else -2.8)
    place(32184, RED, s, -3, -3)
stage(118, 118, BACK_LEFT, """
Push a black pin from behind into the middle hole of each red double block. Press a 9L beam onto the pins with holes 4 and 6. Plug the last 25 cm cable into the top of the sensor.
Skyv en svart pinne bakfra inn i midthullet i hver røde dobbeltkloss. Trykk hull 4 og 6 i en 9L-bjelke på pinnene. Koble den siste 25 cm-kabelen til toppen av sensoren.
Сзади вставьте в среднее отверстие каждого красного двойного блока чёрный штифт. Наденьте на штифты балку 9L отверстиями 4 и 6. Сверху подключите к датчику последний кабель 25 см.
Stecke von hinten in das mittlere Loch jedes roten Doppelblocks einen schwarzen Stift. Drücke einen 9L-Träger mit Loch 4 und 6 auf die Stifte. Stecke das letzte 25-cm-Kabel oben in den Sensor.
""", MORE)
CABLES[len(STEPS)] = {'25 cm': 1}
way(z=-2.6)
for s in sides:
    pin(s, -3, -3.5, 'z')
way(z=-5.2)
beam(9, 0, -3, -4, 'x', 'z')
arrow((3.6, -7.6, -1.6), (1.6, -7.8, -1.6), (.1, -6.6, -1.6), (0, -4.7, -1.6))
stage(118, 118, [.3, -.9, -1], """
Press the 9L beam onto the four black pins at the back of the red double blocks of the large motors. The sensor hangs between the motors, its lens just above the floor.
Trykk 9L-bjelken på de fire svarte pinnene bak på de røde dobbeltklossene på de store motorene. Sensoren henger mellom motorene med linsen like over gulvet.
Наденьте балку 9L на четыре чёрных штифта сзади на красных двойных блоках больших моторов. Датчик висит между моторами линзой у самого пола.
Drücke den 9L-Träger auf die vier schwarzen Stifte hinten an den roten Doppelblöcken der großen Motoren. Der Sensor hängt zwischen den Motoren, die Linse knapp über dem Boden.
""")
dock(z=-6)
near(110)
stage(119, 120, [1, .7, 1], """
Turn the front to you and tip the model back a little. Lead the cable of the colour sensor forward past the leg of the left motor and plug it from below into port 3. Port 2 stays empty. No cable may touch the tracks, gears or floor.
Snu fremsiden mot deg og vipp modellen litt bakover. Før kabelen fra fargesensoren forover forbi beinet på den venstre motoren, og koble den nedenfra til port 3. Port 2 er tom. Ingen kabel skal berøre beltene, tannhjulene eller gulvet.
Поверните модель передом к себе и слегка наклоните её назад. Проведите кабель датчика цвета вперёд мимо нижней части левого мотора и снизу подключите его к порту 3. Порт 2 остаётся пустым. Кабели не должны касаться гусениц, шестерён и пола.
Drehe die Vorderseite zu dir und kippe das Modell ein wenig nach hinten. Führe das Kabel des Farbsensors am Bein des linken Motors vorbei nach vorn und stecke es von unten in Anschluss 3. Anschluss 2 bleibt leer. Kein Kabel darf Ketten, Zahnräder oder Boden berühren.
""")
arrow((1.8, 1.8, 2), (1, 2.4, 6), (-.8, 2.2, 9.3), (-.8, -.8, 9.3))

# Pages 121-124. The handset stands beside the robot, tipped by 30 degrees, so that both can be seen.
HX = 24
TILT = 1, 2, -30, (HX, 23.4, 9.7)
TURN = [TILT]
stage(121, 121, FRONT_RIGHT, """
Build the holder for the remote control apart from the robot. Press a grey double pin into the two rear holes on each side of the remote.
Bygg holderen til fjernkontrollen for seg selv. Trykk en grå dobbeltpinne inn i de to bakerste hullene på hver side av fjernkontrollen.
Соберите держатель пульта отдельно от робота. С каждой стороны вставьте в два задних отверстия пульта серый двойной штифт.
Baue den Halter für die Fernbedienung getrennt vom Roboter. Drücke auf jeder Seite einen grauen Doppelstift in die zwei hinteren Löcher der Fernbedienung.
""", BOX)
remote = len(STEPS)
place(72156, WHITE, HX, 0, 0)
for s in sides:
    way(x=2.8*s)
    place(32138, GREY, HX+3*s, 0, 1.5, 'xz')


def holder(s, text):
    stage(122, 122, FRONT_RIGHT, text, BOX)
    place(32271, BLACK, HX+3*s, 0, 0, 'YX')
    way(x=-2.8*s)
    for y, z in ((0, -1), (0, -2), (0, -6), (-.8, -6.6)):
        pin(HX+2.5*s, y, z)
    way(x=-5.6*s)
    place(42003, RED, HX+2*s, -.8, -6.6, 'zy', 36.869898)
    way(-5.6*s, 1.6, -2.1)
    pin(HX+2*s, -1.3, -7.6, 'z', 43093, pitch=36.869898)


holder(1, """
Push four black pins into the long bent beam, two into holes 2 and 3 of the long arm and two at the bend. Press a long red block onto the pins at the bend. Push a blue pin into its cross hole, cross end first.
Skyv fire svarte pinner inn i den lange bøyde bjelken, to i hull 2 og 3 i den lange armen og to ved bøyen. Trykk en lang rød kloss på pinnene ved bøyen. Skyv en blå pinne inn i krysshullet med kryssenden først.
Вставьте в длинную изогнутую балку четыре чёрных штифта: два в отверстия 2 и 3 длинного плеча и два у изгиба. На штифты у изгиба наденьте длинный красный блок. В его крестовое отверстие вставьте синий штифт крестовым концом.
Stecke vier schwarze Stifte in den langen gebogenen Träger, zwei in Loch 2 und 3 des langen Arms und zwei an der Biegung. Drücke auf die Stifte an der Biegung einen langen roten Block. Stecke einen blauen Stift mit dem Kreuzende in sein Kreuzloch.
""")
holder(-1, """
Build the second bent beam as a mirror image.
Bygg den andre bøyde bjelken som et speilbilde.
Соберите вторую изогнутую балку зеркально.
Baue den zweiten gebogenen Träger als Spiegelbild.
""")
stage(122, 122, FRONT_RIGHT, """
Press a bent beam onto each side of the remote with the two free black pins. The red blocks are at the front, on the inner side.
Trykk en bøyd bjelke på hver side av fjernkontrollen med de to ledige svarte pinnene. De røde klossene er foran, på innsiden.
С каждой стороны прикрепите к пульту изогнутую балку двумя свободными чёрными штифтами. Красные блоки находятся спереди с внутренней стороны.
Drücke auf jede Seite der Fernbedienung einen gebogenen Träger mit den zwei freien schwarzen Stiften. Die roten Blöcke sind vorn auf der Innenseite.
""", MORE)
FOCUS[len(STEPS)] = remote
move(range(count()-6, count()+1), x=-3.2)
move(range(count()-13, count()-6), x=3.2)


def leg(s, texts):
    stage(123, 123, FRONT_RIGHT, texts[0], BOX)
    place(32009, BLACK, HX+4*s, 0, -1, 'yx')
    way(x=4.2*s)
    pin(HX+4*s, 4, -1, outward(s), 6587)
    place(42610, GREY, HX+5*s, 4, -1, 'yz')
    way(x=-3.2*s)
    place('6575a', BLACK, HX+3.25*s, 4, -1, 'Yz')
    stage(123, 123, FRONT_RIGHT, texts[1], MORE)
    way(x=-2.6*s)
    pin(HX+3*s, 4, 0, outward(s), 2736)
    pin(HX+3.5*s, 0, 7, outward(s), 2736)
    way(x=-5*s)
    # The balls are 8.08 studs apart, as in the booklet. The parts flex by the missing 0.6 mm.
    rod(32293, (HX+3*s, 0, 7), (HX+2.5*s, 4, 0), (s, 0, 0), .1)


leg(1, ["""
Build the left leg. Slide a small grey wheel onto a dark tan 3L axle, up to the stop. Push the axle from the outside through the cross hole in the short arm of a double-bent beam. Press a black cam onto its end.
Bygg det venstre beinet. Skyv et lite grått hjul på en mørkebeige 3L-aksel, helt inn til stoppen. Skyv akselen fra utsiden gjennom krysshullet i den korte armen på en dobbeltbøyd bjelke. Trykk en svart kam på enden.
Соберите левую ножку. Наденьте на тёмно-бежевую ось 3L до упора малое серое колесо. Снаружи проденьте ось через крестовое отверстие короткого плеча дважды изогнутой балки. Наденьте на её конец чёрный кулачок.
Baue das linke Bein. Schiebe ein kleines graues Rad auf eine dunkelbeige 3L-Achse bis zum Anschlag. Schiebe die Achse von außen durch das Kreuzloch im kurzen Arm eines doppelt gebogenen Trägers. Drücke eine schwarze Nockenscheibe auf ihr Ende.
""", """
Push a grey ball with axle into the hole of the cam and another into the cross hole at the end of the long arm. Snap a long black link onto both balls.
Skyv en grå kule med aksel inn i hullet i kammen og en til i krysshullet i enden av den lange armen. Klikk en lang svart stang på begge kulene.
Вставьте серый шарик с осью в отверстие кулачка, другой в крестовое отверстие на конце длинного плеча. Защёлкните на обоих шариках длинную чёрную тягу.
Stecke eine graue Kugel mit Achse in das Loch der Nockenscheibe und eine weitere in das Kreuzloch am Ende des langen Arms. Raste eine lange schwarze Stange auf beide Kugeln.
"""])
leg(-1, ["""
Build the right leg as a mirror image. Wheel and stop are on the outer side, the cam on the inner side.
Bygg det høyre beinet som et speilbilde. Hjul og stopp er på utsiden, kammen på innsiden.
Соберите правую ножку зеркально. Колесо и упор находятся снаружи, кулачок внутри.
Baue das rechte Bein als Spiegelbild. Rad und Anschlag sind außen, die Nockenscheibe innen.
""", """
Add the two grey balls and the second long link.
Sett på de to grå kulene og den andre lange stangen.
Установите два серых шарика и вторую длинную тягу.
Setze die zwei grauen Kugeln und die zweite lange Stange ein.
"""])
stage(123, 123, FRONT_RIGHT, """
Press a leg onto the outer pins of each grey double pin. The wheels are outside and stand on the table, the ends of the long arms too.
Trykk et bein på de ytre pinnene på hver grå dobbeltpinne. Hjulene er på utsiden og står på bordet, det gjør endene av de lange armene også.
Наденьте по ножке на наружные концы каждого серого двойного штифта. Колёса находятся снаружи и стоят на столе, как и концы длинных плеч.
Drücke auf die äußeren Stifte jedes grauen Doppelstifts ein Bein. Die Räder sind außen und stehen auf dem Tisch, die Enden der langen Arme auch.
""", MORE)
FOCUS[len(STEPS)] = remote
move(range(count()-6, count()+1), x=-3.2)
move(range(count()-13, count()-6), x=3.2)

TURN = [(1, 2, 36.869898, (HX, -1, -8)), TILT]
stage(124, 124, FRONT_RIGHT, """
Push a grey 3L axle through the cross hole of the red block with two round holes. Press a red angled connector onto each end, its free end pointing out and up.
Skyv en grå 3L-aksel gjennom krysshullet i den røde klossen med to runde hull. Trykk en rød vinkelkobling på hver ende med den ledige enden ut og opp.
Проденьте серую ось 3L через крестовое отверстие красного блока с двумя круглыми отверстиями. На каждый конец наденьте красный угловой соединитель свободным концом наружу и вверх.
Schiebe eine graue 3L-Achse durch das Kreuzloch des roten Blocks mit zwei runden Löchern. Drücke auf jedes Ende einen roten Winkelverbinder, freies Ende nach außen oben.
""", BOX)
horns = len(STEPS)
place(32291, RED, HX, -1, -8, 'XZ')
way(x=-3.6)
pin(HX, -1, -8, 'x', 4519)
for s in sides:
    way(x=2.8*s if s > 0 else -6.6)
    place(32192, RED, HX+2*s, -1, -8, 'Zy' if s > 0 else 'zy')
stage(124, 124, FRONT_RIGHT, """
Push two blue pins into the round holes, round end first, and press a red tooth onto each. The teeth point outwards. Push a red blade into the free end of each connector.
Skyv to blå pinner inn i de runde hullene med den runde enden først, og trykk en rød tann på hver. Tennene peker utover. Skyv et rødt blad inn i den ledige enden på hver kobling.
Вставьте в круглые отверстия два синих штифта круглым концом и наденьте на каждый красный зуб. Зубья смотрят наружу. В свободный конец каждого соединителя вставьте красное лезвие.
Stecke zwei blaue Stifte mit dem runden Ende in die runden Löcher und drücke auf jeden einen roten Zahn. Die Zähne zeigen nach außen. Stecke in das freie Ende jedes Verbinders eine rote Klinge.
""", MORE)
for s in sides:
    way(y=-2.6)
    pin(HX+.5*s, -1.5, -9, 'Y', 43093, yaw=-135*s)
    way(y=-5.2)
    place(41669, RED, HX+.5*s, -2, -9, yaw=-135*s)
    way(1.8*s, -1.8)
    place(98568, RED, HX+(2+.45*sqrt(.5))*s, -1-.45*sqrt(.5), -8, 'xZ', roll=45*s)
stage(124, 124, FRONT_RIGHT, """
Press the round holes of the two angled connectors onto the two blue pins at the front of the holder. The blades form a V above the remote.
Trykk de runde hullene i de to vinkelkoblingene på de to blå pinnene foran på holderen. Bladene danner en V over fjernkontrollen.
Наденьте два угловых соединителя круглыми отверстиями на два синих штифта спереди держателя. Лезвия образуют букву V над пультом.
Drücke die runden Löcher der zwei Winkelverbinder auf die zwei blauen Stifte vorn am Halter. Die Klingen bilden ein V über der Fernbedienung.
""", MORE)
FOCUS[len(STEPS)] = remote
move(since(horns), z=-3.4)
