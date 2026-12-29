"""BOBB3E from LEGO's 72-page instructions, one step per page. Coordinates in LDraw units."""
from math import atan2, degrees
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import *

STEPS = []
DETAILS = {}  # Second pictures of a step.
FOCUS = {}    # Units built on the table are drawn alone.
PULL = {}     # Parts drawn back along their way in.
ARROWS = {}   # Ways and turns that no straight pull shows.
ZOOM = {}     # Crops around the new parts, or around their joints alone.
CLOSE = {}
SECTIONS = {}  # How far an axle goes in.
# From the side where the pin goes in.
TURNS = {29: [0.74, -0.5, 0.6], 35: [-0.74, -0.5, 0.6], 46: [-1, 0.04, 1.22, 0, 0.8, -0.6]}
PARKED = {}   # Pins away from their seat in the picture of one step.
MARKS = True  # A green ring or cross on every hole that takes a part.
CABLES = {}
SITE = dict(title='BOBB3E', designer='Kenneth R. Madsen', cables={'25 cm': 4}, ports={
    'A': ['medium motor, lift', 'mellomstor motor, løft', 'средний мотор, подъём', 'mittlerer Motor, Hub'],
    'B': ['left drive motor seen from the screen', 'venstre drivmotor sett fra skjermen', 'левый приводной мотор, если смотреть со стороны экрана', 'linker Antriebsmotor vom Display aus gesehen'],
    'C': ['right drive motor seen from the screen', 'høyre drivmotor sett fra skjermen', 'правый приводной мотор, если смотреть со стороны экрана', 'rechter Antriebsmotor vom Display aus gesehen'],
    '4': ['infrared sensor', 'infrarød sensor', 'инфракрасный датчик', 'Infrarotsensor']})
SHA256 = "8342770709d5a5b17e7bee04adc6821bbfecb1b65b2b8de510fe888ca45131ff"
EYE = [-1.05, -0.62, 1.18]
rows = []
sides = (-1, 1)
beam = {2: 60483, 3: 32523, 5: 32316, 7: 32524, 9: 40490, 11: 32525, 13: 41239, 15: 32278}
tan = 19


def stage(page, eye, en, nb, ru, de, alone=0, last=0):
    """Close a step. alone is the first step of the unit that lies on the table."""
    STEPS.append((page, last or page, [en, nb, ru, de], rows.copy(), eye))
    if alone:
        FOCUS[len(STEPS)] = alone
    rows.clear()


def count():
    """Parts placed so far."""
    return sum(len(step[3]) for step in STEPS) + len(rows)


def away(way, first, last=0, picture=''):
    """Draw #first+1 to #last of the open step off their seats. Several ways of a part add up."""
    PULL.setdefault(f'{len(STEPS)+1:02}{picture}', []).append((range(first+1, (last or count())+1), way))


def crop(margin):
    """Enlarge the main picture of the open step."""
    ZOOM[f'{len(STEPS)+1:02}'] = margin


def arrow(*points, picture=''):
    ARROWS.setdefault(f'{len(STEPS)+1:02}{picture}', []).append(points)


def look(eye, start=None):
    # stage() closes a step after its parts. The rows so far belong to the open one.
    detail(DETAILS, [*STEPS, (0, 0, (), rows)], eye, start)


def again(eye, start=0, source='', zoom=0, close=0):
    """Show the open step once more from another side. start leaves out the parts before a unit on the table.

    source is the letter of the picture whose pulled parts and arrows it repeats.
    """
    n, end = len(STEPS)+1, count()
    base, views = end-len(rows), DETAILS.setdefault(n, [])
    letter = 'abc'[len(views)]
    for table in (PULL, ARROWS):
        if known := table.get(f'{n:02}{source}'):
            table[f'{n:02}{letter}'] = list(known)
    if zoom:
        ZOOM[f'{n:02}{letter}'] = zoom
    if close:
        CLOSE[f'{n:02}{letter}'] = close
    views.append((eye, range(start, base), base, end))


def section(axis, *show, eye=(0, -1, 0), **options):
    """Cut the parts #show open along axle #axis in the last picture of the step. The first of them lies behind."""
    SECTIONS.setdefault(len(STEPS)+1, []).append(dict(axis=axis, show=show, eye=list(eye), **options))


def find(pid, *at):
    """The #n of the part with its centre there."""
    found = [n for n, row in enumerate((row for step in [*STEPS, (0, 0, (), rows)] for row in step[3]), 1)
             if row.split()[-1] == f'{pid}.dat' and max(abs(float(a)-b) for a, b in zip(row.split()[2:5], at)) < .1]
    assert len(found) == 1, (pid, at, found)
    return found[0]


def put(pid, col, x, y, z, code='xyz'):
    part(rows, pid, col, x, y, z, code)


def pin(x, y, z, direction='xyz', pid=2780):
    put(pid, {2780:black, 6558:blue, 43093:blue, 32054:red,
              32556:tan, 3673:grey}[pid], x, y, z, direction)


def bar(length, x, y, z, code='Yxz', color=black):
    put(beam[length], color, x, y, z, code)


def across(side):
    return 'xyz' if side > 0 else 'XyZ'


def hub(side):
    return 'Zyx' if side > 0 else 'zyX'


def lean(code, degrees):
    """Turn an orientation around the Z axis."""
    c, t = cos(radians(degrees)), sin(radians(degrees))
    m = basis(code)
    return (*(c*a - t*b for a, b in zip(m[:3], m[3:6])),
            *(t*a + c*b for a, b in zip(m[:3], m[3:6])), *m[6:])


# The drive hubs lie on the X axis. Positive Z is the fork end.
for s in sides:
    put(95658, white, 60*s, 0, 0)
put(64179, grey, 0, 0, -160, 'zyX')
for s in sides:
    n = count()
    for z in (-140, -180):
        pin(80*s, 0, z, across(-s), 6558)
    away((110*s, 0, 0), n)
again([1, 0.75, 1, 0, 1, 0])
stage(2, [-1, 0.75, 1, 0, 1, 0],
      "Lay both motors on their backs, sockets to the rear. Put the small grey frame between their feet. Push the long blue pins in from outside, long end first.",
      "Legg begge motorene på ryggen med kontaktene bakover. Sett den lille grå rammen mellom føttene. Skyv de lange blå pinnene inn utenfra, den lange enden først.",
      "Положите оба мотора на спину разъёмами назад. Поставьте малую серую раму между их опорами. Снаружи вставьте длинные синие штифты длинным концом вперёд.",
      "Lege beide Motoren auf den Rücken, die Buchsen nach hinten. Setze den kleinen grauen Rahmen zwischen ihre Füße. Schiebe die langen blauen Stifte von außen mit dem langen Ende voran ein.")
for s in (1, -1):
    n = count()
    put(60484, black, 40*s, -100, -60, 'zxy')
    for z in (-40, -80):
        pin(60*s, -60, z, across(s), 6558)
    if s > 0:  # Before the other beam takes the room between the motors.
        away((-80, 0, 0), n, picture='a')
        look([-1, -0.8, 1], 0)
    else:
        away((53, 0, 0), n, picture='b')
        look([1, -0.8, 1], 0)
for s in sides:
    n = count()
    put(6536, red, 40*s, -120, -220)
    pin(40*s, -100, -210, 'zyX')
    away((0, 0, -80), n)
stage(3, [-0.74, -0.57, -0.35],
      "Turn the model over. Push two long blue pins into each T beam, short end first. Fit the T beams from the middle, one after the other (first two small pictures). Press the red blocks with their black pins on from behind, cross holes at the top.",
      "Snu modellen. Skyv to lange blå pinner inn i hver T-bjelke, den korte enden først. Sett T-bjelkene på fra midten, én om gangen (de to første små bildene). Trykk de røde klossene med de svarte pinnene på bakfra, med krysshullene øverst.",
      "Переверните модель. Вставьте в каждую Т-балку два длинных синих штифта коротким концом вперёд. Поставьте Т-балки со стороны середины, одну за другой (первые два малых рисунка). Сзади прижмите красные блоки с чёрными штифтами, крестовые отверстия сверху.",
      "Drehe das Modell um. Stecke in jeden T-Träger zwei lange blaue Stifte, das kurze Ende voran. Setze die T-Träger nacheinander von der Mitte aus an (die ersten zwei kleinen Bilder). Drücke die roten Blöcke mit ihren schwarzen Stiften von hinten an, die Kreuzlöcher oben.")


def track(s, page, side):
    """One track on the table. LEGO pp. 4 to 9 and 13 to 18."""
    table, outside = len(STEPS)+1, [s, -0.6, 1]
    bar(15, 120*s, 0, -140)
    beams = [count()]
    n = count()
    for z in (-260, -180, -60, -20):
        pin(130*s, 0, z)
    away((70*s, 0, 0), n)
    n = count()
    for z in (-240, -160, -120):
        pin(110*s, 0, z)
    away((-70*s, 0, 0), n)
    n = count()
    for z in (-220, -100):
        pin(120*s, 0, z, across(s), 6558)
    away((-90*s, 0, 0), n)
    n = count()
    put(87083, dark, 90*s, 0, 0, across(s))
    away((110*s, 0, 0), n)
    n = count()
    put(32270, black, 100*s, 0, 0, hub(s))
    away((-60*s, 0, 0), n)
    stage(page, outside,
          f"Build the {side[0]} track on the table. Count the holes from the end with the axle. Black pins go into 2, 4, 10 and 14 outside and into 7, 9 and 13 inside. Push long blue pins into 6 and 12 from inside, long end first.",
          f"Bygg {side[1]} belte på bordet. Tell hullene fra enden med akselen. Svarte pinner skal i 2, 4, 10 og 14 på utsiden og i 7, 9 og 13 på innsiden. Skyv lange blå pinner inn i 6 og 12 fra innsiden, den lange enden først.",
          f"Соберите {side[2]} гусеницу на столе. Считайте отверстия от конца с осью. Чёрные штифты вставьте снаружи в 2, 4, 10 и 14, изнутри в 7, 9 и 13. Длинные синие штифты вставьте изнутри в 6 и 12 длинным концом вперёд.",
          f"Baue die {side[3]} Kette auf dem Tisch. Zähle die Löcher vom Ende mit der Achse aus. Schwarze Stifte kommen außen in 2, 4, 10 und 14 und innen in 7, 9 und 13. Stecke lange blaue Stifte von innen in 6 und 12, das lange Ende voran.",
          table)
    n = count()
    beams.append(n+1)  # The front one. The rear one follows it.
    for z in (-40, -280):
        bar(3, 140*s, 0, z)
    bar(7, 140*s, 0, -160)
    away((80*s, 0, 0), n)
    n = count()
    bar(5, 100*s, 0, -140)
    away((-60*s, 0, 0), n)
    n = count()
    put(32009, black, 100*s, 0, -360, 'YXZ')
    beams = [*beams, count()]
    pin(110*s, 0, -200, across(-s), 43093)
    away((-110*s, 0, 0), n)
    stage(page+1, [0.58*s, -0.57, 0.58],
          "Push the axle end of the blue axle pin into the cross hole at the end of the bent beam. Set this end right behind the 5-hole beam, so that the bend points up at the rear. The rear 3-hole beam sticks out one hole.",
          "Skyv akselenden av den blå akselpinnen inn i krysshullet i enden av den bøyde bjelken. Sett denne enden rett bak 5-hullsbjelken, så knekken peker opp bak. Den bakre 3-hullsbjelken stikker ut ett hull.",
          "Вставьте синий осевой штифт осевым концом в крестовое отверстие на конце изогнутой балки. Поставьте этот конец сразу за балкой на 5 отверстий, чтобы изгиб сзади смотрел вверх. Задняя балка на 3 отверстия выступает на одно отверстие.",
          "Stecke den blauen Achsstift mit dem Achsende in das Kreuzloch am Ende des gebogenen Trägers. Setze dieses Ende direkt hinter den 5er-Träger, sodass der Bogen hinten nach oben zeigt. Der hintere 3er-Träger steht ein Loch über.",
          table)
    n = count()
    put(32269, black, 100*s, 0, -40, tilt(hub(s), 9))
    put(32209, dark, 147*s, 0, -40, tilt(across(s), 9))
    away((-120*s, 0, 0), n)
    n = count()
    put(56145, black, 160*s, 0, -40, tilt(hub(-s), 9))
    away((100*s, 0, 0), n)
    n = count()
    put('32123b', yellow, 185*s, 0, -40, tilt(hub(s), 9))
    away((150*s, 0, 0), n)
    gear, axle, rim, bush = range(n-2, n+2)
    section(axle, rim, beams[0], beams[1], gear, bush, width=110)
    stage(page+2, outside,
          "Push the 20-tooth gear onto the short end of the axle with stop. Slide the axle through hole 3 from the inside, up to its stop. Push the rim on against the 3-hole beam, hub outwards, then the half bush. Half a hole's width of axle sticks out.",
          "Skyv 20-tannshjulet på den korte enden av akselen med stopp. Skyv akselen gjennom hull 3 fra innsiden, helt til stoppen. Skyv felgen inntil 3-hullsbjelken med navet utover, så halvbøssingen. En halv hullbredde av akselen stikker ut.",
          "Наденьте шестерню на 20 зубьев на короткий конец оси с упором. Изнутри проденьте ось через отверстие 3 до упора. Наденьте обод вплотную к балке на 3 отверстия, ступицей наружу, затем полувтулку. Ось выступает на половину ширины отверстия.",
          "Stecke das 20er-Zahnrad auf das kurze Ende der Achse mit Anschlag. Schiebe die Achse von innen bis zum Anschlag durch Loch 3. Schiebe die Felge bis an den 3er-Träger auf, die Nabe nach außen, dann die Halbbuchse. Die Achse steht eine halbe Lochbreite über.",
          table)
    n = count()
    put(48989, grey, 160*s, 0, -180, 'yzx')
    pin(180*s, 0, -180, across(s), 6558)
    put(32138, grey, 160*s, 0, -130, 'xzY')
    away((90*s, 0, 0), n)
    stage(page+3, outside,
          "Push the short end of the long blue pin into the middle of the large grey connector. Count the holes of the 7-hole beam from the front. The small connector goes into 2 and 3, the large one into 4 and 6.",
          "Skyv den korte enden av den lange blå pinnen inn midt i det store grå mellomstykket. Tell hullene i 7-hullsbjelken forfra. Det lille mellomstykket skal i 2 og 3, det store i 4 og 6.",
          "Вставьте длинный синий штифт коротким концом в середину большого серого соединителя. Считайте отверстия балки на 7 отверстий спереди. Малый соединитель вставьте в 2 и 3, большой в 4 и 6.",
          "Stecke den langen blauen Stift mit dem kurzen Ende in die Mitte des großen grauen Verbinders. Zähle die Löcher des 7er-Trägers von vorn. Der kleine Verbinder kommt in 2 und 3, der große in 4 und 6.",
          table)
    n = count()
    put(3706, black, 150*s, 0, -280, tilt('xyz', 9))
    put(56145, black, 160*s, 0, -280, tilt(hub(-s), 9))
    put('32123b', yellow, 185*s, 0, -280, tilt(hub(s), 9))
    away((100*s, 0, 0), n)
    section(n+1, n+2, beams[0], beams[1]+1, beams[2], n+3, width=110)
    n = count()
    bar(7, 180*s, 0, -160)
    for z in (-220, -100):
        pin(190*s, 0, z)
    away((100*s, 0, 0), n)
    stage(page+4, outside,
          f"Press the 7-hole beam with its two black pins onto the connectors. Put the second rim, hub outwards, and a half bush on the 6L axle, so that one hole's width of axle sticks out. Push the axle through the ringed middle hole of the rear 3-hole beam, the last hole of the long beam and the bent beam, until the rim meets the 3-hole beam. The wheel stays loose until step {len(STEPS)+2}.",
          f"Trykk 7-hullsbjelken med de to svarte pinnene på mellomstykkene. Sett den andre felgen med navet utover og en halvbøssing på 6L-akselen, slik at én hullbredde av akselen stikker ut. Skyv akselen gjennom det midterste hullet med ring i den bakre 3-hullsbjelken, det siste hullet i den lange bjelken og den bøyde bjelken, til felgen når 3-hullsbjelken. Hjulet er løst til trinn {len(STEPS)+2}.",
          f"Наденьте балку на 7 отверстий с двумя чёрными штифтами на соединители. Наденьте на ось 6L второй обод ступицей наружу и полувтулку так, чтобы ось выступала на ширину одного отверстия. Проденьте ось через среднее отверстие с кольцом в задней балке на 3 отверстия, последнее отверстие длинной балки и изогнутую балку, пока обод не дойдёт до балки на 3 отверстия. Колесо держится свободно до шага {len(STEPS)+2}.",
          f"Drücke den 7er-Träger mit seinen zwei schwarzen Stiften auf die Verbinder. Stecke die zweite Felge, die Nabe nach außen, und eine Halbbuchse so auf die 6L-Achse, dass die Achse eine Lochbreite übersteht. Schiebe die Achse durch das mittlere Loch mit Ring im hinteren 3er-Träger, das letzte Loch des langen Trägers und den gebogenen Träger, bis die Felge am 3er-Träger liegt. Das Rad bleibt bis Schritt {len(STEPS)+2} lose.",
          table)
    n = count()
    bar(15, 200*s, 0, -160)
    away((90*s, 0, 0), n)
    stage(page+5, outside,
          "The outer 15-hole beam sits one hole further back than the inner one. Press it onto all pins. Both rims must turn freely.",
          "Den ytre 15-hullsbjelken sitter ett hull lenger bak enn den indre. Trykk den helt inn på alle pinnene. Begge felgene skal gå lett.",
          "Наружная балка на 15 отверстий стоит на одно отверстие дальше назад, чем внутренняя. Прижмите её ко всем штифтам до конца. Оба обода должны легко вращаться.",
          "Der äußere 15er-Träger sitzt ein Loch weiter hinten als der innere. Drücke ihn ganz auf alle Stifte. Beide Felgen müssen leicht laufen.",
          table)


def brace(s, page, view, words):
    """Built on the table, then pressed on from below. LEGO pp. 11 and 20."""
    table, first = len(STEPS)+1, count()
    bar(9, 100*s, 20, -180, 'yzx')
    n = count()
    put(48989, grey, 40*s, 20, -200, 'Yxz')
    away((0, 0, -60), n)
    n = count()
    bar(3, 40*s, 20, -220, 'yzx')
    away((0, 0, -120), n)
    n = count()
    for x in (120, 140):
        pin(x*s, 20, -180, 'zyX', 6558)
    away((0, 0, -60), n)
    for z in (-160, -200):
        n = count()
        put(42003, red, 140*s, 20, z, 'Yxz' if s<0 else 'yXz')
        away((0, 0, 60 if z == -160 else -130), n)
        m = count()
        pin(160*s, 10, z, 'yxZ', 43093)
        away((0, -45, 0), m)
        away((0, 0, 60 if z == -160 else -130), m)
    n = count()
    # The end pegs of the 48989 go through the faces of both
    # black beams. Its vertical sockets take the black pins (pp. 11, 20).
    for x in (20, 60):
        pin(x*s, 10, -200, 'yxZ')
    away((0, -50, 0), n)
    away((0, 0, -60), n)
    stage(page, [s*0.55, -1.1, -1], *words[0], table)
    away((0, 90, 0), first)
    again([0.5*s, 0.15, 0.85], zoom=60)  # The pins that go up into the frame and the track.
    stage(page, view, *words[1])


first = count()
track(1, 4, ("right", "høyre", "правую", "rechte"))
away((130, 0, 0), first)
again([-0.35, -0.57, 0.74], close=60)
stage(10, [1, -0.6, 1],
      "Turn the motors around. Push the track onto the two blue motor pins and its axle into the cross hole of the red hub. If the axle does not go in, turn the hub a little.",
      "Snu motorene. Skyv beltet inn på de to blå motorpinnene og akselen inn i krysshullet i det røde navet. Går ikke akselen inn, vrir du litt på navet.",
      "Поверните моторы другой стороной. Наденьте гусеницу на два синих штифта мотора, а её ось вставьте в крестовое отверстие красной ступицы. Если ось не входит, немного поверните ступицу.",
      "Drehe die Motoren um. Schiebe die Kette auf die zwei blauen Motorstifte und ihre Achse in das Kreuzloch der roten Nabe. Geht die Achse nicht hinein, drehe die Nabe ein wenig.")
brace(1, 11, [0.24, 0.62, 0.76], ((
    "Build the brace on the table. Count the holes of the 9-hole beam from the end with the grey connector: the long blue pins go through 6 and 7. All upright pins point up.",
    "Bygg avstiveren på bordet. Tell hullene i 9-hullsbjelken fra enden med det grå mellomstykket: De lange blå pinnene skal gjennom 6 og 7. Alle de loddrette pinnene peker opp.",
    "Соберите связку на столе. Считайте отверстия балки на 9 отверстий от конца с серым соединителем: длинные синие штифты проходят через 6 и 7. Все вертикальные штифты направлены вверх.",
    "Baue die Strebe auf dem Tisch. Zähle die Löcher des 9er-Trägers vom Ende mit dem grauen Verbinder aus: Die langen blauen Stifte gehen durch 6 und 7. Alle senkrechten Stifte zeigen nach oben."), (
    "Look at the model from below. Press the brace on from below. The black pins go into the grey frame, the blue ones into the large grey connector of the track.",
    "Se modellen nedenfra. Trykk avstiveren på nedenfra. De svarte pinnene skal inn i den grå rammen, de blå inn i det store grå mellomstykket i beltet.",
    "Посмотрите на модель снизу. Прижмите связку снизу. Чёрные штифты входят в серую раму, синие в большой серый соединитель гусеницы.",
    "Sieh dir das Modell von unten an. Drücke die Strebe von unten an. Die schwarzen Stifte kommen in den grauen Rahmen, die blauen in den großen grauen Verbinder der Kette.")))

# The ladder, LEGO p. 12.
table, first = len(STEPS)+1, count()
for z in (-260, -300):
    put(32034, red, 0, 0, z, 'zyX')
for s in sides:
    n = count()
    for z in (-260, -300):
        put(4519, grey, 40*s, 0, z)
    away((40*s, 0, 0), n)
    n = count()
    put(32184, red, 40*s, 0, -280, 'xZy')
    away((110*s, 0, 0), n)
    for z in (-260, -300):
        pin(80*s, 0, z, across(s), 32054)
        PARKED[count()] = table, (170*s, 0, 0)
        # pull.py takes the axle in the hollow bush for a second hole.
        arrow((218*s, 0, z), (162*s, 0, z))
        arrow((318*s, 0, z), (282*s, 0, z))
    n = count()
    put(32526, black, 80*s, -80, -300, 'zxy')
    away((250*s, 0, 0), n)
# The same way in for the right half alone, large enough to see its holes.
half = count()-6
DETAILS[table] = [([-0.35, -0.57, -0.74], range(first, first+2), half, count())]
for ways in (PULL, ARROWS):
    ways[f'{table:02}a'] = ways[f'{table:02}'][:]
PULL[f'{table:02}a'] = [([i for i in ids if i > half], way) for ids, way in PULL[f'{table:02}a'] if min(ids) > half]
ARROWS[f'{table:02}a'] = [way for way in ARROWS[f'{table:02}a'] if way[0][0] > 0]
stage(12, [-0.35, -0.57, -0.74],
      "Build the ladder on the table. The hollow bushes of the red pins go over the axle ends. Push everything together without a gap, the long arms of the L beams point up.",
      "Bygg stigen på bordet. De hule hylsene på de røde pinnene skal over akselendene. Skyv alt helt sammen, de lange armene på L-bjelkene peker opp.",
      "Соберите перемычку на столе. Полые втулки красных штифтов надеваются на концы осей. Сдвиньте всё вместе без зазоров, длинные плечи Г-образных балок направлены вверх.",
      "Baue die Leiter auf dem Tisch. Die hohlen Buchsen der roten Stifte kommen auf die Achsenden. Schiebe alles ohne Lücke zusammen, die langen Arme der L-Träger zeigen nach oben.", table)
away((-110, 0, 0), first)
stage(12, [-0.33, -0.88, -0.33],
      "Turn the model upright with its rear towards you. Push the two right pins of the ladder into the right track. The L beams stand at the rear.",
      "Snu modellen riktig vei med baksiden mot deg. Skyv de to høyre pinnene på stigen inn i høyre belte. L-bjelkene står bak.",
      "Поставьте модель прямо, задней стороной к себе. Вставьте два правых штифта перемычки в правую гусеницу. Г-образные балки стоят сзади.",
      "Drehe das Modell richtig herum, die Rückseite zu dir. Schiebe die zwei rechten Stifte der Leiter in die rechte Kette. Die L-Träger stehen hinten.")
first = count()
track(-1, 13, ("left", "venstre", "левую", "linke"))
away((-130, 0, 0), first)
again([0.35, -0.57, 0.74], close=60)
stage(19, [-1, -0.6, 1],
      "Turn the model around. Push the left track onto the two blue motor pins and the two red pins of the ladder. The axle goes into the cross hole of the red hub.",
      "Snu modellen. Skyv venstre belte inn på de to blå motorpinnene og de to røde pinnene på stigen. Akselen skal inn i krysshullet i det røde navet.",
      "Поверните модель. Наденьте левую гусеницу на два синих штифта мотора и два красных штифта перемычки. Ось входит в крестовое отверстие красной ступицы.",
      "Drehe das Modell um. Schiebe die linke Kette auf die zwei blauen Motorstifte und die zwei roten Stifte der Leiter. Die Achse kommt in das Kreuzloch der roten Nabe.")
brace(-1, 20, [-0.24, 0.62, 0.76], ((
    "Build the second brace as a mirror image of the first. The long blue pins go through holes 6 and 7 again, counted from the grey connector.",
    "Bygg den andre avstiveren som speilbilde av den første. De lange blå pinnene skal igjen gjennom hull 6 og 7, regnet fra det grå mellomstykket.",
    "Соберите вторую связку зеркально к первой. Длинные синие штифты снова проходят через отверстия 6 и 7, считая от серого соединителя.",
    "Baue die zweite Strebe spiegelbildlich zur ersten. Die langen blauen Stifte gehen wieder durch Loch 6 und 7, vom grauen Verbinder aus gezählt."), (
    "Look at the model from below. Press the second brace onto the left side in the same way.",
    "Se modellen nedenfra. Trykk den andre avstiveren på venstre side på samme måte.",
    "Посмотрите на модель снизу. Так же прижмите вторую связку с левой стороны.",
    "Sieh dir das Modell von unten an. Drücke die zweite Strebe auf der linken Seite genauso an.")))
for s in sides:
    # Two straight runs and two six-link returns per one-piece belt.
    for flip in (0, 180):
        for i in range(12):
            put('53992k01', 256, s*160, 0, -50-20*i, tilt('zyX', flip))
        for i in range(6):
            put('53992k02', 256, s*160, 0, -280 if flip==0 else -40, tilt('zyX', flip+30*i))
look([-1.9, 1, -1], 0)  # Every belt segment has to show once.
stage(21, [1, -0.7, 1],
      "Turn the model upright. Stretch one belt around both rims on each side, each belt is a single piece. Roll it by hand, its teeth must stay in the middle of the rims.",
      "Snu modellen riktig vei. Strekk ett belte rundt begge felgene på hver side, hvert belte er i ett stykke. Rull det for hånd, tennene skal holde seg midt på felgene.",
      "Поставьте модель прямо. Натяните с каждой стороны одну ленту на оба обода, каждая лента цельная. Прокрутите её рукой, зубцы должны оставаться посередине ободов.",
      "Drehe das Modell richtig herum. Ziehe auf jeder Seite ein Band um beide Felgen, jedes Band ist ein einziges Teil. Rolle es von Hand, die Zähne müssen in der Mitte der Felgen bleiben.")

# PDF pp. 22–24 and 28–30. The outside 5L is the shaft bearing.
# Its five holes, top to bottom, carry the shaft, pin, pivot, pin and no fastener.
lift_y, lift_z = -220, -220
free_y = lift_y + 40


def tower(s, page, side, dock, view):
    """One tower on the table and in place. LEGO pp. 22 to 27 and 28 to 33."""
    table, base, outside = len(STEPS)+1, count(), [s, -0.6, 1]
    put(32140, black, 80*s, -140, lift_z, 'ZxY')
    n = count()
    for y in (lift_y + 20, lift_y + 60):
        pin(80*s, y, lift_z, across(s), 6558)
    away((-80*s, 0, 0), n)
    n = count()
    pin(70*s, -200, -240)
    pin(70*s, -140, lift_z, across(s), 43093)
    away((-60*s, 0, 0), n)
    stage(page, [0.5*s, -0.6, 1],
          f"Build the {side[0]} tower on the table. Hold the small L beam upright, its short arm at the top and to the rear. From inside, push long blue pins into holes 1 and 3, counted from the top, long end first. A black pin goes into the short arm and the blue axle pin into the cross hole.",
          f"Bygg {side[1]} tårn på bordet. Hold den lille L-bjelken på høykant med den korte armen øverst og bakover. Skyv lange blå pinner inn fra innsiden i hull 1 og 3, talt ovenfra, den lange enden først. En svart pinne skal i den korte armen og den blå akselpinnen i krysshullet.",
          f"Соберите {side[2]} стойку на столе. Держите маленькую Г-образную балку вертикально, коротким плечом сверху назад. Изнутри вставьте длинные синие штифты в отверстия 1 и 3, считая сверху, длинным концом вперёд. Чёрный штифт идёт в короткое плечо, а синий осевой в крестовое отверстие.",
          f"Baue den {side[3]} Turm auf dem Tisch. Halte den kleinen L-Träger aufrecht, den kurzen Arm oben nach hinten. Stecke von innen lange blaue Stifte in Loch 1 und 3, von oben gezählt, das lange Ende voran. Ein schwarzer Stift kommt in den kurzen Arm und der blaue Achsstift in das Kreuzloch.", table)
    n = count()
    bar(5, 60*s, -200, -260)
    put(32526, black, 60*s, -120, -300, 'Yxz')
    away((-80*s, 0, 0), n)
    n = count()
    bar(5, 100*s, free_y, lift_z, 'zxy')
    pin(110*s, free_y, lift_z, across(s), 3673)
    away((80*s, 0, 0), n)
    stage(page+1, [0.58*s, -0.57, 0.58],
          "Both inner beams point to the rear. Push the grey pin into the middle hole of the other 5-hole beam. Set this beam upright on the blue pins with holes 2 and 4, the top hole stays free.",
          "Begge de indre bjelkene peker bakover. Skyv den grå pinnen inn i det midterste hullet i den andre 5-hullsbjelken. Sett denne loddrett på de blå pinnene med hull 2 og 4, det øverste hullet skal være åpent.",
          "Обе внутренние балки направлены назад. Вставьте серый штифт в среднее отверстие второй балки на 5 отверстий. Поставьте её вертикально на синие штифты отверстиями 2 и 4, верхнее отверстие остаётся свободным.",
          "Beide inneren Träger zeigen nach hinten. Stecke den grauen Stift in das mittlere Loch des anderen 5er-Trägers. Setze diesen senkrecht mit Loch 2 und 4 auf die blauen Stifte, das oberste Loch bleibt frei.", table)
    n = count()
    bar(9, 80*s, -180, -300, 'zxy')
    for y in (-240, -220, -200, -120):
        pin(70*s, y, -300)
    away((90*s, 0, 0), n)
    stage(page+2, outside,
          "Count the holes of the 9-hole beam from the top and push black pins into 2, 3, 4 and 8 from inside. Press the beam upright onto the rear ends of both inner beams. The two upper pins stay free.",
          "Tell hullene i 9-hullsbjelken ovenfra og skyv svarte pinner inn i 2, 3, 4 og 8 fra innsiden. Trykk bjelken loddrett på de bakre endene av begge de indre bjelkene. De to øverste pinnene skal være ledige.",
          "Считайте отверстия балки на 9 отверстий сверху и изнутри вставьте чёрные штифты в 2, 3, 4 и 8. Прижмите балку вертикально к задним концам обеих внутренних балок. Два верхних штифта остаются свободными.",
          "Zähle die Löcher des 9er-Trägers von oben und stecke von innen schwarze Stifte in 2, 3, 4 und 8. Drücke den Träger senkrecht an die hinteren Enden beider inneren Träger. Die zwei oberen Stifte bleiben frei.", table)
    # The rear 9L ends immediately above the p. 12 L support at x = ±80.
    n = count()
    put(32009, black, 100*s, -220, -300, 'ZxY')
    m = count()
    for y in (-180, -80):
        pin(90*s, y, -300)
    pin(90*s, -60, -300, across(s), 43093)
    away((-50*s, 0, 0), m, picture='a')
    m = count()
    pin(110*s, -140, -300)
    pin(100*s, -100, -300, across(-s), 6558)
    away((80*s, 0, 0), m, picture='a')
    look([-s, -0.5, 1])
    away((100*s, 0, 0), n)
    n = count()
    put(42003, red, 60*s, -240, -300, 'zyX')
    pin(60*s, -260, -310, 'zyX', 43093)
    away((-70*s, 0, 0), n)
    stage(page+3, outside,
          "Count the holes of the bent beam from the bottom (first small picture). From inside, push the blue axle pin into cross hole 1 and black pins into 2 and 7. From outside, push a black pin into 5 and the long blue pin into 3, long end first. Press the beam and the red block with its blue axle pin onto the tower.",
          "Tell hullene i den bøyde bjelken nedenfra (første lille bilde). Fra innsiden skyver du den blå akselpinnen inn i krysshull 1 og svarte pinner i 2 og 7. Fra utsiden skyver du en svart pinne inn i 5 og den lange blå i 3, den lange enden først. Trykk bjelken og den røde klossen med den blå akselpinnen på tårnet.",
          "Считайте отверстия изогнутой балки снизу (первый малый рисунок). Изнутри вставьте синий осевой штифт в крестовое отверстие 1, чёрные штифты в 2 и 7. Снаружи вставьте чёрный штифт в 5, а длинный синий в 3 длинным концом вперёд. Прижмите к стойке балку и красный блок с синим осевым штифтом.",
          "Zähle die Löcher des gebogenen Trägers von unten (erstes kleines Bild). Stecke von innen den blauen Achsstift in Kreuzloch 1 und schwarze Stifte in 2 und 7. Stecke von außen einen schwarzen Stift in 5 und den langen blauen in 3, das lange Ende voran. Drücke den Träger und den roten Block mit dem blauen Achsstift an den Turm.", table)
    away((110*s, 0, 0), base)
    crop(60)
    stage(page+4, view, *dock)
    n = count()
    put(6536, red, 80*s, -120, lift_z)
    pin(80*s, -100, -210, 'zyX')
    away((0, 0, -46), n, picture='a')
    look([0.74*s, -0.57, -0.35], [*range(1, 18)])
    n = count()
    put(6587, 28, 61*s, -120, lift_z, across(s))
    away((130*s, 0, 0), n)
    crop(110)
    stage(page+5, [s, -0.7, -0.75],
          *(turn+text for turn, text in zip(side[5:] or ('',)*4, (
              f"Press the small red block with its black pin onto the {side[0]} motor from behind, beside the first red block (first small picture). Then push the tan axle with stud through both blocks from outside.",
              f"Trykk den lille røde klossen med den svarte pinnen bakfra på {side[1]} motor ved siden av den første røde klossen (første lille bilde). Skyv så den lysebrune akselen med knott utenfra gjennom begge klossene.",
              f"Сзади прижмите маленький красный блок с чёрным штифтом к {side[4]} мотору рядом с первым красным блоком (первый малый рисунок). Затем снаружи проденьте через оба блока бежевую ось с шипом.",
              f"Drücke den kleinen roten Block mit seinem schwarzen Stift von hinten an den {side[3]} Motor, neben den ersten roten Block (erstes kleines Bild). Schiebe dann die beige Achse mit Noppe von außen durch beide Blöcke."))))


tower(1, 22, ("right", "høyre", "правую", "rechten", "правому", "Turn the right rear corner of the model towards you. ", "Snu modellen med høyre bakre hjørne mot deg. ", "Поверните модель к себе правым задним углом. ", "Drehe das Modell mit der rechten hinteren Ecke zu dir. "), (
    "Turn the model around, rear towards you. Push the right tower from outside onto the upright L beam of the ladder. Its two lowest pins go into the two upper holes of the L beam.",
    "Snu modellen med baksiden mot deg. Skyv høyre tårn utenfra inn på den oppreiste L-bjelken i stigen. De to nederste pinnene skal i de to øverste hullene i L-bjelken.",
    "Поверните модель задней стороной к себе. Снаружи наденьте правую стойку на вертикальную Г-образную балку перемычки. Два нижних штифта входят в два верхних отверстия этой балки.",
    "Drehe das Modell mit der Rückseite zu dir. Schiebe den rechten Turm von außen an den aufrechten L-Träger der Leiter. Seine zwei untersten Stifte kommen in die zwei obersten Löcher des L-Trägers."),
    [-0.7, -0.6, -1])
tower(-1, 28, ("left", "venstre", "левую", "linken", "левому"), (
    "Turn the model around, left side towards you. Push the left tower from outside onto the other L beam of the ladder in the same way.",
    "Snu modellen med venstre side mot deg. Skyv venstre tårn utenfra inn på den andre L-bjelken i stigen på samme måte.",
    "Поверните модель левой стороной к себе. Так же снаружи наденьте левую стойку на другую Г-образную балку перемычки.",
    "Drehe das Modell mit der linken Seite zu dir. Schiebe den linken Turm genauso von außen an den anderen L-Träger der Leiter."),
    [-0.66, -0.37, -0.66])

# Cables, EV3 and panels, LEGO pp. 34 to 40.
behind = [-0.7, -0.6, -1]
look([0.35, -0.71, -0.61], 0)
CABLES[len(STEPS)+1] = {'25 cm': 2}
stage(34, [-0.25, -0.6, -1],
      "Turn the rear of the model towards you. Plug a 25 cm cable into each drive motor until it clicks. Lead each one up beside its own tower. Seen from the rear, the left one is for port B and the right one for port C.",
      "Snu baksiden av modellen mot deg. Sett en 25 cm-kabel i hver drivmotor til den klikker. Før hver av dem opp langs sitt eget tårn. Sett bakfra er den venstre til port B og den høyre til port C.",
      "Поверните модель задней стороной к себе. Подключите к каждому приводному мотору кабель 25 см до щелчка. Каждый выведите вверх вдоль своей стойки. Если смотреть сзади, левый предназначен для порта B, правый для порта C.",
      "Drehe die Rückseite des Modells zu dir. Stecke in jeden Antriebsmotor ein 25-cm-Kabel, bis es klickt. Führe jedes an seinem eigenen Turm nach oben. Von hinten gesehen ist das linke für Port B und das rechte für Port C.")
look([-0.6, -0.6, 1], 0)
CABLES[len(STEPS)+1] = {'25 cm': 2}
stage(35, [-0.25, -0.6, -1],
      "Lay a 25 cm cable for port A down behind the motors and forwards between them. Its front end goes into the lift motor in step 65. Lay another one for port 4 up beside the right tower. Its upper end goes into the infrared sensor in step 65.",
      "Legg en 25 cm-kabel til port A ned bak motorene og fremover mellom dem. Den fremre enden skal i løftemotoren i trinn 65. Legg en til for port 4 opp langs høyre tårn. Den øvre enden skal i den infrarøde sensoren i trinn 65.",
      "Кабель 25 см для порта A проложите вниз позади моторов и вперёд между ними. Передний конец подключите к мотору подъёма в шаге 65. Ещё один, для порта 4, проложите вверх вдоль правой стойки. Верхний конец подключите к инфракрасному датчику в шаге 65.",
      "Lege ein 25-cm-Kabel für Port A hinter den Motoren nach unten und zwischen ihnen nach vorn. Sein vorderes Ende kommt in Schritt 65 in den Hubmotor. Lege noch eines für Port 4 am rechten Turm nach oben. Sein oberes Ende kommt in Schritt 65 in den Infrarotsensor.")
n = count()
put(95646, white, 0, -140, -400, 'xzY')
away((0, 0, -130), n)
again([-0.47, -0.57, 0.67], zoom=60)
stage(36, behind,
      "Put the rechargeable battery or six AA batteries into the EV3. Hold the EV3 at the rear, screen outwards and ports A to D at the top. Press it onto the two blue pins at the top of the towers. No cable may be pinched.",
      "Sett det oppladbare batteriet eller seks AA-batterier i EV3. Hold EV3-klossen bak med skjermen ut og portene A til D øverst. Trykk den på de to blå pinnene øverst i tårnene. Ingen kabel må komme i klem.",
      "Вставьте в EV3 аккумулятор или шесть батареек AA. Держите блок EV3 сзади экраном наружу, портами A–D вверх. Прижмите его к двум синим штифтам вверху стоек. Ни один кабель не должен быть зажат.",
      "Setze den Akku oder sechs AA-Batterien in den EV3 ein. Halte den EV3-Stein hinten an, Display nach außen, Ports A bis D oben. Drücke ihn auf die zwei blauen Stifte oben an den Türmen. Klemme kein Kabel ein.")
for s in sides:
    n = count()
    for y in (-60, -220):
        pin(100*s, y, -360, across(-s), 32054)
    away((90*s, 0, 0), n)
screen = [-0.6, -0.45, -1]
look([-0.12, -1.1, -0.7], 0)
again([0.6, -0.45, -1], zoom=60)
look([0.5, 0.8, -1], 0)
stage(37, screen,
      "Push the four red pins in from outside, they lock the EV3 between the towers. Plug the lift cable into A. Seen from the screen, the left motor goes into B and the right one into C. Plug the sensor cable into port 4 at the bottom (last small picture).",
      "Skyv de fire røde pinnene inn utenfra, de låser EV3-klossen mellom tårnene. Sett løftekabelen i A. Sett fra skjermen skal venstre motor i B og høyre motor i C. Sett sensorkabelen i port 4 nederst (siste lille bilde).",
      "Вставьте снаружи четыре красных штифта, они закрепляют блок EV3 между стойками. Кабель подъёма подключите к A. Если смотреть со стороны экрана, левый мотор подключите к B, правый к C. Кабель датчика подключите к порту 4 внизу (последний малый рисунок).",
      "Stecke die vier roten Stifte von außen hinein, sie halten den EV3-Stein zwischen den Türmen. Stecke das Hubkabel in A. Vom Display aus gesehen kommt der linke Motor an B und der rechte an C. Stecke das Sensorkabel in Port 4 unten (letztes kleines Bild).")
for s in sides:
    n = count()
    put(64681 if s<0 else 64393, white, 100*s, -20, -400, 'zXY' if s>0 else 'ZxY')
    for y in (-60, -100):
        pin(90*s, y, -400)
    away((90*s, 0, 0), n)
again([0.6, -0.45, -1], zoom=60)
stage(38, screen,
      "Push two black pins into each long white panel. Press the panels onto the sides of the EV3, points up and smooth sides out. The two panels are mirror images.",
      "Skyv to svarte pinner inn i hvert av de lange hvite panelene. Trykk panelene på sidene av EV3-klossen med spissen opp og den glatte siden ut. De to panelene er speilbilder.",
      "Вставьте по два чёрных штифта в каждую длинную белую панель. Прижмите панели к бокам блока EV3 остриём вверх, гладкой стороной наружу. Панели зеркальны друг другу.",
      "Stecke zwei schwarze Stifte in jede lange weiße Verkleidung. Drücke sie seitlich an den EV3-Stein, Spitze nach oben, glatte Seite nach außen. Die zwei Verkleidungen sind spiegelbildlich.")
for s, words in ((1, (
        "Turn the model around, right side towards you. Press the grey connector between the 3-hole beam and the long white panel first. Then push the unit from outside onto the black pin and the long blue pin of the tower.",
        "Snu modellen med høyre side mot deg. Trykk først det grå mellomstykket mellom 3-hullsbjelken og det lange hvite panelet. Skyv så enheten utenfra inn på den svarte pinnen og den lange blå pinnen i tårnet.",
        "Поверните модель правой стороной к себе. Сначала соедините серым соединителем балку на 3 отверстия и длинную белую панель. Затем снаружи наденьте узел на чёрный штифт и длинный синий штифт стойки.",
        "Drehe das Modell mit der rechten Seite zu dir. Stecke zuerst den grauen Verbinder zwischen den 3er-Träger und die lange weiße Verkleidung. Schiebe die Einheit dann von außen auf den schwarzen und den langen blauen Stift am Turm.")),
        (-1, (
        "Turn the model around, left side towards you. Build the same unit as a mirror image and push it onto the left tower.",
        "Snu modellen med venstre side mot deg. Bygg den samme enheten som speilbilde og skyv den inn på venstre tårn.",
        "Поверните модель левой стороной к себе. Соберите такой же узел зеркально и наденьте его на левую стойку.",
        "Drehe das Modell mit der linken Seite zu dir. Baue die gleiche Einheit spiegelbildlich und schiebe sie an den linken Turm."))):
    # The two side pins enter the grey block along X. Its four pegs point along Z.
    base = count()
    put(48989, grey, 120*s, -120, -300)
    n = count()
    bar(3, 120*s, -120, -320, 'xZy')
    away((0, 0, -60), n)
    n = count()
    put(64681 if s<0 else 64393, white, 120*s, -60, -280, 'XZY')
    away((0, 0, 60), n)
    away((170*s, 0, 0), base)
    crop(60)
    stage(39 if s > 0 else 40, [s, -0.5, -0.9], *words)

# Local inclined bed. Z follows the medium motor from shaft to socket.
# The p. 60 front pins run through (y,z)=(-100,-60), ten stud pitches from the shaft.
# The 120 by 160 triangle fixes the pitch without rounding either attachment.
pitch = -degrees(atan2(-100 - lift_y, -60 - lift_z))


def slope(x, y, z):
    """A direction of the bed in the world."""
    c, t = cos(radians(pitch)), sin(radians(pitch))
    return x, c*y-t*z, t*y+c*z


def bed(pid, col, x, y, z, code='xyz'):
    x, y, z = slope(x, y, z)
    put(pid, col, x, lift_y+y, lift_z+z, tilt(code, pitch))


def level(x, y, z, up=-1):
    """Camera for a unit that lies level on the table. up=1 turns the unit over."""
    return [*slope(x, y, z), *slope(0, up, 0)]


lift = len(STEPS)+1
unit = count()
upright, flipped = slope(0, -1, 0), slope(0, 1, 0)
above, turned, across_it = [0.53, -0.37, 0.76, *upright], level(-1, 0.7, 1, 1), level(1, 0.7, 1, 1)
bed(64178, grey, 0, 0, 0)
# The shaft, joiners and gear turn with the level upper links, not with the bed.
put(32498, black, -20, lift_y, lift_z, 'Zyx')
bed(62462, grey, 10, 0, 0)
n = count()
put(44294, grey, 0, lift_y, lift_z)
away((160, 0, 0), n)
stage(41, above,
      "Build the lift unit on the table. Hold the black gear and the grey sleeve side by side inside the long frame. Push the 7L axle in from the sleeve side until it sticks out the same length on both sides.",
      "Bygg løfteenheten på bordet. Hold det svarte tannhjulet og den grå hylsen side om side inne i den lange rammen. Skyv 7L-akselen inn fra hylsesiden til den stikker like langt ut på begge sider.",
      "Соберите подъёмный узел на столе. Держите чёрную шестерню и серую втулку рядом внутри длинной рамы. Вставьте ось 7L со стороны втулки, чтобы она одинаково выступала с обеих сторон.",
      "Baue die Hubeinheit auf dem Tisch. Halte das schwarze Zahnrad und die graue Hülse nebeneinander in den langen Rahmen. Schiebe die 7L-Achse von der Seite der Hülse ein, bis sie auf beiden Seiten gleich weit übersteht.", lift)
for s in sides:
    n = count()
    put(59443, red, 70*s, lift_y, lift_z, hub(s))
    away((60*s, 0, 0), n)
# The flat back of the bevel lies against the frame, teeth to the large gear (p. 43).
bed(6589, tan, 0, 0, 47, 'XyZ')
n = count()
bed(99008, tan, 0, 0, 50, 'zyX')
away(slope(0, 0, 100), n)
frame, wheel, sleeve, shaft = range(unit+1, unit+5)
section(shaft, frame, wheel, sleeve, shaft+1, shaft+2, eye=upright, width=70, overhang=30)
stage(42, above,
      "Hold the small tan gear inside the frame, its flat side against the crossbar. Push the tan axle through both, long ribbed end first. Push the red joiners halfway onto the long axle. Turn this axle by hand, the small gear must follow without skipping.",
      "Hold det lille lysebrune tannhjulet inne i rammen med den flate siden mot tverrbjelken. Skyv den lysebrune akselen gjennom begge, den lange riflede enden først. Skyv de røde akselskjøtene halvveis inn på den lange akselen. Drei denne akselen for hånd, det lille hjulet skal følge med uten å hoppe.",
      "Держите маленькую бежевую шестерню внутри рамы плоской стороной к поперечине. Проденьте через них бежевую ось длинным ребристым концом вперёд. Красные муфты наденьте до половины на длинную ось. Поверните эту ось рукой, маленькая шестерня должна вращаться без проскоков.",
      "Halte das kleine beige Zahnrad innen in den Rahmen, die flache Seite an den Quersteg. Schiebe die beige Achse durch beide, das lange gerippte Ende voran. Stecke die roten Achsverbinder halb auf die lange Achse. Drehe diese Achse von Hand, das kleine Zahnrad muss ohne Überspringen mitlaufen.", lift)
for s in sides:
    n = count()
    bed(2780, black, 50*s, 0, 40)
    away((60*s, 0, 0), n)
    n = count()
    bed(6558, blue, 60*s, 0, 100, across(s))
    away((80*s, 0, 0), n)
n = count()
for s in sides:
    bed(2780, black, 20*s, 0, 70, 'zyX')
away(slope(0, 0, 60), n)
again([-0.53, -0.37, 0.76, *upright], unit)
stage(43, above,
      "Count the holes that face sideways from the end with the tan axle. The long blue pins go into hole 1, short end first, black pins into hole 3. The last two black pins go into the crossbar beside the tan axle.",
      "Tell hullene som peker ut til siden, fra enden med den lysebrune akselen. De lange blå pinnene skal i hull 1, den korte enden først, svarte pinner i hull 3. De to siste svarte pinnene skal i tverrbjelken på hver side av den lysebrune akselen.",
      "Считайте отверстия, которые смотрят вбок, от конца с бежевой осью. Длинные синие штифты вставьте в отверстие 1 коротким концом вперёд, чёрные в отверстие 3. Ещё два чёрных штифта вставьте в поперечину по бокам бежевой оси.",
      "Zähle die Löcher, die zur Seite zeigen, vom Ende mit der beigen Achse aus. Die langen blauen Stifte kommen mit dem kurzen Ende voran in Loch 1, schwarze Stifte in Loch 3. Die letzten zwei schwarzen Stifte kommen neben der beigen Achse in den Quersteg.", lift)
n = count()
bed(99455, white, 0, 0, 70)
away(slope(0, 0, 110), n, picture='a')
n = count()
for s in sides:
    bed(6536, red, 40*s, 20, 60, 'yzx')
    bed(43093, blue, 40*s, 10, 60, 'yxZ')
away(slope(0, 60, 0), n, picture='a')
look(turned, unit)
again([-0.39, 0.37, -0.84, *flipped], unit, 'a')
for s in sides:
    n = count()
    bed(32054, red, 40*s, 20, 80, across(-s))
    away((80*s, 0, 0), n)
again(across_it, unit)
# Until here the unit is the same upside down. The motor fixes the side of the gear, so show it in full colour.
for picture in ('', 'a', 'b', 'c'):
    PULL[f'{len(STEPS)+1:02}{picture}'].append(((wheel, sleeve), (0, 0, 0)))
stage(44, turned,
      "Turn the unit until the tan axle points right and the black gear is nearest to you, the grey sleeve behind it, or the forks will move the wrong way. Push the motor onto the tan axle and the two black pins, lugs up. Press the red blocks with their blue axle pins into the frame (small pictures 1 and 4). Then push the red pins through the blocks into the motor.",
      "Snu enheten til den lysebrune akselen peker mot høyre og det svarte tannhjulet er nærmest deg, med den grå hylsen bak, ellers går gaflene feil vei. Skyv motoren inn på den lysebrune akselen og de to svarte pinnene med festeørene opp. Trykk de røde klossene med de blå akselpinnene ned i rammen (små bilder 1 og 4). Skyv så de røde pinnene gjennom klossene og inn i motoren.",
      "Поверните узел так, чтобы бежевая ось смотрела вправо, чёрная шестерня была ближе к вам, а серая втулка за ней, иначе вилы пойдут в обратную сторону. Наденьте мотор на бежевую ось и два чёрных штифта проушинами вверх. Вставьте в раму красные блоки с синими осевыми штифтами (малые рисунки 1 и 4). Затем проденьте красные штифты через блоки в мотор.",
      "Drehe die Einheit, bis die beige Achse nach rechts zeigt und das schwarze Zahnrad dir am nächsten ist, die graue Hülse dahinter, sonst bewegt sich die Gabel falsch herum. Schiebe den Motor mit den Laschen nach oben auf die beige Achse und die zwei schwarzen Stifte. Drücke die roten Blöcke mit ihren blauen Achsstiften in den Rahmen (kleine Bilder 1 und 4). Schiebe dann die roten Stifte durch die Blöcke in den Motor.", lift)
for s in sides:
    n = count()
    bed(32184, red, 40*s, 20, 140)
    bed(43093, blue, 30*s, 40, 140, across(s))
    bed(43093, blue, 50*s, 0, 140, across(-s))
    away((70*s, 0, 0), n)
again(across_it, unit)
stage(45, turned,
      "Push two blue axle pins into each red cross block, axle end first, one to each side. The inner pin goes into the motor lug, the outer one points outwards.",
      "Skyv to blå akselpinner inn i hver røde krysskloss, akselenden først, én til hver side. Den indre pinnen skal inn i festeøret på motoren, den ytre peker utover.",
      "Вставьте в каждый красный крестовой блок два синих осевых штифта осевым концом вперёд, по одному в каждую сторону. Внутренний штифт входит в проушину мотора, наружный смотрит наружу.",
      "Stecke in jeden roten Kreuzblock zwei blaue Achsstifte mit dem Achsende voran, einen auf jede Seite. Der innere Stift kommt in die Motorlasche, der äußere zeigt nach außen.", lift)
for s in sides:
    n = count()
    bed(32525, red, 60*s, 0, 140, 'Yxz')
    for z in (120, 160):
        bed(2780, black, 70*s, 0, z)
    away((90*s, 0, 0), n)
stage(46, [-0.52, 0.82, -0.24, *flipped],
      "Count the holes of each 11-hole beam from the gear end. Push black pins into holes 5 and 7, pointing outwards. The beam goes onto the pins of the unit with holes 1, 4 and 6.",
      "Tell hullene i hver 11-hullsbjelke fra tannhjulsenden. Skyv svarte pinner inn i hull 5 og 7 så de peker utover. Bjelken skal på pinnene i enheten med hull 1, 4 og 6.",
      "Считайте отверстия каждой балки на 11 отверстий от конца с шестернёй. Вставьте чёрные штифты в отверстия 5 и 7, они смотрят наружу. Балка надевается на штифты узла отверстиями 1, 4 и 6.",
      "Zähle die Löcher jedes 11er-Trägers vom Zahnradende aus. Stecke schwarze Stifte in Loch 5 und 7, sie zeigen nach außen. Der Träger kommt mit Loch 1, 4 und 6 auf die Stifte der Einheit.", lift)
for s in sides:
    n = count()
    bed(42003, red, 80*s, 0, 120, 'YZx')
    bed(43093, blue, 80*s, -10, 140, 'yxZ')
    away((80*s, 0, 0), n)
stage(47, above,
      "Turn the unit back over. Push a blue axle pin into each red cross block, axle end first, so that it points up. Fit the blocks onto the long blue pin and the black pin beside it.",
      "Snu enheten tilbake. Skyv en blå akselpinne inn i hver røde krysskloss, akselenden først, så den peker opp. Sett klossene på den lange blå pinnen og den svarte pinnen ved siden av.",
      "Переверните узел обратно. В каждый красный крестовой блок вставьте синий осевой штифт осевым концом вперёд, чтобы он смотрел вверх. Наденьте блоки на длинный синий штифт и чёрный штифт рядом с ним.",
      "Drehe die Einheit zurück. Stecke in jeden roten Kreuzblock einen blauen Achsstift mit dem Achsende voran, sodass er nach oben zeigt. Setze die Blöcke auf den langen blauen Stift und den schwarzen Stift daneben.", lift)
for s in sides:
    n = count()
    bed(6536, red, 80*s, 0, 180, 'YZx')
    bed(43093, blue, 80*s, -10, 180, 'yxZ')
    away((80*s, 0, 0), n)
stage(48, above,
      "Fit the two small red blocks with their blue axle pins onto the last black pins. All four blue pins point up. They carry the side panels later.",
      "Sett de to små røde klossene med blå akselpinner på de siste svarte pinnene. Alle fire blå pinner peker opp. De skal bære sidepanelene senere.",
      "Наденьте два маленьких красных блока с синими осевыми штифтами на последние чёрные штифты. Все четыре синих штифта смотрят вверх. Позже на них встанут боковые панели.",
      "Setze die zwei kleinen roten Blöcke mit ihren blauen Achsstiften auf die letzten schwarzen Stifte. Alle vier blauen Stifte zeigen nach oben. Sie tragen später die Seitenverkleidungen.", lift)

# The cover, LEGO pp. 49 to 53.
cover, lid = len(STEPS)+1, count()
bed(32009, black, 0, -60, -40, 'yxZ')
n = count()
bed(6558, blue, 0, -60, 40)
away((-80, 0, 0), n)
# P. 51 puts the second axle in the end hole of the small L beam, clear of the lift gear.
n = count()
bed(4519, grey, 0, -60, 120)
away((80, 0, 0), n)
stage(49, level(0.6, -1, 1),
      "Build the cover on the table. Count the holes of the bent beam from its cross hole at the straight end. The grey axle goes through 1, the long blue pin through 5. Both stick out one hole's width on each side.",
      "Bygg dekselet på bordet. Tell hullene i den bøyde bjelken fra krysshullet i den rette enden. Den grå akselen skal gjennom 1, den lange blå pinnen gjennom 5. Begge stikker ut én hullbredde på hver side.",
      "Соберите кожух на столе. Считайте отверстия изогнутой балки от крестового отверстия на прямом конце. Серая ось проходит через 1, длинный синий штифт через 5. Оба выступают с каждой стороны на ширину одного отверстия.",
      "Baue die Abdeckung auf dem Tisch. Zähle die Löcher des gebogenen Trägers vom Kreuzloch am geraden Ende aus. Die graue Achse geht durch 1, der lange blaue Stift durch 5. Beide stehen auf jeder Seite eine Lochbreite über.", cover)


def shells(s, page, words):
    """Two shells on the table, then the pair on the beam. LEGO pp. 50 and 52."""
    shell, base = 64391 if s>0 else 64683, count()
    bed(shell, white, 40*s, -20, 60, 'XyZ')
    n = count()
    for y in (-60, -40):
        bed(2780, black, 20*s, y, 70, 'zyX')
    away(slope(0, 0, 40), n)
    n = count()
    for z in (-20, 20):
        bed(2780, black, 40*s, -10, z, 'yxZ')
    away(slope(0, 60, 0), n)
    n = count()
    bed(shell, white, 20*s, -60, 80, 'yXz' if s>0 else 'Yxz')
    away(slope(0, 0, 100), n)
    stage(page, [-0.81*s, -0.17, 0.56, *upright], *words[0], len(STEPS)+1)
    away((100*s, 0, 0), base)
    if s > 0:
        again([-0.35, -0.57, 0.74, *upright], lid)
    stage(page, above, *words[1], cover)


shells(-1, 50, ((
    "The two left shells have the same shape. Join them with two black pins in the two upper holes at the end of the rear shell. Push two more black pins into the rear shell from below.",
    "De to venstre skallene har samme form. Sett dem sammen med to svarte pinner i de to øverste hullene i enden av det bakre skallet. Skyv to svarte pinner til inn i det bakre skallet nedenfra.",
    "У двух левых панелей одинаковая форма. Соедините их двумя чёрными штифтами в двух верхних отверстиях на торце задней панели. Вставьте в заднюю панель ещё два чёрных штифта снизу.",
    "Die zwei linken Schalen haben die gleiche Form. Verbinde sie mit zwei schwarzen Stiften in den zwei oberen Löchern am Ende der hinteren Schale. Stecke zwei weitere schwarze Stifte von unten in die hintere Schale."), (
    "Slide the pair onto the left side of the beam. The blue pin and the grey axle go into its holes.",
    "Skyv paret inn på venstre side av bjelken. Den blå pinnen og den grå akselen skal inn i hullene.",
    "Наденьте эту пару на балку слева. Синий штифт и серая ось входят в её отверстия.",
    "Schiebe das Paar links an den Träger. Der blaue Stift und die graue Achse kommen in seine Löcher.")))
base = count()
bed(32140, black, 0, -60, 140, 'yXz')
n = count()
bed(6558, blue, 0, -60, 160)
bed(4519, grey, 0, -60, 140)
away((100, 0, 0), base)
stage(51, above,
      "Push the grey axle through the cross hole at the end of the small L beam. Push the long blue pin through the hole next to it. Slide the beam into the shells, short arm down. The two axles sit side by side.",
      "Skyv den grå akselen gjennom krysshullet i enden av den lille L-bjelken. Skyv den lange blå pinnen gjennom hullet ved siden av. Skyv bjelken inn i skallene med den korte armen ned. De to akslene sitter side om side.",
      "Проденьте серую ось через крестовое отверстие на конце маленькой Г-образной балки. Длинный синий штифт проденьте через соседнее отверстие. Вставьте балку в панели коротким плечом вниз. Две оси стоят рядом.",
      "Schiebe die graue Achse durch das Kreuzloch am Ende des kleinen L-Trägers. Schiebe den langen blauen Stift durch das Loch daneben. Schiebe den Träger mit dem kurzen Arm nach unten in die Schalen. Die zwei Achsen sitzen nebeneinander.", cover)
shells(1, 52, ((
    "Join the two right shells as a mirror image of the left ones.",
    "Sett sammen de to høyre skallene som speilbilde av de venstre.",
    "Соедините две правые панели зеркально к левым.",
    "Verbinde die zwei rechten Schalen spiegelbildlich zu den linken."), (
    "Slide the pair on from the right. Press both sides together until no gap is left.",
    "Skyv paret inn fra høyre. Trykk begge sidene helt sammen.",
    "Наденьте эту пару справа. Сожмите обе стороны, чтобы не осталось зазора.",
    "Schiebe das Paar von rechts auf. Drücke beide Seiten zusammen, bis keine Lücke bleibt.")))
away(slope(0, -90, 0), lid)
again([-0.15, 0.82, -0.55, *upright], unit)
stage(53, level(1, -0.7, 1),
      "Press the cover onto the lift unit. Its four black pins go into the frame beside the large gear. The black arm that points down belongs at the motor end.",
      "Trykk dekselet på løfteenheten. De fire svarte pinnene skal i rammen ved siden av det store tannhjulet. Den svarte armen som peker ned, skal være ved motorenden.",
      "Прижмите кожух к узлу подъёма. Четыре чёрных штифта входят в раму рядом с большой шестернёй. Чёрное плечо, направленное вниз, должно быть со стороны мотора.",
      "Drücke die Abdeckung auf die Hubeinheit. Ihre vier schwarzen Stifte kommen neben dem großen Zahnrad in den Rahmen. Der schwarze Arm, der nach unten zeigt, gehört an das Motorende.", lift)
for s, words in ((-1, (
        "Push the black ball pin into the middle hole at the end of the left panel. Push the blue axle pin into the tooth, axle end first, then into the outer lower hole at the corner. Turn the tooth inwards over the end. Press the panel down onto the two blue pins on the left.",
        "Skyv den svarte kulepinnen inn i det midterste hullet i enden av venstre panel. Skyv den blå akselpinnen inn i tannen med akselenden først, så inn i det ytre nedre hullet i hjørnet. Vri tannen innover foran enden. Trykk panelet ned på de to blå pinnene til venstre.",
        "Вставьте чёрный штифт с шаром в среднее отверстие на торце левой панели. Вставьте синий осевой штифт осевым концом в зуб, затем в наружное нижнее отверстие на углу. Поверните зуб внутрь, поперёк торца. Наденьте панель сверху на два синих штифта слева.",
        "Stecke den schwarzen Kugelstift in das mittlere Loch am Ende der linken Verkleidung. Stecke den blauen Achsstift mit dem Achsende zuerst in den Zahn, dann in das äußere untere Loch an der Ecke. Drehe den Zahn nach innen vor das Ende. Drücke die Verkleidung auf die zwei blauen Stifte links.")),
        (1, (
        "Build the right panel as a mirror image and press it down onto the other two blue pins. Both teeth lean inwards.",
        "Bygg høyre panel som speilbilde og trykk det ned på de to andre blå pinnene. Begge tennene heller innover.",
        "Соберите правую панель зеркально и прижмите её к двум другим синим штифтам. Оба зуба наклонены внутрь.",
        "Baue die rechte Verkleidung spiegelbildlich und drücke sie auf die anderen zwei blauen Stifte. Beide Zähne neigen sich nach innen."))):
    base = count()
    bed(64393 if s>0 else 64681, white, 80*s, -20, 220, 'XyZ')
    n = count()
    bed(6628, black, 60*s, -40, 230, 'Zyx')
    away(slope(0, 0, 60), n)
    n = count()
    bed(43093, blue, 80*s, -20, 230, lean('zyX', -20*s))
    # P. 55 leans each tooth 20 degrees inwards, along the panel's cut edge.
    bed(41669, white, 80*s, -20, 240, lean('xZy', -20*s))
    away(slope(0, 0, 120), n)
    away(slope(0, -80 if s > 0 else -100, 0), base)
    again([0.33*s, 0.82, 0.47, *upright], unit)
    # On the left the ball pin would hide the corner hole from the side.
    stage(*((54, level(0.45, -0.9, 1)) if s < 0 else (55, level(0.7, -0.6, 1))), *words, lift)

# The head, LEGO pp. 56 to 59.
head, neck, face = len(STEPS)+1, count(), level(1, -0.4, 1)
bed(32140, black, 0, -60, -80, 'ZXy')
n = count()
bed(4519, grey, 0, -60, -80)
away((80, 0, 0), n)
n = count()
bed(6558, blue, 0, -20, -80)
away((-80, 0, 0), n)
stage(56, [0.65*face[0], *face[1:]],
      "Build the head on the table. Stand the small L beam on its short arm. The grey axle goes through the cross hole at the top, the long blue pin through the third hole from the top. Both stick out one hole's width on each side.",
      "Bygg hodet på bordet. Sett den lille L-bjelken på den korte armen. Den grå akselen skal gjennom krysshullet øverst, den lange blå pinnen gjennom det tredje hullet ovenfra. Begge stikker ut én hullbredde på hver side.",
      "Соберите голову на столе. Поставьте маленькую Г-образную балку на короткое плечо. Серая ось проходит через крестовое отверстие вверху, длинный синий штифт через третье отверстие сверху. Оба выступают с каждой стороны на ширину одного отверстия.",
      "Baue den Kopf auf dem Tisch. Stelle den kleinen L-Träger auf den kurzen Arm. Die graue Achse geht durch das Kreuzloch oben, der lange blaue Stift durch das dritte Loch von oben. Beide stehen auf jeder Seite eine Lochbreite über.", head)
# The short arms rise 12 and reach 16 LDU per hole in bed coordinates.
# The bed tilt cancels that angle and holds the sensor level (pp. 56-60).
head_y = lift_y + cos(radians(pitch))*(-120) + sin(radians(pitch))*80
head_z = lift_z + sin(radians(pitch))*(-120) - cos(radians(pitch))*80
n = count()
bed(32271, black, -20, 0, -80, 'zXY')
away((-70, 0, 0), n)
n = count()
put(95654, white, 0, head_y, head_z, 'XyZ')
put(4519, grey, 0, head_y, head_z)
put(6558, blue, 0, head_y, head_z+20)
away((90, 0, 0), n)
stage(57, face,
      "Push the grey axle through the cross hole in the foot of the infrared sensor, the long blue pin through the round hole. Press a bent beam onto the left side of the L beam, bent end at the top and forward. Push the sensor into the bent end, looking forward.",
      "Skyv den grå akselen gjennom krysshullet i foten på den infrarøde sensoren, den lange blå pinnen gjennom det runde hullet. Trykk en bøyd bjelke på venstre side av L-bjelken med den bøyde enden øverst og forover. Skyv sensoren inn i den bøyde enden så den ser forover.",
      "Проденьте серую ось через крестовое отверстие в ножке инфракрасного датчика, а длинный синий штифт через круглое. Прижмите изогнутую балку слева к Г-образной балке, изогнутый конец вверху и вперёд. Вставьте датчик в изогнутый конец, чтобы он смотрел вперёд.",
      "Schiebe die graue Achse durch das Kreuzloch im Fuß des Infrarotsensors, den langen blauen Stift durch das runde Loch. Drücke einen gebogenen Träger links an den L-Träger, das gebogene Ende oben und nach vorn. Schiebe den Sensor in das gebogene Ende, sodass er nach vorn schaut.", head)
n = count()
bed(32271, black, 20, 0, -80, 'zXY')
away((90, 0, 0), n)
stage(58, face,
      "Press the second bent beam onto the right side. It holds the L beam and the sensor together.",
      "Trykk den andre bøyde bjelken på høyre side. Den holder L-bjelken og sensoren sammen.",
      "Прижмите вторую изогнутую балку справа. Она скрепляет Г-образную балку и датчик.",
      "Drücke den zweiten gebogenen Träger auf die rechte Seite. Er hält den L-Träger und den Sensor zusammen.", head)
for s in sides:
    bed(3713, red, 20*s, 0, -100, 'Zyx')
n = count()
for z in (-100, -80):
    bed(32073, grey, 0, 0, z)
away((160, 0, 0), n)
stage(59, level(1, 0.45, -0.7),
      "Look at the unit from behind and below. Stand the head in the rear end of the frame, the short arm of the L beam to the rear. Push the rear axle through the L beam with a red bush on each side. Push the front axle through both bent beams.",
      "Se enheten bakfra og nedenfra. Sett hodet i den bakre enden av rammen med den korte armen på L-bjelken bakover. Skyv den bakre akselen gjennom L-bjelken med en rød bøssing på hver side. Skyv den fremre akselen gjennom begge de bøyde bjelkene.",
      "Посмотрите на узел сзади и снизу. Поставьте голову в задний конец рамы, короткое плечо Г-образной балки назад. Заднюю ось проденьте через Г-образную балку и красные втулки по обе её стороны. Переднюю ось проденьте через обе изогнутые балки.",
      "Sieh dir die Einheit von hinten und unten an. Stelle den Kopf in das hintere Ende des Rahmens, den kurzen Arm des L-Trägers nach hinten. Schiebe die hintere Achse durch den L-Träger, mit einer roten Buchse auf jeder Seite. Schiebe die vordere Achse durch beide gebogenen Träger.", lift)
front = [-0.7, -0.7, 1]
away((0, -130, 0), unit)
for s in sides:
    if s < 0:  # The unit hides the other one.
        arrow((70*s, lift_y-118, lift_z), (70*s, lift_y-12, lift_z))
    arrow((60*s, -218, -60), (60*s, -112, -60))
stage(60, front,
      f"Turn the model around, front towards you. Lower the lift unit between the towers. The red joiners stand at the top holes of the towers, the red beams at the inner T beams. The unit stays loose until step {len(STEPS)+2}.",
      f"Snu modellen med fronten mot deg. Senk løfteenheten ned mellom tårnene. De røde akselskjøtene skal stå ved de øverste hullene i tårnene, de røde bjelkene ved de indre T-bjelkene. Enheten er løs til trinn {len(STEPS)+2}.",
      f"Поверните модель передом к себе. Опустите подъёмный узел между стойками. Красные муфты встают у верхних отверстий стоек, красные балки у внутренних Т-балок. Узел держится свободно до шага {len(STEPS)+2}.",
      f"Drehe das Modell mit der Vorderseite zu dir. Senke die Hubeinheit zwischen die Türme. Die roten Achsverbinder stehen an den obersten Löchern der Türme, die roten Träger an den inneren T-Trägern. Die Einheit bleibt bis Schritt {len(STEPS)+2} lose.")
for s in sides:
    n = count()
    put(4519, grey, 100*s, lift_y, lift_z)
    pin(60*s, -100, -60, across(-s), 6558)
    away((110*s, 0, 0), n)
section(count()-3, find(32316, -100, -180, lift_z), find(59443, -70, lift_y, lift_z), width=46, overhang=30)
half = count()-2
for ids, side in (((half-1, half), 'a'), ((half+1, half+2), 'b')):  # The holes of one side each.
    s = -1 if side == 'a' else 1
    PULL[f'{len(STEPS)+1:02}{side}'] = [(ids, (110*s, 0, 0))]
    ZOOM[f'{len(STEPS)+1:02}{side}'] = 60
    DETAILS.setdefault(len(STEPS)+1, []).append(([0.89*s, -0.17, 0.42], range(half-2), ids[0]-1, ids[1]))
look([-0.7, -0.5, -1], 0)
stage(60, front,
      "Push the 3L axles from outside through the top holes into the red joiners. One hole's width stays outside. Push the long blue pins through the red beams into the T beams, long end first. Plug cable A into the lift motor and cable 4 into the sensor (small picture 3).",
      "Skyv 3L-akslene utenfra gjennom de øverste hullene inn i de røde akselskjøtene. En hullbredde blir stikkende ut. Skyv de lange blå pinnene gjennom de røde bjelkene inn i T-bjelkene, den lange enden først. Sett kabel A i løftemotoren og kabel 4 i sensoren (lite bilde 3).",
      "Снаружи проденьте оси 3L через верхние отверстия в красные муфты. Снаружи остаётся одна ширина отверстия. Длинные синие штифты вставьте длинным концом сквозь красные балки в Т-балки. Подключите кабель A к мотору подъёма, а кабель 4 к датчику (малый рисунок 3).",
      "Schiebe die 3L-Achsen von außen durch die obersten Löcher in die roten Achsverbinder. Eine Lochbreite bleibt außen. Schiebe die langen blauen Stifte durch die roten Träger in die T-Träger, das lange Ende voran. Stecke Kabel A in den Hubmotor und Kabel 4 in den Sensor (kleines Bild 3).")
for s in sides:
    n = count()
    put(60484, black, 80*s, -100, -60, 'zxy')
    away((80*s, 0, 0), n)
again([0.53, -0.37, 0.76], zoom=60)
crop(60)
stage(61, front,
      "Press a T beam onto the three blue pins on each side, stem up. Keep both cables clear of the gears.",
      "Trykk en T-bjelke på de tre blå pinnene på hver side med stammen opp. Hold begge kablene unna tannhjulene.",
      "С каждой стороны наденьте на три синих штифта Т-балку ножкой вверх. Кабели не должны задевать шестерни.",
      "Drücke auf jeder Seite einen T-Träger auf die drei blauen Stifte, den Steg nach oben. Halte beide Kabel von den Zahnrädern fern.")


def over(s, pid, col, out, up, z, code):
    # The round pin points into the sensor and the axle end goes through
    # the grey carrier at the rear. The carrier then turns 45 degrees on
    # that pin, so the fairing rests over the head (pp. 62-65).
    c = cos(radians(45))
    put(pid, col, s*(40 + c*(out-up)), head_y-40-c*(out+up), z, lean(code, -45*s))


for s, words in ((1, ((
        "Build the small right panel. Push the blue axle pin into the grey connector, axle end first. Push two black pins into the connector and press the white panel onto them.",
        "Bygg det lille høyre panelet. Skyv den blå akselpinnen inn i det grå mellomstykket, akselenden først. Skyv to svarte pinner inn i mellomstykket og trykk det hvite panelet på dem.",
        "Соберите маленькую правую панель. Вставьте синий осевой штифт осевым концом в серый соединитель. Вставьте в соединитель два чёрных штифта и наденьте на них белую панель.",
        "Baue die kleine rechte Verkleidung. Stecke den blauen Achsstift mit dem Achsende voran in den grauen Verbinder. Stecke zwei schwarze Stifte in den Verbinder und drücke die weiße Verkleidung darauf."), (
        "Turn the model around, screen towards you. Push the blue pin from behind into the hole on the right of the sensor. Then turn the panel 45° inwards over the sensor.",
        "Snu modellen med skjermen mot deg. Skyv den blå pinnen bakfra inn i hullet til høyre på sensoren. Vri så panelet 45° innover sensoren.",
        "Поверните модель экраном к себе. Сзади вставьте синий штифт в отверстие справа на датчике. Затем поверните панель на 45° внутрь над датчиком.",
        "Drehe das Modell mit dem Display zu dir. Stecke den blauen Stift von hinten in das Loch rechts am Sensor. Drehe dann die Verkleidung um 45° nach innen über den Sensor."))),
        (-1, ((
        "Build the small left panel as a mirror image.",
        "Bygg det lille venstre panelet som speilbilde.",
        "Соберите маленькую левую панель зеркально.",
        "Baue die kleine linke Verkleidung spiegelbildlich."), (
        "Turn the model a little. Fit the left panel in the same way and turn it 45° inwards. Both lenses at the front stay clear.",
        "Snu modellen litt. Fest venstre panel på samme måte og vri det 45° innover. Begge linsene foran skal være frie.",
        "Немного поверните модель. Так же закрепите левую панель и поверните её на 45° внутрь. Обе линзы спереди остаются открытыми.",
        "Drehe das Modell ein wenig. Befestige die linke Verkleidung genauso und drehe sie um 45° nach innen. Beide Linsen vorn bleiben frei.")))):
    base, c, page, back = count(), cos(radians(45)), 62 if s > 0 else 63, [-0.45*s, -0.5, -1]
    over(s, 63869, grey, 0, 0, head_z, 'zxy' if s>0 else 'ZXy')
    n = count()
    over(s, 43093, blue, 0, 0, head_z+10, 'Zyx')
    away((0, 0, 40), n)
    n = count()
    for z in (-20, 20):
        over(s, 2780, black, 20, 10, head_z+z, 'yxZ')
    away((-50*s*c, -50*c, 0), n)
    n = count()
    over(s, 61071 if s>0 else 61070, white, 20, 20, head_z, 'yXz' if s>0 else 'Yxz')
    away((-160*s*c, -160*c, 0), n)
    # The panel is on top in the picture.
    stage(page, [0.07*s, -0.57, 0.82, -s, -1, 0], *words[0], len(STEPS)+1)
    away((0, 0, -80), base)
    crop(35)
    # The way of the outer edge while the panel turns on the blue pin.
    arrow(*((s*(40+84*sin(radians(a))), head_y-40-84*cos(radians(a)), head_z-60) for a in (70, 50, 30, 10, -10)))
    again([-0.08*s, 0.37, -0.92], zoom=35)  # The hole from below.
    stage(page, back, *words[1])


def arm(s, y, page, words, last=0):
    """A lift link. LEGO pp. 64, 65, 70 and 71. Both 13L beams start three pitches forward of the tower."""
    base = count()
    bar(13, 100*s, y, -40)
    n = count()
    for z in (-160, -140 if y == free_y else -100):
        pin(110*s, y, z)
    away((60*s, 0, 0), n)
    n = count()
    if y == free_y:
        bar(5, 120*s, y, -180)
    else:
        put(32271, black, 120*s, y, lift_z, 'yXz')
    away((130*s, 0, 0), n)
    away((80*s, 0, 0), base)
    crop(60)
    stage(page, [s, -0.6, 1], *words, last=last)


arm(1, free_y, 64, (
    "Turn the model around, right side towards you. Join the 13-hole and the 5-hole beam with two black pins so that they overlap by two holes. Push the last hole of the 5-hole beam onto the grey pin of the right tower. The link hangs loose on it, step 82 holds it.",
    "Snu modellen med høyre side mot deg. Fest 13-hullsbjelken og 5-hullsbjelken sammen med to svarte pinner så de overlapper med to hull. Skyv det siste hullet i 5-hullsbjelken inn på den grå pinnen i høyre tårn. Staget henger løst på den, trinn 82 holder det fast.",
    "Поверните модель правой стороной к себе. Соедините балки на 13 и на 5 отверстий двумя чёрными штифтами с перекрытием в два отверстия. Последнее отверстие балки на 5 отверстий наденьте на серый штифт правой стойки. Тяга свободно висит на нём, её закрепит шаг 82.",
    "Drehe das Modell mit der rechten Seite zu dir. Verbinde den 13er- und den 5er-Träger mit zwei schwarzen Stiften, sodass sie sich um zwei Löcher überlappen. Schiebe das letzte Loch des 5er-Trägers auf den grauen Stift am rechten Turm. Die Stange hängt lose daran, Schritt 82 hält sie fest."))
arm(1, lift_y, 65, (
    "Join the bent beam and the other 13-hole beam with two black pins so that they overlap by four holes. Push the cross hole at the rear onto the grey lift axle. Both 13-hole beams must lie parallel.",
    "Fest den bøyde bjelken og den andre 13-hullsbjelken sammen med to svarte pinner så de overlapper med fire hull. Skyv krysshullet bak inn på den grå løfteakselen. Begge 13-hullsbjelkene skal ligge parallelt.",
    "Соедините изогнутую балку и вторую балку на 13 отверстий двумя чёрными штифтами с перекрытием в четыре отверстия. Заднее крестовое отверстие наденьте на серую ось подъёма. Обе балки на 13 отверстий должны лежать параллельно.",
    "Verbinde den gebogenen Träger und den anderen 13er-Träger mit zwei schwarzen Stiften, sodass sie sich um vier Löcher überlappen. Schiebe das hintere Kreuzloch auf die graue Hubachse. Beide 13er-Träger müssen parallel liegen."))

# The fork carriage, LEGO pp. 66 to 69.
fork, forks = len(STEPS)+1, count()
fork_y = (lift_y + free_y) // 2
fork_z = lift_z + 15*20
for s, page, words in ((-1, 66, ((
        "Build the left side of the fork carriage on the table. Count the holes of the 7-hole beam from the top. Black pins go into 1 and 7, long blue pins into 2, 4 and 6, long end first, tan pins into 3 and 5, short end first. Press the 3-hole beam on at the top and the L beam below it.",
        "Bygg venstre side av gaffelrammen på bordet. Tell hullene i 7-hullsbjelken ovenfra. Svarte pinner skal i 1 og 7, lange blå i 2, 4 og 6, den lange enden først, lysebrune i 3 og 5, den korte enden først. Trykk på 3-hullsbjelken øverst og L-bjelken under den.",
        "Соберите левую сторону каретки вил на столе. Считайте отверстия балки на 7 отверстий сверху. Чёрные штифты вставьте в 1 и 7, длинные синие в 2, 4 и 6 длинным концом вперёд, бежевые в 3 и 5 коротким концом вперёд. Наденьте сверху балку на 3 отверстия, под ней Г-образную балку.",
        "Baue die linke Seite des Gabelrahmens auf dem Tisch. Zähle die Löcher des 7er-Trägers von oben. Schwarze Stifte kommen in 1 und 7, lange blaue mit dem langen Ende voran in 2, 4 und 6, beige mit dem kurzen Ende voran in 3 und 5. Drücke oben den 3er-Träger auf und darunter den L-Träger."), (
        "Stand the second small grey frame on end. Push the three blue pins of the side into the three side holes of the frame. The foot of the L beam points forward.",
        "Sett den andre lille grå rammen på høykant. Skyv de tre blå pinnene inn i de tre hullene i siden av rammen. Foten på L-bjelken peker forover.",
        "Поставьте вторую малую серую раму вертикально. Вставьте три синих штифта боковины в три боковых отверстия рамы. Лапка Г-образной балки смотрит вперёд.",
        "Stelle den zweiten kleinen grauen Rahmen hochkant. Schiebe die drei blauen Stifte in die drei Löcher an der Seite des Rahmens. Der Fuß des L-Trägers zeigt nach vorn."))),
        (1, 67, ((
        "Build the right side as a mirror image. The pins and both small beams go in the same places.",
        "Bygg høyre side som speilbilde. Pinnene og begge de små bjelkene skal på de samme stedene.",
        "Соберите правую сторону зеркально. Штифты и обе маленькие балки ставятся на те же места.",
        "Baue die rechte Seite spiegelbildlich. Die Stifte und beide kleinen Träger kommen an dieselben Stellen."), (
        "Turn the carriage around. Push the right side into the frame. The tan pins point outwards on both sides, both feet point forward.",
        "Snu gaffelrammen. Skyv høyre side inn i den grå rammen. De lysebrune pinnene peker utover på begge sider, begge føttene peker forover.",
        "Поверните каретку. Вставьте правую сторону в раму. Бежевые штифты с обеих сторон смотрят наружу, обе лапки вперёд.",
        "Drehe den Gabelrahmen um. Schiebe die rechte Seite in den grauen Rahmen. Die beigen Stifte zeigen auf beiden Seiten nach außen, beide Füße nach vorn.")))):
    base, single = count(), len(STEPS)+1
    bar(7, 60*s, fork_y, fork_z, 'zxy')
    n = count()
    for y in (fork_y-40, fork_y, fork_y+40):
        pin(60*s, y, fork_z, across(s), 6558)
    away((-80*s, 0, 0), n)
    n = count()
    for y in (fork_y-60, fork_y+60):
        pin(70*s, y, fork_z)
    away((50*s, 0, 0), n)
    n = count()
    for y in (lift_y, free_y):
        pin(80*s, y, fork_z, across(s), 32556)
    away((80*s, 0, 0), n)
    n = count()
    bar(3, 80*s, fork_y-40, fork_z, 'zxy')
    put(32526, black, 80*s, fork_y, fork_z, 'zxy')
    away((170*s, 0, 0), n)
    stage(page, [0.7*s, -0.5, 1], *words[0], single)
    if s < 0:
        away((100*s, 0, 0), base)
        put(64179, grey, 0, fork_y, fork_z, 'xZy')
    else:
        away((100*s, 0, 0), base)
    stage(page, [s, -0.5, 1], *words[1], fork)
tine_y, base = fork_y + 80, count()
# The second tine is the first one turned over, so LEGO p. 68 only writes "x2".
for s, words in ((-1, ((
        "Build the left tine on the table. Count the holes of the 9-hole beam from one end, this end becomes the rear. Push black pins into 1, 2, 3 and 7, all from the same side.",
        "Bygg venstre gaffel på bordet. Tell hullene i 9-hullsbjelken fra den ene enden, den blir bak. Skyv svarte pinner inn i 1, 2, 3 og 7, alle fra samme side.",
        "Соберите левый зубец вил на столе. Считайте отверстия балки на 9 отверстий от одного конца, он будет задним. Вставьте чёрные штифты в 1, 2, 3 и 7, все с одной стороны.",
        "Baue den linken Zinken auf dem Tisch. Zähle die Löcher des 9er-Trägers von einem Ende aus, dieses Ende kommt nach hinten. Stecke schwarze Stifte in 1, 2, 3 und 7, alle von derselben Seite."), (
        "Push a blue axle pin into the cross hole of the 2-hole beam and a black pin into its round hole (small picture). Press the 5-hole beam onto the pins in 3 and 7. Push the 2-hole beam into holes 8 and 9, the blue pin into 8.",
        "Skyv en blå akselpinne inn i krysshullet i 2-hullsbjelken og en svart pinne inn i det runde hullet (lite bilde). Trykk 5-hullsbjelken på pinnene i 3 og 7. Skyv 2-hullsbjelken inn i hull 8 og 9, den blå pinnen i 8.",
        "Вставьте синий осевой штифт в крестовое отверстие балки на 2 отверстия, чёрный штифт в круглое (малый рисунок). Прижмите балку на 5 отверстий к штифтам в 3 и 7. Вставьте балку на 2 отверстия в отверстия 8 и 9, синий штифт в 8.",
        "Stecke einen blauen Achsstift in das Kreuzloch des 2er-Trägers und einen schwarzen Stift in das runde Loch (kleines Bild). Drücke den 5er-Träger auf die Stifte in 3 und 7. Stecke den 2er-Träger in Loch 8 und 9, den blauen Stift in 8."))),
        (1, ((
        "Build the right tine as a mirror image. Black pins go into holes 1, 2, 3 and 7 again, counted from the rear.",
        "Bygg høyre gaffel som speilbilde. Svarte pinner skal igjen i hull 1, 2, 3 og 7, regnet bakfra.",
        "Соберите правый зубец зеркально. Чёрные штифты снова вставьте в отверстия 1, 2, 3 и 7, считая сзади.",
        "Baue den rechten Zinken spiegelbildlich. Schwarze Stifte kommen wieder in Loch 1, 2, 3 und 7, von hinten gezählt."), (
        "Add both short beams as on the left tine. The 5-hole beam goes onto 3 and 7, the 2-hole beam into 8 and 9 with the blue pin in 8.",
        "Sett på begge de korte bjelkene som på venstre gaffel. 5-hullsbjelken skal på 3 og 7, 2-hullsbjelken i 8 og 9 med den blå pinnen i 8.",
        "Поставьте обе короткие балки, как на левом зубце. Балка на 5 отверстий идёт на 3 и 7, балка на 2 отверстия в 8 и 9, синий штифт в 8.",
        "Setze beide kurzen Träger an wie beim linken Zinken. Der 5er-Träger kommt auf 3 und 7, der 2er-Träger in 8 und 9, der blaue Stift in 8.")))):
    tine, view = len(STEPS)+1, [-s, -0.8, 1]
    bar(9, 100*s, tine_y, fork_z+100)
    n = count()
    for dz in (20, 40, 60, 140):
        pin(90*s, tine_y, fork_z+dz)
    away((-60*s, 0, 0), n)
    stage(68, view, *words[0], tine)
    n = count()
    bar(2, 80*s, tine_y, fork_z+160)
    m = count()
    pin(90*s, tine_y, fork_z+160, across(-s), 43093)
    pin(90*s, tine_y, fork_z+180)
    if s < 0:
        away((50*s, 0, 0), m, picture='a')
        look([s, -0.8, 1])  # The pins go in from the far side of the main picture.
    away((-60*s, 0, 0), n)
    n = count()
    bar(5, 80*s, tine_y, fork_z+100)
    away((-60*s, 0, 0), n)
    stage(68, view, *words[1], tine)
for s, first, last in ((-1, base, (base + count())//2), (1, (base + count())//2, count())):
    away((90*s, 0, 0), first, last)
stage(68, [0.58, -0.57, 0.58],
      "Push the two free pins of each tine from outside into the foot of the carriage. Both tines lie level.",
      "Skyv de to ledige pinnene på hver gaffel utenfra inn i foten på gaffelrammen. Begge gaflene ligger vannrett.",
      "Снаружи вставьте два свободных штифта каждого зубца в лапку каретки. Оба зубца лежат горизонтально.",
      "Schiebe die zwei freien Stifte jedes Zinkens von außen in den Fuß des Gabelrahmens. Beide Zinken liegen waagerecht.", fork)
away((-100, 0, 0), forks)
again([1, -0.6, 1], close=80)
stage(69, [1, -0.6, 1],
      f"Hold the carriage at the front of the model, tines forward. Push its two right tan pins into the front holes of the two right links. Keep holding it, the left side is loose until steps {len(STEPS)+2} and {len(STEPS)+3}.",
      f"Hold gaffelrammen foran modellen med gaflene forover. Skyv de to høyre lysebrune pinnene inn i de fremste hullene i de to høyre stagene. Hold den fast, venstre side er løs til trinn {len(STEPS)+2} og {len(STEPS)+3}.",
      f"Держите каретку перед моделью зубцами вперёд. Вставьте два правых бежевых штифта в передние отверстия двух правых тяг. Придерживайте её, левая сторона свободна до шагов {len(STEPS)+2} и {len(STEPS)+3}.",
      f"Halte den Gabelrahmen vorn an das Modell, die Zinken nach vorn. Schiebe seine zwei rechten beigen Stifte in die vorderen Löcher der zwei rechten Stangen. Halte ihn weiter fest, die linke Seite ist bis Schritt {len(STEPS)+2} und {len(STEPS)+3} lose.")
arm(-1, free_y, 70, (
    "Turn the model around, left side towards you. Join a 13-hole and a 5-hole beam as on the right, overlapping by two holes. Push the rear hole onto the grey pin of the left tower and the front hole onto the lower tan pin.",
    "Snu modellen med venstre side mot deg. Fest en 13-hullsbjelke og en 5-hullsbjelke sammen som på høyre side, med to hull overlapp. Skyv det bakre hullet inn på den grå pinnen i venstre tårn og det fremste på den nedre lysebrune pinnen.",
    "Поверните модель левой стороной к себе. Соедините балки на 13 и на 5 отверстий, как справа, с перекрытием в два отверстия. Заднее отверстие наденьте на серый штифт левой стойки, переднее на нижний бежевый штифт.",
    "Drehe das Modell mit der linken Seite zu dir. Verbinde einen 13er- und einen 5er-Träger wie rechts, zwei Löcher überlappen. Schiebe das hintere Loch auf den grauen Stift am linken Turm und das vordere auf den unteren beigen Stift."))
arm(-1, lift_y, 71, (
    "Build the last link as on the right and push it onto the lift axle and the upper tan pin. From here the forks go about 30° down and 60° up. Stop before the carriage touches the red hubs or the links touch each other.",
    "Bygg det siste staget som på høyre side og skyv det inn på løfteakselen og den øvre lysebrune pinnen. Herfra går gaflene omtrent 30° ned og 60° opp. Stopp før gaffelrammen treffer de røde navene eller stagene treffer hverandre.",
    "Соберите последнюю тягу, как справа, и наденьте её на ось подъёма и верхний бежевый штифт. Отсюда вилы опускаются примерно на 30° и поднимаются на 60°. Остановитесь, прежде чем каретка коснётся красных ступиц или тяги коснутся друг друга.",
    "Baue die letzte Stange wie rechts und schiebe sie auf die Hubachse und den oberen beigen Stift. Von hier geht die Gabel etwa 30° nach unten und 60° nach oben. Halte an, bevor der Gabelrahmen die roten Naben berührt oder die Stangen einander berühren."), 72)

# Change the batteries: our own steps, with the fewest parts to take off. The EV3 comes out at the rear with its two
# long white panels. On the model it slides free there once the four red pins are out.
FINISHED, LAST = len(STEPS), len(STEPS)+6
EXTRA = [(FINISHED+1, ['Change the batteries', 'Bytt batterier', 'Замена батареек', 'Batterien wechseln'])]
OFF, GONE = {FINISHED+1, FINISHED+2, FINISHED+3}, []
LOCKS = [find(32054, 100*s, y, -360) for s in sides for y in (-60, -220)]
BRICK = [find(95646, 0, -140, -400), *(find(64681 if s < 0 else 64393, 100*s, -20, -400) for s in sides),
         *(find(2780, 90*s, y, -400) for s in sides for y in (-60, -100))]
GONE.append((FINISHED+3, LAST-1, LOCKS))
GONE.append((FINISHED+4, FINISHED+4, [n for n in range(1, count()+1) if n not in BRICK]))


def locks(eye):
    """The red pins drawn out, on each side in the picture that shows it."""
    crop(100)
    again([-eye[0], *eye[1:]], zoom=100)
    for s, pins, picture in ((-1, LOCKS[:2], ''), (1, LOCKS[2:], 'a')):
        PULL[f'{len(STEPS)+1:02}{picture}'] = [(pins, (90*s, 0, 0))]


DETAILS[FINISHED+1] = [([0.5, 0.8, -1], range(count()), count(), count())]
stage(71, [-0.4, -0.9, -1],
      "Follow these steps only to change AA batteries. The rechargeable battery is charged in the finished robot, from below. Switch off the EV3. Unplug cables A, B and C at the top. Lift the rear and unplug cable 4 below (small picture).",
      "Følg disse trinnene bare når du skal bytte AA-batterier. Det oppladbare batteriet lades i den ferdige roboten, nedenfra. Slå av EV3. Trekk ut kabel A, B og C øverst. Løft roboten bak, og trekk ut kabel 4 under (lite bilde).",
      "Эти шаги нужны только для замены батареек AA. Аккумулятор заряжается прямо в готовом роботе, снизу. Выключите EV3. Отсоедините сверху кабели A, B и C. Приподнимите робота сзади и отсоедините снизу кабель 4 (малый рисунок).",
      "Folge diesen Schritten nur, um AA-Batterien zu wechseln. Der Akku wird im fertigen Roboter von unten geladen. Schalte den EV3 aus. Ziehe oben die Kabel A, B und C ab. Hebe den Roboter hinten an und ziehe unten das Kabel 4 ab (kleines Bild).")
locks([-0.7, -0.45, -0.8])
stage(71, [-0.7, -0.45, -0.8],
      "Hold the EV3. Pull the two red pins out on each side. The white panels stay on.",
      "Hold EV3-klossen. Trekk ut de to røde pinnene på hver side. De hvite panelene blir sittende.",
      "Придерживайте блок EV3. С каждой стороны вытащите два красных штифта. Белые панели остаются на месте.",
      "Halte den EV3-Stein fest. Ziehe auf jeder Seite die zwei roten Stifte heraus. Die weißen Verkleidungen bleiben dran.")
PULL[f'{len(STEPS)+1:02}'] = [(BRICK, (0, 0, -130))]
stage(71, [-1, -0.5, -0.5],
      "Pull the EV3 straight back off the two blue pins at the top of the towers.",
      "Trekk EV3-klossen rett bakover av de to blå pinnene øverst i tårnene.",
      "Снимите блок EV3 прямо назад с двух синих штифтов наверху стоек.",
      "Ziehe den EV3-Stein gerade nach hinten von den zwei blauen Stiften oben an den Türmen.")
PULL[f'{len(STEPS)+1:02}'] = [(BRICK, (0, 0, 0))]
stage(71, [0.6, -0.5, 1],
      "Now the battery lid is free. Open it and put in six new AA batteries, or the rechargeable battery. Close it.",
      "Nå er batterilokket fritt. Åpne det, og sett i seks nye AA-batterier eller det oppladbare batteriet. Lukk igjen.",
      "Теперь крышка батарейного отсека свободна. Откройте её и вставьте шесть новых батареек AA или аккумулятор. Закройте отсек.",
      "Jetzt ist der Batteriedeckel frei. Öffne ihn und setze sechs neue AA-Batterien oder den Akku ein. Schließe das Fach.")
PULL[f'{len(STEPS)+1:02}'] = [(BRICK, (0, 0, -130))]
again([-0.38, -0.74, 0.55], zoom=60)
stage(71, behind,
      "Press the EV3 back onto the two blue pins, no cable may be pinched.",
      "Trykk EV3-klossen på de to blå pinnene igjen, ingen kabel må komme i klem.",
      "Снова прижмите блок EV3 к двум синим штифтам, не защемите кабели.",
      "Drücke den EV3-Stein wieder auf die zwei blauen Stifte und klemme kein Kabel ein.")
locks([-0.67, -0.57, -0.47])
look([-0.12, -1.1, -0.7], 0)
look([0.5, 0.8, -1], 0)
stage(71, [-0.67, -0.57, -0.47],
      "Push the four red pins in from outside. Plug the cables back in as in step 39.",
      "Skyv de fire røde pinnene inn utenfra. Sett i kablene igjen som i trinn 39.",
      "Вставьте снаружи четыре красных штифта. Подключите кабели, как в шаге 39.",
      "Schiebe die vier roten Stifte von außen hinein. Stecke die Kabel wieder an wie in Schritt 39.")
assert len(STEPS) == LAST


def SWEEP(step):
    """The lift from 30° below to 60° above the drawn position, for the check of the cables."""
    if step < 84:
        return []
    ends = [sum(len(done[3]) for done in STEPS[:n]) for n in range(LAST+1)]
    added = lambda *steps: [i for n in steps for i in range(ends[n-1]+1, ends[n]+1)]
    level, moves = (1, 0, 0, 0, 1, 0, 0, 0, 1), []

    def turned(angle, y):
        c, s = cos(radians(angle)), sin(radians(angle))
        return lambda at, m: ([at[0], y+c*(at[1]-y)-s*(at[2]-lift_z), lift_z+s*(at[1]-y)+c*(at[2]-lift_z)],
                              [*m[:3], *(c*a-s*b for a, b in zip(m[3:6], m[6:])), *(s*a+c*b for a, b in zip(m[3:6], m[6:]))])

    for angle in (-30, -15, 15, 30, 45, 60):
        (_, y, z), _ = turned(angle, lift_y)([0, lift_y, 80], level)
        moves += [(i, turned(angle, free_y)) for i in added(71, 83)]
        moves += [(i, turned(angle, lift_y)) for i in added(72, 84)]
        moves += [(i, lambda at, m, y=y, z=z: ([at[0], at[1]+y-lift_y, at[2]+z-80], m)) for i in added(*range(73, 81))]
    return moves


# Ways of the flat cables from the device to the EV3 with their first step, see cables.py.
LEADS = {
    "B": dict(cm=25, device=1, brick=240, ways=[
        (36, dict(ends="device", points=[(-60, -59, -230), (-70.9, -104.2, -221.7), (-70.2, -77.4, -270.1),
            (-107, -138.2, -270.1), (-90.1, -190.7, -276.8), (-112.1, -242.7, -245), (-150.6, -312.9, -256.5),
            (-61.9, -387.2, -297.9), (-30.1, -394, -364.8), (-29.6, -348.7, -377.3)],
            flat={2: (0.17, -0.41, -0.89), 3: (-0.4, -0.44, -0.8), 4: (-0.78, -0.2, -0.6), 5: (-0.62, 0.72, -0.32),
                  6: (-0.02, 0.54, -0.84), 7: (-0.81, 0.21, 0.55)},
            level=[[0.0, -1.0, 0.0], [0.0, 0.0, -1.0]],
            pulled=dict(points=[(-60, -59, -230), (-48.2, -60.8, -278.3), (-53.2, -76, -305.8),
                (-72.1, -97.7, -276.3), (-91.8, -116.9, -273.1), (-99.4, -149.5, -274.9), (-90.1, -190.7, -276.8),
                (-112.1, -242.7, -245), (-150.6, -312.9, -256.5), (-62, -387.2, -297.9), (-30.1, -394, -364.8),
                (-29.6, -348.7, -377.3)],
                flat={2: (0.79, -0.54, 0.3), 3: (0.72, -0.58, -0.38), 4: (0.42, -0.33, -0.85),
                      5: (0.31, -0.68, -0.67), 6: (-0.78, -0.2, -0.6), 7: (-0.62, 0.72, -0.32),
                      8: (-0.02, 0.54, -0.84), 9: (-0.81, 0.21, 0.55)}))),
        (39, dict(ends="device brick", points=[(-60, -59, -230), (-69, -105.4, -221.8), (-63.1, -66.6, -266.5),
            (-90.6, -150.8, -274.5), (-83.3, -191.9, -279.6), (-117.2, -260.1, -248.8), (-151, -301.5, -255.5),
            (-86, -354.9, -331.2), (-38.1, -221.3, -406.3), (-29, -270, -382)],
            flat={2: (0.17, -0.41, -0.89), 3: (-0.56, -0.44, -0.7), 4: (-0.71, -0.6, -0.37), 5: (-0.36, 0.91, -0.2),
                  6: (-0.18, 0.74, -0.65), 7: (0.21, -0.24, -0.95)})),
        (85, dict(ends="device", points=[(-60, -59, -230), (-73.6, -110.9, -228.7), (-64.3, -70.9, -265.8),
            (-93.2, -149.9, -274.1), (-93.7, -189.5, -275.9), (-110.6, -238.8, -241.7), (-137.5, -310, -242),
            (-53.4, -405.5, -323.9), (-29, -377.4, -379.5), (-27.8, -351.5, -402.2)],
            flat={2: (0.93, 0.03, -0.38), 3: (-0.25, -0.82, -0.51), 4: (-0.5, -0.83, -0.23), 5: (-0.62, 0.72, -0.32),
                  6: (-0.14, -0.53, -0.84), 7: (-0.77, -0.63, 0.06)},
            level=[[0.0, -1.0, 0.0], [0.0, 0.0, -1.0]])),
    ]),
    "C": dict(cm=25, device=2, brick=240, ways=[
        (36, dict(ends="device", points=[(60, -59, -230), (8, -74.5, -243.4), (78.6, -101, -271.7),
            (85.9, -187.6, -268.6), (84.3, -218.2, -270.3), (90.5, -250.5, -269.4), (107.1, -340.3, -263.6),
            (52.3, -421.7, -302.6), (-0.5, -401.2, -369.4), (-1, -345, -372)],
            flat={2: (0.38, 0.31, 0.87), 3: (-0.28, 0.81, 0.51), 4: (-0.31, -0.18, 0.94), 5: (-0.32, 0.33, 0.89),
                  6: (-0.12, -0.49, 0.86), 7: (-0.27, 0.62, 0.73)},
            level=[[0.0, -1.0, 0.0], [0.0, 0.0, -1.0]],
            pulled=dict(points=[(60, -59, -230), (60.2, 23.4, -272.2), (50.3, -82.5, -306.9), (73, -97.8, -273.9),
                (92.1, -142.1, -271.7), (84.6, -162.4, -263.6), (85.9, -187.6, -268.6), (84.3, -218.2, -270.3),
                (90.5, -250.5, -269.4), (107.1, -340.3, -263.6), (52.7, -421.7, -302.6), (-0.5, -401.2, -369.4),
                (-1, -345, -372)],
                flat={2: (0.51, -0.08, -0.86), 3: (0.37, -0.79, 0.48), 4: (0.16, 0.83, 0.53), 5: (0.42, 0.64, 0.64),
                      6: (-0.28, 0.81, 0.51), 7: (-0.31, -0.18, 0.94), 8: (-0.32, 0.33, 0.89),
                      9: (-0.12, -0.49, 0.86), 10: (-0.27, 0.62, 0.73)}))),
        (39, dict(ends="device brick", points=[(60, -59, -230), (8, -74.5, -243.4), (78.6, -101, -271.7),
            (85.9, -187.6, -268.6), (84.3, -218.2, -270.3), (90.5, -250.5, -269.4), (77.2, -312.9, -292.5),
            (37.6, -380, -325.3), (64, -342, -347.8), (-1, -270, -382)],
            flat={2: (0.23, 0.58, 0.79), 3: (-0.63, 0.1, 0.77), 4: (-0.81, 0.03, 0.59), 5: (-0.98, 0.17, 0.1),
                  6: (-0.8, 0.06, 0.6), 7: (0.03, 0.26, 0.96)})),
        (85, dict(ends="device", points=[(60, -59, -230), (-10.2, -60.9, -246.3), (81.2, -104.5, -275.5),
            (99.9, -196.3, -264.7), (98.9, -256.8, -271.4), (98.4, -270.2, -270.8), (97.5, -352.6, -268.4),
            (47.6, -414.3, -312.9), (11.4, -403.5, -370.5), (-31.2, -380.9, -428.9)],
            flat={2: (0.38, 0.31, 0.87), 3: (-0.28, 0.81, 0.51), 4: (-0.94, -0.1, 0.32), 5: (-0.79, -0.39, 0.47),
                  6: (-0.45, -0.85, 0.27), 7: (0.15, 0.42, 0.9)},
            level=[[0.0, -1.0, 0.0], [0.0, 0.0, -1.0]])),
    ]),
    "A": dict(cm=25, device=271, brick=240, by=1, ways=[
        (37, dict(ends="", points=[(-9.9, -46.9, 56.8), (-9.6, -51.4, 45.9), (-16.4, -68.4, -34),
            (-2.3, -69.9, -79.5), (-1.5, -83.3, -129.5), (-2.3, -98, -158.5), (-3.8, -121, -188.9),
            (2.8, -178.7, -245.2), (-2, -183.5, -263), (-0.8, -231.5, -280.8), (-3.4, -270.8, -312.1),
            (-27.9, -295.6, -335.7), (-70.9, -319.6, -350.3), (-83.4, -331.8, -354.2)],
            flat={2: (-0.04, -0.95, -0.31), 3: (-0.93, -0.29, 0.23), 4: (-0.68, 0.38, 0.63), 5: (-0.88, -0.21, 0.42),
                  6: (-0.78, -0.53, -0.33), 7: (-0.85, -0.47, -0.23), 8: (-0.91, 0.05, 0.41),
                  9: (-0.99, -0.13, -0.09), 10: (-0.42, 0.45, 0.79), 11: (-0.56, -0.49, 0.67)},
            level=[[0, -1, 0], [0.0, 0.0, -1.0]])),
        (39, dict(ends="brick", points=[(-6, -37.1, 50.6), (0.1, -40.5, 29.8), (-5.1, -41.7, -2.3),
            (-7.2, -40.9, -36.7), (-1.4, -81.9, -128.2), (-1.3, -103.9, -160.4), (-0.1, -119.3, -182.3),
            (1, -179.2, -247.3), (-1.7, -210.7, -279.1), (0.8, -233, -279.9), (-3.7, -271.3, -314),
            (-27.8, -296.5, -336.4), (-64.2, -274.1, -394.3), (-57, -270, -382)],
            flat={3: (0.89, -0.46, 0.01), 4: (-0.18, 0.16, 0.97), 5: (-0.74, -0.25, 0.62), 6: (-0.94, -0.09, 0.33),
                  7: (-0.67, 0.18, 0.72), 8: (-0.86, -0.5, 0.09), 9: (-0.98, 0.12, -0.14), 10: (-0.65, 0.41, 0.64),
                  11: (-0.87, -0.15, 0.47)},
            level=[[0, -1, 0], [0.0, 0.0, -1.0]], carry=[0, 140])),
        (65, dict(ends="device brick", points=[(0, -76.4, -25.2), (-20.1, -71.9, -4.2), (-5.8, -43.8, -6.8),
            (-8.2, -36.3, -35.4), (0.1, -83.1, -128.2), (-2, -101.6, -161.6), (-1.3, -119.7, -184.9),
            (0.7, -179.4, -246.1), (-3.3, -208.6, -280.6), (-0.7, -232.3, -280.5), (-2.6, -271.1, -313.2),
            (-25, -297.5, -335.3), (-63.1, -274.3, -392.8), (-57, -270, -382)],
            flat={2: (-0.7, -0.64, 0.31), 3: (-0.51, -0.04, 0.86), 4: (-0.87, 0.12, 0.47), 5: (-0.69, 0.25, 0.68),
                  6: (-0.72, -0.19, 0.66), 7: (-0.69, -0.43, -0.59), 8: (-0.98, 0.01, 0.18), 9: (-0.95, 0.32, 0.07),
                  10: (-0.57, 0.69, 0.45), 11: (-0.46, 0.24, 0.85)}, carry=[200, 0])),
        (85, dict(ends="device", points=[(0, -76.4, -25.2), (-8.4, -102.5, -10.7), (-5.9, -43.6, -7.2),
            (-7.3, -36.5, -36.4), (1.7, -76.2, -102.6), (-2.9, -104.7, -170.1), (-1.9, -112.2, -177.1),
            (-1.8, -163.2, -233.2), (-1.5, -192.1, -275.2), (-0.8, -231.5, -280.8), (-3.4, -270.8, -312.1),
            (-27.9, -295.6, -335.7), (-61.5, -303, -347.3), (-99.8, -307.2, -322.8)],
            flat={2: (-0.9, -0.43, -0.01), 3: (-0.77, -0.06, 0.63), 4: (-0.58, 0.33, 0.74), 5: (-0.87, -0.44, 0.21),
                  6: (-0.34, 0.37, 0.86), 7: (-0.39, -0.31, -0.87), 8: (-0.97, -0.23, 0.07), 9: (-1, 0.07, 0.02),
                  10: (-0.39, 0.63, 0.67)},
            level=[[0, -1, 0], [0.0, 0.0, -1.0]])),
    ]),
    "4": dict(cm=25, device=328, brick=240, by=1, ways=[
        (37, dict(ends="", points=[(-2.2, -441.7, -270.3), (3.6, -401.7, -273.1), (7.7, -384.6, -274.3),
            (28.2, -327.5, -275.2), (44, -295.8, -280.8), (57, -249.2, -275.6), (47, -219.1, -276.7),
            (40.7, -149.7, -277.2), (39.2, -121, -273.9), (40.7, -92.6, -272.9), (56.1, -20.6, -278.4),
            (58.2, 4.2, -282.5), (56.8, 26.2, -314), (58, 29.1, -357.7), (79.3, 28.9, -390.3)],
            flat={2: (-0.8, 0.22, 0.56), 3: (-0.55, -0.22, 0.81), 4: (0.02, 0.06, 1), 5: (-0.24, 0.86, 0.45),
                  6: (-0.01, -0.2, 0.98), 7: (0.53, 0.62, 0.58), 8: (0.47, -0.72, 0.5), 9: (0.39, -0.68, 0.62),
                  10: (0.53, 0.39, 0.75), 11: (0.43, -0.11, 0.9), 12: (0.38, 0.67, 0.65)},
            level=[[0, 0, 1], [0, 0, -1]])),
        (39, dict(ends="brick", points=[(-5.5, -427, -266.3), (-1.8, -419.8, -265.7), (15.1, -378.4, -271.3),
            (31.5, -338.4, -273.4), (51.3, -291.3, -274.1), (58, -250.5, -274.8), (47.3, -220.2, -276.1),
            (39, -154.2, -276.5), (42.8, -116, -277.8), (49.9, -71.6, -277.3), (55.8, -16.8, -276.4),
            (60, 6.1, -284.4), (59.6, 26.8, -319.1), (32.8, -3.4, -378.4), (57, -10, -382)],
            flat={2: (-0.9, 0.01, 0.45), 3: (-0.39, 0.4, 0.83), 4: (0.03, 0.03, 1), 5: (-0.24, 0.86, 0.45),
                  6: (0.18, -0.57, 0.8), 7: (-0.14, 0.69, 0.71), 8: (0.08, -0.19, 0.98), 9: (0.62, 0.4, 0.67),
                  10: (0.54, -0.37, 0.75), 11: (0.36, -0.14, 0.92), 12: (0.52, 0.2, 0.83)},
            level=[[0, 0, 1], [0.0, 0.0, -1.0]])),
        (65, dict(ends="device brick", points=[(0, -410, -232), (-6.5, -386.2, -228), (12, -370.4, -268.5),
            (28.1, -334.3, -274.4), (50.4, -291.9, -275.3), (56.7, -249.3, -276.7), (46.7, -219.7, -277.1),
            (43, -142.7, -277.4), (44.1, -113.3, -277.5), (52.9, -60.4, -277.3), (57.7, -12.6, -279.2),
            (60.2, 9.5, -287.7), (60.8, 19.5, -327.7), (35.2, -2.7, -381.4), (57, -10, -382)],
            flat={2: (0.65, 0.48, 0.6), 3: (-0.08, -0.16, 0.98), 4: (-0.01, 0.15, 0.99), 5: (-0.24, 0.69, 0.68),
                  6: (0.32, -0.62, 0.72), 7: (-0.31, -0.11, 0.94), 8: (0.01, -0.89, 0.45), 9: (0.2, 0.73, 0.65),
                  10: (0.57, -0.57, 0.6), 11: (0.43, -0.47, 0.77), 12: (0.41, -0.11, 0.9)}, carry=[200, 0])),
        (85, dict(ends="device", points=[(0, -410, -232), (-6.9, -386.3, -227), (13.1, -371.5, -269.6),
            (30.4, -329, -272.1), (54.3, -284.1, -269.3), (57.6, -240.1, -271.8), (47, -219.1, -276.7),
            (40.7, -149.7, -277.2), (43.1, -113.8, -276.7), (48.3, -76.2, -277.6), (56.3, -17.2, -276.4),
            (59, 11.2, -286.5), (56.8, 26.2, -314), (58, 29.1, -357.7), (79.3, 28.9, -390.3)],
            flat={2: (0.64, 0.3, 0.71), 3: (-0.04, 0.04, 1), 4: (0.03, 0.03, 1), 5: (-0.24, 0.86, 0.45),
                  6: (0.29, -0.69, 0.67), 7: (0.06, -0.54, 0.84), 8: (-0.02, -0.78, 0.63), 9: (0.6, 0.03, 0.8),
                  10: (0.07, -0.51, 0.86), 11: (-0.08, -0.56, 0.82)},
            level=[[0, -1, 0], [0, 0, -1]])),
    ]),
}
for port, step, since in (("B", 90, 39), ("C", 90, 39), ("A", 90, 65), ("4", 90, 65)):  # The same way again.
    LEADS[port]["ways"].append((step, dict(LEADS[port]["ways"])[since]))
