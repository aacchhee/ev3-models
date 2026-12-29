"""EV3MEG by Martyn Boogaarts. Coordinates in studs, +Z is the front, +Y is down.

The origin lies halfway between the hubs of the two large motors. One step for each
numbered step of the LEGO booklet, two or more for a long one.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from math import atan2, degrees, hypot
from assembly import *

SITE = dict(title='EV3MEG', designer='Martyn Boogaarts', cables={'25 cm': 4, '35 cm': 1}, ports={
    'A': ['medium motor, moves both arms', 'mellomstor motor, beveger begge armene', 'средний мотор, двигает обе руки', 'mittlerer Motor, bewegt beide Arme'],
    'B': ['large motor, wheels on the side of port A', 'stor motor, hjulene på siden med port A', 'большой мотор, колёса со стороны порта A', 'großer Motor, Räder auf der Seite von Anschluss A'],
    'C': ['large motor, wheels on the side of port D', 'stor motor, hjulene på siden med port D', 'большой мотор, колёса со стороны порта D', 'großer Motor, Räder auf der Seite von Anschluss D'],
    '3': ['colour sensor', 'fargesensor', 'датчик цвета', 'Farbsensor'],
    '4': ['infrared sensor', 'infrarød sensor', 'инфракрасный датчик', 'Infrarotsensor']})
SHA256 = '81a81534edac4f7a188a52a23859eb6075ae1b386e3fdf5da18938b6e7e0b0a7'

STEPS = []
# The booklet looks from 23 degrees above. FRONT and REAR stand on the side of the second
# motor (-X), FRONT_1 and REAR_1 on the side of the first one (+X).
FRONT, FRONT_1, REAR, REAR_1 = [-1,-.6,1], [1,-.6,1], [-1,-.6,-1], [1,-.6,-1]
EYE = FRONT
FOCUS, DETAILS, PULL, ARROWS, ZOOM, POSE, PARKED, CABLES = {}, {}, {}, {}, {}, {}, {}, {}  # See bonus.py.
tan = 19
BOX, MORE = 'box', 'more'
unit = None  # Step that began the unit on the table.
docked = ()  # The #n of the last unit that dock() moved.
WAY = 0,0,0
# Side assemblies use a reflected world X and a reflected local symmetry axis of each
# part, so all placements remain right handed.
hand = 1
# Turns of the group being placed: axis, degrees and pivot, applied in this order.
turns = []
# These cross blocks, connectors and panel pairs are mirrored along local X. The other parts
# are symmetric along local Y.
ALONG_X = {95658, 6536, 42003, 92907, 32039, 32192, 64391, 64683}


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


def since(step):
    """The #n of all parts from this step on."""
    return range(1+sum(len(s[3]) for s in STEPS[:step-1]), count()+1)


def way(x=0, y=0, z=0):
    """Draw the next parts of this step pulled back by this much, in LDU of the first side."""
    global WAY
    WAY = x,y,z


def pulled():
    return PULL.setdefault(label(), [])


def dock(x=0, y=0, z=0):
    """The unit from the table goes in now. Draw it in full colour and pulled back."""
    global docked
    if start := FOCUS.get(len(STEPS)-1):
        docked = since(start)
    pulled().append((docked, (x*hand,y,z)))


def show(parts, x=0, y=0, z=0):
    """Give earlier parts their full colour in this step, in their place or pulled back."""
    pulled().append((parts, (x*hand,y,z)))


def arrow(*points):
    """An arrow through these points, in studs of the first side."""
    ARROWS.setdefault(label(), []).append([(20*hand*x, 20*y, 20*z) for x,y,z in points])


def second(eye, *moves, zoom=0, alone=False):
    """A small picture of this step from another side. moves are (parts, vector) as in PULL, parts as #n.

    It shows what the main picture shows in pale, or with alone=True only the parts of this step.
    """
    n, start = len(STEPS), FOCUS.get(len(STEPS), 1)
    base = count()-len(rows)
    DETAILS[n] = [(eye, range(base if alone else since(start)[0]-1, base), base, count())]
    PULL[label()+'a'] = list(moves)
    if zoom:
        ZOOM[label()+'a'] = zoom


def near(distance=150):
    """Frame the new parts with this much of the robot around them."""
    ZOOM[label()] = distance


def turned(group, p, m=(0,)*9):
    # Position and axes of a part after the turns of its group.
    p, m = list(p), list(m)
    for axis, angle, pivot in group:
        i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]
        u, v = cos(radians(angle)), sin(radians(angle))
        a, b = p[i]-pivot[i], p[j]-pivot[j]
        p[i], p[j] = pivot[i]+u*a-v*b, pivot[j]+v*a+u*b
        for k in range(3):
            m[3*i+k], m[3*j+k] = u*m[3*i+k]-v*m[3*j+k], v*m[3*i+k]+u*m[3*j+k]
    return p, m


def put(n, c, x, y, z, axes='xyz'):
    p, m = turned(turns, (x,y,z), basis(axes) if isinstance(axes, str) else axes)
    if hand < 0:
        for i in range(3):
            m[i] *= -1
            m[i*3+(n not in ALONG_X)] *= -1
    part(rows, n, c, 20*hand*p[0], 20*p[1], 20*p[2], m)
    if any(WAY):
        a, b = turned(turns, WAY)[0], turned(turns, (0,0,0))[0]
        pulled().append(([count()], (hand*(a[0]-b[0]), a[1]-b[1], a[2]-b[2])))
    return count()


def beam(n, x, y, z, length='z', holes='x', color=black):
    ref = {2:60483, 3:32523, 5:32316, 7:32524, 9:40490, 11:32525, 13:41239, 15:32278}
    other = ({'x','y','z'} - {length.lower(), holes.lower()}).pop()
    if other + holes.lower() + length.lower() not in ('xyz','yzx','zxy'):
        other = other.upper()
    if length.isupper() != holes.isupper():
        other = other.swapcase()
    return put(ref[n], color, x, y, z, other + holes + length)


def pin(x, y, z, axis='x', n=2780, c=None):
    code = dict(x='xyz', X='XYz', y='yzx', Y='YZx', z='zxy', Z='ZXy')
    return put(n, c if c is not None else {2780:black, 6558:blue, 43093:blue,
        32054:red, 6628:black}[n], x, y, z, code[axis])


def axle(n, x, y, z, axis='x'):
    ref = {2:32062, 3:4519, 5:32073, 6:3706, 7:44294, '8s':55013, '4s':87083}
    color = {2:red, 6:black, '8s':dark, '4s':dark}
    return pin(x, y, z, axis, ref[n], color.get(n, grey))


def bush(x, y, z, axis='x', half=False):
    return put('32123a' if half else 3713, yellow if half else red, x, y, z,
        {'x':'yzx','y':'zxy','z':'xyz'}[axis])


def wheel(z, tyre=0):
    """Rim and tyre. Both 56145 hubs span X=8..9, with the half bush inside."""
    x,y,k = WAY
    put(56145, black, 9, 0, z, 'Zyx')
    way(x+tyre,y,k)
    put(44309, black, 9, 0, z, 'Zyx')
    way(x,y,k)


# Pages 2-7 and 54-59. The rail with the free front wheel.
def rail(s, pages, words):
    global hand
    hand = s
    inside, outside = (FRONT, FRONT_1) if s>0 else (FRONT_1, FRONT)
    outside = [.7,-.5,1] if s>0 else REAR
    table = s<0
    stage(pages, pages, inside, words[0], table)
    # Hole 1 is at the wheel end. Hole 14 stays free for the drive axle.
    beam(15,7,0,6)
    way(-70)
    for z in (10,-1):
        pin(6.5,0,z)
    for z in (8,4,3):
        pin(6,0,z,'X',6558)
    stage(pages+1, pages+1, inside, words[1], table)
    way(-90)
    put(32526,black,6,-4,8,'zxy')
    way(-150)
    pin(5.5,-4,8)
    stage(pages+2, pages+2, inside, words[2], table)
    put(32271,black,5,1,8,'zXY')
    way(90)
    pin(5,-5.6,8.8,'X',32054)
    stage(pages+3, pages+3, inside, words[3], table)
    way(-70)
    put(48989,grey,6,0,12,'yzx')
    way(-120)
    put(62462,grey,4.5,0,11)
    way(-180)
    pin(3.5,0,11)
    stage(pages+4, pages+4, inside, words[4], table)
    way(170)
    axle(6,7,0,12)
    way(-60)
    bush(5.25,0,12,'x',True)
    way(60)
    bush(7.75,0,12,'x',True)
    stage(pages+5, pages+5, outside, words[5], table)
    way(140)
    wheel(12, 90)
    way(330)
    bush(9.5,0,12)
    hand = 1


RAIL = ["""
Push pins into a 15L beam, all from the same side. Black pins go into holes 4 and 15. Long blue pins go into holes 6, 10 and 11, short end first.
Skyv pinner inn i en 15L-bjelke, alle fra samme side. Svarte pinner skal i hull 4 og 15. Lange blå pinner skal i hull 6, 10 og 11, den korte enden først.
Вставьте штифты в балку 15L, все с одной стороны. Чёрные штифты идут в отверстия 4 и 15. Длинные синие идут в отверстия 6, 10 и 11 коротким концом.
Stecke Stifte in einen 15L-Träger, alle von derselben Seite. Schwarze Stifte kommen in Loch 4 und 15. Lange blaue Stifte kommen in Loch 6, 10 und 11, kurzes Ende zuerst.
""", """
Press the short arm of a 3×5 L beam onto the black pin in hole 4 and the blue pin in hole 6. Its long arm points up. Push a black pin into the top hole.
Trykk den korte armen på en 3×5-vinkelbjelke på den svarte pinnen i hull 4 og den blå i hull 6. Den lange armen peker opp. Skyv en svart pinne inn i det øverste hullet.
Наденьте короткое плечо угловой балки 3×5 на чёрный штифт в отверстии 4 и синий в отверстии 6. Длинное плечо смотрит вверх. Вставьте чёрный штифт в верхнее отверстие.
Drücke den kurzen Arm eines 3×5-Winkelträgers auf den schwarzen Stift in Loch 4 und den blauen in Loch 6. Der lange Arm zeigt nach oben. Stecke einen schwarzen Stift in das oberste Loch.
""", """
Press the long arm of a bent beam onto the blue and the black pin, holes 2 and 6 from below. The bend leans towards hole 1 of the rail. From the other side, push a red pin with stop through the short arm, one hole before its end.
Trykk den lange armen på en bøyd bjelke på den blå og den svarte pinnen, hull 2 og 6 nedenfra. Bøyen heller mot hull 1 i skinnen. Skyv en rød pinne med stopp fra den andre siden gjennom den korte armen, ett hull før enden.
Наденьте длинное плечо изогнутой балки на синий и чёрный штифты, отверстия 2 и 6 снизу. Изгиб наклонён к отверстию 1 длинной балки. С другой стороны проденьте красный штифт с упором через короткое плечо, на одно отверстие раньше конца.
Drücke den langen Arm eines gebogenen Trägers auf den blauen und den schwarzen Stift, Loch 2 und 6 von unten. Der Knick neigt sich zu Loch 1 der Schiene. Stecke von der anderen Seite einen roten Stift mit Anschlag durch den kurzen Arm, ein Loch vor dem Ende.
""", """
Press a grey block with four pins into holes 1 and 3 of the 15L beam. Push a grey tube onto its pin next to the bent beam. Push a black pin into the tube.
Trykk en grå blokk med fire pinner i hull 1 og 3 på 15L-bjelken. Skyv et grått rør på pinnen nærmest den bøyde bjelken. Skyv en svart pinne inn i røret.
Вставьте серый блок с четырьмя штифтами в отверстия 1 и 3 балки 15L. На его штифт рядом с изогнутой балкой наденьте серую трубку. Вставьте в трубку чёрный штифт.
Drücke einen grauen Block mit vier Stiften in Loch 1 und 3 des 15L-Trägers. Schiebe ein graues Rohr auf den Stift neben dem gebogenen Träger. Stecke einen schwarzen Stift in das Rohr.
""", """
Push a 6L axle through hole 2 and the grey block. Slide a yellow half bush onto each side. Outside, two studs of the axle stay free for the wheel.
Skyv en 6L-aksel gjennom hull 2 og den grå blokken. Skyv en gul halvbøssing på hver side. På utsiden skal to knotter av akselen være ledige til hjulet.
Проденьте ось 6L через отверстие 2 и серый блок. Наденьте с каждой стороны жёлтую полувтулку. Снаружи два модуля оси остаются свободными для колеса.
Schiebe eine 6L-Achse durch Loch 2 und den grauen Block. Schiebe auf jede Seite eine gelbe Halbbuchse. Außen bleiben zwei Noppen der Achse für das Rad frei.
""", """
Turn the model around. Pull a tyre over a black rim and slide the wheel onto the axle. Lock it with a red bush, the wheel must turn easily.
Snu modellen. Trekk et dekk over en svart felg, og skyv hjulet på akselen. Lås med en rød bøssing, hjulet skal snurre lett.
Поверните модель. Натяните шину на чёрный диск и наденьте колесо на ось. Закрепите красной втулкой, колесо должно легко вращаться.
Drehe das Modell um. Ziehe einen Reifen auf eine schwarze Felge und schiebe das Rad auf die Achse. Sichere es mit einer roten Buchse, das Rad muss sich leicht drehen.
"""]
rail(1, 2, RAIL)


# Pages 8-13 and 46-51. The rear post with the ball for the long link.
def post(s, page, words):
    global hand
    hand = s
    inner, outer, front = (REAR, REAR_1, FRONT) if s>0 else (REAR_1, FRONT, FRONT_1)
    stage(page, page, inner, words[0], True)
    # Holes of the post from below: Y=-2..-8 at Z=-3, then forward at Y=-10.
    put(32009,black,8,-10,-3,'zXY')
    way(100)
    axle('4s',6.5,-4,-3)
    way(-70)
    pin(7,-3,-3,'X',6558)
    stage(page+1, page+1, inner, words[1], True)
    way(-90)
    put(32140,black,7,-4,-3,'Yxz')
    way(-140)
    for y in (-4,-5):
        pin(6.5,y,0)
    stage(page+2, page+2, front, words[2], BOX)
    put(32184,red,9,-7,-3,'yzx')
    way(y=50)
    axle(2,9,-6.5,-4,'y')
    pin(9,-6.5,-2,'Y',2736,grey)
    way(y=100)
    put(6536,red,9,-6,-4,'yzx')
    way(-60)
    pin(8.5,-7,-3)
    way(-60,100)
    pin(8.5,-6,-3)
    stage(page+2, page+2, outer, words[3], True)
    dock(80)
    stage(page+3, page+3, inner, words[4], True)
    # The inner block has its cross hole at the bottom, the outer one level with the axle.
    way(-70)
    put(42003,red,7,-2,-3,'zYx')
    way(70)
    put(42003,red,9,-3,-3,'xYZ')
    way(-150)
    axle(5,7,-2,-3)
    stage(page+4, page+4, inner, words[5], True)
    way(z=-70)
    for y in (-3,-4):
        pin(9,y,-3.5,'z')
    pin(7,-1,-3.5,'z',43093)
    stage(page+5, page+5, inner, words[6], True)
    way(-80)
    put(32009,black,6,0,-3,'YXZ')
    way(-150)
    for y in (-2,-4):
        pin(4,y,-3,'X',32054)
    hand = 1


POST = ["""
Start the rear post on the table. Push a grey 4L axle with stop through hole 3 of a double-bent beam, counted from below. From the other side, push a long blue pin into hole 2, short end first.
Begynn på bakstolpen på bordet. Skyv en grå 4L-aksel med stopp gjennom hull 3 i en dobbeltbøyd bjelke, talt nedenfra. Skyv en lang blå pinne inn i hull 2 fra den andre siden, den korte enden først.
Начните на столе заднюю стойку. Проденьте серую ось 4L с упором через отверстие 3 дважды изогнутой балки, считая снизу. С другой стороны вставьте в отверстие 2 длинный синий штифт коротким концом.
Beginne auf dem Tisch mit der hinteren Stütze. Schiebe eine graue 4L-Achse mit Anschlag durch Loch 3 eines doppelt gebogenen Trägers, von unten gezählt. Stecke von der anderen Seite einen langen blauen Stift in Loch 2, kurzes Ende zuerst.
""", """
Slide the cross hole of a 2×4 L beam onto the axle. It points to the side the post bends to, short arm up. Push black pins into its corner and end hole.
Skyv krysshullet i en 2×4-vinkelbjelke på akselen. Den peker til siden stolpen bøyer seg mot, med den korte armen opp. Skyv svarte pinner inn i hjørnehullet og endehullet.
Наденьте угловую балку 2×4 крестовым отверстием на ось. Она смотрит в сторону изгиба стойки, короткое плечо вверх. Вставьте чёрные штифты в угловое и крайнее отверстия.
Schiebe das Kreuzloch eines 2×4-Winkelträgers auf die Achse. Er zeigt zu der Seite, zu der sich die Stütze biegt, kurzer Arm nach oben. Stecke schwarze Stifte in das Eckloch und das Endloch.
""", """
Push a red 2L axle and a grey ball from below into the two end holes of a long red block. Press the cross hole of a small red block onto the axle. Push a black pin into both round holes, from the same side.
Skyv en rød 2L-aksel og en grå kule nedenfra inn i de to endehullene i en lang rød kloss. Trykk krysshullet i en liten rød kloss på akselen. Skyv en svart pinne inn i begge de runde hullene fra samme side.
Вставьте снизу красную ось 2L и серый шар в два крайних отверстия длинного красного блока. Наденьте на ось маленький красный блок крестовым отверстием. Вставьте с одной стороны в оба круглых отверстия по чёрному штифту.
Stecke von unten eine rote 2L-Achse und eine graue Kugel in die zwei Endlöcher eines langen roten Blocks. Drücke das Kreuzloch eines kleinen roten Blocks auf die Achse. Stecke in beide runden Löcher von derselben Seite einen schwarzen Stift.
""", """
Turn the post around. Press the two black pins into holes 5 and 6, counted from below. The ball points down and sits on the side the post bends to.
Snu stolpen. Trykk de to svarte pinnene inn i hull 5 og 6, talt nedenfra. Kulen peker ned og sitter på siden stolpen bøyer seg mot.
Поверните стойку. Вставьте два чёрных штифта в отверстия 5 и 6, считая снизу. Шар смотрит вниз и находится со стороны изгиба стойки.
Drehe die Stütze um. Drücke die zwei schwarzen Stifte in Loch 5 und 6, von unten gezählt. Die Kugel zeigt nach unten und sitzt auf der Seite, zu der sich die Stütze biegt.
""", """
Turn the post around. Press a red block onto the blue pin, cross hole at the bottom. Hold a second red block against the outside, cross hole at the lowest hole, and push a grey 5L axle through all three.
Snu stolpen. Trykk en rød kloss på den blå pinnen, med krysshullet nederst. Hold en rød kloss til mot utsiden, med krysshullet ved det nederste hullet, og skyv en grå 5L-aksel gjennom alle tre.
Поверните стойку. Наденьте красный блок на синий штифт, крестовое отверстие внизу. Приложите снаружи второй красный блок крестовым отверстием к нижнему отверстию и проденьте через все три серую ось 5L.
Drehe die Stütze um. Drücke einen roten Block auf den blauen Stift, Kreuzloch unten. Halte einen zweiten roten Block außen mit dem Kreuzloch an das unterste Loch und schiebe eine graue 5L-Achse durch alle drei.
""", """
From behind, push two black pins into the round holes of the outer block. Push a blue axle pin into the lowest hole of the inner block, cross end first.
Skyv to svarte pinner bakfra inn i de runde hullene i den ytre klossen. Skyv en blå akselpinne inn i det nederste hullet i den indre klossen, kryssenden først.
Вставьте сзади два чёрных штифта в круглые отверстия наружного блока. Вставьте синий осевой штифт крестовым концом в нижнее отверстие внутреннего блока.
Stecke von hinten zwei schwarze Stifte in die runden Löcher des äußeren Blocks. Stecke einen blauen Achsstift mit dem Kreuzende zuerst in das unterste Loch des inneren Blocks.
""", """
Slide the short end of a second double-bent beam onto the two axles and the blue pin. Its long arm points the same way as the L beam. Push a red pin with stop onto each axle end, hollow end first.
Skyv den korte enden av en ny dobbeltbøyd bjelke på de to akslene og den blå pinnen. Den lange armen peker samme vei som vinkelbjelken. Skyv en rød pinne med stopp på hver akselende, den hule enden først.
Наденьте короткий конец второй дважды изогнутой балки на две оси и синий штифт. Её длинное плечо смотрит туда же, куда угловая балка. На каждый конец оси наденьте красный штифт с упором полым концом.
Schiebe das kurze Ende eines zweiten doppelt gebogenen Trägers auf die zwei Achsen und den blauen Stift. Der lange Arm zeigt in dieselbe Richtung wie der Winkelträger. Schiebe auf jedes Achsende einen roten Stift mit Anschlag, hohles Ende zuerst.
"""]
post(1, 8, POST)

stage(14, 14, FRONT, """
Take the rail, wheel to the left. Press the long arm of the rear post onto its three free pins from this side. The black pin goes into the first hole after the bend.
Ta skinnen med hjulet til venstre. Trykk den lange armen på bakstolpen på de tre ledige pinnene fra denne siden. Den svarte pinnen går i det første hullet etter bøyen.
Возьмите длинную балку, колесо слева. С этой стороны наденьте длинное плечо стойки на три свободных штифта. Чёрный штифт входит в первое отверстие после изгиба.
Nimm die Schiene, Rad nach links. Drücke den langen Arm der hinteren Stütze von dieser Seite auf die drei freien Stifte. Der schwarze Stift kommt in das erste Loch nach dem Knick.
""")
dock(-110)

stage(15, 15, FRONT, """
Press a 5L beam onto the two long blue pins with its last two holes. Press a grey block with four pins into holes 1 and 3, counted from the wheel. The end with the wheel is the front of the robot.
Trykk en 5L-bjelke på de to lange blå pinnene med de to siste hullene. Trykk en grå blokk med fire pinner i hull 1 og 3, talt fra hjulet. Enden med hjulet er fronten på roboten.
Наденьте балку 5L двумя последними отверстиями на два длинных синих штифта. Вставьте серый блок с четырьмя штифтами в отверстия 1 и 3, считая от колеса. Конец с колесом это перед робота.
Drücke einen 5L-Träger mit den letzten zwei Löchern auf die zwei langen blauen Stifte. Drücke einen grauen Block mit vier Stiften in Loch 1 und 3, vom Rad aus gezählt. Das Ende mit dem Rad ist die Vorderseite des Roboters.
""")
way(-80)
beam(5,5,0,5)
way(-150)
put(48989,grey,4,0,6,'yzx')

# The brick is 10 holes long and 1 hole high between its front and rear red pins.
# These two angles close the triangle front pin, rear pin and bracket hinge.
BRICK, BRACKET = 47.09, 12.08


# Pages 16-21 and 38-43. A large motor with the big gear of its arm.
def drive(s, page, words):
    global hand
    hand = s
    # The motor lies on the table, its socket towards the reader.
    eye = [s,-1,.6,0,0,1]
    stage(page, page, eye, words[0], True)
    put(95658,white,4,0,0,'Xzy')
    beam(7,4,-9,0,'y')
    way(100)
    pin(5,-9,0,'X',6558)
    stage(page+1, page+1, eye, words[1], True)
    # The collar sits in the inner face of the 7L beam.
    way(-130)
    pin(5.25,-10,0,'x',32209,dark)
    stage(page+2, page+2, eye, words[2], True)
    way(90)
    put(6536,red,5,-10,0,'xYZ')
    # The bracket turns on the long pin until the brick fits.
    tip = turns[:] = [('x',BRACKET,(0,-12,0))]
    box = [.6*s,-1,1,s,0,0]
    stage(page+3, page+3, box, words[3], BOX)
    turns[:] = tip
    beam(3,5,-12,1)
    way(50)
    for z in (1,2):
        pin(5.5,-12,z)
    way(70)
    pin(5,-12,0,'X',6558)
    way(150)
    put(60484,black,6,-12,1,'Yxz')
    way(230)
    pin(6,-13,3,'X',32054)
    turns.clear()
    stage(page+3, page+3, eye, words[4], True)
    dock(80)
    stage(page+4, page+4, eye, words[5], True)
    way(90)
    beam(9,6,-8,0,'y')
    stage(page+5, page+5, eye, words[6], True)
    way(90)
    put(32498,black,7,-10,0,'yzx')
    hand = 1


DRIVE = ["""
Lay a large motor on the table as shown. Lay a 7L beam between its lugs. Push a long blue pin through the front lug into hole 4 of the beam, long end first.
Legg en stor motor på bordet som vist. Legg en 7L-bjelke mellom festeørene. Skyv en lang blå pinne gjennom det fremre øret inn i hull 4 i bjelken, den lange enden først.
Положите большой мотор на стол, как показано. Положите между проушинами балку 7L. Проденьте длинный синий штифт длинным концом через переднюю проушину в отверстие 4 балки.
Lege einen großen Motor wie gezeigt auf den Tisch. Lege einen 7L-Träger zwischen seine Laschen. Stecke einen langen blauen Stift mit dem langen Ende zuerst durch die vordere Lasche in Loch 4 des Trägers.
""", """
From behind, push a dark grey 5.5L axle through hole 3 of the beam, counted from the end by the motor socket. The long end goes in first. The stop ends up in the beam.
Skyv en mørkegrå 5,5L-aksel bakfra gjennom hull 3 i bjelken, talt fra enden ved motorkontakten. Den lange enden går inn først. Stoppet havner i bjelken.
Сзади проденьте тёмно-серую ось 5,5L через отверстие 3 балки, считая от конца у разъёма мотора. Длинный конец идёт первым. Упор остаётся в балке.
Schiebe von hinten eine dunkelgraue 5,5L-Achse durch Loch 3 des Trägers, vom Ende an der Motorbuchse gezählt. Das lange Ende geht zuerst hinein. Der Anschlag sitzt am Ende im Träger.
""", """
Slide the cross hole of a small red block onto the axle, up to the beam. Its other hole points to the motor socket.
Skyv krysshullet i en liten rød kloss på akselen, helt inn til bjelken. Det andre hullet peker mot motorkontakten.
Наденьте маленький красный блок крестовым отверстием на ось вплотную к балке. Другое отверстие находится со стороны разъёма мотора.
Schiebe das Kreuzloch eines kleinen roten Blocks auf die Achse bis an den Träger. Sein anderes Loch zeigt zur Motorbuchse.
""", """
Push two black pins into a 3L beam. Push a long blue pin into its third hole from the same side, long end first. Press on a T beam and push a red pin with stop into the end of its crossbar.
Skyv to svarte pinner inn i en 3L-bjelke. Skyv en lang blå pinne inn i det tredje hullet fra samme side, den lange enden først. Trykk på en T-bjelke, og skyv en rød pinne med stopp inn i enden av tverrstykket.
Вставьте два чёрных штифта в балку 3L. В третье отверстие вставьте с той же стороны длинный синий штифт длинным концом. Наденьте Т-образную балку и вставьте красный штифт с упором в конец её перекладины.
Stecke zwei schwarze Stifte in einen 3L-Träger. Stecke von derselben Seite einen langen blauen Stift in das dritte Loch, langes Ende zuerst. Drücke einen T-Träger auf und stecke einen roten Stift mit Anschlag in das Ende seines Querstücks.
""", """
Press the blue pin into the end hole of the 7L beam. The bracket can still turn on this pin.
Trykk den blå pinnen inn i endehullet på 7L-bjelken. Festet kan fortsatt svinge på denne pinnen.
Вставьте синий штифт в крайнее отверстие балки 7L. Кронштейн пока может поворачиваться на этом штифте.
Drücke den blauen Stift in das Endloch des 7L-Trägers. Der Halter kann sich auf diesem Stift noch drehen.
""", """
Press a 9L beam onto both blue pins and the axle, holes 1, 3 and 4 from the end by the motor socket.
Trykk en 9L-bjelke på begge de blå pinnene og akselen, hull 1, 3 og 4 fra enden ved motorkontakten.
Наденьте балку 9L на оба синих штифта и ось, отверстия 1, 3 и 4 от конца у разъёма мотора.
Drücke einen 9L-Träger auf beide blauen Stifte und die Achse, Loch 1, 3 und 4 vom Ende an der Motorbuchse.
""", """
Slide a black gear with 36 teeth onto the axle. It must turn easily.
Skyv et svart tannhjul med 36 tenner på akselen. Det skal snurre lett.
Наденьте на ось чёрную шестерню с 36 зубьями. Она должна легко вращаться.
Schiebe ein schwarzes Zahnrad mit 36 Zähnen auf die Achse. Es muss sich leicht drehen.
"""]
drive(1, 16, DRIVE)

stage(22, 22, [.47,-.47,-1], """
Look at the frame from behind. Stand the motor upright, socket up and gear outside. Press it onto the two red pins and the two black pins of the rear post from inside.
Se på rammen bakfra. Still motoren loddrett med kontakten opp og tannhjulet ut. Trykk den innenfra på de to røde og de to svarte pinnene på bakstolpen.
Посмотрите на раму сзади. Поставьте мотор вертикально, разъёмом вверх, шестернёй наружу. Изнутри наденьте его на два красных и два чёрных штифта задней стойки.
Schau den Rahmen von hinten an. Stelle den Motor senkrecht, Buchse nach oben, Zahnrad nach außen. Drücke ihn von innen auf die zwei roten und zwei schwarzen Stifte der hinteren Stütze.
""")
dock(-120)


# Pages 23 and 61. Drive wheel.
def drive_wheel(s, page, words):
    global hand
    hand = s
    stage(page, page, [.4*s,-.4,1], words[0], BOX)
    wheel(0)
    way(230)
    # The 55013 stop shoulder is 78 LDU from the LDraw origin.
    axle('8s',9-78/20,0,0)
    way(-110)
    bush(7.75,0,0,'x',True)
    stage(page, page, FRONT, words[1])
    dock(160)
    hand = 1


WHEEL = ["""
Pull a tyre over a black rim. Push an 8L axle with stop through the wheel from outside, up to its stop. Slide on a yellow half bush from inside.
Trekk et dekk over en svart felg. Skyv en 8L-aksel med stopp gjennom hjulet utenfra, helt til stoppet. Skyv på en gul halvbøssing fra innsiden.
Натяните шину на чёрный диск. Снаружи проденьте через колесо ось 8L с упором до упора. С внутренней стороны наденьте жёлтую полувтулку.
Ziehe einen Reifen auf eine schwarze Felge. Schiebe eine 8L-Achse mit Anschlag von außen bis zum Anschlag durch das Rad. Schiebe von innen eine gelbe Halbbuchse auf.
""", """
Push the axle from outside through the free hole 14 of the 15L beam and through the red motor hub. Turn the hub a little until the axle slides in.
Skyv akselen utenfra gjennom det ledige hull 14 i 15L-bjelken og gjennom det røde motornavet. Drei litt på navet til akselen glir inn.
Снаружи проденьте ось через свободное отверстие 14 балки 15L и через красную ступицу мотора. Немного поверните ступицу, чтобы ось вошла.
Schiebe die Achse von außen durch das freie Loch 14 des 15L-Trägers und durch die rote Motornabe. Drehe die Nabe etwas, bis die Achse hineingleitet.
"""]
drive_wheel(1, 23, WHEEL)

stage(24, 24, FRONT, """
Join two grey 5×7 frames at their long sides with two black pins. The pins go into the second hole from each end.
Koble to grå 5×7-rammer langs langsidene med to svarte pinner. Pinnene går i det andre hullet fra hver ende.
Соедините две серые рамы 5×7 длинными сторонами двумя чёрными штифтами. Штифты идут во второе отверстие от каждого конца.
Verbinde zwei graue 5×7-Rahmen an den langen Seiten mit zwei schwarzen Stiften. Die Stifte kommen in das zweite Loch von jedem Ende.
""", BOX)
put(64179,grey,0,0,6,'Zyx')
way(z=50)
for x in (-2,2):
    pin(x,0,8.5,'z')
way(z=110)
put(64179,grey,0,0,11,'Zyx')

stage(24, 24, FRONT, """
Press the short sides of both frames onto the three free pins at the rail: two on the grey block and the black one in the tube.
Trykk kortsidene av begge rammene på de tre ledige pinnene ved skinnen: to på den grå blokken og den svarte i røret.
Наденьте короткие стороны обеих рам на три свободных штифта у длинной балки: два на сером блоке и чёрный в трубке.
Drücke die kurzen Seiten beider Rahmen auf die drei freien Stifte an der Schiene: zwei am grauen Block und den schwarzen im Rohr.
""")
dock(-120)


def side_panel(s, words, start):
    """7L beam and white panel, page 25."""
    global hand
    hand = s
    stage(25, 25, FRONT, words, start)
    lift = 0 if s>0 else -70
    way(y=lift)
    beam(7,4,-1,5,'z','y')
    way(y=40 if s>0 else -32)
    for z in (5,7):
        pin(4,-.5,z,'y')
    way(y=lift-45)
    for z in (3,4):
        pin(4,-1.5,z,'y')
    way(y=lift-110)
    put(64683 if s>0 else 64391,white,4,-2,1)
    hand = 1


side_panel(1, """
Push four black pins into a 7L beam: two down into holes 2 and 4, two up into holes 5 and 6. Press the white panel onto the upper pins.
Skyv fire svarte pinner inn i en 7L-bjelke: to ned i hull 2 og 4, to opp i hull 5 og 6. Trykk det hvite panelet på de øvre pinnene.
Вставьте четыре чёрных штифта в балку 7L: два вниз в отверстия 2 и 4, два вверх в отверстия 5 и 6. Наденьте белую панель на верхние штифты.
Stecke vier schwarze Stifte in einen 7L-Träger: zwei nach unten in Loch 2 und 4, zwei nach oben in Loch 5 und 6. Drücke die weiße Verkleidung auf die oberen Stifte.
""", BOX)
stage(25, 25, FRONT, """
Press the unit down onto the grey block next to the rail. The high end of the panel stands by the motor.
Trykk enheten ned på den grå blokken ved siden av skinnen. Den høye enden av panelet står ved motoren.
Сверху наденьте узел на серый блок рядом с длинной балкой. Высокий конец панели стоит у мотора.
Drücke die Einheit von oben auf den grauen Block neben der Schiene. Das hohe Ende der Verkleidung steht am Motor.
""")
dock(y=-110)

stage(25, 25, FRONT_1, """
Now the same for the other side. Press a grey block with four pins into holes 1 and 3 of a 5L beam.
Så det samme til den andre siden. Trykk en grå blokk med fire pinner i hull 1 og 3 på en 5L-bjelke.
Теперь то же для другой стороны. Вставьте серый блок с четырьмя штифтами в отверстия 1 и 3 балки 5L.
Nun dasselbe für die andere Seite. Drücke einen grauen Block mit vier Stiften in Loch 1 und 3 eines 5L-Trägers.
""", BOX)
beam(5,-5,0,5)
way(80)
put(48989,grey,-4,0,6,'yzx')
side_panel(-1, """
Push two black pins from above into the grey block, press a 7L beam onto them with holes 2 and 4. Push two more pins into holes 5 and 6. Press on the second white panel, a mirror image of the first.
Skyv to svarte pinner ovenfra inn i den grå blokken, og trykk en 7L-bjelke på dem med hull 2 og 4. Skyv to pinner til inn i hull 5 og 6. Trykk på det andre hvite panelet, speilvendt av det første.
Сверху вставьте в серый блок два чёрных штифта и наденьте на них балку 7L отверстиями 2 и 4. Вставьте ещё два штифта в отверстия 5 и 6. Наденьте вторую белую панель, зеркальную первой.
Stecke von oben zwei schwarze Stifte in den grauen Block und drücke einen 7L-Träger mit Loch 2 und 4 darauf. Stecke zwei weitere Stifte in Loch 5 und 6. Drücke die zweite weiße Verkleidung auf, spiegelbildlich zur ersten.
""", MORE)
stage(25, 25, FRONT, """
Press the two free pins of the grey block into the side of the rear grey frame.
Trykk de to ledige pinnene på den grå blokken inn i siden på den bakre grå rammen.
Вставьте два свободных штифта серого блока в боковую сторону задней серой рамы.
Drücke die zwei freien Stifte des grauen Blocks in die Seite des hinteren grauen Rahmens.
""")
dock(-120)

# Pages 26-35. The gearbox between the motors.
stage(26, 26, FRONT_1, """
Now the gearbox, on the table. Stand a long grey frame on its long side. Push a black pin from above into the lower beam, right next to the right post.
Nå girkassen, på bordet. Still en lang grå ramme på langsiden. Skyv en svart pinne ovenfra inn i den nedre bjelken, rett ved siden av den høyre stolpen.
Теперь редуктор, на столе. Поставьте длинную серую раму на длинную сторону. Сверху вставьте чёрный штифт в нижнюю балку, сразу рядом с правой стойкой.
Jetzt das Getriebe, auf dem Tisch. Stelle einen langen grauen Rahmen auf die lange Seite. Stecke von oben einen schwarzen Stift in den unteren Balken, direkt neben dem rechten Pfosten.
""", True)
put(64178,grey,0,-3,-3,'yZX')
way(y=-40)
pin(-2,-1.5,-3,'y')

stage(27, 27, FRONT, """
Press the end hole of the short arm of a 3×5 L beam onto the pin. Its corner lies on the lower beam, its long arm points towards you.
Trykk endehullet på den korte armen av en 3×5-vinkelbjelke på pinnen. Hjørnet ligger på den nedre bjelken, og den lange armen peker mot deg.
Наденьте угловую балку 3×5 крайним отверстием короткого плеча на штифт. Угол лежит на нижней балке, длинное плечо смотрит на вас.
Drücke das Endloch des kurzen Arms eines 3×5-Winkelträgers auf den Stift. Die Ecke liegt auf dem unteren Balken, der lange Arm zeigt zu dir.
""", True)
way(y=-33)
put(32526,black,0,-2,1,'XyZ')

stage(28, 28, FRONT_1, """
Push a black knob wheel onto the end of a 7L axle. Lay a dark grey gear with 24 teeth over the corner of the L beam. Push the axle up through the frame, the L beam and just into the gear.
Skyv et svart knasthjul på enden av en 7L-aksel. Legg et mørkegrått tannhjul med 24 tenner over hjørnet på vinkelbjelken. Skyv akselen opp gjennom rammen, vinkelbjelken og så vidt inn i tannhjulet.
Наденьте чёрное кулачковое колесо на конец оси 7L. Положите тёмно-серую шестерню с 24 зубьями на угол угловой балки. Снизу проденьте ось через раму и угловую балку, чтобы она только вошла в шестерню.
Schiebe ein schwarzes Knopfrad auf das Ende einer 7L-Achse. Lege ein dunkelgraues Zahnrad mit 24 Zähnen über die Ecke des Winkelträgers. Schiebe die Achse von unten durch den Rahmen, den Winkelträger und nur eben in das Zahnrad.
""", True)
# Half a tooth, so that the two gears mesh.
turns[:] = [('y',7.5,(0,0,-3))]
put('3648b',dark,0,-3,-3,'zxy')
show([count()])
way(y=90)
low = [axle(7,0,-3,-3,'y')]
way(y=150)
low += [put(32072,black,0,0,-3,'zxy')]
turns.clear()

stage(29, 29, FRONT_1, """
Slide a second gear with 24 teeth in from the front, its teeth between those of the first. Slide a 7L beam in above both gears, under the upper grey beam. One hole of it sticks out behind the frame.
Skyv et tannhjul til med 24 tenner inn forfra, med tennene mellom tennene på det første. Skyv en 7L-bjelke inn over begge tannhjulene, under den øvre grå bjelken. Ett hull stikker ut bak rammen.
Спереди вставьте вторую шестерню с 24 зубьями, зубья между зубьями первой. Над обеими шестернями вставьте балку 7L под верхнюю серую балку. Одно её отверстие выступает за рамой.
Schiebe von vorn ein zweites Zahnrad mit 24 Zähnen hinein, seine Zähne zwischen die des ersten. Schiebe einen 7L-Träger über beide Zahnräder unter den oberen grauen Balken. Ein Loch ragt hinter dem Rahmen heraus.
""", True)
way(z=120)
put('3648b',dark,0,-3,0,'zxy')
beam(7,0,-4,-1,'z','y')
arrow((0,-4,1.9),(0,-4,-2.1))
arrow((0,-3,4.6),(0,-3,1.6))

stage(29, 29, FRONT_1, """
Push the 7L axle all the way up, until the knob wheel touches the frame. Push a 5L axle from above through the beam, the second gear and the L beam below.
Skyv 7L-akselen helt opp, til knasthjulet ligger mot rammen. Skyv en 5L-aksel ovenfra gjennom bjelken, det andre tannhjulet og vinkelbjelken under.
Протолкните ось 7L до конца вверх, пока кулачковое колесо не упрётся в раму. Сверху проденьте ось 5L через балку, вторую шестерню и угловую балку под ней.
Schiebe die 7L-Achse ganz nach oben, bis das Knopfrad am Rahmen anliegt. Schiebe eine 5L-Achse von oben durch den Träger, das zweite Zahnrad und den Winkelträger darunter.
""", True)
way(y=-120)
axle(5,0,-4,0,'y')
for n in low:
    PARKED[n] = (len(STEPS), (0,60,0))
arrow((0,6.2,-3),(0,3.6,-3))

stage(30, 30, FRONT_1, """
Push four pins into the 7L beam from above. Long blue pins go just behind and just in front of the grey beam, short end first. Black pins go on both sides of the 5L axle, the front one into the end hole.
Skyv fire pinner inn i 7L-bjelken ovenfra. Lange blå pinner skal rett bak og rett foran den grå bjelken, den korte enden først. Svarte pinner skal på begge sider av 5L-akselen, den fremste i endehullet.
Сверху вставьте в балку 7L четыре штифта. Длинные синие идут сразу за серой балкой и сразу перед ней, коротким концом. Чёрные идут по обе стороны оси 5L, передний в крайнее отверстие.
Stecke von oben vier Stifte in den 7L-Träger. Lange blaue Stifte kommen direkt hinter und direkt vor den grauen Balken, kurzes Ende zuerst. Schwarze Stifte kommen auf beide Seiten der 5L-Achse, der vordere in das Endloch.
""", True)
way(y=-70)
for z in (-4,-2):
    pin(0,-5,z,'Y',6558)
for z in (-1,2):
    pin(0,-4.5,z,'y')

stage(31, 31, FRONT_1, """
Press five long red blocks onto the four pins and the 5L axle, with their round middle holes. They lie across, one behind the grey beam and four in front. One hole stays free between the last two in front.
Trykk fem lange røde klosser på de fire pinnene og 5L-akselen med de runde midthullene. De ligger på tvers, én bak den grå bjelken og fire foran. Ett hull står ledig mellom de to fremste.
Наденьте пять длинных красных блоков круглыми средними отверстиями на четыре штифта и ось 5L. Они лежат поперёк, один за серой балкой и четыре перед ней. Между двумя передними одно отверстие остаётся свободным.
Drücke fünf lange rote Blöcke mit den runden Mittellöchern auf die vier Stifte und die 5L-Achse. Sie liegen quer, einer hinter dem grauen Balken und vier davor. Zwischen den zwei vordersten bleibt ein Loch frei.
""", True)
way(y=-80)
for z in (-4,-2,-1,0,2):
    put(32184,red,0,-5,z,'zxy')

stage(32, 32, FRONT_1, """
Push a blue axle pin into both end holes of a 5L beam, round end first. Lower the beam into the gap between the two front red blocks. The cross ends point back to the grey frame.
Skyv en blå akselpinne inn i begge endehullene på en 5L-bjelke, den runde enden først. Senk bjelken ned i åpningen mellom de to fremste røde klossene. Kryssendene peker bakover mot den grå rammen.
Вставьте по синему осевому штифту в оба крайних отверстия балки 5L круглым концом. Опустите балку в промежуток между двумя передними красными блоками. Крестовые концы смотрят назад, на серую раму.
Stecke in beide Endlöcher eines 5L-Trägers einen blauen Achsstift, rundes Ende zuerst. Senke den Träger in die Lücke zwischen den zwei vordersten roten Blöcken. Die Kreuzenden zeigen nach hinten zum grauen Rahmen.
""", True)
way(y=-100)
beam(5,0,-5,1,'x','z')
arrow((0,-9.4,1),(0,-5.8,1))
way(y=-100, z=-45)
for x in (-2,2):
    pin(x,-5,.5,'Z',43093)

stage(33, 33, FRONT_1, """
Hold a T beam upside down behind the frame, crossbar against the rear red block. Push two 8L axles with stop from behind through the crossbar ends, all red blocks and the 5L beam.
Hold en T-bjelke opp ned bak rammen, med tverrstykket mot den bakre røde klossen. Skyv to 8L-aksler med stopp bakfra gjennom endene på tverrstykket, alle de røde klossene og 5L-bjelken.
Держите Т-образную балку перевёрнутой за рамой, перекладиной к заднему красному блоку. Сзади проденьте две оси 8L с упором через концы перекладины, все красные блоки и балку 5L.
Halte einen T-Träger kopfüber hinter den Rahmen, Querstück am hinteren roten Block. Schiebe von hinten zwei 8L-Achsen mit Anschlag durch die Enden des Querstücks, alle roten Blöcke und den 5L-Träger.
""", True)
way(z=-60)
put(60484,black,0,-7,-5,'xZy')
way(z=-310)
for x in (-1,1):
    axle('8s',x,-5,-1.5,'Z')

stage(34, 34, FRONT_1, """
Slide a black knob wheel onto the 5L axle, down to the red block. Turn the lower knob wheel by hand, the upper one must turn too.
Skyv et svart knasthjul på 5L-akselen, helt ned til den røde klossen. Drei det nedre knasthjulet for hånd, det øvre skal følge med.
Наденьте чёрное кулачковое колесо на ось 5L до красного блока. Поверните рукой нижнее кулачковое колесо, верхнее должно вращаться вместе с ним.
Schiebe ein schwarzes Knopfrad auf die 5L-Achse bis zum roten Block. Drehe das untere Knopfrad von Hand, das obere muss sich mitdrehen.
""", True)
way(y=-80)
put(32072,black,0,-6,0,'zxy')

stage(35, 35, [.3,-.7,1], """
Push the cross hole of a red block onto each blue axle pin from behind. Both blocks stand up.
Skyv krysshullet i en rød kloss på hver blå akselpinne bakfra. Begge klossene står opp.
Сзади наденьте на каждый синий осевой штифт красный блок крестовым отверстием. Оба блока стоят вертикально.
Schiebe von hinten auf jeden blauen Achsstift das Kreuzloch eines roten Blocks. Beide Blöcke stehen aufrecht.
""", True)
way(z=-80)
for x in (-2,2):
    put(42003,red,x,-6,0,'zYx')

stage(36, 36, REAR, """
Turn the robot around. Press the post of the grey frame onto the two red pins that stick out of the motor. The T beam points up and to the rear.
Snu roboten. Trykk stolpen på den grå rammen på de to røde pinnene som stikker ut av motoren. T-bjelken peker opp og sitter bakerst.
Поверните робота. Наденьте стойку серой рамы на два красных штифта, выступающих из мотора. Т-образная балка смотрит вверх и находится сзади.
Drehe den Roboter um. Drücke den Pfosten des grauen Rahmens auf die zwei roten Stifte, die aus dem Motor ragen. Der T-Träger zeigt nach oben und sitzt hinten.
""")
dock(-120)


# Pages 37 and 45. The cross shaft stands at 45 degrees where the knob wheels and pinions mesh.
shaft = [('x',45,(0,-7,0))]
stage(37, 37, FRONT, """
Slide a black gear with 12 teeth onto an 8L axle with stop, up to the stop.
Skyv et svart tannhjul med 12 tenner på en 8L-aksel med stopp, helt inn til stoppet.
Наденьте чёрную шестерню с 12 зубьями на ось 8L с упором вплотную к упору.
Schiebe ein schwarzes Zahnrad mit 12 Zähnen auf eine 8L-Achse mit Anschlag, bis an den Anschlag.
""", BOX)
turns[:] = shaft
axle('8s',3.6,-7,0)
way(-175)
put(32270,black,7,-7,0,'yzx')
turns.clear()
stage(37, 37, FRONT, """
Push the axle from outside through the 9L beam under the big gear, the motor and the red block. Slide a knob wheel onto it, then a red joiner, until the axle touches the wall inside. The knobs of both wheels stand between each other.
Skyv akselen utenfra gjennom 9L-bjelken under det store tannhjulet, motoren og den røde klossen. Skyv på et knasthjul og så en rød kobling, til akselen når veggen inni. Knastene på de to hjulene står mellom hverandre.
Снаружи проденьте ось через балку 9L под большой шестернёй, мотор и красный блок. Наденьте на неё кулачковое колесо, затем красный соединитель, пока ось не упрётся в стенку внутри. Кулачки обоих колёс стоят между собой.
Schiebe die Achse von außen durch den 9L-Träger unter dem großen Zahnrad, den Motor und den roten Block. Schiebe ein Knopfrad darauf und dann einen roten Verbinder, bis die Achse an der Wand innen anliegt. Die Nocken beider Räder stehen zwischeneinander.
""")
turns[:] = shaft
dock(150)
way(-35)
put(32072,black,1,-7,0,'yzx')
way(-85)
put(59443,red,-.5,-7,0,'yzx')
turns.clear()


# Pages 38-61. The second side is the mirror image of the first.
def mirrored(words, first):
    """The same texts, with another first line for each language."""
    return ['\n'+'\n'.join(f'{a} {b}' for a,b in zip(first.strip().split('\n'), words[0].strip().split('\n')))+'\n',
            *words[1:]]


drive(-1, 38, mirrored(DRIVE, """
The second motor is a mirror image of the first.
Den andre motoren er speilvendt av den første.
Второй мотор зеркален первому.
Der zweite Motor ist spiegelbildlich zum ersten.
"""))
stage(44, 44, FRONT, """
Stand the second motor upright next to the gearbox, gear outside. Its lug with holes lies against the post of the grey frame. Hold it there, the next steps lock it.
Still den andre motoren loddrett ved siden av girkassen, med tannhjulet ut. Øret med hullene ligger mot stolpen på den grå rammen. Hold den der, de neste trinnene låser den.
Поставьте второй мотор вертикально рядом с редуктором, шестернёй наружу. Его проушина с отверстиями прилегает к стойке серой рамы. Придерживайте его, следующие шаги его закрепят.
Stelle den zweiten Motor senkrecht neben das Getriebe, Zahnrad nach außen. Seine Lasche mit den Löchern liegt am Pfosten des grauen Rahmens an. Halte ihn dort, die nächsten Schritte sichern ihn.
""")
dock(-120)
stage(45, 45, FRONT, """
Slide a red bush onto an 8L axle with stop, up to the stop. Slide on a black gear with 12 teeth.
Skyv en rød bøssing på en 8L-aksel med stopp, helt inn til stoppet. Skyv på et svart tannhjul med 12 tenner.
Наденьте на ось 8L с упором красную втулку вплотную к упору. Наденьте чёрную шестерню с 12 зубьями.
Schiebe eine rote Buchse auf eine 8L-Achse mit Anschlag, bis an den Anschlag. Schiebe ein schwarzes Zahnrad mit 12 Zähnen auf.
""", BOX)
turns[:] = shaft
axle('8s',-4.6,-7,0,'X')
way(180)
bush(-8,-7,0)
way(210)
put(32270,black,-7,-7,0,'yzx')
turns.clear()
stage(45, 45, FRONT, """
Push the axle from outside through the 9L beam, the motor and the red block into the free half of the red joiner. The small gear meshes with the big one above it. Turn one big gear by hand, the other must follow.
Skyv akselen utenfra gjennom 9L-bjelken, motoren og den røde klossen inn i den ledige halvdelen av den røde koblingen. Det lille tannhjulet griper inn i det store over. Drei det ene store tannhjulet for hånd, det andre skal følge med.
Снаружи проденьте ось через балку 9L, мотор и красный блок в свободную половину красного соединителя. Малая шестерня зацепляется с большой над ней. Поверните одну большую шестерню рукой, другая должна вращаться вместе с ней.
Schiebe die Achse von außen durch den 9L-Träger, den Motor und den roten Block in die freie Hälfte des roten Verbinders. Das kleine Zahnrad greift in das große darüber. Drehe ein großes Zahnrad von Hand, das andere muss mitlaufen.
""")
dock(-170)

post(-1, 46, mirrored(POST, """
The second rear post is a mirror image of the first.
Den andre bakstolpen er speilvendt av den første.
Вторая задняя стойка зеркальна первой.
Die zweite hintere Stütze ist spiegelbildlich zur ersten.
"""))
stage(52, 52, FRONT, """
Press the post onto the second motor from outside. The two red pins go through the motor into the grey frame, the two black pins into the 9L beam. The gear axle goes into the second hole from the upper end.
Trykk stolpen på den andre motoren utenfra. De to røde pinnene går gjennom motoren og inn i den grå rammen, de to svarte inn i 9L-bjelken. Tannhjulsakselen går inn i det andre hullet fra den øvre enden.
Снаружи наденьте стойку на второй мотор. Два красных штифта проходят через мотор в серую раму, два чёрных входят в балку 9L. Ось шестерни входит во второе отверстие от верхнего конца.
Drücke die Stütze von außen an den zweiten Motor. Die zwei roten Stifte gehen durch den Motor in den grauen Rahmen, die zwei schwarzen in den 9L-Träger. Die Achse des Zahnrads kommt in das zweite Loch vom oberen Ende.
""")
dock(-130)

stage(53, 53, [.35,-.3,-1], """
Turn the back of the robot to you. Push a black pin into hole 3 and a blue axle pin, cross end first, into the end hole of two double-bent beams. Press them onto the grey frame from behind, one to each side, the bends around the red blocks.
Snu baksiden av roboten mot deg. Skyv en svart pinne inn i hull 3 og en blå akselpinne, kryssenden først, inn i endehullet på to dobbeltbøyde bjelker. Trykk dem på den grå rammen bakfra, én til hver side, med bøyene rundt de røde klossene.
Поверните робота к себе задней стороной. В две дважды изогнутые балки вставьте по чёрному штифту в отверстие 3 и по синему осевому штифту крестовым концом в крайнее отверстие. Сзади наденьте их на серую раму, по одной в каждую сторону, изгибами вокруг красных блоков.
Drehe die Rückseite des Roboters zu dir. Stecke in zwei doppelt gebogene Träger je einen schwarzen Stift in Loch 3 und einen blauen Achsstift, Kreuzende zuerst, in das Endloch. Drücke sie von hinten an den grauen Rahmen, einen zu jeder Seite, die Knicke um die roten Blöcke.
""")
for s in (1,-1):
    way(z=-120)
    put(32009,black,9*s,-1,-4,'YZx' if s>0 else 'YzX')
    way(z=-60)
    pin(s*3,-1,-3.5,'z')
    pin(s,-1,-3.5,'Z',43093)

rail(-1, 54, mirrored(RAIL, """
The second rail is a mirror image of the first.
Den andre skinnen er speilvendt av den første.
Вторая длинная балка зеркальна первой.
Die zweite Schiene ist spiegelbildlich zur ersten.
"""))
stage(60, 60, FRONT, """
Press the rail onto the robot from outside. The black and the long blue pins go into the rear post and the 5L beam. The grey block and the pin in the tube go into the front grey frame.
Trykk skinnen på roboten utenfra. De svarte og de lange blå pinnene går inn i bakstolpen og 5L-bjelken. Den grå blokken og pinnen i røret går inn i den fremste grå rammen.
Снаружи наденьте длинную балку на робота. Чёрный и длинные синие штифты входят в заднюю стойку и балку 5L. Серый блок и штифт в трубке входят в переднюю серую раму.
Drücke die Schiene von außen an den Roboter. Der schwarze und die langen blauen Stifte kommen in die hintere Stütze und den 5L-Träger. Der graue Block und der Stift im Rohr kommen in den vorderen grauen Rahmen.
""")
dock(-130)
drive_wheel(-1, 61, WHEEL)

# Page 62. The front cross beam.
stage(62, 62, FRONT, """
Push four long blue pins from behind into a red 11L beam, into the two outer holes at each end, long end first. They stick out on both sides.
Skyv fire lange blå pinner bakfra inn i en rød 11L-bjelke, i de to ytterste hullene i hver ende, den lange enden først. De stikker ut på begge sider.
Вставьте сзади четыре длинных синих штифта в красную балку 11L, в два крайних отверстия с каждого конца, длинным концом. Они выступают с обеих сторон.
Stecke von hinten vier lange blaue Stifte in einen roten 11L-Träger, in die zwei äußeren Löcher an jedem Ende, langes Ende zuerst. Sie stehen auf beiden Seiten heraus.
""", BOX)
beam(11,0,-1,12,'x','z',red)
way(z=-80)
for s in (-1,1):
    for x in (4,5):
        pin(x*s,-1,12,'z',6558)
stage(62, 62, FRONT, """
Press a red block onto each pair of pins, in front and behind, with their cross holes at the outer ends. Press a grey block with four pins into the front, holes 5 and 7.
Trykk en rød kloss på hvert par pinner, foran og bak, med krysshullene ytterst. Trykk en grå blokk med fire pinner inn foran, i hull 5 og 7.
Наденьте на каждую пару штифтов красный блок спереди и сзади, крестовыми отверстиями наружу. Спереди вставьте серый блок с четырьмя штифтами в отверстия 5 и 7.
Drücke auf jedes Stiftpaar vorn und hinten einen roten Block, Kreuzlöcher außen. Drücke vorn einen grauen Block mit vier Stiften in Loch 5 und 7.
""", MORE)
for z in (11,13):
    way(z=70 if z>12 else -70)
    for s in (-1,1):
        put(42003,red,s*5,-1,z,'yXz' if s>0 else 'Yxz')
way(z=80)
put(48989,grey,0,-1,13,'Yxz')
stage(62, 62, FRONT, """
From below, push a blue axle pin into the cross hole of each red block, cross end first. Push two black pins into the grey block, also from below.
Skyv en blå akselpinne nedenfra inn i krysshullet i hver røde kloss, kryssenden først. Skyv to svarte pinner inn i den grå blokken, også nedenfra.
Снизу вставьте в крестовое отверстие каждого красного блока синий осевой штифт крестовым концом. Также снизу вставьте два чёрных штифта в серый блок.
Stecke von unten in das Kreuzloch jedes roten Blocks einen blauen Achsstift, Kreuzende zuerst. Stecke zwei schwarze Stifte ebenfalls von unten in den grauen Block.
""", MORE)
way(y=60)
for s in (-1,1):
    for z in (11,13):
        pin(6*s,-.5,z,'Y',43093)
for x in (-1,1):
    pin(x,-.5,13,'y')
stage(62, 62, FRONT, """
Press the cross beam down onto the front of the robot. The four blue pins go into the grey blocks at the wheels, the two black pins into the front grey frame.
Trykk tverrbjelken ned på fronten av roboten. De fire blå pinnene går inn i de grå blokkene ved hjulene, de to svarte inn i den fremste grå rammen.
Сверху наденьте поперечную балку на перед робота. Четыре синих штифта входят в серые блоки у колёс, два чёрных в переднюю серую раму.
Drücke den Querträger von oben auf die Vorderseite des Roboters. Die vier blauen Stifte kommen in die grauen Blöcke an den Rädern, die zwei schwarzen in den vorderen grauen Rahmen.
""")
dock(y=-110)

stage(63, 63, [-1,-.6,.6], """
Push a grey 3L axle through the hole at the back of the colour sensor. Slide the cross hole of a small red block onto each end, round holes down.
Skyv en grå 3L-aksel gjennom hullet bak på fargesensoren. Skyv krysshullet i en liten rød kloss på hver ende, med de runde hullene ned.
Проденьте серую ось 3L через отверстие сзади на датчике цвета. На каждый конец наденьте маленький красный блок крестовым отверстием, круглые отверстия внизу.
Schiebe eine graue 3L-Achse durch das Loch hinten am Farbsensor. Schiebe auf jedes Ende das Kreuzloch eines kleinen roten Blocks, runde Löcher unten.
""", BOX)
put(95650,white,0,-2,14,'XZY')
way(130)
axle(3,0,-2,14)
for x in (-1,1):
    way(200 if x>0 else -50)
    put(6536,red,x,-2,14)
stage(63, 63, FRONT, """
Press the round holes of the two red blocks onto the free pins at the front. The lens looks at the floor.
Trykk de runde hullene i de to røde klossene på de ledige pinnene foran. Linsen ser ned på gulvet.
Наденьте два красных блока круглыми отверстиями на свободные штифты спереди. Линза смотрит в пол.
Drücke die runden Löcher der zwei roten Blöcke auf die freien Stifte vorn. Die Linse schaut auf den Boden.
""")
dock(z=100)


def lead(page, eye, length, words, *points, table=False):
    """A cable. Its way is an arrow, points in studs."""
    stage(page, page, eye, words, table)
    CABLES[len(STEPS)] = {length: 1}
    arrow(*points)


lead(63, FRONT, '25 cm', """
Plug a 25 cm cable into the top of the colour sensor. Lay it back over the grey frames and leave the other end free for now.
Koble en 25 cm-kabel til toppen av fargesensoren. Legg den bakover over de grå rammene, og la den andre enden være ledig foreløpig.
Вставьте кабель 25 см в датчик цвета сверху. Проложите его назад над серыми рамами, другой конец пока оставьте свободным.
Stecke ein 25-cm-Kabel oben in den Farbsensor. Lege es nach hinten über die grauen Rahmen und lass das andere Ende vorerst frei.
""", (-1,-3,3), (0,-3.4,6), (0,-4.6,9), (0,-7.3,11.5), (0,-7.8,13.3), (0,-5.4,14.4))

# Pages 64-69. The medium motor lies on the table, its hub towards the reader.
hub = [1,1,-.6,0,0,-1]
stage(64, 64, hub, """
Lay the medium motor on the table, the two lugs up. Put a long red block between them. Push two grey 3L axles through the lugs and the end holes of the block, the same length sticks out on both sides.
Legg den mellomstore motoren på bordet med de to festeørene opp. Sett en lang rød kloss mellom dem. Skyv to grå 3L-aksler gjennom ørene og endehullene i klossen, like mye stikker ut på begge sider.
Положите средний мотор на стол двумя проушинами вверх. Вставьте между ними длинный красный блок. Проденьте две серые оси 3L через проушины и крайние отверстия блока, концы выступают с обеих сторон одинаково.
Lege den mittleren Motor auf den Tisch, die zwei Laschen nach oben. Setze einen langen roten Block dazwischen. Schiebe zwei graue 3L-Achsen durch die Laschen und die Endlöcher des Blocks, auf beiden Seiten steht gleich viel heraus.
""", True)
put(99455,white,0,-5.5,-3,'XZY')
put(32184,red,0,-9,-5,'xyz')
way(100)
for y in (-8,-10):
    axle(3,0,y,-5)
stage(65, 65, hub, """
Push the cross hole of a black 2L beam onto each end of the axle farther from the red hub. The round holes point away from the hub.
Skyv krysshullet i en svart 2L-bjelke på hver ende av akselen lengst fra det røde navet. De runde hullene peker bort fra navet.
На каждый конец оси, дальней от красной ступицы, наденьте чёрную балку 2L крестовым отверстием. Круглые отверстия смотрят от ступицы.
Schiebe auf jedes Ende der Achse, die weiter von der roten Nabe entfernt ist, das Kreuzloch eines schwarzen 2L-Trägers. Die runden Löcher zeigen von der Nabe weg.
""", True)
for s in (-1,1):
    way(70*s)
    put(60483,black,s,-10,-5,'ZxY')
stage(66, 66, hub, """
Push a grey pin with a hole in its middle into each round hole. Push a second one like it onto its free end, turned so that its own pins point towards the hub and away from it.
Skyv en grå pinne med hull i midten inn i hvert runde hull. Skyv en lik pinne til på den ledige enden, vridd slik at dens egne pinner peker mot navet og bort fra det.
Вставьте в каждое круглое отверстие серый штифт с отверстием посередине. На его свободный конец наденьте такой же второй, повёрнутый так, чтобы его собственные концы смотрели к ступице и от неё.
Stecke in jedes runde Loch einen grauen Stift mit einem Loch in der Mitte. Schiebe auf sein freies Ende einen zweiten gleichen Stift, so gedreht, dass dessen Enden zur Nabe und von ihr weg zeigen.
""", True)
for s in (-1,1):
    way(70*s)
    put(87082,grey,2*s,-11,-5,'xyz')
    way(140*s)
    put(87082,grey,3*s,-11,-5,'yxZ')
stage(67, 67, hub, """
Push a black pin into the middle hole of each inner grey pin, on the side away from the red hub.
Skyv en svart pinne inn i midthullet i hver av de indre grå pinnene, på siden bort fra det røde navet.
Вставьте чёрный штифт в среднее отверстие каждого внутреннего серого штифта, со стороны, обратной красной ступице.
Stecke einen schwarzen Stift in das mittlere Loch jedes inneren grauen Stifts, auf der von der roten Nabe abgewandten Seite.
""", True)
way(y=-60)
for s in (-1,1):
    pin(2*s,-11.5,-5,'y')
stage(68, 68, hub, """
Push black pins into the end holes of a 13L beam and long blue pins into the holes next to them, short end first. Press the beam onto the four pins behind the motor, all pins point towards the red hub.
Skyv svarte pinner inn i endehullene på en 13L-bjelke og lange blå pinner inn i hullene ved siden av, den korte enden først. Trykk bjelken på de fire pinnene bak motoren, alle pinnene peker mot det røde navet.
Вставьте в крайние отверстия балки 13L чёрные штифты, а в соседние длинные синие коротким концом. Наденьте балку на четыре штифта позади мотора, все штифты смотрят к красной ступице.
Stecke in die Endlöcher eines 13L-Trägers schwarze Stifte und in die Löcher daneben lange blaue, kurzes Ende zuerst. Drücke den Träger auf die vier Stifte hinter dem Motor, alle Stifte zeigen zur roten Nabe.
""", True)
way(y=-150)
beam(13,0,-12,-5,'x','y')
way(y=-85)
for s in (-1,1):
    pin(5*s,-11,-5,'y',6558)
    pin(6*s,-11.5,-5,'y')
stage(69, 69, [-.3,1,.55,0,0,1], """
Turn the motor over. Press a curved white panel onto the blue and the black pin at each end. The panels bend away from the motor.
Snu motoren. Trykk et buet hvitt panel på den blå og den svarte pinnen i hver ende. Panelene bøyer seg bort fra motoren.
Переверните мотор. На синий и чёрный штифты с каждого конца наденьте изогнутую белую панель. Панели изгибаются от мотора.
Drehe den Motor um. Drücke an jedem Ende eine gebogene weiße Verkleidung auf den blauen und den schwarzen Stift. Die Verkleidungen biegen sich vom Motor weg.
""", True)
way(y=100)
put(61070,white,6,-11,-5,'YzX')
put(61071,white,-6,-11,-5,'yzx')

stage(70, 70, [-.7,-.35,-1], """
Turn the back of the robot to you. Lower the motor between the two large motors, red hub down. The hub goes onto the 7L axle, the two long blue pins of the gearbox into the round holes beside it.
Snu baksiden av roboten mot deg. Senk motoren ned mellom de to store motorene med det røde navet ned. Navet går på 7L-akselen, og de to lange blå pinnene på girkassen går inn i de runde hullene ved siden av.
Поверните робота к себе задней стороной. Опустите мотор между двумя большими моторами красной ступицей вниз. Ступица надевается на ось 7L, два длинных синих штифта редуктора входят в круглые отверстия рядом с ней.
Drehe die Rückseite des Roboters zu dir. Senke den Motor zwischen die zwei großen Motoren, rote Nabe nach unten. Die Nabe kommt auf die 7L-Achse, die zwei langen blauen Stifte des Getriebes in die runden Löcher daneben.
""")
dock(y=-160)

# Page 71. The rear cover lies on its outer side.
lying = [-1,1,.85,0,0,1]
stage(71, 71, lying, """
Build the rear cover on the table. Push four black pins into a long white panel without a sticker, two at the wide end and two in holes 1 and 3 of its side.
Bygg bakdekselet på bordet. Skyv fire svarte pinner inn i et langt hvitt panel uten klistremerke, to i den brede enden og to i hull 1 og 3 på siden.
Соберите заднюю крышку на столе. Вставьте четыре чёрных штифта в длинную белую панель без наклейки, два в широкий конец и два в отверстия 1 и 3 сбоку.
Baue die hintere Abdeckung auf dem Tisch. Stecke vier schwarze Stifte in eine lange weiße Verkleidung ohne Aufkleber, zwei in das breite Ende und zwei in Loch 1 und 3 der Seite.
""", True)
put(64393,white,2,-2,-6,'zXY')
way(-60)
for y in (-4,-6):
    pin(1.5,y,-6)
way(y=60)
for x in (2,4):
    pin(x,-1.5,-5,'y')
stage(71, 71, lying, """
Press a 9L beam onto the two side pins with holes 2 and 4, counted from the wide end. Press two grey blocks with four pins into holes 3 and 5 and into holes 7 and 9.
Trykk en 9L-bjelke på de to sidepinnene med hull 2 og 4, talt fra den brede enden. Trykk to grå blokker med fire pinner i hull 3 og 5 og i hull 7 og 9.
Наденьте балку 9L на два боковых штифта отверстиями 2 и 4, считая от широкого конца. Вставьте два серых блока с четырьмя штифтами в отверстия 3 и 5 и в отверстия 7 и 9.
Drücke einen 9L-Träger mit Loch 2 und 4 auf die zwei Seitenstifte, vom breiten Ende gezählt. Drücke zwei graue Blöcke mit vier Stiften in Loch 3 und 5 und in Loch 7 und 9.
""", True)
way(-70)
beam(9,1,-7,-6,'y')
way(-140)
for y in (-6,-10):
    put(48989,grey,0,y,-6,'Zyx')
stage(71, 71, lying, """
Push three black pins from above into the grey blocks: two into the block at the wide end, one into the nearer hole of the other. Press a second 9L beam onto the free pins, level with the first.
Skyv tre svarte pinner ovenfra inn i de grå blokkene: to i blokken ved den brede enden, én i det nærmeste hullet i den andre. Trykk en 9L-bjelke til på de ledige pinnene, på linje med den første.
Вставьте сверху в серые блоки три чёрных штифта: два в блок у широкого конца, один в ближнее отверстие другого. Наденьте на свободные штифты вторую балку 9L вровень с первой.
Stecke von oben drei schwarze Stifte in die grauen Blöcke: zwei in den Block am breiten Ende, einen in das nähere Loch des anderen. Drücke einen zweiten 9L-Träger auf die freien Stifte, bündig mit dem ersten.
""", True)
way(z=60)
for y in (-5,-7,-9):
    pin(0,y,-5.5,'z')
way(-90)
beam(9,-1,-7,-6,'y')
stage(71, 71, lying, """
Push four black pins into the long white panel with the EV3 sticker, in the same places as in the first. Press its side pins into holes 2 and 4 of the beam.
Skyv fire svarte pinner inn i det lange hvite panelet med EV3-klistremerket, på samme steder som i det første. Trykk sidepinnene inn i hull 2 og 4 på bjelken.
Вставьте четыре чёрных штифта в длинную белую панель с наклейкой EV3, в те же места, что и в первой. Боковые штифты вставьте в отверстия 2 и 4 балки.
Stecke vier schwarze Stifte in die lange weiße Verkleidung mit dem EV3-Aufkleber, an dieselben Stellen wie bei der ersten. Drücke ihre Seitenstifte in Loch 2 und 4 des Trägers.
""", True)
way(-150)
put(64681,white,-2,-2,-6,'ZxY')
way(-70)
for y in (-4,-6):
    pin(-1.5,y,-6)
way(-150,60)
for x in (2,4):
    pin(-x,-1.5,-5,'y')
stage(71, 71, lying, """
Press a 9L beam across onto the four pins at the wide ends. The three middle holes stay free, and so does the hole next to each end.
Trykk en 9L-bjelke på tvers på de fire pinnene i de brede endene. De tre midterste hullene er ledige, og det samme er hullet nest ytterst på hver side.
Наденьте поперёк балку 9L на четыре штифта у широких концов. Три средних отверстия остаются свободными, как и второе отверстие с каждого конца.
Drücke einen 9L-Träger quer auf die vier Stifte an den breiten Enden. Die drei mittleren Löcher bleiben frei, ebenso das zweite Loch von jedem Ende.
""", True)
way(y=100)
beam(9,0,-1,-5,'x','y')
stage(71, 71, REAR_1, """
Turn the back of the robot to you, wide end of the cover down. Press its three free pins into the T beam and into the red block of the motor above it.
Snu baksiden av roboten mot deg, med den brede enden av dekselet ned. Trykk de tre ledige pinnene inn i T-bjelken og den røde klossen på motoren over den.
Поверните робота к себе задней стороной, широкий конец крышки внизу. Вставьте три её свободных штифта в Т-образную балку и в красный блок мотора над ней.
Drehe die Rückseite des Roboters zu dir, breites Ende der Abdeckung nach unten. Drücke ihre drei freien Stifte in den T-Träger und in den roten Block des Motors darüber.
""")
dock(z=-130)
lead(72, FRONT, '25 cm', """
Plug a 25 cm cable into the medium motor from above. Let it hang forward over the gearbox and leave the other end free for now.
Koble en 25 cm-kabel til den mellomstore motoren ovenfra. La den henge fremover over girkassen, og la den andre enden være ledig foreløpig.
Вставьте кабель 25 см в средний мотор сверху. Перекиньте его вперёд через редуктор, другой конец пока оставьте свободным.
Stecke von oben ein 25-cm-Kabel in den mittleren Motor. Lass es nach vorn über das Getriebe hängen und lass das andere Ende vorerst frei.
""", (0,-14,4), (0,-18,3), (0,-20,0), (0,-19,-2.5), (0,-15.3,-3.4))

# Pages 73-81. The neck beams are placed level, then raised around the bend of the rear leg.
RISE = degrees(atan2(3,4))
neck = [('x',RISE,(0,-15,-5))]
stage(73, 73, FRONT, """
Build the neck on the table. Push two long blue pins into a bent beam: one into hole 4 of its long arm, one into the round hole of its short arm. They stick out equally on both sides.
Bygg halsen på bordet. Skyv to lange blå pinner inn i en bøyd bjelke: én i hull 4 på den lange armen, én i det runde hullet på den korte armen. De stikker like langt ut på begge sider.
Соберите шею на столе. Вставьте два длинных синих штифта в изогнутую балку: один в отверстие 4 длинного плеча, другой в круглое отверстие короткого плеча. Они одинаково выступают с обеих сторон.
Baue den Hals auf dem Tisch. Stecke zwei lange blaue Stifte in einen gebogenen Träger: einen in Loch 4 des langen Arms, einen in das runde Loch des kurzen Arms. Sie stehen auf beiden Seiten gleich weit heraus.
""", True)
turns[:] = neck
put(32271,black,0,-15,1,'yxZ')
way(-80)
pin(0,-15,-2,'x',6558)
turns.clear()
way(-80)
pin(0,-14,-5,'x',6558)
stage(74, 74, FRONT, """
Slide the round hole of a short red joiner onto each end of the lower pin. Push a blue axle pin into each joiner from below, cross end first.
Skyv det runde hullet i en kort rød kobling på hver ende av den nederste pinnen. Skyv en blå akselpinne nedenfra inn i hver kobling, kryssenden først.
Наденьте на каждый конец нижнего штифта короткий красный соединитель круглым отверстием. Снизу вставьте в каждый соединитель синий осевой штифт крестовым концом.
Schiebe auf jedes Ende des unteren Stifts das runde Loch eines kurzen roten Verbinders. Stecke von unten in jeden Verbinder einen blauen Achsstift, Kreuzende zuerst.
""", True)
for x in (-1,1):
    way(60*x)
    put(32013,red,x,-14,-5,'xzY')
    way(60*x,50)
    pin(x,-12.5,-5,'Y',43093)
stage(75, 75, FRONT, """
Press a second bent beam onto the far end of the upper blue pin, with hole 2 counted from the end of its long arm. Its short arm hangs down at the front.
Trykk en ny bøyd bjelke på den bortre enden av den øvre blå pinnen, med hull 2 talt fra enden av den lange armen. Den korte armen henger ned foran.
Наденьте вторую изогнутую балку на дальний конец верхнего синего штифта, отверстием 2 от конца её длинного плеча. Короткое плечо спереди смотрит вниз.
Drücke einen zweiten gebogenen Träger auf das hintere Ende des oberen blauen Stifts, mit Loch 2 vom Ende seines langen Arms. Sein kurzer Arm hängt vorn nach unten.
""", True)
turns[:] = neck
way(90)
put(32271,black,1,-15,-3,'yXz')
turns.clear()


def brace(s):
    # The bent end of the post lies along the raised neck beam.
    global hand
    hand = s
    put(32271,black,2,-12,-1,'zXY')
    turns[:] = neck
    way(-60)
    pin(1.5,-15,1)
    pin(1.5,-15,2,'x',43093)
    turns.clear()
    way(70)
    axle(3,2,-12,-1)
    way(120)
    put(32013,red,4,-12,-1,'yzx')
    way(120,60)
    pin(4,-11,-1,'y',6558)
    hand = 1


stage(76, 76, FRONT, """
Push a blue axle pin, cross end first, into the end hole of the short arm of a bent beam. Push a black pin into the hole next to it. From the other side, push a 3L axle into the end hole of the long arm. Add a short red joiner and a long blue pin from below, short end first.
Skyv en blå akselpinne, kryssenden først, inn i endehullet på den korte armen av en bøyd bjelke. Skyv en svart pinne inn i hullet ved siden av. Skyv en 3L-aksel fra den andre siden inn i endehullet på den lange armen. Sett på en kort rød kobling og en lang blå pinne nedenfra, den korte enden først.
Вставьте синий осевой штифт крестовым концом в крайнее отверстие короткого плеча изогнутой балки. Вставьте чёрный штифт в соседнее отверстие. С другой стороны вставьте ось 3L в крайнее отверстие длинного плеча. Наденьте короткий красный соединитель и вставьте снизу длинный синий штифт коротким концом.
Stecke einen blauen Achsstift mit dem Kreuzende zuerst in das Endloch des kurzen Arms eines gebogenen Trägers. Stecke einen schwarzen Stift in das Loch daneben. Schiebe von der anderen Seite eine 3L-Achse in das Endloch des langen Arms. Setze einen kurzen roten Verbinder und von unten einen langen blauen Stift an, kurzes Ende zuerst.
""", BOX)
brace(1)
stage(76, 76, FRONT, """
Press the two short pins from the far side into the second neck beam, into the two holes right behind its bend. The post stands upright.
Trykk de to korte pinnene fra baksiden inn i den andre halsbjelken, i de to hullene rett bak bøyen. Stolpen står loddrett.
С дальней стороны вставьте два коротких штифта во вторую балку шеи, в два отверстия сразу за изгибом. Стойка стоит вертикально.
Drücke die zwei kurzen Stifte von der Rückseite in den zweiten Halsträger, in die zwei Löcher direkt hinter dem Knick. Die Stütze steht senkrecht.
""", True)
dock(100)
stage(77, 77, FRONT, """
Push a long blue pin into the hole at the bend of the same neck beam, short end first. Push a grey 3L axle into the end hole of its short arm.
Skyv en lang blå pinne inn i hullet ved bøyen på den samme halsbjelken, den korte enden først. Skyv en grå 3L-aksel inn i endehullet på den korte armen.
Вставьте длинный синий штифт коротким концом в отверстие на изгибе той же балки шеи. В крайнее отверстие её короткого плеча вставьте серую ось 3L.
Stecke einen langen blauen Stift in das Loch am Knick desselben Halsträgers, kurzes Ende zuerst. Schiebe eine graue 3L-Achse in das Endloch seines kurzen Arms.
""", True)
turns[:] = neck
way(-90)
pin(0,-15,3,'X',6558)
# The sensor and its axle follow the short arm of the neck beams.
turns[:] = head = [('x',2*RISE-90,(0,-19.52,2.36))]
way(-90)
axle(3,0,-19.52,3.36)
turns.clear()
stage(78, 78, FRONT, """
Slide the hole at the back of the infrared sensor onto the 3L axle. The black window looks forward, away from the neck.
Skyv hullet bak på den infrarøde sensoren på 3L-akselen. Det svarte vinduet ser forover, bort fra halsen.
Наденьте инфракрасный датчик отверстием сзади на ось 3L. Чёрное окно смотрит вперёд, от шеи.
Schiebe das Loch hinten am Infrarotsensor auf die 3L-Achse. Das schwarze Fenster schaut nach vorn, vom Hals weg.
""", True)
turns[:] = head
way(-190)
put(95654,white,0,-19.52,2.36,'XyZ')
turns.clear()
lead(78, REAR, '35 cm', """
Turn the back of the neck to you. Plug a 35 cm cable into the back of the infrared sensor. Let it hang down in front of the neck and leave the other end free.
Snu baksiden av halsen mot deg. Koble en 35 cm-kabel til baksiden av den infrarøde sensoren. La den henge ned foran halsen, og la den andre enden være ledig.
Поверните шею к себе задней стороной. Вставьте кабель 35 см сзади в инфракрасный датчик. Пусть он свисает перед шеей, другой конец оставьте свободным.
Drehe die Rückseite des Halses zu dir. Stecke ein 35-cm-Kabel hinten in den Infrarotsensor. Lass es vor dem Hals hängen und lass das andere Ende frei.
""", (0,-12,4), (0,-19,-3), (0,-21.5,-1.5), (0,-21,.5), table=True)
stage(79, 79, [-1,-.6,.25], """
Press a third bent beam onto the near side: its long arm onto the two long blue pins, its short arm onto the 3L axle. Both outer neck beams look the same.
Trykk en tredje bøyd bjelke på fra denne siden: den lange armen på de to lange blå pinnene, den korte armen på 3L-akselen. Begge de ytre halsbjelkene er like.
С ближней стороны наденьте третью изогнутую балку: длинным плечом на два длинных синих штифта, коротким на ось 3L. Обе наружные балки шеи выглядят одинаково.
Drücke einen dritten gebogenen Träger auf die vordere Seite: den langen Arm auf die zwei langen blauen Stifte, den kurzen Arm auf die 3L-Achse. Beide äußeren Halsträger sehen gleich aus.
""", True)
turns[:] = neck
way(-100)
put(32271,black,-1,-15,-3,'yXz')
turns.clear()
stage(80, 80, FRONT, """
Build the second post as a mirror image of the first. Slide a long red joiner halfway onto the inner end of its 3L axle. Push a black pin into the middle hole of the joiner from below.
Bygg den andre stolpen speilvendt av den første. Skyv en lang rød kobling halvveis på den indre enden av 3L-akselen. Skyv en svart pinne nedenfra inn i midthullet på koblingen.
Соберите вторую стойку зеркально первой. На внутренний конец её оси 3L наденьте до середины длинный красный соединитель. Снизу вставьте в среднее отверстие соединителя чёрный штифт.
Baue die zweite Stütze spiegelbildlich zur ersten. Schiebe einen langen roten Verbinder halb auf das innere Ende ihrer 3L-Achse. Stecke von unten einen schwarzen Stift in das mittlere Loch des Verbinders.
""", BOX)
brace(-1)
way(70)
put(32034,red,0,-12,-1,'yzx')
way(70,50)
pin(0,-11.5,-1,'y')
stage(80, 80, FRONT, """
Press the post onto the near neck beam, into the two holes behind the bend. The red joiner takes the axle of the first post at the same time.
Trykk stolpen på den nærmeste halsbjelken, i de to hullene bak bøyen. Den røde koblingen tar samtidig akselen på den første stolpen.
Вставьте стойку в ближнюю балку шеи, в два отверстия за изгибом. Красный соединитель при этом надевается на ось первой стойки.
Drücke die Stütze an den vorderen Halsträger, in die zwei Löcher hinter dem Knick. Der rote Verbinder nimmt dabei die Achse der ersten Stütze auf.
""", True)
dock(-100)
stage(81, 81, FRONT, """
Press a 13L beam from below onto the two long blue pins and the black pin, holes 3, 7 and 11. Push a red pin with stop from above into holes 2 and 12.
Trykk en 13L-bjelke nedenfra på de to lange blå pinnene og den svarte pinnen, hull 3, 7 og 11. Skyv en rød pinne med stopp ovenfra inn i hull 2 og 12.
Снизу наденьте балку 13L на два длинных синих штифта и чёрный штифт, отверстия 3, 7 и 11. Сверху вставьте в отверстия 2 и 12 по красному штифту с упором.
Drücke einen 13L-Träger von unten auf die zwei langen blauen Stifte und den schwarzen Stift, Loch 3, 7 und 11. Stecke von oben in Loch 2 und 12 je einen roten Stift mit Anschlag.
""", True)
way(y=80)
beam(13,0,-11,-1,'x','y')
way(y=25)
for x in (-5,5):
    pin(x,-11,-1,'y',32054)
stage(82, 82, FRONT, """
Lower the neck onto the robot, sensor to the front. The red pins go into the small red blocks beside the big gears, the long blue pins into the motors. The two short blue pins go into the 13L beam behind.
Senk halsen ned på roboten med sensoren frem. De røde pinnene går inn i de små røde klossene ved de store tannhjulene, de lange blå inn i motorene. De to korte blå pinnene går inn i 13L-bjelken bak.
Опустите шею на робота датчиком вперёд. Красные штифты входят в маленькие красные блоки у больших шестерён, длинные синие в моторы. Два коротких синих штифта входят в балку 13L сзади.
Senke den Hals auf den Roboter, Sensor nach vorn. Die roten Stifte kommen in die kleinen roten Blöcke neben den großen Zahnrädern, die langen blauen in die Motoren. Die zwei kurzen blauen Stifte kommen in den 13L-Träger dahinter.
""")
dock(y=-150)

# Pages 83 and 84. The EV3 leans back between four red pins with stop. They are pulled out by
# one hole while it goes in.
lean = [('x',-BRICK,(0,-5.6,8.8))]


stops = [n for n,row in enumerate((r for s in STEPS for r in s[3]), 1)
         if row.endswith(' 32054.dat') and any(abs(abs(float(row.split()[2]))-x) < 1 for x in (100,120))
         and float(row.split()[4]) > 20]


def aside(*ids):
    """Draw the four stop pins one hole further out."""
    for n in stops:
        side = 1 if n in RIGHT else -1
        POSE.setdefault(label(), []).append(([n], lambda pos, m, side=side: ((pos[0]+22*side, *pos[1:]), m)))


RIGHT = {n for n,row in enumerate((r for s in STEPS for r in s[3]), 1) if float(row.split()[2]) > 0}

stage(82, 82, FRONT, """
Pull the four red pins with stop outwards by one hole: two at the front uprights, two at the T beams on top. They will hold the EV3 later.
Trekk de fire røde pinnene med stopp ett hull utover: to på de fremre stolpene, to på T-bjelkene øverst. De skal holde EV3 senere.
Вытяните четыре красных штифта с упором на одно отверстие наружу: два у передних стоек, два у верхних Т-образных балок. Позже они будут держать EV3.
Ziehe die vier roten Stifte mit Anschlag um ein Loch nach außen: zwei an den vorderen Stützen, zwei an den T-Trägern oben. Sie halten später den EV3.
""")
show(stops)
aside()
for x,y,z in ((6.7,-5.6,8.8), (7.7,-13,3)):
    y, z = turned([('x',BRACKET,(0,-12,0))], (0,y,z))[0][1:] if z < 5 else (y,z)
    arrow((x+1,y,z), (x+2.6,y,z))
    arrow((-x-1,y,z), (-x-2.6,y,z))


def leaning(eye):
    """This view of the lying EV3, for the EV3 in its place on the robot."""
    base = turned(lean, (0,0,0))[0]
    return [a-b for v in (eye, (0,-1,0)) for a,b in zip(turned(lean, v)[0], base)]


def shoulder(s, words, start):
    stage(83, 83, leaning([-1,-.7,1]), words, start)
    turns[:] = lean
    # The lower panel sits on the brick. Its upper face carries the second panel.
    put(64683 if s>0 else 64391,white,5*s,-7.6,.8,'YZx' if s>0 else 'yZX')
    way(-60*s)
    for y in (-7.6,-6.6):
        pin(4.5*s,y,.8)
    way(z=-60)
    for x in (7,9):
        pin(x*s,-7.6,.3,'z')
    way(z=-130)
    put(64391 if s>0 else 64683,white,5*s,-7.6,-.2,'yzx' if s>0 else 'YzX')
    turns.clear()


shoulder(1, """
Build two shoulders on the table, each from two short white panels. Push two black pins into the side of a panel and two into its short end. Press a mirror image panel onto the side pins, smooth sides out.
Bygg to skuldre på bordet, hver av to korte hvite paneler. Skyv to svarte pinner inn i siden på et panel og to inn i kortenden. Trykk et speilvendt panel på sidepinnene, med de glatte sidene ut.
Соберите на столе два плеча, каждое из двух коротких белых панелей. Вставьте два чёрных штифта сбоку в панель и два в её короткий конец. Наденьте на боковые штифты зеркальную панель, гладкими сторонами наружу.
Baue auf dem Tisch zwei Schultern aus je zwei kurzen weißen Verkleidungen. Stecke zwei schwarze Stifte in die Seite einer Verkleidung und zwei in ihr kurzes Ende. Drücke eine spiegelbildliche Verkleidung auf die Seitenstifte, glatte Seiten außen.
""", True)
first_shoulder = list(since(len(STEPS)))
shoulder(-1, """
Build the second shoulder as a mirror image. The two free pins of each shoulder point towards the EV3.
Bygg den andre skulderen speilvendt. De to ledige pinnene på hver skulder peker mot EV3.
Соберите второе плечо зеркально. Два свободных штифта каждого плеча смотрят на EV3.
Baue die zweite Schulter spiegelbildlich. Die zwei freien Stifte jeder Schulter zeigen zum EV3.
""", True)
second_shoulder = list(since(len(STEPS)))
stage(83, 83, leaning([-1,-.7,1]), """
Close the battery lid of the EV3. Press one shoulder onto each side at the end with ports A to D. The two pins go into the upper row of holes next to the screen.
Lukk batteridekselet på EV3. Trykk en skulder på hver side ved enden med port A til D. De to pinnene går inn i den øvre hullraden ved siden av skjermen.
Закройте батарейный отсек EV3. С каждой стороны у торца с портами A–D наденьте плечо. Два штифта входят в верхний ряд отверстий рядом с экраном.
Schließe den Batteriedeckel des EV3. Drücke an jede Seite am Ende mit den Anschlüssen A bis D eine Schulter. Die zwei Stifte kommen in die obere Lochreihe neben dem Display.
""", True)
turns[:] = lean
put(95646,white,0,-7.6,4.8,'XyZ')
turns.clear()
show(first_shoulder, 110)
show(second_shoulder, -110)
brick = [*first_shoulder, *second_shoulder, count()]
IN = 0, -110, 190  # Way of the EV3 between the uprights.


def plug(port, out=0):
    """A point in studs in front of this socket of the EV3 on the robot."""
    x, end = (3.5-1.4*port, 1) if port in (1,2,3,4) else (2.1-1.4*'ABCD'.index(port), -1)
    return tuple(turned(lean, (x, -7, 4.8+end*(6.95+out)))[0])

stage(84, 84, [-1,-.15,.45], """
Hold the EV3 in front of the robot, ports 1 to 4 down. Plug the cable of the colour sensor into port 3 and the cable of the infrared sensor into port 4.
Hold EV3 foran roboten med port 1 til 4 ned. Koble kabelen fra fargesensoren til port 3 og kabelen fra den infrarøde sensoren til port 4.
Держите EV3 перед роботом портами 1–4 вниз. Вставьте кабель датчика цвета в порт 3, а кабель инфракрасного датчика в порт 4.
Halte den EV3 vor den Roboter, Anschlüsse 1 bis 4 nach unten. Stecke das Kabel des Farbsensors in Anschluss 3 und das Kabel des Infrarotsensors in Anschluss 4.
""")
aside()
show(brick, *IN)
near(260)
arrow((0,-5.4,14.4), (0,-7,14.6), *(tuple(a+b/20 for a,b in zip(plug(3,out), IN)) for out in (1.4,.2)))
arrow((0,-20.6,.6), (-1,-19,-1), (-1.6,-13,3), *(tuple(a+b/20 for a,b in zip(plug(4,out), IN)) for out in (2,.2)))
stage(84, 84, [-1,-.25,.12], """
Slide the EV3 in between the uprights, screen forward. Lay both cables under it. Its side holes stand behind the four red pins.
Skyv EV3 inn mellom stolpene med skjermen frem. Legg begge kablene under den. Sidehullene står rett bak de fire røde pinnene.
Вдвиньте EV3 между стойками экраном вперёд. Оба кабеля проложите под ним. Его боковые отверстия стоят напротив четырёх красных штифтов.
Schiebe den EV3 zwischen die Stützen, Display nach vorn. Lege beide Kabel darunter. Seine seitlichen Löcher stehen hinter den vier roten Stiften.
""")
aside()
show(brick, *IN)
arrow((-5.6,-11,14), (-5.6,-7,7.6))
stage(84, 84, [-1,-.45,-.15], """
Push the four red pins home. The two lower ones go into the EV3, the two upper ones into the shoulders.
Skyv de fire røde pinnene helt inn. De to nederste går inn i EV3, de to øverste inn i skuldrene.
Вставьте четыре красных штифта до конца. Два нижних входят в EV3, два верхних в плечи.
Schiebe die vier roten Stifte ganz hinein. Die zwei unteren kommen in den EV3, die zwei oberen in die Schultern.
""")
show([n for n in stops if n not in RIGHT], -90)
second([1,-.45,-.15], ([n for n in stops if n in RIGHT], (90,0,0)))

SOCKETS = [1,-1,.3]  # Ports A and B with the motor on their side. Port C from the other side.
lead(84, SOCKETS, '0', """
Plug the cable of the medium motor into port A at the top end of the EV3.
Koble kabelen fra den mellomstore motoren til port A i den øvre enden av EV3.
Вставьте кабель среднего мотора в порт A на верхнем торце EV3.
Stecke das Kabel des mittleren Motors in Anschluss A am oberen Ende des EV3.
""", (0,-15,-3.4), (.6,-17.5,-3.2), (2.6,-18,-1.5), *(plug('A',out) for out in (1.6,.2)))
CABLES.pop(len(STEPS))
lead(85, SOCKETS, '25 cm', """
Plug a 25 cm cable into port B. Plug the other end into the large motor on the side of port A.
Koble en 25 cm-kabel til port B. Koble den andre enden til den store motoren på samme side som port A.
Вставьте кабель 25 см в порт B. Другой конец вставьте в большой мотор со стороны порта A.
Stecke ein 25-cm-Kabel in Anschluss B. Stecke das andere Ende in den großen Motor auf der Seite von Anschluss A.
""", (4,-12.4,-3.4), (4.2,-16,-3.2), (3.2,-17.5,-.8), *(plug('B',out) for out in (2,.2)))
lead(86, [-1,-1,.3], '25 cm', """
Plug the last 25 cm cable into port C and into the other large motor. Keep all cables above the gears and away from them.
Koble den siste 25 cm-kabelen til port C og til den andre store motoren. Hold alle kablene over tannhjulene og unna dem.
Вставьте последний кабель 25 см в порт C и в другой большой мотор. Держите все кабели над шестернями и подальше от них.
Stecke das letzte 25-cm-Kabel in Anschluss C und in den anderen großen Motor. Halte alle Kabel über den Zahnrädern und von ihnen weg.
""", (-4,-12.4,-3.4), (-4.2,-16,-3.2), (-3.2,-17.5,-.8), *(plug('C',out) for out in (2,.2)))


# Pages 87-118. The arms. The large gear turns a whole arm about the axis y=-10, z=0.
def link(n, a, b):
    # A rod from ball centre a to ball centre b, closed side of the cups down.
    x, y, z = (q-p for p, q in zip(a, b))
    h, l = hypot(x,z), hypot(x,y,z)
    put(n,black,*a,(-z/h,x*y/h/l,x/l, 0,-h/l,y/l, x/h,y*z/h/l,z/l))


# The hand after the second bend of the arm. The other two angles make both rods fit.
HAND, CRANK, JAW = 2*RISE-90, -1.14, 38.83
elbow, wrist = [('y',RISE,(15,0,4))], [('y',HAND,(15,0,4))]
crank, jaw = [('y',CRANK,(15,0,5))]+wrist, [('y',JAW,(16,0,9))]+wrist
fingertip = [('y',-RISE,(16.6,0,15.2))]+wrist


def step(page, words):
    turns.clear()
    stage(page, page, FRONT if hand>0 else FRONT_1, words, True)


def at(group, x=0, y=0, z=0):
    """The next parts follow this group and are drawn pulled back by this much."""
    turns[:] = group
    way(x,y,z)


def upper_arm(page, words):
    """Pages 87-91 and 102-106."""
    step(page, words[0])
    put(32034,red,9,-9,0,'yzx')
    way(-60)
    pin(7.5,-9,0,'x',43093)
    way(60)
    axle(2,10.5,-9,0)
    step(page+1, words[1])
    way(70)
    put(32192,red,12,-9,0,'YZx')
    way(70,-60)
    pin(12,-9.5,0,'y')
    step(page+2, words[2])
    way(y=-70)
    put(32348,black,9,-10,0,'zYx')
    way(y=-150)
    axle(3,9,-10,0,'y')
    step(page+3, words[3])
    way(y=-70)
    put(32039,grey,8,-11,0,'yZX')
    way(-60,-70)
    pin(7.5,-11,0,'x',43093)
    at(elbow,y=60)
    pin(15,-9.5,2,'Y',43093)
    step(page+4, words[4])
    at(elbow,y=120)
    put(32348,black,15,-9,1,'XYz')
    way(y=60)
    pin(15,-9.5,1,'y',43093)
    pin(15,-9.5,3,'y')


def split_block():
    at(elbow,y=-60)
    put(92907,grey,15,-10,3,'XZY')


def crank_block(y, block, ball):
    """A block of the crank with its ball, pulled along the wrist axle."""
    at(crank,y=block)
    if y < -9:
        put(32184,red,14,-10,5,'yxZ')
        way(y=ball)
        pin(13,-9.5,5,'Y',2736,grey)
    else:
        put(32184,red,16,-8,5,'yxZ')
        way(y=ball)
        pin(17,-8.5,5,'y',2736,grey)


def short_link():
    turns.clear()
    way(y=-60)
    a, b = turned(crank,(17,-9.1,5))[0], turned(jaw,(17,-9,11))[0]
    link(32005,a,b)
    at(jaw,y=20)
    pin(17,-8.5,11,'y',6628)
    for x,y,z in (a,b):
        arrow((x,y-2.4,z), (x,y-.9,z))


def small_jaw():
    at(jaw,y=70)
    put(32140,black,16,-8,14,'xYZ')
    way(y=20)
    for z in (11,13):
        pin(16,-8.5,z,'y')


def upper_jaw():
    at(jaw,y=-70)
    put(32271,black,16,-9,9,'XYz')


def lower_wrist():
    at(wrist,y=70)
    put(32140,black,15,-8,6)
    way(y=-60)
    for z in (6,7):
        axle(3,15,-9,z,'y')


def long_blue(y):
    at(wrist,y=y)
    pin(15,-9,9,'Y',6558)


def finger(lift=70):
    at(wrist,y=-lift)
    put(32271,black,15,-9,8)
    way(y=-lift-80)
    axle(3,15,-9,8,'y')


def wrist_cap():
    at(wrist,y=-60)
    put(32140,black,15,-10,6)
    at(jaw,y=-150)
    pin(16,-9,9,'Y',6587,28)


def teeth():
    at(fingertip,y=-70)
    axle(3,16.6,-9,15.2,'y')
    way(y=60)
    put(41669,red,16.6,-8,15.2,'ZYX')
    way(y=-140)
    put(41669,red,16.6,-10,15.2,'zyX')


def long_link():
    turns.clear()
    way(y=60)
    a = turned(crank,(13,-8.9,5))[0]
    link(32293,(9,-5.9,-2),a)
    arrow((a[0],a[1]+2.4,a[2]), (a[0],a[1]+.9,a[2]))


UPPER = ["""
Build the first arm on the table. Push a red 2L axle halfway into one end of a long red joiner. Push a blue axle pin into the other end, cross end first.
Bygg den første armen på bordet. Skyv en rød 2L-aksel halvveis inn i den ene enden av en lang rød kobling. Skyv en blå akselpinne inn i den andre enden, kryssenden først.
Соберите первую руку на столе. Вставьте красную ось 2L до середины в один конец длинного красного соединителя. В другой конец вставьте синий осевой штифт крестовым концом.
Baue den ersten Arm auf dem Tisch. Schiebe eine rote 2L-Achse halb in ein Ende eines langen roten Verbinders. Stecke in das andere Ende einen blauen Achsstift, Kreuzende zuerst.
""", """
Slide a bent red joiner onto the red axle, its free end points forward. Push a black pin into its round hole from above.
Skyv en vinklet rød kobling på den røde akselen, med den ledige enden pekende forover. Skyv en svart pinne ovenfra inn i det runde hullet.
Наденьте на красную ось угловой красный соединитель, его свободный конец смотрит вперёд. Сверху вставьте в круглое отверстие чёрный штифт.
Schiebe einen gewinkelten roten Verbinder auf die rote Achse, sein freies Ende zeigt nach vorn. Stecke von oben einen schwarzen Stift in sein rundes Loch.
""", """
Press a short bent beam with hole 4 from its end onto the black pin, its bend over the bent joiner. Push a grey 3L axle down through the end hole and the red joiner.
Trykk en kort bøyd bjelke med hull 4 fra enden på den svarte pinnen, med bøyen over den vinklede koblingen. Skyv en grå 3L-aksel ned gjennom endehullet og den røde koblingen.
Наденьте короткую изогнутую балку четвёртым от конца отверстием на чёрный штифт, изгиб над угловым соединителем. Сверху проденьте серую ось 3L через крайнее отверстие и красный соединитель.
Drücke einen kurzen gebogenen Träger mit Loch 4 vom Ende auf den schwarzen Stift, Knick über dem gewinkelten Verbinder. Schiebe eine graue 3L-Achse von oben durch das Endloch und den roten Verbinder.
""", """
Slide a small grey joiner onto the axle from above and push a blue axle pin into its open side, cross end first. Push another blue axle pin from below into the free end hole of the beam, cross end first.
Skyv en liten grå kobling på akselen ovenfra, og skyv en blå akselpinne inn i den åpne siden, kryssenden først. Skyv en blå akselpinne til nedenfra inn i det ledige endehullet på bjelken, kryssenden først.
Сверху наденьте на ось маленький серый соединитель и вставьте в его боковое отверстие синий осевой штифт крестовым концом. Ещё один синий осевой штифт вставьте снизу крестовым концом в свободное крайнее отверстие балки.
Schiebe einen kleinen grauen Verbinder von oben auf die Achse und stecke in seine offene Seite einen blauen Achsstift, Kreuzende zuerst. Stecke einen weiteren blauen Achsstift von unten in das freie Endloch des Trägers, Kreuzende zuerst.
""", """
Push a blue axle pin from above, cross end first, into the end hole of a second short bent beam. Push a black pin into hole 3. Press this beam onto the arm from below, the two blue pins lock each other's beam.
Skyv en blå akselpinne ovenfra, kryssenden først, inn i endehullet på en ny kort bøyd bjelke. Skyv en svart pinne inn i hull 3. Trykk bjelken på armen nedenfra, de to blå pinnene låser hverandres bjelke.
Вставьте сверху синий осевой штифт крестовым концом в крайнее отверстие второй короткой изогнутой балки. В отверстие 3 вставьте чёрный штифт. Снизу наденьте эту балку на руку, два синих штифта входят в отверстия другой балки.
Stecke von oben einen blauen Achsstift mit dem Kreuzende zuerst in das Endloch eines zweiten kurzen gebogenen Trägers. Stecke einen schwarzen Stift in Loch 3. Drücke diesen Träger von unten an den Arm, jeder blaue Stift greift in den anderen Träger.
"""]
LINK_TEXT = """
Press one end of a short black link onto the grey ball that points up. Press a black ball pin from below into the other end, its pin points down.
Trykk den ene enden av et kort svart stag på den grå kulen som peker opp. Trykk en svart kulepinne nedenfra inn i den andre enden, med pinnen ned.
Наденьте один конец короткой чёрной тяги на серый шар, который смотрит вверх. В другой конец вставьте снизу чёрный шаровой штифт, штифтом вниз.
Drücke ein Ende einer kurzen schwarzen Stange auf die graue Kugel, die nach oben zeigt. Drücke einen schwarzen Kugelstift von unten in das andere Ende, sein Stift zeigt nach unten.
"""
JAW_TEXT = """
Push two black pins from above into a small L beam, into the corner hole and the hole two further along. Press the end hole of its short arm from below onto the ball pin.
Skyv to svarte pinner ovenfra inn i en liten vinkelbjelke, i hjørnehullet og to hull lenger bort. Trykk endehullet på den korte armen nedenfra på kulepinnen.
Вставьте сверху два чёрных штифта в маленькую угловую балку: в угловое отверстие и через одно от него. Снизу наденьте крайнее отверстие короткого плеча на шаровой штифт.
Stecke zwei schwarze Stifte von oben in einen kleinen Winkelträger, in das Eckloch und zwei Löcher weiter. Drücke das Endloch des kurzen Arms von unten auf den Kugelstift.
"""
BEAM_TEXT = """
Press the long arm of a bent beam onto the two black pins, with holes 3 and 5 from its end. This is the first jaw of the hand. Its bend is in front and turns towards the middle of the hand.
Trykk den lange armen på en bøyd bjelke på de to svarte pinnene, med hull 3 og 5 fra enden. Dette er den første kjeven på hånden. Bøyen er foran og vender mot midten av hånden.
Наденьте длинное плечо изогнутой балки на два чёрных штифта, отверстиями 3 и 5 от конца. Это первая губка захвата. Её изгиб впереди и направлен к середине захвата.
Drücke den langen Arm eines gebogenen Trägers auf die zwei schwarzen Stifte, mit Loch 3 und 5 vom Ende. Das ist die erste Backe der Hand. Ihr Knick liegt vorn und zeigt zur Mitte der Hand.
"""
CAP_TEXT = """
Press a small L beam from above onto the three axles and the blue pin. Push a tan 3L axle with stud from above through the end holes of both short arms and of the first jaw. The jaw turns on this axle.
Trykk en liten vinkelbjelke ovenfra på de tre akslene og den blå pinnen. Skyv en beige 3L-aksel med knott ovenfra gjennom endehullene i begge de korte armene og i den første kjeven. Kjeven dreier på denne akselen.
Сверху наденьте маленькую угловую балку на три оси и синий штифт. Сверху проденьте бежевую ось 3L со штырьком через крайние отверстия обоих коротких плеч и первой губки. На этой оси поворачивается губка.
Drücke einen kleinen Winkelträger von oben auf die drei Achsen und den blauen Stift. Schiebe eine beige 3L-Achse mit Noppe von oben durch die Endlöcher beider kurzen Arme und der ersten Backe. Auf dieser Achse dreht sich die Backe.
"""


def ball_joint():
    """The long link on the grey ball of the rear post, seen from behind and below."""
    second([hand,.35,-.8], (docked, (110*hand,0,0)))
    ARROWS[label()+'a'] = [[(20*hand*14.2,-5.6*20,-40), (20*hand*9.7,-5.7*20,-40)]]


upper_arm(87, UPPER)
step(92, """
Press a split grey block from above onto the black pin. Its two legs reach down on both sides of the beam.
Trykk en delt grå kloss på den svarte pinnen ovenfra. De to beina går ned på hver side av bjelken.
Сверху наденьте на чёрный штифт раздвоенный серый блок. Две его ножки охватывают балку с обеих сторон.
Drücke einen gespaltenen grauen Block von oben auf den schwarzen Stift. Seine zwei Schenkel greifen auf beiden Seiten des Trägers nach unten.
""")
split_block()
step(93, """
Push a grey ball into one end of each of two long red blocks. Hold one block on top of the split block with its ball down, the other under the beam with its ball up. Push a grey 3L axle down through all of them.
Skyv en grå kule inn i den ene enden av to lange røde klosser. Hold den ene klossen oppå den delte klossen med kulen ned, den andre under bjelken med kulen opp. Skyv en grå 3L-aksel ned gjennom alle sammen.
Вставьте по серому шару в один конец двух длинных красных блоков. Держите один блок на раздвоенном блоке шаром вниз, другой под балкой шаром вверх. Сверху проденьте через все детали серую ось 3L.
Stecke je eine graue Kugel in ein Ende von zwei langen roten Blöcken. Halte einen Block mit der Kugel nach unten auf den gespaltenen Block, den anderen mit der Kugel nach oben unter den Träger. Schiebe eine graue 3L-Achse von oben durch alle Teile.
""")
crank_block(-10, -80, -35)
crank_block(-8, 80, 20)
at(crank,y=-160)
axle(3,15,-9,5,'y')
step(94, LINK_TEXT)
short_link()
step(95, """
Push a long blue pin from above into the corner hole of a small 2x4 L beam, short end first. Hold the L beam from below against the end of the bent beam, its short arm towards the black link. Push two grey 3L axles down through the last two holes of both.
Skyv en lang blå pinne ovenfra inn i hjørnehullet på en liten 2x4-vinkelbjelke, den korte enden først. Hold vinkelbjelken nedenfra mot enden av den bøyde bjelken, med den korte armen mot det svarte staget. Skyv to grå 3L-aksler ned gjennom de to siste hullene i begge.
Вставьте сверху длинный синий штифт коротким концом в угловое отверстие маленькой угловой балки 2×4. Приложите угловую балку снизу к концу изогнутой балки, коротким плечом к чёрной тяге. Сверху проденьте две серые оси 3L через два последних отверстия обеих балок.
Stecke einen langen blauen Stift mit dem kurzen Ende zuerst von oben in das Eckloch eines kleinen 2x4-Winkelträgers. Halte den Winkelträger von unten an das Ende des gebogenen Trägers, sein kurzer Arm zeigt zur schwarzen Stange. Schiebe zwei graue 3L-Achsen von oben durch die letzten zwei Löcher von beiden.
""")
lower_wrist()
long_blue(25)
step(96, JAW_TEXT)
small_jaw()
step(97, BEAM_TEXT)
upper_jaw()
step(98, """
Press a second bent beam from above onto the long blue pin, with hole 2 of its long arm. Its bend is in front and points towards the first jaw. Push a grey 3L axle down through its end hole into the L beam.
Trykk en ny bøyd bjelke ovenfra på den lange blå pinnen, med hull 2 på den lange armen. Bøyen er foran og peker mot den første kjeven. Skyv en grå 3L-aksel ned gjennom endehullet og inn i vinkelbjelken.
Сверху наденьте вторую изогнутую балку вторым отверстием длинного плеча на длинный синий штифт. Её изгиб впереди и направлен к первой губке. Вставьте сверху серую ось 3L через крайнее отверстие в угловую балку.
Drücke einen zweiten gebogenen Träger von oben auf den langen blauen Stift, mit Loch 2 seines langen Arms. Sein Knick liegt vorn und zeigt zur ersten Backe. Schiebe eine graue 3L-Achse von oben durch sein Endloch in den Winkelträger.
""")
finger()
step(99, CAP_TEXT)
wrist_cap()
step(100, """
Push a grey 3L axle halfway down through the front hole of the second bent beam. Slide a red tooth onto it from above and one from below, both points to the front.
Skyv en grå 3L-aksel halvveis ned gjennom det fremste hullet på den andre bøyde bjelken. Skyv en rød klo på den ovenfra og én nedenfra, med begge spissene fremover.
Вставьте сверху серую ось 3L до середины в переднее отверстие второй изогнутой балки. Наденьте на неё красный зуб сверху и ещё один снизу, остриями вперёд.
Schiebe eine graue 3L-Achse von oben halb durch das vordere Loch des zweiten gebogenen Trägers. Schiebe einen roten Zahn von oben und einen von unten darauf, beide Spitzen nach vorn.
""")
teeth()
step(100, """
Press one end of a long black link from below onto the grey ball that points down. Its other end stays free and points back towards the shoulder.
Trykk den ene enden av et langt svart stag nedenfra på den grå kulen som peker ned. Den andre enden er ledig og peker bakover mot skulderen.
Снизу наденьте один конец длинной чёрной тяги на серый шар, который смотрит вниз. Другой её конец остаётся свободным и смотрит назад, к плечу.
Drücke ein Ende einer langen schwarzen Stange von unten auf die graue Kugel, die nach unten zeigt. Ihr anderes Ende bleibt frei und zeigt zurück zur Schulter.
""")
long_link()
turns.clear()
stage(101, 101, [1,-.4,.4], """
Hold the arm at the side with port A, hand to the front. Press its two blue pins into the big gear, above and below the gear's axle. Press the free end of the long link from below onto the grey ball of the rear post.
Hold armen på siden med port A, med hånden fremover. Trykk de to blå pinnene inn i det store tannhjulet, over og under akselen i tannhjulet. Trykk den ledige enden av det lange staget nedenfra på den grå kulen på bakstolpen.
Держите руку со стороны порта A, захватом вперёд. Вставьте два синих штифта в большую шестерню над её осью и под ней. Снизу наденьте свободный конец длинной тяги на серый шар задней стойки.
Halte den Arm an die Seite mit Anschluss A, Hand nach vorn. Drücke seine zwei blauen Stifte in das große Zahnrad, über und unter dessen Achse. Drücke das freie Ende der langen Stange von unten auf die graue Kugel der hinteren Stütze.
""")
dock(110)
ball_joint()

hand = -1
upper_arm(102, mirrored(UPPER, """
The second arm is a mirror image of the first, but the order is a little different.
Den andre armen er speilvendt av den første, men rekkefølgen er litt annerledes.
Вторая рука зеркальна первой, но порядок немного другой.
Der zweite Arm ist spiegelbildlich zum ersten, aber die Reihenfolge ist etwas anders.
"""))
step(107, """
Press a split grey block from above onto the black pin. Push a grey ball into one end of a long red block and hold the block under the beam, ball up. Push a grey 3L axle down through the beam into the red block.
Trykk en delt grå kloss på den svarte pinnen ovenfra. Skyv en grå kule inn i den ene enden av en lang rød kloss, og hold klossen under bjelken med kulen opp. Skyv en grå 3L-aksel ned gjennom bjelken og inn i den røde klossen.
Сверху наденьте на чёрный штифт раздвоенный серый блок. Вставьте серый шар в один конец длинного красного блока и держите блок под балкой шаром вверх. Сверху проденьте серую ось 3L через балку в красный блок.
Drücke einen gespaltenen grauen Block von oben auf den schwarzen Stift. Stecke eine graue Kugel in ein Ende eines langen roten Blocks und halte den Block mit der Kugel nach oben unter den Träger. Schiebe eine graue 3L-Achse von oben durch den Träger in den roten Block.
""")
split_block()
crank_block(-8, 80, 20)
at(crank,y=-90)
axle(3,15,-9,5,'y')
step(108, """
Push a grey ball into one end of a second long red block. Press the other end from above onto the axle, the ball points down.
Skyv en grå kule inn i den ene enden av en ny lang rød kloss. Trykk den andre enden ovenfra på akselen, med kulen ned.
Вставьте серый шар в один конец второго длинного красного блока. Другим концом наденьте блок сверху на ось, шар смотрит вниз.
Stecke eine graue Kugel in ein Ende eines zweiten langen roten Blocks. Drücke das andere Ende von oben auf die Achse, die Kugel zeigt nach unten.
""")
crank_block(-10, -80, -35)
step(109, LINK_TEXT)
short_link()
step(110, JAW_TEXT)
small_jaw()
step(111, BEAM_TEXT)
upper_jaw()
step(112, """
Hold a small 2x4 L beam from below against the end of the bent beam, its short arm towards the first jaw. Push two grey 3L axles down through the last two holes of both.
Hold en liten 2x4-vinkelbjelke nedenfra mot enden av den bøyde bjelken, med den korte armen mot den første kjeven. Skyv to grå 3L-aksler ned gjennom de to siste hullene i begge.
Приложите маленькую угловую балку 2×4 снизу к концу изогнутой балки, коротким плечом к первой губке. Сверху проденьте две серые оси 3L через два последних отверстия обеих балок.
Halte einen kleinen 2x4-Winkelträger von unten an das Ende des gebogenen Trägers, sein kurzer Arm zeigt zur ersten Backe. Schiebe zwei graue 3L-Achsen von oben durch die letzten zwei Löcher von beiden.
""")
lower_wrist()
step(113, """
Push a long blue pin from above into the corner hole of the L beam, short end first. Press a second bent beam onto it with hole 2 of its long arm, the bend towards the first jaw. Push a grey 3L axle down through its end hole into the L beam.
Skyv en lang blå pinne ovenfra inn i hjørnehullet på vinkelbjelken, den korte enden først. Trykk en ny bøyd bjelke på den med hull 2 på den lange armen, med bøyen mot den første kjeven. Skyv en grå 3L-aksel ned gjennom endehullet og inn i vinkelbjelken.
Вставьте сверху длинный синий штифт коротким концом в угловое отверстие угловой балки. Наденьте на него вторую изогнутую балку вторым отверстием длинного плеча, изгибом к первой губке. Вставьте сверху серую ось 3L через крайнее отверстие в угловую балку.
Stecke einen langen blauen Stift mit dem kurzen Ende zuerst von oben in das Eckloch des Winkelträgers. Drücke einen zweiten gebogenen Träger mit Loch 2 seines langen Arms darauf, Knick zur ersten Backe. Schiebe eine graue 3L-Achse von oben durch sein Endloch in den Winkelträger.
""")
long_blue(-45)
finger(110)
step(114, """
Push a grey 3L axle halfway down through the front hole of the second bent beam. Slide a red tooth onto it from above and one from below, both points to the front.
Skyv en grå 3L-aksel halvveis ned gjennom det fremste hullet på den andre bøyde bjelken. Skyv en rød klo på den ovenfra og én nedenfra, med begge spissene fremover.
Вставьте сверху серую ось 3L до середины в переднее отверстие второй изогнутой балки. Наденьте на неё красный зуб сверху и ещё один снизу, остриями вперёд.
Schiebe eine graue 3L-Achse von oben halb durch das vordere Loch des zweiten gebogenen Trägers. Schiebe einen roten Zahn von oben und einen von unten darauf, beide Spitzen nach vorn.
""")
teeth()
step(115, CAP_TEXT)
wrist_cap()
step(116, """
Press one end of a long black link from below onto the grey ball that points down. Its other end stays free and points back towards the shoulder.
Trykk den ene enden av et langt svart stag nedenfra på den grå kulen som peker ned. Den andre enden er ledig og peker bakover mot skulderen.
Снизу наденьте один конец длинной чёрной тяги на серый шар, который смотрит вниз. Другой её конец остаётся свободным и смотрит назад, к плечу.
Drücke ein Ende einer langen schwarzen Stange von unten auf die graue Kugel, die nach unten zeigt. Ihr anderes Ende bleibt frei und zeigt zurück zur Schulter.
""")
long_link()
turns.clear()
stage(117, 117, [-1,-.4,.4], """
Hold the second arm at the side with port D, hand to the front. Press its two blue pins into the big gear, above and below the gear's axle. Press the free end of the long link from below onto the grey ball of the rear post.
Hold den andre armen på siden med port D, med hånden fremover. Trykk de to blå pinnene inn i det store tannhjulet, over og under akselen i tannhjulet. Trykk den ledige enden av det lange staget nedenfra på den grå kulen på bakstolpen.
Держите вторую руку со стороны порта D, захватом вперёд. Вставьте два синих штифта в большую шестерню над её осью и под ней. Снизу наденьте свободный конец длинной тяги на серый шар задней стойки.
Halte den zweiten Arm an die Seite mit Anschluss D, Hand nach vorn. Drücke seine zwei blauen Stifte in das große Zahnrad, über und unter dessen Achse. Drücke das freie Ende der langen Stange von unten auf die graue Kugel der hinteren Stütze.
""")
dock(110)
ball_joint()
hand = 1
stage(118, 118, FRONT, """
Your EV3MEG is ready. Turn one big gear slowly by hand: both arms must move and both hands must open and close without jamming. No cable may touch a gear or a wheel. Design and original building instructions by Martyn Boogaarts.
Din EV3MEG er ferdig. Drei det ene store tannhjulet langsomt for hånd: begge armene skal bevege seg, og begge hendene skal åpne og lukke seg uten å sette seg fast. Ingen kabel skal berøre et tannhjul eller et hjul. Konstruksjon og original byggeveiledning av Martyn Boogaarts.
Ваш EV3MEG готов. Медленно поверните рукой одну большую шестерню: обе руки должны двигаться, а оба захвата открываться и закрываться без заеданий. Кабели не должны касаться шестерён и колёс. Конструкция и оригинальная инструкция: Martyn Boogaarts.
Dein EV3MEG ist fertig. Drehe ein großes Zahnrad langsam von Hand: Beide Arme müssen sich bewegen und beide Hände ohne Klemmen öffnen und schließen. Kein Kabel darf ein Zahnrad oder ein Rad berühren. Entwurf und Originalbauanleitung von Martyn Boogaarts.
""")
show(range(1, count()+1))
