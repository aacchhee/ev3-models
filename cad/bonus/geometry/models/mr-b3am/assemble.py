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
Push a blue axle pin into the cross hole of each red block, cross end first. Press the blocks into the outer top holes, round holes outside. Push a black pin into the middle hole.
Skyv en blå akselpinne inn i krysshullet i hver røde kloss med kryssenden først. Trykk klossene ned i de ytre hullene på toppen med de runde hullene utover. Skyv en svart pinne ned i det midterste hullet.
Вставьте в крестовое отверстие каждого красного блока синий осевой штифт крестовым концом. Вставьте блоки в крайние верхние отверстия круглыми отверстиями наружу. В среднее отверстие вставьте чёрный штифт.
Stecke in das Kreuzloch jedes roten Blocks einen blauen Achsstift, Kreuzende zuerst. Drücke die Blöcke in die äußeren oberen Löcher, die runden Löcher nach außen. Stecke einen schwarzen Stift in das mittlere Loch.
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
Work on the right side of the small frame. Push a black pin into its top hole and a long blue pin into its bottom hole, short end first. Press on a 5L beam with a black pin in its lowest hole.
Arbeid på høyre side av den lille rammen. Skyv en svart pinne inn i det øverste hullet og en lang blå pinne inn i det nederste, den korte enden først. Trykk på en 5L-bjelke med en svart pinne i det nederste hullet.
Работайте на правой стороне малой рамы. В верхнее отверстие вставьте чёрный штифт, в нижнее длинный синий коротким концом. Наденьте балку 5L с чёрным штифтом в нижнем отверстии.
Arbeite an der rechten Seite des kleinen Rahmens. Stecke in das obere Loch einen schwarzen Stift und in das untere einen langen blauen, kurzes Ende zuerst. Drücke einen 5L-Träger mit einem schwarzen Stift im untersten Loch auf.
""")
edge(-1)

stage(5, 5, [-1,-.65,-.45], """
Push a red 2L axle through the cross hole of a red block. Slide the cross hole of a black 2L beam onto it, the other hole points away from the frame. Press the block onto the blue and the black pin.
Skyv en rød 2L-aksel gjennom krysshullet i en rød kloss. Sett krysshullet i en svart 2L-bjelke på den, det andre hullet peker bort fra rammen. Trykk klossen på den blå og den svarte pinnen.
Проденьте красную ось 2L через крестовое отверстие красного блока. Наденьте на неё крестовым отверстием чёрную балку 2L, другое отверстие смотрит от рамы. Наденьте блок на синий и чёрный штифты.
Schiebe eine rote 2L-Achse durch das Kreuzloch eines roten Blocks. Stecke das Kreuzloch eines schwarzen 2L-Trägers darauf, das andere Loch zeigt vom Rahmen weg. Drücke den Block auf den blauen und den schwarzen Stift.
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
Push a long blue pin into the middle top hole, short end first, and black pins into the two holes beside it. Press on a 5L beam. The blue pin sticks out at the top.
Skyv en lang blå pinne ned i midthullet på toppen, den korte enden først, og svarte pinner i de to hullene ved siden av. Trykk på en 5L-bjelke. Den blå pinnen stikker opp.
Вставьте в среднее верхнее отверстие длинный синий штифт коротким концом, а в два отверстия рядом чёрные штифты. Наденьте балку 5L. Синий штифт выступает сверху.
Stecke einen langen blauen Stift in das mittlere obere Loch, kurzes Ende zuerst, und schwarze Stifte in die zwei Löcher daneben. Drücke einen 5L-Träger auf. Der blaue Stift steht oben heraus.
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
second([1,-.45,-.7], (rail, (0,0,0)), zoom=70)
POSE[label()+'a'] = [(rail, lambda pos, m: ((pos[0], pos[1]-36, pos[2]), m))]
ARROWS[label()+'a'] = [[(x,-26,0), (x,-6,0)] for x in (40,)]

stage(19, 19, GEARS, """
Push two grey 3L axles through the outer holes of two red blocks. On one side the axles are level with the block, on the other they stick out one hole. Push a black pin into the middle of each block from above.
Skyv to grå 3L-aksler gjennom de ytre hullene i to røde klosser. På den ene siden er akslene jevne med klossen, på den andre stikker de ut ett hull. Skyv en svart pinne ned midt i hver kloss.
Проденьте две серые оси 3L через крайние отверстия двух красных блоков. С одной стороны оси вровень с блоком, с другой выступают на одно отверстие. Вставьте сверху в середину каждого блока чёрный штифт.
Schiebe zwei graue 3L-Achsen durch die äußeren Löcher von zwei roten Blöcken. Auf einer Seite sind die Achsen bündig mit dem Block, auf der anderen stehen sie ein Loch heraus. Stecke von oben in die Mitte jedes Blocks einen schwarzen Stift.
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
Build the tray support on the table. Lay a 3×5 L beam flat and count the long arm from its end. Push black pins from above into holes 1, 3 and 5 and into the next hole on the short arm.
Bygg støtten til rampen på bordet. Legg en 3×5-vinkelbjelke flatt, og tell den lange armen fra enden. Skyv svarte pinner ovenfra inn i hull 1, 3 og 5 og i det neste hullet på den korte armen.
Соберите на столе опору лотка. Положите угловую балку 3×5 плашмя и считайте длинное плечо от его конца. Вставьте сверху чёрные штифты в отверстия 1, 3 и 5 и в следующее отверстие короткого плеча.
Baue den Halter der Rutsche auf dem Tisch. Lege einen 3×5-Winkelträger flach hin und zähle den langen Arm von seinem Ende. Stecke von oben schwarze Stifte in Loch 1, 3 und 5 und in das nächste Loch des kurzen Arms.
""", True)
put(32526, black, -40, 0, -120, 'Zyx')
way(y=-60)
for x,z in ((-40,-120),(0,-120),(40,-120),(40,-140)):
    pin(x, -10, z, 'yxZ')

stage(21, 21, GEARS, """
Push a black ball pin down into the end hole of the short arm of a 2×4 L beam. From below, push black pins into the corner hole and the hole next to it. The red 2L axle joins both cross holes.
Skyv en svart kulepinne ned i endehullet på den korte armen av en 2×4-vinkelbjelke. Skyv svarte pinner nedenfra inn i hjørnehullet og hullet ved siden av. Den røde 2L-akselen kobler de to krysshullene.
Вставьте сверху чёрный шаровой штифт в крайнее отверстие короткого плеча угловой балки 2×4. Снизу вставьте чёрные штифты в угловое и в соседнее отверстие. Красная ось 2L соединяет два крестовых отверстия.
Stecke von oben einen schwarzen Kugelstift in das Endloch des kurzen Arms eines 2×4-Winkelträgers. Stecke von unten schwarze Stifte in das Eckloch und das Loch daneben. Die rote 2L-Achse verbindet die zwei Kreuzlöcher.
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
Push a 6L axle through a red fork. One end sticks out one hole further than the other. Slide a yellow half bush onto each end, up to the fork.
Skyv en 6L-aksel gjennom en rød gaffel. Den ene enden stikker ut ett hull lenger enn den andre. Skyv en gul halvbøssing på hver ende, helt inn til gaffelen.
Проденьте ось 6L через красную вилку. Один конец выступает на одно отверстие дальше другого. На каждый конец наденьте жёлтую полувтулку вплотную к вилке.
Schiebe eine 6L-Achse durch eine rote Gabel. Ein Ende steht ein Loch weiter heraus als das andere. Schiebe auf jedes Ende eine gelbe Halbbuchse bis an die Gabel.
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
Push a blue axle pin into the cross hole of two red blocks, from below and cross end first. Slide the round holes of the blocks onto the axle, up to the half bushes.
Skyv en blå akselpinne inn i krysshullet i to røde klosser, nedenfra og med kryssenden først. Skyv de runde hullene i klossene på akselen, helt inn til halvbøssingene.
Вставьте снизу в крестовые отверстия двух красных блоков по синему осевому штифту, крестовым концом. Наденьте блоки круглыми отверстиями на ось вплотную к полувтулкам.
Stecke von unten in das Kreuzloch von zwei roten Blöcken je einen blauen Achsstift, Kreuzende zuerst. Schiebe die runden Löcher der Blöcke auf die Achse bis an die Halbbuchsen.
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
Join the two white panels of the tray with two black pins, flat sides together. Push two more black pins down into the front holes of the foot, one in each panel.
Sett sammen de to hvite panelene til rampen med to svarte pinner, de flate sidene mot hverandre. Skyv to svarte pinner til ned i de fremste hullene i foten, én i hvert panel.
Соедините две белые панели лотка двумя чёрными штифтами, плоскими сторонами друг к другу. Вставьте сверху ещё два чёрных штифта в передние отверстия основания, по одному в каждую панель.
Verbinde die zwei weißen Verkleidungen der Rutsche mit zwei schwarzen Stiften, die flachen Seiten aneinander. Stecke zwei weitere schwarze Stifte von oben in die vorderen Löcher des Fußes, einen in jede Verkleidung.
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
Build the lever. Push black pins into holes 1, 3, 4 and 5 of a 5L beam, counted from the top. Press a 3L beam onto the upper two and a red block onto the lower two, its cross hole at the bottom.
Bygg armen. Skyv svarte pinner inn i hull 1, 3, 4 og 5 i en 5L-bjelke, talt ovenfra. Trykk en 3L-bjelke på de to øverste og en rød kloss på de to nederste, med krysshullet nederst.
Соберите рычаг. Вставьте чёрные штифты в отверстия 1, 3, 4 и 5 балки 5L, считая сверху. На два верхних наденьте балку 3L, на два нижних красный блок крестовым отверстием вниз.
Baue den Hebel. Stecke schwarze Stifte in Loch 1, 3, 4 und 5 eines 5L-Trägers, von oben gezählt. Drücke auf die oberen zwei einen 3L-Träger und auf die unteren zwei einen roten Block, das Kreuzloch unten.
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
Put the robot aside. Join a red block with two holes side by side and a red fork, all four round holes on the same side. Push a red 2L axle through both.
Sett roboten til side. Sett sammen en rød kloss med to hull ved siden av hverandre og en rød gaffel med alle fire runde hull samme vei. Skyv en rød 2L-aksel gjennom begge.
Отставьте робота. Соедините красный блок с двумя отверстиями рядом и красную вилку, все четыре круглых отверстия смотрят в одну сторону. Проденьте через них красную ось 2L.
Stelle den Roboter beiseite. Setze einen roten Block mit zwei Löchern nebeneinander und eine rote Gabel zusammen, alle vier runden Löcher in dieselbe Richtung. Schiebe eine rote 2L-Achse durch beide.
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
Press a 3×5 L beam onto the left pair of pins, corner at the top and short arm to the left. Press a double-bent beam onto the right pair with holes 5 and 7 from the top.
Trykk en 3×5-vinkelbjelke på det venstre paret, med hjørnet øverst og den korte armen mot venstre. Trykk en dobbeltbøyd bjelke på det høyre paret med hull 5 og 7, talt ovenfra.
Наденьте на левую пару штифтов угловую балку 3×5, угол вверху, короткое плечо влево. На правую пару наденьте дважды изогнутую балку отверстиями 5 и 7, считая сверху.
Drücke auf das linke Stiftpaar einen 3×5-Winkelträger, die Ecke oben und den kurzen Arm nach links. Drücke auf das rechte Paar einen doppelt gebogenen Träger mit Loch 5 und 7 von oben.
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
Turn the unit around. Push two long blue pins through the round holes at the end of the bent foot, long end first. They stick out one hole on both sides.
Snu enheten. Skyv to lange blå pinner gjennom de runde hullene ytterst på den bøyde foten, den lange enden først. De stikker ut ett hull på begge sider.
Поверните узел. Проденьте два длинных синих штифта через круглые отверстия на конце изогнутой ноги, длинным концом вперёд. Они выступают на одно отверстие с обеих сторон.
Drehe die Einheit um. Schiebe zwei lange blaue Stifte durch die runden Löcher am Ende des gebogenen Fußes, langes Ende zuerst. Sie stehen auf beiden Seiten ein Loch heraus.
""", True)
way(x=-80)
for z in (-20,-40):
    pin(100, 0, z, 'xyz', 6558)

stage(32, 32, BACK, """
Push a blue axle pin into the cross hole of two red blocks, cross end first. Press a block onto the long blue pins from each side. The new pins point up.
Skyv en blå akselpinne inn i krysshullet i to røde klosser med kryssenden først. Trykk en kloss på de lange blå pinnene fra hver side. De nye pinnene peker opp.
Вставьте в крестовые отверстия двух красных блоков по синему осевому штифту крестовым концом. Наденьте с каждой стороны по блоку на длинные синие штифты. Новые штифты смотрят вверх.
Stecke in das Kreuzloch von zwei roten Blöcken je einen blauen Achsstift, Kreuzende zuerst. Drücke von jeder Seite einen Block auf die langen blauen Stifte. Die neuen Stifte zeigen nach oben.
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
Build the sensor frame on the table. Lay a grey block with four pins flat. Push black pins into its two upper holes and one into the middle hole on the side.
Bygg sensorrammen på bordet. Legg en grå kloss med fire pinner flatt. Skyv svarte pinner ned i de to øvre hullene og én inn i midthullet på siden.
Соберите на столе раму датчика. Положите плашмя серый блок с четырьмя штифтами. Вставьте чёрные штифты в два верхних отверстия и один в среднее боковое.
Baue den Sensorrahmen auf dem Tisch. Lege einen grauen Block mit vier Stiften flach hin. Stecke schwarze Stifte in seine zwei oberen Löcher und einen in das mittlere Loch an der Seite.
""", True)
put(48989, grey, 60, -80, 0, 'yzx')
way(y=-60)
for z in (-20,20):
    pin(60, -90, z, 'yxZ')
way(x=70)
pin(70, -80, 0)

stage(35, 35, OPEN, """
Press a second grey block onto the two upright pins. Push a T beam onto the pins at the front: its crossbar onto the upper block, its middle hole onto the black pin.
Trykk en grå kloss til på de to loddrette pinnene. Skyv en T-bjelke på pinnene foran: tverrstykket på den øverste klossen og midthullet på den svarte pinnen.
Наденьте второй серый блок на два вертикальных штифта. Спереди наденьте на штифты Т-образную балку: перекладину на верхний блок, среднее отверстие на чёрный штифт.
Drücke einen zweiten grauen Block auf die zwei senkrechten Stifte. Schiebe vorn einen T-Träger auf die Stifte: das Querstück auf den oberen Block, das mittlere Loch auf den schwarzen Stift.
""", True)
put(48989, grey, 60, -100, 0, 'yzx')
pose([count()], lambda pos, m: ((pos[0], pos[1]-70, pos[2]), m))
for z in (-20,20):
    arrow((60,-158,z), (60,-112,z))
way(x=100)
put(60484, black, 80, -60, 0, 'ZxY')

stage(36, 36, OPEN, """
Push a grey tube onto each free pin of the lower block. Push a long blue pin into the middle hole of the crossbar, long end first. Push a black pin into the bottom hole of the T beam.
Skyv et grått rør på hver ledige pinne på den nederste klossen. Skyv en lang blå pinne inn i midthullet på tverrstykket med den lange enden først. Skyv en svart pinne inn i det nederste hullet i T-bjelken.
На каждый свободный штифт нижнего блока наденьте серую трубку. В среднее отверстие перекладины вставьте длинный синий штифт длинным концом. В нижнее отверстие Т-образной балки вставьте чёрный штифт.
Schiebe auf jeden freien Stift des unteren Blocks ein graues Rohr. Stecke einen langen blauen Stift mit dem langen Ende zuerst in das mittlere Loch des Querstücks. Stecke einen schwarzen Stift in das untere Loch des T-Trägers.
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
Slide the middle hole of the sensor bracket onto one axle, the lens faces the other axle. Slide a red bush onto the other axle. Press a second red block onto both axles.
Skyv midthullet i sensorfestet på den ene akselen, linsen peker mot den andre akselen. Skyv en rød bøssing på den andre akselen. Trykk en rød kloss til på begge akslene.
Наденьте датчик средним отверстием крепления на одну ось, объектив смотрит на другую ось. На другую ось наденьте красную втулку. На обе оси наденьте второй красный блок.
Schiebe das Mittelloch der Sensorhalterung auf eine Achse, die Linse zeigt zur anderen Achse. Schiebe auf die andere Achse eine rote Buchse. Drücke einen zweiten roten Block auf beide Achsen.
""", MORE)
way(z=-85)
put(95650, white, 100, -180, 0, 'zYx')
put(3713, red, 60, -180, 0)
way(z=-150)
put(32184, red, 80, -180, -20, 'zxy')

stage(39, 39, GEARS, """
Push a black pin down into each red block. Push a black pin into the round hole of two red elbows. Slide the elbows onto the ends of the axle on the lens side, their pins point the same way as the lens.
Skyv en svart pinne ned i hver røde kloss. Skyv en svart pinne inn i det runde hullet i to røde vinkler. Skyv vinklene på endene av akselen på linsesiden, pinnene peker samme vei som linsen.
Вставьте сверху в каждый красный блок чёрный штифт. Вставьте чёрный штифт в круглое отверстие двух красных уголков. Наденьте уголки на концы оси со стороны объектива, штифты смотрят туда же, куда объектив.
Stecke von oben in jeden roten Block einen schwarzen Stift. Stecke einen schwarzen Stift in das runde Loch von zwei roten Winkeln. Schiebe die Winkel auf die Enden der Achse auf der Linsenseite, die Stifte zeigen wie die Linse.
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
Press the sensor frame onto the wall. The elbow pins go into the top corners of the small frame. The four grey pins go into the middle holes where the two frames meet.
Trykk sensorrammen på veggen. Pinnene i vinklene går inn i de øverste hjørnene på den lille rammen. De fire grå pinnene går inn i midthullene der de to rammene møtes.
Прижмите раму датчика к стенке. Штифты уголков входят в верхние углы малой рамы. Четыре серых штифта входят в средние отверстия, где сходятся две рамы.
Drücke den Sensorrahmen an die Wand. Die Stifte der Winkel gehen in die oberen Ecken des kleinen Rahmens. Die vier grauen Stifte gehen in die Mittellöcher, wo sich beide Rahmen treffen.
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
Push two long blue pins into a T beam from above, short end first. One goes into the middle of the crossbar, one next to it in the stem. Press on a 3L beam and push a black pin into its free hole.
Skyv to lange blå pinner ned i en T-bjelke med den korte enden først. Den ene går midt i tverrstykket, den andre ved siden av i stammen. Trykk på en 3L-bjelke, og skyv en svart pinne ned i det ledige hullet.
Вставьте сверху в Т-образную балку два длинных синих штифта коротким концом. Один идёт в середину перекладины, другой рядом в ножку. Наденьте балку 3L и вставьте чёрный штифт в её свободное отверстие.
Stecke von oben zwei lange blaue Stifte in einen T-Träger, kurzes Ende zuerst. Einer kommt in die Mitte des Querstücks, einer daneben in den Stiel. Drücke einen 3L-Träger auf und stecke einen schwarzen Stift in sein freies Loch.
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
Build the motor tower on the table. Push four black pins into the front of the medium motor, around the red hub. Push two black pins into each side, close to the front.
Bygg motortårnet på bordet. Skyv fire svarte pinner inn i fronten på den mellomstore motoren, rundt det røde navet. Skyv to svarte pinner inn på hver side, nær fronten.
Соберите на столе башню мотора. Вставьте четыре чёрных штифта спереди в средний мотор вокруг красной ступицы. С каждой стороны вставьте по два чёрных штифта ближе к передней стороне.
Baue den Motorturm auf dem Tisch. Stecke vier schwarze Stifte vorn in den mittleren Motor, rund um die rote Nabe. Stecke auf jeder Seite zwei schwarze Stifte nahe der Vorderseite ein.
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
Make two of these. Push a grey 7L axle into one end hole of a red block until it is level with the back. Push a blue axle pin into the other end hole, cross end first.
Lag to av disse. Skyv en grå 7L-aksel inn i det ene endehullet i en rød kloss til den er jevn med baksiden. Skyv en blå akselpinne inn i det andre endehullet med kryssenden først.
Соберите два таких узла. Вставьте серую ось 7L в одно крайнее отверстие красного блока, пока она не станет вровень с задней стороной. В другое крайнее отверстие вставьте синий осевой штифт крестовым концом.
Baue zwei davon. Schiebe eine graue 7L-Achse in ein Endloch eines roten Blocks, bis sie hinten bündig ist. Stecke in das andere Endloch einen blauen Achsstift, Kreuzende zuerst.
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
Build the core of the tower. Push a black pin into the middle hole of a 9L beam. On the other side, press a grey block with four pins into the upper three holes and one into the lower three.
Bygg kjernen i tårnet. Skyv en svart pinne inn i midthullet i en 9L-bjelke. På den andre siden trykker du en grå kloss med fire pinner i de tre øverste hullene og én i de tre nederste.
Соберите середину башни. Вставьте чёрный штифт в среднее отверстие балки 9L. С другой стороны вставьте серый блок с четырьмя штифтами в три верхних отверстия и такой же в три нижних.
Baue den Kern des Turms. Stecke einen schwarzen Stift in das Mittelloch eines 9L-Trägers. Drücke auf der anderen Seite einen grauen Block mit vier Stiften in die oberen drei Löcher und einen in die unteren drei.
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
Turn the tower around. Press the second 13L beam onto the two motor pins, the black pin and both axles. Press a 15L beam onto the front with holes 2 and 4 on the motor pins and hole 15 on the long blue pin.
Snu tårnet. Trykk den andre 13L-bjelken på de to motorpinnene, den svarte pinnen og begge akslene. Trykk en 15L-bjelke på fronten med hull 2 og 4 på motorpinnene og hull 15 på den lange blå pinnen.
Поверните башню. Наденьте вторую балку 13L на два штифта мотора, чёрный штифт и обе оси. Спереди наденьте балку 15L отверстиями 2 и 4 на штифты мотора и отверстием 15 на длинный синий штифт.
Drehe den Turm um. Drücke den zweiten 13L-Träger auf die zwei Motorstifte, den schwarzen Stift und beide Achsen. Drücke vorn einen 15L-Träger auf, Loch 2 und 4 auf die Motorstifte und Loch 15 auf den langen blauen Stift.
""", True)
way(z=90)
bar(13, -100, -180, 40, 'Xzy')
way(x=-90)
bar(15, -120, -180, 0, 'zxy')

stage(49, 49, BACK, """
Push a blue axle pin into one end hole of two red blocks, cross end first. Press each block onto a long axle end. The blue pins go into holes 5 and 11 of the 13L beam.
Skyv en blå akselpinne inn i det ene endehullet i to røde klosser med kryssenden først. Trykk hver kloss på en lang akselende. De blå pinnene går inn i hull 5 og 11 i 13L-bjelken.
Вставьте в крайнее отверстие двух красных блоков по синему осевому штифту крестовым концом. Наденьте каждый блок на конец длинной оси. Синие штифты входят в отверстия 5 и 11 балки 13L.
Stecke in ein Endloch von zwei roten Blöcken je einen blauen Achsstift, Kreuzende zuerst. Drücke jeden Block auf ein langes Achsende. Die blauen Stifte gehen in Loch 5 und 11 des 13L-Trägers.
""", True)
for y in (-180,-60):
    way(z=70)
    pin(-100, y-40, 50, 'zyX', 43093)
    way(z=130)
    put(32184, red, -100, y-20, 60, 'zyX')

stage(50, 50, OPEN, """
Turn the motor end of the tower to you. Push a grey 5L axle through a black 12-tooth gear and through the upper hole of each grey block, until the gear touches the block. One hole of the axle stays free behind the gear.
Snu motorenden av tårnet mot deg. Skyv en grå 5L-aksel gjennom et svart tannhjul med 12 tenner og gjennom det øverste hullet i hver grå kloss, til tannhjulet ligger inntil klossen. Ett hull av akselen er fritt bak tannhjulet.
Поверните башню к себе задней стороной мотора. Проденьте серую ось 5L через чёрную шестерню с 12 зубьями и верхнее отверстие каждого серого блока, пока шестерня не коснётся блока. За шестернёй остаётся свободным одно отверстие оси.
Drehe die Motorseite des Turms zu dir. Schiebe je eine graue 5L-Achse durch ein schwarzes Zahnrad mit 12 Zähnen und das obere Loch jedes grauen Blocks, bis das Zahnrad anliegt. Hinter dem Zahnrad bleibt ein Loch der Achse frei.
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
Push a blue axle pin into the cross hole of two 2×4 L beams and a black pin into the hole next to the corner. Press the short arms onto the motor pins beside the red hub. The long arms point down.
Skyv en blå akselpinne inn i krysshullet i to 2×4-vinkelbjelker og en svart pinne inn i hullet ved siden av hjørnet. Trykk de korte armene på motorpinnene ved siden av det røde navet. De lange armene peker ned.
Вставьте в две угловые балки 2×4 по синему осевому штифту в крестовое отверстие и по чёрному штифту рядом с углом. Наденьте короткие плечи на штифты мотора рядом с красной ступицей. Длинные плечи смотрят вниз.
Stecke in zwei 2×4-Winkelträger je einen blauen Achsstift ins Kreuzloch und einen schwarzen Stift in das Loch neben der Ecke. Drücke die kurzen Arme auf die Motorstifte neben der roten Nabe. Die langen Arme zeigen nach unten.
""", True)
for s in sides:
    way(x=-60)
    put(32140, black, -120, -220, s*40, 'ZxY' if s>0 else 'zXY')
    way(x=-125)
    pin(-130, -260, s*40)
    pin(-130, -220, s*40, 'xyz', 43093)

stage(52, 52, GEARS, """
Push a grey 3L axle through hole 3 of the 15L beam into the red motor hub. Slide the small tan gear onto it, teeth towards you. Push a black pin into hole 1.
Skyv en grå 3L-aksel gjennom hull 3 i 15L-bjelken og inn i det røde motornavet. Skyv det lille lysebrune tannhjulet på akselen med tennene mot deg. Skyv en svart pinne inn i hull 1.
Проденьте серую ось 3L через отверстие 3 балки 15L в красную ступицу мотора. Наденьте на неё малую бежевую шестерню зубьями к себе. В отверстие 1 вставьте чёрный штифт.
Schiebe eine graue 3L-Achse durch Loch 3 des 15L-Trägers in die rote Motornabe. Schiebe das kleine beige Zahnrad darauf, die Zähne zu dir. Stecke einen schwarzen Stift in Loch 1.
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
Slide a red bush onto a black 6L axle: two holes stay free below it, three above. Push a blue axle pin into each end of two red joiners, cross end first. Slide a joiner onto each end of the axle.
Skyv en rød bøssing på en svart 6L-aksel: to hull står fritt under den, tre over. Skyv en blå akselpinne inn i hver ende av to røde koblinger med kryssenden først. Skyv en kobling på hver ende av akselen.
Наденьте красную втулку на чёрную ось 6L: снизу остаётся два отверстия, сверху три. Вставьте в каждый конец двух красных соединителей синий осевой штифт крестовым концом. Наденьте по соединителю на каждый конец оси.
Schiebe eine rote Buchse auf eine schwarze 6L-Achse: Unter ihr bleiben zwei Löcher frei, darüber drei. Stecke in jedes Ende von zwei roten Verbindern einen blauen Achsstift, Kreuzende zuerst. Schiebe auf jedes Achsende einen Verbinder.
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
Hold two long white panels with their tips down. Join their thick ends with a grey double pin.
Hold to lange hvite paneler med spissene ned. Koble de tykke endene med en grå dobbeltpinne.
Держите две длинные белые панели остриями вниз. Соедините их толстые концы серым двойным штифтом.
Halte zwei lange weiße Verkleidungen mit den Spitzen nach unten. Verbinde ihre dicken Enden mit einem grauen Doppelstift.
""", BOX)
put(87082, grey, -180, -280, 0, 'zxy')
way(z=-90)
put(64393, white, -140, -300, -40, 'zxy')
way(z=90)
put(64681, white, -140, -300, 40, 'zxy')

stage(58, 58, GEARS, """
Press a grey block with four pins down onto both panels. From the front, push two long blue pins through it, long end first. Push a black pin into the middle of the double pin.
Trykk en grå kloss med fire pinner ned på begge panelene. Skyv to lange blå pinner gjennom den forfra med den lange enden først. Skyv en svart pinne inn midt i dobbeltpinnen.
Вставьте серый блок с четырьмя штифтами сверху в обе панели. Спереди проденьте через него два длинных синих штифта длинным концом. В середину двойного штифта вставьте чёрный штифт.
Drücke einen grauen Block mit vier Stiften von oben auf beide Verkleidungen. Schiebe von vorn zwei lange blaue Stifte hindurch, langes Ende zuerst. Stecke einen schwarzen Stift in die Mitte des Doppelstifts.
""", MORE)
put(48989, grey, -160, -320, 0, 'Xzy')
way(x=-105)
for s in sides:
    pin(-160, -320, 20*s, 'xyz', 6558)
way(x=-75)
pin(-190, -280, 0)
pose([count()-i for i in (1,2,3)], lambda pos, m: ((pos[0], pos[1]-75, pos[2]), m))
for s in sides:
    arrow((-160,-363,20*s), (-160,-313,20*s))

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
Press a red 11L beam onto the two black and three blue pins at the front. Push a grey 3L axle down through the grey block into the red tube. Press a 3L beam on top.
Trykk en rød 11L-bjelke på de to svarte og tre blå pinnene foran. Skyv en grå 3L-aksel ned gjennom den grå klossen og inn i det røde røret. Trykk en 3L-bjelke på toppen.
Спереди наденьте красную балку 11L на два чёрных и три синих штифта. Сверху проденьте серую ось 3L через серый блок в красную трубку. Сверху наденьте балку 3L.
Drücke vorn einen roten 11L-Träger auf die zwei schwarzen und drei blauen Stifte. Schiebe eine graue 3L-Achse von oben durch den grauen Block in das rote Rohr. Drücke oben einen 3L-Träger auf.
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
Push two black pins into the front of a short white panel and one into its side. Push a blue axle pin into the cross hole of a red block, cross end first. Press the block onto the two front pins.
Skyv to svarte pinner inn foran i et kort hvitt panel og én inn i siden. Skyv en blå akselpinne inn i krysshullet i en rød kloss med kryssenden først. Trykk klossen på de to pinnene foran.
Вставьте два чёрных штифта спереди в короткую белую панель и один сбоку. Вставьте синий осевой штифт крестовым концом в крестовое отверстие красного блока. Наденьте блок на два передних штифта.
Stecke zwei schwarze Stifte vorn in eine kurze weiße Verkleidung und einen in ihre Seite. Stecke einen blauen Achsstift in das Kreuzloch eines roten Blocks, Kreuzende zuerst. Drücke den Block auf die zwei vorderen Stifte.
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
Turn the robot around and slide the tower onto the gear wall. The red blocks on both sides go onto the four wheel axles, and the two small gears go between the large ones. If they catch, turn a wheel a little.
Snu roboten og skyv tårnet på tannhjulsveggen. De røde klossene på begge sider går på de fire hjulakslene, og de to små tannhjulene går inn mellom de store. Hvis de hekter seg, dreier du litt på et hjul.
Поверните робота и наденьте башню на стенку с шестернями. Красные блоки с обеих сторон садятся на четыре оси колёс, а две малые шестерни входят между большими. Если они цепляются, немного поверните колесо.
Drehe den Roboter um und schiebe den Turm auf die Zahnradwand. Die roten Blöcke auf beiden Seiten kommen auf die vier Radachsen, die zwei kleinen Zahnräder zwischen die großen. Wenn sie haken, drehe ein Rad etwas.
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
Build a guide on the table. Push a grey 3L axle into the grey connector until it is level on the far side. Push a tan 4L axle into the side socket, short ribbed end first.
Bygg en føring på bordet. Skyv en grå 3L-aksel inn i den grå koblingen til den er jevn på den andre siden. Skyv en lysebrun 4L-aksel inn i sidehullet med den korte riflede enden først.
Соберите на столе направляющую. Вставьте серую ось 3L в серый соединитель вровень с другой стороной. Вставьте в боковое гнездо бежевую ось 4L коротким ребристым концом.
Baue auf dem Tisch eine Führung. Schiebe eine graue 3L-Achse in den grauen Verbinder, bis sie auf der anderen Seite bündig ist. Stecke eine beige 4L-Achse mit dem kurzen gerippten Ende in die seitliche Buchse.
""", """
Push two black pins into the short arm of a 2×4 L beam. Slide its cross hole onto the 3L axle, short arm up. Press the open end of a red pin with stop onto the axle.
Skyv to svarte pinner inn i den korte armen på en 2×4-vinkelbjelke. Skyv krysshullet på 3L-akselen med den korte armen opp. Trykk den åpne enden av en rød stoppepinne på akselen.
Вставьте два чёрных штифта в короткое плечо угловой балки 2×4. Наденьте её крестовым отверстием на ось 3L, короткое плечо вверх. На конец оси наденьте полым концом красный штифт с упором.
Stecke zwei schwarze Stifte in den kurzen Arm eines 2×4-Winkelträgers. Schiebe sein Kreuzloch auf die 3L-Achse, kurzer Arm nach oben. Drücke das offene Ende eines roten Anschlagstifts auf die Achse.
""", """
Push a red 2L axle into the lower cross hole of a long bent beam and press a red block onto it, pointing up. Push a blue axle pin into the upper cross hole, cross end first.
Skyv en rød 2L-aksel inn i det nederste krysshullet i en lang bøyd bjelke, og trykk på en rød kloss som peker opp. Skyv en blå akselpinne inn i det øverste krysshullet med kryssenden først.
Вставьте красную ось 2L в нижнее крестовое отверстие длинной изогнутой балки и наденьте на неё красный блок, направленный вверх. В верхнее крестовое отверстие вставьте синий осевой штифт крестовым концом.
Stecke eine rote 2L-Achse in das untere Kreuzloch eines langen gebogenen Trägers und drücke einen roten Block darauf, der nach oben zeigt. Stecke in das obere Kreuzloch einen blauen Achsstift, Kreuzende zuerst.
""", """
Slide the bent beam onto the tan axle with hole 3, counted from the bottom. The axle goes on through the upper cross hole of the red block.
Skyv den bøyde bjelken på den lysebrune akselen med hull 3, talt nedenfra. Akselen går videre gjennom det øverste krysshullet i den røde klossen.
Наденьте изогнутую балку на бежевую ось отверстием 3, считая снизу. Дальше ось проходит через верхнее крестовое отверстие красного блока.
Schiebe den gebogenen Träger mit Loch 3, von unten gezählt, auf die beige Achse. Die Achse geht weiter durch das obere Kreuzloch des roten Blocks.
""", """
Push a blue axle pin into the lower cross hole of the short bent beam, cross end first. Press this beam against the long one, both blue pins go in. Press the cross hole of a 2L beam onto the tan axle.
Skyv en blå akselpinne inn i det nederste krysshullet i den korte bøyde bjelken med kryssenden først. Trykk bjelken mot den lange, begge de blå pinnene går inn. Trykk krysshullet i en 2L-bjelke på den lysebrune akselen.
Вставьте синий осевой штифт крестовым концом в нижнее крестовое отверстие короткой изогнутой балки. Прижмите её к длинной, оба синих штифта входят в отверстия. Наденьте на бежевую ось балку 2L крестовым отверстием.
Stecke einen blauen Achsstift in das untere Kreuzloch des kurzen gebogenen Trägers, Kreuzende zuerst. Drücke ihn an den langen, beide blauen Stifte gehen hinein. Drücke das Kreuzloch eines 2L-Trägers auf die beige Achse.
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
Turn the guide upright. Push it in (small picture): the two black pins go into the grey frame.
Vri føringen opp så den står rett. Skyv den inn (lite bilde): de to svarte pinnene går inn i den grå rammen.
Поверните направляющую прямо. Вставьте её до упора (малый рисунок): два чёрных штифта входят в серую раму.
Drehe die Führung aufrecht. Schiebe sie hinein (kleines Bild): Die zwei schwarzen Stifte gehen in den grauen Rahmen.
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
Push two black pins into the short arm of a 2×4 L beam. Slide its cross hole onto the 3L axle, short arm up, and press a red pin with stop onto the axle.
Skyv to svarte pinner inn i den korte armen på en 2×4-vinkelbjelke. Skyv krysshullet på 3L-akselen med den korte armen opp, og trykk en rød stoppepinne på akselen.
Вставьте два чёрных штифта в короткое плечо угловой балки 2×4. Наденьте её крестовым отверстием на ось 3L, короткое плечо вверх, и наденьте на ось красный штифт с упором.
Stecke zwei schwarze Stifte in den kurzen Arm eines 2×4-Winkelträgers. Schiebe sein Kreuzloch auf die 3L-Achse, kurzer Arm nach oben, und drücke einen roten Anschlagstift auf die Achse.
""", """
Push a red 2L axle into the lower cross hole of the second long bent beam and press a red block onto it. Push a blue axle pin into the upper cross hole, cross end first.
Skyv en rød 2L-aksel inn i det nederste krysshullet i den andre lange bøyde bjelken, og trykk på en rød kloss. Skyv en blå akselpinne inn i det øverste krysshullet med kryssenden først.
Вставьте красную ось 2L в нижнее крестовое отверстие второй длинной изогнутой балки и наденьте на неё красный блок. В верхнее крестовое отверстие вставьте синий осевой штифт крестовым концом.
Stecke eine rote 2L-Achse in das untere Kreuzloch des zweiten langen gebogenen Trägers und drücke einen roten Block darauf. Stecke in das obere Kreuzloch einen blauen Achsstift, Kreuzende zuerst.
""", """
Slide the bent beam onto the tan axle with hole 3 from the bottom, and the upper cross hole of the red block after it.
Skyv den bøyde bjelken på den lysebrune akselen med hull 3 nedenfra, og det øverste krysshullet i den røde klossen etter.
Наденьте изогнутую балку на бежевую ось отверстием 3 снизу, а за ней верхнее крестовое отверстие красного блока.
Schiebe den gebogenen Träger mit Loch 3 von unten auf die beige Achse und dahinter das obere Kreuzloch des roten Blocks.
""", """
Push a blue axle pin into the lower cross hole of the short bent beam. Press this beam against the long one and a 2L beam onto the tan axle.
Skyv en blå akselpinne inn i det nederste krysshullet i den korte bøyde bjelken. Trykk bjelken mot den lange og en 2L-bjelke på den lysebrune akselen.
Вставьте синий осевой штифт в нижнее крестовое отверстие короткой изогнутой балки. Прижмите её к длинной, а на бежевую ось наденьте балку 2L.
Stecke einen blauen Achsstift in das untere Kreuzloch des kurzen gebogenen Trägers. Drücke ihn an den langen und einen 2L-Träger auf die beige Achse.
"""])

stage(75, 75, BACK, """
Turn the robot around. Push the guide straight in: the red pin goes into hole 9 of the 13L beam, the black pins into the grey frame. Turn each wheel once by hand, no tyre may touch a guide.
Snu roboten. Skyv føringen rett inn: den røde pinnen går inn i hull 9 i 13L-bjelken, de svarte pinnene inn i den grå rammen. Drei hvert hjul én runde for hånd, ingen dekk skal berøre føringene.
Поверните робота. Вставьте направляющую прямо: красный штифт входит в отверстие 9 балки 13L, чёрные в серую раму. Поверните рукой каждое колесо на полный оборот, шины не должны задевать направляющие.
Drehe den Roboter um. Schiebe die Führung gerade hinein: Der rote Stift geht in Loch 9 des 13L-Trägers, die schwarzen in den grauen Rahmen. Drehe jedes Rad einmal von Hand, kein Reifen darf eine Führung berühren.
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
Turn the open side of the robot to you. Push the beam up from below. The blue pins go through the red joiner and the last two holes of the long beam at the bottom.
Snu den åpne siden av roboten mot deg. Skyv bjelken opp nedenfra. De blå pinnene går gjennom den røde koblingen og de to siste hullene i den lange bjelken nederst.
Поверните робота к себе открытой стороной. Наденьте балку снизу. Синие штифты проходят через красный соединитель и два последних отверстия длинной нижней балки.
Drehe die offene Seite des Roboters zu dir. Schiebe den Träger von unten hoch. Die blauen Stifte gehen durch den roten Verbinder und die zwei letzten Löcher des langen Trägers unten.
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
Press both beams down onto the base: holes 1, 2 and 3 of the 13L beam go onto the three blue pins. Two of the pins below go into the 7L beam, three stay free for the outer foot.
Trykk begge bjelkene ned på sokkelen: hull 1, 2 og 3 i 13L-bjelken går på de tre blå pinnene. To av pinnene under går inn i 7L-bjelken, tre blir fri til den ytre foten.
Наденьте обе балки сверху на основание: отверстия 1, 2 и 3 балки 13L садятся на три синих штифта. Два нижних штифта входят в балку 7L, три остаются свободными для дальней опоры.
Drücke beide Träger von oben auf den Sockel: Loch 1, 2 und 3 des 13L-Trägers kommen auf die drei blauen Stifte. Zwei der unteren Stifte gehen in den 7L-Träger, drei bleiben für den äußeren Fuß frei.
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
Push a grey 3L axle through the cross hole at the short end of a double-bent beam, it sticks out one hole on both sides. Slide a red bush onto a black 6L axle: three holes stay free on one side.
Skyv en grå 3L-aksel gjennom krysshullet i den korte enden av en dobbeltbøyd bjelke, den stikker ut ett hull på begge sider. Skyv en rød bøssing på en svart 6L-aksel: tre hull står fritt på den ene siden.
Проденьте серую ось 3L через крестовое отверстие на коротком конце дважды изогнутой балки, она выступает на одно отверстие с обеих сторон. Наденьте красную втулку на чёрную ось 6L: с одной стороны остаётся три отверстия.
Schiebe eine graue 3L-Achse durch das Kreuzloch am kurzen Ende eines doppelt gebogenen Trägers, sie steht auf beiden Seiten ein Loch heraus. Schiebe eine rote Buchse auf eine schwarze 6L-Achse: Auf einer Seite bleiben drei Löcher frei.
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
Press a 3×5 L beam onto the first blue pin, short arm up and pointing outwards. Press the double-bent beam onto the second pin, its axle goes into hole 6. The axle with the bush goes through hole 7, long part first.
Trykk en 3×5-vinkelbjelke på den første blå pinnen, med den korte armen øverst og utover. Trykk den dobbeltbøyde bjelken på den andre pinnen, akselen går inn i hull 6. Akselen med bøssingen går gjennom hull 7 med den lange delen først.
Наденьте на первый синий штифт угловую балку 3×5, короткое плечо вверху и наружу. Дважды изогнутую балку наденьте на второй штифт, её ось входит в отверстие 6. Ось с втулкой проходит через отверстие 7 длинной частью вперёд.
Drücke einen 3×5-Winkelträger auf den ersten blauen Stift, der kurze Arm oben und nach außen. Drücke den doppelt gebogenen Träger auf den zweiten Stift, seine Achse geht in Loch 6. Die Achse mit der Buchse geht mit dem langen Teil zuerst durch Loch 7.
""", True)
dock(x=95)
way(x=95)
put(32526, black, 340, 0, -100, 'ZxY')

stage(80, 80, OPEN, """
Press a second 7L beam onto the pins and axles. Push a black 6L axle through an end hole of a red block until it is level. Push the axle through hole 5 of both beams, the red block goes onto the other axle.
Trykk en 7L-bjelke til på pinnene og akslene. Skyv en svart 6L-aksel gjennom et endehull i en rød kloss til den er jevn. Skyv akselen gjennom hull 5 i begge bjelkene, den røde klossen går på den andre akselen.
Наденьте на штифты и оси вторую балку 7L. Проденьте чёрную ось 6L через крайнее отверстие красного блока вровень с ним. Проденьте ось через отверстие 5 обеих балок, красный блок садится на вторую ось.
Drücke einen zweiten 7L-Träger auf die Stifte und Achsen. Schiebe eine schwarze 6L-Achse bündig durch ein Endloch eines roten Blocks. Schiebe die Achse durch Loch 5 beider Träger, der rote Block kommt auf die andere Achse.
""", True)
way(x=65)
bar(7, 360, 0, -40)
way(x=185)
put(3706, black, 330, 0, -20)
way(x=235)
put(32184, red, 380, 0, 0, 'xZy')

stage(81, 81, GEARS, """
Turn the foot around. Press a red block onto both axles. Push black pins into holes 1 and 3 of the L beam and holes 5 and 7 of the double-bent beam, counted from the top.
Snu foten. Trykk en rød kloss på begge akslene. Skyv svarte pinner inn i hull 1 og 3 i vinkelbjelken og hull 5 og 7 i den dobbeltbøyde bjelken, talt ovenfra.
Поверните опору. Наденьте на обе оси красный блок. Вставьте чёрные штифты в отверстия 1 и 3 угловой балки и в отверстия 5 и 7 дважды изогнутой балки, считая сверху.
Drehe den Fuß um. Drücke einen roten Block auf beide Achsen. Stecke schwarze Stifte in Loch 1 und 3 des Winkelträgers und in Loch 5 und 7 des doppelt gebogenen Trägers, von oben gezählt.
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
EV3 = len(STEPS)+2  # The red pins stay drawn back by one hole until the EV3 is in place.
stops = {}
for s in sides:
    bar(9, *display(100*s,40,0), tilt('zxy',pitch))
    for z in (-80,80):
        pin(*display(100*s,40,z), across(-s), 32054)
        PARKED[count()] = (EV3, (20*s,0,0))
        pulled().append(([count()], (50*s,0,0)))
        stops[count()] = s, z

stage(84, 84, OPEN, """
Press one beam onto each foot, red pins pointing away from the middle. The blue pin goes into hole 3 from the top, the black pin into hole 2 from the bottom. Both beams lean back.
Trykk en bjelke på hver fot med de røde pinnene vekk fra midten. Den blå pinnen går inn i hull 3 ovenfra, den svarte inn i hull 2 nedenfra. Begge bjelkene heller bakover.
Наденьте на каждую опору по балке, красные штифты смотрят от середины. Синий штифт входит в отверстие 3 сверху, чёрный в отверстие 2 снизу. Обе балки наклонены назад.
Drücke auf jeden Fuß einen Träger, die roten Stifte zeigen von der Mitte weg. Der blaue Stift geht in Loch 3 von oben, der schwarze in Loch 2 von unten. Beide Träger lehnen nach hinten.
""")
for i, s in enumerate(sides):
    pulled().append((range(count()-5+3*i, count()-2+3*i), (-65*s,0,0)))

stage(85, 85, OPEN, """
Pull the four red pins back until the space between the beams is free. Set the EV3 in from the front, screen at the top.
Trekk de fire røde pinnene tilbake til plassen mellom bjelkene er fri. Sett inn EV3 forfra med skjermen øverst.
Оттяните четыре красных штифта, чтобы место между балками было свободно. Вставьте EV3 спереди экраном вверх.
Ziehe die vier roten Stifte zurück, bis der Platz zwischen den Trägern frei ist. Setze den EV3 von vorn ein, Bildschirm oben.
""")
way(0, -90, -120)
put(95646, white, *display(0,0,0), tilt('xzY',pitch))
for z in (-60, 60):
    arrow(display(104,-92,z), display(104,24,z))

stage(85, 85, [.3,-.6,-1], """
Push all four red pins home, into the corner holes of the EV3.
Skyv alle de fire røde pinnene helt inn i hjørnehullene i EV3.
Вставьте все четыре красных штифта до упора в угловые отверстия EV3.
Drücke alle vier roten Stifte ganz in die Ecklöcher des EV3.
""")
pulled().append((tuple(stops), (0,0,0)))
for n, (s, z) in stops.items():
    arrow(display(180*s,10,z), display(112*s,10,z))

# Page 86. The ports A to D are in the upper end of the EV3, 1 to 4 in the lower end.
stage(86, 86, REAR, """
Turn the back of the robot to you. Plug a 25 cm cable into port A at the top of the EV3, next to the wheels. Plug the other end into the medium motor.
Snu baksiden av roboten mot deg. Koble en 25 cm-kabel til port A øverst på EV3, nærmest hjulene. Koble den andre enden til den mellomstore motoren.
Поверните робота к себе задней стороной. Вставьте кабель 25 см в порт A на верхнем торце EV3, ближайший к колёсам. Другой конец вставьте в средний мотор.
Drehe die Rückseite des Roboters zu dir. Stecke ein 25-cm-Kabel oben am EV3 in Anschluss A, der den Rädern am nächsten ist. Stecke das andere Ende in den mittleren Motor.
""")
CABLES[len(STEPS)] = {'25 cm': 1}
arrow((164,-255,-38), (164,-285,-15), (160,-285,25), (156,-230,50), (150,-130,62), (135,-105,66), (118,-130,62), (108,-230,45), (105,-272,20), (72,-275,0))

stage(86, 86, REAR, """
Plug a second 25 cm cable into port 3 at the bottom of the EV3 (small picture). Lead it back between the EV3 and the foot and plug it into the colour sensor. No cable may touch a wheel.
Koble en 25 cm-kabel til i port 3 nederst på EV3 (lite bilde). Før den bakover mellom EV3 og foten, og koble den til fargesensoren. Ingen kabel skal berøre et hjul.
Вставьте второй кабель 25 см в порт 3 на нижнем торце EV3 (малый рисунок). Проведите его назад между EV3 и опорой и вставьте в датчик цвета. Кабели не должны касаться колёс.
Stecke ein zweites 25-cm-Kabel unten am EV3 in Anschluss 3 (kleines Bild). Führe es zwischen EV3 und Fuß nach hinten und stecke es in den Farbsensor. Kein Kabel darf ein Rad berühren.
""")
CABLES[len(STEPS)] = {'25 cm': 1}
lead = [(239,-28,-209), (239,-8,-236), (285,-6,-236), (325,-10,-205), (328,-12,-165), (300,-18,-130), (235,-60,-60), (185,-128,-20), (131,-131,0)]
arrow(*lead)
DETAILS[len(STEPS)] = [([.45,-.25,-1], range(count()), count(), count())]
ARROWS[label()+'a'] = [lead[::-1]]

stage(87, 87, OPEN, """
Turn the screen to you. Low on each side of the EV3 is a front row of three holes. Push a black pin into its upper and its lower hole.
Snu skjermen mot deg. Nederst på hver side av EV3 er det tre hull på rad langs forkanten. Skyv en svart pinne inn i det øverste og det nederste av dem.
Поверните робота экраном к себе. Внизу с каждой стороны EV3 вдоль переднего края идут три отверстия. Вставьте по чёрному штифту в верхнее и нижнее из них.
Drehe den Bildschirm zu dir. Unten an jeder Seite des EV3 sind vorn drei Löcher in einer Reihe. Stecke in das obere und das untere davon einen schwarzen Stift.
""")
for s in sides:
    way(x=60*s)
    for z in (-80,-40):
        pin(*display(90*s,0,z))

stage(88, 88, OPEN, """
Press a long white panel onto the pins on each side, tip up. It is tight beside the tray. If the panel catches there, unplug the cables, pull the four red pins back and put both panels on the loose EV3.
Trykk et langt hvitt panel på pinnene på hver side med spissen opp. Det er trangt ved rampen. Hvis panelet hekter seg der, kobler du fra kablene, trekker de fire røde pinnene tilbake og setter begge panelene på den løse EV3.
Наденьте с каждой стороны на штифты длинную белую панель остриём вверх. У лотка тесно. Если панель там цепляется, отсоедините кабели, оттяните четыре красных штифта и наденьте обе панели на вынутый EV3.
Drücke auf jeder Seite eine lange weiße Verkleidung auf die Stifte, Spitze nach oben. Neben der Rutsche ist es eng. Wenn die Verkleidung dort hängen bleibt, ziehe die Kabel ab, ziehe die vier roten Stifte zurück und drücke beide auf den losen EV3.
""")
for s in sides:
    way(x=75*s)
    put(64393 if s>0 else 64681, white, *display(100*s,0,-120), tilt('zXY' if s>0 else 'ZxY',pitch))

stage(88, 88, [.6,-.4,1], """
Push a loose beam in from the back. The tyres grip it, and it must not catch on the black guides. Push a short beam on with the next one.
Skyv en løs bjelke inn bakfra. Dekkene griper den, og den skal ikke hekte seg i de svarte føringene. Skyv en kort bjelke videre med den neste.
Вставьте сзади свободную балку. Шины захватывают её, и она не должна цепляться за чёрные направляющие. Короткую балку подтолкните следующей.
Schiebe von hinten einen losen Träger hinein. Die Reifen greifen ihn, und er darf nicht an den schwarzen Führungen hängen bleiben. Schiebe einen kurzen Träger mit dem nächsten weiter.
""")
show(slot)
arrow((0,-140,330), (0,-140,130))
near(100)

stage(88, 88, OPEN, """
Your MR-B3AM is ready. Design and original building instructions by Kenneth R. Madsen.
Din MR-B3AM er ferdig. Konstruksjon og original byggeveiledning av Kenneth R. Madsen.
Ваш MR-B3AM готов. Конструкция и оригинальная инструкция: Kenneth R. Madsen.
Dein MR-B3AM ist fertig. Entwurf und Originalbauanleitung von Kenneth R. Madsen.
""")
DETAILS[len(STEPS)] = [(BACK, range(count()), count(), count())]
for letter in ('', 'a'):
    PULL[label()+letter] = [(range(1,count()+1), (0,0,0))]
