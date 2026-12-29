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
Point the motor socket down. Fit the top pins round end first and add the red block. Push the lower pin in cross end first.
Vend motorkontakten ned. Sett inn de øvre pinnene med rund ende først og fest den røde klossen. Sett inn den nedre pinnen med kryssenden først.
Поверните мотор гнездом вниз. Вставьте верхние штифты круглым концом и наденьте красный блок. Нижний штифт вставьте крестовым концом.
Drehe die Motorbuchse nach unten. Setze die oberen Stifte mit dem runden Ende zuerst ein und stecke den roten Block darauf. Schiebe den unteren Stift mit dem Kreuzende zuerst ein.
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
Build the left motor as seen from the display. Slide the tan axle through the upper hole of the lower tab, smooth section inside. Fit the block on the inner end.
Bygg venstre motor sett mot skjermen. Skyv den lysebrune akselen gjennom øvre hull i nedre feste, med den glatte delen i hullet. Sett klossen på innsiden.
Соберите левый мотор со стороны экрана. Проденьте бежевую ось через верхнее отверстие нижнего ушка гладкой частью в отверстие. Наденьте блок изнутри.
Baue den linken Motor vom Display aus gesehen. Schiebe die beige Achse durch das obere Loch der unteren Lasche, glatter Teil im Loch. Stecke den Block innen auf.
""", """
Slide the second red double block onto the other end of the axle. Push a black pin into the middle hole of each block from behind. The tan axle sticks out one stud on the outer side.
Skyv den andre røde dobbeltklossen på den andre enden av akselen. Skyv en svart pinne inn i midthullet i hver kloss bakfra. Den lysebrune akselen stikker ett hull ut på utsiden.
Наденьте второй красный двойной блок на другой конец оси. Сзади вставьте в среднее отверстие каждого блока чёрный штифт. С наружной стороны бежевая ось выступает на один модуль.
Schiebe den zweiten roten Doppelblock auf das andere Ende der Achse. Stecke von hinten in das mittlere Loch jedes Blocks einen schwarzen Stift. Die beige Achse steht außen ein Loch weit heraus.
""", """
Turn the motor and fit the blue pin cross end first into the red block. Secure the block with the red pin from inside. Fit the lower blue pin cross end first.
Snu motoren og sett den blå pinnen i den røde klossen med kryssenden først. Fest klossen med den røde pinnen innenfra. Sett den nedre blå pinnen inn med kryssenden først.
Поверните мотор и вставьте синий штифт в красный блок крестовым концом. Закрепите блок красным штифтом изнутри. Нижний синий штифт вставьте крестовым концом.
Drehe den Motor und stecke den blauen Stift mit dem Kreuzende zuerst in den roten Block. Befestige den Block von innen mit dem roten Stift. Schiebe den unteren blauen Stift mit dem Kreuzende zuerst ein.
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
Turn the motor and fit the blue pin cross end first into the red block. Secure the block with the red pin from inside. Fit the lower blue pin cross end first.
Snu motoren og sett den blå pinnen i den røde klossen med kryssenden først. Fest klossen med den røde pinnen innenfra. Sett den nedre blå pinnen inn med kryssenden først.
Поверните мотор и вставьте синий штифт в красный блок крестовым концом. Закрепите блок красным штифтом изнутри. Нижний синий штифт вставьте крестовым концом.
Drehe den Motor und stecke den blauen Stift mit dem Kreuzende zuerst in den roten Block. Befestige den Block von innen mit dem roten Stift. Schiebe den unteren blauen Stift mit dem Kreuzende zuerst ein.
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
From outside, slide the 8L axle into hole 2 and the 6L into hole 11. Fit the 4L in the second hole from the top. Push both stops up to the beams.
Skyv 8L-akselen utenfra inn i hull 2 og 6L-akselen i hull 11. Sett 4L-akselen i andre hull ovenfra. Skyv begge stoppene inntil bjelkene.
Снаружи вставьте ось 8L в отверстие 2, а ось 6L в отверстие 11. Вставьте ось 4L во второе отверстие сверху. Прижмите оба упора к балкам.
Schiebe die 8L-Achse von außen in Loch 2 und die 6L-Achse in Loch 11. Stecke die 4L-Achse ins zweite Loch von oben. Schiebe beide Anschläge bis an die Träger.
""")
    way(x=8.7*s)
    pin(6.5*s, 0, 0, outer, 55013)
    way(x=6.7*s)
    pin(7.5*s, 0, 9, outer, 3706)
    way(x=4.7*s)
    pin(6.5*s, -6, 3, outer, 87083)

    step(20, inside, """
Turn the frame and stretch the ring over the grey wheel. Slide the black rims on below and the grey wheel above. Push the grey pin in from outside at the top.
Snu rammen og trekk ringen over det grå hjulet. Skyv på de svarte felgene nederst og det grå hjulet øverst. Sett inn den grå pinnen utenfra i øverste hull.
Переверните раму и натяните кольцо на серое колесо. Наденьте чёрные обода внизу, серое колесо вверху. Вставьте серый штифт снаружи в верхнее отверстие.
Drehe den Rahmen und ziehe den Ring über das graue Rad. Schiebe unten die schwarzen Felgen auf und oben das graue Rad. Stecke den grauen Stift oben von außen ein.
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
Push the blue pin into the short arm, cross end first. Fit the black pins beside it and in hole 2 of the long arm. Attach the beam at the front, long arm up.
Sett den blå pinnen i den korte armen med kryssenden først. Sett svarte pinner ved siden av og i hull 2 i den lange armen. Fest bjelken foran med den lange armen opp.
Вставьте синий штифт в короткое плечо крестовым концом. Чёрные штифты вставьте рядом с ним и в отверстие 2 длинного плеча. Закрепите балку спереди длинным плечом вверх.
Schiebe den blauen Stift mit dem Kreuzende zuerst in den kurzen Arm. Stecke schwarze Stifte daneben und in Loch 2 des langen Arms. Befestige den Träger vorn, langer Arm nach oben.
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
    way(x=5*s)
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
Build the left track, counting holes from the rear. Fit black pins in holes 1, 3, 5 and 10. Fit the blue pin in hole 7, short end first.
Bygg venstre belte og tell hullene bakfra. Sett svarte pinner i hull 1, 3, 5 og 10. Sett den blå i hull 7 med kort ende først.
Соберите левую гусеницу, считая отверстия сзади. Вставьте чёрные штифты в отверстия 1, 3, 5 и 10. В отверстие 7 вставьте синий штифт коротким концом.
Baue die linke Kette und zähle von hinten. Stecke schwarze Stifte in Loch 1, 3, 5 und 10. Stecke den blauen mit dem kurzen Ende zuerst in Loch 7.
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
Build the right track on the table as a mirror image, counting from the rear. Fit black pins in holes 1, 3, 5 and 10. Fit the blue pin in hole 7, short end first.
Bygg høyre belte speilvendt på bordet og tell bakfra. Sett svarte pinner i hull 1, 3, 5 og 10. Sett den blå i hull 7 med kort ende først.
На столе соберите правую гусеницу зеркально, считая сзади. Вставьте чёрные штифты в отверстия 1, 3, 5 и 10. В отверстие 7 вставьте синий штифт коротким концом.
Baue die rechte Kette spiegelverkehrt auf dem Tisch und zähle von hinten. Stecke schwarze Stifte in Loch 1, 3, 5 und 10. Stecke den blauen mit dem kurzen Ende zuerst in Loch 7.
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
On the table, fit the grey connectors over the ends of the 15L beam. Fix each with two red axles. Start the red pins from outside, only halfway.
Legg 15L-bjelken på bordet og sett grå koblinger på endene. Fest hver med to røde aksler. Sett de røde pinnene halvveis inn utenfra.
На столе наденьте серые соединители на концы балки 15L. Закрепите каждый двумя красными осями. Снаружи вставьте красные штифты до середины.
Stecke auf dem Tisch die grauen Verbinder auf die Enden des 15L-Trägers. Befestige jeden mit zwei roten Achsen. Schiebe die roten Stifte von außen nur halb hinein.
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
stage(48, 48, [1, -.32, 1], """
Slide the beam sideways through the space inside the left track, grey connectors down. Centre it between the tracks. Lower it onto the two inner red beams.
Skyv bjelken sidelengs gjennom åpningen i venstre belte, med de grå koblingene ned. Sentrer den mellom beltene. Senk den ned på de to indre røde bjelkene.
Продвиньте балку сбоку через проём в левой гусенице серыми соединителями вниз. Выровняйте её по центру между гусеницами. Опустите на две внутренние красные балки.
Schiebe den Träger von der Seite durch die Öffnung in der linken Kette, graue Verbinder nach unten. Richte ihn mittig zwischen den Ketten aus. Lege ihn auf die beiden inneren roten Träger.
""")
dock(x=23, y=-2.1)
arrow((13, -2.1, 6), (7.5, -2.1, 6))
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
Stand the grey frame on the table on its long side. Push four black pins in from behind along the top. Skip the middle hole.
Sett den grå rammen på langsiden på bordet. Skyv fire svarte pinner inn bakfra øverst. Hopp over midthullet.
Поставьте серую рамку длинной стороной на стол. Вставьте четыре чёрных штифта сзади в верхний ряд. Пропустите среднее отверстие.
Stelle den grauen Rahmen auf der langen Seite auf den Tisch. Stecke oben vier schwarze Stifte von hinten ein. Lass das mittlere Loch frei.
""", BOX)
place(64179, GREY, 0, -13, -1, 'yz')
way(z=-2.6)
for x in (3, 1, -1, -3):
    pin(x, -15, -1.5, 'z')
stage(51, 51, FRONT_RIGHT, """
Lay the frame flat on the table and start two blue pins short end first in the lower holes. Push the long ends up into the top edge until the collars touch it. Fit two black pins from below.
Legg rammen flatt på bordet og sett kortendene av to blå pinner i de nedre hullene. Skyv langendene opp i den øvre kanten til kragene stopper. Sett to svarte pinner inn nedenfra.
Положите рамку плашмя на стол и вставьте короткие концы двух синих штифтов в нижние отверстия. Поднимите штифты и введите длинные концы в верхнюю перекладину до ободков. Снизу вставьте два чёрных штифта.
Lege den Rahmen flach auf den Tisch und setze zwei blaue Stifte mit dem kurzen Ende in die unteren Löcher. Schiebe die langen Enden bis zum Kragen nach oben in den oberen Steg. Stecke von unten zwei schwarze Stifte ein.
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
Hold the 20-tooth gear between the yellow half bushes. Slide the 6L axle through the middle hole from the left and through all three parts. Leave three holes free outside.
Hold tannhjulet med 20 tenner mellom de gule halvbøssingene. Skyv 6L-akselen fra venstre gjennom midthullet og alle tre delene. La tre hull være frie på utsiden.
Держите шестерню на 20 зубьев между жёлтыми полувтулками. Слева проденьте ось 6L через среднее отверстие и все три детали. Снаружи оставьте три деления оси.
Halte das Zahnrad mit 20 Zähnen zwischen den gelben Halbbuchsen. Schiebe die 6L-Achse von links durch das mittlere Loch und alle drei Teile. Lass außen drei Löcher frei.
""")
shaft(61, -1, """
Do the same on the right side. Both shafts must turn easily and stay apart in the middle.
Gjør det samme på høyre side. Begge akslene skal gå lett rundt og ha avstand i midten.
Сделайте то же с правой стороны. Обе оси должны легко вращаться и не касаться друг друга в середине.
Mache dasselbe auf der rechten Seite. Beide Achsen müssen sich leicht drehen und in der Mitte Abstand haben.
""")
stage(62, 62, GEARS, """
Hold the tan gear teeth down, half bush underneath. Push the axle down through the middle hole until flush with the bush. Hold it there for step 58.
Hold det lysebrune tannhjulet med tennene ned og halvbøssingen under. Skyv akselen ned gjennom midthullet til den er i flukt med bøssingen. Hold den der til trinn 58.
Держите бежевую шестерню зубьями вниз, а полувтулку под ней. Вставьте ось сверху через среднее отверстие вровень с полувтулкой. Придержите её до шага 58.
Halte das beige Zahnrad mit den Zähnen nach unten, die Halbbuchse darunter. Schiebe die Achse von oben durchs mittlere Loch bis zur Unterkante der Buchse. Halte sie dort bis Schritt 58.
""", MORE)
way(y=-6.2)
pin(0, -14.5, 2, 'y', 3706)
upright = count()
PARKED[upright] = len(STEPS)+1, (0, -20, 0)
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
    stage(69, 69, FRONT_RIGHT if s > 0 else FRONT_LEFT, text, BOX)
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
On the table, fit black pins in holes 1, 3, 4 and 5. Attach the panel to pins 4 and 5, tip forward.
Sett svarte pinner i hull 1, 3, 4 og 5 på bordet. Trykk panelet på pinne 4 og 5 med spissen frem.
На столе вставьте чёрные штифты в отверстия 1, 3, 4 и 5. Наденьте панель на штифты 4 и 5 остриём вперёд.
Stecke auf dem Tisch schwarze Stifte in Loch 1, 3, 4 und 5. Drücke die Verkleidung auf Stift 4 und 5, Spitze nach vorn.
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
Turn the model around. From inside, slide each 3L axle through the middle hole of the rear frame and the end of the L beam. Push up to the stop.
Snu modellen. Skyv hver 3L-aksel innenfra gjennom midthullet i den bakre rammen og enden på vinkelbjelken. Skyv helt til stoppen.
Поверните модель. Изнутри проденьте каждую ось 3L через среднее отверстие задней рамки и конец угловой балки. Задвиньте до упора.
Drehe das Modell um. Schiebe jede 3L-Achse von innen durch das mittlere Loch des hinteren Rahmens und das Ende des Winkelträgers. Schiebe sie bis zum Anschlag ein.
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
Build the head on the table. Centre a grey axle in the front hole under the infrared sensor. Centre the long blue pin in the hole behind it.
Bygg hodet på bordet. Sentrer en grå aksel i fremste hull under IR-sensoren. Sentrer den lange blå pinnen i hullet bak.
Соберите голову на столе. Выровняйте серую ось по центру переднего отверстия под ИК-датчиком. Выровняйте длинный синий штифт в отверстии сзади.
Baue den Kopf auf dem Tisch. Setze eine graue Achse mittig ins vordere Loch unter dem Infrarotsensor. Setze den langen blauen Stift mittig ins Loch dahinter.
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
Fit the long block between the short ones, cross hole up, with the grey axle. From behind add a double block, beam and double block. Pin both ends from the front.
Fest den lange klossen mellom de korte med grå aksel, krysshullet opp. Tre på dobbeltkloss, bjelke og dobbeltkloss bakfra. Sett pinner i begge ender forfra.
Серой осью закрепите длинный блок между короткими крестовым отверстием вверх. Сзади наденьте двойной блок, балку и двойной блок. Спереди вставьте штифты в оба конца.
Befestige den langen Block mit der grauen Achse zwischen den kurzen, Kreuzloch oben. Schiebe von hinten Doppelblock, Träger und Doppelblock auf. Stecke von vorn Stifte in beide Enden.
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
Fit black pins in the upper front holes. Push the blade into the hollow red pin and insert it from behind through the middle hole. Press the curved panel onto the upper black pin.
Sett svarte pinner i de øverste hullene foran. Skyv bladet inn i den hule røde pinnen og sett pinnen i midthullet bakfra. Trykk det buede panelet på øvre svarte pinne.
Вставьте чёрные штифты в верхние передние отверстия. Вставьте лезвие в полый красный штифт, а штифт сзади в среднее отверстие. Наденьте изогнутую панель на верхний чёрный штифт.
Stecke schwarze Stifte in die oberen vorderen Löcher. Schiebe die Klinge in den hohlen roten Stift und diesen von hinten durchs mittlere Loch. Drücke die gebogene Verkleidung auf den oberen schwarzen Stift.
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
Mirror the left cheek from step 84. Insert the red pin with its blade from behind.
Speilvend venstre kinn fra trinn 84. Sett inn den røde pinnen med bladet bakfra.
Соберите щёку зеркально по шагу 84. Вставьте красный штифт с лезвием сзади.
Baue die linke Wange aus Schritt 84 spiegelverkehrt. Stecke den roten Stift mit der Klinge von hinten ein.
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
    arrow(*((6.1*s, -24-7*sin(radians(a)), 2-7*cos(radians(a))) for a in (36, 28, 20, 12)))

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
Push a grey ball axle into one end of a red joiner and a grey 3L axle into the other. Snap the short link onto the ball. Snap a black ball pin into its lower end, ball first.
Trykk en grå kuleaksel i den ene enden av en rød kobling og en grå 3L-aksel i den andre. Klikk den korte stangen på kulen. Klikk en svart kulepinne inn nederst med kulen først.
Вставьте серую ось с шариком в один конец красной муфты, а серую ось 3L в другой. Защёлкните короткую тягу на шарике. В нижний конец тяги вставьте чёрный штифт шариком вперёд.
Stecke eine graue Kugelachse in ein Ende einer roten Muffe und eine graue 3L-Achse in das andere. Drücke die kurze Stange auf die Kugel. Drücke den schwarzen Kugelstift mit der Kugel zuerst ins untere Ende.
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


stage(91, 91, [-.24, -.37, 1], """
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


def lead(first, last, eye, length, text):
    stage(first, last, eye, text)
    CABLES[len(STEPS)] = {length: 1}


lead(93, 93, [-.6, .45, 1], '25 cm', """
Plug a 25 cm cable into the medium motor from below. Lead it up in front of the motor. The free end comes later into port A.
Koble en 25 cm-kabel til den mellomstore motoren nedenfra. Før den opp foran motoren. Den ledige enden skal senere i port A.
Снизу подключите к среднему мотору кабель 25 см. Проведите его вверх перед мотором. Свободный конец позже пойдёт в порт A.
Stecke ein 25-cm-Kabel von unten in den mittleren Motor. Führe es vor dem Motor nach oben. Das freie Ende kommt später in Anschluss A.
""")
lead(93, 93, FRONT_LEFT, '25 cm', """
Plug the second 25 cm cable into the top of the left large motor. Lead it forward past the neck. Its free end is for port B.
Koble den andre 25 cm-kabelen til toppen av den venstre store motoren. Før den forover forbi halsen. Den ledige enden er til port B.
Подключите второй кабель 25 см сверху к левому большому мотору. Проведите его вперёд мимо шеи. Свободный конец для порта B.
Stecke das zweite 25-cm-Kabel oben in den linken großen Motor. Führe es am Hals vorbei nach vorn. Das freie Ende ist für Anschluss B.
""")
lead(93, 93, FRONT_RIGHT, '25 cm', """
Plug a 25 cm cable into the right motor. Loop it past the neck towards port C.
Koble en 25 cm-kabel til høyre motor. Før den i en bue forbi halsen mot port C.
Подключите кабель 25 см к правому мотору. Обведите его вокруг шеи к порту C.
Stecke ein 25-cm-Kabel in den rechten Motor. Führe es im Bogen am Hals vorbei zu Anschluss C.
""")
lead(94, 94, BACK_LEFT, '50 cm', """
Push the 50 cm cable into the infrared sensor until it clicks. Leave a loop for the head. Lead it between the motors and under the robot towards port 4.
Skyv pluggen på 50 cm-kabelen inn i IR-sensoren til det klikker. La den danne en bue så hodet kan bevege seg. Før kabelen mellom motorene og under roboten mot port 4.
Вставьте штекер кабеля 50 см в ИК-датчик до щелчка. Оставьте петлю для движения головы. Проведите кабель между моторами и под роботом к порту 4.
Stecke das 50-cm-Kabel in den Infrarotsensor, bis der Stecker einrastet. Lass eine Schlaufe für den Kopf. Führe das Kabel zwischen den Motoren unter den Roboter zu Anschluss 4.
""")

# Pages 95-97. The brick stands upright, its display to the front.
stage(95, 95, BACK_LEFT, """
Fit the rechargeable battery or 6 AA batteries. Turn the back of the EV3 towards you, ports A to D at the top.
Sett inn det oppladbare batteriet eller 6 AA-batterier. Snu baksiden av EV3-en mot deg med portene A til D øverst.
Установите аккумулятор или 6 батареек AA. Поверните EV3 задней стороной к себе, портами A–D вверх.
Setze den Akku oder 6 AA-Batterien ein. Drehe die Rückseite des EV3 zu dir, Anschlüsse A bis D oben.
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
Fit black pins in holes 1 and 2 from the front, 3 and 5 from behind. Add the panel, tip back. Fit the blue pin round end first, then the red tooth.
Sett svarte pinner i hull 1 og 2 forfra, 3 og 5 bakfra. Fest panelet med spissen bakover. Sett den blå pinnen inn med rund ende først, så den røde tannen.
Вставьте чёрные штифты спереди в отверстия 1 и 2, сзади в 3 и 5. Наденьте панель остриём назад. Вставьте синий штифт круглым концом и наденьте красный зуб.
Stecke schwarze Stifte von vorn in Loch 1 und 2, von hinten in 3 und 5. Befestige die Verkleidung mit der Spitze nach hinten. Stecke den blauen Stift mit dem runden Ende zuerst ein, dann den roten Zahn.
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
arrow((-6.2, -8, 18), (-6.2, -8, 12.5))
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
near(110)
stage(97, 97, [-1, .8, 1], """
Tip the robot back a little. Plug the cable of the infrared sensor from below into port 4.
Vipp roboten litt bakover. Koble kabelen fra IR-sensoren nedenfra til port 4.
Немного наклоните робота назад. Снизу подключите кабель инфракрасного датчика к порту 4.
Kippe den Roboter etwas nach hinten. Stecke das Kabel des Infrarotsensors von unten in Anschluss 4.
""")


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
Centre the long blue pin in hole 1. Fit the black pin in hole 3. Push the red pin into hole 11 from the same side as the black one.
Sentrer den lange blå pinnen i hull 1. Sett den svarte i hull 3. Skyv den røde inn i hull 11 fra samme side som den svarte.
Выровняйте длинный синий штифт по центру отверстия 1. Вставьте чёрный штифт в отверстие 3. Вставьте красный в отверстие 11 с той же стороны, что и чёрный.
Setze den langen blauen Stift mittig in Loch 1. Stecke den schwarzen in Loch 3. Stecke den roten von derselben Seite wie den schwarzen in Loch 11.
""", """
Attach the bent beam with its short arm up and forward. Insert the blue pin between the pins, round end first. Centre the red axle in the tip.
Fest den bøyde bjelken med den korte armen opp og frem. Sett den blå pinnen mellom pinnene med rund ende først. Sentrer den røde akselen i spissen.
Закрепите изогнутую балку коротким плечом вверх и вперёд. Между штифтами вставьте синий штифт круглым концом. Выровняйте красную ось по центру на конце балки.
Befestige den gebogenen Träger mit dem kurzen Arm nach vorn oben. Stecke den blauen Stift dazwischen, rundes Ende zuerst. Setze die rote Achse mittig in die Spitze.
""", """
Fit the red block inside and the bent beam on the blue pin. Insert the red axle from outside. From inside, fit the black pin two holes below it.
Fest den røde klossen på innsiden og den bøyde bjelken på den blå pinnen. Skyv inn den røde akselen utenfra. Sett inn den svarte pinnen innenfra to hull lenger ned.
Изнутри наденьте красный блок, а на синий штифт изогнутую балку. Вставьте красную ось снаружи. На два отверстия ниже вставьте чёрный штифт изнутри.
Setze den roten Block innen und den gebogenen Träger auf den blauen Stift. Schiebe die rote Achse von außen ein. Stecke den schwarzen Stift zwei Löcher tiefer von innen ein.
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
Fit the ball pin in a round hole in the gear. Slide the gear onto the axle, ball at the top rear. Snap the link onto both balls.
Sett kulepinnen i et rundt hull i tannhjulet. Skyv tannhjulet på akselen med kulen øverst bak. Klikk stangen på begge kulene.
Вставьте шаровой штифт в круглое отверстие шестерни. Наденьте шестерню на ось шариком вверх и назад. Защёлкните тягу на обоих шариках.
Stecke den Kugelstift in ein rundes Loch des Zahnrads. Schiebe das Zahnrad auf die Achse, Kugel hinten oben. Drücke die Stange auf beide Kugeln.
"""])
lead(106, 106, BACK_LEFT, '35 cm', """
Plug the 35 cm cable into the touch sensor. Loop it outside the left arm so the hand can move. Keep it clear of the track and plug it into port 1 underneath.
Koble 35 cm-kabelen til trykksensoren. Lag en løkke utenfor venstre arm så hånden kan bevege seg. Hold kabelen unna beltet og koble den til port 1 på undersiden.
Подключите кабель 35 см к датчику касания. Оставьте свободную петлю снаружи левой руки, чтобы кисть двигалась. Проведите кабель мимо гусеницы к порту 1 снизу.
Stecke das 35-cm-Kabel in den Berührungssensor. Lass außen am linken Arm eine Schlaufe für die Hand. Halte das Kabel von der Kette fern und stecke es unten in Anschluss 1.
""")

arm(-1, 135, 107, FRONT_RIGHT, ["""
Mirror the left arm from step 110. Centre the blue pin in hole 1. Fit black and red pins in holes 3 and 11 from the same side.
Speilvend venstre arm fra trinn 110. Sentrer den blå pinnen i hull 1. Sett den svarte og den røde i hull 3 og 11 fra samme side.
Соберите руку зеркально по шагу 110. Выровняйте синий штифт по центру отверстия 1. С одной стороны вставьте чёрный и красный штифты в отверстия 3 и 11.
Baue den linken Arm aus Schritt 110 spiegelverkehrt. Setze den blauen Stift mittig in Loch 1. Stecke den schwarzen und den roten von derselben Seite in Loch 3 und 11.
""", """
Press the long bent beam onto the blue and the black pin, its short arm pointing forward and up. Push a blue pin into the hole between them, round end first, and a red 2L axle into the cross hole at the tip.
Trykk den lange bøyde bjelken på den blå og den svarte pinnen med den korte armen skrått opp og forover. Skyv en blå pinne inn i hullet mellom dem med den runde enden først, og en rød 2L-aksel i krysshullet ytterst.
Наденьте на синий и чёрный штифты длинную изогнутую балку коротким плечом вперёд и вверх. В отверстие между ними вставьте синий штифт круглым концом, а в крестовое отверстие на конце красную ось 2L.
Drücke den langen gebogenen Träger auf den blauen und den schwarzen Stift, kurzer Arm schräg nach vorn oben. Stecke in das Loch dazwischen einen blauen Stift mit dem runden Ende und in das Kreuzloch an der Spitze eine rote 2L-Achse.
""", """
Fit the red block inside and the bent beam on the blue pin. Insert the red axle from outside. From inside, fit the black pin two holes below it.
Fest den røde klossen på innsiden og den bøyde bjelken på den blå pinnen. Skyv inn den røde akselen utenfra. Sett inn den svarte pinnen innenfra to hull lenger ned.
Изнутри наденьте красный блок, а на синий штифт изогнутую балку. Вставьте красную ось снаружи. На два отверстия ниже вставьте чёрный штифт изнутри.
Setze den roten Block innen und den gebogenen Träger auf den blauen Stift. Schiebe die rote Achse von außen ein. Stecke den schwarzen Stift zwei Löcher tiefer von innen ein.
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
Turn the yoke and attach the L beams. Point their short arms forward. Insert black pins from below in the last two holes of each short arm.
Snu bakstykket og fest vinkelbjelkene. La de korte armene peke frem. Sett svarte pinner nedenfra i de to siste hullene på hver korte arm.
Поверните перемычку и закрепите угловые балки. Направьте короткие плечи вперёд. Вставьте чёрные штифты снизу в два последних отверстия каждого короткого плеча.
Drehe das Joch und befestige die Winkelträger. Richte die kurzen Arme nach vorn. Stecke schwarze Stifte von unten in die letzten beiden Löcher jedes kurzen Arms.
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
Press the yoke onto the backs of both large motors. The four pins go into the holes behind the sockets. Keep the head cable in front of the yoke.
Trykk bakstykket på bakkanten av begge de store motorene. De fire pinnene går i hullene bak kontaktene. Hold kabelen til hodet foran bakstykket.
Наденьте перемычку на оба больших мотора сзади. Четыре штифта входят в отверстия за гнёздами. Оставьте кабель головы перед перемычкой.
Drücke das Joch hinten auf beide großen Motoren. Die vier Stifte kommen in die Löcher hinter den Buchsen. Lass das Kabel zum Kopf vor dem Joch.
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
stage(118, 118, [.17, -.74, -.65], """
Press the 9L beam onto the four black pins at the back of the red double blocks of the large motors. The sensor hangs between the motors, its lens just above the floor.
Trykk 9L-bjelken på de fire svarte pinnene bak på de røde dobbeltklossene på de store motorene. Sensoren henger mellom motorene med linsen like over gulvet.
Наденьте балку 9L на четыре чёрных штифта сзади на красных двойных блоках больших моторов. Датчик висит между моторами линзой у самого пола.
Drücke den 9L-Träger auf die vier schwarzen Stifte hinten an den roten Doppelblöcken der großen Motoren. Der Sensor hängt zwischen den Motoren, die Linse knapp über dem Boden.
""")
dock(z=-7)
near(110)
stage(119, 120, [1, .7, 1], """
Tip the robot back. Connect the colour sensor to port 3 from below. Keep all cables clear of the tracks, gears and floor.
Vipp roboten bakover. Koble fargesensoren til port 3 nedenfra. Hold alle kabler unna belter, tannhjul og gulv.
Наклоните робота назад. Подключите датчик цвета снизу к порту 3. Кабели не должны касаться гусениц, шестерён и пола.
Kippe den Roboter nach hinten. Schließe den Farbsensor von unten an Anschluss 3 an. Halte alle Kabel von Ketten, Zahnrädern und Boden fern.
""")

# Pages 121-124. The handset stands beside the robot, tipped by 30 degrees, so that both can be seen.
HX = 28  # Leave the tip of the blade clear of the hand cable on the cover.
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
Fit black pins in holes 2 and 3 and two at the bend. Press the red block onto the bend. Insert the blue pin cross end first.
Sett svarte pinner i hull 2 og 3 og to i bøyen. Trykk den røde klossen på bøyen. Sett inn den blå pinnen med kryssenden først.
Вставьте чёрные штифты в отверстия 2 и 3 и ещё два на сгибе. Наденьте красный блок на сгиб. Вставьте синий штифт крестовым концом.
Stecke schwarze Stifte in Loch 2 und 3 und zwei in den Knick. Drücke den roten Block auf den Knick. Stecke den blauen Stift mit dem Kreuzende zuerst ein.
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
    stage(123, 123, FRONT_RIGHT if s > 0 else FRONT_LEFT, texts[0], BOX)
    place(32009, BLACK, HX+4*s, 0, -1, 'yx')
    way(x=4.2*s)
    pin(HX+4*s, 4, -1, outward(s), 6587)
    place(42610, GREY, HX+5*s, 4, -1, 'yz')
    way(x=-3.2*s)
    place('6575a', BLACK, HX+3.25*s, 4, -1, 'Yz')
    stage(123, 123, FRONT_RIGHT if s > 0 else FRONT_LEFT, texts[1], MORE)
    way(x=-2.6*s)
    pin(HX+3*s, 4, 0, outward(s), 2736)
    pin(HX+3.5*s, 0, 7, outward(s), 2736)
    way(x=-5*s)
    # The balls are 8.08 studs apart, as in the booklet. The parts flex by the missing 0.6 mm.
    rod(32293, (HX+3*s, 0, 7), (HX+2.5*s, 4, 0), (s, 0, 0), .1)


leg(1, ["""
Slide the wheel up to the axle stop. Insert the axle from outside through the short arm. Press the cam onto the inner end.
Skyv hjulet inntil stoppen på akselen. Sett akselen gjennom den korte armen utenfra. Trykk kammen på den indre enden.
Сдвиньте колесо до упора на оси. Вставьте ось снаружи через короткое плечо. Наденьте кулачок на внутренний конец.
Schiebe das Rad bis zum Anschlag auf die Achse. Stecke die Achse von außen durch den kurzen Arm. Drücke die Nockenscheibe auf das innere Ende.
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


# Show receiving holes and the ends of the connecting pins from the opposite side.
MARKS = True
CLOSE = {}
ASIDE = range(remote, len(STEPS)+1)


def detail(n, eye, margin=75):
    views = DETAILS.setdefault(n, [])
    name = label(n)
    small = name + chr(ord('a') + len(views))
    first = sum(len(s[3]) for s in STEPS[:FOCUS.get(n, 1)-1])
    start = sum(len(s[3]) for s in STEPS[:n-1])
    context = range(first, 425 if n >= 145 else start)
    views.append((eye, context, start, start+len(STEPS[n-1][3])))
    for table in (PULL, ARROWS, POSE):
        if name in table:
            table[small] = table[name]
    if margin:
        CLOSE[small] = margin


detail(2, [-0.58, -0.57, 0.58])
detail(5, [-0.7, -0.17, 0.7])
detail(6, [0.76, -0.37, 0.53])
detail(9, [0.39, -0.37, 0.84])
detail(10, [-0.76, -0.37, 0.53])
detail(13, [-0.76, -0.37, 0.53])
detail(21, [-0.47, -0.57, 0.67])
detail(24, [1, 0, 0], 0)
ZOOM["24a"] = 55
detail(25, [0.65, -0.74, -0.17])
detail(28, [0.27, -0.88, -0.38])
detail(29, [.79, -.38, .54])
detail(36, [0.24, -0.37, -0.9])
detail(40, [-1, 0, 0], 0)
ZOOM["40a"] = 55
detail(41, [-0.65, -0.74, -0.17])
detail(43, [-0.33, 0.82, 0.47])
detail(44, [.12, -.21, 1], 0)
PULL["44a"] = [(range(194, 203), (0, -42, 0))]
ARROWS["44a"] = [[(0, -51, 120), (0, -23, 120)]]
detail(45, [-0.76, 0.62, 0.2])
# Underneath, show the rings alone. The tracks mask the push arrows above them.
ARROWS.pop("45a")
# Hold the short ends in the lower holes to line up the blue pins.
DETAILS[47] = [([.3, .55, .85], [202, 207, 209], 0, 0)]
PULL["47a"] = [([208, 210], (0, 56, 0))]
detail(49, [0.53, -0.37, -0.76])
detail(50, [0.76, -0.37, -0.53])
detail(52, [-0.76, -0.37, 0.53])
detail(54, [-0.39, -0.37, 0.84])
detail(55, [0.57, -0.17, 0.82])
detail(56, [-0.42, -0.17, 0.89])
detail(57, [-0.24, -0.37, 0.9])
detail(58, [-0.24, -0.37, 0.9])
detail(61, [-0.66, 0.37, 0.66])
detail(66, [0.47, -0.57, -0.67])
detail(67, [-0.47, -0.57, 0.67])
detail(69, [-0.84, -0.37, 0.39])
# Look between the two frames at the holes the axles must cross.
DETAILS[69][0] = ([-.84, -.37, .39], [207, 209, 226], 273, 278)
detail(69, [-0.24, -0.37, -0.9])
detail(70, [0.84, -0.37, 0.39])
detail(74, [-0.7, -0.17, 0.7])
detail(75, [-0.09, -0.17, -0.98])
detail(80, [0.43, -0.76, -0.57], 0)
detail(82, [-0.53, 0.37, 0.76])
detail(84, [-0.84, -0.37, -0.39])
detail(87, [0.84, -0.37, -0.39])
detail(91, [0.42, -0.17, 0.89])
detail(92, [0.39, 0.37, 0.84])
detail(93, [0.42, -0.17, 0.89])
detail(94, [0.42, -0.17, 0.89])
detail(105, [0.21, -0.57, -0.79])
detail(107, [0.35, -0.57, 0.74])
detail(112, [0.76, -0.37, -0.53])
detail(114, [0.81, -0.17, -0.56])
detail(115, [0.58, -0.57, -0.58])
detail(120, [-0.53, -0.37, 0.76])
PULL["120"] = [(ids, tuple(v*1.25 for v in direction)) for ids, direction in PULL["120"]]
detail(121, [-0.53, -0.37, 0.76])
detail(122, [-0.47, -0.74, 0.47])
detail(127, [0.76, -0.37, 0.53])
detail(133, [0.35, -0.57, 0.74])
detail(136, [0.35, -0.57, 0.74])
detail(142, FRONT_LEFT, 0)
detail(143, [-0.17, -0.74, 0.65])
detail(144, [-0.58, -0.57, 0.58])


# Sections show the shaft stops, exposed lengths and the depth in the three motor hubs.
SECTIONS = {}


def section(n, axis, *parts, eye=(0, -1, 0), width=72, **options):
    SECTIONS.setdefault(n, []).append(dict(axis=axis, show=parts, eye=eye, width=width, **options))


for step, delta in ((3, 0), (7, 10)):
    section(step, 11+delta, 10+delta, 12+delta, eye=(0, 0, -1))
for step, delta, motor in ((16, 0, 10), (32, 82, 20)):
    section(step, 48+delta, 30+delta, 37+delta)
    section(step+2, 49+delta, 42+delta, 52+delta, 57+delta)
    section(step+9, 47+delta, motor, 30+delta, 36+delta, 50+delta, 55+delta, 58+delta, 61+delta, width=104)
    section(step+10, 111+delta, motor, motor+2, motor+3, 61+delta, eye=(0, 0, -1))
section(55, 234, 227, 235, 236, 237)
section(56, 238, 227, 239, 240, 241)
section(57, 242, 227, 243, 244, eye=(0, 0, 1), turn=1, parked=True)
section(58, 242, 227, 243, 244, 245, eye=(0, 0, 1), turn=1)
section(62, 254, 252, 255, 256, eye=(0, 0, 1))
section(67, 246, 1, 227, 245, eye=(0, 0, 1), turn=1)
section(69, 275, 274, 276, parked=True)
section(70, 275, 274, 276, 279, 227)
section(77, 295, 289, 290, 291, eye=(0, 0, 1))
section(79, 301, 300, 302, 303, eye=(1, 0, 0))
section(94, 337, 286, 336, 341, eye=(0, 0, 1))
section(96, 345, 224, 307, 221, 255, 346)


# Look squarely through each loose rim. The lip hides the hole at an angle.
for n, axle, side in ((137, 444, 1), (139, 451, -1)):
    for letter, camera in (('a', FRONT_RIGHT), ('b', [-side, 0, 0])):
        DETAILS.setdefault(n, []).append((camera, (), axle-1, axle+1))
        PULL[label(n)+letter] = [([axle], (side*83, 0, 0))]


# Lift the brick out forwards, keeping both wings and both arm assemblies intact.
TURN = []
EXTRA = [(145, ['Change the batteries', 'Bytt batterier', 'Замена батареек', 'Batterien wechseln'])]
OFF = set(range(145, 150))
BARE = {147}
GONE = [(148, 150, range(366, 403)), (149, 150, [364, 365]),
        (150, 150, [*range(1, 347), *range(403, 426)])]
LID = {'150': (347, 100)}
stage(97, 97, [.25, -.85, 1], """
Switch off the EV3. Press the catches and unplug A, B and C at the top.
Slå av EV3-en. Trykk inn låsene og trekk ut A, B og C øverst.
Выключите EV3. Нажмите защёлки и отсоедините кабели A, B и C сверху.
Schalte den EV3 aus. Drücke die Laschen und ziehe oben A, B und C ab.
""")
stage(97, 97, [-.3, 1, 1], """
Tip the robot back. Unplug 1, 3 and 4 at the bottom.
Vipp roboten bakover. Trekk ut 1, 3 og 4 nederst.
Наклоните робота назад. Отсоедините снизу кабели 1, 3 и 4.
Kippe den Roboter nach hinten. Ziehe unten 1, 3 und 4 ab.
""")
stage(105, 112, FRONT_LEFT, """
Slide each arm and its gear off together. Keep the links on the balls. Rest the left arm beside the robot without pulling its cable.
Skyv av hver arm sammen med tannhjulet. La stengene sitte på kulene. Legg venstre arm ved roboten uten å dra i kabelen.
Снимите каждую руку вместе с шестернёй. Оставьте тяги на шариках. Положите левую руку рядом, не натягивая кабель.
Ziehe jeden Arm mit seinem Zahnrad ab. Lass die Stangen auf den Kugeln. Lege den linken Arm daneben, ohne am Kabel zu ziehen.
""")
move(range(366, 386), x=5.7)
detail(147, FRONT_RIGHT, 0)
PULL["147a"] = [(range(386, 403), (-114, 0, 0))]
stage(97, 97, FRONT_RIGHT, """
Hold the EV3. Pull the two lower red pins out to the sides.
Hold EV3-en. Trekk de to nederste røde pinnene ut til sidene.
Придержите EV3. Вытяните два нижних красных штифта в стороны.
Halte den EV3 fest. Ziehe die beiden unteren roten Stifte seitlich heraus.
""")
move([365], x=-4)
near(95)
detail(148, FRONT_LEFT, 0)
PULL['148a'] = [([364], (80, 0, 0))]
ZOOM['148a'] = 95
stage(97, 97, FRONT_RIGHT, """
Pull the EV3 straight forwards. Leave both white wings on.
Trekk EV3-en rett frem. La begge de hvite vingene sitte på.
Потяните EV3 прямо вперёд. Оставьте оба белых крыла на месте.
Ziehe den EV3 gerade nach vorn. Lass beide weißen Flügel dran.
""")
move(range(347, 364), z=8)
arrow((-6.2, -8, 14), (-6.2, -8, 21))
stage(95, 95, BACK_LEFT, """
Open the lid and change all 6 AA batteries. Put everything back in reverse order. Match the gears to steps 116 and 123.
Åpne lokket og bytt alle 6 AA-batteriene. Sett alt tilbake i motsatt rekkefølge. Still tannhjulene som i trinn 116 og 123.
Откройте крышку и замените все 6 батареек AA. Соберите всё в обратном порядке. Установите шестерни как в шагах 116 и 123.
Öffne den Deckel und wechsle alle 6 AA-Batterien. Baue alles in umgekehrter Reihenfolge zusammen. Richte die Zahnräder wie in Schritt 116 und 123 aus.
""")
move(range(347, 364))
assert len(STEPS) == 150

# Wire routes in LDraw units. All six leads use their real plug orientation.
# Port labels identify the loose ends and the same plugs when they enter the EV3.
# Move the colour sensor towards the builder for the separate assembly.
pose(range(418, 426), 0, 1, 0, (0, 0, 0), (0, 0, -7), n=130)
SENSOR_LEAD = dict(ends='device', away=True, level=[0, 1, 0],
                   points=[[0, -94, -154], [0, -115, -154], [0, -148, -185], [-30, -162, -230],
                           [-105, -154, -256], [-155, -130, -235], [-188, -91, -205],
                           [-220, -48, -184], [-263, -41, -205], [-270, -41, -267], [-256, -41, -310]])

FITTED = {
    'A': dict(ends='device brick',
              points=[[0.0, -4.0, 42.0], [0.0, 6.0, 42.0], [1.29, 26.6, 71.92], [2.15, -1.07, 97.82],
                      [1.95, -40.69, 102.69], [0.95, -80.72, 99.44], [-0.67, -120.45, 94.61], [-2.12, -160.21, 90.02],
                      [-2.56, -200.14, 87.45], [-1.06, -240.05, 88.93], [3.56, -278.81, 96.89],
                      [12.67, -313.28, 114.12], [26.95, -336.68, 142.07], [44.24, -338.76, 176.39],
                      [57.0, -314.0, 202.0], [57.0, -304.0, 202.0]],
              level=[0.0, 0.0, 1.0],
              ),
    'B': dict(ends='device brick',
              points=[[60.0, -244.0, -59.0], [59.9932, -254.2597, -59.0068], [82.1396, -283.4332, -43.4581],
                      [79.3058, -290.7228, -5.8883], [46.5586, -312.3485, 18.4755], [38.0618, -343.1057, 52.4157],
                      [32.172, -381.5902, 78.0432], [27.76, -419.44, 104.64], [23.26, -445.14, 141.72],
                      [21.03, -441.17, 185.66], [22.54, -404.68, 210.76], [26.26, -359.24, 211.17],
                      [29.0, -314.0, 202.0], [29.0, -304.0, 202.0]],
              level=[0.0, 0.0, 1.0],
              ),
    'C': dict(ends='device brick',
              points=[[-60.0, -244.0, -59.0], [-60.005, -251.1924, -59.005], [-83.6894, -281.8849, -40.565],
                      [-78.205, -287.8967, -3.6071], [-47.233, -314.6902, 16.9689], [-61.5295, -357.0745, 29.5802],
                      [-80.5618, -395.6649, 46.9402], [-83.25, -426.69, 80.27], [-70.65, -439.53, 121.91],
                      [-48.42, -429.07, 160.11], [-25.43, -399.59, 186.2], [-8.0, -359.03, 198.81],
                      [1.0, -314.0, 202.0], [1.0, -304.0, 202.0]],
              level=[0.0, 0.0, 1.0],
              ),
    '4': dict(ends='device brick',
              points=[[-1.05, -486.2, -21.08], [-1.04, -485.38, -31.05], [-6.15, -507.01, -69.67],
                      [-11.48, -529.64, -107.99], [-20.32, -535.21, -149.14], [-31.77, -508.95, -180.73],
                      [-36.54, -468.3, -183.92], [-33.54, -429.2, -169.46], [-27.6203, -393.737, -147.9683],
                      [-21.6422, -358.6847, -125.7112], [-16.6442, -323.5685, -103.1346],
                      [-8.2458, -288.9182, -78.9915], [0.5206, -249.0693, -70.8745], [-0.0715, -207.0115, -65.9733],
                      [-0.0311, -167.0085, -63.4729], [0.0933, -131.2274, -70.7609], [-2.1, -108.1, -98.81],
                      [-13.8, -84.2, -127.65], [-33.83, -49.71, -136.54], [-47.6, -14.71, -120.8],
                      [-51.367, 13.0281, -90.4425], [-49.9231, 28.1058, -53.4263], [-49.2675, 37.212, -6.3436],
                      [-50.9205, 33.6792, 42.8008], [-49.1787, 28.5926, 77.8667], [-49.0256, 32.4945, 113.7247],
                      [-49.39, 33.02, 151.43], [-53.43, 27.73, 187.65], [-57.0, -6.0, 202.0], [-57.0, -16.0, 202.0]],
              level=[0.0, 0.0, 1.0],
              flat={12: [-0.0003, -0.0003, 0.9997], 15: [-0.1805, -0.0058, 0.9941]},
              ),
    '1': dict(ends='device brick',
              points=[[160.0, -333.0, 155.0], [159.9961, -328.2697, 145.7467], [181.2098, -335.183, 100.0195],
                      [229.4034, -335.792, 91.1803], [266.6857, -308.0812, 115.6061], [280.0, -264.0, 171.0],
                      [273.0, -222.0, 237.0], [243.0, -192.0, 284.0], [182.7864, -170.4448, 302.6029],
                      [139.2693, -133.4243, 293.0088], [124.871, -74.9499, 279.2055], [116.453, -21.8569, 257.0732],
                      [92.4468, 18.1067, 233.3049], [62.1631, 16.1241, 207.3738], [56.9961, -4.9714, 201.9961],
                      [57.0, -16.0, 202.0]],
              ),
    '3': dict(ends='device brick',
              points=[[0.0, -94.0, -14.0], [-0.0001, -99.9993, -14.0001], [-5.0974, -107.6275, -8.148],
                      [-25.405, -98.942, 1.5338], [-40.7467, -97.2225, 13.3756], [-51.0526, -84.6942, 38.6705],
                      [-75.4032, -60.5262, 36.917], [-70.1684, -1.5052, 63.7296], [-28.9552, 16.2854, 94.6427],
                      [-20.22, 2.5207, 135.3437], [-34.4912, 29.6124, 186.2175], [-19.0006, 6.0, 201.9994],
                      [-19.0, -16.0, 202.0]],
              flat={3: [0.8363, 0.5088, 0.2512], 6: [0.1004, 1.0001, -0.009]},
              ),
}

FREE = {
    'A': dict(ends='device',
              points=[[0.0, -4.0, 42.0], [0.0, 6.0, 42.0], [1.29, 26.6, 71.92], [2.15, -1.07, 97.82],
                      [1.95, -40.69, 102.69], [0.95, -80.72, 99.44], [-0.67, -120.45, 94.61], [-2.12, -160.21, 90.02],
                      [-2.56, -200.14, 87.45], [-1.06, -240.05, 88.93], [3.56, -278.81, 96.89],
                      [12.7079, -313.3965, 113.9785], [26.7377, -336.5568, 142.3872], [45.323, -366.4529, 175.33],
                      [56.9932, -357.2432, 201.9932], [57.0, -335.0, 202.0]],
              level=[0, 0, 1],
              ),
    'B': dict(ends='device',
              points=[[60.0, -244.0, -59.0], [59.9932, -254.2597, -59.0068], [82.1396, -283.4332, -43.4581],
                      [79.3058, -290.7228, -5.8883], [46.5586, -312.3485, 18.4755], [38.0618, -343.1057, 52.4157],
                      [32.172, -381.5902, 78.0432], [27.76, -419.44, 104.64], [23.26, -445.14, 141.72],
                      [20.8942, -444.6823, 187.4504], [20.5431, -404.5261, 214.144], [28.2238, -385.6907, 211.5136],
                      [28.9924, -358.2049, 201.9924], [29.0, -335.0, 202.0]],
              level=[0, 0, 1],
              ),
    'C': dict(ends='device',
              points=[[-60.0, -244.0, -59.0], [-60.005, -251.1924, -59.005], [-83.6894, -281.8849, -40.565],
                      [-78.205, -287.8967, -3.6071], [-47.233, -314.6902, 16.9689], [-61.5295, -357.0745, 29.5802],
                      [-80.5618, -395.6649, 46.9402], [-83.25, -426.69, 80.27], [-70.65, -439.53, 121.91],
                      [-48.3213, -430.8588, 161.3896], [-26.7019, -397.794, 186.0125], [-5.9146, -387.457, 200.032],
                      [0.9947, -357.9584, 201.9947], [1.0, -335.0, 202.0]],
              level=[0, 0, 1],
              ),
    '4': dict(ends='device',
              points=[[-1.05, -486.2, -21.08], [-1.04, -485.38, -31.05], [-6.15, -507.01, -69.67],
                      [-11.48, -529.64, -107.99], [-20.32, -535.21, -149.14], [-31.77, -508.95, -180.73],
                      [-36.54, -468.3, -183.92], [-33.54, -429.2, -169.46], [-27.6203, -393.737, -147.9683],
                      [-21.6422, -358.6847, -125.7112], [-16.6442, -323.5685, -103.1346],
                      [-8.2458, -288.9182, -78.9915], [0.5206, -249.0693, -70.8745], [-0.0715, -207.0115, -65.9733],
                      [-0.0311, -167.0085, -63.4729], [0.0933, -131.2274, -70.7609], [-2.1, -108.1, -98.81],
                      [-13.8, -84.2, -127.65], [-33.83, -49.71, -136.54], [-47.6, -14.71, -120.8],
                      [-51.367, 13.0281, -90.4425], [-49.9231, 28.1058, -53.4263], [-49.2675, 37.212, -6.3436],
                      [-50.9205, 33.6792, 42.8008], [-49.1787, 28.5926, 77.8667], [-49.1328, 32.7669, 113.6098],
                      [-48.1387, 34.7646, 152.2067], [-58.3867, 21.0966, 177.3222], [-57.0074, 22.9926, 202.9643],
                      [-57.0, 23.0, 228.0]],
              level=[0, 1, 0],
              flat={12: [-0.0007, -0.0007, 0.9993], 15: [-0.1808, -0.0061, 0.9938]},
              ),
    '1': dict(ends='device',
              points=[[160.0, -333.0, 155.0], [159.9961, -328.2697, 145.7467], [181.2098, -335.183, 100.0195],
                      [229.4034, -335.792, 91.1803], [266.6857, -308.0812, 115.6061], [280.0, -264.0, 171.0],
                      [273.0, -222.0, 237.0], [243.0, -192.0, 284.0], [182.7864, -170.4448, 302.6029],
                      [139.2693, -133.4243, 293.0088], [124.871, -74.9499, 279.2055], [122.1479, -19.0668, 252.49],
                      [97.3229, 12.9494, 233.5949], [79.6265, 7.5459, 239.5913], [68.0, 7.0, 257.0],
                      [58.0, 7.0, 273.0]],
              level=[0, 1, 0],
              ),
    '3': dict(ends='device',
              points=[[0.0, -94.0, -14.0], [-0.0001, -99.9993, -14.0001], [-5.0974, -107.6275, -8.148],
                      [-25.405, -98.942, 1.5338], [-40.7467, -97.2225, 13.3756], [-51.0526, -84.6942, 38.6705],
                      [-75.4032, -60.5262, 36.917], [-70.1684, -1.5052, 63.7296], [-20.5408, 21.3456, 87.5883],
                      [-20.4104, 13.0019, 147.4117], [-18.2033, 26.9613, 177.52], [-19.0048, 22.9952, 202.9713],
                      [-19.0, 23.0, 228.0]],
              flat={3: [0.8495, 0.4671, 0.2126], 6: [0.1246, 0.9923, -0.3214]},
              level=[0, 1, 0],
              ),
}

LEADS = {}
for port, device, cm, start, connect in (
        ('A', 1, 25, 98, 108), ('B', 10, 25, 99, 108), ('C', 20, 25, 100, 108),
        ('4', 286, 50, 101, 109), ('1', 382, 35, 117, 117), ('3', 418, 25, 130, 132)):
    ways = []
    if start < connect:
        ways.append((start, SENSOR_LEAD if port == '3' else FREE[port]))
    ways.append((connect, FITTED[port]))
    ways.append((145 if port in 'ABC' else 146, FREE[port]))
    LEADS[port] = dict(cm=cm, device=device, brick=347, ways=ways)

detail(98, [-.8, 1, -.4], 96)
detail(99, [.8, -1, -.6], 95)
detail(100, [-.8, -1, -.6], 95)
# Hide the two fan panels to reveal the recessed socket behind the head.
DETAILS[101] = [([.61, -.61, -1], [*range(317), *range(335, 346)], 346, 346)]
CLOSE["101a"] = 95
detail(108, [.25, -.85, 1], 75)
detail(109, [-.2, .85, 1], 80)
detail(117, [.35, .8, 1], 90)
detail(132, [.3, 1, 1], 80)
detail(130, [-.2, -.9, -1], 65)
detail(145, [-.5, -1, 1], 80)
detail(146, [.5, 1, 1], 80)


# At a pivot the first picture follows the arc. Isolate the mating pieces in
# another picture to show the receiving holes along the final line of travel.
def joint_view(step, eye, fixed, *moves):
    views = DETAILS.setdefault(step, [])
    small = label(step) + chr(ord('a') + len(views))
    parts = [*fixed, *(i for group, _ in moves for i in group)]
    views.append((eye, [i-1 for i in parts], 0, 0))
    PULL[small] = list(moves)
    CLOSE[small] = 65


joint_view(53, [-.45, -.36, 1], [203, 209, 211], ([18, 19, 28, 29], (0, 0, 54)))
for side, axle, beam_id in ((1, 272, 247), (-1, 273, 248)):
    joint_view(68, [-.58*side, -.25, -.87], [203, beam_id], ([axle], (-76*side, 0, 0)))
TURN = [NOD, WAG]
joint_view(83, [-.5, -.25, -1], [294], *((flaps[s], aim(2.5*s, 0, 0)) for s in sides))
joint_view(83, [.5, -.25, -1], [294], *((flaps[s], aim(2.5*s, 0, 0)) for s in sides))
for side, step, pin_id, panel in ((1, 86, 320, 318), (-1, 89, 329, 327)):
    joint_view(step, [.84*side, -.37, -.39], [286], ([pin_id, panel], aim(0, 0, -3)))
joint_view(90, [.39, .37, -.84], [296, 297, 298, 299], ([318, 327], aim(0, -3, 0)))
TURN = []
joint_view(97, [.53, -.35, 1], [257, 258], *((links[s], (54*s, 0, 0)) for s in sides))
joint_view(47, [.3, .55, .85], [203], ([209, 211], (0, 52, 0)))

# The ball hides the centre of the gear. Show its other face beside the shaft.
for n, side, shaft, arm, gear in ((116, 1, 234, 366, 383), (123, -1, 238, 386, 400)):
    joint_view(n, [-.58*side, -.57, .58*side], [shaft, arm], ([gear, gear+1], (70*side, 0, 0)))

# Look inside each wing. Leave out the beam that covers the panel holes.
for n, side, panel in ((103, -1, 353), (104, 1, 361)):
    joint_view(n, [.65*side, -.52, 1], [panel], ([panel-2, panel-1, panel+1], (0, 0, 63)))
