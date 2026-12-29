"""MR-B3AM by Kenneth R. Madsen. Transverse shafts run along X, the beam to be measured moves along Z.

The gears and the motor tower face -X, the EV3 stands on the +X side and the tray lies at -Z.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import *

STEPS = []
# The booklet shows the robot from these corners.
GEARS, OPEN, BACK, REAR = [-1,-.75,-1], [1,-.75,-1], [-1,-.75,1], [1,-.75,1]
EYE = GEARS
FOCUS, DETAILS, PULL, ARROWS, ZOOM, POSE, PARKED, CABLES = {}, {}, {}, {}, {}, {}, {}, {}  # See bonus.py.
SHA256 = "96b8605bc308282daceecce0db12d263f09e4f75ef6502948e529fef7476d041"
SITE = dict(title='MR-B3AM', designer='Kenneth R. Madsen', cables={'25 cm': 2}, ports={
    'A': ['medium motor, feed rollers', 'mellomstor motor, matevalser', 'средний мотор, подающие ролики', 'mittlerer Motor, Einzugsrollen'],
    '3': ['colour sensor', 'fargesensor', 'датчик цвета', 'Farbsensor']})
sides = (-1, 1)
beam = {2: 60483, 3: 32523, 5: 32316, 7: 32524, 9: 40490, 11: 32525, 13: 41239, 15: 32278}
tan = 19
WAY = 0,0,0
BOX, MORE = 'box', 'more'
unit = None  # Step that began the unit on the table.
docked = ()  # The #n of the last unit that dock() moved.
drive, slot = [], []  # The #n of the gears to look at (p. 56) and of all that a measured beam passes (p. 88).


def stage(first, last, eye, caption, table=False):
    """Pages of the booklet, camera side and one line of text per language.

    On the table only the unit in work is drawn, with table=BOX only the parts of this step,
    as in the small yellow box of the booklet. table=MORE goes on with the parts in the box.
    """
    global rows, unit
    rows = []
    STEPS.append((first, last, caption.strip().split('\n'), rows, eye))
    n = len(STEPS)
    unit = table and (unit or n)
    if table:
        FOCUS[n] = {BOX: n, MORE: FOCUS.get(n-1)}.get(table, unit)
    way()


def label():
    return f'{len(STEPS):02}'


def count():
    return sum(len(step[3]) for step in STEPS)


def way(x=0, y=0, z=0):
    """Draw the next parts of this step pulled back by this much."""
    global WAY
    WAY = x,y,z


def pulled():
    return PULL.setdefault(label(), [])


def apart(*moves):
    """Pull parts of this step apart. Moves name them from 1 on in this step."""
    base = count()-len(rows)
    pulled().extend(([base+i for i in ids], vector) for ids,vector in moves)


def dock(x=0, y=0, z=0):
    """The unit from the table goes in now. Draw it in full colour and pulled back.

    It keeps its colour in the steps after it, as long as they call dock() too.
    """
    global docked
    if start := FOCUS.get(len(STEPS)-1):
        docked = range(1+sum(len(step[3]) for step in STEPS[:start-1]), count()+1)
    pulled().append((docked, (x,y,z)))


def show(parts):
    """Give earlier parts their full colour in this step, in their place."""
    pulled().append((parts, (0,0,0)))


def arrow(*points):
    ARROWS.setdefault(label(), []).append(points)


def pose(parts, move):
    """Draw parts of this step in another place, see POSE in bonus.py."""
    POSE.setdefault(label(), []).append((parts, move))


def second(eye, *moves, zoom=0, alone=False):
    """A small picture of this step from another side. moves are (parts, vector) as in PULL, parts as #n.

    It shows what the main picture shows in pale, or with alone=True only the parts of this step.
    """
    n, start = len(STEPS), FOCUS.get(len(STEPS), 1)
    base = count()-len(rows)
    DETAILS[n] = [(eye, range(base if alone else sum(len(step[3]) for step in STEPS[:start-1]), base), base, count())]
    PULL[label()+'a'] = list(moves)
    if zoom:
        ZOOM[label()+'a'] = zoom


def near(distance=150):
    """Frame the new parts with this much of the robot around them."""
    ZOOM[label()] = distance


def put(pid, col, x, y, z, code='xyz'):
    part(rows, pid, col, x, y, z, code)
    if any(WAY):
        pulled().append(([count()], WAY))


def pin(x, y, z, direction='xyz', pid=2780):
    put(pid, {2780:black, 6558:blue, 43093:blue, 32054:red}[pid], x, y, z, direction)


def bar(length, x, y, z, code='Yxz', color=black):
    put(beam[length], color, x, y, z, code)


def across(side):
    return 'xyz' if side > 0 else 'XyZ'


shafts = [(y, z) for y in (-80, -200) for z in (-60, 60)]

# Pages 2–10. The wall with the four tyres.
stage(2, 2, GEARS, """
Stand the long grey frame on its long side. Push three black pins down into the three holes between the two posts.
Still den lange grå rammen på langsiden. Skyv tre svarte pinner ned i de tre hullene mellom de to stolpene.
Поставьте длинную серую раму на длинную сторону. Вставьте сверху три чёрных штифта в три отверстия между двумя стойками.
Stelle den langen grauen Rahmen auf die lange Seite. Stecke drei schwarze Stifte von oben in die drei Löcher zwischen den zwei Pfosten.
""")
put(64178, grey, 40, -40, 0, 'yxZ')
way(y=-70)
for z in (-40, 0, 40):
    pin(40, -90, z, 'yxZ')

stage(3, 3, GEARS, """
Press the small grey frame onto the three pins, one of its long sides down.
Trykk den lille grå rammen på de tre pinnene med den ene langsiden ned.
Наденьте на три штифта малую серую раму длинной стороной вниз.
Drücke den kleinen grauen Rahmen mit einer langen Seite nach unten auf die drei Stifte.
""")
way(y=-70)
put(64179, grey, 40, -140, 0, 'yxZ')

stage(3, 3, GEARS, """
Push blue axle pins into the red blocks, cross end first. Press the blocks on top with round holes outside. Put a black pin in the middle.
Skyv blå akselpinner inn i de røde klossene, kryssenden først. Trykk klossene på toppen med runde hull ytterst. Sett en svart pinne i midten.
Вставьте синие осевые штифты в красные блоки крестовым концом. Закрепите блоки сверху круглыми отверстиями наружу. Вставьте чёрный штифт посередине.
Stecke blaue Achsstifte in die roten Blöcke, Kreuzende zuerst. Drücke die Blöcke oben auf, runde Löcher außen. Stecke einen schwarzen Stift in die Mitte.
""")
way(y=-60)
pin(40, -190, 0, 'yxZ')
for s in sides:
    way(y=-60)
    pin(40, -190, s*40, 'Yxz', 43093)
    way(y=-115)
    put(6536, red, 40, -200, s*40, 'yzx' if s>0 else 'yZX')


def edge(s):
    """Beam on one side of the wall, pp. 4 and 6."""
    way(z=60*s)
    pin(40, -160, s*70, 'zyX')
    pin(40, -120, 80*s, 'zyX' if s>0 else 'Zyx', 6558)
    way(z=130*s)
    bar(5, 40, -140, 80*s, 'Xzy')
    way(z=190*s)
    pin(40, -100, s*90, 'zyX')


def arm(s):
    """Red block with a short arm that guides the measured beam, pp. 5 and 7."""
    way(z=80*s)
    put(42003, red, 40, -120, s*100)
    way(-60, 0, 80*s)
    put(32062, red, 30, -140, s*100)
    way(-110, 0, 80*s)
    bar(2, 20, -140, s*100, 'Yxz' if s>0 else 'yxZ')
    slot.append(count())


stage(4, 4, GEARS, """
On the right, put a black pin at the top. Insert a long blue pin below, short end first. Press on the 5L beam with a black pin at the bottom.
På høyre side setter du en svart pinne øverst. Sett inn en lang blå pinne nederst, kort ende først. Trykk på 5L-bjelken med svart pinne nederst.
Справа вставьте чёрный штифт сверху. Снизу вставьте длинный синий штифт коротким концом. Наденьте балку 5L с чёрным штифтом внизу.
Setze rechts oben einen schwarzen Stift ein. Stecke unten einen langen blauen Stift ein, kurzes Ende zuerst. Drücke den 5L-Träger mit dem schwarzen Stift unten auf.
""")
edge(-1)

stage(5, 5, [-1,-.65,-.45], """
Push the red 2L axle through the block. Fit the short beam with its round hole away from the frame. Press the block onto both pins.
Skyv den røde 2L-akselen gjennom klossen. Sett på den korte bjelken med det runde hullet bort fra rammen. Trykk klossen på begge pinnene.
Проденьте красную ось 2L через блок. Наденьте короткую балку круглым отверстием от рамы. Наденьте блок на оба штифта.
Schiebe die rote 2L-Achse durch den Block. Stecke den kurzen Träger auf, rundes Loch vom Rahmen weg. Drücke den Block auf beide Stifte.
""")
arm(-1)

stage(6, 6, GEARS, """
Do the same on the left side. Black pin at the top, long blue pin at the bottom, short end first. Press on the 5L beam with a black pin in its lowest hole.
Gjør det samme på venstre side. Svart pinne øverst, lang blå pinne nederst, den korte enden først. Trykk på 5L-bjelken med en svart pinne i det nederste hullet.
Сделайте то же на левой стороне. Чёрный штифт вверху, длинный синий внизу, коротким концом. Наденьте балку 5L с чёрным штифтом в нижнем отверстии.
Mache dasselbe auf der linken Seite. Schwarzer Stift oben, langer blauer Stift unten, kurzes Ende zuerst. Drücke den 5L-Träger mit einem schwarzen Stift im untersten Loch auf.
""")
edge(1)

stage(7, 7, GEARS, """
Add the second red block with its axle and short black beam. Both short beams are on the same side of the wall, their free holes point outwards.
Sett på den andre røde klossen med aksel og kort svart bjelke. Begge de korte bjelkene er på samme side av veggen, og de frie hullene peker utover.
Установите второй красный блок с осью и короткой чёрной балкой. Обе короткие балки находятся с одной стороны стенки, их свободные отверстия смотрят наружу.
Setze den zweiten roten Block mit Achse und kurzem schwarzem Träger an. Beide kurzen Träger sind auf derselben Seite der Wand, ihre freien Löcher zeigen nach außen.
""")
arm(1)

stage(8, 8, OPEN, """
Turn the wall around. Push four 8L axles with stop through it: two through the red blocks, two through the long frame straight below. The stops touch the wall.
Snu veggen. Skyv fire 8L-aksler med stopp gjennom den: to gjennom de røde klossene og to gjennom den lange rammen rett under. Stoppene ligger inntil veggen.
Поверните стенку. Проденьте через неё четыре оси 8L с упором: две через красные блоки и две через длинную раму прямо под ними. Упоры прилегают к стенке.
Drehe die Wand um. Schiebe vier 8L-Achsen mit Anschlag hindurch: zwei durch die roten Blöcke und zwei durch den langen Rahmen gerade darunter. Die Anschläge liegen an der Wand an.
""")
way(x=175)
for y,z in shafts:
    put(55013, dark, -25, y, z)

stage(8, 8, GEARS, """
Turn the wall back. Slide a yellow half bush onto each axle, up to the wall.
Snu veggen tilbake. Skyv en gul halvbøssing på hver aksel, helt inn til veggen.
Поверните стенку обратно. На каждую ось наденьте жёлтую полувтулку вплотную к стенке.
Drehe die Wand zurück. Schiebe auf jede Achse eine gelbe Halbbuchse bis an die Wand.
""")
way(x=-190)
for y,z in shafts:
    put('32123b', yellow, 25, y, z, 'Zyx')

stage(9, 9, [-.25,-.6,-1], """
Pull a tyre onto each of the four rims. Slide a wheel onto each axle, up to the half bush. The open side of the rim faces away from the wall.
Trekk et dekk på hver av de fire felgene. Skyv et hjul på hver aksel, helt inn til halvbøssingen. Den åpne siden av felgen vender bort fra veggen.
Наденьте шины на четыре обода. На каждую ось наденьте колесо вплотную к полувтулке. Открытая сторона обода обращена от стенки.
Ziehe auf jede der vier Felgen einen Reifen. Schiebe auf jede Achse ein Rad bis an die Halbbuchse. Die offene Seite der Felge zeigt von der Wand weg.
""")
way(x=-230)
for y,z in shafts:
    put(56145, black, 0, y, z, 'zyX')
    put(44309, black, 0, y, z, 'Zyx')
    slot += [count()-1, count()]

stage(10, 10, GEARS, """
Slide a red bush and then a yellow half bush onto each axle, up to the wheel. All four wheels must turn easily.
Skyv en rød bøssing og så en gul halvbøssing på hver aksel, helt inn til hjulet. Alle fire hjulene skal gå lett rundt.
На каждую ось наденьте красную втулку, а затем жёлтую полувтулку вплотную к колесу. Все четыре колеса должны легко вращаться.
Schiebe auf jede Achse eine rote Buchse und dann eine gelbe Halbbuchse bis an das Rad. Alle vier Räder müssen sich leicht drehen.
""")
for y,z in shafts:
    way(x=-145)
    put(3713, red, -10, y, z, 'Zyx')
    way(x=-190)
    put('32123b', yellow, -25, y, z, 'Zyx')

# Pages 11–17. The wall that carries the gears.
stage(11, 11, GEARS, """
Build the second wall on the table. Push three long blue pins into the second long grey frame, into the three holes between the posts, short end first.
Bygg den andre veggen på bordet. Skyv tre lange blå pinner inn i den andre lange grå rammen, i de tre hullene mellom stolpene, med den korte enden først.
Соберите на столе вторую стенку. Во вторую длинную серую раму вставьте три длинных синих штифта в три отверстия между стойками, коротким концом.
Baue die zweite Wand auf dem Tisch. Stecke drei lange blaue Stifte in den zweiten langen grauen Rahmen, in die drei Löcher zwischen den Pfosten, kurzes Ende zuerst.
""", True)
put(64178, grey, -40, -40, 0, 'yxZ')
way(y=-80)
for z in (-40, 0, 40):
    pin(-40, -100, z, 'Yxz', 6558)

stage(12, 12, GEARS, """
Lay a 7L beam on the frame, pins through holes 2, 4 and 6. Press the second small grey frame on top.
Legg en 7L-bjelke på rammen med pinnene gjennom hull 2, 4 og 6. Trykk den andre lille grå rammen på toppen.
Положите на раму балку 7L, штифты проходят через отверстия 2, 4 и 6. Сверху наденьте вторую малую серую раму.
Lege einen 7L-Träger auf den Rahmen, die Stifte gehen durch Loch 2, 4 und 6. Drücke den zweiten kleinen grauen Rahmen darauf.
""", True)
way(y=-70)
bar(7, -40, -100, 0, 'xyz')
way(y=-120)
put(64179, grey, -40, -160, 0, 'yxZ')

stage(13, 13, GEARS, """
Push a long blue pin into the top middle hole, short end first. Put a black pin on each side. Press on a 5L beam.
Sett en lang blå pinne øverst i midten, kort ende først. Sett en svart pinne på hver side. Trykk på en 5L-bjelke.
Вверху по центру вставьте длинный синий штифт коротким концом. По бокам вставьте по чёрному. Наденьте балку 5L.
Stecke oben mittig einen langen blauen Stift ein, kurzes Ende zuerst. Setze daneben je einen schwarzen Stift. Drücke den 5L-Träger auf.
""", True)
way(y=-60)
for z in (-40, 0, 40):
    pin(-40, -220 if z==0 else -210, z, 'Yxz', 6558 if z==0 else 2780)
way(y=-130)
bar(5, -40, -220, 0, 'xyz')

stage(14, 14, [-1,-.6,-.15], """
Push eight black pins into this side. On each frame take the two holes beside the middle of the upper long side and the holes at the posts of the lower one.
Skyv åtte svarte pinner inn på denne siden. I den øvre langsiden av hver ramme bruker du de to hullene nærmest midten, i den nedre langsiden hullene ved stolpene.
Вставьте с этой стороны восемь чёрных штифтов. В верхней длинной стороне каждой рамы возьмите два отверстия у середины, в нижней отверстия у стоек.
Stecke acht schwarze Stifte in diese Seite. Nimm in der oberen langen Seite jedes Rahmens die zwei Löcher neben der Mitte, in der unteren die Löcher an den Pfosten.
""", True)
way(x=-90)
for s in sides:
    for y in (-200, -80):
        pin(-50, y, s*20)
    for y in (-120, 0):
        pin(-50, y, s*60)

stage(15, 15, [-1,-.6,-.25], """
Press a 3L beam onto each upper pair of pins. Press on two red 11L beams with holes 5 and 11 from the top.
Trykk en 3L-bjelke på hvert øvre par pinner. Trykk på to røde 11L-bjelker med hull 5 og 11, talt ovenfra.
На каждую верхнюю пару штифтов наденьте балку 3L. Две красные балки 11L наденьте отверстиями 5 и 11, считая сверху.
Drücke auf jedes obere Stiftpaar einen 3L-Träger. Drücke zwei rote 11L-Träger mit Loch 5 und 11 von oben auf.
""", True)
way(x=-90)
for y in (-200, -80):
    bar(3, -60, y, 0)
for s in sides:
    bar(11, -60, -100, s*60, 'zxy', red)

stage(16, 16, [-.55,-.6,-1], """
Slide the second wall onto the four wheel axles until it touches the half bushes. The axles come out through holes 1 and 7 of the red beams.
Skyv den andre veggen på de fire hjulakslene til den ligger inntil halvbøssingene. Akslene kommer ut gjennom hull 1 og 7 i de røde bjelkene.
Наденьте вторую стенку на четыре оси колёс вплотную к полувтулкам. Оси выходят через отверстия 1 и 7 красных балок.
Schiebe die zweite Wand auf die vier Radachsen, bis sie an den Halbbuchsen anliegt. Die Achsen kommen durch Loch 1 und 7 der roten Träger heraus.
""")
dock(x=-165)

stage(17, 17, [-1,-.6,-.5], """
Press a black gear with 36 teeth onto each axle, up to the red beam. Turn the wheels by hand, nothing may rub.
Trykk et svart tannhjul med 36 tenner på hver aksel, helt inn til den røde bjelken. Drei hjulene for hånd, ingenting skal gnisse.
На каждую ось наденьте чёрную шестерню с 36 зубьями вплотную к красной балке. Поверните колёса рукой, ничто не должно тереться.
Drücke auf jede Achse ein schwarzes Zahnrad mit 36 Zähnen bis an den roten Träger. Drehe die Räder von Hand, nichts darf schleifen.
""")
way(x=-120)
for y,z in shafts:
    put(32498, black, -80, y, z, 'Zyx')

# Pages 18 and 19. The base rail.
stage(18, 18, OPEN, """
Take a 15L beam. Push black pins into holes 5 and 9 from below, counted from one end.
Ta en 15L-bjelke. Skyv svarte pinner inn i hull 5 og 9 nedenfra, talt fra den ene enden.
Возьмите балку 15L. Вставьте снизу чёрные штифты в отверстия 5 и 9, считая от одного конца.
Nimm einen 15L-Träger. Stecke von unten schwarze Stifte in Loch 5 und 9, von einem Ende gezählt.
""", BOX)
bar(15, 20, -20, 0, 'zyX')
way(y=60)
for s in sides:
    pin(40*s, -10, 0, 'yxZ')

stage(18, 18, OPEN, """
Turn the robot around. Slide the beam through the lower windows of both walls, the end with hole 1 first. Press its two pins down into the middle of both frames.
Snu roboten. Skyv bjelken gjennom de nedre åpningene i begge veggene, enden med hull 1 først. Trykk de to pinnene ned midt i begge rammene.
Поверните робота. Проденьте балку через нижние окна обеих стенок концом с отверстием 1. Вставьте два её штифта в середину обеих рам.
Drehe den Roboter um. Schiebe den Träger durch die unteren Fenster beider Wände, das Ende mit Loch 1 zuerst. Drücke seine zwei Stifte in die Mitte beider Rahmen.
""")
rail = range(count()-2, count()+1)
show(rail)
pose(rail, lambda pos, m: ((pos[0]+290, pos[1]-26, pos[2]), m))
arrow((168,-46,0), (52,-46,0))
# Cut away the upper axles to see down through the lower windows.
PULL["20a"] = [(rail, (0,-39,0))]
DETAILS[20] = [([.3,-.4,-1], (0,48,*range(count()-3,count())), count(), count())]
ZOOM["20a"] = 65

stage(19, 19, GEARS, """
Join the two blocks with the grey 3L axles. Leave one hole free on one side. Push a black pin into each middle hole from above.
Koble klossene med de grå 3L-akslene. La ett hull stå fritt på én side. Sett en svart pinne i hvert midthull ovenfra.
Соедините блоки серыми осями 3L. Оставьте с одной стороны по одному делению оси. Вставьте сверху чёрные штифты в средние отверстия.
Verbinde die Blöcke mit den grauen 3L-Achsen. Lass auf einer Seite je ein Loch frei. Stecke von oben schwarze Stifte in die mittleren Löcher.
""", BOX)
for x in (-120, -100):
    way()
    put(32184, red, x, 0, 0, 'xZy')
    way(y=-60)
    pin(x, -10, 0, 'yxZ')
way(x=-90)
for s in sides:
    put(4519, grey, -120, 0, 20*s)

stage(19, 19, [-1,-.35,-.8], """
Turn the robot around. Press the red blocks from below into the last two holes of the 15L beam on the gear side. The axle ends point away from the robot.
Snu roboten. Trykk de røde klossene nedenfra inn i de to siste hullene i 15L-bjelken på tannhjulssiden. Akselendene peker bort fra roboten.
Поверните робота. Вставьте красные блоки снизу в два последних отверстия балки 15L со стороны шестерён. Концы осей смотрят от робота.
Drehe den Roboter um. Drücke die roten Blöcke von unten in die letzten zwei Löcher des 15L-Trägers auf der Zahnradseite. Die Achsenden zeigen vom Roboter weg.
""")
dock(y=80)

# Pages 20–25. The support of the tray and the tray.
stage(20, 20, GEARS, """
Lay the 3×5 L beam flat on the table. Push pins down into holes 1, 3 and 5 from the long end. Add one in the next hole on the short arm.
Legg 3×5-vinkelbjelken flatt på bordet. Skyv pinner ned i hull 1, 3 og 5 fra den lange enden. Sett én i neste hull på den korte armen.
Положите угловую балку 3×5 на стол. Вставьте сверху штифты в отверстия 1, 3 и 5 от длинного конца. Ещё один вставьте в соседнее отверстие короткого плеча.
Lege den 3×5-Winkelträger flach auf den Tisch. Stecke Stifte von oben in Loch 1, 3 und 5 vom langen Ende. Setze einen ins nächste Loch am kurzen Arm.
""", True)
put(32526, black, -40, 0, -120, 'Zyx')
way(y=-60)
for x,z in ((-40,-120),(0,-120),(40,-120),(40,-140)):
    pin(x, -10, z, 'yxZ')

stage(21, 21, GEARS, """
Push the ball pin down into the short arm’s end. Push two pins up at the corner and beside it. Join the cross holes with the red 2L axle.
Sett kulepinnen ovenfra i enden av den korte armen. Sett pinner nedenfra i hjørnet og nabohullet. Koble krysshullene med den røde 2L-akselen.
Вставьте штифт с шариком сверху в конец короткого плеча. Снизу вставьте штифты в угол и рядом. Соедините крестовые отверстия красной осью 2L.
Stecke den Kugelstift von oben ins Ende des kurzen Arms. Stecke von unten Stifte in die Ecke und daneben. Verbinde die Kreuzlöcher mit der roten 2L-Achse.
""", BOX)
put(32140, black, -40, -20, -140, 'XYz')
way(y=-50)
put(6628, black, -60, -30, -80, 'yxZ')
way(y=60)
for z in (-80,-100):
    pin(-40, -10, z, 'yxZ')
put(32062, red, -40, -10, -140, 'yxZ')
way(y=110)
bar(2, -40, 0, -140, 'XyZ')

stage(21, 21, GEARS, """
Press the last round hole of its long arm onto the pin at the end of the first L beam. The two pins next to it point down, the ball points up.
Trykk det siste runde hullet på den lange armen på pinnen i enden av den første vinkelbjelken. De to pinnene ved siden av peker ned, kulen peker opp.
Наденьте последнее круглое отверстие её длинного плеча на штифт на конце первой угловой балки. Два штифта рядом смотрят вниз, шар смотрит вверх.
Drücke das letzte runde Loch seines langen Arms auf den Stift am Ende des ersten Winkelträgers. Die zwei Stifte daneben zeigen nach unten, die Kugel zeigt nach oben.
""", True)
dock(y=-80)

stage(22, 22, REAR, """
Turn the unit around. Push a black pin from below into one end of the crossbar of a T beam. Press the T beam onto the three free pins.
Snu enheten. Skyv en svart pinne nedenfra inn i den ene enden av tverrstykket på en T-bjelke. Trykk T-bjelken på de tre ledige pinnene.
Поверните узел. Вставьте снизу чёрный штифт в один конец перекладины Т-образной балки. Наденьте балку на три свободных штифта.
Drehe die Einheit um. Stecke von unten einen schwarzen Stift in ein Ende des Querstücks eines T-Trägers. Drücke den T-Träger auf die drei freien Stifte.
""", True)
way(y=-110)
put(60484, black, 0, -20, -120, 'zYx')
way(y=-60)
pin(40, -10, -100, 'yxZ')

# The model has the tray swung down. Until page 27 it is drawn upright, as in the booklet.
swing = -57


def turn(angle):
    """Turn a drawn part around the tray axle."""
    def move(pos, m):
        a, y, z = radians(angle), pos[1]+20, pos[2]+180
        return (pos[0], -20 + y*cos(a) - z*sin(a), -180 + y*sin(a) + z*cos(a)), tilt(m, angle)
    return move


def tray(x, y, z, code):
    pos, m = turn(swing)((x, y, z), code)
    return *pos, m


stage(23, 23, GEARS, """
Build on the table. Push a 6L axle through the red fork. Leave one end a hole longer. Fit a yellow half bush on each side.
Bygg på bordet. Skyv en 6L-aksel gjennom den røde gaffelen. La den ene enden være ett hull lengre. Sett en gul halvbøssing på hver side.
Соберите на столе. Проденьте ось 6L через красную вилку. Один конец длиннее на одно отверстие. С обеих сторон наденьте по жёлтой полувтулке.
Baue auf dem Tisch. Schiebe die 6L-Achse durch die rote Gabel. Ein Ende ist ein Loch länger. Setze beidseits eine gelbe Halbbuchse auf.
""", BOX)
put(41678, red, *tray(0, -20, -180, 'xyz'))
tray_parts = range(count(), count()+1)


def upright():
    """Draw the tray parts of this and the earlier steps upright."""
    global tray_parts
    tray_parts = range(tray_parts[0], count()+1)
    pose([n for n in tray_parts if n not in flat], turn(-swing))


flat = []  # Parts of these steps that do not swing.
way(x=-130)
put(3706, black, *tray(-10, -20, -180, 'xyz'))
way(x=-210)
put('32123b', yellow, *tray(-25, -20, -180, 'Zyx'))
way(x=100)
put('32123b', yellow, *tray(25, -20, -180, 'Zyx'))
upright()

stage(23, 23, GEARS, """
Put a blue axle pin in each red block, cross end first from below. Slide both blocks along the axle to the half bushes.
Sett en blå akselpinne i hver røde kloss nedenfra, kryssenden først. Skyv klossene inn på akselen til halvbøssingene.
Вставьте снизу в каждый красный блок синий осевой штифт крестовым концом. Сдвиньте блоки по оси до полувтулок.
Stecke von unten je einen blauen Achsstift in die roten Blöcke, Kreuzende zuerst. Schiebe die Blöcke auf der Achse bis zu den Halbbuchsen.
""", MORE)
for s in sides:
    way(x=100*s)
    put(6536, red, 40*s, -20, -160, 'yZX')
    way(100*s, 60, 0)
    pin(40*s, -10, -160, 'Yxz', 43093)
    flat += [count()-1, count()]
upright()

stage(23, 23, GEARS, """
Press the two blue pins into the free end holes of the support: the short arm of the L beam and the 2L beam. The long axle end is on the side of the ball.
Trykk de to blå pinnene ned i de ledige endehullene på støtten: den korte armen på vinkelbjelken og 2L-bjelken. Den lange akselenden er på samme side som kulen.
Вставьте два синих штифта в свободные крайние отверстия опоры: в короткое плечо угловой балки и в балку 2L. Длинный конец оси находится со стороны шара.
Drücke die zwei blauen Stifte in die freien Endlöcher des Halters: in den kurzen Arm des Winkelträgers und in den 2L-Träger. Das lange Achsende liegt auf der Seite der Kugel.
""", True)
dock(y=-80)
upright()

stage(24, 24, REAR, """
Join the panels with two black pins, flat sides together. Push two pins down into the front holes, one per panel.
Koble panelene med to svarte pinner, flat side mot flat side. Skyv to pinner ned i hullene foran, én i hvert panel.
Соедините панели двумя чёрными штифтами плоскими сторонами друг к другу. Вставьте сверху по штифту в передние отверстия.
Verbinde die flachen Seiten der Verkleidungen mit zwei schwarzen Stiften. Stecke vorne je einen Stift von oben ein.
""", BOX)
put(64683, white, *tray(-10, 0, -220, 'ZxY'))
way(x=60)
for y in (-40,-80):
    pin(*tray(0, y, -220, 'xyz'))
way(x=125)
put(64391, white, *tray(10, 0, -220, 'zXY'))
for s in sides:
    way(125 if s>0 else 0, 0, 0)
    pin(*tray(10*s, -10, -200, 'yxZ'))
    way(0, -60, 0)
    pulled().append(([count()], WAY))
upright()

stage(24, 24, [1,.35,.8], """
Look at the unit from below. Press the tray from below onto the red fork. The smooth outside faces away from the support.
Se på enheten nedenfra. Trykk rampen nedenfra på den røde gaffelen. Den glatte utsiden vender bort fra støtten.
Посмотрите на узел снизу. Наденьте лоток снизу на красную вилку. Гладкая наружная сторона обращена от опоры.
Sieh dir die Einheit von unten an. Drücke die Rutsche von unten an die rote Gabel. Die glatte Außenseite zeigt vom Halter weg.
""", True)
upright()
dock(y=110)

stage(25, 25, GEARS, """
Put pins in holes 1, 3, 4 and 5 from the top. Press a 3L beam onto the top pair. Fit the red block below, cross hole down.
Sett pinner i hull 1, 3, 4 og 5 ovenfra. Trykk en 3L-bjelke på det øvre paret. Sett på den røde klossen nederst, krysshullet ned.
Вставьте штифты в отверстия 1, 3, 4 и 5 сверху. Наденьте балку 3L на верхнюю пару. Снизу наденьте красный блок крестовым отверстием вниз.
Stecke Stifte in Loch 1, 3, 4 und 5 von oben. Drücke einen 3L-Träger auf das obere Paar. Setze unten den roten Block auf, Kreuzloch unten.
""", BOX)
bar(5, *tray(-60, -80, -160, 'Xzy'))
way(z=-55)
for y in (-120,-80,-60,-40):
    pin(*tray(-60, y, -170, 'zyX'))
way(z=-120)
bar(3, *tray(-60, -100, -180, 'Xzy'))
put(42003, red, *tray(-60, -40, -180, 'xYZ'))
upright()

stage(25, 25, GEARS, """
Push the cross hole of the lever onto the long axle end. The 5L beam faces the ball pin, the lever points up like the tray.
Skyv krysshullet i armen på den lange akselenden. 5L-bjelken vender mot kulepinnen, og armen peker opp som rampen.
Наденьте рычаг крестовым отверстием на длинный конец оси. Балка 5L обращена к шаровому штифту, рычаг смотрит вверх, как и лоток.
Schiebe das Kreuzloch des Hebels auf das lange Achsende. Der 5L-Träger zeigt zum Kugelstift, der Hebel steht nach oben wie die Rutsche.
""", True)
upright()
dock(x=-80)

# Pages 26 and 27.
holder = range(sum(len(step[3]) for step in STEPS[:FOCUS[len(STEPS)]-1])+1, count()+1)
stage(26, 26, GEARS, """
Move the tray unit towards the robot, a little above the feet of the grey frames. Press its three pins down into the feet, two on the gear side and one on the other side.
Før rampen inn mot roboten, litt over føttene på de grå rammene. Trykk de tre pinnene ned i føttene, to på tannhjulssiden og én på den andre siden.
Подведите узел лотка к роботу чуть выше ножек серых рам. Вставьте три его штифта в ножки: два со стороны шестерён и один с другой стороны.
Führe die Rutsche an den Roboter heran, etwas über den Füßen der grauen Rahmen. Drücke ihre drei Stifte in die Füße, zwei auf der Zahnradseite und einen auf der anderen Seite.
""")
upright()
show(holder)
pose(holder, lambda pos, m: ((pos[0], pos[1]-34, pos[2]-110), m))
second([-.56,.62,-.56], (holder, (0,-38,0)), zoom=50)
POSE[label()+'a'] = POSE[label()][:1]
for x,z in ((-40,-80), (-40,-100), (40,-100)):
    arrow((x,-22,z-110), (x,-24,z-60), (x,-24,z-20), (x,-20,z-3), (x,-8,z))

stage(27, 27, GEARS, """
Swing the top of the tray towards the wheels until the lever rests on the ball pin (small picture). The tray must swing easily.
Sving toppen av rampen mot hjulene til armen hviler på kulepinnen (lite bilde). Rampen skal svinge lett.
Поверните верх лотка к колёсам, пока рычаг не ляжет на шаровой штифт (малый рисунок). Лоток должен легко поворачиваться.
Schwenke den oberen Teil der Rutsche zu den Rädern, bis der Hebel auf dem Kugelstift liegt (kleines Bild). Die Rutsche muss leicht schwenken.
""")
upright()
show(tray_parts)
for x in (-32, 32):
    arrow(*(turn(angle)((x, -125, -205), 'xyz')[0] for angle in range(0, -58, -8)))
second([-1,-.35,-.25], ([n for n in tray_parts if n not in flat], (0,0,0)))
DETAILS[len(STEPS)] = [(DETAILS[len(STEPS)][0][0], [n-1 for n in holder], count(), count())]

# Pages 28-33. The foot under the free end of the base rail.
stage(28, 28, OPEN, """
Set the robot aside. Put the red block and fork together, all four round holes on one side. Join them with a red 2L axle.
Sett roboten til side. Legg den røde klossen og gaffelen sammen, alle fire runde hull på samme side. Koble dem med en rød 2L-aksel.
Отставьте робота. Сложите красный блок с вилкой, все четыре круглых отверстия с одной стороны. Соедините их красной осью 2L.
Stelle den Roboter zur Seite. Lege den roten Block und die Gabel aneinander, alle vier runden Löcher auf einer Seite. Verbinde sie mit einer roten 2L-Achse.
""", True)
put(32291, red, 80, -60, -90, 'zYx')
put(41678, red, 80, -60, -90, 'zXY')
way(z=-80)
put(32062, red, 80, -60, -90, 'zyX')

stage(29, 29, OPEN, """
Push long blue pins into the two upper holes, short end first. Push black pins into the two lower holes.
Skyv lange blå pinner inn i de to øverste hullene med den korte enden først. Skyv svarte pinner inn i de to nederste hullene.
Вставьте в два верхних отверстия длинные синие штифты коротким концом. В два нижних вставьте чёрные штифты.
Stecke in die zwei oberen Löcher lange blaue Stifte, kurzes Ende zuerst. Stecke in die zwei unteren Löcher schwarze Stifte.
""", True)
way(x=80)
for z in (-80,-100):
    pin(100, -80, z, 'xyz', 6558)
    pin(90, -40, z)

stage(30, 30, OPEN, """
Press the 3×5 L beam on the left pins, short arm at the top pointing left. Fit the bent beam on the right pins in holes 5 and 7 from the top.
Sett 3×5-vinkelbjelken til venstre, kort arm øverst mot venstre. Sett den bøyde bjelken på pinnene til høyre med hull 5 og 7 ovenfra.
Слева наденьте угловую балку 3×5 коротким плечом вверху влево. Справа наденьте изогнутую балку отверстиями 5 и 7 сверху.
Setze links den Winkelträger 3×5 auf, kurzer Arm oben nach links. Stecke rechts den gebogenen Träger mit Loch 5 und 7 von oben auf.
""", True)
way(x=90)
put(32526, black, 100, 0, -100, 'ZxY')
put(32009, black, 100, 0, -80, 'zxy')

stage(31, 31, OPEN, """
Push a black pin into the end hole of the short arm. Push a blue axle pin into the cross hole at the top, cross end first.
Skyv en svart pinne inn i endehullet på den korte armen. Skyv en blå akselpinne inn i krysshullet øverst med kryssenden først.
Вставьте чёрный штифт в крайнее отверстие короткого плеча. В верхнее крестовое отверстие вставьте синий осевой штифт крестовым концом.
Stecke einen schwarzen Stift in das Endloch des kurzen Arms. Stecke einen blauen Achsstift in das Kreuzloch oben, Kreuzende zuerst.
""", True)
way(x=70)
pin(110, -160, -80, 'XyZ', 43093)
pin(110, -80, -140)

stage(31, 31, BACK, """
Turn the unit round. Push two long blue pins through the round holes at the end of the bent foot, long end first. Centre both pins.
Snu delen. Skyv to lange blå pinner gjennom de runde hullene i enden av den bøyde foten, lang ende først. Sentrer begge pinnene.
Поверните узел. Проденьте два длинных синих штифта длинным концом через круглые отверстия на конце изогнутой опоры. Выровняйте их по центру.
Drehe das Teil um. Schiebe zwei lange blaue Stifte durch die runden Löcher am Ende des gebogenen Fußes, langes Ende zuerst. Richte beide mittig aus.
""", True)
way(x=-80)
for z in (-20,-40):
    pin(100, 0, z, 'xyz', 6558)

stage(32, 32, BACK, """
Push a blue axle pin into each red block from above, cross end first. Press the blocks onto the long pins from both sides.
Skyv en blå akselpinne ned i hver rød kloss, kryssenden først. Trykk klossene på de lange pinnene fra hver sin side.
Вставьте сверху в каждый красный блок по синему осевому штифту крестовым концом. Наденьте блоки с двух сторон на длинные штифты.
Stecke von oben je einen blauen Achsstift in die roten Blöcke, Kreuzende zuerst. Drücke die Blöcke von beiden Seiten auf die langen Stifte.
""", True)
for x,s in ((80,-1),(120,1)):
    way(x=70*s)
    put(42003, red, x, 0, -20, 'yZX')
    way(70*s, -60, 0)
    pin(x, -10, 0, 'yxZ', 43093)

stage(33, 33, OPEN, """
Turn the robot around. Press the two upright blue pins of the foot from below into holes 3 and 5 of the 15L beam, counted from its free end.
Snu roboten. Trykk de to loddrette blå pinnene på foten nedenfra inn i hull 3 og 5 i 15L-bjelken, talt fra den frie enden.
Поверните робота. Вставьте два вертикальных синих штифта ноги снизу в отверстия 3 и 5 балки 15L, считая от её свободного конца.
Drehe den Roboter um. Drücke die zwei senkrechten blauen Stifte des Fußes von unten in Loch 3 und 5 des 15L-Trägers, vom freien Ende gezählt.
""")
dock(y=90)

# Pages 34–42. The frame with the colour sensor.
stage(34, 34, OPEN, """
Build the sensor frame on the table. Lay the grey block flat. Put black pins into both top holes and the middle side hole.
Bygg sensorrammen på bordet. Legg den grå klossen flatt. Sett svarte pinner i begge hullene oppå og midthullet på siden.
Соберите раму датчика на столе. Положите серый блок плашмя. Вставьте чёрные штифты в оба отверстия сверху и в среднее сбоку.
Baue den Sensorrahmen auf dem Tisch. Lege den grauen Block flach hin. Setze schwarze Stifte in beide Löcher oben und seitlich in die Mitte.
""", True)
put(48989, grey, 60, -80, 0, 'yzx')
way(y=-60)
for z in (-20,20):
    pin(60, -90, z, 'yxZ')
way(x=70)
pin(70, -80, 0)

stage(35, 35, OPEN, """
Press a grey block onto the upright pins. Fit the T beam across this block with its middle hole on the black pin.
Trykk en grå kloss på de loddrette pinnene. Sett T-bjelken på tvers av klossen med midthullet på den svarte pinnen.
Наденьте серый блок на вертикальные штифты. Поставьте Т-балку перекладиной на блок, средним отверстием на чёрный штифт.
Drücke einen grauen Block auf die senkrechten Stifte. Setze den T-Träger quer auf den Block, das mittlere Loch auf den schwarzen Stift.
""", True)
put(48989, grey, 60, -100, 0, 'yzx')
way(x=100)
put(60484, black, 80, -60, 0, 'ZxY')
DETAILS[44] = [(GEARS, range(count()-6,count()-2), count()-2, count()-1)]
PULL['44a'] = [([count()-1],(0,-70,0))]

stage(36, 36, OPEN, """
Fit grey tubes to the lower pins. Insert the long blue pin in the centre of the crossbar, long end first. Put a black pin at the bottom.
Sett grå rør på de nederste pinnene. Sett den lange blå pinnen midt i tverrbjelken, lang ende først. Sett en svart pinne nederst.
Наденьте серые трубки на нижние штифты. Вставьте длинный синий штифт в центр перекладины длинным концом. Внизу вставьте чёрный штифт.
Stecke graue Röhrchen auf die unteren Stifte. Stecke den langen blauen Stift mittig in den Querarm, langes Ende zuerst. Setze unten einen schwarzen Stift ein.
""", True)
way(x=105)
for z in (-20,20):
    put(62462, grey, 90, -80, z)
pin(80, -100, 0, 'XyZ', 6558)
way(x=45)
pin(90, -60, 0)

stage(37, 37, OPEN, """
Build two equal crossbars: a red joiner with a grey 3L axle in each end. Press the middle holes of the joiners onto the blue and the lower black pin.
Bygg to like tverrstenger: en rød kobling med en grå 3L-aksel i hver ende. Trykk midthullene i koblingene på den blå og den nederste svarte pinnen.
Соберите две одинаковые поперечины: красный соединитель с серой осью 3L в каждом конце. Наденьте соединители средними отверстиями на синий и нижний чёрный штифты.
Baue zwei gleiche Querstangen: einen roten Verbinder mit einer grauen 3L-Achse in jedem Ende. Drücke die Mittellöcher der Verbinder auf den blauen und den unteren schwarzen Stift.
""", True)
for y in (-100, -60):
    way(x=70)
    put(32034, red, 100, y, 0)
    for s in sides:
        way(70, 0, 80*s)
        put(4519, grey, 100, y, 40*s, 'zyX')

stage(38, 38, OPEN, """
Slide the first double-bent beam onto the right axle ends with holes 5 and 7 from the top. Its foot points towards you. Push a red block onto the axle ends behind it.
Skyv den første dobbeltbøyde bjelken på de høyre akselendene med hull 5 og 7, talt ovenfra. Foten peker mot deg. Skyv en rød kloss på akselendene bak den.
Наденьте первую дважды изогнутую балку на правые концы осей отверстиями 5 и 7, считая сверху. Её нога смотрит на вас. За ней наденьте на концы осей красный блок.
Schiebe den ersten doppelt gebogenen Träger mit Loch 5 und 7 von oben auf die rechten Achsenden. Sein Fuß zeigt zu dir. Schiebe dahinter einen roten Block auf die Achsenden.
""", True)
way(z=75)
put(32009, black, 100, -20, 40, 'xZy')
way(z=145)
put(32184, red, 100, -80, 60, 'zyX')

stage(38, 38, OPEN, """
Push a red 2L axle halfway into each end of another red joiner. Push one of them into the cross hole at the toe.
Skyv en rød 2L-aksel halvveis inn i hver ende av en rød kobling til. Skyv den ene inn i krysshullet ytterst på foten.
В каждый конец ещё одного красного соединителя вставьте до половины красную ось 2L. Одну из них вставьте в крестовое отверстие на конце ноги.
Stecke in jedes Ende eines weiteren roten Verbinders halb eine rote 2L-Achse. Stecke eine davon in das Kreuzloch an der Fußspitze.
""", True)
way(z=-110)
put(32034, red, 180, -20, 0, 'yxZ')
way(z=-60)
put(32062, red, 180, -20, 30, 'zyX')
way(z=-160)
put(32062, red, 180, -20, -30, 'zyX')
near(130)

stage(39, 39, GEARS, """
Push two grey 5L axles through the outer holes of a red block. Behind the block they stick out one hole.
Skyv to grå 5L-aksler gjennom de ytre hullene i en rød kloss. Bak klossen stikker de ut ett hull.
Проденьте две серые оси 5L через крайние отверстия красного блока. Сзади блока они выступают на одно отверстие.
Schiebe zwei graue 5L-Achsen durch die äußeren Löcher eines roten Blocks. Hinter dem Block stehen sie ein Loch heraus.
""", BOX)
put(32184, red, 80, -180, 20, 'zxy')
way(z=-100)
for x in (60,100):
    put(32073, grey, x, -180, 0, 'zyX')

stage(39, 39, GEARS, """
Fit the bracket by its middle hole on one axle and the red bush on the other. Turn the lens to the bush. Fit the red block over both.
Sett festet med midthullet på den ene akselen og den røde bøssingen på den andre. Vend linsen mot bøssingen. Sett den røde klossen på begge.
На одну ось наденьте крепление средним отверстием, на другую красную втулку. Поверните линзу к втулке. На обе оси наденьте красный блок.
Stecke den Halter mit dem Mittelloch auf eine Achse und die rote Buchse auf die andere. Drehe die Linse zur Buchse. Setze den roten Block auf beide.
""", MORE)
way(z=-85)
put(95650, white, 100, -180, 0, 'zYx')
put(3713, red, 60, -180, 0)
way(z=-150)
put(32184, red, 80, -180, -20, 'zxy')

stage(39, 39, GEARS, """
Push black pins down into the blocks. Put a pin in each red elbow. Fit the elbows beside the lens, pins facing the same way as the lens.
Sett svarte pinner ovenfra i klossene. Sett en pinne i hvert røde vinkelstykke. Sett dem ved linsen, pinnene samme vei som linsen.
Вставьте чёрные штифты сверху в блоки. Вставьте по штифту в красные уголки. Наденьте уголки у линзы, штифты смотрят туда же, куда линза.
Stecke schwarze Stifte von oben in die Blöcke. Setze je einen Stift in die roten Winkel. Stecke die Winkel neben der Linse auf, Stifte in Blickrichtung der Linse.
""", MORE)
for s in sides:
    way(y=-60)
    pin(80, -190, 20*s, 'yxZ')
    way(z=70*s)
    put(32013, red, 60, -180, 60*s, across(s))
    way(-60, 0, 70*s)
    pin(50, -180, 60*s)

stage(39, 39, OPEN, """
Turn the sensor so that its socket faces you. Push the free axle end into the cross hole at the top of the double-bent beam.
Snu sensoren så kontakten vender mot deg. Skyv den ledige akselenden inn i krysshullet øverst i den dobbeltbøyde bjelken.
Поверните датчик разъёмом к себе. Вставьте свободный конец оси в крестовое отверстие вверху дважды изогнутой балки.
Drehe den Sensor so, dass seine Buchse zu dir zeigt. Schiebe das freie Achsende in das Kreuzloch oben im doppelt gebogenen Träger.
""", True)
dock(z=-110)

stage(40, 40, OPEN, """
Slide the second double-bent beam onto the four axle ends on the left, foot towards you. Lock it with a red block on the two grey 3L axles.
Skyv den andre dobbeltbøyde bjelken på de fire akselendene til venstre, med foten mot deg. Lås den med en rød kloss på de to grå 3L-akslene.
Наденьте вторую дважды изогнутую балку на четыре конца осей слева, ногой к себе. Закрепите её красным блоком на двух серых осях 3L.
Schiebe den zweiten doppelt gebogenen Träger auf die vier Achsenden links, den Fuß zu dir. Sichere ihn mit einem roten Block auf den zwei grauen 3L-Achsen.
""", True)
way(z=-90)
put(32009, black, 100, -20, -40, 'xZy')
way(z=-160)
put(32184, red, 100, -80, -60, 'zyX')

stage(41, 41, OPEN, """
Push black pins into both grey tubes and into the middle holes of both red blocks.
Skyv svarte pinner inn i begge de grå rørene og i midthullene i begge de røde klossene.
Вставьте чёрные штифты в обе серые трубки и в средние отверстия обоих красных блоков.
Stecke schwarze Stifte in beide graue Rohre und in die Mittellöcher beider roter Blöcke.
""", True)
way(x=70)
for z in (-60,-20,20,60):
    pin(110, -80, z)

stage(42, 42, [1,-.4,-.8], """
Fit the sensor frame to the wall. The elbow pins go in the top corners. The grey pins go in the four middle holes where the frames meet.
Fest sensorrammen til veggen. Pinnene i vinkelstykkene går i de øvre hjørnene. De grå går i de fire midthullene der rammene møtes.
Прикрепите раму датчика к стенке. Штифты уголков входят в верхние углы. Серые штифты входят в четыре средних отверстия на стыке рам.
Drücke den Sensorrahmen auf die Wand. Die Stifte der Winkel kommen oben in die Ecken. Die grauen kommen in die vier mittleren Löcher am Rahmenstoß.
""")
dock(x=130)

# Pages 43 and 44.
stage(43, 43, OPEN, """
Press a 9L beam with holes 1 and 2 onto the long blue pins of the foot. The four black pins of the sensor frame go in too.
Trykk en 9L-bjelke med hull 1 og 2 på de lange blå pinnene på foten. De fire svarte pinnene på sensorrammen går også inn.
Наденьте балку 9L отверстиями 1 и 2 на длинные синие штифты ноги. Четыре чёрных штифта рамы датчика тоже входят в неё.
Drücke einen 9L-Träger mit Loch 1 und 2 auf die langen blauen Stifte des Fußes. Die vier schwarzen Stifte des Sensorrahmens gehen ebenfalls hinein.
""")
way(x=90)
bar(9, 120, -80, -20)

stage(44, 44, OPEN, """
Insert both blue pins from above, short ends first. Use the centre of the T and the next hole in the stem. Fit a 3L beam and a black pin in its free hole.
Sett begge blå pinner inn ovenfra, kort ende først. Bruk midten av T-en og neste hull i stammen. Sett på en 3L-bjelke og en svart pinne i det ledige hullet.
Вставьте оба синих штифта сверху коротким концом. Используйте центр буквы Т и следующее отверстие ножки. Наденьте балку 3L и вставьте в свободное отверстие чёрный штифт.
Stecke die blauen Stifte von oben ein, kurzes Ende zuerst. Nimm die Mitte des T und das nächste Loch im Steg. Setze den 3L-Träger auf und einen schwarzen Stift ins freie Loch.
""", BOX)
put(60484, black, 40, -200, 0, 'Zyx')
way(y=-55)
for x in (60,80):
    pin(x, -220, 0, 'Yxz', 6558)
way(y=-120)
bar(3, 60, -220, 0, 'zyX')
way(y=-175)
pin(40, -230, 0, 'yxZ')

stage(44, 44, OPEN, """
Press the last three holes of a 7L beam onto the three pins. Its long end points away from the crossbar.
Trykk de tre siste hullene i en 7L-bjelke på de tre pinnene. Den lange enden peker bort fra tverrstykket.
Наденьте балку 7L тремя крайними отверстиями на три штифта. Её длинный конец смотрит от перекладины.
Drücke die letzten drei Löcher eines 7L-Trägers auf die drei Stifte. Sein langes Ende zeigt vom Querstück weg.
""", MORE)
way(y=-70)
bar(7, 20, -240, 0, 'zyX')

stage(44, 44, OPEN, """
Press the bridge down onto the robot. The T beam sits on the black pins of the wall and the sensor, the long beam on the blue pin of the other wall.
Trykk broen ned på roboten. T-bjelken sitter på de svarte pinnene på veggen og sensoren, den lange bjelken på den blå pinnen på den andre veggen.
Наденьте мостик сверху на робота. Т-образная балка садится на чёрные штифты стенки и датчика, длинная балка на синий штифт другой стенки.
Drücke die Brücke von oben auf den Roboter. Der T-Träger sitzt auf den schwarzen Stiften der Wand und des Sensors, der lange Träger auf dem blauen Stift der anderen Wand.
""")
dock(y=-90)

# Pages 45–52. The motor tower. Its holes are counted from the top.
stage(45, 45, GEARS, """
Build the tower on the table. Put four black pins around the red hub of the medium motor and two on each side near the front.
Bygg tårnet på bordet. Sett fire svarte pinner rundt det røde navet på den mellomstore motoren og to på hver side nær fronten.
Соберите башню на столе. Вставьте четыре чёрных штифта вокруг красной ступицы среднего мотора и по два с боков у переднего края.
Baue den Turm auf dem Tisch. Setze vier schwarze Stifte um die rote Nabe des mittleren Motors und je zwei seitlich nahe der Vorderkante.
""", True)
put(99455, white, -110, -280, 0, 'zYx')
for s in sides:
    way(z=60*s)
    pin(-100, -300, 30*s, 'zyX')
    pin(-100, -260, 30*s, 'zyX')
    way(x=-65)
    pin(-110, -280, 20*s)
    pin(-110, -280+20*s, 0)

stage(46, 46, GEARS, """
Push a black pin into hole 10 of a 13L beam from the back, counted from the top. Press the beam with holes 1 and 3 onto the two pins on this side of the motor.
Skyv en svart pinne inn i hull 10 i en 13L-bjelke bakfra, talt ovenfra. Trykk bjelken med hull 1 og 3 på de to pinnene på denne siden av motoren.
Вставьте сзади чёрный штифт в отверстие 10 балки 13L, считая сверху. Наденьте балку отверстиями 1 и 3 на два штифта с этой стороны мотора.
Stecke von hinten einen schwarzen Stift in Loch 10 eines 13L-Trägers, von oben gezählt. Drücke den Träger mit Loch 1 und 3 auf die zwei Stifte auf dieser Seite des Motors.
""", True)
way(z=-80)
bar(13, -100, -180, -40, 'Xzy')
way()
pin(-100, -120, -30, 'zyX')

stage(46, 46, [-1,-.8,-.3], """
Make two on the table. Slide the grey 7L axle flush with the back of the block. Insert a blue axle pin at the other end, cross end first.
Lag to på bordet. Skyv den grå 7L-akselen i flukt med baksiden av klossen. Sett en blå akselpinne i motsatt ende, kryssenden først.
Соберите на столе две детали. Вставьте серую ось 7L вровень с обратной стороной блока. С другого конца вставьте синий осевой штифт крестовым концом.
Baue zwei auf dem Tisch. Schiebe die graue 7L-Achse bündig zur Rückseite des Blocks. Setze am anderen Ende einen blauen Achsstift ein, Kreuzende zuerst.
""", BOX)


def long_axle(y):
    way(z=70)
    put(44294, grey, -100, y, 0, 'zyX')
    pin(-100, y-40, -50, 'Zyx', 43093)
    way()
    put(32184, red, -100, y-20, -60, 'zyX')


for y in (-180,-60):
    long_axle(y)

stage(46, 46, GEARS, """
Push both axles through the 13L beam, through holes 7 and 13. The blue pins above them go into holes 5 and 11.
Skyv begge akslene gjennom 13L-bjelken, gjennom hull 7 og 13. De blå pinnene over dem går inn i hull 5 og 11.
Проденьте обе оси через балку 13L, через отверстия 7 и 13. Синие штифты над ними входят в отверстия 5 и 11.
Schiebe beide Achsen durch den 13L-Träger, durch Loch 7 und 13. Die blauen Stifte darüber gehen in Loch 5 und 11.
""", True)
dock(z=-145)

stage(47, 47, [-1,-.8,-.35], """
Build the tower core. Put a black pin in the middle of the 9L beam. Fit the two grey blocks on the other side, one at each end.
Bygg kjernen i tårnet. Sett en svart pinne midt i 9L-bjelken. Fest grå klosser på motsatt side, én i hver ende.
Соберите сердцевину башни. Вставьте чёрный штифт в середину балки 9L. С другой стороны закрепите по серому блоку на концах.
Baue den Turmkern. Setze einen schwarzen Stift in die Mitte des 9L-Trägers. Befestige auf der Gegenseite an jedem Ende einen grauen Block.
""", BOX)
bar(9, -100, -120, 20, 'Xzy')
way(z=65)
pin(-100, -120, 30, 'zyX')
way(z=-75)
for y in (-180,-60):
    put(48989, grey, -100, y, 0)

stage(47, 47, GEARS, """
Press a second 9L beam onto the grey blocks. Push a long blue pin into the lowest hole of the lower block, short end first.
Trykk en 9L-bjelke til på de grå klossene. Skyv en lang blå pinne inn i det nederste hullet i den nederste klossen med den korte enden først.
Наденьте вторую балку 9L на серые блоки. В самое нижнее отверстие нижнего блока вставьте длинный синий штифт коротким концом.
Drücke einen zweiten 9L-Träger auf die grauen Blöcke. Stecke einen langen blauen Stift in das unterste Loch des unteren Blocks, kurzes Ende zuerst.
""", MORE)
way(z=-75)
bar(9, -100, -120, -20, 'Xzy')
way(x=-80)
pin(-120, -40, 0, 'XyZ', 6558)

stage(47, 47, GEARS, """
Slide the core onto the two long axles, through the middle holes of the grey blocks. The black pin points outwards, the long blue pin away from the motor.
Skyv kjernen på de to lange akslene, gjennom midthullene i de grå klossene. Den svarte pinnen peker utover, den lange blå pinnen bort fra motoren.
Наденьте середину на две длинные оси средними отверстиями серых блоков. Чёрный штифт смотрит наружу, длинный синий от мотора.
Schiebe den Kern auf die zwei langen Achsen, durch die Mittellöcher der grauen Blöcke. Der schwarze Stift zeigt nach außen, der lange blaue vom Motor weg.
""", True)
dock(z=125)

stage(48, 48, BACK, """
Turn the tower round. Fit the 13L beam over three pins and both axles. Press the 15L beam onto the front pins using holes 2, 4 and 15.
Snu tårnet. Sett 13L-bjelken på tre pinner og begge akslene. Trykk 15L-bjelken på pinnene foran med hull 2, 4 og 15.
Разверните башню. Наденьте балку 13L на три штифта и обе оси. Спереди наденьте балку 15L отверстиями 2, 4 и 15 на штифты.
Drehe den Turm um. Setze den 13L-Träger auf drei Stifte und beide Achsen. Drücke den 15L-Träger mit Loch 2, 4 und 15 auf die vorderen Stifte.
""", True)
way(z=90)
bar(13, -100, -180, 40, 'Xzy')
way(x=-90)
bar(15, -120, -180, 0, 'zxy')

stage(49, 49, BACK, """
Insert a blue axle pin in each red block, cross end first. Fit the blocks on the long axles with the pins in holes 5 and 11 of the 13L beam.
Sett en blå akselpinne i hver rød kloss, kryssenden først. Sett klossene på de lange akslene med pinnene i hull 5 og 11 i 13L-bjelken.
Вставьте в каждый красный блок синий осевой штифт крестовым концом. Наденьте блоки на длинные оси, штифты в отверстия 5 и 11 балки 13L.
Setze je einen blauen Achsstift in die roten Blöcke, Kreuzende zuerst. Stecke die Blöcke auf die langen Achsen, die Stifte in Loch 5 und 11 am 13L-Träger.
""", True)
for y in (-180,-60):
    way(z=70)
    pin(-100, y-40, 50, 'zyX', 43093)
    way(z=130)
    put(32184, red, -100, y-20, 60, 'zyX')

stage(50, 50, OPEN, """
Build two 5L axles with 12-tooth gears on the table. Slide them into the upper holes until the gears touch the grey blocks. Leave one hole free behind each gear.
Bygg to 5L-aksler med 12-tanns hjul på bordet. Skyv dem inn i de øvre hullene til hjulene møter de grå klossene. La ett hull stå fritt bak hvert hjul.
Соберите на столе две оси 5L с шестернями на 12 зубьев. Вставьте их в верхние отверстия до упора шестерён в серые блоки. За каждой шестернёй оставьте одно деление оси.
Baue zwei 5L-Achsen mit 12-Zahn-Rädern auf dem Tisch. Schiebe sie in die oberen Löcher, bis die Räder an den grauen Blöcken anliegen. Lass hinter jedem Rad ein Loch frei.
""", True)
for y in (-200,-80):
    way(x=75)
    put(32270, black, -80, y, 0, 'Zyx')
    drive.append(count())
    way(x=190)
    put(32073, grey, -100, y, 0)
    arrow((-17,y,0), (-88,y,0))

stage(50, 50, GEARS, """
Turn the front of the tower to you. Push a black knob wheel onto each axle end, up to the 15L beam.
Snu fronten av tårnet mot deg. Skyv et svart knasthjul på hver akselende, helt inn til 15L-bjelken.
Поверните башню к себе передней стороной. На каждый конец оси наденьте чёрное кулачковое колесо вплотную к балке 15L.
Drehe die Vorderseite des Turms zu dir. Schiebe auf jedes Achsende ein schwarzes Knopfrad bis an den 15L-Träger.
""", True)
way(x=-75)
for y in (-200,-80):
    put(32072, black, -140, y, 0, 'Zyx')

stage(51, 51, GEARS, """
In each 2×4 L beam, fit a blue axle pin cross end first. Put a black pin next to the corner. Press the short arms onto the motor pins with long arms down.
Sett en blå akselpinne i hver 2×4-vinkelbjelke, kryssenden først. Sett en svart pinne ved hjørnet. Trykk de korte armene på motorpinnene med lange armer ned.
Вставьте в обе угловые балки 2×4 синие осевые штифты крестовым концом. Поставьте чёрный штифт рядом с углом. Наденьте короткие плечи на штифты мотора длинными плечами вниз.
Stecke blaue Achsstifte in beide 2×4-Winkelträger, Kreuzende zuerst. Setze schwarze Stifte neben die Ecken. Drücke die kurzen Arme auf die Motorstifte, lange Arme nach unten.
""", True)
for s in sides:
    way(x=-60)
    put(32140, black, -120, -220, s*40, 'ZxY' if s>0 else 'zXY')
    way(x=-125)
    pin(-130, -260, s*40)
    pin(-130, -220, s*40, 'xyz', 43093)

stage(52, 52, GEARS, """
Slide a 3L axle through hole 3 into the motor hub. Fit the small tan gear, teeth towards you. Push a black pin into hole 1.
Skyv en 3L-aksel gjennom hull 3 og inn i motornavet. Sett på det lille lysebrune tannhjulet med tennene mot deg. Sett en svart pinne i hull 1.
Проденьте ось 3L через отверстие 3 в ступицу мотора. Наденьте малую бежевую шестерню зубьями к себе. В отверстие 1 вставьте чёрный штифт.
Schiebe eine 3L-Achse durch Loch 3 in die Motornabe. Setze das kleine beige Zahnrad auf, Zähne zu dir. Stecke einen schwarzen Stift in Loch 1.
""", True)
way(x=-60)
put(4519, grey, -120, -280, 0)
way(x=-110)
put(6589, tan, -133, -280, 0, 'zyX')
drive.append(count())
way(x=-60)
pin(-130, -320, 0)


def yaw(code):
    """Turn the vertical shaft 45 degrees, so its knobs meet the gaps of the other pair (p. 55)."""
    m, c = basis(code), cos(radians(45))
    return (*(c*(a+b) for a, b in zip(m[:3], m[6:])), *m[3:6], *(c*(b-a) for a, b in zip(m[:3], m[6:])))


def bearing(y, down):
    """A red joiner that turns on the shaft, with a blue axle pin in each end."""
    way(y=down)
    put(32034, red, -160, y, 0, 'yzx')
    for s in sides:
        way(50*s, down, 0)
        pin(-160+s*30, y, 0, across(-s), 43093)


# Pages 53–56. The vertical shaft.
stage(53, 53, GEARS, """
Build on the table. Fit the bush on the 6L axle, leaving 2L free below. Fit blue axle pins in two joiners, cross end first. Fit a joiner at each end.
Bygg på bordet. Sett bøssingen på 6L-akselen med 2L fritt under. Sett blå akselpinner i to koblinger, kryssenden først. Tre én kobling på hver ende.
Собирайте на столе. Наденьте втулку на ось 6L, оставив снизу 2L. Вставьте синие осевые штифты в два соединителя крестовым концом. Наденьте соединители на концы оси.
Baue auf dem Tisch. Stecke die Buchse auf die 6L-Achse und lass unten 2L frei. Setze blaue Achsstifte in zwei Verbinder, Kreuzende zuerst. Je einer kommt auf jedes Ende.
""", BOX)
put(3706, black, -160, -150, 0, yaw('yxZ'))
put(3713, red, -160, -140, 0, yaw('xZy'))
bearing(-160, -90)
bearing(-120, 75)

stage(54, 54, GEARS, """
Press a knob wheel onto each end, knobs in line. Push the tan axle into a red tube, short ribbed end first. Press the tube onto the upper axle end.
Trykk et knasthjul på hver ende, med knastene på linje. Skyv den lysebrune akselen inn i et rødt rør med den korte riflede enden først. Trykk røret på den øvre akselenden.
Наденьте на каждый конец кулачковое колесо, кулачки в одну линию. Вставьте бежевую ось в красную трубку коротким ребристым концом. Наденьте трубку на верхний конец оси.
Drücke auf jedes Ende ein Knopfrad, die Knöpfe in einer Linie. Schiebe die beige Achse mit dem kurzen gerippten Ende in ein rotes Rohr. Drücke das Rohr auf das obere Achsende.
""", MORE)
way(y=75)
put(32072, black, -160, -100, 0, yaw('xZy'))
way(y=-85)
put(32072, black, -160, -180, 0, yaw('xZy'))
way(y=-130)
put(59443, red, -160, -210, 0, yaw('xZy'))
way(y=-180)
put(99008, tan, -160, -250, 0, yaw('yxZ'))

stage(55, 55, GEARS, """
Slide a third red joiner with two blue axle pins onto the tan axle. Slide on a yellow half bush, down to the joiner.
Skyv en tredje rød kobling med to blå akselpinner på den lysebrune akselen. Skyv på en gul halvbøssing, helt ned til koblingen.
Наденьте на бежевую ось третий красный соединитель с двумя синими осевыми штифтами. Наденьте жёлтую полувтулку вплотную к соединителю.
Schiebe einen dritten roten Verbinder mit zwei blauen Achsstiften auf die beige Achse. Schiebe eine gelbe Halbbuchse auf, bis an den Verbinder.
""", MORE)
bearing(-240, -75)
way(y=-105)
put('32123b', yellow, -160, -255, 0, yaw('xZy'))  # Only LEGO's preview on p. 53 shows it, see CREDITS.md.

stage(55, 55, GEARS, """
Slide on the large tan gear, teeth up, down to the half bush. Press on a second red tube. No gap may stay between the parts.
Skyv på det store lysebrune tannhjulet med tennene opp, helt ned til halvbøssingen. Trykk på et rødt rør til. Det skal ikke være noe mellomrom mellom delene.
Наденьте большую бежевую шестерню зубьями вверх вплотную к полувтулке. Сверху наденьте вторую красную трубку. Зазора между деталями быть не должно.
Schiebe das große beige Zahnrad mit den Zähnen nach oben bis an die Halbbuchse. Drücke ein zweites rotes Rohr auf. Zwischen den Teilen darf keine Lücke bleiben.
""", MORE)
way(y=-75)
put('32198a', tan, -160, -263, 0, yaw('xZy'))
drive.append(count())
way(y=-110)
put(59443, red, -160, -290, 0, yaw('xZy'))

stage(56, 56, GEARS, """
Turn the shaft until its knobs stand between the knobs of the tower. Press the three blue pins into holes 5, 9 and 11 of the 15L beam.
Drei akselen til knastene står mellom knastene på tårnet. Trykk de tre blå pinnene inn i hull 5, 9 og 11 i 15L-bjelken.
Поверните вал так, чтобы его кулачки встали между кулачками башни. Вставьте три синих штифта в отверстия 5, 9 и 11 балки 15L.
Drehe die Welle, bis ihre Knöpfe zwischen den Knöpfen des Turms stehen. Drücke die drei blauen Stifte in Loch 5, 9 und 11 des 15L-Trägers.
""", True)
dock(x=-110)

stage(56, 56, [-.25,-.7,-1], """
The teeth of the two tan gears must mesh. Turn the shaft by hand. The motor hub turns too, and the two 12-tooth gears run in opposite directions.
Tennene på de to lysebrune tannhjulene skal gripe inn i hverandre. Drei akselen for hånd. Motornavet går med, og de to tannhjulene med 12 tenner går hver sin vei.
Зубья двух бежевых шестерён должны войти в зацепление. Поверните вал рукой. Ступица мотора вращается вместе с ним, а две шестерни с 12 зубьями крутятся в разные стороны.
Die Zähne der zwei beigen Zahnräder müssen ineinandergreifen. Drehe die Welle von Hand. Die Motornabe dreht sich mit, und die zwei Zahnräder mit 12 Zähnen laufen gegenläufig.
""", True)
show(drive)
arrow(*[(-160+34*cos(radians(a)), -212, 34*sin(radians(a))) for a in range(290, 170, -15)])

# Pages 57–60. The guard.
stage(57, 57, GEARS, """
Build the guard on the table. Hold both white panels tips down. Join their thick ends with a grey double pin.
Bygg vernet på bordet. Hold begge hvite panelene med spissene ned. Koble de tykke endene med en grå dobbeltpinne.
Соберите кожух на столе. Держите обе белые панели остриём вниз. Соедините толстые концы серым двойным штифтом.
Baue den Schutz auf dem Tisch. Halte beide weißen Verkleidungen mit den Spitzen nach unten. Verbinde die dicken Enden mit einem grauen Doppelstift.
""", BOX)
put(87082, grey, -180, -280, 0, 'zxy')
way(z=-90)
put(64393, white, -140, -300, -40, 'zxy')
way(z=90)
put(64681, white, -140, -300, 40, 'zxy')

stage(58, 58, GEARS, """
Press the grey block onto both panels. Insert two blue pins from the front, long end first. Put a black pin in the middle of the double pin.
Trykk den grå klossen på begge panelene. Sett inn to blå pinner forfra, lang ende først. Sett en svart pinne midt i dobbeltpinnen.
Прижмите серый блок к обеим панелям. Вставьте два синих штифта спереди длинным концом. Вставьте чёрный штифт в середину двойного штифта.
Drücke den grauen Block auf beide Verkleidungen. Stecke zwei blaue Stifte von vorn ein, langes Ende zuerst. Setze einen schwarzen Stift in die Mitte des Doppelstifts.
""", MORE)
put(48989, grey, -160, -320, 0, 'Xzy')
way(x=-105)
for s in sides:
    pin(-160, -320, 20*s, 'xyz', 6558)
way(x=-75)
pin(-190, -280, 0)
DETAILS[80] = [(GEARS, range(count()-7,count()-4), count()-4, count()-3)]
PULL['80a'] = [([count()-3],(0,-75,0))]

stage(59, 59, GEARS, """
Push a black pin into the middle hole of a 3L beam and press the beam onto the blue pins at the front. Press a 5L beam onto the blue pins at the back.
Skyv en svart pinne inn i midthullet i en 3L-bjelke og trykk bjelken på de blå pinnene foran. Trykk en 5L-bjelke på de blå pinnene bak.
Вставьте чёрный штифт в среднее отверстие балки 3L и наденьте её спереди на синие штифты. Сзади наденьте на синие штифты балку 5L.
Stecke einen schwarzen Stift in das Mittelloch eines 3L-Trägers und drücke den Träger vorn auf die blauen Stifte. Drücke hinten einen 5L-Träger auf die blauen Stifte.
""", MORE)
way(x=80)
bar(5, -140, -320, 0)
way(x=-60)
bar(3, -180, -320, 0)
way(x=-120)
pin(-190, -320, 0)

stage(60, 60, [-1,-1.4,-.7], """
Press the guard onto the front of the tower. Its 5L beam goes onto the black pin at the top, the panels go onto the black and blue pins of the two L beams.
Trykk dekselet på fronten av tårnet. 5L-bjelken går på den svarte pinnen øverst, panelene går på de svarte og blå pinnene i de to vinkelbjelkene.
Наденьте кожух на переднюю сторону башни. Его балка 5L садится на верхний чёрный штифт, панели на чёрные и синие штифты двух угловых балок.
Drücke die Haube vorn auf den Turm. Ihr 5L-Träger kommt auf den oberen schwarzen Stift, die Verkleidungen auf die schwarzen und blauen Stifte der zwei Winkelträger.
""", True)
dock(x=-140)

stage(61, 61, GEARS, """
Fit a red 11L beam on the five front pins. Push a 3L axle through the grey block into the red tube. Press a 3L beam on top.
Sett en rød 11L-bjelke på de fem pinnene foran. Skyv en 3L-aksel gjennom den grå klossen og inn i det røde røret. Trykk en 3L-bjelke på toppen.
Наденьте красную балку 11L на пять передних штифтов. Проденьте ось 3L через серый блок в красную трубку. Сверху наденьте балку 3L.
Stecke einen roten 11L-Träger auf die fünf vorderen Stifte. Schiebe eine 3L-Achse durch den grauen Block ins rote Rohr. Setze oben einen 3L-Träger auf.
""", True)
way(x=-90)
bar(11, -200, -220, 0, 'zxy', red)
way(y=-75)
put(4519, grey, -160, -320, 0, yaw('yxZ'))
way(y=-140)
bar(3, -160, -340, 0, 'xyz')


def hood(s):
    """White panel beside the motor, pp. 62 and 63."""
    put(64391 if s>0 else 64683, white, -60, -280, s*60, 'Zyx')
    way(z=-60*s)
    pin(-40, -320, 30*s, 'zyX')
    way(x=-60)
    for y in (-300, -280):
        pin(-70, y, 40*s)
    way(x=-125)
    put(42003, red, -80, -300, s*40, 'Zyx')
    way(-125, 0, -60*s)
    pin(-80, -320, 30*s, 'zyX' if s>0 else 'Zyx', 43093)


stage(62, 62, [-1,-.8,-.35], """
Fit two black pins at the front and one at the side. Insert a blue axle pin in the red block, cross end first. Fit it on both front pins.
Sett to svarte pinner foran og én i siden. Sett en blå akselpinne i den røde klossen, kryssenden først. Sett klossen på begge pinnene foran.
Вставьте два чёрных штифта спереди и один сбоку. Вставьте синий осевой штифт в красный блок крестовым концом. Наденьте блок на передние штифты.
Setze vorn zwei schwarze Stifte ein, seitlich einen. Stecke einen blauen Achsstift in den roten Block, Kreuzende zuerst. Setze ihn auf die vorderen Stifte.
""", BOX)
hood(-1)

stage(62, 62, GEARS, """
Press the panel onto this side of the motor. The blue pin and the black pin go into the two round holes of the lug at the top.
Trykk panelet på denne siden av motoren. Den blå og den svarte pinnen går inn i de to runde hullene i øret øverst.
Наденьте панель на эту сторону мотора. Синий и чёрный штифты входят в два круглых отверстия верхней проушины.
Drücke die Verkleidung auf diese Seite des Motors. Der blaue und der schwarze Stift gehen in die zwei runden Löcher der oberen Lasche.
""", True)
dock(z=-80)

stage(63, 63, [-1,-.8,.35], """
Build the other short white panel as a mirror image.
Bygg det andre korte hvite panelet som et speilbilde.
Соберите вторую короткую белую панель зеркально.
Baue die andere kurze weiße Verkleidung als Spiegelbild.
""", BOX)
hood(1)

stage(63, 63, BACK, """
Turn the tower around. Press the panel onto the other side of the motor in the same way.
Snu tårnet. Trykk panelet på den andre siden av motoren på samme måte.
Поверните башню. Так же наденьте панель на другую сторону мотора.
Drehe den Turm um. Drücke die Verkleidung genauso auf die andere Seite des Motors.
""", True)
dock(z=80)

stage(64, 64, [-.55,-.6,-1], """
Turn the robot round. Fit the red blocks onto the four wheel axles and the grey axles into the middle holes. Turn a wheel to mesh the gears.
Snu roboten. Tre de røde klossene på de fire hjulakslene og de grå akslene inn i midthullene. Drei et hjul så tannhjulene griper inn i hverandre.
Разверните робота. Наденьте красные блоки на четыре оси колёс, серые оси вставьте в средние отверстия. Поверните колесо, чтобы шестерни зацепились.
Drehe den Roboter um. Setze die roten Blöcke auf die vier Radachsen und die grauen Achsen in die Mittellöcher. Drehe ein Rad, bis die Zahnräder greifen.
""")
dock(x=-150)

stage(65, 65, GEARS, """
Join two red blocks with a grey double pin. The cross holes are at the bottom.
Koble to røde klosser med en grå dobbeltpinne. Krysshullene er nederst.
Соедините два красных блока серым двойным штифтом. Крестовые отверстия внизу.
Verbinde zwei rote Blöcke mit einem grauen Doppelstift. Die Kreuzlöcher sind unten.
""", BOX)
put(87082, grey, -140, -40, 0, 'zxy')
for s in sides:
    way(z=70*s)
    put(42003, red, -140, -20, s*20, 'xYZ')

stage(65, 65, [-1,-.4,-.75], """
Press them onto the two axle ends at the base of the tower. The grey double pin goes onto the long blue pin between them.
Trykk dem på de to akselendene ved foten av tårnet. Den grå dobbeltpinnen går på den lange blå pinnen mellom dem.
Наденьте их на два конца осей у основания башни. Серый двойной штифт садится на длинный синий штифт между ними.
Drücke sie auf die zwei Achsenden am Fuß des Turms. Der graue Doppelstift kommt auf den langen blauen Stift dazwischen.
""")
dock(x=-85)
near(170)


# Pages 66–75. Two mirrored guide groups. They slide on along Z. The one beside the tray
# has to lean towards the gears first, because the tray stands in the way.
def guide(s, eye, first, texts):
    z = 100*s
    stage(first, first, [1,-.9,.3*s], texts[0], True)
    put(32039, grey, -80, -140, z, 'zYx')
    way(z=-75*s)
    put(4519, grey, -100, -140, 80*s, 'zyX')
    way(x=75)
    put(99008, tan, -50, -140, z, 'XyZ')
    stage(first+1, first+1, [1,-.9,.3*s], texts[1], True)
    way(z=-65*s)
    put(32140, black, -100, -140, 80*s, 'YZx')
    way(z=-115*s)
    for h in (-140,-160):
        pin(-40, h, 70*s, 'zyX')
    way()
    pin(-100, -140, 40*s, 'Zyx' if s>0 else 'zyX', 32054)  # The axle enters its hollow end, which PULL refuses.
    pose([count()], lambda pos, m: ((pos[0], pos[1], pos[2]-135*s), m))
    arrow((-100,-140,-62*s), (-100,-140,3*s))
    # Show the axle and the cross hole in the wide end of the red pin.
    DETAILS[len(STEPS)] = [([.61,-.44,.66*s], range(count()-7, count()-1), count()-1, count())]
    PULL[label()+'a'] = [([count()], (0,0,-90*s))]
    stage(first+2, first+2, eye, texts[2], BOX)
    put(32271, black, -60, -100, z, 'zXY' if s<0 else 'ZxY')
    way(x=110)
    put(32184, red, -40, -120, z)
    way(x=50)
    put(32062, red, -50, -100, z)
    pin(-50, -244, 68*s, tilt('XyZ', -36.86989765*s), 43093)
    stage(first+2, first+2, eye, texts[3], True)
    dock(x=100)
    stage(first+3, first+3, eye, texts[4], True)
    way(x=60)
    pin(-50, -160, z, 'xyz', 43093)
    way(x=120)
    put(32348, black, -40, -160, z, 'zXY' if s<0 else 'ZxY')
    way(x=60)
    bar(2, -20, -140, z, 'yxZ' if s<0 else 'Yxz')
    slot.append(count())


guide(-1, OPEN, 66, ["""
Build a guide on the table. Slide a 3L axle flush with the far side of the grey connector. Insert the tan 4L axle from the side, short ribbed end first.
Bygg en føring på bordet. Skyv en 3L-aksel i flukt med baksiden av den grå koblingen. Sett inn den lysebrune 4L-akselen fra siden, den korte riflede enden først.
Соберите направляющую на столе. Вставьте ось 3L в серый соединитель заподлицо с обратной стороной. Сбоку вставьте бежевую ось 4L коротким ребристым концом.
Baue eine Führung auf dem Tisch. Schiebe eine 3L-Achse bündig bis zur Rückseite des grauen Verbinders. Setze die beige 4L-Achse seitlich ein, kurzes geripptes Ende zuerst.
""", """
Fit two black pins in the short arm of the L beam. Fit the beam on the 3L axle, short arm up. Push the red pin onto the axle, wide end first.
Sett to svarte pinner i den korte armen. Sett vinkelbjelken på 3L-akselen, kort arm opp. Trykk den røde pinnen på akselen, bred ende først.
Вставьте два чёрных штифта в короткое плечо угловой балки. Наденьте её на ось 3L коротким плечом вверх. Наденьте красный штифт широким концом.
Setze zwei schwarze Stifte in den kurzen Arm. Stecke den Winkelträger auf die 3L-Achse, kurzer Arm oben. Stecke den roten Stift mit dem breiten Ende auf.
""", """
Fit a 2L axle in the lower cross hole of the long bent beam. Press the red block onto it, pointing up. Add a blue axle pin at the top, cross end first.
Sett en 2L-aksel i det nederste krysshullet på den lange bøyde bjelken. Trykk på den røde klossen så den peker opp. Sett inn en blå akselpinne øverst, kryssenden først.
Вставьте ось 2L в нижнее крестовое отверстие длинной изогнутой балки. Наденьте красный блок так, чтобы он смотрел вверх. Вверху вставьте синий осевой штифт крестовым концом.
Setze eine 2L-Achse ins untere Kreuzloch des langen gebogenen Trägers. Drücke den roten Block nach oben zeigend auf. Stecke oben einen blauen Achsstift ein, Kreuzende zuerst.
""", """
Slide the bent beam onto the tan axle with hole 3, counted from the bottom. The axle goes on through the upper cross hole of the red block.
Skyv den bøyde bjelken på den lysebrune akselen med hull 3, talt nedenfra. Akselen går videre gjennom det øverste krysshullet i den røde klossen.
Наденьте изогнутую балку на бежевую ось отверстием 3, считая снизу. Дальше ось проходит через верхнее крестовое отверстие красного блока.
Schiebe den gebogenen Träger mit Loch 3, von unten gezählt, auf die beige Achse. Die Achse geht weiter durch das obere Kreuzloch des roten Blocks.
""", """
Fit a blue axle pin low on the short beam, cross end first. Join the bent beams on both blue pins. Fit the 2L beam on the tan axle.
Sett en blå akselpinne nederst i den korte bjelken, kryssenden først. Fest de bøyde bjelkene sammen med begge blå pinner. Sett 2L-bjelken på den lysebrune akselen.
Вставьте внизу короткой балки синий осевой штифт крестовым концом. Соедините изогнутые балки двумя синими штифтами. Наденьте балку 2L на бежевую ось.
Setze unten am kurzen Träger einen blauen Achsstift ein, Kreuzende zuerst. Verbinde die gebogenen Träger an beiden Stiften. Setze den 2L-Träger auf die beige Achse.
"""])

lean = -22


def tip(shift, angle=lean):
    """Lean the guide towards the gears about its red pin."""
    c, s = cos(radians(angle)), sin(radians(angle))
    def move(pos, m):
        x, y = pos[0]+100, pos[1]+140
        return ((c*x-s*y-100, s*x+c*y-140, pos[2]+shift),
                (*(c*a-s*b for a, b in zip(m[:3], m[3:6])), *(s*a+c*b for a, b in zip(m[:3], m[3:6])), *m[6:]))
    return move


stage(70, 70, GEARS, """
The tray blocks a straight push. Lean the guide towards the gears. Start the red pin in hole 9 of the 13L beam.
Rampen er i veien for å skyve rett inn. Len føringen mot tannhjulene. Start den røde pinnen i hull 9 i 13L-bjelken.
Надеть прямо мешает лоток. Наклоните направляющую к шестерням. Вставьте кончик красного штифта в отверстие 9 балки 13L.
Die Rutsche ist einem geraden Schieben im Weg. Neige die Führung zu den Zahnrädern. Setze den roten Stift in Loch 9 des 13L-Trägers an.
""")
dock()
pose(docked, tip(-150))
arrow((-100,-140,-170), (-100,-140,-52))

stage(70, 70, GEARS, """
Turn the guide upright. Press the two black pins into the grey frame.
Vri føringen opp så den står rett. Trykk de to svarte pinnene inn i den grå rammen.
Поверните направляющую вертикально. Вставьте два чёрных штифта в серую раму.
Drehe die Führung aufrecht. Drücke die beiden schwarzen Stifte in den grauen Rahmen.
""")
dock()
pose(docked, tip(-32))
arrow(*[(-100+170*sin(radians(a)), -140-170*cos(radians(a)), -165) for a in range(lean-14, 12, 8)])
DETAILS[len(STEPS)] = [(GEARS, range(count()), count(), count())]
PULL[label()+'a'] = [(docked, (0,0,-60))]
ZOOM[label()+'a'] = 60

guide(1, REAR, 71, ["""
Build the other guide as a mirror image. The 3L axle and the tan 4L axle go into the grey connector as before, the tan one with its short ribbed end first.
Bygg den andre føringen som et speilbilde. 3L-akselen og den lysebrune 4L-akselen går inn i den grå koblingen som før, den lysebrune med den korte riflede enden først.
Соберите вторую направляющую зеркально. Ось 3L и бежевая ось 4L входят в серый соединитель как раньше, бежевая коротким ребристым концом.
Baue die andere Führung als Spiegelbild. Die 3L-Achse und die beige 4L-Achse kommen wie vorher in den grauen Verbinder, die beige mit dem kurzen gerippten Ende zuerst.
""", """
Put two black pins in the short arm of the L beam. Fit the beam on the 3L axle, short arm up. Push the red pin onto the axle, wide end first.
Sett to svarte pinner i den korte armen. Sett vinkelbjelken på 3L-akselen, kort arm opp. Trykk den røde pinnen på akselen, bred ende først.
Вставьте два чёрных штифта в короткое плечо угловой балки. Наденьте её на ось 3L коротким плечом вверх. Наденьте красный штифт широким концом.
Setze zwei schwarze Stifte in den kurzen Arm. Stecke den Winkelträger auf die 3L-Achse, kurzer Arm oben. Stecke den roten Stift mit dem breiten Ende auf.
""", """
Fit a 2L axle in the lower cross hole of the long bent beam. Press a red block onto it. Add a blue axle pin at the top, cross end first.
Sett en 2L-aksel i det nedre krysshullet på den lange bøyde bjelken. Trykk på en rød kloss. Sett en blå akselpinne øverst, kryssenden først.
Вставьте ось 2L в нижнее крестовое отверстие длинной изогнутой балки. Наденьте красный блок. Сверху вставьте синий осевой штифт крестовым концом.
Stecke eine 2L-Achse unten ins Kreuzloch des langen gebogenen Trägers. Setze den roten Block auf. Setze oben einen blauen Achsstift ein, Kreuzende zuerst.
""", """
Slide the bent beam onto the tan axle with hole 3 from the bottom, and the upper cross hole of the red block after it.
Skyv den bøyde bjelken på den lysebrune akselen med hull 3 nedenfra, og det øverste krysshullet i den røde klossen etter.
Наденьте изогнутую балку на бежевую ось отверстием 3 снизу, а за ней верхнее крестовое отверстие красного блока.
Schiebe den gebogenen Träger mit Loch 3 von unten auf die beige Achse und dahinter das obere Kreuzloch des roten Blocks.
""", """
Fit a blue axle pin low on the short beam, cross end first. Join the bent beams on both blue pins. Fit the 2L beam on the tan axle.
Sett en blå akselpinne nederst i den korte bjelken, kryssenden først. Fest de bøyde bjelkene sammen med begge blå pinner. Sett 2L-bjelken på den lysebrune akselen.
Вставьте внизу короткой балки синий осевой штифт крестовым концом. Соедините изогнутые балки двумя синими штифтами. Наденьте балку 2L на бежевую ось.
Setze unten am kurzen Träger einen blauen Achsstift ein, Kreuzende zuerst. Verbinde die gebogenen Träger an beiden Stiften. Setze den 2L-Träger auf die beige Achse.
"""])

stage(75, 75, BACK, """
Turn the robot around. Fit the red pin in hole 9 of the 13L beam and both black pins in the grey frame. Turn each wheel and check the tyres clear the guides.
Snu roboten. Sett den røde pinnen i hull 9 på 13L-bjelken og begge svarte pinner i den grå rammen. Drei hvert hjul og sjekk at dekkene går klar av føringene.
Разверните робота. Вставьте красный штифт в отверстие 9 балки 13L, а оба чёрных в серую раму. Поверните каждое колесо и проверьте, что шины не задевают направляющие.
Drehe den Roboter um. Stecke den roten Stift in Loch 9 des 13L-Trägers und beide schwarzen Stifte in den grauen Rahmen. Drehe jedes Rad und prüfe, ob die Reifen frei laufen.
""")
dock(z=150)

# Pages 76–83. Longer base and outer foot.
stage(76, 76, OPEN, """
Push three long blue pins into holes 1, 2 and 3 of a 7L beam, short end first.
Skyv tre lange blå pinner inn i hull 1, 2 og 3 i en 7L-bjelke med den korte enden først.
Вставьте в отверстия 1, 2 и 3 балки 7L три длинных синих штифта коротким концом.
Stecke drei lange blaue Stifte mit dem kurzen Ende in Loch 1, 2 und 3 eines 7L-Trägers.
""", BOX)
way(y=-70)
for x in (140,160,180):
    pin(x, -20, 0, 'Yxz', 6558)
way()
bar(7, 200, 0, 0, 'zyX')

stage(76, 76, [1,.35,-.8], """
Face the open side. Push the beam up. Fit its blue pins through the red joiner and the two end holes of the long bottom beam.
Snu den åpne siden mot deg. Skyv bjelken opp. Før de blå pinnene gjennom den røde koblingen og de siste to hullene i den lange bjelken nederst.
Поверните робота открытой стороной к себе. Поднимите балку. Вставьте синие штифты в красный соединитель и два крайних отверстия длинной нижней балки.
Drehe die offene Seite zu dir. Schiebe den Träger hoch. Führe die blauen Stifte durch den roten Verbinder und die letzten zwei Löcher des langen unteren Trägers.
""")
dock(y=90)
near(200)

stage(77, 77, OPEN, """
Push five long blue pins down into holes 1, 3, 4, 5 and 9 of a 9L beam, long end first. Press a 13L beam on top, level at the end with hole 9.
Skyv fem lange blå pinner ned i hull 1, 3, 4, 5 og 9 i en 9L-bjelke med den lange enden først. Trykk en 13L-bjelke på toppen, jevnt med enden ved hull 9.
Вставьте сверху пять длинных синих штифтов в отверстия 1, 3, 4, 5 и 9 балки 9L длинным концом. Сверху наденьте балку 13L вровень с концом, где отверстие 9.
Stecke von oben fünf lange blaue Stifte in Loch 1, 3, 4, 5 und 9 eines 9L-Trägers, langes Ende zuerst. Drücke oben einen 13L-Träger auf, bündig mit dem Ende bei Loch 9.
""", BOX)
bar(9, 300, -20, 0, 'zyX')
way(y=-75)
for x in (220,260,280,300,380):
    pin(x, -20, 0, 'yxZ', 6558)
way(y=-135)
bar(13, 260, -40, 0, 'zyX')

stage(77, 77, OPEN, """
Press the 13L beam onto three blue pins with holes 1, 2 and 3. Fit the 7L beam on two pins. Keep the other three free for the outer foot.
Trykk 13L-bjelken på de tre blå pinnene med hull 1, 2 og 3. Sett 7L-bjelken på to pinner. La de andre tre være fri til den ytre foten.
Наденьте балку 13L отверстиями 1, 2 и 3 на три синих штифта. Наденьте балку 7L на два штифта. Ещё три оставьте для внешней опоры.
Setze den 13L-Träger mit Loch 1, 2 und 3 auf drei blaue Stifte. Stecke den 7L-Träger auf zwei Stifte. Lass die anderen drei für den äußeren Fuß frei.
""")
dock(y=-100)
near(200)

stage(78, 78, OPEN, """
Build the outer foot on the table. Push two long blue pins into holes 1 and 4 of a 7L beam, short end first.
Bygg den ytre foten på bordet. Skyv to lange blå pinner inn i hull 1 og 4 i en 7L-bjelke med den korte enden først.
Соберите на столе дальнюю опору. Вставьте в отверстия 1 и 4 балки 7L два длинных синих штифта коротким концом.
Baue den äußeren Fuß auf dem Tisch. Stecke zwei lange blaue Stifte mit dem kurzen Ende in Loch 1 und 4 eines 7L-Trägers.
""", True)
bar(7, 320, 0, -40)
way(x=70)
for z in (-100,-40):
    pin(340, 0, z, 'xyz', 6558)

stage(79, 79, OPEN, """
Centre a 3L axle in the cross hole at the short end of the double-bent beam. Slide a red bush onto the 6L axle. Leave three holes free on one side.
Sentrer en 3L-aksel i krysshullet i den korte enden av den dobbeltbøyde bjelken. Skyv en rød bøssing på 6L-akselen. La tre hull stå fri på den ene siden.
Выровняйте ось 3L в крестовом отверстии на коротком конце балки с двумя изгибами. Наденьте красную втулку на ось 6L. Оставьте с одной стороны три свободных деления.
Mittig ins Kreuzloch am kurzen Ende des doppelt gebogenen Trägers kommt eine 3L-Achse. Schiebe eine rote Buchse auf die 6L-Achse. Lass auf einer Seite drei Löcher frei.
""", BOX)
put(32009, black, 340, 0, -80, 'zxy')
way(x=75)
put(4519, grey, 340, 0, 0)
way()
put(3706, black, 330, 0, 20)
way(x=95)
put(3713, red, 340, 0, 20, 'Zyx')
pose([count()-1, count()], lambda pos, m: ((pos[0]-40, pos[1], pos[2]+75), m))

stage(79, 79, [.4,-.7,-1], """
Fit the L beam on pin 1, short arm up and out. Fit the bent beam on pin 2, axle in hole 6. Push the 6L axle into hole 7, long end first.
Sett vinkelbjelken på pinne 1, kort arm opp og ut. Sett den bøyde bjelken på pinne 2, aksel i hull 6. Sett 6L-akselen i hull 7, lang ende først.
На штифт 1 наденьте угловую балку коротким плечом вверх и наружу. На штифт 2 наденьте изогнутую, ось вставьте в отверстие 6. Вставьте ось 6L в отверстие 7 длинным концом.
Setze den Winkelträger auf Stift 1, kurzer Arm oben nach außen. Setze den gebogenen auf Stift 2, Achse in Loch 6. Stecke die 6L-Achse in Loch 7, langes Ende zuerst.
""", True)
dock(x=95)
way(x=95)
put(32526, black, 340, 0, -100, 'ZxY')

stage(80, 80, OPEN, """
Press on the second 7L beam. Fit a 6L axle flush in the end hole of the red block. Slide it through hole 5 of both beams and press the block onto the other axle.
Trykk på den andre 7L-bjelken. Sett en 6L-aksel i endehullet på den røde klossen, jevnt med kanten. Skyv den gjennom hull 5 i begge bjelkene og trykk klossen på den andre akselen.
Наденьте вторую балку 7L. Вставьте ось 6L заподлицо в крайнее отверстие красного блока. Проденьте её в отверстие 5 обеих балок и наденьте блок на соседнюю ось.
Drücke den zweiten 7L-Träger auf. Setze eine 6L-Achse bündig ins Endloch des roten Blocks. Schiebe sie durch Loch 5 beider Träger und drücke den Block auf die andere Achse.
""", True)
way(x=65)
bar(7, 360, 0, -40)
way(x=185)
put(3706, black, 330, 0, -20)
way(x=235)
put(32184, red, 380, 0, 0, 'xZy')

stage(81, 81, GEARS, """
Turn the foot round. Fit the red block on both axles. From the top, add pins in holes 1 and 3 on the L beam and 5 and 7 on the bent beam.
Snu foten. Sett en rød kloss på begge akslene. Tell ovenfra og sett pinner i hull 1 og 3 i vinkelbjelken og 5 og 7 i den bøyde bjelken.
Поверните опору. Наденьте красный блок на обе оси. Вставьте штифты в отверстия 1 и 3 угловой балки и 5 и 7 изогнутой балки, считая сверху.
Drehe den Fuß um. Stecke den roten Block auf beide Achsen. Setze von oben gezählt Stifte in Loch 1 und 3 am Winkelträger und 5 und 7 am gebogenen Träger.
""", True)
way(x=-75)
put(32184, red, 300, 0, 0, 'xZy')
for y,z in ((-40,-80),(-80,-80),(-40,-100),(-80,-100)):
    pin(330, y, z)

stage(81, 81, GEARS, """
Push a black pin into the end hole of the short arm. Push a blue axle pin into the cross hole at the top, cross end first.
Skyv en svart pinne inn i endehullet på den korte armen. Skyv en blå akselpinne inn i krysshullet øverst med kryssenden først.
Вставьте чёрный штифт в крайнее отверстие короткого плеча. В верхнее крестовое отверстие вставьте синий осевой штифт крестовым концом.
Stecke einen schwarzen Stift in das Endloch des kurzen Arms. Stecke einen blauen Achsstift in das Kreuzloch oben, Kreuzende zuerst.
""", True)
way(x=-70)
pin(330, -160, -80, 'xyz', 43093)
pin(330, -80, -140)

stage(82, 82, GEARS, """
Join a red block with two holes side by side and a red fork, all four round holes on the same side. Push a red 2L axle through both.
Sett sammen en rød kloss med to hull ved siden av hverandre og en rød gaffel med alle fire runde hull samme vei. Skyv en rød 2L-aksel gjennom begge.
Соедините красный блок с двумя отверстиями рядом и красную вилку, все четыре круглых отверстия смотрят в одну сторону. Проденьте через них красную ось 2L.
Setze einen roten Block mit zwei Löchern nebeneinander und eine rote Gabel zusammen, alle vier runden Löcher in dieselbe Richtung. Schiebe eine rote 2L-Achse durch beide.
""", BOX)
put(32291, red, 320, -60, -90, 'zYx')
put(41678, red, 320, -60, -90, 'zXY')
way(z=-80)
put(32062, red, 320, -60, -90, 'zyX')

stage(82, 82, GEARS, """
Press them onto the four black pins of the upright beams. Press a red block onto the two axle ends at the bottom.
Trykk dem på de fire svarte pinnene i de stående bjelkene. Trykk en rød kloss på de to akselendene nederst.
Наденьте их на четыре чёрных штифта стоячих балок. Внизу наденьте на два конца осей красный блок.
Drücke sie auf die vier schwarzen Stifte der stehenden Träger. Drücke unten einen roten Block auf die zwei Achsenden.
""", True)
dock(x=-80)
way(x=-80)
put(32184, red, 280, 0, 0, 'xZy')

stage(83, 83, OPEN, """
Turn the foot around and push it up under the base. The three free blue pins go into the round holes of the three red blocks.
Snu foten og skyv den opp under sokkelen. De tre frie blå pinnene går inn i de runde hullene i de tre røde klossene.
Поверните опору и наденьте её снизу на основание. Три свободных синих штифта входят в круглые отверстия трёх красных блоков.
Drehe den Fuß um und schiebe ihn von unten an den Sockel. Die drei freien blauen Stifte gehen in die runden Löcher der drei roten Blöcke.
""")
dock(y=90)

# Pages 84–88. The rail pins of the two feet are 80 LDU apart in height and 60 in depth, so the
# rails and the EV3 stand on a 3-4-5 slope. Display coordinates start at the EV3 origin.
pitch = -36.86989765


def display(x, y, z):
    return (220+x, -152+0.6*y-0.8*z, -136+0.8*y+0.6*z)


stage(84, 84, OPEN, """
Push a red pin with stop into both end holes of two 9L beams, but only halfway.
Skyv en rød stoppepinne inn i begge endehullene i to 9L-bjelker, men bare halvveis.
Вставьте в оба крайних отверстия двух балок 9L по красному штифту с упором, но только наполовину.
Stecke in beide Endlöcher von zwei 9L-Trägern je einen roten Anschlagstift, aber nur halb.
""", BOX)
EV3 = len(STEPS)+5  # The red pins stay drawn back by one hole until the EV3 is in place.
stops = {}
for s in sides:
    bar(9, *display(100*s,40,0), tilt('zxy',pitch))
    for z in (-80,80):
        pin(*display(100*s,40,z), across(-s), 32054)
        PARKED[count()] = (EV3, (20*s,0,0))
        pulled().append(([count()], (50*s,0,0)))
        stops[count()] = s, z

stage(84, 84, OPEN, """
Fit a beam to each foot. Keep the red stops outside. The blue pin goes into hole 3 from the top, the black one into hole 2 from the bottom.
Sett en bjelke på hver fot. Hold de røde stopperne på utsiden. Den blå pinnen går i hull 3 ovenfra, den svarte i hull 2 nedenfra.
Закрепите по балке на каждой опоре. Красные упоры оставьте снаружи. Синий штифт входит в отверстие 3 сверху, чёрный в отверстие 2 снизу.
Setze auf jeden Fuß einen Träger. Die roten Anschläge bleiben außen. Der blaue Stift kommt in Loch 3 von oben, der schwarze in Loch 2 von unten.
""")
for i, s in enumerate(sides):
    pulled().append((range(count()-5+3*i, count()-2+3*i), (-65*s,0,0)))

# Fit both panels before bringing the EV3 past the tray.
stage(85, 85, [0.5,0.6,1], """
Fit the rechargeable battery or six AA batteries. Leave the EV3 on the table.
Sett inn det oppladbare batteriet eller seks AA-batterier. La EV3 ligge på bordet.
Установите аккумулятор или шесть батареек AA. Оставьте блок EV3 на столе.
Setze den Akku oder sechs AA-Batterien ein. Lass den EV3 auf dem Tisch liegen.
""", BOX)
put(95646, white, *display(0,0,0), tilt('xzY',pitch))

stage(87, 87, OPEN, """
Face the screen towards you. In the lower front row on each side, put black pins in the first and third holes.
Snu skjermen mot deg. Sett svarte pinner i hull 1 og 3 i den nederste raden foran på hver side.
Поверните экран к себе. С каждой стороны вставьте чёрные штифты в отверстия 1 и 3 нижнего ряда у экрана.
Drehe den Bildschirm zu dir. Stecke auf beiden Seiten vorne unten schwarze Stifte in Loch 1 und 3.
""", True)
for s in sides:
    way(x=60*s)
    for z in (-80,-40):
        pin(*display(90*s,0,z))

stage(88, 88, OPEN, """
Press a white panel onto each pair of pins, tip up. Fit both now to clear the tray.
Trykk et hvitt panel på hvert pinnepar med spissen opp. Monter begge nå så rampen ikke er i veien.
Наденьте на каждую пару штифтов белую панель остриём вверх. Закрепите обе сейчас, пока не мешает лоток.
Drücke auf jedes Stiftpaar eine weiße Verkleidung mit der Spitze nach oben. Später ist die Rutsche im Weg.
""", True)
for s in sides:
    way(x=75*s)
    put(64393 if s>0 else 64681, white, *display(100*s,0,-120), tilt('zXY' if s>0 else 'ZxY',pitch))

stage(85, 85, [.95,-.17,-.25], """
Leave the red pins halfway in. Lower the EV3 between the beams from the front, screen at the top.
La de røde pinnene sitte halvveis inne. Senk EV3 mellom bjelkene forfra, med skjermen øverst.
Оставьте красные штифты вставленными наполовину. Опустите блок EV3 между балками спереди, экраном вверх.
Lass die roten Stifte halb eingesteckt. Setze den EV3 von vorn zwischen die Träger, Bildschirm oben.
""")
dock(0,-90,-120)
for z in (-60,60):
    arrow(display(104,-92,z), display(104,24,z))

stage(85, 85, [0,-.6,-.8], """
Push the red pins into all four corner holes of the EV3.
Skyv de røde pinnene helt inn i de fire hjørnehullene i EV3.
Вставьте красные штифты до упора в четыре угловых отверстия EV3.
Drücke die roten Stifte ganz in die vier Ecklöcher des EV3.
""")
pulled().append((tuple(stops), (0,0,0)))
for n, (s, z) in stops.items():
    arrow(display(193*s,10,z), display(128*s,10,z))

stage(86, 86, REAR, """
Turn the back towards you. Connect the medium motor to A with a 25 cm cable. Keep the loop clear of the rollers.
Snu baksiden mot deg. Koble den mellomstore motoren til A med en kabel på 25 cm. Hold løkken unna valsene.
Поверните робота задней стороной к себе. Подключите средний мотор к порту A кабелем 25 см. Отведите петлю от роликов.
Drehe die Rückseite zu dir. Verbinde den mittleren Motor mit A über ein 25 cm langes Kabel. Halte die Schlaufe von den Rollen fern.
""")
CABLES[len(STEPS)] = {'25 cm': 1}

stage(86, 86, REAR, """
Connect a 25 cm cable to the colour sensor. Run it between the foot and the EV3. Tilt the robot back to plug it into port 3.
Koble en kabel på 25 cm til fargesensoren. Før den mellom foten og EV3. Vipp roboten bakover og sett pluggen i port 3.
Подключите кабель 25 см к датчику цвета. Проведите его между опорой и блоком EV3. Наклоните робота назад и вставьте штекер в порт 3.
Schließe ein 25 cm langes Kabel am Farbsensor an. Führe es zwischen Fuß und EV3 durch. Kippe den Roboter nach hinten und stecke es in Anschluss 3.
""")
CABLES[len(STEPS)] = {'25 cm': 1}

stage(88, 88, [.6,-.4,1], """
Feed a loose beam in from the back. The tyres should grip it and the guides should let it pass. Push short beams along with the next one.
Før en løs bjelke inn bakfra. Dekkene skal gripe den uten at den hekter seg i føringene. Skyv korte bjelker videre med den neste.
Вставьте сзади свободную балку. Шины должны захватить её, а направляющие пропустить. Короткую балку подтолкните следующей.
Schiebe hinten einen losen Träger ein. Die Reifen sollen ihn greifen, die Führungen ihn durchlassen. Schiebe kurze Träger mit dem nächsten weiter.
""")
show(slot)
arrow((0,-140,330), (0,-140,130))
near(100)

stage(88, 88, [0.65,-.4,-1], """
Your MR B3AM is ready. Check both cables from the back.
Din MR B3AM er ferdig. Sjekk begge kablene bakfra.
Ваш MR B3AM готов. Проверьте оба кабеля сзади.
Dein MR B3AM ist fertig. Prüfe beide Kabel von hinten.
""")
DETAILS[len(STEPS)] = [(REAR, range(count()), count(), count())]
for letter in ('', 'a'):
    PULL[label()+letter] = [(range(1,count()+1), (0,0,0))]

# To change AA cells, the EV3 and the panels come out together.
EXTRA = [(128, ['Change the batteries', 'Bytt batterier', 'Замена батареек', 'Batterien wechseln'])]
OFF = {128,129,130,131}
brick = range(338,345)
GONE = [(131,131,range(1,338))]
LID = {'131': (338,100)}

stage(88, 88, REAR, """
Only for AA batteries. Switch off the EV3. Unplug A at the top. Tilt the robot back and unplug 3 below.
Bare for AA-batterier. Slå av EV3. Trekk ut kabel A øverst. Vipp roboten bakover og trekk ut kabel 3 nederst.
Только для батареек AA. Выключите EV3. Отсоедините кабель A сверху. Наклоните робота назад и отсоедините кабель 3 снизу.
Nur für AA-Batterien. Schalte den EV3 aus. Ziehe oben Kabel A ab. Kippe den Roboter nach hinten und ziehe unten Kabel 3 ab.
""")

stage(88, 88, [0,-.6,-.8], """
Hold the EV3. Pull each red pin back one hole. Leave all four pins in the black beams.
Hold EV3 fast. Trekk hver røde pinne ett hull tilbake. La alle fire sitte i de svarte bjelkene.
Придерживайте блок EV3. Оттяните каждый красный штифт на одно отверстие. Оставьте все четыре в чёрных балках.
Halte den EV3 fest. Ziehe jeden roten Stift ein Loch zurück. Lass alle vier in den schwarzen Trägern.
""")
# The upper left pin would hit the sensor frame if pulled all the way out.
for pin_id,(side,z) in stops.items():
    for name in ('129','130'):
        POSE.setdefault(name, []).append(([pin_id], lambda p, m, s=side: ((p[0]+20*s,*p[1:]),m)))
    arrow(display(123*side,12,z), display(187*side,12,z))
pulled().append((tuple(stops), (0,0,0)))
ZOOM[label()] = 55

stage(88, 88, OPEN, """
Lift the EV3 out towards you. Keep both white panels on it.
Løft EV3 ut mot deg. La de to hvite panelene sitte på.
Выньте блок EV3 на себя. Оставьте обе белые панели на нём.
Hebe den EV3 zu dir heraus. Lass beide weißen Verkleidungen daran.
""")
pulled().append((brick,(0,-90,-120)))
for z in (-60,60):
    arrow(display(104,24,z), display(104,-92,z))

stage(88, 88, [-1,.5,.4], """
Open the lid and replace all six AA batteries. Close the lid. Put everything back in reverse order, keeping the cables free.
Åpne lokket og bytt alle seks AA-batteriene. Lukk lokket. Sett alt tilbake i motsatt rekkefølge uten å klemme kablene.
Откройте крышку и замените все шесть батареек AA. Закройте крышку. Соберите всё в обратном порядке, не зажимая кабели.
Öffne den Deckel und wechsle alle sechs AA-Batterien. Schließe den Deckel. Setze alles in umgekehrter Reihenfolge ein, ohne Kabel einzuklemmen.
""")
show(brick)
assert len(STEPS) == 131 and count() == 344

MARKS = True
# The cross socket of 32054 receives axle 4519 (92a, 99a). The reciprocal
# joint found inside the solid 4519 axle (#272, #286) has no mouth to mark.
UNSEEN = {92: dict(hole=1), 99: dict(hole=1)}
CLOSE, SECTIONS = {}, {}
COVER = [0.65, -0.4, -1]

# Cameras for the pin tips and the matching holes on the opposite face.
again(globals(), 10, [-0.95, -0.17, -0.25])
PULL["10a"] = [(range(33,41),(-445,0,0))]
again(globals(), 45, [-0.42, -0.17, -0.89])
again(globals(), 46, [0.74, -0.57, 0.35])
again(globals(), 55, [0.25, -0.17, -0.95], close=75)
again(globals(), 59, [0.76, 0.37, -0.53], close=75)
again(globals(), 60, [-0.78, -0.26, 0.56])
again(globals(), 73, [0.35, -0.57, -0.74])
again(globals(), 75, [0.35, -0.57, -0.74])
again(globals(), 82, [0.38, -0.74, 0.55], close=75)
# Only the four wheel ends, central beam holes and mating tower rails.
rails = [*range(190,205), *range(206,214)]
DETAILS[88] = [([-.84,-.37,.39], [i-1 for i in [*range(25,29), *range(67,75), *rails]], 213, 213)]
PULL["88a"] = [(rails, (-170,0,0))]
CLOSE["88a"] = 60
again(globals(), 94, [-0.67, -0.45, -0.58], close=54)
again(globals(), 101, [-0.67, -0.45, 0.58], close=54)
again(globals(), 111, [.6, -.75, .33], close=52)
again(globals(), 116, [.06, -.74, -.67], close=55)
again(globals(), 103, [-0.76, 0.37, 0.53], close=75)
again(globals(), 97, [-0.56, 0.62, -0.56], close=75, source='a')

for number, side in {
    2: [-0.79, -0.57, -0.21],
    22: [-0.76, -0.37, -0.53],
    29: [-0.24, -0.37, -0.9],
    31: [0.76, 0.37, 0.53],
    62: [-0.74, -0.57, -0.35],
    64: [-0.74, -0.57, -0.35],
    81: [-0.58, -0.57, -0.58],
    84: [-0.74, -0.57, -0.35],
    86: [-0.74, -0.57, 0.35],
    91: [0.74, -0.57, -0.35],
    92: [0.74, -0.57, -0.35],
    98: [0.74, -0.57, 0.35],
    99: [0.74, -0.57, 0.35],
    105: [0.76, 0.37, -0.53],
    110: [-0.45, -0.88, 0.12],
    112: [-0.58, -0.57, -0.58],
    115: [-0.66, -0.37, -0.66],
    116: [0.67, -0.57, -0.47],
}.items():
    STEPS[number-1] = (*STEPS[number-1][:4], side)

for n in (120,121):
    again(globals(), n, [-.55,-.45,-.8])
# Isolate the rails and EV3 without the white panels that hide the lower pins.
for n in (123,129):
    DETAILS[n] = [([0,-.6,-.8], range(331,338), count(), count())]
    PULL[f"{n}a"] = PULL[str(n)]
    ARROWS[f"{n}a"] = ARROWS[str(n)]
POSE['129a'] = POSE['129']
again(globals(), 124, [.3,-.55,1], close=45)
for n in (125,128):
    again(globals(), n, [-.4,.2,-1], close=76)

# Exposed axle lengths, drive gear spacing, and the parked red pins.
section(SECTIONS, 10, 25, 29, 33, hub=33)
section(SECTIONS, 21, 82, 78, 80)
section(SECTIONS, 27, 98, 97, 99, 100)
section(SECTIONS, 46, 146, 145)
section(SECTIONS, 49, 157, 156)
section(SECTIONS, 62, 192, 194)
section(SECTIONS, 69, 211, 200, 210)
section(SECTIONS, 72, 222, 181, 205, 223, eye=(0,0,-1))
section(SECTIONS, 73, 225, 226, 227, 230, eye=(0,0,-1), turn=3)
section(SECTIONS, 76, 236, 235, 237, 240, 241, 242, eye=(0,0,-1), turn=3)
section(SECTIONS, 83, 254, 242, 246, 255, eye=(0,0,-1), turn=3)
section(SECTIONS, 92, 272, 271, 274, 277)
section(SECTIONS, 99, 286, 285, 288, 291)
section(SECTIONS, 109, 314, 313)
section(SECTIONS, 109, 315, 316)
section(SECTIONS, 117, 336, 335, parked=True)
again(globals(), 122, [-.95,-.17,-.25], close=70)
ARROWS["122a"] = [(display(-104,-92,z), display(-104,-16,z)) for z in (-60,60)]


# Routes run from the device to the EV3. The plugs at the EV3 come free in step 128.
LEADS = {
    "A": dict(cm=25, device=181, brick=338, ways=[
        (124, dict(ends='device brick', points=[
            (76, -278, 0), (99, -278, 0), (140, -250, 50),
            (149, -193, 104), (162, -198, 157), (175, -262, 158),
            (185, -313, 111), (180, -317, 34), (163, -280, -18),
            (163, -256, -35)],
            flat={3: (0.6, -0.77, 0), 6: (-0.3, -0.9, 0.4)})),
        (128, dict(ends='device', points=[
            (76.0, -278.0, 0.0), (110.57, -278.0, -0.0), (154.89, -246.63, 50.31),
            (157.73, -188.75, 113.69), (152.5, -207.02, 150.74), (173.74, -254.19, 143.25),
            (196.39, -304.4, 128.81), (177.84, -326.5, 17.81), (170.12, -292.36, 30.12),
            (147.0, -270.0, 12.0)],
            flat={3: [0.532, -0.767, -0.028], 6: [-0.293, -0.845, 0.4]}, level=(0, -0.6, -0.8))),
    ]),
    "3": dict(cm=25, device=159, brick=338, ways=[
        (125, dict(ends='device brick', points=[
            (134.0, -134.0, 0.0), (184.84, -134.0, -0.0), (220.3, -117.73, 27.84),
            (230.5, -69.12, 18.94), (273.13, -54.74, -35.55), (281.38, -11.97, -70.07),
            (299.56, -1.11, -120.37), (299.71, -2.09, -206.98), (275.15, -7.88, -242.22),
            (243.5, -3.79, -247.61), (239.0, -0.91, -218.36), (239.0, -26.0, -208.0)],
            flat={3: [-0.084, 0.548, -0.658], 6: [0.796, -0.64, 0.003], 8: [0.623, -0.376, -0.132]})),
        (128, dict(ends='device', points=[
            (134.0, -134.0, 0.0), (173.73, -134.0, -0.0), (202.57, -107.32, 30.62),
            (244.97, -62.72, 6.37), (276.94, -51.01, -39.34), (273.31, -22.21, -71.67),
            (299.0, -1.69, -114.75), (300.74, -5.86, -203.64), (295.52, -16.11, -245.29),
            (249.11, -28.52, -289.0), (212.0, -21.0, -288.0)],
            flat={3: [-0.145, 0.541, -0.652], 6: [0.798, -0.645, 0.02]}, level=(0, -1, 0))),
    ]),
}
