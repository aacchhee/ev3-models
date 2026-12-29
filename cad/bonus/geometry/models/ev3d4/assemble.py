"""EV3D4 by Vassilis Chryssanthakopoulos and the separate controller of the last 24 pages.

One step for each numbered step of the LEGO booklet, two or more for a long one.
LDraw units: 20 are one stud, +Y down. The robot looks along -Z and +X is on its left.
Each unit has its own axes, turned about X. use() chooses them for put(), way() and the camera.
"""
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import basis, part, radians, cos, sin

SITE = dict(title='EV3D4', designer='Vassilis Chryssanthakopoulos', cables={'25 cm': 3, '35 cm': 2, '50 cm': 1}, ports={
    'A': ['medium motor, turns the head', 'mellomstor motor, dreier hodet', 'средний мотор, поворачивает голову', 'mittlerer Motor, dreht den Kopf'],
    'B': ['large motor, leg on the left when you face the screen', 'stor motor, beinet til venstre når du ser på skjermen', 'большой мотор, нога слева, если смотреть на экран', 'großer Motor, Bein links, wenn du auf das Display schaust'],
    'C': ['large motor, leg on the right when you face the screen', 'stor motor, beinet til høyre når du ser på skjermen', 'большой мотор, нога справа, если смотреть на экран', 'großer Motor, Bein rechts, wenn du auf das Display schaust'],
    '1': ['touch sensor', 'trykksensor', 'датчик касания', 'Berührungssensor'],
    '3': ['colour sensor', 'fargesensor', 'датчик цвета', 'Farbsensor'],
    '4': ['infrared sensor', 'infrarød sensor', 'инфракрасный датчик', 'Infrarotsensor']})
SHA256 = 'c21862e51b9eb8dbe4928cfd69cbf3030f2f5132354c906e3c52c11c18db7dca'
EYE = [.65, -.41, -.64]
STEPS = []
FOCUS, DETAILS, POSE, PULL, ARROWS, ZOOM, CABLES, PARKED = {}, {}, {}, {}, {}, {}, {}, {}  # See bonus.py.
WHITE, BLACK, RED, BLUE, GREY, DARK, TAN, GOLD, YELLOW = 15, 0, 4, 1, 71, 72, 19, 28, 14
BOX, MORE = 'box', 'more'
SIDES = -1, 1
WAY = 0, 0, 0
apart = 0  # The controller lies beside the robot.
home = 1  # First step of the unit in work. Its pictures begin there.
unit = None  # First step of the smaller unit on the table.


def frame(angle, y=0, z=0, base=(0, 0, 0)):
    """Axes of a unit pitched about x, placed on the axes of another one."""
    c, s = cos(radians(base[0])), sin(radians(base[0]))
    return base[0]+angle, base[1]+c*y-s*z, base[2]+s*y+c*z


def use(axes):
    global pitch
    pitch = cos(radians(axes[0])), sin(radians(axes[0])), axes[1], axes[2]


def turned(x, y, z):
    """A direction of the unit in the world."""
    c, s = pitch[:2]
    return x, c*y-s*z, s*y+c*z


def place(x, y, z):
    x, y, z = turned(x, y, z)
    return x+apart, pitch[2]+y, pitch[3]+z


def seen(eye):
    """The side the camera stands on and the direction that is up, both in the axes of the unit."""
    return [*turned(*eye[:3]), *turned(*(eye[3:] or (0, -1, 0)))]


def stage(first, last, eye, text, table=False):
    """Pages of the booklet, camera side and one line of text per language.

    On the table only the smaller unit in work is drawn, with table=BOX only the parts of this
    step, as in the small yellow box of the booklet. table=MORE goes on with the parts in the box.
    """
    global rows, unit
    rows = []
    STEPS.append((first, last, text.strip().split('\n'), rows, seen(eye)))
    n = len(STEPS)
    unit = table and (unit or n)
    FOCUS[n] = {BOX: n, MORE: FOCUS.get(n-1)}.get(table, unit or home)
    way()


def begin(first=None):
    """The next step begins a new unit. begin(1) goes back to the whole robot."""
    global home
    home = first or len(STEPS)+1


def count():
    return sum(len(step[3]) for step in STEPS)


def since(step):
    """The #n of all parts from this step on."""
    return range(1+sum(len(s[3]) for s in STEPS[:step-1]), count()+1)


def way(x=0, y=0, z=0):
    """Draw the next parts of this step pulled back by this much."""
    global WAY
    WAY = turned(x, y, z)


def label():
    return f'{len(STEPS):02}'


def move(parts, x=0, y=0, z=0):
    """Draw these #n pulled back too. Without a shift they only keep their full colour."""
    PULL.setdefault(label(), []).append((parts, turned(x, y, z)))


def dock(x=0, y=0, z=0, start=None):
    """The unit from the table goes in now, or all parts from step start on. It has its full colour."""
    move(since(start or FOCUS[len(STEPS)-1]), x, y, z)


def carry(parts, x=0, y=0, z=0):
    """Draw these #n in full colour at another place, where move() finds no straight arrow of its own."""
    shift = turned(x, y, z)
    move(parts)
    POSE.setdefault(label(), []).append((set(parts), lambda pos, m: ([a+b for a, b in zip(pos, shift)], m)))


def push(parts, x=0, y=0, z=0):
    """These #n waited off their seat since they came in. This step pushes them home."""
    for i in parts:
        PARKED[i] = len(STEPS), turned(x, y, z)


def arrow(*points):
    """An arrow through these places of the unit."""
    ARROWS.setdefault(label(), []).append([place(*p) for p in points])


def behind(eye, pale=None, zoom=0):
    """Draw the step a second time from another side. pale lists the #n of earlier parts to show."""
    n = len(STEPS)
    if pale is None:
        pale = range(since(FOCUS[n])[0], count()-len(rows)+1)
    DETAILS[n] = [(seen(eye), [i-1 for i in pale], count()-len(rows), count())]
    for table in (PULL, ARROWS):
        table[label()+'a'] = table.setdefault(label(), [])
    if zoom:
        ZOOM[label()+'a'] = zoom


def near(distance=120):
    """Frame the new parts with this much of the model around them."""
    ZOOM[label()] = distance


def lead(first, last, eye, length, text, *points):
    """One cable, drawn as an arrow from the port along its way to the plug."""
    stage(first, last, eye, text)
    CABLES[len(STEPS)] = {length: 1}
    arrow(*points)


def matrix(code, angle=0, axis='x'):
    # First two local axes in the unit, third chosen by the right-hand rule.
    if len(code) == 2:
        u, v = code
        w = next(a for a in 'xyz' if a not in code.lower())
        code += w if ((u+v+w).lower() in ('xyz', 'yzx', 'zxy')) == (u.isupper() == v.isupper()) else w.upper()
    m = list(basis(code))
    i = ('xyz'.index(axis)+1) % 3
    j = (i+1) % 3
    c, s = cos(radians(angle)), sin(radians(angle))
    for a, b in zip(range(i*3, i*3+3), range(j*3, j*3+3)):
        m[a], m[b] = c*m[a]-s*m[b], s*m[a]+c*m[b]
    return m


def put(pid, col, x, y, z, code='xy', angle=0, axis='x'):
    m = matrix(code, angle, axis)
    c, s = pitch[:2]
    part(rows, pid, col, *place(x, y, z),
         [*m[:3], *(c*i-s*j for i, j in zip(m[3:6], m[6:])), *(s*i+c*j for i, j in zip(m[3:6], m[6:]))])
    if any(WAY):
        PULL.setdefault(label(), []).append(([count()], WAY))


PINS = {2780: BLACK, 6558: BLUE, 43093: BLUE, 32054: RED, 3673: GREY, 6628: BLACK, 87082: GREY, 32556: TAN}


def pin(x, y, z, code='xy', pid=2780):
    """The first letter is the way of the long end of 6558 and 32556 and of the cross end of 43093."""
    put(pid, PINS[pid], x, y, z, code)


def beam(n, x, y, z, code='xy', col=BLACK, angle=0, axis='x'):
    put({2: 60483, 3: 32523, 5: 32316, 7: 32524, 9: 40490, 11: 32525, 13: 41239, 15: 32278}[n],
        col, x, y, z, code, angle, axis)


# The axes of the units. The foot stands on its toe and its wheel, everything else follows from it.
ROBOT = frame(0)
FOOT = frame(9.149748)
SHIN = -36.869898  # 3:4 slope, so that two axles of the ankle fit the bent beam.
ANKLE = frame(SHIN, -16, 132, FOOT)
SPINE = frame(-90, -220, 20, ANKLE)
LEG = frame(143.130102, -144, 208, SPINE)
WHEEL = frame(-22.619865, base=LEG)
HEAD = frame(90, 60, -160, SPINE)

# Pages 2-12. The spine lies on its back: +x to the right, the end of the neck at -z.
use(SPINE)
BELOW = [-.5, .62, -.6, 0, 1, 0]
stage(2, 2, EYE, """
Lay the grey frame flat. Count the holes of each long side from the same short end. Put black pins into holes 1 and 5 from above and into hole 2 from outside.
Legg den grå rammen flatt. Tell hullene på hver langside fra samme kortside. Sett svarte pinner i hull 1 og 5 ovenfra og i hull 2 utenfra.
Положите серую раму плашмя. Считайте отверстия на обеих длинных сторонах от одной и той же короткой стороны. Вставьте чёрные штифты в отверстия 1 и 5 сверху, а в отверстие 2 вставьте снаружи.
Lege den grauen Rahmen flach hin. Zähle die Löcher jeder langen Seite von derselben kurzen Seite aus. Stecke schwarze Stifte von oben in die Löcher 1 und 5 und von außen in Loch 2.
""")
put(64179, GREY, 0, 0, 0)
for s in SIDES:
    way(y=-60)
    for z in (60, -20):
        pin(40*s, -10, z, 'yx')
    way(x=60*s)
    pin(50*s, 0, 40)
stage(3, 3, EYE, """
Put four grey pins with a hole into the other end of the frame. Two go into the corners from below. Two go into hole 6 of the long sides from outside, counted as before.
Sett fire grå pinner med hull i den andre enden av rammen. To går inn i hjørnene nedenfra. To går inn i hull 6 på langsidene utenfra, talt som før.
Вставьте четыре серых штифта с отверстием в другой конец рамы. Два входят снизу в углы. Два входят снаружи в отверстие 6 длинных сторон, считая как прежде.
Stecke vier graue Stifte mit Loch in das andere Ende des Rahmens. Zwei kommen von unten in die Ecken. Zwei kommen von außen in Loch 6 der langen Seiten, gezählt wie vorher.
""")
for s in SIDES:
    way(y=60)
    pin(40*s, 20, -60, 'yx', 87082)
    way(x=60*s)
    pin(60*s, 0, -40, 'xy', 87082)
stage(4, 4, EYE, """
Press a red 11L beam onto the two upright pins on each side, with holes 1 and 5. The long end reaches past the frame. Put a red pin with stop into hole 9 from above and a black pin into hole 10 from below.
Trykk en rød 11L-bjelke på de to loddrette pinnene på hver side, med hull 1 og 5. Den lange enden stikker ut forbi rammen. Sett en rød pinne med stopp i hull 9 ovenfra og en svart pinne i hull 10 nedenfra.
С каждой стороны наденьте красную балку 11L на два вертикальных штифта отверстиями 1 и 5. Длинный конец выступает за раму. Вставьте красный штифт с упором в отверстие 9 сверху, а чёрный штифт в отверстие 10 снизу.
Drücke auf jeder Seite einen roten 11L-Träger mit den Löchern 1 und 5 auf die zwei senkrechten Stifte. Das lange Ende ragt über den Rahmen hinaus. Stecke einen roten Stift mit Anschlag von oben in Loch 9 und einen schwarzen Stift von unten in Loch 10.
""")
for s in SIDES:
    way(y=-60)
    beam(11, 40*s, -20, 80, 'xy', RED)
    way(y=-130)
    pin(40*s, -20, 140, 'yx', 32054)
    way(y=60)
    pin(40*s, -10, 160, 'yx')
stage(5, 5, BELOW, """
Turn the model over. Lay the medium motor between the red beams, its red hub at the end with the grey pins. Push a long blue pin, long end first, through hole 4 of each long side into the motor.
Snu modellen opp ned. Legg den mellomstore motoren mellom de røde bjelkene, med det røde navet i enden med de grå pinnene. Skyv en lang blå pinne, den lange enden først, gjennom hull 4 på hver langside og inn i motoren.
Переверните модель. Положите средний мотор между красными балками, красной ступицей к концу с серыми штифтами. С каждой стороны вставьте длинный синий штифт длинным концом через отверстие 4 рамы в мотор.
Drehe das Modell um. Lege den mittleren Motor zwischen die roten Träger, die rote Nabe an das Ende mit den grauen Stiften. Schiebe auf jeder langen Seite einen langen blauen Stift, langes Ende zuerst, durch Loch 4 in den Motor.
""")
put(99455, WHITE, 0, -40, -70)
for s in SIDES:
    way(x=80*s)
    pin(40*s, 0, 0, 'Xy' if s > 0 else 'xy', 6558)
stage(6, 6, EYE, """
Turn the model back. Press a grey block with four pins upright onto each side of the motor, in front of the red beam. Put a black pin from outside into the hole of the grey pin below it.
Snu modellen tilbake. Trykk en grå blokk med fire pinner loddrett på hver side av motoren, foran den røde bjelken. Sett en svart pinne utenfra i hullet i den grå pinnen under.
Переверните модель обратно. С каждой стороны мотора наденьте вертикально серый блок с четырьмя штифтами, перед красной балкой. В отверстие серого штифта под ним вставьте снаружи чёрный штифт.
Drehe das Modell zurück. Drücke auf jede Seite des Motors aufrecht einen grauen Block mit vier Stiften, vor den roten Träger. Stecke von außen einen schwarzen Stift in das Loch des grauen Stifts darunter.
""")
for s in SIDES:
    way(x=70*s)
    put(48989, GREY, 40*s, -40, -60, 'zy')
    pin(50*s, 20, -60)
stage(7, 7, EYE, """
Press a large L beam onto the three pins on each side, long arm down, short arm towards the red beam. Put two black pins into the front of each grey block.
Trykk en stor L-bjelke på de tre pinnene på hver side, med den lange armen ned og den korte armen mot den røde bjelken. Sett to svarte pinner i fronten av hver grå blokk.
С каждой стороны наденьте на три штифта большую Г-образную балку, длинным плечом вниз, коротким к красной балке. Спереди вставьте в каждый серый блок два чёрных штифта.
Drücke auf jeder Seite einen großen L-Träger auf die drei Stifte, den langen Arm nach unten, den kurzen zum roten Träger. Stecke vorn in jeden grauen Block zwei schwarze Stifte.
""")
for s in SIDES:
    way(x=60*s)
    put(32526, BLACK, 60*s, 20, -60, 'zX')
    way(z=-70)
    for y in (-60, -20):
        pin(40*s, y, -70, 'zx')
stage(8, 8, EYE, """
Put two long tan pins into the face of the motor, level with the red hub. Put two long blue pins into the holes below. All four go in with the short end, up to the collar.
Sett to lange beige pinner i fronten av motoren, i høyde med det røde navet. Sett to lange blå pinner i hullene under. Alle fire går inn med den korte enden, helt til kragen.
Вставьте два длинных бежевых штифта в торец мотора на высоте красной ступицы. В отверстия под ними вставьте два длинных синих штифта. Все четыре входят коротким концом, до буртика.
Stecke zwei lange beige Stifte auf Höhe der roten Nabe in die Stirnseite des Motors. Stecke zwei lange blaue Stifte in die Löcher darunter. Alle vier kommen mit dem kurzen Ende bis zum Bund hinein.
""")
way(z=-70)
for s in SIDES:
    pin(20*s, -40, -80, 'Zx', 32556)
    pin(20*s, 0, -80, 'Zx', 6558)
stage(9, 9, EYE, """
Press an upright 5L beam onto the two black pins on each side, with holes 1 and 3 from the top.
Trykk en loddrett 5L-bjelke på de to svarte pinnene på hver side, med hull 1 og 3 ovenfra.
С каждой стороны наденьте на два чёрных штифта вертикальную балку 5L отверстиями 1 и 3 сверху.
Drücke auf jeder Seite einen aufrechten 5L-Träger auf die zwei schwarzen Stifte, mit den Löchern 1 und 3 von oben.
""")
way(z=-80)
for s in SIDES:
    beam(5, 40*s, -20, -80, 'xzY')
stage(10, 10, EYE, """
Build the nose on the table. Push two long blue pins, short end first, into the side of a long white panel. Slide a 9L beam onto them with holes 3 and 5, then the mirror-image panel.
Bygg nesen på bordet. Skyv to lange blå pinner, den korte enden først, inn i siden på et langt hvitt panel. Skyv på en 9L-bjelke med hull 3 og 5, og deretter det speilvendte panelet.
Соберите нос на столе. Вставьте в боковую сторону длинной белой панели два длинных синих штифта коротким концом. Наденьте на них балку 9L отверстиями 3 и 5, затем зеркальную панель.
Baue die Nase auf dem Tisch. Schiebe zwei lange blaue Stifte, kurzes Ende zuerst, in die Seite einer langen weißen Verkleidung. Schiebe einen 9L-Träger mit den Löchern 3 und 5 darauf, danach die spiegelbildliche Verkleidung.
""", table=True)
put(64681, WHITE, -20, -100, -60, 'Yx')
way(x=65)
for z in (-20, 20):
    pin(0, -100, z, 'xy', 6558)
way(x=145)
beam(9, 0, -100, 20, 'yx')
way(x=225)
put(64393, WHITE, 20, -100, -60, 'yX')
stage(10, 10, EYE, """
Put three black pins into the thick end of each panel. Press a large L beam onto the two lower pins of each panel, the long arms down in the middle. Press a 3L beam across both panels onto the two upper pins.
Sett tre svarte pinner i den tykke enden av hvert panel. Trykk en stor L-bjelke på de to nederste pinnene i hvert panel, med de lange armene ned i midten. Trykk en 3L-bjelke på de to øverste pinnene, på tvers av begge panelene.
Вставьте по три чёрных штифта в толстый конец каждой панели. На два нижних штифта каждой панели наденьте большую Г-образную балку, длинными плечами вниз посередине. На два верхних штифта поперёк обеих панелей наденьте балку 3L.
Stecke drei schwarze Stifte in das dicke Ende jeder Verkleidung. Drücke auf die zwei unteren Stifte jeder Verkleidung einen großen L-Träger, die langen Arme in der Mitte nach unten. Drücke einen 3L-Träger quer über beide Verkleidungen auf die zwei oberen Stifte.
""", table=True)
for s in SIDES:
    way(z=-80)
    for x, y in (20, -100), (20, -80), (60, -80):
        pin(x*s, y, -70, 'zx')
    way(z=-225)
    put(32526, BLACK, 20*s, 0, -80, 'xz' if s > 0 else 'XZ')
beam(3, 0, -100, -80, 'yzx')
stage(10, 10, EYE, """
Slide the nose over the front of the motor. The two long arms go onto the tan and blue pins with their lower holes 3 and 5, counted from the top.
Skyv nesen inn over fronten av motoren. De to lange armene går på de beige og blå pinnene med hull 3 og 5, talt ovenfra.
Наденьте нос на переднюю сторону мотора. Два длинных плеча садятся на бежевые и синие штифты отверстиями 3 и 5, считая сверху.
Schiebe die Nase über die Vorderseite des Motors. Die zwei langen Arme kommen mit den Löchern 3 und 5, von oben gezählt, auf die beigen und blauen Stifte.
""")
carry(since(FOCUS[len(STEPS)-1]), z=-150)
for x, y in (-20, 0), (20, -40), (20, 0):
    arrow((x, y, -220), (x, y, -112))
stage(11, 11, EYE, """
Press a short bent beam onto the tan and the blue pin on each side, with holes 2 and 4. Hole 4 is the bend. The lower arms point outwards.
Trykk en kort bøyd bjelke på den beige og den blå pinnen på hver side, med hull 2 og 4. Hull 4 er i bøyen. De nederste armene peker utover.
С каждой стороны наденьте на бежевый и синий штифты короткую изогнутую балку отверстиями 2 и 4. Отверстие 4 находится на изгибе. Нижние плечи направлены наружу.
Drücke auf jeder Seite einen kurzen gebogenen Träger mit den Löchern 2 und 4 auf den beigen und den blauen Stift. Loch 4 liegt am Knick. Die unteren Arme zeigen nach außen.
""")
way(z=-105)
for s in SIDES:
    put(32348, BLACK, 20*s, -60, -100, 'xZ' if s > 0 else 'Xz')
use(ROBOT)
CHEST = [.65, -.39, -.65]
stage(12, 12, CHEST, """
Stand the model up, the red beams down. Plug a 25 cm cable into the medium motor from below. Lead it up in front of the grey frame, the free end stays above.
Reis modellen med de røde bjelkene ned. Koble en 25 cm-kabel til den mellomstore motoren nedenfra. Før den opp foran den grå rammen, den ledige enden blir øverst.
Поставьте модель вертикально, красными балками вниз. Подключите кабель 25 см к среднему мотору снизу. Проведите его вверх перед серой рамой, свободный конец остаётся сверху.
Stelle das Modell auf, die roten Träger nach unten. Stecke ein 25-cm-Kabel von unten in den mittleren Motor. Führe es vor dem grauen Rahmen nach oben, das freie Ende bleibt oben.
""")
CABLES[len(STEPS)] = {'25 cm': 1}
use(SPINE)
arrow((0, 45, -150), (0, 40, -60), (0, 35, 110), (0, 10, 170), (0, -40, 160), (0, -40, 118))

# Pages 13-24. The centre foot. Its toe hole is the origin, the long leg of the bent beam runs back along z.
begin()
use(FOOT)
UNDER = [.28, .76, -.59, .81, -.51, -.29]
stage(13, 13, EYE, """
Start the centre foot with a long bent beam. Push a grey 3L axle halfway through each cross hole at the ends. Push long blue pins, long end first and up to the collar, through holes 2, 5 and 7. Hole 7 is the bend.
Begynn på midtfoten med en lang bøyd bjelke. Skyv en grå 3L-aksel halvveis gjennom krysshullet i hver ende. Skyv lange blå pinner, den lange enden først og helt til kragen, gjennom hull 2, 5 og 7. Hull 7 er i bøyen.
Начните среднюю стопу с длинной изогнутой балки. Проденьте до середины серую ось 3L через крестовое отверстие на каждом конце. Вставьте длинные синие штифты длинным концом до буртика в отверстия 2, 5 и 7. Отверстие 7 находится на изгибе.
Beginne den mittleren Fuß mit einem langen gebogenen Träger. Schiebe durch das Kreuzloch an jedem Ende eine graue 3L-Achse bis zur Hälfte. Schiebe lange blaue Stifte, langes Ende zuerst und bis zum Bund, durch die Löcher 2, 5 und 7. Loch 7 liegt am Knick.
""")
put(32271, BLACK, 0, 0, 0, 'Yx')
way(x=80)
for z in (20, 80, 120):
    pin(0, 0, z, 'Xy', 6558)
way(x=-80)
put(4519, GREY, 0, 0, 0)
put(4519, GREY, 0, -32, 144, 'xy', SHIN)
stage(14, 14, EYE, """
Slide a white blade onto each end of the front blue pin, pointing up and back. Push a red bush onto each end of the front axle.
Skyv et hvitt blad på hver ende av den fremste blå pinnen, slik at det peker opp og bakover. Skyv en rød bøssing på hver ende av den fremste akselen.
Наденьте на оба конца переднего синего штифта по белому лезвию, направленному вверх и назад. На оба конца передней оси наденьте красные втулки.
Schiebe auf jedes Ende des vorderen blauen Stifts eine weiße Klinge, die nach oben und hinten zeigt. Schiebe auf jedes Ende der vorderen Achse eine rote Buchse.
""")
for s in SIDES:
    way(x=60*s)
    put(98347, WHITE, 15*s, 0, 20, 'XyZ', 17.5)
    put(3713, RED, 20*s, 0, 0, 'zy')
stage(15, 15, EYE, """
Slide a second white blade onto each end of the same blue pin. Press a red block with two round holes onto each end of the rear blue pin, with its end hole. Its cross hole hangs down at the back.
Skyv et nytt hvitt blad på hver ende av den samme blå pinnen. Trykk en rød blokk med to runde hull på hver ende av den bakerste blå pinnen, med endehullet. Krysshullet henger ned bak.
Наденьте на оба конца того же синего штифта ещё по белому лезвию. На оба конца заднего синего штифта наденьте крайним отверстием красный блок с двумя круглыми отверстиями. Его крестовое отверстие находится внизу сзади.
Schiebe auf jedes Ende desselben blauen Stifts eine zweite weiße Klinge. Drücke auf jedes Ende des hinteren blauen Stifts einen roten Block mit zwei runden Löchern, mit dem Endloch. Sein Kreuzloch hängt hinten unten.
""")
for s in SIDES:
    way(x=60*s)
    put(98347, WHITE, 25*s, 0, 20, 'XyZ', 17.5)
    put(42003, RED, 20*s, 20, 120, 'zY' if s > 0 else 'ZY')
stage(16, 16, EYE, """
Press a short white panel onto the middle blue pin on each side. Its thin edge points forward and down.
Trykk et kort hvitt panel på den midterste blå pinnen på hver side. Den tynne kanten peker fremover og ned.
С каждой стороны наденьте на средний синий штифт короткую белую панель. Её тонкий край направлен вперёд и вниз.
Drücke auf jeder Seite eine kurze weiße Verkleidung auf den mittleren blauen Stift. Ihre dünne Kante zeigt nach vorn und unten.
""")
for s in SIDES:
    way(x=70*s)
    put(64391 if s > 0 else 64683, WHITE, 40*s, 40, 100, 'Xy')
stage(17, 17, UNDER, """
Turn the foot upside down. Push a tan 3L axle with stud from behind through the cross hole of each red block into the panel, up to the stud.
Snu foten opp ned. Skyv en beige 3L-aksel med knott bakfra gjennom krysshullet i hver røde blokk og inn i panelet, helt til knotten.
Переверните стопу вверх дном. Сзади проденьте бежевую ось 3L с шипом через крестовое отверстие каждого красного блока в панель, до шипа.
Drehe den Fuß auf den Kopf. Schiebe von hinten eine beige 3L-Achse mit Noppe durch das Kreuzloch jedes roten Blocks in die Verkleidung, bis zur Noppe.
""")
way(z=80)
for s in SIDES:
    put(6587, TAN, 20*s, 40, 102, 'zx')
stage(18, 18, UNDER, """
Build the wheel holder on the table. Push a grey 3L axle halfway through each cross hole of a red 3L cross block.
Bygg hjulholderen på bordet. Skyv en grå 3L-aksel halvveis gjennom hvert krysshull i en rød 3L-kryssblokk.
Соберите держатель колеса на столе. Проденьте до середины серую ось 3L через каждое крестовое отверстие красного переходника 3L.
Baue den Radhalter auf dem Tisch. Schiebe durch jedes Kreuzloch eines roten 3L-Kreuzblocks eine graue 3L-Achse bis zur Hälfte.
""", table=True)
put(32184, RED, 0, 20, 20, 'zx')
way(z=70)
for s in SIDES:
    put(4519, GREY, 20*s, 20, 20, 'zx')
stage(19, 19, UNDER, """
Press a straight red connector onto each end of a grey pin with a hole. Push both connectors onto the two axle ends on the same side.
Trykk en rett rød kobling på hver ende av en grå pinne med hull. Skyv begge koblingene på de to akselendene på samme side.
Наденьте на оба конца серого штифта с отверстием по прямому красному соединителю. Наденьте оба соединителя на два конца осей с одной стороны.
Drücke auf jedes Ende eines grauen Stifts mit Loch einen geraden roten Verbinder. Schiebe beide Verbinder auf die zwei Achsenden derselben Seite.
""", table=True)
way(z=60)
pin(0, 20, 60, 'xy', 87082)
for s in SIDES:
    put(32034, RED, 20*s, 20, 60)
stage(20, 20, UNDER, """
Push a long blue pin through the round hole of a 2L beam. Press the round hole of a small red cross block onto each end. Push both cross holes onto the free axle ends.
Skyv en lang blå pinne gjennom det runde hullet i en 2L-bjelke. Trykk en liten rød kryssblokk på hver ende med det runde hullet. Skyv begge krysshullene på de ledige akselendene.
Проденьте длинный синий штифт через круглое отверстие балки 2L. Наденьте на оба конца маленькие красные переходники круглым отверстием. Наденьте оба крестовых отверстия на свободные концы осей.
Schiebe einen langen blauen Stift durch das runde Loch eines 2L-Trägers. Drücke auf jedes Ende einen kleinen roten Kreuzblock mit dem runden Loch. Schiebe beide Kreuzlöcher auf die freien Achsenden.
""", table=True)
way(z=-60)
pin(0, 40, 0, 'Xy', 6558)
beam(2, 0, 20, 0, 'zx')
for s in SIDES:
    put(6536, RED, 20*s, 20, 0, 'zy')
stage(21, 21, UNDER, """
Push a blue axle pin, cross end first, into the free end of each straight red connector.
Skyv en blå akselpinne, kryssenden først, inn i den ledige enden av hver rette røde kobling.
Вставьте синий осевой штифт крестовым концом в свободный конец каждого прямого красного соединителя.
Schiebe einen blauen Achsstift, Kreuzende zuerst, in das freie Ende jedes geraden roten Verbinders.
""", table=True)
way(z=60)
for s in SIDES:
    pin(20*s, 20, 90, 'Zx', 43093)
stage(22, 22, UNDER, """
Slide the holder into the foot from the toe end. The two blue pins go into the round middle holes of the red blocks.
Skyv holderen inn i foten fra tåenden. De to blå pinnene går inn i de runde midthullene i de røde blokkene.
Задвиньте держатель в стопу со стороны носка. Два синих штифта входят в круглые средние отверстия красных блоков.
Schiebe den Halter vom Zehenende in den Fuß. Die zwei blauen Stifte kommen in die runden Mittellöcher der roten Blöcke.
""")
dock(z=-120)
stage(23, 23, UNDER, """
Push a red 3L cross block with both cross holes onto the ends of the two tan axles.
Skyv en rød 3L-kryssblokk med begge krysshullene på endene av de to beige akslene.
Наденьте красный переходник 3L обоими крестовыми отверстиями на концы двух бежевых осей.
Schiebe einen roten 3L-Kreuzblock mit beiden Kreuzlöchern auf die Enden der zwei beigen Achsen.
""")
way(z=-50)
put(32184, RED, 0, 40, 80, 'zx')
stage(24, 24, UNDER, """
Hold a small grey wheel hub between the prongs of a grey fork block. Push a red 2L axle through all three. Put a grey pin into the round hole of the block.
Hold en liten grå felg mellom tennene på en grå gaffelblokk. Skyv en rød 2L-aksel gjennom alle tre. Sett en grå pinne i det runde hullet i blokken.
Поместите маленький серый диск колеса между зубцами серой вилки. Проденьте через все три отверстия красную ось 2L. В круглое отверстие вилки вставьте серый штифт.
Halte eine kleine graue Felge zwischen die Zinken eines grauen Gabelblocks. Schiebe eine rote 2L-Achse durch alle drei. Stecke einen grauen Stift in das runde Loch des Blocks.
""", table=True)
put(92907, GREY, 0, 40, 20, 'xz')
way(y=-50)
pin(0, 30, 20, 'yx', 3673)
way()
put(42610, GREY, 0, 60, 40, 'zy')
way(x=70)
put(32062, RED, 0, 60, 40)
stage(24, 24, UNDER, """
Press the grey pin into the middle hole of the front red cross block. The wheel points towards the heel and turns freely.
Trykk den grå pinnen inn i midthullet i den fremste røde kryssblokken. Hjulet peker mot hælen og går lett rundt.
Вставьте серый штифт в среднее отверстие переднего красного переходника. Колесо направлено к пятке и свободно вращается.
Drücke den grauen Stift in das mittlere Loch des vorderen roten Kreuzblocks. Das Rad zeigt zur Ferse und dreht sich frei.
""")
dock(y=60)

# Pages 25-31. The ankle.
use(ROBOT)
HEEL = [.9, -.43, -.07]
stage(25, 25, CHEST, """
Turn the foot upright. Slide a red block with two round holes onto the left end of the upper axle with its middle hole, cross hole up. Push a black 6L axle through its lower hole and the bent beam, until both ends stick out equally.
Snu foten riktig vei. Skyv en rød blokk med to runde hull på venstre ende av den øverste akselen med midthullet, krysshullet opp. Skyv en svart 6L-aksel gjennom det nederste hullet og den bøyde bjelken, til den stikker like langt ut på begge sider.
Переверните стопу обратно. Наденьте красный блок с двумя круглыми отверстиями средним отверстием на левый конец верхней оси, крестовым отверстием вверх. Проденьте чёрную ось 6L через его нижнее отверстие и изогнутую балку, чтобы концы выступали одинаково.
Drehe den Fuß wieder um. Schiebe einen roten Block mit zwei runden Löchern mit dem mittleren Loch auf das linke Ende der oberen Achse, das Kreuzloch oben. Schiebe eine schwarze 6L-Achse durch sein unteres Loch und den gebogenen Träger, bis beide Enden gleich weit herausstehen.
""")
use(ANKLE)
way(x=-70)
put(42003, RED, -20, -20, 0, 'zy')
way(x=130)
put(3706, BLACK, 0, 0, 0)
use(ROBOT)
stage(26, 26, CHEST, """
Slide a second red block onto the right ends of both axles. Push a yellow half bush onto each end of the 6L axle, up to the red blocks.
Skyv en ny rød blokk på de høyre endene av begge akslene. Skyv en gul halvbøssing på hver ende av 6L-akselen, inntil de røde blokkene.
Наденьте второй красный блок на правые концы обеих осей. На оба конца оси 6L наденьте жёлтые полувтулки вплотную к красным блокам.
Schiebe einen zweiten roten Block auf die rechten Enden beider Achsen. Schiebe auf jedes Ende der 6L-Achse eine gelbe Halbbuchse bis an die roten Blöcke.
""")
use(ANKLE)
way(x=70)
put(42003, RED, 20, -20, 0, 'zy')
for s in SIDES:
    way(x=(120 if s > 0 else -60))
    put('32123b', YELLOW, 35*s, 0, 0, 'zy')
use(ROBOT)
stage(27, 27, CHEST, """
Push a blue axle pin, cross end first, into the top hole of each red block from the front. Push a grey axle connector with its cross hole onto each end of the 6L axle, open end up. Put a red 2L axle into the top of each.
Skyv en blå akselpinne, kryssenden først, inn i det øverste hullet i hver røde blokk forfra. Skyv en grå akselkobling med krysshullet på hver ende av 6L-akselen, med den åpne enden opp. Sett en rød 2L-aksel i toppen av hver.
Спереди вставьте в верхнее отверстие каждого красного блока синий осевой штифт крестовым концом. На оба конца оси 6L наденьте крестовым отверстием серые соединители осей, открытым концом вверх. Сверху в каждый вставьте красную ось 2L.
Schiebe von vorn einen blauen Achsstift, Kreuzende zuerst, in das obere Loch jedes roten Blocks. Schiebe auf jedes Ende der 6L-Achse einen grauen Achsverbinder mit seinem Kreuzloch, das offene Ende nach oben. Stecke oben in jeden eine rote 2L-Achse.
""")
use(ANKLE)
for s in SIDES:
    way(z=-80-25*s)
    pin(20*s, -40, -10, 'zx', 43093)
    way(x=60*s)
    put(32039, GREY, 50*s, -20, 0, 'xz')
    way(x=60*s, y=-50)
    put(32062, RED, 50*s, -30, 0, 'yx')
use(ROBOT)
stage(28, 28, HEEL, """
Turn the model so that you see its right side. Push a grey double pin with its cross hole onto each red axle. Its pins point forward and back.
Snu modellen så du ser høyre side. Skyv en grå dobbeltpinne med krysshullet på hver røde aksel. Pinnene peker fremover og bakover.
Поверните модель правой стороной к себе. Наденьте на каждую красную ось крестовым отверстием серый двойной штифт. Его концы направлены вперёд и назад.
Drehe das Modell, bis du seine rechte Seite siehst. Schiebe auf jede rote Achse einen grauen Doppelstift mit dem Kreuzloch. Seine Stifte zeigen nach vorn und hinten.
""")
use(ANKLE)
way(y=-50)
for s in SIDES:
    put(32138, GREY, 50*s, -40, 0, 'zx')
use(ROBOT)
stage(29, 29, HEEL, """
Press a small L beam from behind onto each grey double pin, with its corner and its short arm. The long arms point up and stand on the inside.
Trykk en liten L-bjelke bakfra på hver grå dobbeltpinne, med hjørnet og den korte armen. De lange armene peker opp og står innerst.
Сзади наденьте на каждый серый двойной штифт маленькую Г-образную балку углом и коротким плечом. Длинные плечи направлены вверх и стоят с внутренней стороны.
Drücke von hinten auf jeden grauen Doppelstift einen kleinen L-Träger mit der Ecke und dem kurzen Arm. Die langen Arme zeigen nach oben und stehen innen.
""")
use(ANKLE)
way(z=70)
for s in SIDES:
    put(32140, BLACK, 40*s, -100, 20, 'xZ' if s > 0 else 'Xz')
foot = home
begin(1)
use(ROBOT)
stage(30, 31, CHEST, """
Hold the foot in front of the red beams. Press the free holes of the two L beams onto the lower pins, the red ones in hole 2 and the black ones in hole 3 from the top. The cable stays between the L beams.
Hold foten foran de røde bjelkene. Trykk de ledige hullene i de to L-bjelkene på de nederste pinnene, de røde i hull 2 og de svarte i hull 3 ovenfra. Kabelen blir liggende mellom L-bjelkene.
Держите стопу перед красными балками. Наденьте свободные отверстия двух Г-образных балок на нижние штифты: красные входят в отверстие 2, чёрные входят в отверстие 3 сверху. Кабель остаётся между Г-образными балками.
Halte den Fuß vor die roten Träger. Drücke die freien Löcher der zwei L-Träger auf die unteren Stifte, die roten in Loch 2 und die schwarzen in Loch 3 von oben. Das Kabel bleibt zwischen den L-Trägern.
""")
use(SPINE)
dock(y=110, start=foot)

# Pages 32-80. The two legs mirror each other: s=-1 with port B, s=1 with port C. x is measured from the
# middle of the motor to the outside. [a|b] in a text is a for the first leg and b for the second.


def leg(s, more):
    X = 140*s
    out, into = ('xy', 'Xy') if s > 0 else ('Xy', 'xy')  # Long end of a pin to the outside or to the middle.
    BACK = [.25*s, .02, .97]
    SOCKET = [.17*s, -.74, -.65]
    ARM = [-.32*s, -.69, -.65]
    INSIDE = [-.64*s, -.63, -.44]
    TOP = [-.5*s, -.8, .1]

    def step(page, eye, text, table=False, last=None):
        use(LEG)
        for a, b in re.findall(r'\[([^|\]]*)\|([^\]]*)\]', text):
            text = text.replace(f'[{a}|{b}]', b if s > 0 else a)
        stage(page+more, (last or page)+more, eye, text, table)

    begin()
    first = home
    step(32, BACK, """
Stand the [left|right] motor hub down, back towards you. From the [left|right], fit a long blue pin at the top, long end first, and an axle pin in the middle, cross first. From the [right|left], fit a long blue pin below, short end first.
Sett [venstre|høyre] motor med navet ned og baksiden mot deg. Fra [venstre|høyre] setter du en lang blå pinne øverst, lang ende først, og en akselpinne i midten, kryssenden først. Sett inn en lang blå pinne nederst fra [høyre|venstre], kort ende først.
Поставьте [левый|правый] мотор ступицей вниз, задней стороной к себе. [Слева|Справа] вставьте вверху длинный синий штифт длинным концом, в середине осевой штифт крестовым концом. [Справа|Слева] вставьте внизу длинный синий штифт коротким концом.
Stelle den [linken|rechten] Motor mit der Nabe nach unten und der Rückseite zu dir. Stecke von [links|rechts] oben einen langen blauen Stift mit dem langen Ende und mittig einen Achsstift mit dem Kreuzende ein. Stecke unten von [rechts|links] einen langen blauen Stift mit dem kurzen Ende ein.
""")
    put(95658, WHITE, X, 0, 0, 'xZ')
    way(x=-80*s)
    pin(X, -80, 60, out, 6558)
    pin(X-10*s, -60, 60, out, 43093)
    way(x=80*s)
    pin(X+20*s, -40, 60, out, 6558)
    step(33, BACK, """
Press an upright 3L beam onto the pins on each side. Put a black pin into the bottom hole of the [left|right] beam.
Trykk en loddrett 3L-bjelke på pinnene på hver side. Sett en svart pinne i det nederste hullet i den [venstre|høyre] bjelken.
С каждой стороны наденьте на штифты вертикальную балку 3L. В нижнее отверстие [левой|правой] балки вставьте чёрный штифт.
Drücke auf jeder Seite einen aufrechten 3L-Träger auf die Stifte. Stecke einen schwarzen Stift in das untere Loch des [linken|rechten] Trägers.
""")
    for t in SIDES:
        way(x=70*t*s)
        beam(3, X+20*t*s, -60, 60, 'zx')
    way(x=-120*s)
    pin(X-30*s, -40, 60)
    step(34, BACK, """
Press a grey block with four pins into the two holes at the top of the motor. Press a 3L beam onto its upper pins and put a blue axle pin, round end first, into the middle hole. Push a small red connector onto the cross end, so that its round hole points left and right.
Trykk en grå blokk med fire pinner i de to hullene øverst på motoren. Trykk en 3L-bjelke på de øverste pinnene, og sett en blå akselpinne, den runde enden først, i midthullet. Skyv en liten rød kobling på kryssenden, slik at det runde hullet peker mot venstre og høyre.
Вставьте серый блок с четырьмя штифтами в два отверстия наверху мотора. Наденьте на его верхние штифты балку 3L и вставьте в среднее отверстие синий осевой штифт круглым концом. Наденьте на крестовый конец маленький красный соединитель, чтобы его круглое отверстие смотрело влево и вправо.
Drücke einen grauen Block mit vier Stiften in die zwei Löcher oben am Motor. Drücke einen 3L-Träger auf seine oberen Stifte und stecke einen blauen Achsstift, rundes Ende zuerst, in das mittlere Loch. Schiebe einen kleinen roten Verbinder auf das Kreuzende, sein rundes Loch zeigt nach links und rechts.
""")
    way(y=-50)
    put(48989, GREY, X, -220, 100, 'zx')
    way(y=-90)
    beam(3, X, -240, 100, 'Zy')
    way(y=-130)
    pin(X, -250, 100, 'Yx', 43093)
    way(y=-170)
    put(32013, RED, X, -280, 100, 'xz')

    # Pages 35-42. The wheel unit stands on the table, turned with the leg as it goes in.
    step(35, BACK, """
Build the wheel unit on the table. Push a dark grey 4L axle with stop through the round middle hole of a red 3L cross block, up to the stop. Slide a yellow half bush on from the other side.
Bygg hjulenheten på bordet. Skyv en mørkegrå 4L-aksel med stopp gjennom det runde midthullet i en rød 3L-kryssblokk, helt til stoppen. Skyv på en gul halvbøssing fra den andre siden.
Соберите узел колеса на столе. Проденьте тёмно-серую ось 4L с упором через круглое среднее отверстие красного переходника 3L до упора. С другой стороны наденьте жёлтую полувтулку.
Baue die Radeinheit auf dem Tisch. Schiebe eine dunkelgraue 4L-Achse mit Anschlag bis zum Anschlag durch das runde Mittelloch eines roten 3L-Kreuzblocks. Schiebe von der anderen Seite eine gelbe Halbbuchse auf.
""", True)
    wheel = len(STEPS)
    use(WHEEL)
    put(32184, RED, X+60*s, 0, 0, 'yz')
    way(x=110*s)
    put(87083, DARK, X+32*s, 0, 0, out[0]+'y')
    way(x=-60*s)
    put('32123b', YELLOW, X+45*s, 0, 0, 'zy')
    step(36, BACK, """
Push a blue axle pin, cross end first, into each end hole of the red block from above.
Skyv en blå akselpinne, kryssenden først, ned i hvert endehull i den røde blokken.
Вставьте сверху в каждое крайнее отверстие красного переходника синий осевой штифт крестовым концом.
Schiebe von oben in jedes Endloch des roten Blocks einen blauen Achsstift, Kreuzende zuerst.
""", True)
    use(WHEEL)
    way(y=-60)
    for z in (-20, 20):
        pin(X+60*s, -10, z, 'yx', 43093)
    step(37, BACK, """
Pull the black rubber tyre over the grey pulley wheel. Push the wheel onto the axle, up to the yellow half bush.
Trekk det svarte gummidekket på det grå hjulet. Skyv hjulet på akselen, helt til den gule halvbøssingen.
Наденьте чёрную резиновую шину на серый шкив. Наденьте колесо на ось вплотную к жёлтой полувтулке.
Ziehe den schwarzen Gummireifen auf das graue Rad. Schiebe das Rad auf die Achse, bis an die gelbe Halbbuchse.
""", True)
    use(WHEEL)
    way(x=-70*s)
    put('4185a', GREY, X+35*s, 0, 0, 'zy')
    put(2815, BLACK, X+35*s, 0, 0, 'zy')
    step(38, BACK, """
Press a short white panel from above onto the two blue pins, the thick end towards you. Put three black pins into the three holes above each other in the thick end.
Trykk et kort hvitt panel ovenfra på de to blå pinnene, med den tykke enden mot deg. Sett tre svarte pinner i de tre hullene over hverandre i den tykke enden.
Наденьте сверху на два синих штифта короткую белую панель толстым концом к себе. Вставьте три чёрных штифта в три отверстия друг над другом на толстом конце.
Drücke von oben eine kurze weiße Verkleidung auf die zwei blauen Stifte, das dicke Ende zu dir. Stecke drei schwarze Stifte in die drei Löcher übereinander am dicken Ende.
""", True)
    use(WHEEL)
    way(y=-70)
    put(64391 if s > 0 else 64683, WHITE, X+60*s, -20, 60, 'Xy')
    way(y=-70, z=70)
    for y in (-60, -40, -20):
        pin(X+40*s, y, 70, 'zx')
    step(39, BACK, """
Press a red fork block onto the middle and the lower black pin. Its fork points to the [left|right].
Trykk en rød gaffelblokk på den midterste og den nederste svarte pinnen. Gaffelen peker mot [venstre|høyre].
Наденьте красную вилку на средний и нижний чёрные штифты. Зубцы направлены [влево|вправо].
Drücke einen roten Gabelblock auf den mittleren und den unteren schwarzen Stift. Die Gabel zeigt nach [links|rechts].
""", True)
    use(WHEEL)
    way(z=70)
    put(41678, RED, X+20*s, -30, 80, 'yz' if s < 0 else 'yZ')
    step(40, BACK, """
Hold the long arm of a small L beam between the prongs of the fork, with its cross hole. The short arm points away from you. Push a tan 4L axle from below through all three, until its top end is level with the fork.
Hold den lange armen på en liten L-bjelke mellom gaffeltennene, med krysshullet. Den korte armen peker bort fra deg. Skyv en beige 4L-aksel nedenfra gjennom alle tre, til den øverste enden er jevn med gaffelen.
Поместите длинное плечо маленькой Г-образной балки крестовым отверстием между зубцами вилки. Короткое плечо направлено от вас. Проденьте снизу через все три отверстия бежевую ось 4L, чтобы её верхний конец был вровень с вилкой.
Halte den langen Arm eines kleinen L-Trägers mit seinem Kreuzloch zwischen die Zinken der Gabel. Der kurze Arm zeigt von dir weg. Schiebe von unten eine beige 4L-Achse durch alle drei, bis ihr oberes Ende mit der Gabel bündig ist.
""", True)
    use(WHEEL)
    put(32140, BLACK, X+20*s, -30, 80, 'ZY' if s > 0 else 'Zy')
    way(y=100)
    put(99008, TAN, X+20*s, -10, 80, 'yx')
    step(41, BACK, """
Press the round hole of a small red connector onto the top black pin, its cross end to the [left|right]. Push a grey 5L axle into the cross end.
Trykk det runde hullet i en liten rød kobling på den øverste svarte pinnen, med kryssenden mot [venstre|høyre]. Skyv en grå 5L-aksel inn i kryssenden.
Наденьте маленький красный соединитель круглым отверстием на верхний чёрный штифт, крестовым концом [влево|вправо]. Вставьте в крестовый конец серую ось 5L.
Drücke das runde Loch eines kleinen roten Verbinders auf den oberen schwarzen Stift, das Kreuzende nach [links|rechts]. Schiebe eine graue 5L-Achse in das Kreuzende.
""", True)
    use(WHEEL)
    way(z=70)
    put(32013, RED, X+40*s, -60, 80, 'Zy' if s > 0 else 'zy')
    way(x=-80*s)
    put(32073, GREY, X-20*s, -60, 80)
    move([count()], z=70)
    step(42, BACK, """
Push a red bush and a 2L beam onto the 5L axle, the beam with its cross hole. The other end of the beam points away from you. From below, push a small grey wheel hub and a black knob wheel onto the tan axle.
Skyv en rød bøssing og en 2L-bjelke på 5L-akselen, bjelken med krysshullet. Den andre enden av bjelken peker bort fra deg. Skyv en liten grå felg og et svart knotthjul nedenfra på den beige akselen.
Наденьте на ось 5L красную втулку и балку 2L крестовым отверстием. Другой конец балки направлен от вас. Снизу наденьте на бежевую ось маленький серый диск колеса и чёрное кулачковое колесо.
Schiebe eine rote Buchse und einen 2L-Träger auf die 5L-Achse, den Träger mit dem Kreuzloch. Das andere Ende des Trägers zeigt von dir weg. Schiebe von unten eine kleine graue Felge und ein schwarzes Knaufrad auf die beige Achse.
""", True)
    use(WHEEL)
    way(x=-94*s)
    put(3713, RED, X, -60, 80, 'zy')
    way(x=-130*s)
    beam(2, X-20*s, -60, 80, 'YX')
    way(y=50)
    put(42610, GREY, X+20*s, 0, 80, 'xz')
    way(y=80)
    put(32072, BLACK, X+20*s, 20, 80, 'xz')
    step(43, SOCKET, """
Turn the motor around, its socket towards you. Push the wheel unit on from the [left|right]. The dark axle goes into the red hub, the round hole of the panel onto the lower long blue pin.
Snu motoren med kontakten mot deg. Skyv hjulenheten på fra [venstre|høyre]. Den mørke akselen går inn i det røde navet, det runde hullet i panelet på den nederste lange blå pinnen.
Поверните мотор разъёмом к себе. Наденьте узел колеса [слева|справа]. Тёмная ось входит в красную ступицу, круглое отверстие панели садится на нижний длинный синий штифт.
Drehe den Motor um, die Buchse zu dir. Schiebe die Radeinheit von [links|rechts] an. Die dunkle Achse kommt in die rote Nabe, das runde Loch der Verkleidung auf den unteren langen blauen Stift.
""")
    dock(x=130*s, start=wheel)
    # Pages 44-54. The arm around the wheel and the two bent beams of the shoulder.
    step(44, ARM, """
On the short arm, fit a 5L axle in the cross hole and a long blue pin beside it, short end first. Fit three 2L beams, cross holes on the axle. Add the white tooth, tip up.
Sett en 5L-aksel i krysshullet på den korte armen og en lang blå pinne ved siden av, kort ende først. Tre på tre 2L-bjelker med krysshullene på akselen. Sett på den hvite tannen, spiss opp.
В крестовое отверстие короткого плеча вставьте ось 5L, рядом длинный синий штифт коротким концом. Наденьте три балки 2L крестовыми отверстиями на ось. Добавьте белый зуб остриём вверх.
Setze am kurzen Arm eine 5L-Achse ins Kreuzloch und daneben einen langen blauen Stift mit dem kurzen Ende ein. Stecke drei 2L-Träger mit den Kreuzlöchern auf die Achse. Setze den weißen Zahn mit der Spitze nach oben auf.
""", True)
    use(WHEEL)
    put(32271, BLACK, X-40*s, -60, 80, 'yx')
    way(x=50*s)
    put(32073, GREY, X, -28, -64, 'xy', SHIN)
    pin(X-20*s, -44, -52, out, 6558)
    for i in range(3):
        way(x=(142+25*i)*s)
        beam(2, X+20*(i-1)*s, -28, -64, 'Zx', BLACK, SHIN)
    way(x=245*s)
    put(41669, WHITE, X+40*s, -28, -64, 'Yx', -90+SHIN)
    step(44, ARM, """
Turn the model a little and push the arm on from the [right|left]. The end hole of the long arm goes onto the grey 5L axle, hole 3 onto the black pin. The 2L beams pass in front of the motor.
Drei modellen litt, og skyv armen på fra [høyre|venstre]. Endehullet i den lange delen går på den grå 5L-akselen, hull 3 på den svarte pinnen. 2L-bjelkene går foran motoren.
Немного поверните модель и наденьте рычаг [справа|слева]. Крайнее отверстие длинного плеча садится на серую ось 5L, отверстие 3 наденьте на чёрный штифт. Балки 2L проходят перед мотором.
Drehe das Modell ein wenig und schiebe den Arm von [rechts|links] an. Das Endloch des langen Arms kommt auf die graue 5L-Achse, Loch 3 auf den schwarzen Stift. Die 2L-Träger liegen vor dem Motor.
""")
    dock(x=-120*s)
    step(45, ARM, """
Push a red tooth onto the end of the grey 5L axle. Its tip lies along the bent beam.
Skyv en rød tann på enden av den grå 5L-akselen. Spissen ligger langs den bøyde bjelken.
Наденьте на конец серой оси 5L красный зуб. Его остриё лежит вдоль изогнутой балки.
Schiebe einen roten Zahn auf das Ende der grauen 5L-Achse. Seine Spitze liegt am gebogenen Träger an.
""")
    use(WHEEL)
    way(x=-60*s)
    put(41669, RED, X-60*s, -60, 80, 'yX')
    step(46, ARM, """
Plug a 25 cm cable into the motor. Lead it down in front of the motor and up again on the [right|left]. The free end stays above.
Koble en 25 cm-kabel til motoren. Før den ned foran motoren og opp igjen på [høyre|venstre] side. Den ledige enden blir øverst.
Подключите к мотору кабель 25 см. Опустите его перед мотором и снова поднимите [справа|слева]. Свободный конец остаётся сверху.
Stecke ein 25-cm-Kabel in den Motor. Führe es vor dem Motor nach unten und [rechts|links] wieder nach oben. Das freie Ende bleibt oben.
""")
    CABLES[len(STEPS)] = {'25 cm': 1}
    arrow((X-90*s, -330, 40), (X-85*s, -230, -30), (X-10*s, -120, -110), (X+60*s, -190, -80), (X+10*s, -330, -20), (X, -300, 40), (X, -262, 50))
    step(47, INSIDE, """
Put the long arm of a double bent beam into the slot at the front of the motor. The other end bends over the top of the motor, the cable passes beneath it. Push two long blue pins, long end first, from the [right|left] through the motor into holes 2 and 4, counted from the bottom.
Sett den lange armen på en dobbeltbøyd bjelke i sporet foran på motoren. Den andre enden bøyer seg over toppen av motoren, og kabelen går under den. Skyv to lange blå pinner, den lange enden først, fra [høyre|venstre] gjennom motoren og inn i hull 2 og 4, talt nedenfra.
Вставьте длинное плечо дважды изогнутой балки в паз спереди мотора. Другой конец огибает верх мотора, кабель проходит под ним. [Справа|Слева] вставьте два длинных синих штифта длинным концом через мотор в отверстия 2 и 4, считая снизу.
Setze den langen Arm eines doppelt gebogenen Trägers in den Schlitz vorn am Motor. Das andere Ende biegt sich über den Motor, das Kabel läuft darunter durch. Schiebe zwei lange blaue Stifte, langes Ende zuerst, von [rechts|links] durch den Motor in die Löcher 2 und 4, von unten gezählt.
""")
    put(32009, BLACK, X, -280, 0, 'zX')
    way(x=-80*s)
    for y in (-180, -140):
        pin(X-20*s, y, 0, out, 6558)
    step(48, INSIDE, """
From the [right|left], put black pins in the red connector and hole 6 from below. Fit a long blue pin one hole below the top, short end first. Insert 3L axles flush at the top and halfway at the bottom.
Sett svarte pinner fra [høyre|venstre] i den røde koblingen og hull 6 nedenfra. Sett en lang blå pinne i nest øverste hull, kort ende først. Skyv en 3L-aksel jevnt med baksiden øverst og en halvveis inn nederst.
[Справа|Слева] вставьте чёрные штифты в красный соединитель и в отверстие 6 снизу. Во второе отверстие сверху вставьте длинный синий штифт коротким концом. Вставьте оси 3L вверху вровень с дальней стороной и внизу до середины.
Stecke von [rechts|links] schwarze Stifte in den roten Verbinder und Loch 6 von unten. Setze im zweiten Loch von oben einen langen blauen Stift mit dem kurzen Ende ein. Schiebe die 3L-Achsen oben hinten bündig und unten halb ein.
""")
    way(x=-80*s)
    pin(X-10*s, -280, 100)
    pin(X-10*s, -220, 0)
    pin(X-20*s, -280, 60, into, 6558)
    put(4519, GREY, X-20*s, -280, 80)
    put(4519, GREY, X, -120, 0)
    step(49, TOP, """
Fit holes 2 to 4 of a short bent beam over the blue pin, axle and black pin. Hole 4 is the bend. Fit black pins in the next two holes past the bend.
Sett hull 2 til 4 på en kort bøyd bjelke over den blå pinnen, akselen og den svarte pinnen. Hull 4 er i bøyen. Sett svarte pinner i de to neste hullene etter bøyen.
Наденьте короткую изогнутую балку отверстиями 2–4 на синий штифт, ось и чёрный штифт. Отверстие 4 на изгибе. Вставьте чёрные штифты в два следующих отверстия за изгибом.
Setze den kurzen gebogenen Träger mit Loch 2 bis 4 auf den blauen Stift, die Achse und den schwarzen Stift. Loch 4 liegt am Knick. Stecke schwarze Stifte in die nächsten zwei Löcher nach dem Knick.
""")
    way(x=-70*s)
    put(32348, BLACK, X-20*s, -280, 40, 'yX')
    way(x=-120*s)
    for y, z in (-264, 112), (-248, 124):
        pin(X-30*s, y, z)
    step(50, INSIDE, """
Push the cross hole of a small red cross block onto the near end of the lower 3L axle, its round hole towards you. Push a red bush onto the far end.
Skyv krysshullet i en liten rød kryssblokk på den nærmeste enden av den nederste 3L-akselen, med det runde hullet mot deg. Skyv en rød bøssing på den andre enden.
Наденьте маленький красный переходник крестовым отверстием на ближний конец нижней оси 3L, круглым отверстием к себе. На дальний конец наденьте красную втулку.
Schiebe das Kreuzloch eines kleinen roten Kreuzblocks auf das nahe Ende der unteren 3L-Achse, sein rundes Loch zu dir. Schiebe auf das ferne Ende eine rote Buchse.
""")
    way(x=-60*s)
    put(6536, RED, X-20*s, -120, 0, 'xZ')
    way(x=60*s)
    put(3713, RED, X+20*s, -120, 0, 'zy')
    step(51, INSIDE, """
Push a grey ball pin into the cross hole of a red block with two round holes. Put a black pin into its end hole. Press the middle hole onto the black pin of the bent beam, the ball below and towards you.
Skyv en grå kulepinne inn i krysshullet i en rød blokk med to runde hull. Sett en svart pinne i endehullet. Trykk midthullet på den svarte pinnen i den bøyde bjelken, med kulen nederst og mot deg.
Вставьте серый шаровой штифт в крестовое отверстие красного блока с двумя круглыми отверстиями. В крайнее отверстие вставьте чёрный штифт. Наденьте блок средним отверстием на чёрный штифт изогнутой балки, шаром вниз и к себе.
Schiebe einen grauen Kugelstift in das Kreuzloch eines roten Blocks mit zwei runden Löchern. Stecke einen schwarzen Stift in das Endloch. Drücke das mittlere Loch auf den schwarzen Stift des gebogenen Trägers, die Kugel unten und zu dir.
""")
    way(x=-70*s)
    put(42003, RED, X-20*s, -220, 0, 'zY')
    way(x=-120*s)
    pin(X-30*s, -240, 0)
    way(x=-70*s, z=-50)
    put(2736, GREY, X-20*s, -200, -20, 'zy')
    step(52, TOP, """
Press a 5L beam onto the two black pins of the short bent beam, with holes 3 and 4 from the back. Put a black pin into the front hole. Put a long blue pin, short end first, into the rear hole.
Trykk en 5L-bjelke på de to svarte pinnene i den korte bøyde bjelken, med hull 3 og 4 bakfra. Sett en svart pinne i det fremste hullet. Sett en lang blå pinne, den korte enden først, i det bakerste hullet.
Наденьте балку 5L на два чёрных штифта короткой изогнутой балки отверстиями 3 и 4, считая сзади. В переднее отверстие вставьте чёрный штифт. В заднее вставьте длинный синий штифт коротким концом.
Drücke einen 5L-Träger mit den Löchern 3 und 4, von hinten gezählt, auf die zwei schwarzen Stifte des kurzen gebogenen Trägers. Stecke einen schwarzen Stift in das vordere Loch. Stecke einen langen blauen Stift, kurzes Ende zuerst, in das hintere Loch.
""")
    use(SPINE)
    way(x=-70*s)
    beam(5, X-40*s, -20, -40, 'zx')
    way(x=-120*s)
    pin(X-50*s, 20, -40)
    pin(X-60*s, -60, -40, into, 6558)
    step(53, TOP, """
Press a second 5L beam onto these two pins.
Trykk en ny 5L-bjelke på disse to pinnene.
Наденьте на эти два штифта вторую балку 5L.
Drücke einen zweiten 5L-Träger auf diese zwei Stifte.
""")
    use(SPINE)
    way(x=-80*s)
    beam(5, X-60*s, -20, -40, 'zx')
    step(54, INSIDE, """
On the long arm, fit a blue axle pin in hole 1, cross first, and a long blue pin in hole 3, short end first. Add the 3L beam and a blue axle pin in its middle, round end first. Press the bent beam’s short arm onto both pins.
På den lange armen setter du en blå akselpinne i hull 1, kryssenden først, og en lang blå pinne i hull 3, kort ende først. Sett på 3L-bjelken med en blå akselpinne i midten, rund ende først. Trykk den korte armen på den bøyde bjelken på begge pinnene.
На длинном плече вставьте в отверстие 1 синий осевой штифт крестовым концом, в 3 длинный синий штифт коротким концом. Наденьте балку 3L и вставьте в середину синий осевой штифт круглым концом. Наденьте короткое плечо изогнутой балки на оба штифта.
Stecke am langen Arm den blauen Achsstift mit dem Kreuzende in Loch 1 und den langen blauen Stift mit dem kurzen Ende in Loch 3. Setze den 3L-Träger auf und stecke mittig einen blauen Achsstift mit dem runden Ende ein. Drücke den kurzen Arm des gebogenen Trägers auf beide Stifte.
""", True)
    put(32009, BLACK, X-40*s, -280, 0, 'zX')
    way(x=-50*s)
    pin(X-50*s, -120, 0, out, 43093)
    pin(X-60*s, -160, 0, into, 6558)
    way(x=-110*s)
    beam(3, X-60*s, -140, 0, 'zx')
    way(x=-150*s)
    pin(X-70*s, -140, 0, into, 43093)
    way(x=-210*s)
    put(32271, BLACK, X-80*s, -180-72, 96, 'yx', -SHIN)
    step(54, INSIDE, """
Push these beams from the [right|left] onto the free pins and the axle, in line with the first double bent beam. Lead the cable out between the two beams, its free end stays above.
Skyv disse bjelkene fra [høyre|venstre] på de ledige pinnene og akselen, på linje med den første dobbeltbøyde bjelken. Før kabelen ut mellom de to bjelkene, den ledige enden blir øverst.
Наденьте эти балки [справа|слева] на свободные штифты и ось, вровень с первой дважды изогнутой балкой. Выведите кабель между двумя балками, его свободный конец остаётся сверху.
Schiebe diese Träger von [rechts|links] auf die freien Stifte und die Achse, in einer Linie mit dem ersten doppelt gebogenen Träger. Führe das Kabel zwischen den beiden Trägern heraus, das freie Ende bleibt oben.
""")
    dock(x=-120*s)
    begin(1)
    use(ROBOT)
    return first


first = leg(-1, 0)
stage(55, 56, CHEST, """
Push the leg from the left onto the pins at the side of the grey frame. The long blue pin of the leg goes into the grey pin with the hole. Keep both free cable ends above.
Skyv beinet fra venstre på pinnene på siden av den grå rammen. Den lange blå pinnen på beinet går inn i den grå pinnen med hull. Hold begge de ledige kabelendene øverst.
Наденьте ногу слева на штифты сбоку серой рамы. Длинный синий штифт ноги входит в серый штифт с отверстием. Оба свободных конца кабелей держите сверху.
Schiebe das Bein von links auf die Stifte an der Seite des grauen Rahmens. Der lange blaue Stift des Beins kommt in den grauen Stift mit Loch. Halte beide freien Kabelenden oben.
""")
dock(x=-130, start=first)
first = leg(1, 25)
OTHER = [-.65, -.39, -.65]
stage(80, 80, OTHER, """
Push the second leg on from the other side in the same way. All three free cable ends stay above.
Skyv det andre beinet på fra den andre siden på samme måte. Alle de tre ledige kabelendene blir øverst.
Так же наденьте вторую ногу с другой стороны. Все три свободных конца кабелей остаются сверху.
Schiebe das zweite Bein ebenso von der anderen Seite an. Alle drei freien Kabelenden bleiben oben.
""")
dock(x=130, start=first)
stage(81, 81, OTHER, """
Hold a 13L beam under the two small red cross blocks of the legs. Push a red pin with stop from above through each block into the end holes of the beam.
Hold en 13L-bjelke under de to små røde kryssblokkene på beina. Skyv en rød pinne med stopp ovenfra gjennom hver blokk og inn i endehullene på bjelken.
Держите балку 13L под двумя маленькими красными переходниками ног. Вставьте сверху через каждый переходник красный штифт с упором в крайние отверстия балки.
Halte einen 13L-Träger unter die zwei kleinen roten Kreuzblöcke der Beine. Schiebe von oben einen roten Stift mit Anschlag durch jeden Block in die Endlöcher des Trägers.
""")
use(LEG)
way(y=-60)
for s in SIDES:
    pin(120*s, -120, -20, 'yx', 32054)
way(y=50)
beam(13, 0, -100, -20, 'zy')
use(ROBOT)
stage(82, 82, OTHER, """
Fit the rechargeable pack or six AA cells. Keep all three plugs above the EV3. Press it onto the two top pins and six lower pins, screen up.
Sett i batteripakken eller seks AA-batterier. Hold alle tre pluggene over EV3. Trykk EV3 på to pinner øverst og seks nederst, med skjermen opp.
Вставьте аккумулятор или шесть батареек AA. Держите три штекера над EV3. Наденьте EV3 экраном вверх на два верхних и шесть нижних штифтов.
Setze den Akku oder sechs AA-Batterien ein. Halte alle drei Stecker über dem EV3. Drücke ihn mit dem Display nach oben auf zwei obere und sechs untere Stifte.
""")
use(SPINE)
put(95646, WHITE, 0, 120, 60, 'xY')
carry([count()], y=170)
for x, z in (-40, -60), (40, -60), (-60, 180), (-20, 180), (20, 180):
    arrow((x, 200, z), (x, 52, z))

# Page 82, small picture: the plugs of the motors. The sockets lie 28 apart, A on the left when you face the screen.
use(ROBOT)
stage(82, 82, [-.35, -.75, -.55], """
Plug the cable of the medium motor into port A. Plug the cable of the left leg into port B and the cable of the right leg into port C, seen facing the screen. Port D stays empty.
Koble kabelen fra den mellomstore motoren til port A. Koble kabelen fra det venstre beinet til port B og kabelen fra det høyre beinet til port C, når du ser på skjermen. Port D er tom.
Подключите кабель среднего мотора к порту A. Если смотреть на экран, кабель левой ноги подключите к порту B, а кабель правой ноги подключите к порту C. Порт D остаётся пустым.
Stecke das Kabel des mittleren Motors in Anschluss A. Stecke das Kabel des linken Beins in Anschluss B und das Kabel des rechten Beins in Anschluss C, wenn du auf das Display schaust. Anschluss D bleibt leer.
""")
use(SPINE)
arrow((-60, 20, -150), (-50, 60, -160), (-42, 85, -130), (-42, 85, -84))
arrow((-140, 60, -170), (-70, 100, -190), (-14, 85, -150), (-14, 85, -84))
arrow((140, 60, -170), (70, 100, -190), (14, 85, -150), (14, 85, -84))

# Pages 83-101. The head. The infrared sensor sits at the origin and looks along -z. In the pictures its face is up.
begin()
use(HEAD)
FACE = [.59, .65, -.49, -.05, -.57, -.82]
REAR = [.45, -.6, .66]
NAPE = [.15, -.85, -.51, -.81, -.4, .43]
CROWN = [.54, -.45, .72, -.65, -.76, .01]
D = cos(radians(45))
stage(83, 83, FACE, """
Build the head. Hold the infrared sensor with its black face up and its holes towards you. Push a grey 3L axle halfway through the middle hole. Push a long blue pin, long end first, from the left through the hole above and the hole below.
Bygg hodet. Hold IR-sensoren med den svarte fronten opp og hullene mot deg. Skyv en grå 3L-aksel halvveis gjennom det midterste hullet. Skyv en lang blå pinne, den lange enden først, fra venstre gjennom hullet over og hullet under.
Соберите голову. Держите инфракрасный датчик чёрной стороной вверх, отверстиями к себе. Проденьте до середины серую ось 3L через среднее отверстие. В отверстия над ним и под ним вставьте слева длинные синие штифты длинным концом.
Baue den Kopf. Halte den Infrarotsensor mit der schwarzen Vorderseite nach oben und den Löchern zu dir. Schiebe eine graue 3L-Achse zur Hälfte durch das mittlere Loch. Schiebe von links je einen langen blauen Stift, langes Ende zuerst, durch das Loch darüber und das Loch darunter.
""")
put(95654, WHITE, 0, 0, 0)
way(x=80)
put(4519, GREY, 0, 0, 0)
way(x=-90)
for z in (-20, 20):
    pin(0, 0, z, 'xy', 6558)
stage(84, 84, FACE, """
Push a long blue pin, short end first, through the middle hole of a red block with two round holes. Slide the round hole of a small red cross block onto the long end. Press this pair from the left onto the upper blue pin, and a second small red cross block onto the lower one.
Skyv en lang blå pinne, den korte enden først, gjennom midthullet i en rød blokk med to runde hull. Skyv det runde hullet i en liten rød kryssblokk på den lange enden. Trykk dette paret fra venstre på den øverste blå pinnen, og en ny liten rød kryssblokk på den nederste.
Вставьте длинный синий штифт коротким концом в среднее отверстие красного блока с двумя круглыми отверстиями. Наденьте на длинный конец маленький красный переходник круглым отверстием. Наденьте эту пару слева на верхний синий штифт, а второй маленький красный переходник наденьте на нижний.
Schiebe einen langen blauen Stift, kurzes Ende zuerst, in das mittlere Loch eines roten Blocks mit zwei runden Löchern. Schiebe das runde Loch eines kleinen roten Kreuzblocks auf das lange Ende. Drücke dieses Paar von links auf den oberen blauen Stift und einen zweiten kleinen roten Kreuzblock auf den unteren.
""")
way(x=-80)
pin(0, 0, -40, 'xy', 6558)
put(6536, RED, 0, 0, -60, 'yz')
put(42003, RED, -20, 0, -40, 'yz')
put(6536, RED, -20, 20, 20, 'zY')
stage(85, 85, FACE, """
Press the same two red blocks onto the blue pins on the right.
Trykk de samme to røde blokkene på de blå pinnene på høyre side.
Наденьте такие же два красных блока на синие штифты справа.
Drücke rechts die gleichen zwei roten Blöcke auf die blauen Stifte.
""")
way(x=70)
put(42003, RED, 20, 0, -40, 'yz')
put(6536, RED, 20, 20, 20, 'zY')
stage(86, 86, FACE, """
Push a blue axle pin, cross end first, from above into the cross hole of each lower red block.
Skyv en blå akselpinne, kryssenden først, ovenfra inn i krysshullet i hver av de nederste røde blokkene.
Вставьте сверху в крестовое отверстие каждого нижнего красного переходника синий осевой штифт крестовым концом.
Schiebe von oben in das Kreuzloch jedes unteren roten Blocks einen blauen Achsstift, Kreuzende zuerst.
""")
way(z=-60)
for s in SIDES:
    pin(20*s, 20, 10, 'zx', 43093)

# The two side sensors stand turned by 45 degrees.
WORDS = {-1: (('touch sensor', 'left'), ('trykksensoren', 'venstre'), ('датчик касания', 'слева'), ('Berührungssensor', 'links')),
         1: (('colour sensor', 'right'), ('fargesensoren', 'høyre'), ('датчик цвета', 'справа'), ('Farbsensor', 'rechts'))}


def said(s, text):
    return '\n'.join(line.format(*WORDS[s][i]) for i, line in enumerate(text.strip().split('\n')))


late = []
for s in SIDES:
    page = 87 if s < 0 else 88
    a, b = 40+40*D, 40*D
    stage(page, page, FACE, said(s, """
Prepare the {0} on the table. Hold a red fork block over its foot and lock it with a red 2L axle through the outer cross hole. Push a grey 3L axle halfway through the middle hole of the foot.
Klargjør {0} på bordet. Hold en rød gaffelblokk over foten, og lås den med en rød 2L-aksel gjennom det ytterste krysshullet. Skyv en grå 3L-aksel halvveis gjennom det midterste hullet i foten.
Подготовьте {0} на столе. Наденьте красную вилку на его лапку и закрепите красной осью 2L через крайнее крестовое отверстие. Проденьте до середины серую ось 3L через среднее отверстие лапки.
Bereite den {0} auf dem Tisch vor. Halte einen roten Gabelblock über seinen Fuß und sichere ihn mit einer roten 2L-Achse durch das äußere Kreuzloch. Schiebe eine graue 3L-Achse zur Hälfte durch das mittlere Loch des Fußes.
"""), table=True)
    put(95648 if s < 0 else 95650, WHITE, s*a, 0, b, 'xy', -45*s, 'y')
    put(41678, RED, s*(a+b/2), 0, b/2, 'xy', -45*s, 'y')
    way(x=-60*D*s, z=-60*D)
    put(32062, RED, s*(a+b/2), 0, b/2, 'xy', -45*s, 'y')
    way(x=80*D*s, z=80*D)
    put(4519, GREY, s*a, 0, b, 'xy', -45*s, 'y')
    stage(page, page, FACE, said(s, """
Push a red angle connector onto the inner end of the 3L axle and a red bush onto the outer end. Push a red pin with stop into the round hole of the connector, but only until its end is flush. Push a grey 3L axle into its stop.
Skyv en rød vinkelkobling på den innerste enden av 3L-akselen og en rød bøssing på den ytterste. Skyv en rød pinne med stopp inn i det runde hullet i koblingen, men bare til enden er i flukt. Skyv en grå 3L-aksel inn i stoppen.
Наденьте на внутренний конец оси 3L красный угловой соединитель, а на внешний наденьте красную втулку. Вставьте в круглое отверстие соединителя красный штифт с упором, но так, чтобы его конец не выступал с другой стороны. В его упор вставьте серую ось 3L.
Schiebe einen roten Winkelverbinder auf das innere Ende der 3L-Achse und eine rote Buchse auf das äußere. Schiebe einen roten Stift mit Anschlag in das runde Loch des Verbinders, aber nur bis sein Ende bündig ist. Schiebe eine graue 3L-Achse in seinen Anschlag.
"""), table=True)
    way(x=-60*D*s, z=-60*D)
    put(32192, RED, 40*s, 0, 0, 'YZ' if s > 0 else 'yZ')
    way(x=-60*D*s, y=-60, z=-60*D)
    pin(40*s, 0, 0, 'yx', 32054)
    late.append(count())
    arrow((s*(40-60*D), -68, -60*D), (s*(40-60*D), -12, -60*D))
    way(x=-60*D*s, y=-110, z=-60*D)
    put(4519, GREY, 40*s, -40, 0, 'yx')
    late.append(count())
    way(x=60*D*s, z=60*D)
    put(3713, RED, s*(40+60*D), 0, 60*D, 'zy', -45*s, 'y')
    stage(page, page, FACE, said(s, """
Push the free cross end of the angle connector from the {1} onto the grey 3L axle of the infrared sensor.
Skyv den ledige kryssenden av vinkelkoblingen på den grå 3L-akselen i IR-sensoren fra {1}.
Наденьте свободный крестовый конец углового соединителя {1} на серую ось 3L инфракрасного датчика.
Schiebe das freie Kreuzende des Winkelverbinders von {1} auf die graue 3L-Achse des Infrarotsensors.
"""))
    dock(x=100*s)
stage(89, 89, FACE, """
Lay a grey frame on the table. Count the holes of its long sides from the lower short side. Put blue axle pins, round end first, from outside into holes 2 and 4. Put two long blue pins, long end first, from inside through the outer holes of the lower side.
Legg en grå ramme på bordet. Tell hullene på langsidene fra den nederste kortsiden. Sett blå akselpinner, den runde enden først, utenfra i hull 2 og 4. Sett to lange blå pinner, den lange enden først, innenfra gjennom de ytterste hullene på den nederste siden.
Положите на стол серую раму. Считайте отверстия длинных сторон от нижней короткой стороны. Снаружи вставьте в отверстия 2 и 4 синие осевые штифты круглым концом. Изнутри вставьте в крайние отверстия нижней стороны два длинных синих штифта длинным концом.
Lege einen grauen Rahmen auf den Tisch. Zähle die Löcher seiner langen Seiten von der unteren kurzen Seite aus. Stecke von außen blaue Achsstifte, rundes Ende zuerst, in die Löcher 2 und 4. Schiebe von innen zwei lange blaue Stifte, langes Ende zuerst, durch die äußeren Löcher der unteren Seite.
""", table=True)
put(64179, GREY, 0, 20, 60)
for s in SIDES:
    way(x=60*s)
    for z in (60, 100):
        pin(50*s, 20, z, 'xy' if s > 0 else 'Xy', 43093)
    way(z=-60)
    pin(20*s, 20, 120, 'zx', 6558)
stage(89, 89, FACE, """
Push a red 3L cross block onto the two cross ends on each side. Put a red pin with stop through its middle hole, the stop towards you. Press a 3L beam from inside onto the two long blue pins.
Skyv en rød 3L-kryssblokk på de to kryssendene på hver side. Sett en rød pinne med stopp gjennom midthullet, med stoppen mot deg. Trykk en 3L-bjelke innenfra på de to lange blå pinnene.
С каждой стороны наденьте на два крестовых конца красный переходник 3L. Вставьте в его среднее отверстие красный штифт с упором, упором к себе. Изнутри наденьте на два длинных синих штифта балку 3L.
Schiebe auf jeder Seite einen roten 3L-Kreuzblock auf die zwei Kreuzenden. Stecke einen roten Stift mit Anschlag durch sein Mittelloch, den Anschlag zu dir. Drücke von innen einen 3L-Träger auf die zwei langen blauen Stifte.
""", table=True)
for s in SIDES:
    way(x=50*s)
    put(32184, RED, 60*s, 20, 80, 'xz')
    way(x=50*s, y=70)
    pin(60*s, 20, 80, 'Yx', 32054)
way(z=-50)
beam(3, 0, 20, 100, 'yzx')
stage(89, 89, FACE, """
Press the frame from above onto the two blue axle pins of the sensor unit, with the outer holes of its upper short side.
Trykk rammen ovenfra på de to blå akselpinnene på sensorenheten, med de ytterste hullene på den øverste kortsiden.
Наденьте раму сверху на два синих осевых штифта узла датчиков крайними отверстиями верхней короткой стороны.
Drücke den Rahmen von oben auf die zwei blauen Achsstifte der Sensoreinheit, mit den äußeren Löchern seiner oberen kurzen Seite.
""")
carry(since(FOCUS[len(STEPS)-1]), z=-90)
for s in SIDES:
    arrow((20*s, 20, -78), (20*s, 20, -14))
stage(90, 90, [.2, .68, -.7, 0, -.7, -.7], """
Join two T beams with two black pins through the ends of their crossbars. Lay them on the middle red block, the crossbars at the frame. Push a tan 3L axle with stud through the end holes of both stems into the red block, up to the stud.
Fest to T-bjelker sammen med to svarte pinner gjennom endene av tverrstykkene. Legg dem på den midterste røde blokken, med tverrstykkene ved rammen. Skyv en beige 3L-aksel med knott gjennom endehullene i begge stammene og inn i den røde blokken, helt til knotten.
Соедините две Т-образные балки двумя чёрными штифтами через концы перекладин. Положите их на средний красный переходник, перекладинами к раме. Проденьте бежевую ось 3L с шипом через крайние отверстия обеих ножек в красный переходник, до шипа.
Verbinde zwei T-Träger mit zwei schwarzen Stiften durch die Enden ihrer Querbalken. Lege sie auf den mittleren roten Block, die Querbalken am Rahmen. Schiebe eine beige 3L-Achse mit Noppe durch die Endlöcher beider Stiele in den roten Block, bis zur Noppe.
""")
way(y=75)
put(60484, BLACK, 0, 20, -60)
for s in SIDES:
    way(y=125 if s > 0 else 135)
    pin(20*s, 30, -20, 'yx')
way(y=190)
put(60484, BLACK, 0, 40, -60)
way(y=280)
put(6587, TAN, 0, 20, -60, 'yx')
stage(91, 91, REAR, """
Build the crossbeam on the table. Push the short end of a dark 5.5L axle with stop into a cross hole of a red 3L cross block. Push a long blue pin through the middle hole of the block. Press a red block with two round holes onto each end of the pin, with its middle hole.
Bygg tverrbjelken på bordet. Skyv den korte enden av en mørk 5,5L-aksel med stopp inn i et krysshull i en rød 3L-kryssblokk. Skyv en lang blå pinne gjennom midthullet i blokken. Trykk en rød blokk med to runde hull på hver ende av pinnen, med midthullet.
Соберите поперечную балку на столе. Вставьте короткий конец тёмной оси 5,5L с упором в крестовое отверстие красного переходника 3L. Проденьте через среднее отверстие переходника длинный синий штифт. На оба его конца наденьте средним отверстием красные блоки с двумя круглыми отверстиями.
Baue den Querträger auf dem Tisch. Schiebe das kurze Ende einer dunklen 5,5L-Achse mit Anschlag in ein Kreuzloch eines roten 3L-Kreuzblocks. Schiebe einen langen blauen Stift durch das Mittelloch des Blocks. Drücke auf jedes Ende des Stifts einen roten Block mit zwei runden Löchern, mit dem mittleren Loch.
""", table=True)
put(32184, RED, 0, 20, 60, 'yz')
way(y=-60)
put(32209, DARK, 0, -27, 80, 'Yx')
way(x=-80)
pin(0, 20, 60, 'xy', 6558)
for s in SIDES:
    way(x=(60 if s > 0 else -140))
    put(42003, RED, 20*s, 20, 60, 'yZ')
stage(91, 91, REAR, """
Insert blue axle pins cross first into both red blocks from above. Fit the 11L beam over both pins and the axle at holes 5 to 7. Fit long blue pins long end first in holes 1 and 11, red stop pins from below in 2 and 10.
Sett blå akselpinner ovenfra i de røde blokkene, kryssenden først. Tre 11L-bjelken på pinnene og akselen med hull 5 til 7. Sett lange blå pinner med lang ende først i hull 1 og 11 og røde stoppinner nedenfra i 2 og 10.
Вставьте синие осевые штифты сверху в красные блоки крестовым концом. Наденьте балку 11L отверстиями 5–7 на штифты и ось. Вставьте длинные синие штифты длинным концом в отверстия 1 и 11, красные с упором снизу в 2 и 10.
Stecke blaue Achsstifte von oben mit dem Kreuzende in beide roten Blöcke. Setze Loch 5 bis 7 des 11L-Trägers auf die Stifte und die Achse. Stecke lange blaue Stifte mit dem langen Ende in Loch 1 und 11 und rote Stoppstifte von unten in 2 und 10.
""", table=True)
way(y=-80)
for s in SIDES:
    pin(20*s, 10, 80, 'yx', 43093)
way(y=-140)
beam(11, 0, 0, 80, 'Zy', RED)
for s in SIDES:
    way(y=-200)
    pin(100*s, 0, 80, 'yx', 6558)
    way(y=-140+80)
    pin(80*s, 0, 80, 'Yx', 32054)
stage(91, 92, REAR, """
Turn the head around. Press the crossbeam onto the two red pins beside the frame, with holes 3 and 9. Now push the two upright 3L axles down until the red pins below them sit in the corners of the frame.
Snu hodet. Trykk tverrbjelken på de to røde pinnene ved siden av rammen, med hull 3 og 9. Skyv nå de to loddrette 3L-akslene ned til de røde pinnene under dem sitter i hjørnene på rammen.
Поверните голову другой стороной. Наденьте поперечную балку на два красных штифта рядом с рамой отверстиями 3 и 9. Теперь нажмите сверху на две вертикальные оси 3L, пока красные штифты под ними не войдут в углы рамы.
Drehe den Kopf um. Drücke den Querträger mit den Löchern 3 und 9 auf die zwei roten Stifte neben dem Rahmen. Schiebe jetzt die zwei senkrechten 3L-Achsen nach unten, bis die roten Stifte darunter in den Ecken des Rahmens sitzen.
""")
dock(y=-110)
push(late, y=-20)
for s in SIDES:
    arrow((40*s, -150, 0), (40*s, -92, 0))
stage(93, 93, FACE, """
Build the turning gear on the table. Push a dark 5.5L axle with stop, long end first, through an end hole of a 5L beam and the large black gear. Press a grey block with four pins onto the beam with holes 3 and 5. Put a long blue pin, short end first, into hole 2.
Bygg svingmekanismen på bordet. Skyv en mørk 5,5L-aksel med stopp, den lange enden først, gjennom et endehull i en 5L-bjelke og det store svarte tannhjulet. Trykk en grå blokk med fire pinner på bjelken med hull 3 og 5. Sett en lang blå pinne, den korte enden først, i hull 2.
Соберите поворотный механизм на столе. Проденьте тёмную ось 5,5L с упором длинным концом через крайнее отверстие балки 5L и большую чёрную шестерню. Вставьте в отверстия 3 и 5 балки серый блок с четырьмя штифтами. В отверстие 2 вставьте длинный синий штифт коротким концом.
Baue das Drehgetriebe auf dem Tisch. Schiebe eine dunkle 5,5L-Achse mit Anschlag, langes Ende zuerst, durch ein Endloch eines 5L-Trägers und das große schwarze Zahnrad. Drücke einen grauen Block mit vier Stiften in die Löcher 3 und 5 des Trägers. Stecke einen langen blauen Stift, kurzes Ende zuerst, in Loch 2.
""", table=True)
beam(5, 0, 60, 80)
way(y=-60)
put(32498, BLACK, 0, 40, 40, 'xz')
way(y=103)
put(32209, DARK, 0, 33, 40, 'Yx')
way(y=70)
pin(0, 80, 60, 'yx', 6558)
put(48989, GREY, 0, 80, 100, 'xz')
stage(93, 93, FACE, """
Hold the small black gear against the beam, so that it meshes with the large one. Push a dark grey 4L axle with stop from the gear side through the gear, hole 4 of the beam and the grey block, up to the stop.
Hold det lille svarte tannhjulet inntil bjelken, slik at det griper inn i det store. Skyv en mørkegrå 4L-aksel med stopp fra tannhjulsiden gjennom tannhjulet, hull 4 i bjelken og den grå blokken, helt til stoppen.
Приложите маленькую чёрную шестерню к балке, чтобы она вошла в зацепление с большой. Со стороны шестерён проденьте тёмно-серую ось 4L с упором через шестерню, отверстие 4 балки и серый блок до упора.
Halte das kleine schwarze Zahnrad an den Träger, sodass es in das große greift. Schiebe von der Zahnradseite eine dunkelgraue 4L-Achse mit Anschlag durch das Zahnrad, Loch 4 des Trägers und den grauen Block, bis zum Anschlag.
""", table=True)
put(32270, BLACK, 0, 40, 100, 'xz')
way(y=-90)
put(87083, DARK, 0, 68, 100, 'Yx')
stage(93, 93, FACE, """
Turn the head back. Push the long axle of the turning gear into the free cross hole in the middle of the head. The head now turns on this axle.
Snu hodet tilbake. Skyv den lange akselen på svingmekanismen inn i det ledige krysshullet midt i hodet. Hodet dreier nå på denne akselen.
Поверните голову обратно. Вставьте длинную ось поворотного механизма в свободное крестовое отверстие в середине головы. Теперь голова поворачивается на этой оси.
Drehe den Kopf zurück. Schiebe die lange Achse des Drehgetriebes in das freie Kreuzloch in der Mitte des Kopfs. Der Kopf dreht sich jetzt auf dieser Achse.
""")
dock(y=110)

for s in SIDES:
    page = 94 if s < 0 else 95
    side = {-1: ('left', 'venstre', 'левую', 'linke'), 1: ('right', 'høyre', 'правую', 'rechte')}[s]
    stage(page, page, [-abs(FACE[0]), *FACE[1:3], .05, *FACE[4:]] if s < 0 else FACE, """
Build the {} jaw on the table. Push a red 2L axle halfway into one end of a red angle connector and a red tooth onto the axle. Put a black pin into the round hole of the connector.
Bygg den {} kjeven på bordet. Skyv en rød 2L-aksel halvveis inn i den ene enden av en rød vinkelkobling, og en rød tann på akselen. Sett en svart pinne i det runde hullet i koblingen.
Соберите {} челюсть на столе. Вставьте красную ось 2L до середины в один конец красного углового соединителя, а на ось наденьте красный зуб. В круглое отверстие соединителя вставьте чёрный штифт.
Baue die {} Kieferseite auf dem Tisch. Schiebe eine rote 2L-Achse halb in ein Ende eines roten Winkelverbinders und einen roten Zahn auf die Achse. Stecke einen schwarzen Stift in das runde Loch des Verbinders.
""".strip().replace('{}', '%s') % side, table=True)
    put(32192, RED, 60*s, 0, -60, 'YZ' if s > 0 else 'yZ')
    way(x=40*D*s, z=40*D)
    put(32062, RED, s*(60+30*D), 0, -60+30*D, 'xy', -45*s, 'y')
    way(x=90*D*s, z=90*D)
    put(41669, RED, s*(60+40*D), 0, -60+40*D, 'YX', -45*s, 'y')
    way(y=50)
    pin(60*s, 10, -60, 'yx')
    stage(page, page, FACE, """
Press a double bent beam onto this black pin, with hole 3 of its short arm. Push a grey 3L axle through the end hole of this arm and put black pins into holes 3 and 7 of the long arm, counted from its end. Press a second double bent beam onto all three.
Trykk en dobbeltbøyd bjelke på denne svarte pinnen, med hull 3 i den korte armen. Skyv en grå 3L-aksel gjennom endehullet i denne armen, og sett svarte pinner i hull 3 og 7 i den lange armen, talt fra enden. Trykk en ny dobbeltbøyd bjelke på alle tre.
Наденьте на этот чёрный штифт дважды изогнутую балку отверстием 3 короткого плеча. Проденьте серую ось 3L через крайнее отверстие этого плеча, а в отверстия 3 и 7 длинного плеча, считая от конца, вставьте чёрные штифты. Наденьте на все три вторую дважды изогнутую балку.
Drücke einen doppelt gebogenen Träger mit Loch 3 seines kurzen Arms auf diesen schwarzen Stift. Schiebe eine graue 3L-Achse durch das Endloch dieses Arms und stecke schwarze Stifte in die Löcher 3 und 7 des langen Arms, vom Ende gezählt. Drücke einen zweiten doppelt gebogenen Träger auf alle drei.
""", table=True)
    way(y=60)
    put(32009, BLACK, 100*s, 20, -60, 'Xy' if s > 0 else 'xY')
    way(y=120)
    put(4519, GREY, 20*s, 20, -60, 'yx')
    for z in (-20, 60):
        pin(100*s, 30, z, 'yx')
    way(y=180)
    put(32009, BLACK, 100*s, 40, -60, 'Xy' if s > 0 else 'xY')
    stage(page, page, FACE, """
Press the jaw onto the head. The grey axle goes into the cross hole of the {} red block, hole 2 of the long arm onto the long blue pin of the crossbeam.
Trykk kjeven på hodet. Den grå akselen går inn i krysshullet i den {} røde blokken, hull 2 i den lange armen på den lange blå pinnen i tverrbjelken.
Наденьте челюсть на голову. Серая ось входит в крестовое отверстие {} красного блока, отверстие 2 длинного плеча садится на длинный синий штифт поперечной балки.
Drücke die Kieferseite auf den Kopf. Die graue Achse kommt in das Kreuzloch des {} roten Blocks, Loch 2 des langen Arms auf den langen blauen Stift des Querträgers.
""".strip().replace('{}', '%s') % {-1: ('left', 'venstre', 'левого', 'linken'), 1: ('right', 'høyre', 'правого', 'rechten')}[s])
    dock(y=120)
stage(96, 96, REAR, """
Face the sensor sockets. Fit a T beam over the red and blue pins at each end, crossbar outside. Press a grey block into both ends of each crossbar. Add the white covers, long sides towards you.
Snu sensorkontaktene mot deg. Sett en T-bjelke på rød og blå pinne i hver ende, tverrstykket ytterst. Trykk en grå blokk i begge ender av hvert tverrstykke. Sett på de hvite dekslene med langsiden mot deg.
Поверните разъёмы к себе. По краям поставьте на красный и синий штифты Т-балки перекладинами наружу. На концы каждой перекладины наденьте серый блок. Добавьте белую крышку длинной стороной к себе.
Drehe die Buchsen zu dir. Setze außen je einen T-Träger auf Rot und Blau, Querbalken nach außen. Drücke je einen grauen Block in beide Enden des Querbalkens. Setze die weißen Abdeckungen mit der langen Seite zu dir auf.
""")
for s in SIDES:
    way(y=-60)
    put(60484, BLACK, 60*s, -20, 80, 'zY' if s > 0 else 'zy')
    way(y=-110)
    put(48989, GREY, 100*s, -40, 80, 'xz')
    way(y=-215)
    put(61070 if s > 0 else 61071, WHITE, 100*s, -60, 80, 'YX' if s > 0 else 'yx')
stage(97, 97, NAPE, """
Build the neck guard on the table. Push two long blue pins, short end first, into the side of a short white panel. Slide the long arm of a small L beam onto them, then the mirror-image panel.
Bygg nakkevernet på bordet. Skyv to lange blå pinner, den korte enden først, inn i siden på et kort hvitt panel. Skyv på den lange armen på en liten L-bjelke, og deretter det speilvendte panelet.
Соберите защиту шеи на столе. Вставьте в боковую сторону короткой белой панели два длинных синих штифта коротким концом. Наденьте на них длинное плечо маленькой Г-образной балки, затем зеркальную панель.
Baue den Nackenschutz auf dem Tisch. Schiebe zwei lange blaue Stifte, kurzes Ende zuerst, in die Seite einer kurzen weißen Verkleidung. Schiebe den langen Arm eines kleinen L-Trägers darauf, danach die spiegelbildliche Verkleidung.
""", table=True)
put(64391, WHITE, -20, 40, 160, 'Zx')
way(x=50)
for y in (0, -20):
    pin(0, y, 160, 'xy', 6558)
way(x=105)
put(32140, BLACK, 0, 40, 160, 'Zx')
way(x=155)
put(64683, WHITE, 20, 40, 160, 'zX')
UNDERNECK = [.35, .75, .55, 0, -.55, .8]
stage(97, 97, UNDERNECK, """
Put two black pins into the thick end of each panel, one near the L beam and one in the outer corner. Press a 7L beam onto the two outer pins and a 3L beam onto the two inner pins.
Sett to svarte pinner i den tykke enden av hvert panel, en nær L-bjelken og en i det ytre hjørnet. Trykk en 7L-bjelke på de to ytterste pinnene og en 3L-bjelke på de to innerste.
Вставьте в толстый конец каждой панели два чёрных штифта: один рядом с Г-образной балкой, другой в наружный угол. Наденьте на два наружных штифта балку 7L, а на два внутренних наденьте балку 3L.
Stecke in das dicke Ende jeder Verkleidung zwei schwarze Stifte, einen neben dem L-Träger und einen in die äußere Ecke. Drücke auf die zwei äußeren Stifte einen 7L-Träger und auf die zwei inneren einen 3L-Träger.
""", table=True)
way(y=50)
for s in SIDES:
    pin(20*s, 50, 160, 'yx')
    pin(60*s, 50, 140, 'yx')
way(y=100)
beam(7, 0, 60, 140, 'Zy')
beam(3, 0, 60, 160, 'Zy')
stage(97, 97, NAPE, """
Turn the head around. Press a grey block with four pins between the panels into their inner holes. Push the neck guard with the two free holes of this block onto the long blue pins of the frame.
Snu hodet. Trykk en grå blokk med fire pinner i de innerste hullene i panelene, mellom panelene. Skyv nakkevernet på de lange blå pinnene i rammen med de to ledige hullene i denne blokken.
Поверните голову другой стороной. Вставьте между панелями в их внутренние отверстия серый блок с четырьмя штифтами. Наденьте защиту шеи двумя свободными отверстиями этого блока на длинные синие штифты рамы.
Drehe den Kopf um. Drücke zwischen den Verkleidungen einen grauen Block mit vier Stiften in ihre inneren Löcher. Schiebe den Nackenschutz mit den zwei freien Löchern dieses Blocks auf die langen blauen Stifte des Rahmens.
""")
put(48989, GREY, 0, 20, 140, 'zx')
dock(z=110)
SOCKETS = [.3, -.78, .55]
stage(98, 98, SOCKETS, """
Plug a 35 cm cable into the touch sensor and another into the colour sensor. Lead both cables down behind the head, between the head and the neck guard.
Koble en 35 cm-kabel til trykksensoren og en til fargesensoren. Før begge kablene ned bak hodet, mellom hodet og nakkevernet.
Подключите один кабель 35 см к датчику касания, другой подключите к датчику цвета. Проведите оба кабеля вниз позади головы, между головой и защитой шеи.
Stecke ein 35-cm-Kabel in den Berührungssensor und eines in den Farbsensor. Führe beide Kabel hinter dem Kopf nach unten, zwischen Kopf und Nackenschutz.
""")
CABLES[len(STEPS)] = {'35 cm': 2}
for s in SIDES:
    arrow((55*s, 60, 122), (52*s, -30, 128), (30*s, -62, 108), (24*s, -50, 76), (45*s, -42, 53))
stage(99, 99, SOCKETS, """
Plug the 50 cm cable into the infrared sensor. Lead it down between the other two cables.
Koble 50 cm-kabelen til IR-sensoren. Før den ned mellom de to andre kablene.
Подключите кабель 50 см к инфракрасному датчику. Проведите его вниз между двумя другими кабелями.
Stecke das 50-cm-Kabel in den Infrarotsensor. Führe es zwischen den beiden anderen Kabeln nach unten.
""")
CABLES[len(STEPS)] = {'50 cm': 1}
arrow((0, 60, 120), (0, -40, 128), (0, -62, 100), (0, -52, 65), (0, -42, 34))
stage(100, 100, CROWN, """
Build the crown on the table. Push a grey double pin and, in the hole beside it, a grey 3L axle into the side of a long white panel. Slide a red bush onto the axle, then press on the mirror-image panel.
Bygg kronen på bordet. Skyv en grå dobbeltpinne og, i hullet ved siden av, en grå 3L-aksel inn i siden på et langt hvitt panel. Skyv en rød bøssing på akselen, og trykk deretter på det speilvendte panelet.
Соберите гребень на столе. Вставьте в боковую сторону длинной белой панели серый двойной штифт, а в соседнее отверстие вставьте серую ось 3L. Наденьте на ось красную втулку, затем наденьте зеркальную панель.
Baue den Kamm auf dem Tisch. Schiebe einen grauen Doppelstift und in das Loch daneben eine graue 3L-Achse in die Seite einer langen weißen Verkleidung. Schiebe eine rote Buchse auf die Achse und drücke dann die spiegelbildliche Verkleidung auf.
""", table=True)
put(64393, WHITE, -20, -80, 130, 'yx')
way(x=60)
put(32138, GREY, 0, -80, 80, 'xz')
put(4519, GREY, 0, -80, 50)
way(x=115)
put(3713, RED, 0, -80, 50, 'zy')
way(x=170)
put(64681, WHITE, 20, -80, 130, 'YX')
stage(100, 100, [.3, -.5, .8], """
Push a black ball pin into the lower hole at the thick end of each panel. Push a blue axle pin, round end first, into the hole above it. Push a white tooth onto each cross end, its tip pointing up and outwards.
Skyv en svart kulepinne inn i det nederste hullet i den tykke enden av hvert panel. Skyv en blå akselpinne, den runde enden først, inn i hullet over. Skyv en hvit tann på hver kryssende, med spissen opp og utover.
Вставьте в нижнее отверстие на толстом конце каждой панели чёрный шаровой штифт. В отверстие над ним вставьте синий осевой штифт круглым концом. Наденьте на каждый крестовый конец белый зуб остриём вверх и наружу.
Schiebe in das untere Loch am dicken Ende jeder Verkleidung einen schwarzen Kugelstift. Schiebe in das Loch darüber einen blauen Achsstift, rundes Ende zuerst. Schiebe auf jedes Kreuzende einen weißen Zahn, die Spitze nach oben und außen.
""", table=True)
for s in SIDES:
    way(z=50)
    pin(40*s, -60, 140, 'Zx', 6628)
    put(43093, BLUE, 20*s, -80, 140, 'zx', 22*s, 'z')
    way(z=100)
    put(41669, WHITE, 20*s, -80, 150, 'yZ' if s > 0 else 'YZ', 22*s, 'z')
stage(100, 101, CROWN, """
Press the crown from above onto the upright dark axle of the head. The axle goes into the cross hole of the grey double pin. All three cables come out behind it.
Trykk kronen ovenfra på den loddrette mørke akselen i hodet. Akselen går inn i krysshullet i den grå dobbeltpinnen. Alle tre kablene kommer ut bak den.
Наденьте гребень сверху на вертикальную тёмную ось головы. Ось входит в крестовое отверстие серого двойного штифта. Все три кабеля выходят позади него.
Drücke den Kamm von oben auf die senkrechte dunkle Achse des Kopfs. Die Achse kommt in das Kreuzloch des grauen Doppelstifts. Alle drei Kabel kommen dahinter heraus.
""")
dock(y=-110)
head = home
begin(1)
use(ROBOT)
stage(102, 102, [.85, -.35, -.4], """
Set the head on the neck. The dark axle goes into the red hub of the medium motor, the blue pin and the grey pins into the holes in line with it. Lead the three sensor cables down behind the back.
Sett hodet på nakken. Den mørke akselen går inn i det røde navet på den mellomstore motoren, den blå og de grå pinnene i hullene på linje med det. Før de tre sensorkablene ned bak ryggen.
Установите голову на шею. Тёмная ось входит в красную ступицу среднего мотора, синий и серые штифты входят в отверстия в ряд с ней. Проведите три кабеля датчиков вниз позади спины.
Setze den Kopf auf den Hals. Die dunkle Achse kommt in die rote Nabe des mittleren Motors, der blaue und die grauen Stifte in die Löcher in einer Reihe mit ihr. Führe die drei Sensorkabel hinter dem Rücken nach unten.
""")
use(HEAD)
dock(y=-130, start=head)
use(ROBOT)
stage(103, 103, [.45, -.1, -.9], """
Lead the cables between the legs to the lower ports of the EV3. Plug the touch sensor into port 1, the colour sensor into port 3 and the infrared sensor into port 4. Port 2 stays empty.
Før kablene mellom beina til de nederste portene på EV3. Koble trykksensoren til port 1, fargesensoren til port 3 og IR-sensoren til port 4. Port 2 er tom.
Проведите кабели между ногами к нижним портам EV3. Подключите датчик касания к порту 1, датчик цвета к порту 3, а инфракрасный датчик к порту 4. Порт 2 остаётся пустым.
Führe die Kabel zwischen den Beinen zu den unteren Anschlüssen des EV3. Stecke den Berührungssensor in Anschluss 1, den Farbsensor in Anschluss 3 und den Infrarotsensor in Anschluss 4. Anschluss 2 bleibt leer.
""")
use(SPINE)
for x in (-42, 14, 42):
    arrow((x*.6, 20, 245), (x*.8, 60, 262), (x, 85, 250), (x, 85, 206))
use(ROBOT)
stage(104, 104, [.5, -.2, .87], """
Keep the wires clear of the wheels. Turn the head gently about 7° each way. Stop if a wire pulls tight.
Hold kablene unna hjulene. Drei hodet forsiktig omtrent 7° hver vei. Stopp hvis en kabel strammes.
Отведите провода от колёс. Осторожно поверните голову примерно на 7° в каждую сторону. Если провод натянулся, остановитесь.
Halte die Kabel von den Rädern fern. Drehe den Kopf vorsichtig etwa 7° nach jeder Seite. Halte an, wenn ein Kabel spannt.
""")
move(since(1))

# Pages 105-128. The controller around the infrared beacon. Its black window looks along -z.
begin()
beacon = home
apart = -420
HAND = frame(0, -63, 150)
use(HAND)
LEFT = [-.65, -.39, .65]
RIGHT = [.65, -.39, .65]
BOTTOM = [-.83, .39, -.39, -.48, -.86, .16]
stage(105, 105, LEFT, """
Start the controller. Push two black pins into each side of the infrared beacon, into the two holes nearest the black window.
Begynn på kontrolleren. Skyv to svarte pinner inn i hver side av IR-fjernkontrollen, i de to hullene nærmest det svarte vinduet.
Начните собирать пульт. Вставьте с каждой стороны инфракрасного маяка два чёрных штифта в два отверстия, ближайших к чёрному окошку.
Beginne die Steuerung. Schiebe auf jeder Seite zwei schwarze Stifte in die Infrarot-Fernbedienung, in die zwei Löcher am schwarzen Fenster.
""")
put(72156, WHITE, 0, 0, 0)
for s in SIDES:
    way(x=60*s)
    for z in (-40, -20):
        pin(50*s, 0, z)
stage(106, 106, LEFT, """
Build two equal barrels on the table. Line up a yellow half bush, a red block with two round holes side by side and a grey tube. Push a dark 8L axle with stop from the bush through all of them, up to the stop.
Bygg to like løp på bordet. Legg en gul halvbøssing, en rød blokk med to runde hull ved siden av hverandre og et grått rør på rekke. Skyv en mørk 8L-aksel med stopp fra bøssingen gjennom alle, helt til stoppen.
Соберите на столе два одинаковых ствола. Положите в ряд жёлтую полувтулку, красный блок с двумя круглыми отверстиями рядом и серую трубку. Проденьте через них со стороны втулки тёмную ось 8L с упором до упора.
Baue auf dem Tisch zwei gleiche Läufe. Lege eine gelbe Halbbuchse, einen roten Block mit zwei runden Löchern nebeneinander und ein graues Rohr in eine Reihe. Schiebe eine dunkle 8L-Achse mit Anschlag von der Buchse aus durch alle, bis zum Anschlag.
""", table=True)
barrels = {}
for s in SIDES:
    x = 60*s
    way()
    put('32123b', YELLOW, x, 20, -15)
    put(32291, RED, x, 20, -30, 'zY')
    put(62462, GREY, x, 20, -60, 'zx')
    way(z=175)
    put(55013, DARK, x, 20, -88, 'zx')
    barrels[s] = list(range(count()-3, count()+1))
stage(106, 106, LEFT, """
Slide a yellow half bush, a grey worm gear and another yellow half bush onto the free end of each axle. Push them together up to the tube.
Skyv en gul halvbøssing, en grå snekke og enda en gul halvbøssing på den ledige enden av hver aksel. Skyv dem sammen inntil røret.
Наденьте на свободный конец каждой оси жёлтую полувтулку, серый червяк и ещё одну жёлтую полувтулку. Сдвиньте их вплотную к трубке.
Schiebe auf das freie Ende jeder Achse eine gelbe Halbbuchse, eine graue Schnecke und noch eine gelbe Halbbuchse. Schiebe sie zusammen bis an das Rohr.
""", table=True)
for s in SIDES:
    x = 60*s
    way(z=-105)
    put('32123b', YELLOW, x, 20, -85)
    way(z=-125)
    put(4716, GREY, x, 20, -110)
    way(z=-145)
    put('32123b', YELLOW, x, 20, -135)
    barrels[s] += range(count()-2, count()+1)
stage(106, 106, LEFT, """
Press the red block of each barrel onto the two black pins at the side of the beacon. The worm gears point to the front.
Trykk den røde blokken på hvert løp på de to svarte pinnene på siden av fjernkontrollen. Snekkene peker fremover.
Наденьте красный блок каждого ствола на два чёрных штифта сбоку маяка. Червяки направлены вперёд.
Drücke den roten Block jedes Laufs auf die zwei schwarzen Stifte an der Seite der Fernbedienung. Die Schnecken zeigen nach vorn.
""")
for s in SIDES:
    move(barrels[s], x=90*s)

gears = []
for s in (1, -1):
    page = 107 if s > 0 else 108
    EYES = RIGHT if s > 0 else LEFT
    X = 80*s
    a, b, c, d = {1: ('left', 'venstre', 'слева', 'links'), -1: ('right', 'høyre', 'справа', 'rechts')}[s]
    stage(page, page, EYES, f"""
For the {a} panel, join two grey four-pin blocks crosswise at the end holes. Fit a grey T block on the two lower pins. Insert an 8L stop axle from the front and add the red tooth, tip out.
For panelet til {b} setter du to grå blokker med fire pinner på tvers i endehullene. Sett en grå T-blokk på de to nederste pinnene. Før en 8L-aksel med stopp inn forfra og sett på den røde tannen med spissen ut.
Для панели {c} соедините два серых блока с четырьмя штифтами крест-накрест через крайние отверстия. Наденьте серый Т-блок на два нижних штифта. Вставьте спереди ось 8L с упором и наденьте красный зуб остриём наружу.
Verbinde für die Seite {d} zwei graue Vierstiftblöcke quer an den Endlöchern. Setze den grauen T-Block auf die beiden unteren Stifte. Schiebe die 8L-Achse mit Anschlag von vorn ein und stecke den roten Zahn mit der Spitze nach außen auf.
""", table=True)
    put(48989, GREY, 60*s, 0, 20, 'yz')
    way(y=60)
    put(48989, GREY, 60*s, 20, 20, 'xz')
    way(y=110)
    put(63869, GREY, X, 40, 20, 'zX' if s > 0 else 'Zx')
    way(y=110, z=-172)
    put(55013, DARK, X, 40, 88, 'Zx')
    way(y=110, z=60)
    put(41669, RED, X, 40, 40, 'Yz' if s > 0 else 'yz')
    stage(page, page, EYES, """
Slide the 20-tooth gear up to the red tooth. Fit the white panel on the outer pins, tip forward. Put a black pin low in the thick end. Start the 36-tooth gear on the axle.
Skyv tannhjulet med 20 tenner til den røde tannen. Sett panelet på de ytre pinnene, spissen fram. Sett en svart pinne nederst i den tykke enden. Tre hjulet med 36 tenner så vidt på akselen.
Сдвиньте шестерню с 20 зубьями до красного зуба. Наденьте панель на крайние штифты остриём вперёд. Внизу толстого конца вставьте чёрный штифт. Насадите шестерню с 36 зубьями на кончик оси.
Schiebe das Zahnrad mit 20 Zähnen bis zum roten Zahn. Setze die Verkleidung auf die äußeren Stifte, Spitze nach vorn. Stecke unten am dicken Ende einen schwarzen Stift ein. Setze das Rad mit 36 Zähnen auf die Achsspitze.
""", table=True)
    way(z=150)
    put(32269, BLACK, X, 40, 60)
    way(x=80*s)
    put(64681 if s > 0 else 64393, WHITE, X, 0, 80, 'YX' if s > 0 else 'yx')
    way(x=80*s, z=60)
    pin(X, 20, 90, 'zx')
    way(z=200)
    put(32498, BLACK, X, 40, 100, 'yX')
    gears.append(count())
    stage(page, page, EYES, f"""
Press the two inner pins of the grey block from the {a} into the side of the beacon, into the rear free holes.
Trykk de to innerste pinnene på den grå blokken fra {b} inn i siden av fjernkontrollen, i de ledige hullene bak.
Вставьте два внутренних штифта серого блока {c} в боковую сторону маяка, в свободные задние отверстия.
Drücke die zwei inneren Stifte des grauen Blocks von {d} in die Seite der Fernbedienung, in die freien hinteren Löcher.
""")
    dock(x=100*s)
stage(109, 109, LEFT, """
Build the rear beam on the table. Put black pins into holes 1 and 9 of a 9L beam and black ball pins into holes 4 and 6. Put a blue axle pin, round end first, into the middle hole and push a black knob wheel onto its cross end.
Bygg bakbjelken på bordet. Sett svarte pinner i hull 1 og 9 i en 9L-bjelke og svarte kulepinner i hull 4 og 6. Sett en blå akselpinne, den runde enden først, i midthullet, og skyv et svart knotthjul på kryssenden.
Соберите заднюю балку на столе. Вставьте в отверстия 1 и 9 балки 9L чёрные штифты, а в отверстия 4 и 6 вставьте чёрные шаровые штифты. В среднее отверстие вставьте синий осевой штифт круглым концом и наденьте на его крестовый конец чёрное кулачковое колесо.
Baue den hinteren Träger auf dem Tisch. Stecke schwarze Stifte in die Löcher 1 und 9 eines 9L-Trägers und schwarze Kugelstifte in die Löcher 4 und 6. Stecke einen blauen Achsstift, rundes Ende zuerst, in das Mittelloch und schiebe ein schwarzes Knaufrad auf das Kreuzende.
""", table=True)
beam(9, 0, 60, 80, 'yz')
way(z=60)
for s in SIDES:
    pin(80*s, 60, 90, 'zx')
    pin(20*s, 60, 90, 'Zx', 6628)
put(43093, BLUE, 0, 60, 90, 'zx', 45, 'z')
way(z=110)
put(32072, BLACK, 0, 60, 100, 'xy', 45, 'z')
stage(109, 109, LEFT, """
Hold the rear beam under the two axles, close to the ends of the panels, the knob wheel to the back. Its two black pins point to the large gears.
Hold bakbjelken under de to akslene, tett inntil endene av panelene, med knotthjulet bakover. De to svarte pinnene peker mot de store tannhjulene.
Держите заднюю балку под двумя осями вплотную к концам панелей, кулачковым колесом назад. Два её чёрных штифта направлены к большим шестерням.
Halte den hinteren Träger unter die zwei Achsen, dicht an die Enden der Verkleidungen, das Knaufrad nach hinten. Seine zwei schwarzen Stifte zeigen zu den großen Zahnrädern.
""")
carry(since(FOCUS[len(STEPS)-1]), y=80)
for s in SIDES:
    arrow((65*s, 128, 80), (65*s, 74, 80))
stage(110, 110, LEFT, """
Push both large gears forward. A hole of each gear goes onto the pin of the panel above the axle, another onto the pin of the rear beam below it. This holds the rear beam.
Skyv begge de store tannhjulene fremover. Ett hull i hvert tannhjul går på pinnen i panelet over akselen, et annet på pinnen i bakbjelken under den. Slik holdes bakbjelken fast.
Сдвиньте обе большие шестерни вперёд. Одно отверстие каждой шестерни садится на штифт панели над осью, другое садится на штифт задней балки под ней. Так задняя балка закреплена.
Schiebe beide großen Zahnräder nach vorn. Ein Loch jedes Zahnrads kommt auf den Stift der Verkleidung über der Achse, ein anderes auf den Stift des hinteren Trägers darunter. So hält der hintere Träger.
""")
push(gears, z=60)
for s in SIDES:
    for y in (20, 60):
        arrow((80*s, y, 235), (80*s, y, 175))
stage(111, 111, LEFT, """
Slide a black wheel rim onto each axle, up to the large gear.
Skyv en svart felg på hver aksel, inntil det store tannhjulet.
Наденьте на каждую ось чёрный колёсный диск вплотную к большой шестерне.
Schiebe auf jede Achse eine schwarze Felge, bis an das große Zahnrad.
""")
way(z=100)
for s in SIDES:
    put(56145, BLACK, 80*s, 40, 135)
stage(112, 112, LEFT, """
Push a dark grey gear with 24 teeth onto the end of each axle, up to the rim.
Skyv et mørkegrått tannhjul med 24 tenner på enden av hver aksel, inntil felgen.
Наденьте на конец каждой оси тёмно-серую шестерню на 24 зуба вплотную к диску.
Schiebe auf das Ende jeder Achse ein dunkelgraues Zahnrad mit 24 Zähnen, bis an die Felge.
""")
way(z=60)
for s in SIDES:
    put('3648b', DARK, 80*s, 40, 165)

# Pages 113-122. The grip under the beacon. LEGO draws it with the first beam at the far side.
begin()
grip = home
stage(113, 113, LEFT, """
Build the grip on the table. Lay a long bent beam down, the short arm to the right and down. Put a black pin into the hole at the bend from the near side.
Bygg grepet på bordet. Legg en lang bøyd bjelke med den korte armen mot høyre og ned. Sett en svart pinne i hullet i bøyen fra siden nærmest deg.
Соберите рукоятку на столе. Положите длинную изогнутую балку коротким плечом вправо и вниз. С ближней стороны вставьте чёрный штифт в отверстие на изгибе.
Baue den Griff auf dem Tisch. Lege einen langen gebogenen Träger hin, den kurzen Arm nach rechts unten. Stecke von der nahen Seite einen schwarzen Stift in das Loch am Knick.
""")
put(32271, BLACK, 40, 60, 60, 'yx')
way(x=-60)
pin(30, 60, -60)
stage(114, 114, LEFT, """
Press a 5L beam onto this pin with its second hole from the right. Both beams are parallel.
Trykk en 5L-bjelke på denne pinnen med det andre hullet fra høyre. De to bjelkene er parallelle.
Наденьте на этот штифт балку 5L вторым отверстием справа. Обе балки параллельны.
Drücke einen 5L-Träger mit dem zweiten Loch von rechts auf diesen Stift. Beide Träger liegen parallel.
""")
way(x=-60)
beam(5, 20, 60, -40, 'yx')
stage(115, 115, LEFT, """
Hold a small grey wheel hub between two red 3L cross blocks. Push a grey 3L axle through one end of the blocks and the hub, and a grey 5L axle through the other end. Push the 5L axle into the end hole of the short arm.
Hold en liten grå felg mellom to røde 3L-kryssblokker. Skyv en grå 3L-aksel gjennom den ene enden av blokkene og felgen, og en grå 5L-aksel gjennom den andre enden. Skyv 5L-akselen inn i endehullet i den korte armen.
Поместите маленький серый диск колеса между двумя красными переходниками 3L. Проденьте серую ось 3L через один конец переходников и диск, а серую ось 5L проденьте через другой конец. Вставьте ось 5L в крайнее отверстие короткого плеча.
Halte eine kleine graue Felge zwischen zwei rote 3L-Kreuzblöcke. Schiebe eine graue 3L-Achse durch ein Ende der Blöcke und die Felge und eine graue 5L-Achse durch das andere Ende. Schiebe die 5L-Achse in das Endloch des kurzen Arms.
""")
TILT = 53.130102354
way(x=-60)
put(32184, RED, 20, 104, -68, 'xy', TILT)
way(x=-90)
put(42610, GREY, 0, 116, -52, 'zy', TILT)
way(x=-120)
put(32184, RED, -20, 104, -68, 'xy', TILT)
way(x=-216)
put(32073, GREY, 0, 92, -84, 'xy', TILT)
way(x=-196)
put(4519, GREY, 0, 116, -52, 'xy', TILT)
stage(116, 116, LEFT, """
Fit the blue axle pin into the red connector from the left, cross first. Add the grey pin. Push the long blue pin through, long end first. Press both into the 5L beam, grey in the middle.
Sett den blå akselpinnen inn fra venstre i den røde koblingen, kryssenden først. Sett på den grå pinnen. Skyv den lange blå pinnen gjennom, lang ende først. Trykk begge i 5L-bjelken, grå i midten.
Вставьте синий осевой штифт слева в красный соединитель крестом вперёд. Наденьте серый штифт. Вставьте длинный синий штифт длинным концом. Вдавите оба в балку 5L, серый в середину.
Stecke den blauen Achsstift links mit dem Kreuzende in den roten Verbinder. Setze den grauen Stift auf. Schiebe den langen blauen Stift mit dem langen Ende durch. Drücke beide in den 5L-Träger, grau in die Mitte.
""")
way(x=-70)
put(32034, RED, 0, 60, -80, 'xy')
pin(0, 60, -50, 'Zx', 43093)
pin(0, 60, -40, 'xz', 87082)
way(x=-140)
pin(0, 60, -80, 'xy', 6558)
stage(117, 117, LEFT, """
Push a grey 5L axle halfway through each cross hole of a red 3L cross block. Put a black pin into its middle hole from below. Push both axles into the long bent beam, holes 3 and 5 from the left.
Skyv en grå 5L-aksel halvveis gjennom hvert krysshull i en rød 3L-kryssblokk. Sett en svart pinne i midthullet nedenfra. Skyv begge akslene inn i den lange bøyde bjelken, hull 3 og 5 fra venstre.
Проденьте до середины серую ось 5L через каждое крестовое отверстие красного переходника 3L. Снизу вставьте в его среднее отверстие чёрный штифт. Вставьте обе оси в длинную изогнутую балку, в отверстия 3 и 5 слева.
Schiebe durch jedes Kreuzloch eines roten 3L-Kreuzblocks eine graue 5L-Achse bis zur Hälfte. Stecke von unten einen schwarzen Stift in sein Mittelloch. Schiebe beide Achsen in den langen gebogenen Träger, in die Löcher 3 und 5 von links.
""")
way(x=-90)
put(32184, RED, 0, 60, 0, 'xz')
for z in (20, -20):
    put(32073, GREY, 0, 60, z)
way(x=-90, y=50)
pin(0, 70, 0, 'yx')
stage(118, 118, LEFT, """
Fit a black pin in the centre of the red 3L block from above, 3L axles at both ends. Slide them into holes 2 and 4 from behind. Inside the grip, fit the red connector on the left axle, black pin below.
Sett en svart pinne ovenfra midt i den røde 3L-blokken og 3L-aksler i endene. Skyv akslene inn bakfra i hull 2 og 4. Sett den røde koblingen på venstre aksel inni grepet, svart pinne ned.
В середину красного блока 3L вставьте сверху чёрный штифт, по краям оси 3L. Введите оси сзади в отверстия 2 и 4. Внутри рукоятки наденьте на левую ось красный соединитель чёрным штифтом вниз.
Stecke von oben einen schwarzen Stift mittig in den roten 3L-Block und 3L-Achsen in die Enden. Schiebe sie von hinten in Loch 2 und 4. Setze innen links den roten Verbinder auf die Achse, schwarzer Stift unten.
""")


def clip(s):
    """Red block with an upright pin and two 3L axles on the outside of the grip."""
    way(x=80*s)
    put(32184, RED, 60*s, 60, 20, 'xz')
    for z in (40, 0):
        put(4519, GREY, 40*s, 60, z)
    way(x=80*s, y=-50)
    pin(60*s, 50, 20, 'yx')


clip(1)
way(x=-70)
put(32034, RED, 0, 60, 40, 'yz')
way(x=-70, y=50)
pin(0, 70, 40, 'yx')
stage(119, 119, LEFT, """
Push two grey ball pins from below into the cross holes beside the middle of a black gear with 36 teeth. Press the gear from below onto the two black pins.
Skyv to grå kulepinner nedenfra inn i krysshullene ved siden av midten på et svart tannhjul med 36 tenner. Trykk tannhjulet nedenfra på de to svarte pinnene.
Снизу вставьте два серых шаровых штифта в крестовые отверстия рядом с серединой чёрной шестерни на 36 зубьев. Снизу наденьте шестерню на два чёрных штифта.
Schiebe von unten zwei graue Kugelstifte in die Kreuzlöcher neben der Mitte eines schwarzen Zahnrads mit 36 Zähnen. Drücke das Zahnrad von unten auf die zwei schwarzen Stifte.
""")
way(y=60)
put(32498, BLACK, 0, 80, 20, 'zx')
way(y=110)
for s in SIDES:
    put(2736, GREY, 20*s, 90, 20, 'YX')
stage(120, 120, LEFT, """
Press a second 5L beam onto the long blue pin, the grey pin and the axle on the near side. Put a black pin into its second hole from the right.
Trykk en ny 5L-bjelke på den lange blå pinnen, den grå pinnen og akselen på siden nærmest deg. Sett en svart pinne i det andre hullet fra høyre.
С ближней стороны наденьте на длинный синий штифт, серый штифт и ось вторую балку 5L. Вставьте чёрный штифт в её второе отверстие справа.
Drücke auf der nahen Seite einen zweiten 5L-Träger auf den langen blauen Stift, den grauen Stift und die Achse. Stecke einen schwarzen Stift in sein zweites Loch von rechts.
""")
way(x=-80)
beam(5, -20, 60, -40, 'yx')
way(x=-150)
pin(-30, 60, -60)
stage(121, 121, LEFT, """
Press the second long bent beam onto the axle ends and the black pin. The lowest axle goes into the end hole of its short arm.
Trykk den andre lange bøyde bjelken på akselendene og den svarte pinnen. Den nederste akselen går inn i endehullet i den korte armen.
Наденьте вторую длинную изогнутую балку на концы осей и чёрный штифт. Самая нижняя ось входит в крайнее отверстие короткого плеча.
Drücke den zweiten langen gebogenen Träger auf die Achsenden und den schwarzen Stift. Die unterste Achse kommt in das Endloch des kurzen Arms.
""")
way(x=-115)
put(32271, BLACK, -40, 60, 60, 'yx')
stage(122, 122, LEFT, """
Build the second red cross block like the one in step {n}, with a black pin on top and two grey 3L axles. Push it into holes 2 and 4 from the left on the near side.
Bygg den andre røde kryssblokken som i trinn {n}, med en svart pinne øverst og to grå 3L-aksler. Skyv den inn i hull 2 og 4 fra venstre på siden nærmest deg.
Соберите второй красный переходник, как на шаге {n}, с чёрным штифтом сверху и двумя серыми осями 3L. С ближней стороны вставьте его в отверстия 2 и 4 слева.
Baue den zweiten roten Kreuzblock wie in Schritt {n}, mit einem schwarzen Stift oben und zwei grauen 3L-Achsen. Schiebe ihn auf der nahen Seite in die Löcher 2 und 4 von links.
""".replace('{n}', str(len(STEPS)-3)))
clip(-1)
begin(beacon)
stage(123, 123, BOTTOM, """
Turn the controller over, so that you see its underside. Press the two upright black pins of the grip into the middle holes of the grey T blocks. The free end of the red connector points to the front.
Snu kontrolleren så du ser undersiden. Trykk de to loddrette svarte pinnene på grepet inn i midthullene på de grå T-blokkene. Den ledige enden av den røde koblingen peker fremover.
Переверните пульт, чтобы видеть его снизу. Вставьте два вертикальных чёрных штифта рукоятки в средние отверстия серых Т-образных блоков. Свободный конец красного соединителя направлен вперёд.
Drehe die Steuerung um, sodass du ihre Unterseite siehst. Drücke die zwei aufrechten schwarzen Stifte des Griffs in die mittleren Löcher der grauen T-Blöcke. Das freie Ende des roten Verbinders zeigt nach vorn.
""")
dock(y=110, start=grip)
stage(124, 124, BOTTOM, """
Push a grey 7L axle into the free end of the red connector. Slide a yellow half bush on, up to the connector.
Skyv en grå 7L-aksel inn i den ledige enden av den røde koblingen. Skyv på en gul halvbøssing, inntil koblingen.
Вставьте в свободный конец красного соединителя серую ось 7L. Наденьте жёлтую полувтулку вплотную к соединителю.
Schiebe eine graue 7L-Achse in das freie Ende des roten Verbinders. Schiebe eine gelbe Halbbuchse auf, bis an den Verbinder.
""")
way(z=-60)
put(44294, GREY, 0, 60, -160, 'zx')
way(z=-200)
put('32123b', YELLOW, 0, 60, -115)
stage(125, 125, BOTTOM, """
Slide a black wheel rim onto the axle, up to the half bush.
Skyv en svart felg på akselen, inntil halvbøssingen.
Наденьте на ось чёрный колёсный диск вплотную к полувтулке.
Schiebe eine schwarze Felge auf die Achse, bis an die Halbbuchse.
""")
way(z=-190)
put(56145, BLACK, 0, 60, -120, 'xy')
stage(126, 126, BOTTOM, """
Slide a grey pulley wheel and the black gear with 20 teeth onto the axle, up to the rim.
Skyv et grått hjul og det svarte tannhjulet med 20 tenner på akselen, inntil felgen.
Наденьте на ось серый шкив и чёрную шестерню на 20 зубьев вплотную к диску.
Schiebe ein graues Rad und das schwarze Zahnrad mit 20 Zähnen auf die Achse, bis an die Felge.
""")
way(z=-125)
put('4185a', GREY, 0, 60, -145)
way(z=-170)
put(32269, BLACK, 0, 60, -160)
stage(127, 127, BOTTOM, """
Slide the larger tan bevel gear, the black gear with 12 teeth and the small tan bevel gear onto the axle, up to the black gear. The end of the axle stays free.
Skyv det største beige koniske tannhjulet, det svarte tannhjulet med 12 tenner og det lille beige koniske tannhjulet på akselen, inntil det svarte tannhjulet. Enden av akselen forblir fri.
Наденьте на ось бежевую коническую шестерню побольше, чёрную шестерню на 12 зубьев и маленькую бежевую коническую шестерню вплотную к чёрной шестерне. Конец оси остаётся свободным.
Schiebe das größere beige Kegelrad, das schwarze Zahnrad mit 12 Zähnen und das kleine beige Kegelrad auf die Achse, bis an das schwarze Zahnrad. Das Ende der Achse bleibt frei.
""")
way(z=-80)
put('32198a', TAN, 0, 60, -173, 'xy')
way(z=-100)
put(32270, BLACK, 0, 60, -190)
way(z=-120)
put(6589, TAN, 0, 60, -203, 'Xy')
stage(128, 128, [-.89, -.39, .23], """
Turn the controller upright and compare it with the picture. The buttons stay free between the two panels.
Snu kontrolleren riktig vei, og sammenlign den med bildet. Knappene er frie mellom de to panelene.
Переверните пульт обратно и сравните его с рисунком. Кнопки между двумя панелями остаются свободными.
Drehe die Steuerung wieder um und vergleiche sie mit dem Bild. Die Tasten bleiben zwischen den beiden Verkleidungen frei.
""")
move(since(beacon))

MARKS = True

# Complementary views of the receiving holes and exposed pin ends.
from assembly import again, section
CLOSE, SECTIONS = {}, {}
again(globals(), 1, [0.53, -0.37, 0.76], close=65)
again(globals(), 2, [0.56, 0.62, 0.56], close=65)
again(globals(), 3, [0.53, -0.37, 0.76], close=65)
again(globals(), 5, [-0.35, -0.57, 0.74], close=65)
again(globals(), 6, [0.53, -0.37, 0.76], close=65)
again(globals(), 8, [0.7, -0.17, 0.7], close=65)
again(globals(), 15, [0.47, -0.57, -0.67], close=65)
again(globals(), 16, [0.58, -0.57, -0.58], close=65)
again(globals(), 17, [0.08, 0.37, -0.92], close=65)
again(globals(), 22, [0.33, 0.82, 0.47], close=65)
again(globals(), 23, [0.08, 0.37, -0.92], close=65)
again(globals(), 25, [0.33, 0.82, -0.47], close=65)
again(globals(), 26, [0.55, 0.82, -0.15], close=65)
again(globals(), 29, [0.74, -0.57, -0.35], close=65)
again(globals(), 30, [0.82, -0.57, -0.07], close=65)
again(globals(), 31, [0.9, -0.37, -0.24], close=65)
again(globals(), 32, [0.76, -0.37, -0.53], close=65)
again(globals(), 33, [-0.39, -0.37, 0.84], close=65)
again(globals(), 34, [-0.39, -0.37, 0.84], close=65)
again(globals(), 35, [-0.17, -0.74, 0.65], close=65)
again(globals(), 36, [-0.39, -0.37, 0.84], close=65)
again(globals(), 38, [-0.39, -0.37, 0.84], close=65)
again(globals(), 39, [-0.24, 0.37, 0.9], close=65)
again(globals(), 42, [0.35, -0.57, 0.74], close=65)
again(globals(), 43, [-0.39, -0.37, 0.84], close=65)
again(globals(), 44, [-0.35, -0.57, -0.74], close=65)
again(globals(), 50, [0.7, -0.17, -0.7], close=65)
again(globals(), 52, [0.56, -0.17, -0.81], close=65)
again(globals(), 57, [-0.35, -0.57, -0.74], close=65)
again(globals(), 58, [-0.35, -0.57, -0.74], close=65)
again(globals(), 59, [0.39, -0.37, 0.84], close=65)
again(globals(), 60, [0.39, -0.37, 0.84], close=65)
again(globals(), 61, [0.17, -0.74, 0.65], close=65)
again(globals(), 62, [0.39, -0.37, 0.84], close=65)
again(globals(), 64, [0.39, -0.37, 0.84], close=65)
again(globals(), 65, [0.24, 0.37, 0.9], close=65)
again(globals(), 68, [-0.35, -0.57, 0.74], close=65)
again(globals(), 69, [0.39, -0.37, 0.84], close=65)
again(globals(), 70, [0.35, -0.57, -0.74], close=65)
again(globals(), 76, [-0.7, -0.17, -0.7], close=65)
again(globals(), 78, [-0.53, -0.37, -0.76], close=65)
again(globals(), 83, [0.35, -0.57, -0.74], close=65)
again(globals(), 84, [0.35, -0.57, -0.74], close=65)
again(globals(), 93, [0.9, -0.37, 0.24], close=65)
again(globals(), 95, [0.65, 0.62, -0.45], close=65)
again(globals(), 96, [0.82, -0.57, -0.07], close=65)
again(globals(), 97, [-0.33, 0.62, -0.71], close=65)
again(globals(), 98, [-0.33, 0.62, -0.71], close=65)
again(globals(), 99, [0.33, 0.62, -0.71], close=65)
again(globals(), 104, [0.33, 0.82, 0.47], close=65)
again(globals(), 107, [0.56, -0.17, -0.81], close=65)
again(globals(), 108, [-0.76, 0.37, -0.53], close=65)
again(globals(), 110, [0.53, 0.37, -0.76], close=65)
again(globals(), 110, [0.74, -0.57, -0.35], close=65)
again(globals(), 111, [0.76, 0.37, -0.53], close=65)
again(globals(), 113, [0.74, -0.57, -0.35], close=65)
again(globals(), 115, [-0.38, -0.74, -0.55], close=65)
again(globals(), 121, [0.09, -0.17, 0.98], close=65)
again(globals(), 123, [0.12, -0.88, -0.45], close=65)
again(globals(), 126, [0.35, -0.57, 0.74], close=65)
again(globals(), 128, [-0.76, -0.37, 0.53], close=65)
again(globals(), 129, [-0.58, -0.57, 0.58], close=65)
again(globals(), 131, [-0.38, -0.74, 0.55], close=65)
again(globals(), 134, [0.38, -0.74, 0.55], close=65)
again(globals(), 139, [-0.74, -0.57, -0.35], close=65)
again(globals(), 146, [0.35, -0.57, 0.74], close=65)
again(globals(), 147, [-0.76, -0.37, 0.53], close=65)
again(globals(), 151, [-0.89, -0.17, -0.42], close=65)
section(SECTIONS, 15, 57, 53, 60, 62, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 27, 58, 53, 88, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 28, 58, 53, 88, 90, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 18, 69, 64, 67, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 24, 69, 64, 67, 83, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 20, 72, 71, 75, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 21, 72, 71, 75, 79, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 25, 87, 84, 86, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 29, 89, 53, 88, 90, 91, 92, 94, 97, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 30, 95, 94, 99, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 43, 129, 128, 130, 131, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 46, 129, 128, 130, 131, 134, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 47, 129, 128, 130, 131, 134, 141, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 51, 148, 142, 150, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 57, 148, 142, 150, 162, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 52, 149, 142, 153, 154, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 69, 194, 193, 195, 196, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 72, 194, 193, 195, 196, 199, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 73, 194, 193, 195, 196, 199, 206, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 77, 213, 207, 215, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 83, 213, 207, 215, 227, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 78, 214, 207, 218, 219, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 94, 238, 237, 253, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 97, 238, 237, 253, 261, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 92, 251, 249, 250, eye=[0, 0.626, -0.3289], width=64)
section(SECTIONS, 95, 259, 257, 258, eye=[0, -0.626, 0.3289], width=64)
section(SECTIONS, 101, 281, 242, 277, 280, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 103, 283, 282, 289, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 122, 283, 282, 289, 338, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 107, 296, 282, 294, 295, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 105, 296, 294, 295, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 108, 302, 301, 303, eye=[0, 0.626, -0.3289], width=64)
section(SECTIONS, 110, 306, 243, 305, 309, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 109, 306, 305, 309, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 111, 311, 310, 312, eye=[0, -0.626, 0.3289], width=64)
section(SECTIONS, 113, 315, 245, 314, 318, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 112, 315, 314, 318, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 127, 356, 353, 354, 355, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 128, 356, 353, 354, 355, 361, 362, 363, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 130, 370, 369, 371, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 131, 370, 369, 371, 372, 375, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 139, 370, 369, 371, 372, 375, 393, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 133, 379, 378, 380, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 134, 379, 378, 380, 381, 384, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 143, 402, 396, 399, 401, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 149, 402, 396, 399, 401, 423, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 145, 409, 396, 408, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 148, 410, 396, 398, 408, 421, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 146, 413, 396, 412, 416, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 150, 425, 416, 423, 424, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 152, 428, 404, 429, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 153, 428, 404, 429, 430, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 154, 428, 404, 429, 430, 431, 432, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 155, 428, 404, 429, 430, 431, 432, 433, 434, 435, eye=[-1.0, 0, 0], width=64)

# Build the collars before sliding them over the two axles.
DETAILS[20] = [([.68, -.68, -.42], [], 73, 76)]
PULL['20a'] = [([75], (-60, 0, 0)), ([76], (60, 0, 0))]
DETAILS[21] = [([.75, -.46, -.58], [], 76, 80)]
PULL['21a'] = [([77], (80, 0, 0)), ([79], (-60, 0, 0)), ([80], (135, 0, 0))]
DETAILS[89] = [([.67, -.44, -.62], [], 240, 243)]
PULL['89a'] = [([243], (-75, 0, 0)), ([242], (75, 0, 0))]

DETAILS[117] = [([-.61, -.74, .28], list(range(324, 335)), 335, 336)]
PULL['117a'] = [([336], (0, -70.8184, 37.21224))]

# The EV3 keeps all eight seats. Take it off to clear the middle foot.
apart = 0
begin(1)
use(ROBOT)
EXTRA = [(157, ['Change the batteries', 'Bytt batterier', 'Замена батареек', 'Batterien wechseln'])]
OFF = set(range(157, 162))
ASIDE = range(126, 157)
GONE = [(160, 161, [*range(1, 236), *range(237, 436)])]
LID = {'161': (236, 90)}
stage(104, 104, [.42, -.12, -.95], """
Switch off the EV3. Press each latch and unplug cables 1, 3 and 4 at the bottom of the EV3.
Slå av EV3. Trykk på låsetappene og trekk ut kablene 1, 3 og 4 nederst på EV3.
Выключите EV3. Нажмите на защёлки и выньте штекеры из портов 1, 3 и 4 внизу блока.
Schalte den EV3 aus. Drücke die Laschen und ziehe die Stecker unten aus den Anschlüssen 1, 3 und 4.
""")
CLOSE['157'] = 85
stage(104, 104, [-.55, -.75, -.45], """
The close-up hides the head. Release the latches on A, B and C. Pull the motor plugs out of the EV3 and lay them to the sides.
Nærbildet skjuler hodet. Trykk på låsetappene på A, B og C. Trekk motorpluggene ut av EV3 og legg dem til siden.
На крупном плане голова скрыта. Нажмите на защёлки штекеров A, B и C. Выньте их из блока EV3 и отведите в стороны.
Die Nahansicht blendet den Kopf aus. Drücke die Laschen an A, B und C. Ziehe die Motorstecker aus dem EV3 und lege sie zur Seite.
""")
CLOSE['158'] = 85
stage(104, 104, [.92, -.35, -.38], """
Lay the robot on its back. Hold the frame and lift the EV3 straight off all eight pins. Leave the pins in the frame.
Legg roboten på ryggen. Hold rammen og løft EV3 rett av alle åtte pinnene. La pinnene sitte i rammen.
Положите робота на спину. Придерживайте раму и снимите EV3 со всех восьми штифтов. Оставьте штифты в раме.
Lege den Roboter auf den Rücken. Halte den Rahmen fest und hebe den EV3 gerade von allen acht Stiften ab. Lass die Stifte im Rahmen.
""")
use(SPINE)
carry([236], y=165)
for x, z in ((-40, -60), (40, -60), (-60, 180), (60, 180)):
    arrow((x, 52, z), (x, 195, z))
use(ROBOT)
stage(104, 104, [.42, .94, .3], """
With the rechargeable pack, plug the charger in below ports 1 to 4. Unplug it after charging and put the EV3 back as in steps 86, 87 and 124.
Har du oppladbart batteri, kobler du laderen til under port 1 til 4. Trekk den ut etter lading og sett EV3 på igjen som i trinn 86, 87 og 124.
Если стоит аккумулятор, подключите зарядку под портами 1–4. После зарядки отключите её и установите EV3 по шагам 86, 87 и 124.
Beim Akku steckst du den Ladestecker unter den Anschlüssen 1 bis 4 ein. Ziehe ihn danach ab und setze den EV3 wieder ein wie in den Schritten 86, 87 und 124.
""")
move([236])
use(SPINE)
arrow((0, 40, 258), (0, 40, 171))
use(ROBOT)
stage(104, 104, [-.7, .4, .32], """
For AA cells, open the lid and replace all six. Snap the lid shut. Refit the EV3 and cables as in steps 86, 87 and 124.
Bruker du AA-batterier, åpner du lokket og bytter alle seks. Lukk lokket. Sett EV3 og kablene på igjen som i trinn 86, 87 og 124.
Если у вас батарейки AA, откройте крышку и замените все шесть. Закройте крышку. Верните EV3 и кабели на место по шагам 86, 87 и 124.
Für AA-Batterien öffnest du den Deckel und tauschst alle sechs aus. Schließe den Deckel. Setze den EV3 und die Kabel wie in den Schritten 86, 87 und 124 ein.
""")
move([236])

# Plug order and cable routes, from the device to the brick.
for step in (13, 48, 74, 87, 118, 119, 124):
    for key in list(ARROWS):
        if key.rstrip('abcd') == str(step):
            del ARROWS[key]

LEADS = {
    "A": dict(device=18, brick=236, cm=25, ways=[
        (13, {'ends': 'device', 'points': [[0.0, -100.01, 231.04], [0.0, -86.34, 223.85], [-1.54, -67.08, 232.58], [3.76, -83.63, 264.08], [-39.21, -123.12, 275.92], [-86.87, -187.55, 234.69], [-122.33, -217.39, 172.22], [-98.41, -270.27, 164.24], [-100.24, -335.18, 224.91], [-83.77, -348.78, 235.85]], 'fold': True, 'level': [-0.7191, -0.6219, 0.31]}),
        (87, {'ends': 'device brick', 'points': [[0.0, -100.01, 231.04], [0.0, -86.34, 223.85], [-1.54, -67.08, 232.58], [3.76, -83.63, 264.08], [-39.21, -123.12, 275.92], [-86.87, -187.55, 234.69], [-122.33, -217.39, 172.22], [-98.41, -270.27, 164.24], [-106.79, -325.49, 212.88], [-71.24, -356.51, 230.49], [-57.0, -359.15, 204.54], [-57.0, -344.04, 196.59]], 'fold': True}),
        (158, {'ends': 'device', 'points': [[0.0, -100.01, 231.04], [0.0, -86.34, 223.85], [-1.54, -67.08, 232.58], [3.76, -83.63, 264.08], [-39.21, -123.12, 275.92], [-86.87, -187.55, 234.69], [-122.33, -217.39, 172.22], [-98.41, -270.27, 164.24], [-100.24, -335.18, 224.91], [-83.77, -348.78, 235.85]], 'fold': True, 'level': [-0.7191, -0.6219, 0.31]}),
    ]),
    "B": dict(device=103, brick=236, cm=25, ways=[
        (48, {'fold': True, 'ends': 'device', 'points': [[-140.0, -216.84, 227.13], [-140.0, -218.64, 226.27], [-185.18, -209.35, 178.06], [-186.53, -163.25, 125.67], [-164.15, -260.03, 60.9], [-133.77, -320.83, 58.51], [-61.26, -372.73, 130.18], [-50.01, -376.28, 151.08]], 'flat': {'2': [0.7761, 0.63, 0.0291]}, 'level': [0.6536, 0.7212, -0.2294]}),
        (87, {'fold': True, 'ends': 'device brick', 'points': [[-140.0, -216.84, 227.13], [-140.0, -218.64, 226.27], [-185.18, -209.35, 178.06], [-186.53, -163.25, 125.67], [-164.15, -260.03, 60.9], [-133.77, -320.83, 58.51], [-72.9, -365.32, 113.52], [-44.25, -373.19, 165.14], [-29.0, -345.81, 197.52], [-29.0, -344.04, 196.59]], 'flat': {'2': [0.7761, 0.63, 0.0291]}}),
        (158, {'fold': True, 'ends': 'device', 'points': [[-140.0, -216.84, 227.13], [-140.0, -218.64, 226.27], [-185.18, -209.35, 178.06], [-186.53, -163.25, 125.67], [-164.15, -260.03, 60.9], [-133.77, -320.83, 58.51], [-61.26, -372.73, 130.18], [-50.01, -376.28, 151.08]], 'flat': {'2': [0.7761, 0.63, 0.0291]}, 'level': [0.6536, 0.7212, -0.2294]}),
    ]),
    "C": dict(device=168, brick=236, cm=25, ways=[
        (74, {'fold': True, 'ends': 'device', 'points': [[140.0, -216.84, 227.13], [140.0, -218.64, 226.27], [183.16, -213.14, 177.34], [185.66, -188.46, 121.74], [172.69, -260.22, 59.11], [131.03, -319.84, 55.13], [22.2, -381.25, 131.75], [6.05, -380.05, 149.46]], 'flat': {'2': [0.7677, -0.6404, 0.0213]}, 'level': [-0.3016, 0.8924, -0.3357]}),
        (87, {'fold': True, 'ends': 'device brick', 'points': [[140.0, -216.84, 227.13], [140.0, -218.64, 226.27], [183.16, -213.14, 177.34], [185.66, -188.46, 121.74], [172.69, -260.22, 59.11], [131.03, -319.84, 55.13], [62.38, -370.5, 104.27], [-0.6, -371.81, 171.44], [-1.0, -345.81, 197.52], [-1.0, -344.04, 196.59]], 'flat': {'2': [0.7677, -0.6404, 0.0213]}}),
        (158, {'fold': True, 'ends': 'device', 'points': [[140.0, -216.84, 227.13], [140.0, -218.64, 226.27], [183.16, -213.14, 177.34], [185.66, -188.46, 121.74], [172.69, -260.22, 59.11], [131.03, -319.84, 55.13], [22.2, -381.25, 131.75], [6.05, -380.05, 149.46]], 'flat': {'2': [0.7677, -0.6404, 0.0213]}, 'level': [-0.3016, 0.8924, -0.3357]}),
    ]),
    "1": dict(device=249, brick=236, cm=35, ways=[
        (118, {'fold': True, 'ends': 'device', 'points': [[-44.24, -408.16, 336.84], [-29.09, -401.11, 350.26], [-23.29, -377.83, 374.95], [-58.25, -347.74, 374.32], [-92.96, -279.1, 423.3], [-123.41, -183.03, 438.46], [-92.37, -106.37, 350.51], [-54.13, -36.05, 254.2], [-57.0, -31.17, 80.72], [-57.11, -40.76, 58.72]], 'flat': {}, 'level': [-0.0383, 0.9161, -0.3991]}),
        (124, {'fold': True, 'ends': 'device brick', 'points': [[-44.24, -408.16, 336.84], [-29.09, -401.11, 350.26], [-23.29, -377.83, 374.95], [-58.25, -347.74, 374.32], [-92.96, -279.1, 423.3], [-123.41, -183.03, 438.46], [-92.37, -106.37, 350.51], [-54.13, -36.05, 254.2], [-56, -21, 129.41], [-57, -63, 49], [-57, -89.09, 62.63]], 'flat': {'8': [0.9975, 0.056, -0.0431]}}),
        (157, {'fold': True, 'ends': 'device', 'points': [[-44.24, -408.16, 336.84], [-29.09, -401.11, 350.26], [-23.29, -377.83, 374.95], [-58.25, -347.74, 374.32], [-92.96, -279.1, 423.3], [-123.41, -183.03, 438.46], [-92.37, -106.37, 350.51], [-54.13, -36.05, 254.2], [-57.0, -31.17, 80.72], [-57.11, -40.76, 58.72]], 'flat': {}, 'level': [-0.0383, 0.9161, -0.3991]}),
    ]),
    "3": dict(device=257, brick=236, cm=35, ways=[
        (118, {'ends': 'device', 'points': [[44.24, -408.16, 336.84], [29.09, -401.11, 350.26], [23.29, -377.83, 374.95], [58.25, -347.74, 374.32], [92.96, -279.1, 423.3], [123.41, -183.03, 438.46], [92.37, -106.37, 350.51], [54.13, -36.05, 254.2], [39.36, -29.48, 96.12], [31.95, -39.85, 75.78]], 'fold': True, 'level': [0.5375, 0.6557, -0.5302]}),
        (124, {'ends': 'device brick', 'points': [[44.24, -408.16, 336.84], [29.09, -401.11, 350.26], [23.29, -377.83, 374.95], [58.25, -347.74, 374.32], [92.96, -279.1, 423.3], [123.41, -183.03, 438.46], [92.37, -106.37, 350.51], [54.13, -36.05, 254.2], [48.43, -18.94, 129.41], [19.0, -79.26, 57.47], [19.0, -89.09, 62.63]], 'fold': True}),
        (157, {'ends': 'device', 'points': [[44.24, -408.16, 336.84], [29.09, -401.11, 350.26], [23.29, -377.83, 374.95], [58.25, -347.74, 374.32], [92.96, -279.1, 423.3], [123.41, -183.03, 438.46], [92.37, -106.37, 350.51], [54.13, -36.05, 254.2], [39.36, -29.48, 96.12], [31.95, -39.85, 75.78]], 'fold': True, 'level': [0.5375, 0.6557, -0.5302]}),
    ]),
    "4": dict(device=237, brick=236, cm=50, ways=[
        (119, {'ends': 'device', 'points': [[0.0, -416.69, 320.62], [0.0, -412.93, 327.76], [-14.22, -404.65, 357.36], [-16.26, -403.47, 373.53], [-10.3, -405.75, 386.77], [-3.33, -364.28, 462.03], [-51.51, -291.16, 567.22], [33.03, -143.55, 571.72], [70.29, -113.37, 403.88], [69.96, -119.5, 291.26], [36.08, -95.18, 241.8], [8.49, -66.26, 194.49], [50.5, -36.64, 169.73], [76.09, -60.45, 140.61], [61.51, -37.66, 88.14], [57.22, -38.37, 64.54]], 'fold': True, 'level': [-0.0078, 0.9996, -0.0287]}),
        (124, {'ends': 'device brick', 'points': [[0.0, -416.69, 320.62], [0.0, -412.93, 327.76], [-14.22, -404.65, 357.36], [-16.26, -403.47, 373.53], [-10.3, -405.75, 386.77], [-3.33, -364.28, 462.03], [-51.51, -291.16, 567.22], [33.03, -143.55, 571.72], [70.29, -113.37, 403.88], [69.96, -119.5, 291.26], [36.08, -95.18, 241.8], [8.49, -66.26, 194.49], [50.5, -36.64, 169.73], [76.09, -60.45, 140.61], [60.22, -37.96, 80.88], [57.0, -57.19, 45.87], [57.0, -89.09, 62.63]], 'fold': True}),
        (157, {'ends': 'device', 'points': [[0.0, -416.69, 320.62], [0.0, -412.93, 327.76], [-14.22, -404.65, 357.36], [-16.26, -403.47, 373.53], [-10.3, -405.75, 386.77], [-3.33, -364.28, 462.03], [-51.51, -291.16, 567.22], [33.03, -143.55, 571.72], [70.29, -113.37, 403.88], [69.96, -119.5, 291.26], [36.08, -95.18, 241.8], [8.49, -66.26, 194.49], [50.5, -36.64, 169.73], [76.09, -60.45, 140.61], [61.51, -37.66, 88.14], [57.22, -38.37, 64.54]], 'fold': True, 'level': [-0.0078, 0.9996, -0.0287]}),
    ]),
}

# See both bearing holes and the two grey pins past the free cable ends.
again(globals(), 58, [.53, -.37, -.76], close=72)
again(globals(), 123, [.66, -.37, -.66], close=72)

STEPS[86] = (*STEPS[86][:4], [-.22, -.79, -.6, *STEPS[86][4][3:]])

# Isolate the socket between the supports and the three plugs under the head.
DETAILS[13] = [([-.55, .73, .34], [17], 18, 18)]
CLOSE['13a'] = 65
DETAILS[158] = [([-.22, -.79, -.6], list(range(236)), 236, 236)]
CLOSE['158a'] = 74
# Draw the stop clear of the gear teeth so the insertion arrow is visible.
again(globals(), 106, [-.5, -.57, .67], close=90)
PULL['106a'] = [([300], tuple(1.65 * x for x in PULL['106'][0][1]))]
