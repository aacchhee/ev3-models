"""DINOR3X by Lasse S. Lauesen. Coordinates in studs, large motor hubs along X, jaws to +Z, feet to +Y.

One step for each numbered step of the LEGO booklet, two or more for a long one. Seen from tail to
head the robot has its left side at -X. Shifts of way(), move() and dock() are in LDU.
"""
import sys
from cmath import phase, rect
from math import cos, degrees, dist, hypot, radians, sin, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import part

SITE = dict(title='DINOR3X', designer='Lasse S. Lauesen', cables={'25 cm': 2, '35 cm': 2, '50 cm': 1}, ports={
    'A': ['medium motor, jaw', 'mellomstor motor, kjeve', 'средний мотор, челюсть', 'mittlerer Motor, Kiefer'],
    'B': ['large motor, left legs', 'stor motor, venstre bein', 'большой мотор, левые ноги', 'großer Motor, linke Beine'],
    'C': ['large motor, right legs', 'stor motor, høyre bein', 'большой мотор, правые ноги', 'großer Motor, rechte Beine'],
    '1': ['touch sensor', 'trykksensor', 'датчик касания', 'Berührungssensor'],
    '4': ['infrared sensor', 'infrarød sensor', 'инфракрасный датчик', 'Infrarotsensor']})
SHA256 = '35ff3d945fb15da75587e1b0204fefe45018c138ef3ffc936cb904192a438814'
# LEGO's cameras: rear left, rear right, front right and front left corner.
RL, RR, FR, FL = [-1, -.8, -1], [1, -.8, -1], [1, -.8, 1], [-1, -.8, 1]
EYE = FR
STEPS = []
FOCUS, DETAILS, POSE, PULL, ARROWS, ZOOM, CABLES, PARKED = {}, {}, {}, {}, {}, {}, {}, {}  # See bonus.py.
sides = (-1, 1)
B, U, R, Y, W, T, G, D = 0, 1, 4, 14, 15, 19, 71, 72
BOX, MORE = 'box', 'more'
WAY = 0, 0, 0
home = 1  # First step of the unit in work. Its pictures begin there.
unit = None  # First step of the small unit on the table.
docked = ()  # The #n of the unit that dock() moved last.
SEEN = {}  # The camera side of each unit in its last picture. A new side needs a turn in the text.
TURN = (('Turn the head around.', 'Snu hodet.', 'Поверните голову.', 'Drehe den Kopf um.'),
        ('Turn the model around.', 'Snu modellen.', 'Поверните модель.', 'Drehe das Modell um.'))


def stage(first, last, eye, text, table=False):
    """Pages of the booklet, camera side and one line of text per language.

    On the table only the unit in work is drawn, with table=BOX only the parts of this step,
    as in the small yellow box of the booklet. table=MORE goes on with the parts in the box.
    """
    global rows, unit
    rows, text = [], text.strip().split('\n')
    side = eye[0] > 0, eye[2] > 0
    if not table and SEEN.setdefault(home, side) != side:
        SEEN[home] = side
        if home == 1 and first < 125 or home > 1 and first > 92:  # The texts of the legs say it themselves.
            text = [f'{turn} {line}' for turn, line in zip(TURN[home == 1], text)]
    STEPS.append((first, last, text, rows, eye))
    n = len(STEPS)
    unit = table and (unit or n)
    FOCUS[n] = {BOX: n, MORE: FOCUS.get(n-1)}.get(table, unit or home)
    way()


def begin(first=None):
    """The next step begins a unit on the table. begin(1) goes back to the whole robot."""
    global home
    home = first or len(STEPS)+1


def count():
    return sum(len(step[3]) for step in STEPS)


def since(step):
    """The #n of all parts from this step on."""
    return range(1+sum(len(s[3]) for s in STEPS[:step-1]), count()+1)


def new(*numbers):
    """The #n of parts of this step, counted from 1. All when left out."""
    base = count()-len(rows)
    return [base+i for i in numbers] if numbers else range(base+1, count()+1)


def way(x=0, y=0, z=0):
    """Draw the next parts of this step pulled back by this much."""
    global WAY
    WAY = x, y, z


def label():
    return f'{len(STEPS):02}'


def move(parts, x=0, y=0, z=0):
    """Draw these #n pulled back too. Without a shift they only keep their full colour."""
    PULL.setdefault(label(), []).append((parts, (x, y, z)))


def dock(x=0, y=0, z=0, start=None):
    """The unit from the table goes in now, or all parts from step start on. It has its full colour."""
    global docked
    if start or FOCUS.get(len(STEPS)-1, 1) > home:
        docked = since(start or FOCUS[len(STEPS)-1])
    move(docked, x, y, z)


def arrow(*points):
    """An arrow through these places, in studs."""
    ARROWS.setdefault(label(), []).append([[20*v for v in p] for p in points])


def behind(eye, zoom=0, only=False):
    """Draw the step a second time from another side, with only=True just its own parts."""
    n = len(STEPS)
    sizes = [len(step[3]) for step in STEPS]
    base = count()-len(rows)
    DETAILS[n] = [(eye, range(base if only else sum(sizes[:FOCUS[n]-1]), base), base, count())]
    for table in (PULL, ARROWS, POSE):
        if label() in table:
            table[label()+'a'] = table[label()]
    if zoom:
        ZOOM[label()+'a'] = zoom


def near(distance=120):
    """Frame the coloured parts with this much of the robot around them."""
    ZOOM[label()] = distance


def place(pid, colour, x, y, z, axes='xy', pitch=0, roll=0, yaw=0):
    """Stud coordinates. First two local axes fix the third by the right hand rule."""
    def vec(a):
        return tuple((1 if a.islower() else -1) * int(c == a.lower()) for c in 'xyz')
    a, b = map(vec, axes)
    c = tuple(a[i-2]*b[i-1] - a[i-1]*b[i-2] for i in range(3))
    mat = list(zip(a, b, c))
    for i, j, angle in ((0, 1, roll), (2, 0, yaw), (1, 2, pitch)):
        co, si = cos(radians(angle)), sin(radians(angle))
        u, v = mat[i], mat[j]
        mat[i] = tuple(co*a-si*b for a, b in zip(u, v))
        mat[j] = tuple(si*a+co*b for a, b in zip(u, v))
    part(rows, pid, colour, 20*x, 20*y, 20*z, sum(mat, ()))
    if any(WAY):
        PULL.setdefault(label(), []).append(([count()], WAY))


# For 43093 the direction is that of the cross end.
def pin(x, y, z, direction='x', pid=2780, colour=None):
    if colour is None:
        colour = {2780: B, 43093: U, 6558: U, 32054: R, 3673: G, 6628: B, 2736: G, 4519: G}[pid]
    place(pid, colour, x, y, z, direction+('z' if direction.lower() == 'y' else 'y'))


def beam(length, x, y, z, line='z', hole='x', colour=B, **turn):
    pid = {3: 32523, 5: 32316, 7: 32524, 9: 40490, 11: 32525, 13: 41239, 15: 32278}[length]
    # Local Z follows the beam, local Y is its hole axis. Reversing the line has no effect.
    first = next(c for c in 'xyz' if c not in (line, hole))
    place(pid, colour, x, y, z, first+hole, **turn)


def outward(side):
    return 'x' if side > 0 else 'X'


def tilted(angle, up=0, out=0):
    """A way in LDU in a frame that is pitched by this angle. Up is against gravity, out points to the head."""
    c, s = cos(radians(angle)), sin(radians(angle))
    return 0, -up*c - out*s, -up*s + out*c


# The switch rocker turns on the axle half of the blue pin. LEVER leans it on the button as on page 6.
LEVER = 11


def lever(x, dy, dz, *rest):
    c, k = cos(radians(LEVER)), sin(radians(LEVER))
    place(*rest[:2], x, 2 + c*dy - k*dz, -5 + k*dy + c*dz, *rest[2:], pitch=LEVER)


# Pages 2 to 6. The touch sensor between two uprights.
stage(2, 2, RL, """
Stand a 9L beam upright. From the left push long blue pins, short end first, into holes 1 and 3 from the bottom and a blue axle pin, round end first, into hole 4 from the top. From the right push black pins into holes 5 and 6 from the top.
Still en 9L-bjelke på høykant. Skyv fra venstre lange blå pinner, den korte enden først, inn i hull 1 og 3 nedenfra og en blå akselpinne, den runde enden først, inn i hull 4 ovenfra. Skyv fra høyre svarte pinner inn i hull 5 og 6 ovenfra.
Поставьте балку 9L вертикально. Слева вставьте длинные синие штифты коротким концом в отверстия 1 и 3 снизу и синий осевой штифт круглым концом в отверстие 4 сверху. Справа вставьте чёрные штифты в отверстия 5 и 6 сверху.
Stelle einen 9L-Träger aufrecht. Stecke von links lange blaue Stifte, kurzes Ende zuerst, in Loch 1 und 3 von unten und einen blauen Achsstift, rundes Ende zuerst, in Loch 4 von oben. Stecke von rechts schwarze Stifte in Loch 5 und 6 von oben.
""")
beam(9, 1, 3, -5, 'y')
way(-70)
for y in (7, 5):
    pin(0, y, -5, 'X', 6558)
pin(.5, 2, -5, 'X', 43093)
way(70)
for y in (3, 4):
    pin(1.5, y, -5)

stage(3, 3, RL, """
Slide the touch sensor onto the two long blue pins. Its red button points up.
Skyv trykksensoren inn på de to lange blå pinnene. Den røde knappen peker opp.
Наденьте датчик касания на два длинных синих штифта. Красная кнопка смотрит вверх.
Schiebe den Berührungssensor auf die zwei langen blauen Stifte. Der rote Taster zeigt nach oben.
""")
way(-110)
place(95648, W, 0, 6, -5, 'xZ')

stage(4, 4, RL, """
Build the rocker on the table. Join two grey fork pieces with a black pin.
Bygg vippearmen på bordet. Sett sammen to grå gaffelstykker med en svart pinne.
Соберите качалку на столе. Соедините две серые вилки чёрным штифтом.
Baue die Wippe auf dem Tisch. Verbinde zwei graue Gabelstücke mit einem schwarzen Stift.
""", True)
way(*tilted(LEVER, out=-50))
lever(0, 1, 4, 92907, G, 'XY')
way(*tilted(LEVER, out=50))
lever(0, 1, 5, 92907, G, 'xY')
way()
lever(0, 1, 4.5, 2780, B, 'zy')

stage(4, 4, RL, """
Lay a 7L beam into the forks, three holes free behind them. Push red 2L axles through the two outer cross holes of the forks and the beam.
Legg en 7L-bjelke i gaflene med tre ledige hull bak. Skyv røde 2L-aksler gjennom de to ytterste krysshullene i gaflene og gjennom bjelken.
Вложите в вилки балку 7L, сзади остаются три свободных отверстия. Проденьте красные оси 2L через два крайних крестовых отверстия вилок и балку.
Lege einen 7L-Träger in die Gabeln, dahinter bleiben drei Löcher frei. Schiebe rote 2L-Achsen durch die zwei äußeren Kreuzlöcher der Gabeln und durch den Träger.
""", True)
move(since(len(STEPS)-1))
lever(0, 0, 3, 32524, B, 'yx')
way(-80)
for z in (3, 6):
    lever(0, 0, z, 32062, R, 'xy')

stage(4, 4, RL, """
Hang the free end hole of the rocker on the blue axle pin. The rocker rests on the red button and must turn easily.
Heng det ledige endehullet i vippearmen på den blå akselpinnen. Armen hviler på den røde knappen og skal gå lett.
Наденьте качалку свободным крайним отверстием на синий осевой штифт. Она лежит на красной кнопке и должна легко поворачиваться.
Hänge die Wippe mit dem freien Endloch auf den blauen Achsstift. Sie liegt auf dem roten Taster und muss sich leicht drehen.
""")
dock(-110)

stage(5, 5, RL, """
Press a second 9L beam onto the two long blue pins. It keeps the rocker on its pin. Push black pins into holes 5 and 6 from the top.
Trykk en ny 9L-bjelke på de to lange blå pinnene. Den holder vippearmen på pinnen. Skyv svarte pinner inn i hull 5 og 6 ovenfra.
Наденьте на два длинных синих штифта вторую балку 9L. Она удерживает качалку на штифте. Вставьте чёрные штифты в отверстия 5 и 6 сверху.
Drücke einen zweiten 9L-Träger auf die zwei langen blauen Stifte. Er hält die Wippe auf ihrem Stift. Stecke schwarze Stifte in Loch 5 und 6 von oben.
""")
way(-80)
beam(9, -1, 3, -5, 'y')
way(-150)
for y in (3, 4):
    pin(-1.5, y, -5)

stage(6, 6, RL, """
Push a blue axle pin, cross end first, into the cross hole of two 2×4 L beams and a black pin beside the corner. Press one L beam onto the black pins on each side. The long arms point forward.
Skyv en blå akselpinne, kryssenden først, inn i krysshullet i to 2×4 L-bjelker og en svart pinne ved siden av hjørnet. Trykk en L-bjelke på de svarte pinnene på hver side. De lange armene peker fremover.
В крестовое отверстие двух Г-образных балок 2×4 вставьте синий осевой штифт крестовым концом, рядом с углом чёрный штифт. С каждой стороны наденьте по балке на чёрные штифты. Длинные плечи смотрят вперёд.
Stecke in das Kreuzloch von zwei 2×4-L-Trägern einen blauen Achsstift, Kreuzende zuerst, und neben die Ecke einen schwarzen Stift. Drücke auf jeder Seite einen L-Träger auf die schwarzen Stifte. Die langen Arme zeigen nach vorn.
""")
for s in sides:
    way(80*s)
    place(32140, B, 2*s, 3, -2, 'yx')
    way(140*s)
    pin(2.5*s, 3, -2, outward(-s), 43093)
    pin(2.5*s, 3, -4)
behind(FR)


INNER = {}  # The #n of the cranks on the inner hubs.


def motor(s, page, eye, words):
    side = [('right', 'høyre', 'правого', 'rechten') if s > 0 else ('left', 'venstre', 'левого', 'linken')][0]
    stage(page, page, eye, """
Prepare the {0} large motor on the table. Pin a 2L beam to the inner red hub with a red 2L axle in the middle and a black pin. The beam points towards the cable socket.
Gjør klar den {1} store motoren på bordet. Fest en 2L-bjelke til det indre røde navet med en rød 2L-aksel i midten og en svart pinne. Bjelken peker mot kabelkontakten.
Подготовьте на столе корпус {2} большого мотора. Закрепите балку 2L на внутренней красной ступице красной осью 2L в центре и чёрным штифтом. Балка смотрит к разъёму кабеля.
Bereite den {3} großen Motor auf dem Tisch vor. Befestige einen 2L-Träger mit einer roten 2L-Achse in der Mitte und einem schwarzen Stift an der inneren roten Nabe. Der Träger zeigt zur Kabelbuchse.
""".format(*side), True)
    place(95658, W, 3*s, 0, 0, 'XY')
    way(-120*s)
    place(60483, B, s, 0, 0, 'yx')
    INNER[s] = count()
    way(-55*s)
    pin(1.5*s, 0, 0, outward(s), 32062, R)
    pin(1.5*s, 0, -1)
    stage(page, page, eye, words)
    dock(120*s)


# Pages 7 and 8. The two large motors.
motor(-1, 7, RR, """
Press the motor onto the blue and the black pin on the left. The cable socket points back, away from the rocker.
Trykk motoren på den blå og den svarte pinnen på venstre side. Kabelkontakten peker bakover, bort fra vippearmen.
Наденьте мотор на синий и чёрный штифты слева. Разъём кабеля смотрит назад, от качалки.
Drücke den Motor auf den blauen und den schwarzen Stift links. Die Kabelbuchse zeigt nach hinten, weg von der Wippe.
""")
motor(1, 8, RL, """
Press the other motor onto the two pins on the right. Both cranks stand at the same angle and point back.
Trykk den andre motoren på de to pinnene på høyre side. Begge sveivene står i samme vinkel og peker bakover.
Наденьте второй мотор на два штифта справа. Оба кривошипа стоят под одним углом и смотрят назад.
Drücke den anderen Motor auf die zwei Stifte rechts. Beide Kurbeln stehen im selben Winkel und zeigen nach hinten.
""")

# Pages 9 to 14. The frame between the motors.
stage(9, 9, RL, """
Lay a 5×7 frame between the upper motor ears. On each side push in, from front to back, a long blue pin, short end first, a blue axle pin, cross end first, and a red pin with stop.
Legg en 5×7-ramme mellom de øvre ørene på motorene. Skyv på hver side inn, forfra og bakover, en lang blå pinne, den korte enden først, en blå akselpinne, kryssenden først, og en rød pinne med stopp.
Положите раму 5×7 между верхними ушками моторов. С каждой стороны вставьте, считая спереди назад, длинный синий штифт коротким концом, синий осевой штифт крестовым концом и красный штифт с упором.
Lege einen 5×7-Rahmen zwischen die oberen Ohren der Motoren. Stecke auf jeder Seite von vorn nach hinten einen langen blauen Stift, kurzes Ende zuerst, einen blauen Achsstift, Kreuzende zuerst, und einen roten Stift mit Anschlag hinein.
""")
place(64179, G, 0, 0, -8, 'zy')
for s in sides:
    way(90*s)
    pin(4*s, 0, -7, outward(-s), 6558)
    pin(4.5*s, 0, -8, outward(-s), 43093)
    pin(4*s, 0, -9, outward(-s), 32054)

stage(10, 10, RL, """
Push two long blue pins, short end first, into the front bar of the frame, beside its middle. Push black pins into the four corners and beside the middle of the rear bar.
Skyv to lange blå pinner, den korte enden først, ned i den fremre siden av rammen, på hver side av midten. Skyv svarte pinner ned i de fire hjørnene og på hver side av midten bak.
В переднюю сторону рамы по бокам от середины вставьте два длинных синих штифта коротким концом. Чёрные штифты вставьте в четыре угла и по бокам от середины сзади.
Stecke zwei lange blaue Stifte, kurzes Ende zuerst, neben die Mitte der vorderen Rahmenseite. Stecke schwarze Stifte in die vier Ecken und neben die Mitte der hinteren Seite.
""")
way(y=-80)
for s in sides:
    pin(s, -1, -6, 'Y', 6558)
    for x, z in ((3, -6), (1, -10), (3, -10)):
        pin(x*s, -.5, z, 'y')

stage(10, 10, RL, """
Push six black pins in from behind: one into each end of the frame and two into the upper row of holes of each motor.
Skyv seks svarte pinner inn bakfra: én i hver ende av rammen og to i den øverste hullraden på hver motor.
Сзади вставьте шесть чёрных штифтов: по одному у каждого конца рамы и по два в верхний ряд отверстий каждого мотора.
Stecke von hinten sechs schwarze Stifte ein: je einen an jedem Ende des Rahmens und je zwei in die obere Lochreihe jedes Motors.
""")
way(z=-70)
for s in sides:
    pin(2*s, 0, -10.5, 'z')
    for x in (2, 3):
        pin(x*s, 1, -10.5, 'z')
near(150)

stage(11, 11, RL, """
Put the grey cross block onto the two long blue pins, cross hole to the front. Push a 3L axle through it and through the top holes of both uprights.
Sett den grå kryssblokken på de to lange blå pinnene med krysshullet fremover. Skyv en 3L-aksel gjennom den og gjennom de øverste hullene i begge stolpene.
Наденьте серый переходник на два длинных синих штифта крестовым отверстием вперёд. Проденьте ось 3L через него и через верхние отверстия обеих стоек.
Stecke den grauen Kreuzblock auf die zwei langen blauen Stifte, Kreuzloch nach vorn. Schiebe eine 3L-Achse durch ihn und durch die obersten Löcher beider Streben.
""")
place(63869, G, 0, -1, -5, 'xZ')
way(130)
pin(0, -1, -5, 'x', 4519, G)
near(150)

stage(12, 12, RL, """
Press a 3L beam onto the long blue pins, on top of the grey block. Press a T beam onto the three rear pins of each motor, stem up.
Trykk en 3L-bjelke på de lange blå pinnene, oppå den grå blokken. Trykk en T-bjelke på de tre pinnene bak på hver motor med stammen opp.
Наденьте балку 3L на длинные синие штифты поверх серого переходника. На три задних штифта каждого мотора наденьте Т-образную балку ножкой вверх.
Drücke einen 3L-Träger auf die langen blauen Stifte, oben auf den grauen Block. Drücke einen T-Träger auf die drei hinteren Stifte jedes Motors, den Stiel nach oben.
""")
way(y=-70)
beam(3, 0, -2, -6, 'x', 'y')
way(z=-90)
for s in sides:
    place(60484, B, 2*s, -1, -11, 'xZ')
near(150)

stage(13, 13, RL, """
Press a 5L beam onto the two outer pins on each side of the frame. Push a black pin into its middle hole.
Trykk en 5L-bjelke på de to ytterste pinnene på hver side av rammen. Skyv en svart pinne ned i det midterste hullet.
На каждой стороне рамы наденьте балку 5L на два крайних штифта. В её среднее отверстие вставьте чёрный штифт.
Drücke auf jeder Seite des Rahmens einen 5L-Träger auf die zwei äußeren Stifte. Stecke einen schwarzen Stift in sein mittleres Loch.
""")
for s in sides:
    way(y=-70)
    beam(5, 3*s, -1, -8, 'z', 'y')
    way(y=-130)
    pin(3*s, -1.5, -8, 'y')
near(150)

RAIL = """
Push a red bush onto the short end of a 5.5L axle with stop. Push the long end from the inside through hole 3 from the rear of a 15L beam, up to the stop.
Skyv en rød bøssing på den korte enden av en 5,5L-aksel med stopp. Skyv den lange enden fra innsiden gjennom hull 3 bakfra i en 15L-bjelke, helt til stoppen.
Наденьте красную втулку на короткий конец оси 5,5L с упором. Длинный конец проденьте изнутри до упора через отверстие 3 сзади в балке 15L.
Schiebe eine rote Buchse auf das kurze Ende einer 5,5L-Achse mit Anschlag. Schiebe das lange Ende von innen bis zum Anschlag durch Loch 3 von hinten eines 15L-Trägers.
"""


def rail(s, page, eye):
    stage(page, page, eye, RAIL, True)
    beam(15, 5*s, 0, -1)
    # The stop collar lies in the recess of the rail hole, the short end fills the bush.
    way(-110*s)
    pin(6.35*s, 0, -6, outward(s), 32209, D)
    way(-170*s)
    place(3713, R, 4*s, 0, -6, 'yz')


rail(-1, 14, RL)
stage(14, 14, RL, """
Press the beam onto the two blue pins of the left motor with its holes 1 and 2 from the rear. The axle sticks out to the left.
Trykk bjelken på de to blå pinnene på venstre motor med hull 1 og 2 bakfra. Akselen stikker ut mot venstre.
Наденьте балку отверстиями 1 и 2 сзади на два синих штифта левого мотора. Ось выступает влево.
Drücke den Träger mit Loch 1 und 2 von hinten auf die zwei blauen Stifte des linken Motors. Die Achse ragt nach links heraus.
""")
dock(-110)

# Pages 15 to 24. The front box. The red blocks lie flat until the second frame is on.
begin()
FLAT = []


def flat_blocks(ids=None):
    """Draw the red blocks of the front box folded out by a quarter turn, as on pages 15 to 21."""
    for s in sides:
        def fold(pos, m, s=s):
            dx, dy = pos[0]-80*s, pos[1]-20
            return ([80*s - s*dy, 20 + s*dx, pos[2]],
                    (*(-s*v for v in m[3:6]), *(s*v for v in m[:3]), *m[6:]))
        POSE.setdefault(label(), []).append(({i for t, i in FLAT if t == s}, fold))


stage(15, 15, RL, """
Build the front box on the table. Hold a red 3L cross block flat at each end of a 5×11 frame, just inside the front bar. Push a 5L axle from the front through the frame and the block, no further.
Bygg frontkassen på bordet. Hold en rød 3L-kryssblokk flatt ved hver ende av en 5×11-ramme, like innenfor den fremre siden. Skyv en 5L-aksel forfra gjennom rammen og blokken, ikke lenger.
Соберите на столе переднюю коробку. У каждого конца рамы 5×11 сразу за передней стороной держите плоско красный переходник 3L. Спереди проденьте ось 5L через раму и переходник, но не дальше.
Baue den vorderen Kasten auf dem Tisch. Halte an jedem Ende eines 5×11-Rahmens einen roten 3L-Kreuzblock flach direkt hinter die vordere Seite. Schiebe eine 5L-Achse von vorn durch Rahmen und Block, nicht weiter.
""")
place(64178, G, 0, 1, 4, 'zy')
for s in sides:
    place(32184, R, 4*s, 0, 5, 'zy')
    FLAT.append((s, count()))
way(z=70)
for s in sides:
    pin(4*s, 1, 4, 'z', 32073, G)
    PARKED[count()] = len(STEPS)+1, (0, 0, 60)
flat_blocks()

stage(16, 17, RL, """
Lay a 3L beam and a second red block beside the first one at each end. Push both axles home. All blocks must swing up easily.
Legg en 3L-bjelke og en ny rød blokk ved siden av den første i hver ende. Skyv begge akslene helt inn. Alle blokkene skal lett kunne svinges opp.
С каждого конца положите рядом с первым переходником балку 3L и второй красный переходник. Вдвиньте обе оси до конца. Все блоки должны легко откидываться вверх.
Lege an jedem Ende einen 3L-Träger und einen zweiten roten Block neben den ersten. Schiebe beide Achsen ganz hinein. Alle Blöcke müssen sich leicht hochschwenken lassen.
""")
for s in sides:
    way(90*s)
    # Pages 15–17 and 21–22. In the closed frame both shafts run along Z.
    beam(3, 4*s, 0, 4, 'y', 'z')
    FLAT.append((s, count()))
    place(32184, R, 4*s, 0, 3, 'zy')
    FLAT.append((s, count()))
    arrow((8.7*s, 1, 3.5), (6.7*s, 1, 3.5))
    arrow((4*s, 1, 12.6), (4*s, 1, 10.2))
flat_blocks()

stage(18, 18, RL, """
Push a black pin into the bottom hole and a blue axle pin, round end first, into the middle hole of a 3L beam. Slide two yellow half bushes onto the cross end.
Skyv en svart pinne inn i det nederste hullet og en blå akselpinne, den runde enden først, inn i det midterste hullet i en 3L-bjelke. Skyv to gule halvbøssinger på kryssenden.
Вставьте в нижнее отверстие балки 3L чёрный штифт, а в среднее синий осевой штифт круглым концом. На крестовый конец наденьте две жёлтые полувтулки.
Stecke in das untere Loch eines 3L-Trägers einen schwarzen Stift und in das mittlere einen blauen Achsstift, rundes Ende zuerst. Schiebe zwei gelbe Halbbuchsen auf das Kreuzende.
""", BOX)
beam(3, 0, 0, 5, 'y', 'z')
way(z=60)
pin(0, 1, 5.5, 'z')
pin(0, 0, 5.5, 'z', 43093)
way(z=110)
place('32123a', Y, 0, 0, 5.75, 'xy')
way(z=135)
place('32123a', Y, 0, 0, 6.25, 'xy')

stage(18, 18, RL, """
Press the black pin from the inside into the middle hole of the front bar. The half bushes lie on top of the bar.
Trykk den svarte pinnen fra innsiden inn i det midterste hullet i den fremre siden. Halvbøssingene ligger oppå rammen.
Вставьте чёрный штифт изнутри в среднее отверстие передней стороны рамы. Полувтулки лежат на раме.
Drücke den schwarzen Stift von innen in das mittlere Loch der vorderen Seite. Die Halbbuchsen liegen oben auf dem Rahmen.
""")
dock(z=-34)
flat_blocks()

stage(19, 19, RL, """
Press two grey blocks with four pins together at a right angle. Push two grey pulleys onto the pins that point forward.
Trykk sammen to grå blokker med fire pinner i rett vinkel. Skyv to grå trinser på pinnene som peker fremover.
Соедините под прямым углом два серых блока с четырьмя штифтами. На штифты, направленные вперёд, наденьте два серых шкива.
Drücke zwei graue Blöcke mit vier Stiften im rechten Winkel zusammen. Schiebe zwei graue Riemenscheiben auf die Stifte, die nach vorn zeigen.
""", BOX)
place(48989, G, 0, 0, 2, 'zx')
way(z=60)
place(48989, G, 0, 0, 3, 'yx')
way(z=110)
place('4185a', G, 0, 0, 3.75, 'yX')
way(z=170)
place('4185a', G, 0, 0, 4.25, 'yX')

stage(19, 19, RL, """
Press the lower pins of the unit into the rear bar, into the holes beside its middle. The pulleys stand between the two bars, close to the black beam.
Trykk de nedre pinnene på enheten ned i den bakre siden, i hullene ved siden av midten. Trinsene står mellom de to sidene, tett ved den svarte bjelken.
Вставьте нижние штифты узла в заднюю сторону рамы, в отверстия рядом с серединой. Шкивы стоят между двумя сторонами вплотную к чёрной балке.
Drücke die unteren Stifte der Einheit in die hintere Seite, in die Löcher neben der Mitte. Die Scheiben stehen zwischen den beiden Seiten, dicht am schwarzen Träger.
""")
dock(y=-110)
flat_blocks()

stage(20, 20, RL, """
Slide a grey pin holder, a red bush, a second holder and a second bush onto an 8L axle with stop, up to the stop. Build two such axles.
Skyv en grå pinneholder, en rød bøssing, en ny holder og en ny bøssing på en 8L-aksel med stopp, helt inn til stoppen. Bygg to slike aksler.
Наденьте на ось 8L с упором серый держатель со штифтами, красную втулку, второй держатель и вторую втулку вплотную к упору. Соберите две такие оси.
Schiebe einen grauen Stifthalter, eine rote Buchse, einen zweiten Halter und eine zweite Buchse auf eine 8L-Achse mit Anschlag, bis an den Anschlag. Baue zwei solche Achsen.
""", BOX)
for s in sides:
    way(30*s)
    pin(4.5*s, 0, 6, outward(-s), 55013, D)
    axle = 180
    for x, extra in ((1, 0), (3, 56)):
        way((30+axle+extra)*s)
        place(87082, G, x*s, 0, 6, 'yx')
        way((30+axle+extra+28)*s)
        place(3713, R, (x+1)*s, 0, 6, 'yz')

stage(20, 20, RL, """
Press the lower pins of both axles into the front bar. The stops meet in the middle, the long ends stick out on both sides.
Trykk de nedre pinnene på begge akslene ned i den fremre siden. Stoppene møtes i midten, og de lange endene stikker ut på begge sider.
Вставьте нижние штифты обеих осей в переднюю сторону рамы. Упоры встречаются в середине, длинные концы выступают с двух сторон.
Drücke die unteren Stifte beider Achsen in die vordere Seite. Die Anschläge treffen sich in der Mitte, die langen Enden ragen auf beiden Seiten heraus.
""")
dock(y=-90)
flat_blocks()

stage(21, 21, RL, """
Press the second 5×11 frame onto the upright pins from above.
Trykk den andre 5×11-rammen ned på de stående pinnene.
Сверху наденьте на вертикальные штифты вторую раму 5×11.
Drücke den zweiten 5×11-Rahmen von oben auf die aufrechten Stifte.
""")
way(y=-120)
place(64178, G, 0, -1, 4, 'zy')
flat_blocks()

stage(22, 22, RL, """
Swing the red and black blocks up between the frames. Push a 5L axle from behind through the upper frame and the blocks on each side. Push a long blue pin, short end first, into the middle hole of the upper front bar.
Sving de røde og svarte blokkene opp mellom rammene. Skyv en 5L-aksel bakfra gjennom den øvre rammen og blokkene på hver side. Skyv en lang blå pinne, den korte enden først, inn i det midterste hullet foran i den øvre rammen.
Поднимите красные и чёрные блоки между рамами. С каждой стороны проденьте сзади ось 5L через верхнюю раму и блоки. В среднее отверстие верхней передней стороны вставьте длинный синий штифт коротким концом.
Schwenke die roten und schwarzen Blöcke zwischen die Rahmen hoch. Schiebe auf jeder Seite von hinten eine 5L-Achse durch den oberen Rahmen und die Blöcke. Stecke einen langen blauen Stift, kurzes Ende zuerst, in das mittlere Loch der oberen vorderen Seite.
""")
move([i for _, i in FLAT])
way(z=-130)
for s in sides:
    pin(4*s, -1, 4, 'z', 32073, G)
way(z=80)
pin(0, -1, 6, 'Z', 6558)

stage(23, 24, RL, """
Push black pins from outside into the middle holes of the four red blocks. Push two black pins into the rear bar of the upper frame from above, one hole in from each red block.
Skyv svarte pinner utenfra inn i midthullene på de fire røde blokkene. Skyv to svarte pinner ovenfra ned i den bakre siden av den øvre rammen, ett hull innenfor hver rød blokk.
Вставьте снаружи чёрные штифты в средние отверстия четырёх красных блоков. Два чёрных штифта вставьте сверху в заднюю сторону верхней рамы, на одно отверстие ближе к середине от красных блоков.
Stecke von außen schwarze Stifte in die mittleren Löcher der vier roten Blöcke. Stecke zwei schwarze Stifte von oben in die hintere Seite des oberen Rahmens, je ein Loch weiter innen als der rote Block.
""")
for s in sides:
    way(80*s)
    for z in (3, 5):
        pin(4.5*s, 0, z)
    way(y=-70)
    pin(3*s, -1.5, 2, 'y')

front_box = home
begin(1)
stage(25, 25, RL, """
Slide the box against the long beam from the right. The axle goes through hole 1 from the front, the black pins into holes 2 and 4.
Skyv kassen inn mot den lange bjelken fra høyre. Akselen går gjennom hull 1 forfra, de svarte pinnene inn i hull 2 og 4.
Придвиньте коробку справа к длинной балке. Ось проходит через отверстие 1 спереди, чёрные штифты входят в отверстия 2 и 4.
Schiebe den Kasten von rechts an den langen Träger. Die Achse geht durch Loch 1 von vorn, die schwarzen Stifte kommen in Loch 2 und 4.
""")
dock(130, start=front_box)

rail(1, 26, RR)
stage(26, 26, RR, """
Press this beam on from the right. It goes onto the two blue pins of the right motor, the two black pins of the box and the front axle.
Trykk denne bjelken på fra høyre. Den går på de to blå pinnene på høyre motor, de to svarte pinnene på kassen og den fremre akselen.
Наденьте эту балку справа. Она надевается на два синих штифта правого мотора, два чёрных штифта коробки и переднюю ось.
Drücke diesen Träger von rechts auf. Er kommt auf die zwei blauen Stifte des rechten Motors, die zwei schwarzen Stifte des Kastens und die vordere Achse.
""")
dock(120)


def crank(s, page, eye, words):
    stage(page, page, eye, words)
    # Pages 27–28. From the hub outwards, rail at 5, crank at 6, rocker at 7.
    way(70*s)
    place(60483, B, 6*s, 0, 0, 'zx')
    way(170*s)
    pin(4.5*s, 0, 0, outward(s), 99008, T)
    pin(7*s, 1, 0, outward(s), '32556a', T)
    move([INNER[s]])
    arrow((8.9*s, 0, 0), (5.7*s, 0, 0))
    near(170)


crank(-1, 27, RL, """
Turn the left hub until its inner crank points straight back. Push a tan 4L axle through the cross hole of a 2L beam and through the long beam into the hub, so that the 2L beam points straight down. Push a long tan pin into its free hole.
Drei det venstre navet til den indre sveiven peker rett bakover. Skyv en beige 4L-aksel gjennom krysshullet i en 2L-bjelke og gjennom den lange bjelken inn i navet, slik at 2L-bjelken peker rett ned. Skyv en lang beige pinne inn i det ledige hullet.
Поверните левую ступицу так, чтобы внутренний кривошип смотрел прямо назад. Проденьте бежевую ось 4L через крестовое отверстие балки 2L и длинную балку в ступицу так, чтобы балка 2L смотрела прямо вниз. В её свободное отверстие вставьте длинный бежевый штифт.
Drehe die linke Nabe, bis die innere Kurbel gerade nach hinten zeigt. Schiebe eine beige 4L-Achse durch das Kreuzloch eines 2L-Trägers und durch den langen Träger in die Nabe, sodass der 2L-Träger gerade nach unten zeigt. Stecke einen langen beigen Stift in sein freies Loch.
""")
crank(1, 28, RR, """
Do the same on the right: inner crank straight back, outer crank straight down. The two sides now stand the same.
Gjør det samme på høyre side: indre sveiv rett bakover, ytre sveiv rett ned. De to sidene står nå likt.
То же сделайте справа: внутренний кривошип прямо назад, наружный прямо вниз. Теперь обе стороны стоят одинаково.
Mache rechts dasselbe: innere Kurbel gerade nach hinten, äußere Kurbel gerade nach unten. Beide Seiten stehen jetzt gleich.
""")

stage(29, 29, RR, """
Press two 15L beams onto the four upright pins, with holes 1 and 11 from the rear. Push black pins into holes 3 and 15 of each beam. The front end is hole 15.
Trykk to 15L-bjelker på de fire stående pinnene, med hull 1 og 11 bakfra. Skyv svarte pinner ned i hull 3 og 15 i hver bjelke. Den fremre enden er hull 15.
Наденьте две балки 15L на четыре вертикальных штифта отверстиями 1 и 11 сзади. В отверстия 3 и 15 каждой балки вставьте чёрные штифты. Передний конец — отверстие 15.
Drücke zwei 15L-Träger auf die vier aufrechten Stifte, mit Loch 1 und 11 von hinten. Stecke schwarze Stifte in Loch 3 und 15 jedes Trägers. Das vordere Ende ist Loch 15.
""")
for s in sides:
    way(y=-80)
    beam(15, 3*s, -2, -1, 'z', 'y')
    way(y=-140)
    for z in (-6, 6):
        pin(3*s, -2.5, z, 'y')


# Side linkage in pitches. A point is y + z*1j, so a turn about X is a complex factor.
# Everything is solved for a front leg. The hind leg mirrors Z. CRANK turns the outer cranks from straight down.
# Both cranks hang straight down on every page from 27 to 125, so left and right are in the same phase here.
CRANK = {1: 0, -1: 0}
HINGE = 6j                      # stop axle of this leg
FOOT, HEEL = -4, 1j             # tie hole of the upright, lower hole of the leaning beam
WING, SEAT = 7.2+1.6j, 6.6+.8j  # last two holes of the 3 x 7 bent beam, seen from its first


def meet(p, r, q, k, side):
    """Joint at distance r from p and k from q, on one side of the line from p to q."""
    d = abs(q-p)
    along = (r*r - k*k + d*d) / (2*d)
    return p + (q-p)/d * complex(along, side*sqrt(r*r - along*along))


def angle(new, old):
    return degrees(phase(new/old))


TIE = meet(HEEL, 4, FOOT, 2, -1)  # the three-hole tie closes the foot
ANKLE = HEEL + 6*(TIE-HEEL)/4


def solve(s, f):
    """Joints and turns of one leg for the crank angle of its side."""
    crank_pin = rect(1, radians(f*CRANK[s]))
    far = meet(-HINGE, 4, crank_pin, 5, 1)   # the elbow at the other end holds the rocker that pulls this leg
    pull = far + 8/5*(crank_pin-far)
    own = meet(HINGE, 4, crank_pin, 5, -1)
    push = own + 8/5*(crank_pin-own)
    lift = HINGE - (own-HINGE)*.5j       # short arm of the elbow on this axle
    # The outer rocker ends one hole further out than the hind foot, so that rod runs aslant.
    toe = meet(HINGE, abs(SEAT), pull, 8 if f > 0 else sqrt(64-.9**2), 1)
    shin = angle(HINGE-toe, -SEAT)
    hang = toe - rect(1, radians(shin))
    ankle = meet(lift, abs(WING), hang, abs(ANKLE+6), 1)
    lean = angle(ankle-hang, ANKLE+6)
    return dict(own=own, push=push, pull=pull, lift=lift, toe=toe, shin=shin, ankle=ankle,
                thigh=angle(lift-ankle, -WING), foot=hang+6*rect(1, radians(lean)), lean=lean)


def flat(f, pid, colour, x, p, axes='zx', pitch=0):
    """Place a part in the side plane. The hind leg mirrors Z and turns the hole axis round."""
    if f < 0:
        p, pitch, axes = p.conjugate(), -pitch, axes.translate(str.maketrans('xXzZ', 'XxZz'))
    place(pid, colour, x, p.real, p.imag, axes, pitch=pitch)


# The words of both sides and both ends.
SIDE = {1: ('right', 'høyre', 'правой', 'rechten'), -1: ('left', 'venstre', 'левой', 'linken')}
END = {1: ('front', 'fremre', 'передней', 'vorderen'), -1: ('rear', 'bakre', 'задней', 'hinteren')}


def words(text, *pairs):
    """Put the words of each language into its line."""
    return '\n'.join(line.format(*(p[i] for p in pairs)) for i, line in enumerate(text.strip().split('\n')))


def elbow(s, f, page, layer, q):
    """The corner of the L beam sits on the stop axle. The 9L rocker swings on the end of its long arm."""
    line = (q['push']-q['own'])/8
    flat(f, 32526, B, 6*s, q['own'], 'Yx', angle(HINGE-q['own'], 1j))
    joint = q['own'].real, f*q['own'].imag
    if f < 0:
        way(60*s)
        pin(6.5*s, *joint, outward(s), 3673)
        way(120*s)
    else:
        way(60*s)
        pin(7*s, *joint, outward(s), '32556a', T)
        way(120*s)
        flat(f, 32523, B, 7*s, q['own']+line, pitch=angle(line, 1))
        p = q['own']+2*line
        way(160*s)
        pin(7.5*s, p.real, p.imag)
        way(200*s)
    flat(f, 40490, B, layer*s, q['own']+4*line, pitch=angle(line, 1))
    way((180 if f < 0 else 260)*s)
    pin((layer+.5)*s, q['push'].real, f*q['push'].imag, outward(-s), 6628)


def mechanism(s, page):
    view = RR if s > 0 else RL
    stage(page, page, view, """
Build the first rocker on the table. Join the end of the long arm of a 3×5 L beam to the end of a 9L beam with a grey pin. Push a black ball pin into the other end of the 9L beam, the ball outwards.
Bygg den første vippen på bordet. Sett sammen enden av den lange armen på en 3×5 L-bjelke og enden av en 9L-bjelke med en grå pinne. Skyv en svart kulepinne inn i den andre enden av 9L-bjelken med kulen utover.
Соберите на столе первый рычаг. Соедините серым штифтом конец длинного плеча Г-образной балки 3×5 и конец балки 9L. В другой конец балки 9L вставьте чёрный штифт с шариком, шариком наружу.
Baue die erste Schwinge auf dem Tisch. Verbinde das Ende des langen Arms eines 3×5-L-Trägers und das Ende eines 9L-Trägers mit einem grauen Stift. Stecke einen schwarzen Kugelstift in das andere Ende des 9L-Trägers, die Kugel nach außen.
""", BOX)
    elbow(s, -1, page, 7, solve(s, -1))
    stage(page, page, view, words("""
Slide the corner of the L beam onto the rear axle on the {0} side. Hole 6 of the 9L beam, counted from the grey pin, goes onto the tan crank pin.
Skyv hjørnet på L-bjelken inn på den bakre akselen på {0} side. Hull 6 i 9L-bjelken, talt fra den grå pinnen, går på den beige sveivpinnen.
Наденьте угол Г-образной балки на заднюю ось с {0} стороны. Отверстие 6 балки 9L, считая от серого штифта, надевается на бежевый палец кривошипа.
Schiebe die Ecke des L-Trägers auf die hintere Achse der {0} Seite. Loch 6 des 9L-Trägers, vom grauen Stift aus gezählt, kommt auf den beigen Kurbelstift.
""", SIDE[s]))
    dock(130*s)
    stage(page+1, page+1, view, """
Build the second rocker on the table. Push a long tan pin into the end of the long arm of a 3×5 L beam. Slide on a 3L beam and then a 9L beam, joined by a black pin in hole 3 of both. Push a black ball pin into the free end, the ball outwards.
Bygg den andre vippen på bordet. Skyv en lang beige pinne inn i enden av den lange armen på en 3×5 L-bjelke. Skyv på en 3L-bjelke og så en 9L-bjelke, holdt sammen av en svart pinne i hull 3 i begge. Skyv en svart kulepinne inn i den ledige enden med kulen utover.
Соберите на столе второй рычаг. В конец длинного плеча Г-образной балки 3×5 вставьте длинный бежевый штифт. Наденьте балку 3L, затем балку 9L, соедините их чёрным штифтом в отверстии 3. В свободный конец вставьте чёрный штифт с шариком, шариком наружу.
Baue die zweite Schwinge auf dem Tisch. Stecke einen langen beigen Stift in das Ende des langen Arms eines 3×5-L-Trägers. Schiebe einen 3L-Träger und dann einen 9L-Träger auf, verbunden durch einen schwarzen Stift in Loch 3 von beiden. Stecke einen schwarzen Kugelstift in das freie Ende, die Kugel nach außen.
""", BOX)
    elbow(s, 1, page+1, 8, solve(s, 1))
    stage(page+1, page+1, view, words("""
Slide the corner of this L beam onto the front axle on the {0} side. Hole 6 of the 9L beam goes onto the same crank pin, outside the first rocker. The two rockers cross.
Skyv hjørnet på denne L-bjelken inn på den fremre akselen på {0} side. Hull 6 i 9L-bjelken går på den samme sveivpinnen, utenfor den første vippen. De to vippene krysser hverandre.
Наденьте угол этой Г-образной балки на переднюю ось с {0} стороны. Отверстие 6 балки 9L надевается на тот же палец кривошипа снаружи первого рычага. Рычаги перекрещиваются.
Schiebe die Ecke dieses L-Trägers auf die vordere Achse der {0} Seite. Loch 6 des 9L-Trägers kommt auf denselben Kurbelstift, außen vor die erste Schwinge. Die beiden Schwingen kreuzen sich.
""", SIDE[s]))
    dock(130*s)


def rod(s, f, a, b):
    """Ball link from the rocker to the shin. Its sockets open inwards."""
    ends = [(20*x*s, 20*p.real, 20*f*p.imag) for x, p in ((8 if f > 0 else 9, a), (8.1, b))]
    along = [(v-u)/dist(*ends) for u, v in zip(*ends)]
    over = [s*((i == 0) - along[0]*v) / -hypot(*along[1:]) for i, v in enumerate(along)]
    first = [over[i-2]*along[i-1] - over[i-1]*along[i-2] for i in range(3)]
    part(rows, 32293, B, *ends[0], sum(zip(first, over, along), ()))
    move([count()], 90*s)
    for x, y, z in ends:
        arrow((x/20+3.6*s, y/20, z/20), (x/20+1.1*s, y/20, z/20))


def leg(s, f, page):
    front = f == 1
    # The booklet turns the loose leg around, here seen from the inside and from the outside.
    inner, outer = [-s, -.6, -f], [s, -.6, -f]
    q = solve(s, f)
    foot, thigh, shin = (rect(1, radians(q[k])) for k in ('lean', 'thigh', 'shin'))

    def at(p, limb='foot', turn=foot):
        return q[limb] + p*turn

    def peg(x, p, pid=2780, side=s):
        pin(x*s, p.real, f*p.imag, outward(side), pid)

    begin()
    stage(page, page, inner, words("""
Build the {1} {0} leg on the table. Push a blue axle pin, cross end first, into the cross hole of a 2×4 L beam. Push black pins into the hole beside it and into the end of the short arm.
Bygg det {1} {0} beinet på bordet. Skyv en blå akselpinne, kryssenden først, inn i krysshullet i en 2×4 L-bjelke. Skyv svarte pinner inn i hullet ved siden av og i enden av den korte armen.
Соберите на столе {1} {0} ногу. В крестовое отверстие Г-образной балки 2×4 вставьте синий осевой штифт крестовым концом. Чёрные штифты вставьте в соседнее отверстие и в конец короткого плеча.
Baue das {1} {0} Bein auf dem Tisch. Stecke einen blauen Achsstift, Kreuzende zuerst, in das Kreuzloch eines 2×4-L-Trägers. Stecke schwarze Stifte in das Loch daneben und in das Ende des kurzen Arms.
""", {1: ('right', 'høyre', 'правую', 'rechte'), -1: ('left', 'venstre', 'левую', 'linke')}[s],
          {1: ('front', 'fremre', 'переднюю', 'vordere'), -1: ('rear', 'bakre', 'заднюю', 'hintere')}[f]))
    flat(f, 32140, B, 7*s, at(-3), pitch=q['lean'])
    way(-70*s)
    peg(6.5, at(-3), 43093)
    peg(6.5, at(-2))
    peg(6.5, at(HEEL))
    upright = """
Press {} onto the blue and the black pin, {}. Press the end of a 7L beam onto the third pin.
Trykk {} på den blå og den svarte pinnen, {}. Trykk enden av en 7L-bjelke på den tredje pinnen.
Наденьте {} на синий и чёрный штифты, {}. Конец балки 7L наденьте на третий штифт.
Drücke {} auf den blauen und den schwarzen Stift, {}. Drücke das Ende eines 7L-Trägers auf den dritten Stift.
"""
    if front:
        stage(page+1, page+1, inner, words(
            upright, ('a 5L beam', 'en 5L-bjelke', 'балку 5L', 'einen 5L-Träger'),
            ('with its two lowest holes', 'med de to nederste hullene', 'двумя нижними отверстиями',
             'mit den zwei untersten Löchern')))
    else:
        stage(page+1, page+1, inner, words(
            upright, ('a long bent beam', 'en lang bøyd bjelke', 'длинную изогнутую балку', 'einen langen gebogenen Träger'),
            ('with holes 2 and 3 of its long arm, the bend at the top',
             'med hull 2 og 3 i den lange armen og bøyen øverst',
             'отверстиями 2 и 3 длинного плеча, изгибом вверх',
             'mit Loch 2 und 3 des langen Arms, die Biegung oben')))
    way(-90*s)
    flat(f, 32524, B, 6*s, at((HEEL+ANKLE)/2), pitch=q['lean']+angle(TIE-HEEL, -1))
    if front:
        flat(f, 32316, B, 6*s, at(-4), pitch=q['lean'])
    else:
        flat(f, 32271, B, 6*s, at(-1), 'Zx', q['lean'])
    pins = """
Turn the leg around. Push black pins into {} and into hole 5 of the 7L beam, counted from the foot. Push {} into {}.
Snu beinet. Skyv svarte pinner inn i {} og i hull 5 i 7L-bjelken, talt fra foten. Skyv {} inn i {}.
Поверните ногу. Вставьте чёрные штифты в {} и в отверстие 5 балки 7L, считая от стопы. Вставьте {} в {}.
Drehe das Bein um. Stecke schwarze Stifte in {} und in Loch 5 des 7L-Trägers, vom Fuß aus gezählt. Stecke {} in {}.
"""
    if front:
        stage(page+2, page+2, outer, words(
            pins, ('hole 3 of the 5L beam', 'hull 3 i 5L-bjelken', 'отверстие 3 балки 5L', 'Loch 3 des 5L-Trägers'),
            ('a third black pin', 'en tredje svart pinne', 'третий чёрный штифт', 'einen dritten schwarzen Stift'),
            ('its top hole', 'det øverste hullet i den', 'её верхнее отверстие', 'sein oberstes Loch')))
    else:
        stage(page+2, page+2, outer, words(
            pins, ('hole 4 of the bent beam', 'hull 4 i den bøyde bjelken', 'отверстие 4 изогнутой балки',
                   'Loch 4 des gebogenen Trägers'),
            ('the grey pin', 'den grå pinnen', 'серый штифт', 'den grauen Stift'),
            ('its hole 6', 'hull 6 i den', 'её отверстие 6', 'sein Loch 6')))
    way(70*s)
    peg(6.5, at(-6), 2780 if front else 3673)
    peg(6.5, at(FOOT))
    peg(6.5, at(TIE))
    stage(page+3, page+3, outer, """
Press a 3L beam onto the two lower black pins. Push a 3L axle with a yellow half bush from the inside through the top hole of the 7L beam. Press a long bent beam onto the axle with the cross hole of its long arm.
Trykk en 3L-bjelke på de to nederste svarte pinnene. Skyv en 3L-aksel med en gul halvbøssing fra innsiden gjennom det øverste hullet i 7L-bjelken. Trykk en lang bøyd bjelke på akselen med krysshullet i den lange armen.
Наденьте балку 3L на два нижних чёрных штифта. Проденьте изнутри ось 3L с жёлтой полувтулкой через верхнее отверстие балки 7L. На ось наденьте длинную изогнутую балку крестовым отверстием длинного плеча.
Drücke einen 3L-Träger auf die zwei unteren schwarzen Stifte. Schiebe eine 3L-Achse mit gelber Halbbuchse von innen durch das oberste Loch des 7L-Trägers. Drücke einen langen gebogenen Träger mit dem Kreuzloch seines langen Arms auf die Achse.
""")
    way(80*s)
    flat(f, 32523, B, 7*s, at((FOOT+TIE)/2), pitch=q['lean']+angle(TIE-FOOT, 1))
    flat(f, 32271, B, 7*s, q['ankle'], 'Zx', q['thigh'])
    way(-70*s)
    peg(6.25, q['ankle'], 4519)
    way(-110*s)
    place('32123a', Y, 5.25*s, q['ankle'].real, f*q['ankle'].imag, 'yz')
    if front:
        stage(page+4, page+4, inner, """
Turn the leg back. Push a blue axle pin, cross end first, into the end cross hole of the upper bent beam. Push a black pin into hole 5 from the axle. Push a red pin with stop from the outside through the hole at the bend.
Snu beinet tilbake. Skyv en blå akselpinne, kryssenden først, inn i krysshullet ytterst i den øvre bøyde bjelken. Skyv en svart pinne inn i hull 5 fra akselen. Skyv en rød pinne med stopp fra utsiden gjennom hullet i bøyen.
Поверните ногу обратно. В крайнее крестовое отверстие верхней изогнутой балки вставьте синий осевой штифт крестовым концом. В отверстие 5 от оси вставьте чёрный штифт. Красный штифт с упором проденьте снаружи через отверстие на изгибе.
Drehe das Bein zurück. Stecke einen blauen Achsstift, Kreuzende zuerst, in das äußerste Kreuzloch des oberen gebogenen Trägers. Stecke einen schwarzen Stift in Loch 5 von der Achse aus. Schiebe einen roten Stift mit Anschlag von außen durch das Loch an der Biegung.
""")
        way(-70*s)
        peg(6.5, q['lift'], 43093)
        peg(6.5, at(-4, 'ankle', thigh))
        way(80*s)
        peg(7, at(-6, 'ankle', thigh), 32054, -s)
        stage(page+5, page+5, inner, """
Press the white panel onto the red and the black pin from the inside. Its wide end points up and forward.
Trykk den hvite skjermen på den røde og den svarte pinnen fra innsiden. Den brede enden peker opp og fremover.
Изнутри наденьте белую панель на красный и чёрный штифты. Её широкий край смотрит вверх и вперёд.
Drücke die weiße Verkleidung von innen auf den roten und den schwarzen Stift. Ihr breites Ende zeigt nach oben und vorn.
""")
        way(-90*s)
        p = at(-5, 'ankle', thigh)
        place(61071 if s > 0 else 61070, W, 6*s, p.real, p.imag, 'xZ', pitch=q['thigh'])
        end = page+6
        stage(end, end, outer, """
Prepare a third long bent beam. Push a grey ball axle into the cross hole of its long arm, the ball outwards. Push a blue axle pin, cross end first, into the cross hole of its short arm and press the round hole of a 2L beam onto it.
Gjør klar en tredje lang bøyd bjelke. Skyv en grå kuleaksel inn i krysshullet i den lange armen med kulen utover. Skyv en blå akselpinne, kryssenden først, inn i krysshullet i den korte armen, og trykk det runde hullet i en 2L-bjelke på den.
Подготовьте третью длинную изогнутую балку. В крестовое отверстие длинного плеча вставьте серую ось с шариком, шариком наружу. В крестовое отверстие короткого плеча вставьте синий осевой штифт крестовым концом и наденьте на него круглым отверстием балку 2L.
Bereite einen dritten langen gebogenen Träger vor. Stecke eine graue Kugelachse in das Kreuzloch des langen Arms, die Kugel nach außen. Stecke einen blauen Achsstift, Kreuzende zuerst, in das Kreuzloch des kurzen Arms und drücke das runde Loch eines 2L-Trägers darauf.
""", BOX)
    else:
        end = page+4
        stage(end, end, outer, """
Prepare a third long bent beam. Push a grey ball axle into the cross hole of its long arm, the ball outwards. Push a black pin into the hole at the bend and press the round hole of a 2L beam onto it.
Gjør klar en tredje lang bøyd bjelke. Skyv en grå kuleaksel inn i krysshullet i den lange armen med kulen utover. Skyv en svart pinne inn i hullet i bøyen, og trykk det runde hullet i en 2L-bjelke på den.
Подготовьте третью длинную изогнутую балку. В крестовое отверстие длинного плеча вставьте серую ось с шариком, шариком наружу. В отверстие на изгибе вставьте чёрный штифт и наденьте на него круглым отверстием балку 2L.
Bereite einen dritten langen gebogenen Träger vor. Stecke eine graue Kugelachse in das Kreuzloch des langen Arms, die Kugel nach außen. Stecke einen schwarzen Stift in das Loch an der Biegung und drücke das runde Loch eines 2L-Trägers darauf.
""", BOX)
    flat(f, 32271, B, 7*s, q['toe'], 'Zx', q['shin'])
    way(70*s)
    peg(7.5, q['toe'], 2736, -s)
    joint = at(-WING if front else -6, 'toe', shin)
    way((50 if front else 60)*s)
    peg(7.5, joint, 43093 if front else 2780, -s)
    way(120*s)
    flat(f, 60483, B, 8*s, HINGE, pitch=angle(joint-HINGE, 1))
    if front:
        stage(end, end, outer, """
Press this arm onto the upper black pin of the leg, with the hole next to the ball. Both arms must swing easily.
Trykk denne armen på den øverste svarte pinnen på beinet med hullet ved siden av kulen. Begge armene skal svinge lett.
Наденьте это плечо отверстием рядом с шариком на верхний чёрный штифт ноги. Оба плеча должны легко качаться.
Drücke diesen Arm mit dem Loch neben der Kugel auf den oberen schwarzen Stift des Beins. Beide Arme müssen leicht schwingen.
""")
        dock(90*s)
    else:
        stage(end, end, outer, """
Press this arm onto the grey pin of the leg, with the hole next to the ball. Push a blue axle pin from the inside, cross end first, into the end cross hole of the other upper arm.
Trykk denne armen på den grå pinnen på beinet med hullet ved siden av kulen. Skyv en blå akselpinne fra innsiden, kryssenden først, inn i krysshullet ytterst i den andre øvre armen.
Наденьте это плечо отверстием рядом с шариком на серый штифт ноги. В крайнее крестовое отверстие другого верхнего плеча вставьте изнутри синий осевой штифт крестовым концом.
Drücke diesen Arm mit dem Loch neben der Kugel auf den grauen Stift des Beins. Stecke einen blauen Achsstift von innen, Kreuzende zuerst, in das äußerste Kreuzloch des anderen oberen Arms.
""")
        dock(90*s)
        way(-70*s)
        peg(6.5, q['lift'], 43093)
    whole = home
    begin(1)
    view = {(1, 1): RR, (1, -1): FR, (-1, 1): RL, (-1, -1): FL}[s, f]
    stage(end+1, end+1, view, words("""
Hang the leg on the {1} axle on the {0} side with the cross hole of its 2L beam. At the same time press the blue pin into the short arm of the L beam on that axle.
Heng beinet på den {1} akselen på {0} side med krysshullet i 2L-bjelken. Trykk samtidig den blå pinnen inn i den korte armen på L-bjelken på den akselen.
Наденьте ногу крестовым отверстием балки 2L на {1} ось с {0} стороны. Одновременно вставьте синий штифт в короткое плечо Г-образной балки на этой оси.
Hänge das Bein mit dem Kreuzloch des 2L-Trägers auf die {1} Achse der {0} Seite. Drücke gleichzeitig den blauen Stift in den kurzen Arm des L-Trägers auf dieser Achse.
""", SIDE[s], {1: ('front', 'fremre', 'переднюю', 'vordere'), -1: ('rear', 'bakre', 'заднюю', 'hintere')}[f]))
    dock(150*s, start=whole)
    stage(end+2, end+2, view, words("""
Snap the ball link onto the grey ball of the leg and the black ball of the {0} rocker. Turn the crank by hand through one full turn. The leg must move freely.
Klikk kulestaget på den grå kulen på beinet og den svarte kulen på den {0} vippen. Drei sveiven én hel runde for hånd. Beinet skal bevege seg fritt.
Защёлкните тягу на сером шарике ноги и чёрном шарике {0} рычага. Поверните кривошип рукой на полный оборот. Нога должна двигаться свободно.
Raste die Kugelstange auf der grauen Kugel des Beins und der schwarzen Kugel der {0} Schwinge ein. Drehe die Kurbel von Hand einmal ganz herum. Das Bein muss sich frei bewegen.
""", {1: ('inner', 'indre', 'внутреннего', 'inneren'), -1: ('outer', 'ytre', 'наружного', 'äußeren')}[f]))
    rod(s, f, q['pull'], q['toe'])


for s, p in ((1, 30), (-1, 48)):
    mechanism(s, p)
    leg(s, 1, p+2)
    leg(s, -1, p+11)

# Pages 66 to 73. The EV3, its rear frame and the leads.
stage(66, 66, RL, """
Push two red pins with stop, one hole deep, into the lower corner holes of a 5×7 frame. Stand the frame in front of the two T beams, the stops towards the head. Push the red pins home into the T beams.
Skyv to røde pinner med stopp ett hull inn i de nedre hjørnehullene på en 5×7-ramme. Sett rammen foran de to T-bjelkene med stoppene mot hodet. Skyv de røde pinnene helt inn i T-bjelkene.
Вставьте два красных штифта с упором на одно отверстие в нижние угловые отверстия рамы 5×7. Поставьте раму перед двумя Т-образными балками, упоры смотрят к голове. Вдвиньте красные штифты до конца в Т-образные балки.
Stecke zwei rote Stifte mit Anschlag ein Loch tief in die unteren Ecklöcher eines 5×7-Rahmens. Stelle den Rahmen vor die zwei T-Träger, die Anschläge zum Kopf. Schiebe die roten Stifte ganz in die T-Träger.
""")
way(y=-120)
place(64179, G, 0, -4, -10, 'xz')
for s in sides:
    pin(2*s, -1, -10, 'Z', 32054)
    PARKED[count()] = len(STEPS), (0, 0, 20)
for s in sides:
    arrow((2*s, -5.5, -10), (2*s, -1.8, -10))
behind([-.45, -1.1, 1], 60, only=True)
PULL[label()+'a'] = [(list(new()), (0, 0, 0))]
ARROWS[label()+'a'] = [[(40*s, -20, -90), (40*s, -20, -140)] for s in sides]

brick = None
stage(67, 67, [-1, -.5, -1], """
Press the EV3 onto the four upright pins of the long beams. The screen is at the head end, the sensor sockets face the grey frame.
Trykk EV3 på de fire stående pinnene på de lange bjelkene. Skjermen er i hodeenden, og sensorportene vender mot den grå rammen.
Наденьте EV3 на четыре вертикальных штифта длинных балок. Экран со стороны головы, разъёмы датчиков обращены к серой раме.
Drücke den EV3 auf die vier aufrechten Stifte der langen Träger. Das Display liegt auf der Kopfseite, die Sensoranschlüsse zeigen zum grauen Rahmen.
""")
way(y=-140)
place(95646, W, 0, -7, 0, 'xy')
brick = count()


def lead(page, eye, length, text, *points):
    """Plug in one cable. Its way is drawn as an arrow."""
    stage(page, page+(page == 69), eye, text)  # Page 70 only shows which way the robot walks.
    n = CABLES.setdefault(len(STEPS), {})
    n[length] = n.get(length, 0)+1
    move([brick])
    arrow(*points)


OUT, IN = 6.2, -6.2  # Sockets of the EV3 at the head and at the tail end.
for s, port, page in ((-1, 'B', 68), (1, 'C', 68)):
    lead(page, RL, '35 cm', words("""
Plug a 35 cm cable into port {0}. Lead it over the EV3 and down through the grey frame to the {1} large motor.
Koble en 35 cm-kabel til port {0}. Før den over EV3 og ned gjennom den grå rammen til den {1} store motoren.
Подключите кабель 35 см к порту {0}. Проведите его над EV3 и вниз через серую раму к {1} большому мотору.
Stecke ein 35-cm-Kabel in Anschluss {0}. Führe es über den EV3 und durch den grauen Rahmen hinunter zum {1} großen Motor.
""", (port,)*4, {1: ('right', 'høyre', 'правому', 'rechten'), -1: ('left', 'venstre', 'левому', 'linken')}[s]),
         (.8*s, -8, OUT), (.8*s, -11, OUT+2), (.8*s, -14.5, 2), (.8*s, -12, -6), (s, -6, -9), (1.5*s, -2, -13), (3*s, 1.8, -13.6))
lead(69, [-1, -.35, -.45], '25 cm', """
Plug a 25 cm cable into the touch sensor below the robot. Lead it out behind the left motor and up to port 1, the port nearest the USB side.
Koble en 25 cm-kabel til trykksensoren under roboten. Før den ut bak venstre motor og opp til port 1, porten nærmest USB-siden.
Подключите кабель 25 см к датчику касания под роботом. Выведите его за левым мотором и поднимите к порту 1, ближайшему к стороне USB.
Stecke ein 25-cm-Kabel in den Berührungssensor unter dem Roboter. Führe es hinter dem linken Motor heraus und hinauf zu Anschluss 1, der der USB-Seite am nächsten ist.
""", (0, 9.6, -5), (-.5, 11, -8), (-1, 9, -13), (-1.5, 2, -14.5), (-2, -4, -12), (-2.2, -7, -7))
lead(71, [-1, -.35, .8], '50 cm', """
Plug the 50 cm cable into port A. Lead it over the EV3, down behind the motors and forward under the belly. Leave the plug free under the front box, it belongs to the jaw motor.
Koble 50 cm-kabelen til port A. Før den over EV3, ned bak motorene og fremover under magen. La pluggen ligge ledig under frontkassen, den hører til kjevemotoren.
Подключите кабель 50 см к порту A. Проведите его над EV3, вниз за моторами и вперёд под брюхом. Штекер оставьте свободным под передней коробкой, он для мотора челюсти.
Stecke das 50-cm-Kabel in Anschluss A. Führe es über den EV3, hinter den Motoren hinunter und unter dem Bauch nach vorn. Lass den Stecker unter dem vorderen Kasten frei, er gehört zum Kiefermotor.
""", (-2.4, -8, OUT), (-2.4, -11, OUT+2), (-2.4, -14.5, 1), (-2, -11, -8), (-1.2, -2, -13.5), (-.8, 7, -13), (-1.2, 10.4, -6), (-1.2, 9, 0), (-.6, 4.5, 3))
for s, page in ((1, 72), (-1, 73)):
    stage(page, page, RL if s > 0 else RR, words("""
Push a black pin from the inside into the end of the short arm of a 2×4 L beam. Hold the L beam inside the {0} post of the grey frame, cross hole at the top, short arm at the bottom and pointing back. Push a red pin with stop from the outside through the post into hole 3 of the L beam.
Skyv en svart pinne fra innsiden inn i enden av den korte armen på en 2×4 L-bjelke. Hold L-bjelken innenfor den {0} stolpen i den grå rammen, med krysshullet øverst og den korte armen nederst og bakover. Skyv en rød pinne med stopp utenfra gjennom stolpen og inn i hull 3 i L-bjelken.
Вставьте изнутри чёрный штифт в конец короткого плеча Г-образной балки 2×4. Держите балку с внутренней стороны {0} стойки серой рамы, крестовым отверстием вверх, коротким плечом внизу и назад. Снаружи проденьте красный штифт с упором через стойку в отверстие 3 балки.
Stecke einen schwarzen Stift von innen in das Ende des kurzen Arms eines 2×4-L-Trägers. Halte den L-Träger innen an den {0} Pfosten des grauen Rahmens, das Kreuzloch oben, den kurzen Arm unten und nach hinten. Schiebe einen roten Stift mit Anschlag von außen durch den Pfosten in Loch 3 des L-Trägers.
""", SIDE[s]))
    place(32140, B, s, -6, -10, 'ZX')
    way(90*s)
    pin(2*s, -4, -10, outward(-s), 32054)
    way()
    pin(1.5*s, -3, -11)
    near(110)

# Pages 74 to 84. The tail.
stage(74, 74, RL, """
Hold a 4×4 bent beam between the two L beams, its bend at the top. Push a 9L axle from the right through the grey frame, both L beams and the bent beam. It sticks out equally on both sides.
Hold en 4×4 bøyd bjelke mellom de to L-bjelkene med bøyen øverst. Skyv en 9L-aksel fra høyre gjennom den grå rammen, begge L-bjelkene og den bøyde bjelken. Den stikker like langt ut på begge sider.
Держите между двумя Г-образными балками изогнутую балку 4×4 изгибом вверх. Проденьте справа ось 9L через серую раму, обе Г-образные балки и изогнутую балку. Она выступает одинаково с двух сторон.
Halte einen gebogenen 4×4-Träger zwischen die zwei L-Träger, die Biegung oben. Schiebe eine 9L-Achse von rechts durch den grauen Rahmen, beide L-Träger und den gebogenen Träger. Sie ragt auf beiden Seiten gleich weit heraus.
""")
place(32348, B, 0, -6, -10, 'yx')
way(230)
pin(0, -6, -10, 'x', 60485, G)
near(140)

# Each end of the 3L axle enters a 32054 bush. Its bore and the axle are coaxial.
stage(75, 75, RL, """
Build the red bridge on the table. Push a 3L axle through a red 1×2 cross block. Put the stop of a red pin on each axle end. Press a red 1×3 cross block onto each pin and push a blue axle pin, cross end first, into its lower cross hole.
Bygg den røde broen på bordet. Skyv en 3L-aksel gjennom en rød 1×2 kryssblokk. Sett stoppen på en rød pinne på hver akselende. Trykk en rød 1×3 kryssblokk på hver pinne og skyv en blå akselpinne, kryssenden først, inn i det nedre krysshullet.
Соберите на столе красный мостик. Проденьте ось 3L через красный переходник 1×2. На каждый конец оси наденьте красный штифт стороной с упором. На каждый штифт наденьте красный переходник 1×3, в его нижнее крестовое отверстие вставьте синий осевой штифт крестовым концом.
Baue die rote Brücke auf dem Tisch. Schiebe eine 3L-Achse durch einen roten 1×2-Kreuzblock. Stecke auf jedes Achsende den Anschlag eines roten Stifts. Drücke auf jeden Stift einen roten 1×3-Kreuzblock und stecke einen blauen Achsstift, Kreuzende zuerst, in sein unteres Kreuzloch.
""", BOX)
place(6536, R, 0, -7, -11, 'xZ')
way(-54)
pin(0, -7, -11, 'x', 4519, G)
for s in sides:
    way((130 if s < 0 else 80)*s)
    pin(2*s, -7, -11, outward(s), 32054)
    way((200 if s < 0 else 150)*s)
    place(42003, R, 2*s, -6, -11, 'zY')
    way((200 if s < 0 else 150)*s, 0, 60)
    pin(2*s, -5, -10.5, 'Z', 43093)
stage(75, 75, RL, """
Press the two blue pins from behind into the posts of the grey frame, into hole 3 from the top. The red bridge lies behind the top of the frame.
Trykk de to blå pinnene bakfra inn i stolpene på den grå rammen, i hull 3 ovenfra. Den røde broen ligger bak toppen av rammen.
Вставьте сзади два синих штифта в стойки серой рамы, в отверстие 3 сверху. Красный мостик находится за верхом рамы.
Drücke die zwei blauen Stifte von hinten in die Pfosten des grauen Rahmens, in Loch 3 von oben. Die rote Brücke liegt hinter der Oberseite des Rahmens.
""")
dock(z=-120)
near(140)

# The tail hangs from the two black pins behind the rear frame. Its middle beam ends one hole past the bent beam,
# where the short panels hold both. That closes the triangle and fixes the angle. h counts holes down, v holes out.
HIP, LOCK = -3-11j, -2.8-15.4j
HOCK = meet(HIP, 14, LOCK, 12, 1)
tail, middle = (degrees(phase(HOCK-p)) for p in (HIP, LOCK))


def low(h, v=0):
    p = HIP + (h - v*1j)*rect(1, radians(tail))
    return p.real, p.imag


def mid(h):
    p = LOCK + h*rect(1, radians(middle))
    return p.real, p.imag


stage(76, 76, RR, """
Prepare a 13L beam for the right side of the tail. Push long blue pins, short end first, from the left into holes 3 and 5 from the top. Push black pins from the left into holes 10 and 13.
Gjør klar en 13L-bjelke til høyre side av halen. Skyv lange blå pinner, den korte enden først, fra venstre inn i hull 3 og 5 ovenfra. Skyv svarte pinner fra venstre inn i hull 10 og 13.
Подготовьте балку 13L для правой стороны хвоста. Слева вставьте длинные синие штифты коротким концом в отверстия 3 и 5 сверху. Слева вставьте чёрные штифты в отверстия 10 и 13.
Bereite einen 13L-Träger für die rechte Seite des Schwanzes vor. Stecke lange blaue Stifte, kurzes Ende zuerst, von links in Loch 3 und 5 von oben. Stecke schwarze Stifte von links in Loch 10 und 13.
""", BOX)
beam(13, 2, *low(6), 'y', pitch=tail)
way(-80)
for h in (2, 4):
    pin(2, *low(h), 'x', 6558)
for h in (9, 12):
    pin(1.5, *low(h))
stage(76, 76, RR, """
Press hole 1 of the beam onto the black pin behind the right post of the grey frame. The beam hangs down and back.
Trykk hull 1 i bjelken på den svarte pinnen bak den høyre stolpen på den grå rammen. Bjelken henger ned og bakover.
Наденьте балку отверстием 1 на чёрный штифт за правой стойкой серой рамы. Балка свисает вниз и назад.
Drücke Loch 1 des Trägers auf den schwarzen Stift hinter dem rechten Pfosten des grauen Rahmens. Der Träger hängt nach unten und hinten.
""")
dock(110)
near(140)

stage(77, 77, RR, """
Press a 5L beam onto each side of a grey block with four pins, with holes 2 and 4.
Trykk en 5L-bjelke på hver side av en grå blokk med fire pinner, med hull 2 og 4.
Наденьте с двух сторон серого блока с четырьмя штифтами по балке 5L отверстиями 2 и 4.
Drücke auf jede Seite eines grauen Blocks mit vier Stiften einen 5L-Träger, mit Loch 2 und 4.
""", BOX)
place(48989, G, 0, *low(4), 'zy', pitch=tail)
for s in sides:
    way(70*s)
    beam(5, s, *low(4), 'y', pitch=tail)
stage(77, 77, RR, """
Press this unit from the left onto the two long blue pins, with holes 1 and 3 of the 5L beam. Keep the cables in front of it.
Trykk denne enheten fra venstre på de to lange blå pinnene, med hull 1 og 3 i 5L-bjelken. Hold kablene foran den.
Наденьте этот узел слева на два длинных синих штифта отверстиями 1 и 3 балки 5L. Кабели проходят перед ним.
Drücke diese Einheit von links auf die zwei langen blauen Stifte, mit Loch 1 und 3 des 5L-Trägers. Halte die Kabel davor.
""")
dock(-110)
near(140)

SLOT = 3 - sqrt(3.5)
stage(78, 78, RR, """
Build the tail tip. Take a double-bent beam. Push a 5L axle through its upper end cross hole, a long blue pin through hole 7 at the first bend and a 3L axle through its lower end cross hole.
Bygg haletuppen. Ta en dobbeltbøyd bjelke. Skyv en 5L-aksel gjennom det øvre krysshullet ytterst, en lang blå pinne gjennom hull 7 ved den første bøyen og en 3L-aksel gjennom det nedre krysshullet ytterst.
Соберите кончик хвоста. Возьмите балку с двумя изгибами. Проденьте ось 5L через верхнее крайнее крестовое отверстие, длинный синий штифт через отверстие 7 у первого изгиба и ось 3L через нижнее крайнее крестовое отверстие.
Baue die Schwanzspitze. Nimm einen doppelt gebogenen Träger. Schiebe eine 5L-Achse durch das obere äußere Kreuzloch, einen langen blauen Stift durch Loch 7 an der ersten Biegung und eine 3L-Achse durch das untere äußere Kreuzloch.
""", BOX)
place(32009, B, -1, *low(16), 'ZX', pitch=tail)
way(110)
pin(0, *low(8), 'x', 32073, G)
pin(0, *low(14), 'x', 6558)
pin(0, *low(16, 4), 'x', 4519, G)

stage(78, 78, RR, """
Slide a red bush onto the 5L axle. Hang the end hole of a 13L beam on the blue pin. Push a long blue pin through the end hole of a 7L beam. Put hole 4 of the 7L beam on the 3L axle and the blue pin into the slot between the bends.
Skyv en rød bøssing på 5L-akselen. Heng endehullet i en 13L-bjelke på den blå pinnen. Skyv en lang blå pinne gjennom endehullet i en 7L-bjelke. Sett hull 4 i 7L-bjelken på 3L-akselen og den blå pinnen inn i sporet mellom bøyene.
Наденьте красную втулку на ось 5L. Наденьте балку 13L крайним отверстием на синий штифт. Проденьте длинный синий штифт через крайнее отверстие балки 7L. Наденьте балку 7L отверстием 4 на ось 3L, а синий штифт вставьте в прорезь между изгибами.
Schiebe eine rote Buchse auf die 5L-Achse. Hänge das Endloch eines 13L-Trägers auf den blauen Stift. Schiebe einen langen blauen Stift durch das Endloch eines 7L-Trägers. Setze Loch 4 des 7L-Trägers auf die 3L-Achse und den blauen Stift in den Schlitz zwischen den Biegungen.
""", MORE)
way(130)
place(3713, R, 0, *low(8), 'yz')
way(80)
beam(13, 0, *mid(6), 'y', pitch=middle)
way(190)
beam(7, 0, *low(16, 4), 'y', pitch=tail-degrees(phase(2-SLOT + (4-SLOT)*1j)))
way(110)
pin(0, *low(14+SLOT, SLOT), 'x', 6558)

stage(78, 78, RR, """
Close the tip with a second double-bent beam. It goes onto both axles and both blue pins.
Lukk tuppen med en ny dobbeltbøyd bjelke. Den går på begge akslene og begge de blå pinnene.
Закройте кончик второй балкой с двумя изгибами. Она надевается на обе оси и оба синих штифта.
Schließe die Spitze mit einem zweiten doppelt gebogenen Träger. Er kommt auf beide Achsen und beide blauen Stifte.
""", MORE)
way(100)
place(32009, B, 1, *low(16), 'ZX', pitch=tail)

stage(78, 78, RR, """
Press the tip from the left onto the right tail beam. The 5L axle goes into hole 9, the two black pins into the double-bent beam. The free 13L beam stands up behind the grey block.
Trykk tuppen fra venstre på den høyre halebjelken. 5L-akselen går inn i hull 9, og de to svarte pinnene går inn i den dobbeltbøyde bjelken. Den løse 13L-bjelken står opp bak den grå blokken.
Наденьте кончик слева на правую балку хвоста. Ось 5L входит в отверстие 9, два чёрных штифта входят в балку с двумя изгибами. Свободная балка 13L стоит за серым блоком.
Drücke die Spitze von links auf den rechten Schwanzträger. Die 5L-Achse kommt in Loch 9, die zwei schwarzen Stifte kommen in den doppelt gebogenen Träger. Der freie 13L-Träger steht hinter dem grauen Block nach oben.
""")
dock(-130, start=len(STEPS)-3)
near(110)

stage(79, 79, RL, """
Push two long blue pins, short end first, into holes 1 and 3 of the left 5L beam. Push black pins into holes 2 and 5 of the left double-bent beam.
Skyv to lange blå pinner, den korte enden først, inn i hull 1 og 3 i den venstre 5L-bjelken. Skyv svarte pinner inn i hull 2 og 5 i den venstre dobbeltbøyde bjelken.
Вставьте два длинных синих штифта коротким концом в отверстия 1 и 3 левой балки 5L. Вставьте чёрные штифты в отверстия 2 и 5 левой балки с двумя изгибами.
Stecke zwei lange blaue Stifte, kurzes Ende zuerst, in Loch 1 und 3 des linken 5L-Trägers. Stecke schwarze Stifte in Loch 2 und 5 des linken doppelt gebogenen Trägers.
""")
way(-90)
for h in (2, 4):
    pin(-2, *low(h), 'X', 6558)
for h in (9, 12):
    pin(-1.5, *low(h))
near(110)

stage(80, 80, RL, """
Close the left side with a second 13L beam. Hole 1 goes onto the black pin behind the grey frame, holes 3, 5, 10 and 13 onto the pins and hole 9 onto the axle.
Lukk venstre side med en ny 13L-bjelke. Hull 1 går på den svarte pinnen bak den grå rammen, hull 3, 5, 10 og 13 på pinnene og hull 9 på akselen.
Закройте левую сторону второй балкой 13L. Отверстие 1 надевается на чёрный штифт за серой рамой, отверстия 3, 5, 10 и 13 на штифты, отверстие 9 на ось.
Schließe die linke Seite mit einem zweiten 13L-Träger. Loch 1 kommt auf den schwarzen Stift hinter dem grauen Rahmen, Loch 3, 5, 10 und 13 auf die Stifte und Loch 9 auf die Achse.
""")
way(-120)
beam(13, -2, *low(6), 'y', pitch=tail)
near(110)

stage(81, 81, RL, """
Press a long white panel onto the two long blue pins on each side of the tail. The tips point down.
Trykk et langt hvitt panel på de to lange blå pinnene på hver side av halen. Spissene peker ned.
С каждой стороны хвоста наденьте длинную белую панель на два длинных синих штифта. Острые концы смотрят вниз.
Drücke auf jeder Seite des Schwanzes eine lange weiße Verkleidung auf die zwei langen blauen Stifte. Die Spitzen zeigen nach unten.
""")
for s in sides:
    way(110*s)
    place(64681 if s > 0 else 64393, W, 3*s, *low(0), 'ZX' if s > 0 else 'zx', pitch=tail)
near(110)
behind(RR, 110)

stage(82, 82, RL, """
Push a 3L axle through the lower end hole of the bent beam and a long blue pin through the hole above it. Push long blue pins through holes 1, 4 and 6 from the top of the middle 13L beam. All stick out equally on both sides.
Skyv en 3L-aksel gjennom det nederste endehullet i den bøyde bjelken og en lang blå pinne gjennom hullet over. Skyv lange blå pinner gjennom hull 1, 4 og 6 ovenfra i den midterste 13L-bjelken. Alle stikker like langt ut på begge sider.
Проденьте ось 3L через нижнее крайнее отверстие изогнутой балки, а длинный синий штифт через отверстие над ней. Проденьте длинные синие штифты через отверстия 1, 4 и 6 сверху в средней балке 13L. Все выступают одинаково с двух сторон.
Schiebe eine 3L-Achse durch das unterste Endloch des gebogenen Trägers und einen langen blauen Stift durch das Loch darüber. Schiebe lange blaue Stifte durch Loch 1, 4 und 6 von oben des mittleren 13L-Trägers. Alle ragen auf beiden Seiten gleich weit heraus.
""")
way(-120)
pin(0, -3.6, -14.8, 'x', 4519, G)
pin(0, -4.4, -14.2, 'x', 6558)
for h in (0, 3, 5):
    pin(0, *mid(h), 'x', 6558)
near(90)

stage(83, 83, RL, """
Press long white panels from both sides onto the two lower long pins of the middle beam. The tips point down.
Trykk lange hvite paneler fra begge sider på de to nederste lange pinnene i den midterste bjelken. Spissene peker ned.
С двух сторон наденьте длинные белые панели на два нижних длинных штифта средней балки. Острые концы смотрят вниз.
Drücke lange weiße Verkleidungen von beiden Seiten auf die zwei unteren langen Stifte des mittleren Trägers. Die Spitzen zeigen nach unten.
""")
for s in sides:
    way(110*s)
    place(64681 if s > 0 else 64393, W, s, *mid(1), 'ZX' if s > 0 else 'zx', pitch=middle)
near(110)
behind([1, -1.1, -1], 110)

stage(84, 84, RL, """
Press short white panels from both sides onto the 3L axle and the two pins beside it. They lock the middle beam to the bent beam and overlap the long panels.
Trykk korte hvite paneler fra begge sider på 3L-akselen og de to pinnene ved siden av. De låser den midterste bjelken til den bøyde bjelken og overlapper de lange panelene.
С двух сторон наденьте короткие белые панели на ось 3L и два соседних штифта. Они скрепляют среднюю балку с изогнутой и перекрывают длинные панели.
Drücke kurze weiße Verkleidungen von beiden Seiten auf die 3L-Achse und die zwei Stifte daneben. Sie verbinden den mittleren Träger mit dem gebogenen Träger und überlappen die langen Verkleidungen.
""")
for s in sides:
    way(110*s)
    place(64683 if s > 0 else 64391, W, s, -6, -13, 'ZX' if s > 0 else 'zx', pitch=-degrees(phase(4+3j)))
near(110)
behind([1, -1.1, -1], 110)


# Pages 85 to 92. The white flanks beside the EV3. The long pins start in the short panel on the left
# and in the long panel on the right, as pages 88 and 92 show.
WORDS = {-1: ['short', 'long', 'korte', 'lange', 'короткую', 'длинную', 'kurze', 'lange'],
         1: ['long', 'short', 'lange', 'korte', 'длинную', 'короткую', 'lange', 'kurze']}


def flank(s, page):
    view = RL if s < 0 else FR
    if s < 0:
        stage(page, page, view, """
Slide the cross hole of a red 1×2 cross block onto the left end of the 9L axle. Push three black pins into the left side of the EV3. Push two blue axle pins, round end first, into the two outer holes on top of the grey frame.
Skyv krysshullet i en rød 1×2 kryssblokk på den venstre enden av 9L-akselen. Skyv tre svarte pinner inn i venstre side av EV3. Skyv to blå akselpinner, den runde enden først, ned i de to ytterste hullene på toppen av den grå rammen.
Наденьте красный переходник 1×2 крестовым отверстием на левый конец оси 9L. Вставьте три чёрных штифта в левый бок EV3. В два крайних отверстия на верху серой рамы вставьте круглым концом два синих осевых штифта.
Schiebe das Kreuzloch eines roten 1×2-Kreuzblocks auf das linke Ende der 9L-Achse. Stecke drei schwarze Stifte in die linke Seite des EV3. Stecke zwei blaue Achsstifte, rundes Ende zuerst, in die zwei äußeren Löcher oben im grauen Rahmen.
""")
    else:
        stage(page, page, view, """
Do the same on the right side of the EV3. Slide a red 1×2 cross block onto the 9L axle and push three black pins into the EV3.
Gjør det samme på høyre side av EV3. Skyv en rød 1×2 kryssblokk på 9L-akselen og tre svarte pinner inn i EV3.
То же сделайте справа от EV3. Наденьте красный переходник 1×2 на ось 9L и вставьте в EV3 три чёрных штифта.
Mache dasselbe auf der rechten Seite des EV3. Schiebe einen roten 1×2-Kreuzblock auf die 9L-Achse und stecke drei schwarze Stifte in den EV3.
""")
    # Two top pegs take the panels. The lower rear peg takes the short rail.
    way(80*s)
    place(6536, R, 3*s, -6, -10, 'xz')
    for y, z in [(-6, -4), (-7, -2), (-7, 2)]:
        pin(4.5*s, y, z)
    if s < 0:
        way(y=-70)
        for x in sides:
            pin(x, -7.5, -10, 'Y', 43093)
    near(110)
    if s < 0:
        stage(page+1, page+1, view, """
Slide a red 3L cross block onto the end of the 9L axle. Push a blue axle pin, cross end first, into its front end. Put a white tooth on each blue pin on top of the frame, the tips pointing back.
Skyv en rød 3L-kryssblokk på enden av 9L-akselen. Skyv en blå akselpinne, kryssenden først, inn i den fremre enden. Sett en hvit tann på hver blå pinne på toppen av rammen med spissene bakover.
Наденьте красный переходник 3L на конец оси 9L. В его передний конец вставьте синий осевой штифт крестовым концом. На каждый синий штифт на верху рамы наденьте белый зуб остриём назад.
Schiebe einen roten 3L-Kreuzblock auf das Ende der 9L-Achse. Stecke einen blauen Achsstift, Kreuzende zuerst, in sein vorderes Ende. Setze auf jeden blauen Stift oben am Rahmen einen weißen Zahn, die Spitzen nach hinten.
""")
    else:
        stage(page+1, page+1, view, """
Slide a red 3L cross block onto the end of the 9L axle. Push a blue axle pin, cross end first, into its front end.
Skyv en rød 3L-kryssblokk på enden av 9L-akselen. Skyv en blå akselpinne, kryssenden først, inn i den fremre enden.
Наденьте красный переходник 3L на конец оси 9L. В его передний конец вставьте синий осевой штифт крестовым концом.
Schiebe einen roten 3L-Kreuzblock auf das Ende der 9L-Achse. Stecke einen blauen Achsstift, Kreuzende zuerst, in sein vorderes Ende.
""")
    way(80*s)
    place(32184, R, 4*s, -6, -9, 'xZ')
    way(140*s)
    pin(4.5*s, -6, -8, outward(-s), 43093)
    if s < 0:
        way(y=-70)
        for x in sides:
            place(41669, W, x, -8, -10, 'xy', yaw=17*x)
    near(110)
    stage(page+2, page+2, view, """
Press a 5L beam onto the blue pin and the lowest black pin in the EV3.
Trykk en 5L-bjelke på den blå pinnen og den nederste svarte pinnen i EV3.
Наденьте балку 5L на синий штифт и нижний чёрный штифт в EV3.
Drücke einen 5L-Träger auf den blauen Stift und den untersten schwarzen Stift im EV3.
""")
    way(90*s)
    beam(5, 5*s, -6, -6)
    near(110)
    stage(page+3, page+3, view, """
Build the flank on the table. Push two long blue pins, short end first, into the {0} white panel. Slide the red 1×3 cross block and the {1} panel onto them. Fix a red tooth outside the joint with a red 2L axle.
Bygg flanken på bordet. Skyv to lange blå pinner, den korte enden først, inn i det {2} hvite panelet. Skyv den røde 1×3 kryssblokken og det {3} panelet på dem. Fest en rød tann utenpå skjøten med en rød 2L-aksel.
Соберите боковину на столе. Вставьте два длинных синих штифта коротким концом в {4} белую панель. Наденьте на них красный переходник 1×3 и {5} панель. Снаружи на стыке закрепите красный зуб красной осью 2L.
Baue die Flanke auf dem Tisch. Stecke zwei lange blaue Stifte, kurzes Ende zuerst, in die {6} weiße Verkleidung. Schiebe den roten 1×3-Kreuzblock und die {7} Verkleidung darauf. Befestige außen am Stoß einen roten Zahn mit einer roten 2L-Achse.
""".format(*WORDS[s]), BOX)
    place(42003, R, 5*s, -6, 0, 'XY')
    way(z=-70*s)
    for y in (-7, -6):
        pin(5*s, y, 0, 'Z' if s < 0 else 'z', 6558)
    way(z=150 if s < 0 else 90)
    place(64391 if s < 0 else 64683, W, 6*s, -5, 1, 'xy')
    way(z=-90 if s < 0 else -150)
    place(64681 if s < 0 else 64393, W, 6*s, -5, -1, 'Xy')
    way(70*s)
    pin(5.5*s, -5, 0, 'x', 32062, R)
    way(120*s)
    place(41669, R, 6*s, -5, 0, 'ZX' if s > 0 else 'zx')
    stage(page+3, page+3, view, """
Press the flank onto the two upper black pins in the EV3. The long tip points to the tail.
Trykk flanken på de to øvre svarte pinnene i EV3. Den lange spissen peker mot halen.
Наденьте боковину на два верхних чёрных штифта в EV3. Длинный острый конец смотрит к хвосту.
Drücke die Flanke auf die zwei oberen schwarzen Stifte im EV3. Die lange Spitze zeigt zum Schwanz.
""")
    dock(120*s)
    near(110)


flank(-1, 85)
flank(1, 89)
body = count()

# Pages 93 to 121. The head is built around the medium motor. The gears meet at the crossing of their shafts, y 3 and z 13.
begin()
stage(93, 93, FR, """
Build the head on the table, the ears of the medium motor up. Push blue axle pins, cross end first, into the two outer cross holes of the black fork. Press the round ends into the motor, beside the red hub.
Bygg hodet på bordet med ørene på den mellomstore motoren opp. Skyv blå akselpinner, kryssenden først, inn i de to ytre krysshullene i den svarte gaffelen. Trykk de runde endene inn i motoren, på hver side av det røde navet.
Соберите голову на столе, проушины среднего мотора вверху. В два крайних крестовых отверстия чёрной вилки вставьте синие осевые штифты крестовым концом. Круглые концы вставьте в мотор по бокам от красной ступицы.
Baue den Kopf auf dem Tisch, die Ohren des mittleren Motors oben. Stecke blaue Achsstifte, Kreuzende zuerst, in die zwei äußeren Kreuzlöcher der schwarzen Gabel. Drücke die runden Enden neben der roten Nabe in den Motor.
""")
place(99455, W, 0, 3, 10.5, 'xY')
way(z=110)
place(87408, B, 0, 3, 10.5, 'yZ')
way(z=60)
for s in sides:
    pin(s, 3, 10.5, 'z', 43093)

stage(94, 94, FR, """
Push a 3L axle through the fork into the red hub. Slide on the small tan bevel gear, teeth forward, and a yellow half bush.
Skyv en 3L-aksel gjennom gaffelen inn i det røde navet. Skyv på det lille beige koniske tannhjulet med tennene fremover og en gul halvbøssing.
Проденьте ось 3L через вилку в красную ступицу. Наденьте малую бежевую коническую шестерню зубьями вперёд и жёлтую полувтулку.
Schiebe eine 3L-Achse durch die Gabel in die rote Nabe. Schiebe das kleine beige Kegelrad, Zähne nach vorn, und eine gelbe Halbbuchse auf.
""")
way(z=70)
pin(0, 3, 11, 'z', 4519, G)
way(z=130)
place(6589, T, 0, 3, 11.65)
way(z=165)
place('32123a', Y, 0, 3, 12.25)
near(100)

stage(95, 95, FR, """
Hold a yellow half bush inside the right cheek of the fork. Push a 5L axle from the right through the cheek and the bush, no further.
Hold en gul halvbøssing innenfor det høyre kinnet på gaffelen. Skyv en 5L-aksel fra høyre gjennom kinnet og bøssingen, ikke lenger.
Держите жёлтую полувтулку у правой щеки вилки изнутри. Проденьте справа ось 5L через щеку и втулку, но не дальше.
Halte eine gelbe Halbbuchse innen an die rechte Wange der Gabel. Schiebe eine 5L-Achse von rechts durch Wange und Buchse, nicht weiter.
""")
place('32123a', Y, .75, 3, 13, 'yz')
way(70)
pin(0, 3, 13, 'x', 32073, G)
jaw_axle = count()
PARKED[jaw_axle] = len(STEPS)+2, (60, 0, 0)
near(100)

JAW = 5


def jaw(x, up, out, *rest, turn=0):
    """Place a part of the lower jaw, counted in holes up and out from its shaft."""
    p = 3+13j + (out*1j - up)*rect(1, radians(JAW))
    place(*rest[:2], x, p.real, p.imag, *rest[2:], pitch=turn+JAW)


stage(96, 96, FR, """
Bring the long bent beam, the lower jaw, into the fork from the front, bend up. Push the axle on through the cross hole at its end.
Før den lange bøyde bjelken, underkjeven, inn i gaffelen forfra med bøyen opp. Skyv akselen videre gjennom krysshullet i enden av den.
Введите в вилку спереди длинную изогнутую балку, нижнюю челюсть, изгибом вверх. Вдвиньте ось дальше через крестовое отверстие на её конце.
Führe den langen gebogenen Träger, den Unterkiefer, von vorn in die Gabel, die Biegung nach oben. Schiebe die Achse weiter durch das Kreuzloch an seinem Ende.
""")
way(z=90)
jaw(0, 0, 0, 32271, B, 'Yx')
arrow((0, 3, 17), (0, 3, 13.8))
arrow((7.6, 3, 13), (5.7, 3, 13))
near(100)

stage(97, 97, FR, """
Put the larger tan gear between the jaw and the left cheek, its teeth in the small gear. Push the axle home through the gear and the left cheek. The jaw must turn with the gear.
Sett det større beige tannhjulet mellom kjeven og det venstre kinnet med tennene i det lille tannhjulet. Skyv akselen helt inn gjennom tannhjulet og det venstre kinnet. Kjeven skal følge tannhjulet rundt.
Поставьте большую бежевую шестерню между челюстью и левой щекой так, чтобы её зубья вошли в малую шестерню. Вдвиньте ось до конца через шестерню и левую щеку. Челюсть должна поворачиваться вместе с шестернёй.
Setze das größere beige Zahnrad zwischen Kiefer und linke Wange, die Zähne im kleinen Zahnrad. Schiebe die Achse ganz durch das Zahnrad und die linke Wange. Der Kiefer muss sich mit dem Zahnrad drehen.
""")
way(y=-80)
place('32198a', T, -.85, 3, 13, 'Yz')
arrow((-.85, .7, 13), (-.85, 1.9, 13))
arrow((8, 3, 13), (5.7, 3, 13))
near(100)

stage(98, 98, FR, """
Press a red 3L cross block onto each end of the axle. Both point forward along the jaw.
Trykk en rød 3L-kryssblokk på hver ende av akselen. Begge peker fremover langs kjeven.
На каждый конец оси наденьте красный переходник 3L. Оба смотрят вперёд вдоль челюсти.
Drücke auf jedes Ende der Achse einen roten 3L-Kreuzblock. Beide zeigen nach vorn, am Kiefer entlang.
""")
for s in sides:
    way(80*s)
    jaw(2*s, 0, 1, 32184, R, 'xz')
near(100)

stage(99, 99, FR, """
Hold a red 3L cross block on each side of the jaw. Push a 5L axle through hole 5 of the jaw and a 3L axle through hole 7 at the bend. Both go through the end holes of the red blocks.
Hold en rød 3L-kryssblokk på hver side av kjeven. Skyv en 5L-aksel gjennom hull 5 i kjeven og en 3L-aksel gjennom hull 7 ved bøyen. Begge går gjennom endehullene i de røde blokkene.
Держите с каждой стороны челюсти по красному переходнику 3L. Проденьте ось 5L через отверстие 5 челюсти, а ось 3L через отверстие 7 у изгиба. Обе проходят через крайние отверстия красных переходников.
Halte auf jede Seite des Kiefers einen roten 3L-Kreuzblock. Schiebe eine 5L-Achse durch Loch 5 des Kiefers und eine 3L-Achse durch Loch 7 an der Biegung. Beide gehen durch die Endlöcher der roten Blöcke.
""")
for s in sides:
    way(60*s)
    jaw(s, 0, 5, 32184, R, 'xz')
way(190)
jaw(0, 0, 4, 32073, G, 'xy')
way(170)
jaw(0, 0, 6, 4519, G, 'xy')
near(100)

stage(100, 100, FR, """
Press a red tooth onto each end of the 5L axle, tips forward. Push black pins from above into the middle holes of the inner red blocks. Push a 3L axle through the cross hole at the tip of the jaw.
Trykk en rød tann på hver ende av 5L-akselen med spissene fremover. Skyv svarte pinner ovenfra ned i midthullene på de indre røde blokkene. Skyv en 3L-aksel gjennom krysshullet i spissen av kjeven.
На каждый конец оси 5L наденьте красный зуб остриём вперёд. Сверху вставьте чёрные штифты в средние отверстия внутренних красных переходников. Проденьте ось 3L через крестовое отверстие на конце челюсти.
Drücke auf jedes Ende der 5L-Achse einen roten Zahn, die Spitzen nach vorn. Stecke schwarze Stifte von oben in die mittleren Löcher der inneren roten Blöcke. Schiebe eine 3L-Achse durch das Kreuzloch an der Kieferspitze.
""")
for s in sides:
    way(80*s)
    jaw(2*s, 0, 4, 41669, R, 'YX' if s > 0 else 'yx')
way(*tilted(JAW, up=60))
for s in sides:
    jaw(s, .5, 5, 2780, B, 'yx')
way(110)
jaw(0, 1.6, 7.2, 4519, G, 'xy')
near(100)

BITE = degrees(phase(.8+.6j))
stage(101, 101, FR, """
Push a black ball pin into the round hole of each red 1×2 cross block. Press the blocks onto the ends of the front axle, the balls pointing up and back.
Skyv en svart kulepinne inn i det runde hullet i hver røde 1×2 kryssblokk. Trykk blokkene på endene av den fremre akselen med kulene opp og bakover.
Вставьте чёрный штифт с шариком в круглое отверстие каждого красного переходника 1×2. Наденьте переходники на концы передней оси шариками вверх и назад.
Stecke einen schwarzen Kugelstift in das runde Loch jedes roten 1×2-Kreuzblocks. Drücke die Blöcke auf die Enden der vorderen Achse, die Kugeln nach oben und hinten.
""")
for s in sides:
    way(80*s)
    jaw(s, 1.6, 7.2, 6536, R, 'xy', turn=degrees(phase(.8-.6j)))
    back = tilted(JAW-BITE, out=-50)
    way(80*s, *back[1:])
    jaw(s, 1.1, 6.2, 6628, B, 'zy', turn=-BITE)
near(100)

stage(102, 102, FR, """
Push two black pins into the bar of each black T beam from the inner side and one into the end of its stem from the outer side. Press the T beams onto the motor, stems forward along the fork.
Skyv to svarte pinner inn i tverrstykket på hver svarte T-bjelke fra innsiden og én inn i enden av stammen fra utsiden. Trykk T-bjelkene på motoren med stammene fremover langs gaffelen.
В перекладину каждой чёрной Т-образной балки вставьте изнутри два чёрных штифта, а в конец ножки снаружи один. Наденьте балки на мотор ножками вперёд вдоль вилки.
Stecke von innen zwei schwarze Stifte in den Querbalken jedes schwarzen T-Trägers und von außen einen in das Ende seines Stiels. Drücke die T-Träger an den Motor, die Stiele nach vorn an der Gabel entlang.
""")
for s in sides:
    far = 50 if s < 0 else 0  # The motor hides the arrows close to its left side.
    way((145+far)*s)
    place(60484, B, 2*s, 3, 12, 'yx')
    way((50+far)*s)
    for y in (2, 4):
        pin(1.5*s, y, 10)
    way((195+far)*s)
    pin(2.5*s, 3, 12)

stage(103, 103, FR, """
Hold the grey cross block between the ears of the motor. Push a 5L axle through the middle cross holes of the ears and the block. Push a long blue pin, long end first, from the front into the middle hole of the block.
Hold den grå kryssblokken mellom ørene på motoren. Skyv en 5L-aksel gjennom de midterste krysshullene i ørene og blokken. Skyv en lang blå pinne, den lange enden først, forfra inn i det midterste hullet i blokken.
Держите серый переходник между проушинами мотора. Проденьте ось 5L через средние крестовые отверстия проушин и переходник. Спереди вставьте длинный синий штифт длинным концом в среднее отверстие переходника.
Halte den grauen Kreuzblock zwischen die Ohren des Motors. Schiebe eine 5L-Achse durch die mittleren Kreuzlöcher der Ohren und den Block. Stecke einen langen blauen Stift, langes Ende zuerst, von vorn in das mittlere Loch des Blocks.
""")
place(63869, G, 0, 1, 8, 'xY')
way(150)
pin(0, 1, 8, 'x', 32073, G)
way(z=80)
pin(0, 0, 8, 'Z', 6558)

stage(104, 104, FR, """
Put a red 1×3 cross block behind the grey block and a red 3L cross block in front of it, both upright on the blue pin. Push a 3L axle through the ears and the lower cross hole of each red block.
Sett en rød 1×3 kryssblokk bak den grå blokken og en rød 3L-kryssblokk foran den, begge på høykant på den blå pinnen. Skyv en 3L-aksel gjennom ørene og det nedre krysshullet i hver røde blokk.
На синий штифт наденьте вертикально красный переходник 1×3 сзади серого блока и красный переходник 3L спереди. Проденьте ось 3L через проушины и нижнее крестовое отверстие каждого красного переходника.
Setze einen roten 1×3-Kreuzblock hinter den grauen Block und einen roten 3L-Kreuzblock davor, beide aufrecht auf den blauen Stift. Schiebe je eine 3L-Achse durch die Ohren und das untere Kreuzloch jedes roten Blocks.
""")
place(42003, R, 0, 0, 7, 'xY')
place(32184, R, 0, 0, 9, 'xy')
way(110)
for z in (7, 9):
    pin(0, 1, z, 'x', 4519, G)
behind([1, -.9, -1], 90)

stage(105, 105, FR, """
Push a blue axle pin, cross end first, into the end of each grey connector. Press the connectors onto the ends of the 5L axle, the blue pins pointing back.
Skyv en blå akselpinne, kryssenden først, inn i enden av hvert grå koblingsstykke. Trykk stykkene på endene av 5L-akselen med de blå pinnene bakover.
Вставьте синий осевой штифт крестовым концом в торец каждого серого соединителя. Наденьте соединители на концы оси 5L синими штифтами назад.
Stecke einen blauen Achsstift, Kreuzende zuerst, in das Ende jedes grauen Verbinders. Drücke die Verbinder auf die Enden der 5L-Achse, die blauen Stifte nach hinten.
""")
for s in sides:
    way(80*s)
    place(32039, G, 2*s, 1, 7, 'Xy')
    way(80*s, 0, -60)
    pin(2*s, 1, 6.5, 'z', 43093)

stage(106, 106, FR, """
Push a black 6L axle through the top cross hole of the front red block. It sticks out equally on both sides.
Skyv en svart 6L-aksel gjennom det øverste krysshullet i den fremre røde blokken. Den stikker like langt ut på begge sider.
Проденьте чёрную ось 6L через верхнее крестовое отверстие переднего красного переходника. Она выступает одинаково с двух сторон.
Schiebe eine schwarze 6L-Achse durch das obere Kreuzloch des vorderen roten Blocks. Sie ragt auf beiden Seiten gleich weit heraus.
""")
way(140)
pin(0, -1, 9, 'x', 3706, B)

stage(107, 107, FR, """
Build the left cheek on the table. Pin a 3×5 L beam outside a double-bent beam, with black pins in holes 3 and 5 of the double-bent beam. Pin a 9L beam to its inner side, hole 7 on a black pin in hole 6.
Bygg det venstre kinnet på bordet. Fest en 3×5 L-bjelke utenpå en dobbeltbøyd bjelke med svarte pinner i hull 3 og 5 i den dobbeltbøyde bjelken. Fest en 9L-bjelke på innsiden med hull 7 på en svart pinne i hull 6.
Соберите на столе левую щеку. Снаружи к балке с двумя изгибами закрепите Г-образную балку 3×5 чёрными штифтами в отверстиях 3 и 5. Изнутри закрепите балку 9L отверстием 7 на чёрном штифте в отверстии 6.
Baue die linke Wange auf dem Tisch. Befestige einen 3×5-L-Träger außen an einem doppelt gebogenen Träger, mit schwarzen Stiften in Loch 3 und 5 des doppelt gebogenen Trägers. Befestige innen einen 9L-Träger mit Loch 7 auf einem schwarzen Stift in Loch 6.
""", BOX)
place(32009, B, -2, -1, 16, 'yX')
way(-110)
place(32526, B, -3, 3, 12, 'Zx')
way(-55)
for z in (10, 12):
    pin(-2.5, -1, z)
way(45)
pin(-1.5, -1, 13)
way(100)
beam(9, -1, -1, 11)
stage(107, 107, FR, """
Press the cheek on from the left. The black 6L axle goes through the 9L beam and hole 2 of the double-bent beam. The black pin of the T beam goes into the end of the L beam.
Trykk kinnet på fra venstre. Den svarte 6L-akselen går gjennom 9L-bjelken og hull 2 i den dobbeltbøyde bjelken. Den svarte pinnen på T-bjelken går inn i enden av L-bjelken.
Наденьте щеку слева. Чёрная ось 6L проходит через балку 9L и отверстие 2 балки с двумя изгибами. Чёрный штифт Т-образной балки входит в конец Г-образной балки.
Drücke die Wange von links an. Die schwarze 6L-Achse geht durch den 9L-Träger und Loch 2 des doppelt gebogenen Trägers. Der schwarze Stift des T-Trägers kommt in das Ende des L-Trägers.
""")
dock(-130)

stage(108, 108, FR, """
Push three long blue pins, short end first, from the right into holes 4, 6 and 9 of the 9L beam, counted from the back.
Skyv tre lange blå pinner, den korte enden først, fra høyre inn i hull 4, 6 og 9 i 9L-bjelken, talt bakfra.
Справа вставьте три длинных синих штифта коротким концом в отверстия 4, 6 и 9 балки 9L, считая сзади.
Stecke drei lange blaue Stifte, kurzes Ende zuerst, von rechts in Loch 4, 6 und 9 des 9L-Trägers, von hinten gezählt.
""")
way(90)
for z in (10, 12, 15):
    pin(0, -1, z, 'x', 6558)

# The snout beam hangs on the front pin. Its red blocks tie the 5L shaft to the 6L shaft below.
SNOUT = meet(-1+15j, 2, 1+16j, 2, 1)
nose = degrees(phase((SNOUT - (-1+15j))/1j))


def snout(x, h, *rest, turn=0):
    """Place a part of the snout, h holes along its middle beam."""
    p = -1+15j + h/2*(SNOUT - (-1+15j))
    place(*rest[:2], x, p.real, p.imag, *rest[2:], pitch=nose+turn)


p, link = (SNOUT + 1+16j)/2, degrees(phase(1+16j - SNOUT))
stage(109, 109, FL, """
Build the snout on the table. Hold a red 3L cross block on each side of a 5L beam. Push a 5L axle through the upper ends of the blocks and hole 3 of the beam. Push a black 6L axle through the lower ends of the blocks.
Bygg snuten på bordet. Hold en rød 3L-kryssblokk på hver side av en 5L-bjelke. Skyv en 5L-aksel gjennom de øvre endene av blokkene og hull 3 i bjelken. Skyv en svart 6L-aksel gjennom de nedre endene av blokkene.
Соберите на столе морду. Держите с каждой стороны балки 5L по красному переходнику 3L. Проденьте ось 5L через верхние концы переходников и отверстие 3 балки. Проденьте чёрную ось 6L через нижние концы переходников.
Baue die Schnauze auf dem Tisch. Halte auf jede Seite eines 5L-Trägers einen roten 3L-Kreuzblock. Schiebe eine 5L-Achse durch die oberen Enden der Blöcke und Loch 3 des Trägers. Schiebe eine schwarze 6L-Achse durch die unteren Enden der Blöcke.
""", BOX)
snout(0, 2, 32316, B, 'yx')
for s in sides:
    way(50*s)
    place(32184, R, s, p.real, p.imag, 'xy', pitch=link)
way(-190)
pin(0, SNOUT.real, SNOUT.imag, 'x', 32073, G)
pin(0, 1, 16, 'x', 3706, B)
stage(109, 109, FL, """
Push three long blue pins, short end first, into a 3L beam. Press it onto the 5L beam so that two pins go through holes 4 and 5.
Skyv tre lange blå pinner, den korte enden først, inn i en 3L-bjelke. Trykk den på 5L-bjelken slik at to pinner går gjennom hull 4 og 5.
Вставьте три длинных синих штифта коротким концом в балку 3L. Прижмите её к балке 5L так, чтобы два штифта прошли через отверстия 4 и 5.
Stecke drei lange blaue Stifte, kurzes Ende zuerst, in einen 3L-Träger. Drücke ihn so an den 5L-Träger, dass zwei Stifte durch Loch 4 und 5 gehen.
""", MORE)
way(140)
snout(1, 4, 32523, B, 'yx')
way(80)
for h in (3, 4, 5):
    snout(0, h, 6558, U, 'XY')
stage(109, 109, FL, """
Put both white claws on the third pin, points up. Close with a second 3L beam.
Sett begge de hvite klørne på den tredje pinnen med spissene opp. Lukk med en ny 3L-bjelke.
На третий штифт наденьте оба белых когтя остриём вверх. Закройте второй балкой 3L.
Setze beide weißen Krallen auf den dritten Stift, die Spitzen nach oben. Schließe mit einem zweiten 3L-Träger.
""", MORE)
for s in sides:
    way(-100 if s < 0 else -56)
    snout(.25*s, 5, 98347, W, 'XY', turn=-110)
way(-150)
snout(-1, 4, 32523, B, 'yx')
stage(109, 109, FL, """
Press a red tooth onto each end of the 5L axle, tips down. Push the snout in from the right: the end hole of the 5L beam onto the front blue pin, the 6L axle into the hole at the lower bend of the left cheek.
Trykk en rød tann på hver ende av 5L-akselen med spissene ned. Skyv snuten inn fra høyre: endehullet i 5L-bjelken på den fremre blå pinnen, 6L-akselen inn i hullet ved den nedre bøyen på det venstre kinnet.
На каждый конец оси 5L наденьте красный зуб остриём вниз. Вставьте морду справа: крайнее отверстие балки 5L на передний синий штифт, ось 6L в отверстие у нижнего изгиба левой щеки.
Drücke auf jedes Ende der 5L-Achse einen roten Zahn, die Spitzen nach unten. Schiebe die Schnauze von rechts ein: das Endloch des 5L-Trägers auf den vorderen blauen Stift, die 6L-Achse in das Loch an der unteren Biegung der linken Wange.
""")
dock(150)
for s in sides:
    way(150+60*s)
    place(41669, R, 2*s, SNOUT.real, SNOUT.imag, 'YX' if s > 0 else 'yx', pitch=link)
behind(FR)

stage(110, 110, [.2, -.6, 1], """
Slide the infrared sensor onto the two rear blue pins, its black window to the front.
Skyv den infrarøde sensoren inn på de to bakre blå pinnene med det svarte vinduet fremover.
Наденьте инфракрасный датчик на два задних синих штифта чёрным окном вперёд.
Schiebe den Infrarotsensor auf die zwei hinteren blauen Stifte, das schwarze Fenster nach vorn.
""")
way(140)
place(95654, W, 0, -1, 11, 'Xy')

stage(111, 111, FR, """
Press a second 9L beam onto the black axle and the three blue pins. Push a black pin into hole 7, counted from the back.
Trykk en ny 9L-bjelke på den svarte akselen og de tre blå pinnene. Skyv en svart pinne inn i hull 7, talt bakfra.
Наденьте вторую балку 9L на чёрную ось и три синих штифта. Вставьте чёрный штифт в отверстие 7, считая сзади.
Drücke einen zweiten 9L-Träger auf die schwarze Achse und die drei blauen Stifte. Stecke einen schwarzen Stift in Loch 7, von hinten gezählt.
""")
way(80)
beam(9, 1, -1, 11)
way(150)
pin(1.5, -1, 13)

stage(112, 112, FR, """
Press a double-bent beam onto the black pin and both black axles. Push black pins into its holes 3 and 5, counted from the back.
Trykk en dobbeltbøyd bjelke på den svarte pinnen og begge de svarte akslene. Skyv svarte pinner inn i hull 3 og 5 i den, talt bakfra.
Наденьте балку с двумя изгибами на чёрный штифт и обе чёрные оси. Вставьте чёрные штифты в её отверстия 3 и 5, считая сзади.
Drücke einen doppelt gebogenen Träger auf den schwarzen Stift und beide schwarzen Achsen. Stecke schwarze Stifte in seine Löcher 3 und 5, von hinten gezählt.
""")
way(80)
place(32009, B, 2, -1, 16, 'yX')
way(150)
for z in (10, 12):
    pin(2.5, -1, z)

stage(113, 113, FR, """
Put a red angle connector on each side of the middle snout beam, above the red teeth. Push a 3L axle through both connectors and hole 2 of the beam. The free ends of the connectors point up and back.
Sett et rødt vinkelstykke på hver side av den midterste snutebjelken, over de røde tennene. Skyv en 3L-aksel gjennom begge vinkelstykkene og hull 2 i bjelken. De ledige endene av vinkelstykkene peker opp og bakover.
Поставьте по красному угловому соединителю с каждой стороны средней балки морды, над красными зубами. Проденьте ось 3L через оба соединителя и отверстие 2 балки. Свободные концы соединителей смотрят вверх и назад.
Setze auf jede Seite des mittleren Schnauzenträgers einen roten Winkelverbinder, über die roten Zähne. Schiebe eine 3L-Achse durch beide Verbinder und Loch 2 des Trägers. Die freien Enden der Verbinder zeigen nach oben und hinten.
""")
for s in sides:
    snout(2*s, 1, 32192, R, 'Zy' if s > 0 else 'zy', turn=90)
way(110)
snout(0, 1, 4519, G, 'xy')
near(110)
behind(FL, 110)

CAM = 1+16j - 1j*rect(1, radians(link))


def cam(s):
    place('6575a', B, 2.75*s, CAM.real, CAM.imag, 'yz' if s > 0 else 'Yz', pitch=link)


stage(114, 114, FR, """
Press a 3×5 L beam onto the two black pins and the pin of the T beam. Press a black cam with a cross hole onto the end of the lower 6L axle, its round side up and back.
Trykk en 3×5 L-bjelke på de to svarte pinnene og pinnen på T-bjelken. Trykk en svart kam med et krysshull på enden av den nedre 6L-akselen med den runde siden opp og bakover.
Наденьте Г-образную балку 3×5 на два чёрных штифта и штифт Т-образной балки. На конец нижней оси 6L наденьте крестовым отверстием чёрный кулачок круглой стороной вверх и назад.
Drücke einen 3×5-L-Träger auf die zwei schwarzen Stifte und den Stift des T-Trägers. Drücke eine schwarze Nocke mit einem Kreuzloch auf das Ende der unteren 6L-Achse, die runde Seite nach oben und hinten.
""")
way(90)
place(32526, B, 3, 3, 12, 'Zx')
cam(1)

# Both bent beams and the crest between them turn as one on the blue pins at y 0, z 12.
CROWN, HORN = 4.5, 36


def brow(s, page, eye):
    stage(page, page, eye, """
Build a blade arm on the table. Hold a red bush between the ears of a red split block and push the axle of a red blade through them. Push a black pin through hole 4 at the bend of a 4×4 bent beam into the block. Push a blue axle pin, cross end first, into the lower cross hole of the beam.
Bygg en bladarm på bordet. Hold en rød bøssing mellom ørene på en rød delt blokk, og skyv akselen på et rødt blad gjennom dem. Skyv en svart pinne gjennom hull 4 i bøyen på en 4×4 bøyd bjelke og inn i blokken. Skyv en blå akselpinne, kryssenden først, inn i det nedre krysshullet i bjelken.
Соберите на столе плечо с лезвием. Держите красную втулку между ушками красного раздвоенного блока и проденьте через них ось красного лезвия. Чёрный штифт вставьте через отверстие 4 на изгибе балки 4×4 в блок. В нижнее крестовое отверстие балки вставьте синий осевой штифт крестовым концом.
Baue einen Klingenarm auf dem Tisch. Halte eine rote Buchse zwischen die Ohren eines roten geteilten Blocks und schiebe die Achse einer roten Klinge hindurch. Stecke einen schwarzen Stift durch Loch 4 an der Biegung eines gebogenen 4×4-Trägers in den Block. Stecke einen blauen Achsstift, Kreuzende zuerst, in das untere Kreuzloch des Trägers.
""", BOX)
    corner = 12j - 3*rect(1, radians(CROWN))
    base = corner + rect(1, radians(HORN))*(-.5j - 1)
    at = 3*s, base.real, base.imag
    place(41678, R, *at, 'zX', pitch=HORN)
    place(3713, R, *at, pitch=HORN)
    way(*tilted(HORN, out=80))
    place(98568, R, *at, 'yx' if s > 0 else 'YX', pitch=HORN)
    way(60*s)
    pin(3.5*s, corner.real, corner.imag)
    way(160*s)
    place(32348, B, 4*s, 0, 12, 'zX', pitch=CROWN)
    way(80*s)
    pin(3.5*s, 0, 12, outward(s), 43093)


brow(1, 115, FR)
stage(115, 115, FR, """
Press the blue pin into the right L beam, into the hole between the two black pins and the lower end. The arm must swing easily up and down.
Trykk den blå pinnen inn i den høyre L-bjelken, i hullet under hjørnet. Armen skal gå lett opp og ned.
Вставьте синий штифт в правую Г-образную балку, в отверстие под углом. Плечо должно легко двигаться вверх и вниз.
Drücke den blauen Stift in den rechten L-Träger, in das Loch unter der Ecke. Der Arm muss sich leicht auf und ab bewegen.
""")
dock(120)

# The crest bar joins the free ends of both bent beams, so it stands square to their short arms.
CREST = CROWN + BITE


def crest(x, up, out, *rest, roll=0):
    p = 12j + (2.4j - 4.8)*rect(1, radians(CROWN)) + (out*1j - up)*rect(1, radians(CREST))
    place(*rest[:2], x, p.real, p.imag, *rest[2:], pitch=CREST, roll=roll)


stage(116, 116, [.3, -.6, 1], """
Build the crest bar on the table. Hold a red 1×2 cross block between the ears of a red split block and push a red 2L axle through them. Push a black pin from the front into the cross block and two into the split block.
Bygg kamstangen på bordet. Hold en rød 1×2 kryssblokk mellom ørene på en rød delt blokk, og skyv en rød 2L-aksel gjennom dem. Skyv en svart pinne forfra inn i kryssblokken og to inn i den delte blokken.
Соберите на столе перекладину гребня. Держите красный переходник 1×2 между ушками красного раздвоенного блока и проденьте через них красную ось 2L. Спереди вставьте один чёрный штифт в переходник и два в раздвоенный блок.
Baue die Kammstange auf dem Tisch. Halte einen roten 1×2-Kreuzblock zwischen die Ohren eines roten geteilten Blocks und schiebe eine rote 2L-Achse hindurch. Stecke von vorn einen schwarzen Stift in den Kreuzblock und zwei in den geteilten Block.
""", BOX)
crest(0, 2, -1, 41678, R, 'xz')
crest(0, 2, -1, 6536, R, 'xY')
way(80)
crest(0, 2, -1, 32062, R)
way(*tilted(CREST, out=70))
crest(0, 3, -.5, 2780, B, 'zy')
for x in (-.5, .5):
    crest(x, 1, -.5, 2780, B, 'zy')
stage(116, 116, FR, """
Press the red block with two round holes and one cross hole onto the two lower pins. Push a 3L axle through its cross hole and a red joiner onto each end. Push a 3L axle into each joiner and slide a red 1×2 cross block onto each axle.
Trykk den røde blokken med to runde hull og ett krysshull på de to nedre pinnene. Skyv en 3L-aksel gjennom krysshullet og en rød hylse på hver ende. Skyv en 3L-aksel inn i hver hylse og en rød 1×2 kryssblokk på hver aksel.
Наденьте на два нижних штифта красный блок с двумя круглыми и одним крестовым отверстием. Проденьте через крестовое отверстие ось 3L и наденьте на каждый конец красную муфту. В каждую муфту вставьте ось 3L и на каждую ось наденьте красный переходник 1×2.
Drücke den roten Block mit zwei runden Löchern und einem Kreuzloch auf die zwei unteren Stifte. Schiebe eine 3L-Achse durch das Kreuzloch und auf jedes Ende eine rote Hülse. Stecke in jede Hülse eine 3L-Achse und schiebe auf jede Achse einen roten 1×2-Kreuzblock.
""", MORE)
crest(0, 0, 0, 32291, R, 'xY')
crest(0, 0, 0, 4519, G)
for s in sides:
    way(50*s)
    crest(1.5*s, 0, 0, 59443, R, 'yz')
    way(110*s)
    crest(3*s, 0, 0, 4519, G)
    way(190*s)
    crest(3*s, 0, 0, 6536, R, 'xz')
stage(116, 116, FR, """
Press the right end of the crest bar from the left into the free cross hole of the blade arm. The three black pins point forward and up.
Trykk den høyre enden av kamstangen fra venstre inn i det ledige krysshullet i bladarmen. De tre svarte pinnene peker fremover og opp.
Вставьте слева правый конец перекладины в свободное крестовое отверстие плеча с лезвием. Три чёрных штифта смотрят вперёд и вверх.
Drücke das rechte Ende der Kammstange von links in das freie Kreuzloch des Klingenarms. Die drei schwarzen Stifte zeigen nach vorn und oben.
""")
dock(-110)

stage(117, 117, FL, """
Press the second black cam onto the left end of the lower 6L axle, at the same angle as the first one.
Trykk den andre svarte kammen på den venstre enden av den nedre 6L-akselen, i samme vinkel som den første.
Наденьте второй чёрный кулачок на левый конец нижней оси 6L под тем же углом, что и первый.
Drücke die zweite schwarze Nocke auf das linke Ende der unteren 6L-Achse, im selben Winkel wie die erste.
""")
way(-90)
cam(-1)

brow(-1, 118, FL)
stage(118, 118, FL, """
Press the left arm on. Its blue pin goes into the left L beam, its free cross hole onto the end of the crest bar. The crest must swing easily.
Trykk på den venstre armen. Den blå pinnen går inn i den venstre L-bjelken, og det ledige krysshullet går på enden av kamstangen. Kammen skal svinge lett.
Наденьте левое плечо. Синий штифт входит в левую Г-образную балку, свободное крестовое отверстие надевается на конец перекладины. Гребень должен легко качаться.
Drücke den linken Arm an. Der blaue Stift kommt in den linken L-Träger, das freie Kreuzloch auf das Ende der Kammstange. Der Kamm muss leicht schwingen.
""")
dock(-130)

# The bent beam hangs on the top pin by its middle hole. Its arms fall the same way to both sides.
DROOP = degrees(phase(2+1j))


def fan(s, n, out, *rest, roll=0):
    """Place a part n holes along one arm of that beam."""
    q = n*rect(1, radians(DROOP))
    crest(s*q.real, 3-q.imag, out, *rest, roll=roll)


stage(119, 119, [1.4, -.7, .6], """
Prepare a 4×4 bent beam. Push a red 2L axle into each end cross hole. Push black pins into the two holes next to the bend on each arm. The hole at the bend stays free.
Gjør klar en 4×4 bøyd bjelke. Skyv en rød 2L-aksel inn i hvert krysshull ytterst. Skyv svarte pinner inn i de to hullene nærmest bøyen på hver arm. Hullet i bøyen er ledig.
Подготовьте изогнутую балку 4×4. В каждое крайнее крестовое отверстие вставьте красную ось 2L. На каждом плече вставьте чёрные штифты в два отверстия рядом с изгибом. Отверстие на изгибе остаётся свободным.
Bereite einen gebogenen 4×4-Träger vor. Stecke in jedes äußere Kreuzloch eine rote 2L-Achse. Stecke auf jedem Arm schwarze Stifte in die zwei Löcher neben der Biegung. Das Loch an der Biegung bleibt frei.
""", BOX)
fan(1, 3, 0, 32348, B, 'yZ', roll=DROOP)
way(*tilted(CREST, out=70))
for s in sides:
    fan(s, 3, .5, 32062, R, 'zy', roll=s*DROOP)
    for n in (1, 2):
        fan(s, n, .5, 2780, B, 'zy')
stage(119, 119, FR, """
Press the hole at the bend from the front onto the top black pin of the crest bar. The arms fall equally to both sides.
Trykk hullet i bøyen forfra på den øverste svarte pinnen på kamstangen. Armene faller likt til begge sider.
Наденьте балку спереди отверстием на изгибе на верхний чёрный штифт перекладины. Плечи одинаково опускаются в обе стороны.
Drücke das Loch an der Biegung von vorn auf den oberen schwarzen Stift der Kammstange. Die Arme fallen nach beiden Seiten gleich ab.
""")
dock(*tilted(CREST, out=110))
near(130)

LEAN = {1: (32034, 18), 2: (32013, 52)}
stage(120, 120, FR, """
Press the two straight red connectors onto the inner black pins and the two angled ones onto the outer pins. Press a white tooth onto each red axle. Spread all four connectors like a fan.
Trykk de to rette røde koblingsstykkene på de indre svarte pinnene og de to med ett hull i enden på de ytre. Trykk en hvit tann på hver røde aksel. Spre alle fire stykkene som en vifte.
Наденьте два длинных красных соединителя на внутренние чёрные штифты, а два коротких на наружные. На каждую красную ось наденьте белый зуб. Разверните все четыре соединителя веером.
Drücke die zwei langen roten Verbinder auf die inneren schwarzen Stifte und die zwei kurzen auf die äußeren. Drücke auf jede rote Achse einen weißen Zahn. Spreize alle vier Verbinder wie einen Fächer.
""")
way(*tilted(CREST, out=150))
for s in sides:
    fan(s, 3, 1, 41669, W, 'xz', roll=s*(DROOP-90))
    for n, (pid, lean) in LEAN.items():
        fan(s, n, 1, pid, R, 'zx', roll=s*lean)
near(130)

stage(121, 121, FR, """
Push the axle of a red blade into each of the four red connectors. All the serrated edges face the same way as in the picture.
Skyv akselen på et rødt blad inn i hvert av de fire røde koblingsstykkene. Alle de taggete kantene vender som på bildet.
В каждый из четырёх красных соединителей вставьте ось красного лезвия. Все зубчатые края направлены, как на рисунке.
Stecke die Achse einer roten Klinge in jeden der vier roten Verbinder. Alle gezackten Kanten zeigen wie im Bild.
""")
for s in sides:
    for n, (_, lean) in LEAN.items():
        up = tilted(CREST, up=90*cos(radians(lean)))
        way(90*s*sin(radians(lean)), *up[1:])
        q = 3j + n*rect(1, -radians(DROOP)) + .5j*rect(1, -radians(lean))
        crest(s*q.real, q.imag, 1, 98568, R, 'zx' if s > 0 else 'ZX', roll=s*lean)

head = range(body+1, count()+1)
begin(1)
stage(122, 122, FR, """
Hold the head in front of the robot. Plug the free end of the 50 cm cable into the back of the jaw motor.
Hold hodet foran roboten. Koble den ledige enden av 50 cm-kabelen til baksiden av kjevemotoren.
Держите голову перед роботом. Подключите свободный конец кабеля 50 см к задней стороне мотора челюсти.
Halte den Kopf vor den Roboter. Stecke das freie Ende des 50-cm-Kabels hinten in den Kiefermotor.
""")
move(head, z=190)
arrow((-.6, 6, 2.5), (-.6, 5.8, 5), (0, 4, 8.5), (0, 3, 11.6))
stage(122, 122, FR, """
Press the head on from the front. The long blue pin of the box goes into the red block, the two short blue pins of the head go into the lower frame. The cable must not be pinched.
Trykk hodet på forfra. Den lange blå pinnen på kassen går inn i den røde blokken, og de to korte blå pinnene på hodet går inn i den nedre rammen. Kabelen må ikke klemmes.
Наденьте голову спереди. Длинный синий штифт коробки входит в красный блок, два коротких синих штифта головы входят в нижнюю раму. Кабель не должен быть зажат.
Drücke den Kopf von vorn an. Der lange blaue Stift des Kastens kommt in den roten Block, die zwei kurzen blauen Stifte des Kopfs kommen in den unteren Rahmen. Das Kabel darf nicht eingeklemmt werden.
""")
move(head, z=150)
lead(123, [1, -1, .15], '25 cm', """
Plug a 25 cm cable into the back of the infrared sensor. Lead it over the EV3 to port 4, the sensor port farthest from the USB side.
Koble en 25 cm-kabel til baksiden av den infrarøde sensoren. Før den over EV3 til port 4, sensorporten lengst fra USB-siden.
Подключите кабель 25 см к задней стороне инфракрасного датчика. Проведите его над EV3 к порту 4, самому дальнему от стороны USB разъёму датчиков.
Stecke ein 25-cm-Kabel hinten in den Infrarotsensor. Führe es über den EV3 zu Anschluss 4, dem Sensoranschluss am weitesten von der USB-Seite.
""", (0, -2, 8.3), (.6, -7, 7.8), (1.6, -13, 3), (2.2, -13, -4), (2.4, -10, -8.3), (2.4, -7.6, -6.8))
stage(124, 124, [1, -1, -.6], """
Press the last two white panels onto the free ends of the red pins at the top of the grey frame, one on each side. They slope over the rear corners of the EV3.
Trykk de to siste hvite panelene på de ledige endene av de røde pinnene øverst på den grå rammen, ett på hver side. De skråner over de bakre hjørnene på EV3.
Наденьте последние две белые панели на свободные концы красных штифтов вверху серой рамы, по одной с каждой стороны. Они наклонены над задними углами EV3.
Drücke die letzten zwei weißen Verkleidungen auf die freien Enden der roten Stifte oben am grauen Rahmen, eine auf jeder Seite. Sie liegen schräg über den hinteren Ecken des EV3.
""")
# Each top panel turns on its red pin by the middle hole. The angle is read from page 125.
hood = -7-11j + 3j*rect(1, radians(21))
for s in sides:
    way(110*s)
    place(64683 if s > 0 else 64391, W, 3*s, hood.real, hood.imag, 'YX' if s > 0 else 'yx', pitch=21)
near(150)
stage(125, 125, FR, """
DINOR3X is finished. Turn both cranks and move the jaw by hand. Nothing may rub, and no cable may touch a leg.
DINOR3X er ferdig. Drei begge sveivene og beveg kjeven for hånd. Ingenting skal gni, og ingen kabel skal berøre et bein.
DINOR3X готов. Поверните рукой оба кривошипа и подвигайте челюсть. Ничего не должно задевать, и ни один кабель не должен касаться ног.
DINOR3X ist fertig. Drehe beide Kurbeln und bewege den Kiefer von Hand. Nichts darf reiben, und kein Kabel darf ein Bein berühren.
""")
move(range(1, count()+1))
