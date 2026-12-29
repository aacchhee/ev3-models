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
Left, holes 1 and 3 from below, blue pins short end first. Left, hole 4 from above, axle pin round end first. Right, holes 5 and 6 from above, black pins.
Venstre, hull 1 og 3 nedenfra, blå pinner med kort ende først. Venstre, hull 4 ovenfra, akselpinne med rund ende først. Høyre, hull 5 og 6 ovenfra, svarte pinner.
Слева в отверстия 1 и 3 снизу вставьте синие штифты коротким концом. Слева в отверстие 4 сверху вставьте осевой штифт круглым концом. Справа в отверстия 5 и 6 сверху вставьте чёрные штифты.
Links in Loch 1 und 3 von unten blaue Stifte stecken, kurzes Ende zuerst. Links in Loch 4 von oben den Achsstift stecken, rundes Ende zuerst. Rechts in Loch 5 und 6 von oben schwarze Stifte stecken.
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
Fit the frame between the motor tabs. On each side insert the long blue pin long end first. Add the axle pin cross end first, then the red pin.
Legg rammen mellom motorfestene. På hver side setter du inn den lange blå pinnen med lang ende først. Sett inn akselpinnen med kryssenden først, så den røde pinnen.
Вложите раму между ушками моторов. С обеих сторон вставьте длинный синий штифт длинным концом. Вставьте осевой штифт крестовым концом, затем красный штифт.
Lege den Rahmen zwischen die Motorlaschen. Stecke auf jeder Seite den langen blauen Stift mit dem langen Ende zuerst ein. Stecke den Achsstift mit dem Kreuzende zuerst ein, dann den roten Stift.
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
Swing the red and black blocks up between the frames. Push a 5L axle from behind through the upper frame and the blocks on each side. Push a long blue pin, long end first, into the middle hole of the upper front bar.
Sving de røde og svarte blokkene opp mellom rammene. Skyv en 5L-aksel bakfra gjennom den øvre rammen og blokkene på hver side. Skyv en lang blå pinne, den lange enden først, inn i det midterste hullet foran i den øvre rammen.
Поднимите красные и чёрные блоки между рамами. С каждой стороны проденьте сзади ось 5L через верхнюю раму и блоки. В среднее отверстие верхней передней стороны вставьте длинный синий штифт длинным концом.
Schwenke die roten und schwarzen Blöcke zwischen die Rahmen hoch. Schiebe auf jeder Seite von hinten eine 5L-Achse durch den oberen Rahmen und die Blöcke. Stecke einen langen blauen Stift, langes Ende zuerst, in das mittlere Loch der oberen vorderen Seite.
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
Point the inner crank back and the 2L beam down. Push the tan axle through both beams into the hub, then add the tan pin.
La den indre sveiven peke bakover og 2L-bjelken ned. Skyv den beige akselen gjennom begge bjelkene inn i navet og sett inn den beige pinnen.
Направьте внутренний кривошип назад, а балку 2L вниз. Введите бежевую ось через обе балки в ступицу и вставьте бежевый штифт.
Richte die innere Kurbel nach hinten und den 2L-Träger nach unten. Schiebe die beige Achse durch beide Träger in die Nabe und setze den beigen Stift ein.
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
Наденьте две балки 15L на четыре вертикальных штифта отверстиями 1 и 11 сзади. В отверстия 3 и 15 каждой балки вставьте чёрные штифты. На переднем конце находится отверстие 15.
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
Build the first rocker on the table. Join the long arm to the 9L beam with the grey pin. Insert the ball pin from outside at the other end.
Bygg den første vippen på bordet. Fest den lange armen til 9L-bjelken med den grå pinnen. Sett inn kulepinnen utenfra i den andre enden.
Соберите первый рычаг на столе. Соедините длинное плечо с балкой 9L серым штифтом. С другого конца вставьте шаровой штифт снаружи.
Baue die erste Schwinge auf dem Tisch. Verbinde den langen Arm und den 9L-Träger mit dem grauen Stift. Stecke am anderen Ende den Kugelstift von außen ein.
""", BOX)
    elbow(s, -1, page, 7, solve(s, -1))
    stage(page, page, view, words("""
Slide the corner of the L beam onto the rear axle on the {0} side. Hole 6 of the 9L beam, counted from the grey pin, goes onto the tan crank pin.
Skyv hjørnet på L-bjelken inn på den bakre akselen på {0} side. Hull 6 i 9L-bjelken, talt fra den grå pinnen, går på den beige sveivpinnen.
Наденьте угол Г-образной балки на заднюю ось с {0} стороны. Отверстие 6 балки 9L, считая от серого штифта, надевается на бежевый палец кривошипа.
Schiebe die Ecke des L-Trägers auf die hintere Achse der {0} Seite. Loch 6 des 9L-Trägers, vom grauen Stift aus gezählt, kommt auf den beigen Kurbelstift.
""", SIDE[s]))
    dock(170*s)
    stage(page+1, page+1, view, """
Join the long arm, 3L and 9L beams with the tan pin. Link both straight beams at hole 3 with a black pin. Insert the ball pin from outside.
Fest den lange armen, 3L- og 9L-bjelken med den beige pinnen. Koble de rette bjelkene i hull 3 med en svart pinne. Sett inn kulepinnen utenfra.
Соедините длинное плечо и балки 3L и 9L бежевым штифтом. Скрепите прямые балки чёрным штифтом в отверстии 3. Вставьте шаровой штифт снаружи.
Verbinde den langen Arm und die Träger 3L und 9L mit dem beigen Stift. Verbinde die geraden Träger in Loch 3 mit einem schwarzen Stift. Stecke den Kugelstift von außen ein.
""", BOX)
    elbow(s, 1, page+1, 8, solve(s, 1))
    stage(page+1, page+1, view, words("""
Slide the corner of this L beam onto the front axle on the {0} side. Hole 6 of the 9L beam goes onto the same crank pin, outside the first rocker. The two rockers cross.
Skyv hjørnet på denne L-bjelken inn på den fremre akselen på {0} side. Hull 6 i 9L-bjelken går på den samme sveivpinnen, utenfor den første vippen. De to vippene krysser hverandre.
Наденьте угол этой Г-образной балки на переднюю ось с {0} стороны. Отверстие 6 балки 9L надевается на тот же палец кривошипа снаружи первого рычага. Рычаги перекрещиваются.
Schiebe die Ecke dieses L-Trägers auf die vordere Achse der {0} Seite. Loch 6 des 9L-Trägers kommt auf denselben Kurbelstift, außen vor die erste Schwinge. Die beiden Schwingen kreuzen sich.
""", SIDE[s]))
    dock(170*s)


def rod(s, f, a, b):
    """Ball link from the rocker to the shin. Its sockets open inwards."""
    ends = [(20*x*s, 20*p.real, 20*f*p.imag) for x, p in ((8 if f > 0 else 9, a), (8.1, b))]
    along = [(v-u)/dist(*ends) for u, v in zip(*ends)]
    over = [s*((i == 0) - along[0]*v) / -hypot(*along[1:]) for i, v in enumerate(along)]
    first = [over[i-2]*along[i-1] - over[i-1]*along[i-2] for i in range(3)]
    part(rows, 32293, B, *ends[0], sum(zip(first, over, along), ()))
    move([count()], 90*s)
    for x, y, z in ends:
        arrow((x/20+3.6*s, y/20, z/20), (x/20+.52*s, y/20, z/20))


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
Build the {1} {0} leg on the table. Insert the blue axle pin cross end first. Add the black pins beside it and at the short end.
Bygg det {1} {0} beinet på bordet. Sett inn den blå akselpinnen med kryssenden først. Sett svarte pinner ved siden av den og i den korte enden.
Соберите на столе {1} {0} ногу. Вставьте синий осевой штифт крестовым концом. Вставьте чёрные штифты рядом и на конце короткого плеча.
Baue das {1} {0} Bein auf dem Tisch. Stecke den blauen Achsstift mit dem Kreuzende zuerst ein. Stecke schwarze Stifte daneben und ans kurze Ende.
""", {1: ('right', 'høyre', 'правую', 'rechte'), -1: ('left', 'venstre', 'левую', 'linke')}[s],
          {1: ('front', 'fremre', 'переднюю', 'vordere'), -1: ('rear', 'bakre', 'заднюю', 'hintere')}[f]))
    flat(f, 32140, B, 7*s, at(-3), pitch=q['lean'])
    way(-70*s)
    peg(6.5, at(-3), 43093)
    peg(6.5, at(-2))
    peg(6.5, at(HEEL))
    upright = """
Fit {}, {}. Press the end of the 7L beam onto the last pin.
Fest {}, {}. Trykk enden av 7L-bjelken på den siste pinnen.
Установите {}, {}. Наденьте конец балки 7L на последний штифт.
Befestige {}, {}. Drücke das Ende des 7L-Trägers auf den letzten Stift.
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
Fit the 3L beam on the lower pins. Insert the axle with its half bush from inside the top hole. Slide the long arm onto the axle.
Fest 3L-bjelken på de nederste pinnene. Før akselen med halvbøssingen innenfra gjennom det øverste hullet. Skyv den lange armen inn på akselen.
Наденьте балку 3L на нижние штифты. Изнутри вставьте ось с полувтулкой в верхнее отверстие. Наденьте длинное плечо на ось.
Setze den 3L-Träger auf die unteren Stifte. Schiebe die Achse mit der Halbbuchse von innen durch das oberste Loch. Schiebe den langen Arm auf die Achse.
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
Turn the leg back and insert the blue axle pin cross end first. Fit the black pin in hole 5 from the axle. Insert the red pin from outside at the bend.
Snu beinet tilbake og sett inn den blå akselpinnen med kryssenden først. Sett den svarte pinnen i hull 5 fra akselen. Sett den røde pinnen inn utenfra ved bøyen.
Поверните ногу обратно и вставьте синий осевой штифт крестовым концом. Вставьте чёрный штифт в отверстие 5 от оси. На изгибе вставьте красный штифт снаружи.
Drehe das Bein zurück und stecke den blauen Achsstift mit dem Kreuzende zuerst ein. Stecke den schwarzen Stift in Loch 5 ab der Achse. Setze den roten Stift am Knick von außen ein.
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
Insert the ball axle from outside into the long arm. Insert the blue axle pin cross end first into the short arm. Press the 2L beam onto the pin.
Sett kuleakselen inn utenfra i den lange armen. Sett den blå akselpinnen inn i den korte armen med kryssenden først. Trykk 2L-bjelken på pinnen.
Вставьте ось с шариком снаружи в длинное плечо. В короткое плечо вставьте синий осевой штифт крестовым концом. Наденьте балку 2L на штифт.
Setze die Kugelachse von außen in den langen Arm ein. Stecke den blauen Achsstift mit dem Kreuzende zuerst in den kurzen Arm. Drücke den 2L-Träger auf den Stift.
""", BOX)
    else:
        end = page+4
        stage(end, end, outer, """
Insert the ball axle from outside into the long arm. Put a black pin at the bend. Press the 2L beam onto the pin.
Sett kuleakselen inn utenfra i den lange armen. Sett en svart pinne i bøyen. Trykk 2L-bjelken på pinnen.
Вставьте ось с шариком снаружи в длинное плечо. На изгибе вставьте чёрный штифт. Наденьте балку 2L на штифт.
Setze die Kugelachse von außen in den langen Arm ein. Setze einen schwarzen Stift am Knick ein. Drücke den 2L-Träger auf den Stift.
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
Push the red pins one hole into the lower corners of the frame. Stand it in front of the T beams and push both pins home.
Skyv de røde pinnene ett hull inn i de nedre hjørnene av rammen. Sett den foran T-bjelkene og skyv begge pinnene helt inn.
Вставьте красные штифты в нижние углы рамы на одно отверстие. Поставьте раму перед Т-образными балками и вдвиньте оба штифта до упора.
Schiebe die roten Stifte ein Loch tief in die unteren Rahmenecken. Stelle den Rahmen vor die T-Träger und schiebe beide Stifte ganz hinein.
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
Fit the rechargeable battery or 6 AA batteries. Face the screen towards the head. Press the EV3 down onto all four pins.
Sett inn det oppladbare batteriet eller 6 AA-batterier. Vend skjermen mot hodet. Trykk EV3 ned på alle fire pinnene.
Установите аккумулятор или 6 батареек AA. Поверните блок экраном к голове. Прижмите EV3 к четырём штифтам.
Setze den Akku oder 6 AA-Batterien ein. Richte das Display zum Kopf. Drücke den EV3 auf alle vier Stifte.
""")
way(y=-140)
place(95646, W, 0, -7, 0, 'xy')
brick = count()


def lead(page, eye, length, text):
    """Plug in one cable. LEADS supplies the plugs and ribbon."""
    stage(page, page+(page == 69), eye, text)  # Page 70 only shows which way the robot walks.
    n = CABLES.setdefault(len(STEPS), {})
    n[length] = n.get(length, 0)+1



for s, port, page in ((-1, 'B', 68), (1, 'C', 68)):
    lead(page, RL, '35 cm', words("""
Run a 35 cm cable from {0} over the EV3. Pass it beside the grey frame to the {1} motor. Connected cables look pale or are left out.
Før en 35 cm-kabel fra {0} over EV3. Før den langs den grå rammen til {1} motor. Tilkoblede kabler er bleke eller skjult.
Проведите кабель 35 см от {0} над EV3. Проложите его рядом с серой рамой к {1} мотору. Подключённые кабели показаны бледно или скрыты.
Führe ein 35-cm-Kabel von {0} über den EV3. Führe es neben dem grauen Rahmen zum {1} Motor. Angeschlossene Kabel sind blass oder ausgeblendet.
""", (port,)*4, {1: ('right', 'høyre', 'правому', 'rechten'), -1: ('left', 'venstre', 'левому', 'linken')}[s]))
lead(69, [-1, -.35, -.45], '25 cm', """
Plug a 25 cm cable into the touch sensor under the robot. Run it up through the grey frame to port 1, nearest the USB side.
Koble en 25 cm-kabel til trykksensoren under roboten. Før den opp gjennom den grå rammen til port 1, nærmest USB-siden.
Подключите кабель 25 см к датчику касания под роботом. Проведите его вверх через серую раму к порту 1 со стороны USB.
Stecke ein 25-cm-Kabel in den Berührungssensor unter dem Roboter. Führe es durch den grauen Rahmen hoch zu Anschluss 1 an der USB-Seite.
""")
lead(71, [-1, -.35, .8], '50 cm', """
Run the 50 cm cable from A over the EV3 and down through the grey frame. Leave the plug under the belly for step 154.
Før 50 cm-kabelen fra A over EV3 og ned gjennom den grå rammen. La pluggen ligge under magen til trinn 154.
Проведите кабель 50 см от A над EV3 и вниз через серую раму. Оставьте штекер под животом до шага 154.
Führe das 50-cm-Kabel von A über den EV3 und durch den grauen Rahmen nach unten. Lass den Stecker bis Schritt 154 unter dem Bauch.
""")
for s, page in ((1, 72), (-1, 73)):
    stage(page, page, RL if s > 0 else RR, words("""
Insert the black pin from outside the short arm. Hold the beam inside the {0} post and push the red pin through the post into hole 3.
Sett den svarte pinnen inn fra utsiden av den korte armen. Hold bjelken innenfor den {0} stolpen og skyv den røde pinnen gjennom stolpen inn i hull 3.
Вставьте чёрный штифт снаружи в короткое плечо. Держите балку с внутренней стороны {0} стойки и вставьте красный штифт через стойку в отверстие 3.
Stecke den schwarzen Stift von außen in den kurzen Arm. Halte den Träger innen am {0} Pfosten und schiebe den roten Stift durch den Pfosten in Loch 3.
""", SIDE[s]))
    place(32140, B, s, -6, -10, 'ZX')
    way(90*s)
    pin(2*s, -4, -10, outward(-s), 32054)
    way()
    pin(1.5*s, -3, -11)
    near(110)

# Pages 74 to 84. The tail.
stage(74, 74, RL, """
Hold the bent beam between the L beams, bend up. Slide the 9L axle through from the right and centre it.
Hold den bøyde bjelken mellom L-bjelkene med bøyen opp. Skyv 9L-akselen gjennom fra høyre og sentrer den.
Держите балку между Г-образными балками изгибом вверх. Вставьте ось 9L справа и выровняйте концы.
Halte den gebogenen Träger mit dem Knick nach oben zwischen die L-Träger. Schiebe die 9L-Achse von rechts durch und richte sie mittig aus.
""")
place(32348, B, 0, -6, -10, 'yx')
way(230)
pin(0, -6, -10, 'x', 60485, G)
near(140)

# Each end of the 3L axle enters a 32054 bush. Its bore and the axle are coaxial.
stage(75, 75, RL, """
Centre a 3L axle in the red 1×2 block. Fit a red pin by its stop and a 1×3 block on each end. Insert the blue axle pins cross end first.
Sentrer en 3L-aksel i den røde 1×2-blokken. Fest en rød pinne med stoppen og en 1×3-blokk på hver ende. Sett inn de blå akselpinnene med kryssenden først.
Выровняйте ось 3L в красном блоке 1×2. На каждый конец наденьте красный штифт упором к оси и блок 1×3. Вставьте синие осевые штифты крестовым концом.
Zentriere eine 3L-Achse im roten 1×2-Block. Stecke auf jedes Ende einen roten Stift mit dem Anschlag zuerst und einen 1×3-Block. Setze die blauen Achsstifte mit dem Kreuzende zuerst ein.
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
Prepare a 13L beam for the right side of the tail. Push long blue pins, long end first, from the left into holes 3 and 5 from the top. Push black pins from the left into holes 10 and 13.
Gjør klar en 13L-bjelke til høyre side av halen. Skyv lange blå pinner, den lange enden først, fra venstre inn i hull 3 og 5 ovenfra. Skyv svarte pinner fra venstre inn i hull 10 og 13.
Подготовьте балку 13L для правой стороны хвоста. Слева вставьте длинные синие штифты длинным концом в отверстия 3 и 5 сверху. Слева вставьте чёрные штифты в отверстия 10 и 13.
Bereite einen 13L-Träger für die rechte Seite des Schwanzes vor. Stecke lange blaue Stifte, langes Ende zuerst, von links in Loch 3 und 5 von oben. Stecke schwarze Stifte von links in Loch 10 und 13.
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
Insert the 5L axle at the top and the 3L axle at the bottom. Push the blue pin into hole 7 at the bend, short end first.
Sett 5L-akselen øverst og 3L-akselen nederst. Sett den blå pinnen i hull 7 ved knekken, kort ende først.
Сверху вставьте ось 5L, снизу ось 3L. Вставьте синий штифт коротким концом в отверстие 7 на изгибе.
Stecke oben die 5L-Achse und unten die 3L-Achse ein. Setze den blauen Stift am Knick in Loch 7 ein, kurzes Ende zuerst.
""", BOX)
place(32009, B, -1, *low(16), 'ZX', pitch=tail)
way(110)
pin(0, *low(8), 'x', 32073, G)
pin(0, *low(14), 'x', 6558)
pin(0, *low(16, 4), 'x', 4519, G)

stage(78, 78, RR, """
Fit the bush on the 5L axle and the 13L beam on the blue pin. Push a blue pin through the slot, short end first. Fit the 7L beam on this pin, hole 4 on the 3L axle.
Sett bøssingen på 5L-akselen og 13L-bjelken på den blå pinnen. Skyv en blå pinne gjennom sporet, kort ende først. Sett 7L-bjelken på denne pinnen, hull 4 på 3L-akselen.
Наденьте втулку на ось 5L и балку 13L на синий штифт. Вставьте в прорезь синий штифт коротким концом. Наденьте на него балку 7L, отверстием 4 на ось 3L.
Stecke die Buchse auf die 5L-Achse und den 13L-Träger auf den blauen Stift. Schiebe einen blauen Stift durch den Schlitz, kurzes Ende zuerst. Setze den 7L-Träger auf diesen Stift, Loch 4 auf die 3L-Achse.
""", MORE)
way(112)
place(3713, R, 0, *low(8), 'yz')
way(175)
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
Fit the left 13L beam. Hole 1 goes on the black pin and hole 9 on the axle. Use holes 3, 5, 10 and 13 for the other pins.
Sett på den venstre 13L-bjelken. Sett hull 1 på den svarte pinnen og hull 9 på akselen. Bruk hull 3, 5, 10 og 13 til de andre pinnene.
Установите левую балку 13L. Наденьте её отверстием 1 на чёрный штифт и отверстием 9 на ось. Остальные штифты входят в отверстия 3, 5, 10 и 13.
Setze den linken 13L-Träger auf. Loch 1 kommt auf den schwarzen Stift und Loch 9 auf die Achse. Nimm für die anderen Stifte Loch 3, 5, 10 und 13.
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
Centre the 3L axle at the bend. Push the blue pins in from the left, long end first. Use the hole above the axle and holes 1, 4 and 6 from the top of the middle beam.
Sentrer 3L-akselen ved knekken. Sett inn de blå pinnene fra venstre, lang ende først. Bruk hullet over akselen og hull 1, 4 og 6 ovenfra i midtbjelken.
Вставьте ось 3L в изгиб и выровняйте её. Вставьте синие штифты слева длинным концом. Используйте отверстие над осью и отверстия 1, 4 и 6 сверху в средней балке.
Setze die 3L-Achse mittig am Knick ein. Stecke die blauen Stifte von links ein, langes Ende zuerst. Nimm das Loch über der Achse und Loch 1, 4 und 6 von oben im mittleren Träger.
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
Slide the red 1×2 block onto the left end of the axle. Fit three black pins on the EV3. Insert both blue axle pins from above, round end first.
Skyv den røde 1×2-blokken på venstre akselende. Sett tre svarte pinner i EV3. Sett inn begge de blå akselpinnene ovenfra med rund ende først.
Наденьте красный блок 1×2 на левый конец оси. Вставьте три чёрных штифта в EV3. Вставьте оба синих осевых штифта сверху круглым концом.
Schiebe den roten 1×2-Block auf das linke Achsende. Setze drei schwarze Stifte in den EV3. Stecke beide blauen Achsstifte von oben ein, rundes Ende zuerst.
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
Insert both blue pins into the {0} panel, short end first. Add the red block and the {1} panel. Secure the red tooth with the 2L axle.
Sett begge de blå pinnene i det {2} panelet med kort ende først. Sett på den røde blokken og det {3} panelet. Fest den røde tannen med 2L-akselen.
Вставьте оба синих штифта в {4} панель коротким концом. Наденьте красный блок и {5} панель. Закрепите красный зуб осью 2L.
Stecke beide blauen Stifte mit dem kurzen Ende zuerst in die {6} Verkleidung. Setze den roten Block und die {7} Verkleidung auf. Befestige den roten Zahn mit der 2L-Achse.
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
    way(150*s)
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
Insert two black pins from inside each T beam. Insert the third from outside at the end of the stem. Fit both beams with the stems forward.
Sett inn to svarte pinner fra innsiden av hver T-bjelke. Sett den tredje i enden av stammen utenfra. Fest begge bjelkene med stammen fremover.
Вставьте по два чёрных штифта изнутри в каждую Т-образную балку. Третий вставьте снаружи в конец ножки. Установите обе балки ножками вперёд.
Setze je zwei schwarze Stifte von innen in jeden T-Träger ein. Setze den dritten von außen in das Stegende ein. Befestige beide Träger mit den Stegen nach vorn.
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
Stand the red blocks on the blue pin, 1×3 behind and 3L in front. Push both 3L axles through the motor tabs and lower cross holes.
Sett de røde blokkene på høykant på den blå pinnen, 1×3 bak og 3L foran. Skyv begge 3L-akslene gjennom motorfestene og de nedre krysshullene.
Поставьте красные блоки вертикально на синий штифт, 1×3 сзади и 3L спереди. Вставьте обе оси 3L через ушки мотора и нижние крестовые отверстия.
Setze die roten Blöcke hochkant auf den blauen Stift, 1×3 hinten und 3L vorn. Schiebe beide 3L-Achsen durch die Motorlaschen und die unteren Kreuzlöcher.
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
Hold the red blocks on either side of the 5L beam. Insert the 5L axle through the upper ends and hole 3. Push the 6L axle through the lower ends.
Hold de røde blokkene på hver side av 5L-bjelken. Sett inn 5L-akselen gjennom de øvre endene og hull 3. Skyv 6L-akselen gjennom de nedre endene.
Держите красные блоки по бокам балки 5L. Введите ось 5L через верхние концы и отверстие 3. Проденьте ось 6L через нижние концы.
Halte die roten Blöcke beidseits des 5L-Trägers. Führe die 5L-Achse durch die oberen Enden und Loch 3. Schiebe die 6L-Achse durch die unteren Enden.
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
Fit the red teeth pointing down. From the right, press the snout onto the front pin and the 6L axle into the lower bend.
Sett på de røde tennene med spissene ned. Fra høyre trykker du snuten på den fremre pinnen og 6L-akselen inn i den nedre bøyen.
Наденьте красные зубы остриём вниз. Справа наденьте морду на передний штифт и вставьте ось 6L в нижний изгиб.
Setze die roten Zähne mit den Spitzen nach unten auf. Drücke die Schnauze von rechts auf den vorderen Stift und die 6L-Achse in den unteren Knick.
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
Push the blade axle through the split block and bush. Pin the block to hole 4 at the bend. Insert the blue axle pin cross end first.
Skyv bladakselen gjennom den delte blokken og bøssingen. Fest blokken i hull 4 ved bøyen med en pinne. Sett inn den blå akselpinnen med kryssenden først.
Введите ось лезвия через раздвоенный блок и втулку. Закрепите блок штифтом в отверстии 4 на изгибе. Вставьте синий осевой штифт крестовым концом.
Schiebe die Klingenachse durch den geteilten Block und die Buchse. Befestige den Block mit dem Stift in Loch 4 am Knick. Stecke den blauen Achsstift mit dem Kreuzende zuerst ein.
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
Place the 1×2 block inside the split block. Push the 2L axle through both. From the front insert one black pin above and two below.
Legg 1×2-blokken i den delte blokken. Skyv 2L-akselen gjennom begge. Sett inn én svart pinne øverst og to nederst forfra.
Вложите блок 1×2 в раздвоенный блок. Введите ось 2L через оба блока. Спереди вставьте один чёрный штифт сверху и два снизу.
Lege den 1×2-Block in den geteilten Block. Schiebe die 2L-Achse durch beide. Stecke von vorn oben einen schwarzen Stift ein und unten zwei.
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
Fit the red block on the lower pins. Centre a 3L axle and add a joiner at each end. Fit a 3L axle and a 1×2 block on each side.
Sett den røde blokken på de nederste pinnene. Sentrer en 3L-aksel og sett et skjøtestykke på hver ende. Fest en 3L-aksel og en 1×2-blokk på hver side.
Наденьте красный блок на нижние штифты. Выровняйте ось 3L и наденьте муфты на концы. С каждой стороны поставьте ось 3L и блок 1×2.
Setze den roten Block auf die unteren Stifte. Zentriere eine 3L-Achse und stecke auf jedes Ende eine Hülse. Setze auf jeder Seite eine 3L-Achse und einen 1×2-Block ein.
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
Put a 2L axle in each end of the bent beam. Fit two black pins on each arm. Leave the bend free.
Sett en 2L-aksel i hver ende av den bøyde bjelken. Sett to svarte pinner i hver arm. La bøyen være ledig.
Вставьте по оси 2L в концы изогнутой балки. Вставьте по два чёрных штифта в каждое плечо. Оставьте отверстие на изгибе свободным.
Setze in jedes Ende des gebogenen Trägers eine 2L-Achse. Stecke zwei schwarze Stifte in jeden Arm. Lass den Knick frei.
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
stage(122, 122, [.66, .5, -.56], """
Hold the head in front of the robot. Plug the free end of the 50 cm cable into the back of the jaw motor.
Hold hodet foran roboten. Koble den ledige enden av 50 cm-kabelen til baksiden av kjevemotoren.
Держите голову перед роботом. Подключите свободный конец кабеля 50 см к задней стороне мотора челюсти.
Halte den Kopf vor den Roboter. Stecke das freie Ende des 50-cm-Kabels hinten in den Kiefermotor.
""")
# Keep the head two and a half holes forward until the plug is seated.
POSE[label()] = [(head, lambda at, turn: ([*at[:2], at[2]+50], turn))]
stage(122, 122, FR, """
Push the long blue pin into the red block and the blue axle pins into the lower frame. Keep cable A clear.
Trykk den lange blå pinnen inn i den røde blokken og de blå akselpinnene inn i den nedre rammen. Hold kabel A unna.
Вставьте длинный синий штифт в красный блок, а синие осевые штифты в нижнюю раму. Не зажмите кабель A.
Drücke den langen blauen Stift in den roten Block und die blauen Achsstifte in den unteren Rahmen. Klemme Kabel A nicht ein.
""")
move(head, z=50)
lead(123, [1, -1, .15], '25 cm', """
Plug a 25 cm cable into the back of the infrared sensor. Lead it over the EV3 to port 4, the sensor port farthest from the USB side.
Koble en 25 cm-kabel til baksiden av den infrarøde sensoren. Før den over EV3 til port 4, sensorporten lengst fra USB-siden.
Подключите кабель 25 см к задней стороне инфракрасного датчика. Проведите его над EV3 к порту 4, самому дальнему от стороны USB разъёму датчиков.
Stecke ein 25-cm-Kabel hinten in den Infrarotsensor. Führe es über den EV3 zu Anschluss 4, dem Sensoranschluss am weitesten von der USB-Seite.
""")
stage(124, 124, [1, -1, -.6], """
Press a short white panel onto each red pin at the top of the grey frame. Tilt the tips up slightly to clear the plugs in 1 and 4.
Trykk et kort hvitt panel på hver røde pinne øverst på den grå rammen. Vipp spissene litt opp så pluggene i 1 og 4 går fri.
Наденьте короткие белые панели на красные штифты вверху серой рамы. Слегка приподнимите концы панелей, чтобы они не касались штекеров в портах 1 и 4.
Drücke oben am grauen Rahmen eine kurze weiße Verkleidung auf jeden roten Stift. Hebe die Spitzen leicht an, damit sie die Stecker in 1 und 4 freilassen.
""")
# Each top panel turns on its red pin by the middle hole. Raise the tips 5 degrees from the estimated angle on page 125 to clear the plug latches.
hood = -7-11j + 3j*rect(1, radians(26))
for s in sides:
    way(110*s)
    place(64683 if s > 0 else 64391, W, 3*s, hood.real, hood.imag, 'YX' if s > 0 else 'yx', pitch=26)
near(150)
stage(125, 125, FR, """
DINOR3X is finished. Turn both cranks and move the jaw by hand. Nothing may rub, and no cable may touch a leg.
DINOR3X er ferdig. Drei begge sveivene og beveg kjeven for hånd. Ingenting skal gni, og ingen kabel skal berøre et bein.
DINOR3X готов. Поверните рукой оба кривошипа и подвигайте челюсть. Ничего не должно задевать, и ни один кабель не должен касаться ног.
DINOR3X ist fertig. Drehe beide Kurbeln und bewege den Kiefer von Hand. Nichts darf reiben, und kein Kabel darf ein Bein berühren.
""")
move(range(1, count()+1))

MARKS = True

# The two connectors in front of the cheeks are loose until the 3L axle goes in.
PULL['140'] = PULL['140a'] = [([379], (-60, 0, 0)), ([380], (60, 0, 0)), ([381], (160, 0, 0))]

# Small camera turns keep the sockets clear of their own pins.
for number, view in {
    13: [-.66, -.37, -.66], 27: [-.12, -.88, -.45], 30: [-.67, -.57, -.47],
    36: [.58, -.57, -.58], 46: [-.53, -.37, -.76], 68: [.53, -.37, -.76],
    71: [-.56, -.17, -.81], 97: [.7, -.7, -1], 123: [.58, -.57, .58], 124: [.66, -.37, .66],
    135: [-.35, -.57, .74], 138: [.33, .62, .71], 144: [.39, -.37, .84],
    150: [0, -.12, .97], 152: [0, -.98, .15], 155: [.47, -.87, .17]
}.items():
    STEPS[number-1] = (*STEPS[number-1][:4], view)


def reverse_view(n, eye, margin=70):
    """Another view of the same move, cropped around the connections."""
    first = sum(len(step[3]) for step in STEPS[:n-1])
    start = sum(len(step[3]) for step in STEPS[:FOCUS[n]-1])
    end = first + len(STEPS[n-1][3])
    views = DETAILS.setdefault(n, [])
    main = f'{n:02}'
    key = main + 'abcdef'[len(views)]
    for table in (PULL, POSE, ARROWS):
        if main in table:
            table[key] = table[main]
    views.append((eye, range(start, first), first, end))
    if margin:
        CLOSE[key] = margin


CLOSE = {}
for number, view in {
    9: [-.33, .62, -.71], 11: [-.33, .82, -.47], 12: [.35, -.57, -.74],
    45: [.53, -.48, -.73], 67: [-.53, -.48, -.73],
    29: [-.74, -.57, .35], 30: [.67, -.57, -.47], 49: [.9, .37, -.24],
    81: [-.24, .37, -.9], 82: [-.84, .37, -.39], 91: [-.66, .37, -.66],
    128: [.55, -.74, -.38], 137: [.66, .37, .66], 153: [.27, -.88, -.38],
    154: [-.41, .77, -.49], 157: [-.33, -.88, -.33]
}.items():
    reverse_view(number, view)

# Sections show the stepped axles, the cranks in both hubs and the bevel drive in the head.
SECTIONS = {}
for number, axis, show in (
    (15, 53, [1, 14, 52]), (18, 62, [61, 63]), (20, 67, [64, 65]),
    (21, 67, [64, 65, 69, 70]), (26, 82, [83, 84, 85, 86]),
    (32, 103, [102, 104]), (34, 106, [23, 61, 105]), (35, 109, [27, 102, 108]),
    (89, 230, [219, 223, 226, 229]), (90, 232, [231, 233, 234, 236, 237]),
    (97, 248, [247, 251]), (98, 248, [247, 251, 255]),
    (117, 308, [304, 305, 309, 310]), (118, 312, [305, 311]),
    (120, 312, [305, 311, 313, 314]), (140, 381, [359, 379, 380]),
):
    SECTIONS[number] = [dict(axis=axis, show=show, eye=[0, -1, 0], width=54,
                             parked=number in (20, 118))]

# Preassembly details stop before the cross axles slide through.
def sockets(n, eye, installed, new_ids, pull):
    views = DETAILS.setdefault(n, [])
    label = f'{n:02}' + 'abcde'[len(views)]
    views.append((eye, [i-1 for i in installed], new_ids[0]-1, new_ids[-1]))
    PULL[label] = pull


for side in (1, -1):
    sockets(15, [.6, side, -.5], [38, 42], [52], [([52], (0, -85, 0))])
    sockets(127, [.6, -.5, side], [340], [341, 342], [([341], (0, 0, -80)), ([342], (0, 0, 80))])
    sockets(145, [.6, -.5*side, side], [394, 395], [396], [([396], tilted(CREST, out=80))])
for number, arm, side in ((87, 223, 1), (88, 226, -1)):
    sockets(number, [.58*side, -.46, -.72], [], [arm, arm+1, arm+2],
            [([arm+1], (90*side, 0, 0)), ([arm+2], (90*side, 0, 0))])
reverse_view(89, [.54, -.57, -.62])
reverse_view(123, [.47, -.74, .47])
reverse_view(116, [-.24, -.53, -.74])
reverse_view(125, [.55, .8, .5])
reverse_view(133, [.57, -.64, .52], 0)
reverse_view(134, [.59, -.42, .69], 0)
sockets(140, [.4, -.48, .78], [359], [379, 380, 381], PULL["140"])
SECTIONS[133] = [dict(axis=362, show=[359, 360, 361], eye=[0, -1, 0], width=55)]
# Show the axle entering the cross hole without the sides of the fork.
sockets(120, [.7, -.34, .62], [312,313], [314], [([314], (0, -80, 0))])
ARROWS["120a"] = ARROWS["120"]
# Isolate the three head connections from the surrounding shell.
for side in (-1, 1):
    sockets(155, [.6, -.45, side], [64, 92, 95], range(340, 349), [(range(340, 349), (0, 0, 130))])
for number, axle, beam, arm, bush in (
    (44, 138, 131, 137, 139), (54, 160, 153, 159, 161),
    (66, 189, 182, 188, 190), (76, 211, 204, 210, 212)
):
    SECTIONS[number] = [dict(axis=axle, show=[beam, arm, bush], eye=[0, -1, 0], width=50)]

# Access for six AA cells. Keep each white side assembly intact.
EXTRA = [(159, ['Change the batteries', 'Bytt batterier', 'Замена батареек', 'Batterien wechseln'])]
OFF = {159, 160, 161, 162, 163}
BARE = {159, 160, 161, 163}
keep = [brick, 273, 274, 275, 291, 292, 293]
GONE = []


def remove_sides(page, words, left, right, reach):
    stage(page, page, RL, words)
    PULL[label()] = [(left, (-reach, 0, 0)), (right, (reach, 0, 0))]
    reverse_view(len(STEPS), RR, 110)
    GONE.append((len(STEPS)+1, 164, [*left, *right]))


remove_sides(124, """
Switch off the EV3. Pull the two short top panels sideways off the red pins.
Slå av EV3. Trekk de to korte toppanelene ut til siden fra de røde pinnene.
Выключите EV3. Снимите две короткие верхние панели с красных штифтов в стороны.
Schalte den EV3 aus. Ziehe die beiden kurzen oberen Verkleidungen seitlich von den roten Stiften.
""", [428], [429], 110)
remove_sides(88, """
Pull both white sides off the EV3. Keep each pair of panels together.
Trekk begge de hvite sidene av EV3. La hvert par med paneler henge sammen.
Снимите обе белые боковины с EV3. Не разделяйте панели в каждой паре.
Ziehe beide weißen Seitenteile vom EV3 ab. Lass die Verkleidungen paarweise zusammen.
""", list(range(283, 290)), list(range(297, 304)), 130)
remove_sides(87, """
Pull the two black 5L beams off sideways. Leave the black pins in the EV3.
Trekk de to svarte 5L-bjelkene ut til siden. La de svarte pinnene sitte i EV3.
Снимите две чёрные балки 5L в стороны. Оставьте чёрные штифты в EV3.
Ziehe beide schwarzen 5L-Träger seitlich ab. Lass die schwarzen Stifte im EV3.
""", [282], [296], 100)
stage(68, 68, [-.17, -.87, .47], """
Press the latches and unplug all five cables from the EV3. Move the loose ends aside.
Trykk på låsene og trekk alle fem kablene ut av EV3. Legg de løse endene til side.
Нажмите на защёлки и отсоедините все пять кабелей от EV3. Отведите свободные концы в стороны.
Drücke die Riegel und ziehe alle fünf Kabel aus dem EV3. Lege die losen Enden zur Seite.
""")
reverse_view(162, [.41, -.77, -.49], 80)
# Show the three motor plugs from below, clear of the crest.
DETAILS[162].append(([.04, .67, .63], [brick-1, 22, 26, 303], count(), count()))
CLOSE["162b"] = 80
stage(67, 67, RR, """
Lift the EV3 straight off the four pins. Keep the cables clear.
Løft EV3 rett opp fra de fire pinnene. Hold kablene unna.
Снимите EV3 с четырёх штифтов строго вверх. Отведите кабели в стороны.
Hebe den EV3 gerade von den vier Stiften ab. Halte die Kabel zur Seite.
""")
PULL['163'] = [(keep, (0, -165, 0))]
stage(67, 67, [.5, .35, -.85], """
Open the lid and replace all 6 AA batteries. Put everything back in reverse order. Check the cables against steps 83 to 86 and 156.
Åpne lokket og bytt alle 6 AA-batteriene. Sett alt tilbake i motsatt rekkefølge. Sjekk kablene i trinn 83 til 86 og 156.
Откройте крышку и замените все 6 батареек AA. Соберите всё в обратном порядке. Сверьте кабели с шагами 83–86 и 156.
Öffne den Deckel und wechsle alle 6 AA-Batterien. Baue alles in umgekehrter Reihenfolge zusammen. Prüfe die Kabel in Schritt 83 bis 86 und 156.
""")
GONE.append((164, 164, [i for i in range(1, count()+1) if i not in keep]))
LID = {'164': (brick, 110)}
PULL['164'] = [(keep, (0, 0, 0))]

# Centre lines from the device to the brick, in LDU. Use independent paths
# for the loose plugs when the EV3 is lifted out for a battery change.
ROUTES = {
    'B': [
        [-60.0, 59.0, -244.0], [-60.0, 59.0, -250.0], [-85.27, 55.62, -277.99],
        [-111.41, 21.09, -250.4], [-121.53, -53.72, -204.75], [-82.61, -86.19, -184.29],
        [-38.86, -91.71, -176.94], [-24.97, -140.02, -155.95], [-24.0, -224.26, -115.93],
        [-12.0, -233.05, -0.35], [-6.0, -223.91, 106.27], [-15.0, -175.93, 152.71],
        [-29.0, -122.0, 150.0], [-29.0, -122.0, 144.0],
    ],
    'C': [
        [60.0, 59.0, -244.0], [60.0, 59.0, -254.39], [85.77, 57.57, -280.4],
        [111.52, 19.62, -250.76], [117.43, -52.57, -204.59], [86.23, -85.65, -171.11],
        [42.58, -106.48, -156.75], [23.44, -154.47, -155.38], [17.96, -222.99, -117.5],
        [11.0, -232.0, -1.21], [11.0, -226.0, 108.36], [4.0, -177.86, 156.02],
        [-1.0, -122.0, 150.71], [-1.0, -122.0, 144.0],
    ],
    '1': [
        [0.0, 154.0, -54.0], [0.0, 180.84, -54.0], [-16.24, 190.99, -142.32],
        [-16.26, 125.33, -227.06], [-4.06, 51.98, -218.19], [-4.05, 0.09, -220.32],
        [-11.01, -41.75, -212.03], [-21.04, -40.94, -177.36], [-45.74, -84.08, -160.95],
        [-57.0, -122.0, -150.0], [-57.0, -122.0, -144.0],
    ],
    'A': [
        [0.0, 62.0, 24.0], [0.0, 62.0, 11.68], [0.72, 82.18, -7.85],
        [12.42, 149.96, -22.9], [23.01, 174.97, -107.73], [12.56, 119.98, -222.87],
        [2.36, 54.91, -232.43], [3.14, -3.2, -231.18], [10.97, -35.53, -214.6],
        [20.95, -44.47, -173.37], [8.33, -147.54, -167.88], [-6.02, -233.82, -128.88],
        [-29.0, -254.0, -18.0], [-25.0, -227.0, 103.0], [-54.0, -171.0, 149.0],
        [-56.0, -147.0, 169.0], [-57.0, -122.0, 155.98], [-57.0, -122.0, 144.0],
    ],
    '4': [
        [0.0, -66.0, 186.0], [0.0, -66.0, 172.58], [15.56, -97.73, 157.1],
        [27.57, -176.37, 140.18], [28.01, -228.47, 102.05], [26.47, -230.85, -0.01],
        [32.21, -229.43, -103.68], [35.17, -155.9, -151.49], [47.25, -131.18, -165.97],
        [57.0, -122.0, -150.0], [57.0, -122.0, -144.0],
    ],
}
LOOSE = {
    'B': ROUTES['B'][:2] + [
        [-85.06, 55.61, -277.93], [-111.08, 21.42, -250.05], [-121.18, -53.68, -204.92],
        [-82.51, -85.91, -184.25], [-39.2, -92.0, -176.8], [-24.9, -140.07, -156.08],
        [-33, -228, -158], [-48, -317, -194], [-45, -367, -308],
        [-72, -351, -449],
    ],
    'C': ROUTES['C'][:8] + [
        [27, -225, -155], [20, -315, -190], [24, -363, -305],
        [42, -331, -450],
    ],
    '1': ROUTES['1'][:4] + [
        [-3, 52, -218], [-3, 0, -220], [-11.01, -41.75, -212.03],
        [-21.04, -40.94, -177.36], [-47, -65, -160], [-75, -90, -155],
        [-115, -101, -152],
    ],
    'A': ROUTES['A'][:11] + [
        [1, -228, -165], [0, -316, -226], [-5, -334, -351],
        [-16, -225, -510],
    ],
    '4': ROUTES['4'][:3] + [
        [24, -173, 149], [36, -257, 149], [81, -349, 179],
        [169, -365, 240], [240, -352, 289], [266, -339, 307],
    ],
}

LEADS = {}
for port, start, device, length in (
    ('B', 83, 23, 35), ('C', 84, 27, 35), ('1', 85, 7, 25), ('A', 86, 304, 50), ('4', 156, 373, 25)
):
    seated = dict(ends='device brick', points=ROUTES[port])
    ways = [(start, seated)]
    if port == 'A':
        waiting = dict(ends='brick', level=[0, 1, 0], points=[[0, 62, 38], *ROUTES[port][1:]], until=115)
        held = dict(ends='device brick', away=True, points=[
            [0, 62, 74],
            [0, 62, 55],
            [0, 76, 20], *ROUTES[port][3:]
        ])
        ways = [(86, waiting), (154, held), (156, seated)]
    ways.append((162, dict(ends='device', points=LOOSE[port], level=[0, 1 if port == '1' else -1, 0])))
    LEADS[port] = dict(cm=length, brick=brick, device=device, by=brick, ways=ways)

reverse_view(83, [-1, -.7, 1], 0)
reverse_view(84, [1, -.7, 1], 0)
reverse_view(85, [-.6, 1.4, -.7], 80)
reverse_view(86, [.41, .77, .49], 0)
reverse_view(156, [1, -.55, -1], 80)
# Show both ends of the infrared cable without the side panels and legs.
DETAILS[156].append(([1, -.12, -.18], [brick-1, 372], count(), count()))
CLOSE["156b"] = 75
