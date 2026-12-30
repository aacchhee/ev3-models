"""WACK3M by Martyn Boogaarts. Coordinates in studs, +Z toward the player, +Y down.

One step for each numbered step of the LEGO booklet, two or more for a long one.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import basis, part, radians, cos, sin

SITE = dict(title='WACK3M', designer='Martyn Boogaarts', cables={'25 cm': 3, '35 cm': 2}, ports={
    'A': ['medium motor, centre target', 'mellomstor motor, målet i midten', 'средний мотор, средняя мишень', 'mittlerer Motor, mittleres Ziel'],
    'B': ['large motor, left target seen by the player', 'stor motor, venstre mål sett fra spilleren', 'большой мотор, левая мишень со стороны игрока', 'großer Motor, linkes Ziel vom Spieler aus gesehen'],
    'C': ['large motor, right target next to the EV3', 'stor motor, høyre mål ved siden av EV3', 'большой мотор, правая мишень рядом с EV3', 'großer Motor, rechtes Ziel neben dem EV3'],
    '1': ['touch sensor', 'trykksensor', 'датчик касания', 'Berührungssensor'],
    '4': ['infrared sensor', 'infrarød sensor', 'инфракрасный датчик', 'Infrarotsensor']})
SHA256 = 'f7baab9462c43536a6f5495a2de3931c8111ac29f31a6989b12892c88a8d19b3'
EYE = [-.89, -.63, 1.49]
STEPS = []
FOCUS, DETAILS, POSE, PULL, ARROWS, ZOOM, CABLES = {}, {}, {}, {}, {}, {}, {}  # See bonus.py.
BLACK, BLUE, RED, YELLOW, WHITE, GOLD, TAN, GREY, DARK = 0, 1, 4, 14, 15, 28, 19, 71, 72
BOX, MORE = 'box', 'more'
WAY = 0, 0, 0
SWING = 40  # Degrees. The lever of each bay is swung forward to put the red bush on (pp. 17, 49, 81).
home = 1  # First step of the part of the game in work. Its pictures begin there.
ASIDE = ()  # The steps of the mallet. Pictures of the game leave it out.
unit = None  # First step of the unit on the table.
docked = ()  # The #n of the unit that dock() moved last.
# Side assemblies use a reflected world X and a reflected local symmetry axis
# of each part, so all placements remain right handed.
dx, dz, hand = 0, 0, 1
lean = 0  # Sine of the slope of the mallet, which rests on its tyres and the end of its handle.
pitch = 0  # Degrees that motor axle, crank and white tooth stand forward of square (pp. 4-21).


def stage(first, last, eye, text, table=False):
    """Pages of the booklet, camera side in the coordinates of put() and one line of text per language.

    On the table only the unit in work is drawn, with table=BOX only the parts of this step,
    as in the small yellow box of the booklet. table=MORE goes on with the parts in the box.
    """
    global rows, unit
    rows = []
    STEPS.append((first, last, text.strip().split('\n'), rows, seen(eye)))
    n = len(STEPS)
    unit = table and (unit or n)
    FOCUS[n] = {BOX: n, MORE: FOCUS.get(n-1)}.get(table, unit or home)
    way()


def seen(eye):
    return [v*(hand if i % 3 == 0 else 1) for i, v in enumerate(eye)]


def begin(first=None):
    """The next step begins a new part of the game. begin(1) goes back to the whole game."""
    global home
    home = first or len(STEPS)+1


def count():
    return sum(len(step[3]) for step in STEPS)


def since(step):
    """The #n of all parts from this step on."""
    return range(1+sum(len(s[3]) for s in STEPS[:step-1]), count()+1)


def turned(x, y, z):
    """A direction of the drawing in the world."""
    c = (1-lean*lean)**.5
    return hand*(c*x-lean*y), lean*x+c*y, z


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
    global docked
    if start or FOCUS.get(len(STEPS)-1, 1) > home:
        docked = since(start or FOCUS[len(STEPS)-1])
    if x or y or z:
        move(docked, x, y, z)


def pose(parts, x=0, y=0, z=0, tilt=0, about=(0, 0), pale=False):
    """Draw these #n in another place, tilted about an axis along X. Their arrows are drawn by hand."""
    shift = turned(x, y, z)
    cy, cz = place(0, *about)[1:]
    s, c = sin(radians(tilt)), cos(radians(tilt))

    def there(pos, m):
        v, w = pos[1]-cy, pos[2]-cz
        pos = pos[0], cy+c*v-s*w, cz+s*v+c*w
        return ([a+b for a, b in zip(pos, shift)],
                (*m[:3], *(c*a-s*b for a, b in zip(m[3:6], m[6:])), *(s*a+c*b for a, b in zip(m[3:6], m[6:]))))

    if not pale:
        move(parts)
    POSE.setdefault(label(), []).append((set(parts), there))


def arrow(*points):
    """An arrow through these places, in studs like put()."""
    ARROWS.setdefault(label(), []).append([place(*p) for p in points])


def behind(eye, pale=None, zoom=0):
    """Draw the step a second time from another side. pale lists the #n of earlier parts to show."""
    n = len(STEPS)
    if pale is None:
        sizes = [len(step[3]) for step in STEPS]
        pale = [1+sum(sizes[:s-1])+i for s in range(FOCUS[n], n) if s not in ASIDE for i in range(sizes[s-1])]
    DETAILS[n] = [(seen(eye), [i-1 for i in pale], count()-len(rows), count())]
    for table in (PULL, ARROWS, POSE):
        table[label()+'a'] = table.setdefault(label(), [])
    if zoom:
        ZOOM[label()+'a'] = zoom


def near(distance=150):
    """Frame the new parts with this much of the game around them."""
    ZOOM[label()] = distance


def place(x, y, z):
    if lean:
        c = (1-lean*lean)**.5
        x, y = 13 + c*(x-13) - lean*(y-4), 4.96 + lean*(x-13) + c*(y-4)
    return 20*(dx+hand*x), 20*y, 20*(dz+z)


def put(pid, col, x, y, z, axes='xyz', mirror=1):
    m = list(basis(axes) if isinstance(axes, str) else axes)
    if hand < 0:
        for i in range(3):
            m[i] *= -1
            m[i*3+mirror] *= -1
    if pitch:
        sn, cs = sin(radians(pitch)), cos(radians(pitch))
        y, z = cs*y - sn*z, sn*y + cs*z
        for i in range(3):
            m[i+3], m[i+6] = cs*m[i+3] - sn*m[i+6], sn*m[i+3] + cs*m[i+6]
    if lean:
        c = (1-lean*lean)**.5
        for i in range(3):
            m[i], m[i+3] = c*m[i]-lean*m[i+3], lean*m[i]+c*m[i+3]
    part(rows, pid, col, *place(x, y, z), m)
    if any(WAY):
        PULL.setdefault(label(), []).append(([count()], WAY))


def beam(n, x, y, z, length='z', holes='x', color=BLACK):
    ref = {2: 60483, 3: 32523, 5: 32316, 7: 32524, 9: 40490, 11: 32525, 13: 41239, 15: 32278}
    other = ({'x', 'y', 'z'} - {length.lower(), holes.lower()}).pop()
    if other + holes.lower() + length.lower() not in ('xyz', 'yzx', 'zxy'):
        other = other.upper()
    if length.isupper() != holes.isupper():
        other = other.swapcase()
    put(ref[n], color, x, y, z, other + holes + length)


# For 43093 the first letter gives the axle direction. The round pin faces the opposite way.
def pin(x, y, z, axis='x', pid=2780, col=None):
    code = dict(x='xyz', X='XYz', y='yzx', Y='YZx', z='zxy', Z='ZXy')
    put(pid, col if col is not None else {2780: BLACK, 6558: BLUE, 43093: BLUE, 32054: RED, 3673: GREY,
        '32556a': TAN, 6628: BLACK, 6587: GOLD}[pid], x, y, z, code[axis])


def axle(n, x, y, z, axis='x'):
    ref = {2: 32062, 3: 4519, 4: 3705, 5: 32073, 6: 3706, 7: 44294, 8: 3707, 9: 60485,
           12: 3708, '8s': 55013, '4s': 87083, '4c': 99008}
    color = {2: RED, 4: BLACK, 6: BLACK, 8: BLACK, 12: BLACK, '8s': DARK, '4s': DARK, '4c': TAN}
    pin(x, y, z, axis, ref[n], color.get(n, GREY))


def bush(x, y, z, axis='x', half=False):
    put('32123a' if half else 3713, YELLOW if half else RED, x, y, z,
        {'x': 'yzx', 'y': 'zxy', 'z': 'xyz'}[axis], 0)


def target(x, z=5):
    """Pages 16, 48 and 80. The axle comes from above, the wheels are stacked below it."""
    axle('8s', x, -1.6, z, 'Y')
    pose([count()], y=-370)
    put('4185b', GREY, x, -5.25, z, 'zxy', 0)
    put(2815, BLACK, x, -5.25, z, 'zxy', 0)
    pose([count()-1, count()], y=-150)
    put(32498, BLACK, x, -4.5, z, 'zxy', 0)
    pose([count()], y=-80)
    bush(x, -3.75, z, 'y', True)
    for start, end in ((-13.2, -16), (-9, -12.5), (-4.1, -8)):
        arrow((x, start, z), (x, end, z))


# Captions that two or more steps share.
HOLDER = """
On the table, put a black pin into one end hole of a 3L beam. Turn the beam around and put two black pins into its other two holes.
Sett på bordet en svart pinne i det ene endehullet i en 3L-bjelke. Snu bjelken, og sett to svarte pinner i de to andre hullene.
На столе вставьте чёрный штифт в крайнее отверстие балки 3L. Поверните балку другой стороной и вставьте два чёрных штифта в два других отверстия.
Stecke auf dem Tisch einen schwarzen Stift in ein Endloch eines 3L-Trägers. Drehe den Träger um und stecke zwei schwarze Stifte in die zwei anderen Löcher.
"""
HOLDER_BLOCK = """
Press the middle hole of a red 3L cross block onto the single pin, with its cross hole at the top. Push a blue axle pin, cross end first, into the cross hole. Push a long blue pin, short end first, into the bottom hole.
Trykk det midterste hullet i en rød 3L-kryssblokk på den ene pinnen, med krysshullet øverst. Skyv en blå akselpinne, kryssenden først, inn i krysshullet. Skyv en lang blå pinne, den korte enden først, inn i det nederste hullet.
Наденьте красный переходник 3L средним отверстием на одиночный штифт, крестовым отверстием вверх. Вставьте в крестовое отверстие синий осевой штифт крестовым концом. Вставьте в нижнее отверстие длинный синий штифт коротким концом.
Drücke das mittlere Loch eines roten 3L-Kreuzblocks auf den einzelnen Stift, das Kreuzloch oben. Schiebe einen blauen Achsstift, Kreuzende zuerst, in das Kreuzloch. Schiebe einen langen blauen Stift, kurzes Ende zuerst, in das unterste Loch.
"""
LEVER = """
Hang the lever, a long bent beam, on the long blue pin. Use the hole next to the cross hole of its long arm. Press a second red block, with a blue axle pin in its top, onto the pin end.
Heng vippearmen, en lang bøyd bjelke, på den lange blå pinnen. Bruk hullet ved siden av krysshullet i den lange armen. Trykk en ny rød blokk, med en blå akselpinne i toppen, på pinneenden.
Повесьте рычаг, длинную изогнутую балку, на длинный синий штифт. Используйте отверстие рядом с крестовым отверстием длинного плеча. Наденьте на конец штифта второй красный переходник с синим осевым штифтом наверху.
Hänge den Hebel, einen langen gebogenen Träger, an den langen blauen Stift. Nimm das Loch neben dem Kreuzloch des langen Arms. Drücke einen zweiten roten Block mit einem blauen Achsstift oben auf das Stiftende.
"""
TARGET = """
Build the target on the table. Slide the wheel with its tyre onto an 8L axle with stop, then the gear with 36 teeth. Push both against the stop and lock them with a yellow half bush.
Bygg målet på bordet. Skyv hjulet med dekk inn på en 8L-aksel med stopp, og deretter tannhjulet med 36 tenner. Skyv begge mot stoppen, og lås dem med en gul halvbøssing.
Соберите мишень на столе. Наденьте на ось 8L с упором колесо с шиной, затем шестерню на 36 зубьев. Прижмите обе детали к упору и закрепите жёлтой полувтулкой.
Baue das Ziel auf dem Tisch. Schiebe das Rad mit Reifen auf eine 8L-Achse mit Anschlag, danach das Zahnrad mit 36 Zähnen. Schiebe beide gegen den Anschlag und sichere sie mit einer gelben Halbbuchse.
"""
BUSH = """
Swing the lever forward, away from the axle. Push a red bush onto the axle from below, level with the axle end. Swing the lever back, so that its short arm lies under the axle.
Sving vippearmen fremover, bort fra akselen. Skyv en rød bøssing på akselen nedenfra, helt jevnt med akselenden. Sving vippearmen tilbake, så den korte armen ligger under akselen.
Отведите рычаг вперёд, от оси. Наденьте на ось снизу красную втулку, вровень с концом оси. Верните рычаг назад, чтобы его короткое плечо оказалось под осью.
Schwenke den Hebel nach vorn, weg von der Achse. Schiebe von unten eine rote Buchse auf die Achse, bündig mit dem Achsende. Schwenke den Hebel zurück, sodass sein kurzer Arm unter der Achse liegt.
"""
GUARD = """
On the table, push a long red pin, slotted end first, into the end hole of a 9L beam. Push a 6L axle through the cross hole of a red cross block and the middle hole of the beam.
Skyv på bordet en lang rød pinne, den splittede enden først, inn i endehullet i en 9L-bjelke. Skyv en 6L-aksel gjennom krysshullet i en rød kryssblokk og det midterste hullet i bjelken.
На столе вставьте длинный красный штифт разрезным концом в крайнее отверстие балки 9L. Проденьте ось 6L через крестовое отверстие красного переходника и среднее отверстие балки.
Schiebe auf dem Tisch einen langen roten Stift, geschlitztes Ende zuerst, in das Endloch eines 9L-Trägers. Schiebe eine 6L-Achse durch das Kreuzloch eines roten Kreuzblocks und das mittlere Loch des Trägers.
"""
GUARD_BLOCKS = """
Work on the side of the red block. Press two grey blocks with four pins into holes 2 and 4 and holes 6 and 8 of the 9L beam. Press a second 9L beam onto the grey blocks and the axle.
Arbeid på siden med den røde blokken. Trykk to grå blokker med fire pinner i hull 2 og 4 og hull 6 og 8 i 9L-bjelken. Trykk en ny 9L-bjelke på de grå blokkene og akselen.
Работайте со стороны красного переходника. Вставьте два серых блока с четырьмя штифтами в отверстия 2 и 4 и отверстия 6 и 8 балки 9L. Наденьте вторую балку 9L на серые блоки и ось.
Arbeite auf der Seite des roten Blocks. Drücke zwei graue Blöcke mit vier Stiften in die Löcher 2 und 4 und die Löcher 6 und 8 des 9L-Trägers. Drücke einen zweiten 9L-Träger auf die grauen Blöcke und die Achse.
"""
LOCK_AXLE = """
From behind, push a tan 3L axle with stud through the two red cross blocks and the end hole of the 15L beam between them. The stud stays at the back.
Skyv en beige 3L-aksel med knott bakfra gjennom de to røde kryssblokkene og endehullet i 15L-bjelken mellom dem. Knotten blir bak.
Вставьте сзади бежевую ось 3L с шипом через два красных переходника и крайнее отверстие балки 15L между ними. Шип остаётся сзади.
Schiebe von hinten eine beige 3L-Achse mit Noppe durch die zwei roten Kreuzblöcke und das Endloch des 15L-Trägers dazwischen. Die Noppe bleibt hinten.
"""
LOCK_PIN = """
Turn the model over. Push a long blue pin, long end first, through the grey pin into hole 3 of the 13L beam, counted from the front.
Snu modellen opp ned. Skyv en lang blå pinne, den lange enden først, gjennom hullet i den grå pinnen og inn i hull 3 i 13L-bjelken, talt forfra.
Переверните модель. Вставьте длинный синий штифт длинным концом через отверстие серого штифта в соседнюю балку 13L, в отверстие 3 спереди.
Drehe das Modell um, die Unterseite nach oben. Schiebe einen langen blauen Stift, langes Ende zuerst, durch das Loch des grauen Stifts in den 13L-Träger daneben, in Loch 3 von vorn.
"""
FORK = """
Set a red fork block over the top of a red 3L cross block. Lock both with a red 2L axle through the cross holes. Press the red block onto the two black pins above each other.
Sett en rød gaffelblokk over toppen av en rød 3L-kryssblokk. Lås begge med en rød 2L-aksel gjennom krysshullene. Trykk den røde blokken på de to svarte pinnene over hverandre.
Наденьте красную вилку на верх красного переходника 3L. Закрепите обе детали красной осью 2L через крестовые отверстия. Наденьте красный блок на два чёрных штифта, расположенных друг над другом.
Setze einen roten Gabelblock über das obere Ende eines roten 3L-Kreuzblocks. Sichere beide mit einer roten 2L-Achse durch die Kreuzlöcher. Drücke den roten Block auf die zwei schwarzen Stifte übereinander.
"""
BRACKET_BEAM = """
Press a 7L beam onto the long blue pin and the black pin next to it, with its last two holes. Put a black pin into its next hole from the front. Put two black pins into the red fork block from behind.
Trykk en 7L-bjelke på den lange blå pinnen og den svarte pinnen ved siden av, med de to siste hullene. Sett en svart pinne i det neste hullet forfra. Sett to svarte pinner i den røde gaffelblokken bakfra.
Наденьте балку 7L двумя последними отверстиями на длинный синий штифт и чёрный штифт рядом с ним. Вставьте спереди чёрный штифт в следующее её отверстие. Вставьте сзади два чёрных штифта в красную вилку.
Drücke einen 7L-Träger mit seinen letzten zwei Löchern auf den langen blauen Stift und den schwarzen Stift daneben. Stecke von vorn einen schwarzen Stift in das nächste Loch. Stecke von hinten zwei schwarze Stifte in den roten Gabelblock.
"""
PANEL_PAIR = """
On the table, join a left and a right long white panel with two black pins. The pins go into the two outer holes of the row of three.
Fest på bordet et venstre og et høyre langt hvitt panel sammen med to svarte pinner. Pinnene går i de to ytterste hullene i raden på tre.
На столе соедините левую и правую длинные белые панели двумя чёрными штифтами. Штифты вставляются в два крайних отверстия ряда из трёх.
Verbinde auf dem Tisch eine linke und eine rechte lange weiße Verkleidung mit zwei schwarzen Stiften. Die Stifte kommen in die zwei äußeren Löcher der Dreierreihe.
"""
PANELS_ON = """
Push the panels from behind onto the two black pins of the red fork block. The narrow end points to the target.
Skyv panelene bakfra på de to svarte pinnene i den røde gaffelblokken. Den smale enden peker mot målet.
Наденьте панели сзади на два чёрных штифта красной вилки. Узкий конец смотрит на мишень.
Schiebe die Verkleidungen von hinten auf die zwei schwarzen Stifte des roten Gabelblocks. Das schmale Ende zeigt zum Ziel.
"""




def bay(sign):
    """One of the two outer bays, pp. 2-22 and 66-85. x grows toward the centre."""
    global hand, dx, dz, pitch
    # On pages 61-63 the front axle meets the 9L centre axle in the red sleeve,
    # and the grey eye lies against the 13L centre rail.
    hand, dx, dz = sign, -9*sign, 1

    def step(first, last, eye, text, table=False):
        """<a|b> gives a for the first bay and b for its mirror image."""
        off = 0 if sign < 0 else 64
        for part_ in text.split('<')[1:]:
            both, _ = part_.split('>')
            text = text.replace(f'<{both}>', both.split('|')[sign > 0], 1)
        stage(first+off, last+off, eye, text, table)

    front, rear = [1, -.6, 1], [-1, -.6, -1]
    high = [1, -1, .6]
    outside, inside = [-1, -.6, 1], [1, -.6, -1]

    step(2, 3, front, """
<Start with the first bay.|Build the second bay on the table, mirroring the first.> Push an 8L axle with stop through the bottom hole of a 3L beam. Put a long blue pin, short end first, into the middle hole and a black pin into the top hole.
<Begynn med det første feltet.|Bygg det andre feltet på bordet, som et speilbilde av det første.> Skyv en 8L-aksel med stopp gjennom det nederste hullet i en 3L-bjelke. Sett en lang blå pinne, den korte enden først, i det midterste hullet og en svart pinne i det øverste.
<Начните с первой секции.|Соберите на столе вторую секцию, зеркальную первой.> Проденьте ось 8L с упором через нижнее отверстие балки 3L. Вставьте длинный синий штифт коротким концом в среднее отверстие и чёрный штифт в верхнее.
<Beginne mit dem ersten Feld.|Baue auf dem Tisch das zweite Feld, spiegelbildlich zum ersten.> Schiebe eine 8L-Achse mit Anschlag durch das untere Loch eines 3L-Trägers. Stecke einen langen blauen Stift, kurzes Ende zuerst, in das mittlere Loch und einen schwarzen Stift in das obere.
""")
    pitch = 5
    axle('8s', -.5, 0, 0, 'X')
    pitch = 0
    way(210)
    beam(3, -4, -1, 0, 'y')
    way(290)
    pin(-3.5, -2, 0)
    pin(-3, -1, 0, 'x', 6558)

    step(4, 4, front, """
Press a second 3L beam onto the two pins, one hole higher than the first beam. Slide a short bent beam onto the axle by its end hole. The bent beam hangs down.
Trykk en ny 3L-bjelke på de to pinnene, ett hull høyere enn den første bjelken. Skyv en kort bøyd bjelke inn på akselen med endehullet. Den bøyde bjelken henger ned.
Наденьте вторую балку 3L на два штифта, на одно отверстие выше первой балки. Наденьте короткую изогнутую балку крайним отверстием на ось. Изогнутая балка свисает вниз.
Drücke einen zweiten 3L-Träger auf die zwei Stifte, ein Loch höher als den ersten Träger. Schiebe einen kurzen gebogenen Träger mit dem Endloch auf die Achse. Der gebogene Träger hängt nach unten.
""")
    way(110)
    beam(3, -3, -2, 0, 'y')
    way(170)
    pitch = 5
    put(32348, BLACK, -3, 0, 0, 'zxy')
    pitch = 0

    step(5, 5, front, """
Slide a 9L beam on. Counted from the top, the axle goes through hole 4 and the long blue pin into hole 3. Put black pins into holes 2 and 7.
Skyv på en 9L-bjelke. Talt ovenfra går akselen gjennom hull 4 og den lange blå pinnen i hull 3. Sett svarte pinner i hull 2 og 7.
Наденьте балку 9L. Считая сверху, ось проходит через отверстие 4, а длинный синий штифт входит в отверстие 3. Вставьте чёрные штифты в отверстия 2 и 7.
Schiebe einen 9L-Träger auf. Von oben gezählt geht die Achse durch Loch 4 und der lange blaue Stift in Loch 3. Stecke schwarze Stifte in die Löcher 2 und 7.
""")
    way(150)
    beam(9, -2, 1, 0, 'y')
    way(210)
    for y in (-2, 3):
        pin(-1.5, y, 0)

    step(6, 6, [.54, -.7, 1], """
Press a 2L beam onto the top black pin, its cross hole up. Push a blue axle pin, cross end first, into the hollow end of a long red pin. Push the red pin into the bottom hole of the 9L beam, from the back.
Trykk en 2L-bjelke på den øverste svarte pinnen, med krysshullet opp. Skyv en blå akselpinne, kryssenden først, inn i den hule enden av en lang rød pinne. Skyv den røde pinnen inn i det nederste hullet i 9L-bjelken, fra baksiden.
Наденьте балку 2L на верхний чёрный штифт, крестовым отверстием вверх. Вставьте синий осевой штифт крестовым концом в полый конец длинного красного штифта. Вставьте красный штифт в нижнее отверстие балки 9L с обратной стороны.
Drücke einen 2L-Träger auf den oberen schwarzen Stift, das Kreuzloch nach oben. Schiebe einen blauen Achsstift, Kreuzende zuerst, in das hohle Ende eines langen roten Stifts. Stecke den roten Stift von der Rückseite in das unterste Loch des 9L-Trägers.
""")
    way(90)
    beam(2, -1, -3, 0, 'y')
    way(-80)
    pin(-2, 5, 0, 'x', 32054)
    way(-140)
    pin(-3.5, 5, 0, 'x', 43093)

    step(7, 7, front, """
Press an L beam onto the black pin and the red pin, with its corner on the black pin. Put long blue pins, short end first, into holes 3 and 5 of the long arm. Count the corner as hole 1.
Trykk en L-bjelke på den svarte og den røde pinnen, med hjørnet på den svarte. Sett lange blå pinner, den korte enden først, i hull 3 og 5 i den lange armen. Tell hjørnet som hull 1.
Наденьте Г-образную балку на чёрный и красный штифты, углом на чёрный. Вставьте длинные синие штифты коротким концом в отверстия 3 и 5 длинного плеча. Угол считайте отверстием 1.
Drücke einen L-Träger auf den schwarzen und den roten Stift, die Ecke auf den schwarzen. Stecke lange blaue Stifte, kurzes Ende zuerst, in die Löcher 3 und 5 des langen Arms. Zähle die Ecke als Loch 1.
""")
    way(80)
    put(32526, BLACK, -1, 3, -4, 'yXz')
    way(150)
    for z in (-2, -4):
        pin(0, 3, z, 'x', 6558)

    step(8, 8, high, """
Slide the large motor onto the axle and the two long blue pins. Press a small L beam onto the pin ends on the other side. Its corner sits on the pin nearest the axle, its short arm points down.
Skyv den store motoren inn på akselen og de to lange blå pinnene. Trykk en liten L-bjelke på pinneendene på den andre siden. Hjørnet sitter på pinnen nærmest akselen, den korte armen peker ned.
Наденьте большой мотор на ось и два длинных синих штифта. С другой стороны наденьте на концы штифтов маленькую Г-образную балку. Её угол сидит на ближнем к оси штифте, короткое плечо смотрит вниз.
Schiebe den großen Motor auf die Achse und die zwei langen blauen Stifte. Drücke auf der anderen Seite einen kleinen L-Träger auf die Stiftenden. Die Ecke sitzt auf dem Stift nahe der Achse, der kurze Arm zeigt nach unten.
""")
    way(190)
    put(95658, WHITE, 0, 0, 0, 'XYz', 0)
    way(280)
    put(32140, BLACK, 1, 3, -5, 'yXz')

    step(9, 9, front, """
Put two black pins into the short bent beam, into the two holes after the bend. Press a 3L beam onto them. Its last hole covers the cross hole at the tip of the bent beam.
Sett to svarte pinner i den korte bøyde bjelken, i de to hullene etter bøyen. Trykk en 3L-bjelke på dem. Det siste hullet dekker krysshullet ytterst på den bøyde bjelken.
Вставьте два чёрных штифта в короткую изогнутую балку, в два отверстия после изгиба. Наденьте на них балку 3L. Её последнее отверстие закрывает крестовое отверстие на конце изогнутой балки.
Stecke zwei schwarze Stifte in den kurzen gebogenen Träger, in die zwei Löcher nach dem Knick. Drücke einen 3L-Träger darauf. Sein letztes Loch deckt das Kreuzloch an der Spitze des gebogenen Trägers ab.
""")
    # The 3L reinforcement follows the sloping arm on pages 9 and 73.
    pitch = 5
    way(140)
    put(32523, BLACK, -2, 4.2, 1.6, (0,1,0,-.8,0,.6,.6,0,.8))
    way(60)
    pin(-2.5, 3.6, .8)
    pin(-2.5, 4.2, 1.6)
    pitch = 0

    step(10, 10, high, """
Set the large grey frame over the beams. Push a 7L axle through the frame, the 2L beam and the 9L beam. Put a black pin into the second hole from the front.
Sett den store grå rammen over bjelkene. Skyv en 7L-aksel gjennom rammen, 2L-bjelken og 9L-bjelken. Sett en svart pinne i det andre hullet forfra.
Наденьте большую серую раму на балки. Проденьте ось 7L через раму, балку 2L и балку 9L. Вставьте чёрный штифт во второе отверстие спереди.
Setze den großen grauen Rahmen über die Träger. Schiebe eine 7L-Achse durch den Rahmen, den 2L-Träger und den 9L-Träger. Stecke einen schwarzen Stift in das zweite Loch von vorn.
""")
    put(64178, GREY, -2, -3, 4, 'xyz', 0)
    way(80)
    pin(.5, -3, 8)
    way(160)
    axle(7, 1, -3, 0)
    step(10, 10, high, """
From the other side, push a long blue pin, long end first, through the grey frame into the 3L beam.
Skyv en lang blå pinne, den lange enden først, fra den andre siden gjennom den grå rammen og inn i 3L-bjelken.
С другой стороны вставьте длинный синий штифт длинным концом через серую раму в балку 3L.
Schiebe von der anderen Seite einen langen blauen Stift, langes Ende zuerst, durch den grauen Rahmen in den 3L-Träger.
""")
    # The long end goes in first, through the frame and the 3L beam (p. 10).
    way(-90)
    pin(-4, -3, 0, 'x', 6558)

    step(11, 11, front, """
Press a 9L beam onto the side of the frame. Its two end holes go onto the axle and the black pin.
Trykk en 9L-bjelke på siden av rammen. De to endehullene går på akselen og den svarte pinnen.
Наденьте балку 9L сбоку на раму. Два её крайних отверстия надеваются на ось и чёрный штифт.
Drücke einen 9L-Träger seitlich an den Rahmen. Seine zwei Endlöcher kommen auf die Achse und den schwarzen Stift.
""")
    way(110)
    beam(9, 1, -3, 4)

    step(12, 12, front, """
Put a blue axle pin, round end first, into hole 3 of the 9L beam, counted from the axle. Press a double bent beam onto the axle and this pin. Push a long red pin through its second lowest hole into the small L beam.
Sett en blå akselpinne, den runde enden først, i hull 3 i 9L-bjelken, talt fra akselen. Trykk en dobbeltbøyd bjelke på akselen og denne pinnen. Skyv en lang rød pinne gjennom det andre hullet nedenfra og inn i den lille L-bjelken.
Вставьте синий осевой штифт круглым концом в отверстие 3 балки 9L, считая от оси. Наденьте дважды изогнутую балку на ось и этот штифт. Вставьте длинный красный штифт через её второе снизу отверстие в маленькую Г-образную балку.
Stecke einen blauen Achsstift, rundes Ende zuerst, in Loch 3 des 9L-Trägers, von der Achse gezählt. Drücke einen doppelt gebogenen Träger auf die Achse und diesen Stift. Schiebe einen langen roten Stift durch sein zweites Loch von unten in den kleinen L-Träger.
""")
    way(130)
    put(32009, BLACK, 2, -3, -2, 'zXY')
    way(65)
    pin(1.5, -3, 2, 'x', 43093)
    way(200)
    pin(2, 4, -2, 'X', 32054)

    step(13, 13, front, """
Push the white tooth onto the end of the motor axle. Its tip points back, toward the grey end of the motor.
Skyv den hvite tannen på enden av motorakselen. Spissen peker bakover, mot den grå enden av motoren.
Наденьте белый зуб на конец оси мотора. Его остриё смотрит назад, к серому концу мотора.
Schiebe den weißen Zahn auf das Ende der Motorachse. Die Spitze zeigt nach hinten, zum grauen Ende des Motors.
""")
    pitch = 5
    way(90)
    put(41669, WHITE, 3, 0, 0, 'yXz' if sign < 0 else 'Yxz')
    pitch = 0

    # Pages 14 and 78, insets. The lower bores carry the pivot across X. Only the upper
    # axle sockets face the frame along Z. The second bay has a long blue pin at the bottom.
    def side_beam(shift):
        way(shift)
        beam(3, -4, -1, 8, 'y')
        way(shift-70)
        pin(-4.5, -1, 8)
        if sign > 0:
            pin(-5, 0, 8, 'X', 6558)
        else:
            pin(-4.5, 0, 8)
        way(shift+50)
        pin(-3.5, -2, 8)

    def red_block(x, shift):
        way(shift)
        # Reflect the transverse bore. Both towers keep the axle hole up.
        put(42003, RED, x, -2, 8, 'Zyx', 2)
        way(shift, z=-60)
        pin(x, -3, 7.5, 'z', 43093)

    def lever(shift):
        way(shift)
        # 3:4:5 slope. The short arm finishes horizontally below the disc.
        put(32271, BLACK, -2, -1.8, 8.6, (0,-1,0,-.6,0,.8,-.8,0,-.6))
        return [count()]

    if sign < 0:
        step(14, 14, [.3, -.5, -1], HOLDER, True)
        side_beam(0)
        step(14, 14, inside, HOLDER_BLOCK, MORE)
        red_block(-3, 100)
        way(190)
        pin(-2, -1, 8, 'x', 6558)
        step(14, 14, [1, -.6, -.5], LEVER, MORE)
        arm = lever(80)
        red_block(-1, 150)
    else:
        step(14, 14, inside, """
On the table, put a blue axle pin into the top of a red 3L cross block. Put a long blue pin, short end first, into its bottom. Hang the lever, a long bent beam, on it, by the hole next to its cross hole.
Sett på bordet en blå akselpinne i toppen av en rød 3L-kryssblokk. Sett en lang blå pinne, den korte enden først, i bunnen. Heng vippearmen, en lang bøyd bjelke, på den, i hullet ved siden av krysshullet.
На столе вставьте синий осевой штифт в верх красного переходника 3L. Вставьте длинный синий штифт коротким концом в низ. Повесьте на него рычаг, длинную изогнутую балку, отверстием рядом с крестовым.
Stecke auf dem Tisch einen blauen Achsstift oben in einen roten 3L-Kreuzblock. Stecke einen langen blauen Stift, kurzes Ende zuerst, unten hinein. Hänge den Hebel, einen langen gebogenen Träger, mit dem Loch neben dem Kreuzloch daran.
""", True)
        red_block(-3, 0)
        way(70)
        pin(-2, -1, 8, 'x', 6558)
        arm = lever(150)
        step(14, 14, [.33, -1, -1], """
Press a second red block onto the end of the long blue pin, with its cross hole at the top. Push a blue axle pin, cross end first, into the cross hole.
Trykk en ny rød blokk på enden av den lange blå pinnen, med krysshullet øverst. Skyv en blå akselpinne, kryssenden først, inn i krysshullet.
Наденьте на конец длинного синего штифта второй красный переходник, крестовым отверстием вверх. Вставьте в крестовое отверстие синий осевой штифт крестовым концом.
Drücke einen zweiten roten Block auf das Ende des langen blauen Stifts, das Kreuzloch oben. Schiebe einen blauen Achsstift, Kreuzende zuerst, in das Kreuzloch.
""", MORE)
        red_block(-1, 80)
        step(14, 14, [.33, -1, -1], """
Pin a 3L beam to the middle hole of the first red block with a black pin. Put a second black pin into the middle hole of the beam. Put a long blue pin, short end first, into the hole below.
Fest en 3L-bjelke i det midterste hullet i den første røde blokken med en svart pinne. Sett en ny svart pinne i det midterste hullet i bjelken. Sett en lang blå pinne, den korte enden først, i hullet under.
Закрепите балку 3L чёрным штифтом в среднем отверстии первого красного переходника. Вставьте второй чёрный штифт в среднее отверстие балки. В отверстие под ним вставьте длинный синий штифт коротким концом.
Befestige einen 3L-Träger mit einem schwarzen Stift am mittleren Loch des ersten roten Blocks. Stecke einen zweiten schwarzen Stift in das mittlere Loch des Trägers. Stecke in das Loch darunter einen langen blauen Stift, kurzes Ende zuerst.
""", MORE)
        side_beam(-120)
    step(14, 14, [1, -1.1, 1], """
Push the two blue axle pins of the lever unit into the front of the large grey frame. They go into the two outer holes of its front crossbar. The short arm of the lever points back, and the lever swings freely.
Skyv de to blå akselpinnene på vippearmenheten inn i fronten av den store grå rammen. De går i de to ytterste hullene i den fremre tverrbjelken. Den korte armen peker bakover, og vippearmen svinger fritt.
Вставьте два синих осевых штифта узла с рычагом в переднюю сторону большой серой рамы. Они входят в два крайних отверстия передней перекладины. Короткое плечо рычага смотрит назад, рычаг свободно качается.
Stecke die zwei blauen Achsstifte der Hebeleinheit vorn in den großen grauen Rahmen. Sie kommen in die zwei äußeren Löcher der vorderen Querstrebe. Der kurze Arm des Hebels zeigt nach hinten, und der Hebel schwingt frei.
""")
    dock(z=100)

    step(15, 15, [.6, -.6, -1], """
On the table, push a blue axle pin, cross end first, into the top of a red 3L block with two cross holes. Push a 6L axle through the bottom cross hole. It sticks out one beam width behind the block.
Skyv på bordet en blå akselpinne, kryssenden først, inn i toppen av en rød 3L-blokk med to krysshull. Skyv en 6L-aksel gjennom det nederste krysshullet. Den stikker ut én bjelkebredde bak blokken.
На столе вставьте синий осевой штифт крестовым концом в верх красного блока 3L с двумя крестовыми отверстиями. Проденьте ось 6L через нижнее крестовое отверстие. За блоком она выступает на ширину одной балки.
Stecke auf dem Tisch einen blauen Achsstift, Kreuzende zuerst, oben in einen roten 3L-Block mit zwei Kreuzlöchern. Schiebe eine 6L-Achse durch das untere Kreuzloch. Hinter dem Block steht sie eine Trägerbreite vor.
""", True)
    put(32184, RED, 3, 4, 8, 'xyz')
    way(-60)
    pin(2.5, 3, 8, 'x', 43093)
    way(-120)
    axle(6, 1.5, 5, 8)
    step(15, 15, inside, """
Press a double bent beam onto the 6L axle and the blue pin, with its foot on the axle. Push a tan 4L axle into the cross hole at its tip. Push a long blue pin, long end first, through the hole beside the bend.
Trykk en dobbeltbøyd bjelke på 6L-akselen og den blå pinnen, med foten på akselen. Skyv en beige 4L-aksel inn i krysshullet ytterst. Skyv en lang blå pinne, den lange enden først, gjennom hullet ved bøyen.
Наденьте дважды изогнутую балку на ось 6L и синий штифт, нижним концом на ось. Вставьте бежевую ось 4L в крестовое отверстие на верхнем конце. Проденьте длинный синий штифт длинным концом через отверстие у изгиба.
Drücke einen doppelt gebogenen Träger auf die 6L-Achse und den blauen Stift, den Fuß auf die Achse. Schiebe eine beige 4L-Achse in das Kreuzloch an der Spitze. Schiebe einen langen blauen Stift, langes Ende zuerst, durch das Loch am Knick.
""", MORE)
    dock(110)
    put(32009, BLACK, 2, -3, 8, 'ZxY')
    way(80)
    pin(2, -3, 6, 'X', 6558)
    way(-90)
    axle('4c', .5, -3, 4)
    step(15, 15, front, """
Hold a red straight connector inside the grey frame, its round hole upright. Push the unit on. The tan axle goes through the middle hole of the 9L beam into the connector, the long blue pin into hole 3 from the front.
Hold en rett rød kobling inne i den grå rammen, med det runde hullet loddrett. Skyv enheten på. Den beige akselen går gjennom det midterste hullet i 9L-bjelken og inn i koblingen, den lange blå pinnen i hull 3 forfra.
Держите прямой красный соединитель внутри серой рамы, круглым отверстием вертикально. Наденьте узел. Бежевая ось проходит через среднее отверстие балки 9L в соединитель, длинный синий штифт входит в отверстие 3 спереди.
Halte einen geraden roten Verbinder in den grauen Rahmen, das runde Loch senkrecht. Schiebe die Einheit an. Die beige Achse geht durch das mittlere Loch des 9L-Trägers in den Verbinder, der lange blaue Stift in Loch 3 von vorn.
""")
    dock(130)
    put(32034, RED, -2, -3, 4, 'yzx', 1)

    step(16, 16, [.5, .7, 1, 1, 0, 0], TARGET, True)
    target(-2, 4)
    step(16, 16, rear, """
Look at the model from behind. Drop the target axle from above through the round hole of the red connector. The target slides up and down easily.
Se på modellen bakfra. Slipp målakselen ovenfra gjennom det runde hullet i den røde koblingen. Målet glir lett opp og ned.
Посмотрите на модель сзади. Опустите ось мишени сверху через круглое отверстие красного соединителя. Мишень легко ходит вверх и вниз.
Schau das Modell von hinten an. Stecke die Zielachse von oben durch das runde Loch des roten Verbinders. Das Ziel gleitet leicht auf und ab.
""")
    dock(y=-150)
    step(17, 17, rear, BUSH)
    pose(arm, tilt=SWING, about=(-1, 8), pale=True)
    way(y=115)
    bush(-2, 2, 4, 'y')

    step(18, 18, [.6, -.6, -1], """
On the table, push a blue axle pin, cross end first, into the top of a red 3L block with two cross holes. From the other side, push a 4L axle with stop through the bottom cross hole, up to its stop.
Skyv på bordet en blå akselpinne, kryssenden først, inn i toppen av en rød 3L-blokk med to krysshull. Skyv en 4L-aksel med stopp helt inn i det nederste krysshullet fra den andre siden.
На столе вставьте синий осевой штифт крестовым концом в верх красного блока 3L с двумя крестовыми отверстиями. С другой стороны проденьте ось 4L с упором через нижнее крестовое отверстие до упора.
Stecke auf dem Tisch einen blauen Achsstift, Kreuzende zuerst, oben in einen roten 3L-Block mit zwei Kreuzlöchern. Schiebe von der anderen Seite eine 4L-Achse mit Anschlag bis zum Anschlag durch das untere Kreuzloch.
""", True)
    put(32184, RED, -6, 4, 8, 'xyz')
    way(60)
    pin(-5.5, 3, 8, 'X', 43093)
    way(-100)
    axle('4s', -4.6, 5, 8, 'X')
    step(18, 18, [.6, -.6, -1], """
Press a double bent beam onto the axle and the blue pin, with its foot on the axle. Slide a red 11L beam onto the axle by its end hole. Push a red straight connector onto the axle end.
Trykk en dobbeltbøyd bjelke på akselen og den blå pinnen, med foten på akselen. Skyv en rød 11L-bjelke inn på akselen med endehullet. Skyv en rett rød kobling på akselenden.
Наденьте дважды изогнутую балку на ось и синий штифт, нижним концом на ось. Наденьте на ось красную балку 11L крайним отверстием. Наденьте на конец оси прямой красный соединитель.
Drücke einen doppelt gebogenen Träger auf die Achse und den blauen Stift, den Fuß auf die Achse. Schiebe einen roten 11L-Träger mit dem Endloch auf die Achse. Schiebe einen geraden roten Verbinder auf das Achsende.
""", MORE)
    way(90)
    put(32009, BLACK, -5, -3, 8, 'ZxY')
    way(150)
    beam(11, -4, 5, 3, color=RED)
    way(210)
    put(32034, RED, -2, 5, 8, 'yzx', 1)
    step(18, 18, rear, """
Push the unit on from the side. The double bent beam takes the two pins of the lever unit, the red connector the 6L axle. The blue pin at the back goes into hole 3 of the red 11L beam, counted from its free end.
Skyv enheten på fra siden. Den dobbeltbøyde bjelken går på de to pinnene ved vippearmen, den røde koblingen på 6L-akselen. Den blå pinnen bak går i hull 3 i den røde 11L-bjelken, talt fra den frie enden.
Наденьте узел сбоку. Дважды изогнутая балка надевается на два штифта у рычага, красный соединитель садится на ось 6L. Синий штифт сзади входит в отверстие 3 красной балки 11L, считая от свободного конца.
Schiebe die Einheit von der Seite an. Der doppelt gebogene Träger kommt auf die zwei Stifte am Hebel, der rote Verbinder auf die 6L-Achse. Der blaue Stift hinten steckt in Loch 3 des roten 11L-Trägers, vom freien Ende gezählt.
""")
    dock(-130)

    step(19, 19, rear, """
Push a 4L axle with stop through a red cross block and the cross end hole of the bent beam into the frame. Put a long blue pin, short end first, into a second cross block. Press it in beside the first, cross hole down.
Skyv en 4L-aksel med stopp gjennom en rød kryssblokk og krysshullet i enden av den dobbeltbøyde bjelken, inn i rammen. Sett en lang blå pinne, den korte enden først, i en ny kryssblokk. Trykk den inn ved siden av den første, med krysshullet ned.
Проденьте ось 4L с упором через красный переходник и крайнее крестовое отверстие дважды изогнутой балки в раму. Вставьте длинный синий штифт коротким концом во второй переходник. Вставьте его рядом с первым, крестовым отверстием вниз.
Schiebe eine 4L-Achse mit Anschlag durch einen roten Kreuzblock und das Kreuzloch am Ende des doppelt gebogenen Trägers in den Rahmen. Stecke einen langen blauen Stift, kurzes Ende zuerst, in einen zweiten Kreuzblock. Drücke ihn neben dem ersten hinein, Kreuzloch nach unten.
""")
    # The back block takes the stop axle in its cross hole. The front block is
    # upside down, with the cross hole for the pp. 62 and 87 axle below.
    way(-80)
    put(6536, RED, -6, -3, 4, 'xyz', 0)
    put(6536, RED, -6, -2, 6, 'zYx', 0)
    way(-170)
    axle('4s', -4.6, -3, 4, 'X')
    arrow((-9.5, -3, 4), (-5.6, -3, 4))
    way(-80)
    pin(-5, -3, 6, 'x', 6558)

    step(20, 20, rear, """
Put two blue axle pins in, round end first. One goes into the end hole of the red 11L beam, one into the next frame hole in front of the long blue pin. Press a double bent beam onto all three pins.
Sett inn to blå akselpinner, den runde enden først. Den ene går i endehullet i den røde 11L-bjelken, den andre i det neste rammehullet foran den lange blå pinnen. Trykk en dobbeltbøyd bjelke på alle tre pinnene.
Вставьте два синих осевых штифта круглым концом. Один вставьте в крайнее отверстие красной балки 11L, другой вставьте в следующее отверстие рамы перед длинным синим штифтом. Наденьте дважды изогнутую балку на все три штифта.
Stecke zwei blaue Achsstifte hinein, rundes Ende zuerst. Einer kommt in das Endloch des roten 11L-Trägers, einer in das nächste Rahmenloch vor dem langen blauen Stift. Drücke einen doppelt gebogenen Träger auf alle drei Stifte.
""")
    way(-120)
    put(32009, BLACK, -5, -3, -2, 'zXY')
    way(-60)
    for y, z in ((5, -2), (-3, 2)):
        pin(-4.5, y, z, 'X', 43093)

    # The two middle pin bores of the red links sit one row above the axles through their bottom holes.
    above = [.3, -1.2, 1]
    step(21, 21, above, """
On the table, put black pins into holes 1 and 10 of a 13L beam. Turn it around. Put a ball pin into hole 5 and a grey pin with a hole into hole 13, counted from the same end.
Sett på bordet svarte pinner i hull 1 og 10 i en 13L-bjelke. Snu den. Sett en kulepinne i hull 5 og en grå pinne med hull i hull 13, talt fra samme ende.
На столе вставьте чёрные штифты в отверстия 1 и 10 балки 13L. Поверните её другой стороной. Вставьте шаровой штифт в отверстие 5 и серый штифт с отверстием в отверстие 13, считая от того же конца.
Stecke auf dem Tisch schwarze Stifte in die Löcher 1 und 10 eines 13L-Trägers. Drehe ihn um. Stecke einen Kugelstift in Loch 5 und einen grauen Stift mit Loch in Loch 13, vom selben Ende gezählt.
""", True)
    beam(13, 0, 4, 7, 'x', 'z')
    way(z=60)
    for x in (-6, 3):
        pin(x, 4, 7.5, 'z')
    way(z=-60)
    put(87082, GREY, 6, 4, 6, 'zxy', 1)
    pin(-2, 4, 6.5, 'z', 6628)
    step(21, 22, front, """
Look at the bay from the front. Slide the 13L beam in behind the two red 3L blocks, with the ball at the back. Press its two black pins into the middle holes of these blocks.
Se på feltet forfra. Skyv 13L-bjelken inn bak de to røde 3L-blokkene, med kulen bak. Trykk de to svarte pinnene inn i de midterste hullene i disse blokkene.
Посмотрите на секцию спереди. Задвиньте балку 13L за два красных блока 3L, шаром назад. Вставьте два её чёрных штифта в средние отверстия этих блоков.
Schau das Feld von vorn an. Schiebe den 13L-Träger hinter die zwei roten 3L-Blöcke, die Kugel nach hinten. Drücke seine zwei schwarzen Stifte in die mittleren Löcher dieser Blöcke.
""")
    dock()
    pose(docked, 140, z=-20)
    arrow((.3, 4, 6), (-4, 4, 6), (-5.8, 4, 6.6))
    hand, dx, dz = 1, 0, 0


bay(-1)
first_bay = since(1)
# Pages 23-31. The loose mallet lies on the table in front of the three bays.
lean = .091
begin()
near_side, table_side = [-1, -.6, -1], [-1, -.6, 1]
first = len(STEPS)+1

stage(23, 24, near_side, """
Now the mallet. Put grey pins with a hole into holes 1, 3 and 5 of a red 11L beam. Put long blue pins, short end first, into holes 9, 10 and 11, and a grey block with four pins into holes 6 and 8.
Nå kommer hammeren. Sett grå pinner med hull i hull 1, 3 og 5 i en rød 11L-bjelke. Sett lange blå pinner, den korte enden først, i hull 9, 10 og 11, og en grå blokk med fire pinner i 6 og 8.
Теперь молоток. Вставьте серые штифты с отверстием в отверстия 1, 3 и 5 красной балки 11L. Вставьте длинные синие штифты коротким концом в отверстия 9, 10 и 11, а серый блок с четырьмя штифтами вставьте в 6 и 8.
Jetzt der Hammer. Stecke graue Stifte mit Loch in die Löcher 1, 3 und 5 eines roten 11L-Trägers. Stecke lange blaue Stifte, kurzes Ende zuerst, in die Löcher 9, 10 und 11 und einen grauen Block mit vier Stiften in 6 und 8.
""")
beam(11, -6, 4, 21, 'x', 'z', RED)
way(z=-70)
for x in (-11, -9, -7):
    put(87082, GREY, x, 4, 20, 'zxy')
for x in (-3, -2, -1):
    pin(x, 4, 20, 'Z', 6558)
put(48989, GREY, -5, 4, 20, 'yxZ')

stage(25, 25, near_side, """
Put two black pins upright into the grey block. Press a 2L beam onto the long blue pin in hole 9, with its cross hole up. Push a 3L axle into this cross hole.
Sett to svarte pinner loddrett i den grå blokken. Trykk en 2L-bjelke på den lange blå pinnen i hull 9, med krysshullet opp. Skyv en 3L-aksel inn i krysshullet.
Вставьте два чёрных штифта вертикально в серый блок. Наденьте балку 2L на длинный синий штифт в отверстии 9, крестовым отверстием вверх. Вставьте в это крестовое отверстие ось 3L.
Stecke zwei schwarze Stifte senkrecht in den grauen Block. Drücke einen 2L-Träger auf den langen blauen Stift in Loch 9, das Kreuzloch nach oben. Schiebe eine 3L-Achse in dieses Kreuzloch.
""")
way(y=-60)
for x in (-6, -4):
    pin(x, 3.5, 20, 'y')
way(z=-80)
beam(2, -3, 3, 20, 'y', 'z')
way(z=-150)
axle(3, -3, 3, 20, 'z')

stage(26, 26, near_side, """
Press a second grey block onto the two upright pins. Press a 5L beam onto the block and the axle from the back. Put a long blue pin, short end first, into the last hole of the 5L beam.
Trykk en ny grå blokk på de to loddrette pinnene. Trykk en 5L-bjelke på blokken og akselen bakfra. Sett en lang blå pinne, den korte enden først, i det siste hullet i 5L-bjelken.
Наденьте второй серый блок на два вертикальных штифта. Наденьте сзади балку 5L на блок и ось. Вставьте длинный синий штифт коротким концом в последнее отверстие балки 5L.
Drücke einen zweiten grauen Block auf die zwei senkrechten Stifte. Drücke von hinten einen 5L-Träger auf den Block und die Achse. Stecke einen langen blauen Stift, kurzes Ende zuerst, in das letzte Loch des 5L-Trägers.
""")
beam(5, -4, 3, 21, 'x', 'z')
pose([count()], z=90)
arrow((-3, 3, 25), (-3, 3, 21.6))
put(48989, GREY, -5, 3, 20, 'yxZ')
pose([count()], y=-70)
for x in (-6, -4):
    arrow((x, .2, 20), (x, 2.4, 20))
pin(-2, 3, 20, 'Z', 6558)
pose([count()], z=-60)
arrow((-2, 3, 18.4), (-2, 3, 24.9))

stage(27, 27, near_side, """
Press two 15L beams onto the long blue pins. The upper beam sits on one pin, the lower beam on two. Their other ends line up.
Trykk to 15L-bjelker på de lange blå pinnene. Den øverste bjelken sitter på én pinne, den nederste på to. De andre endene ligger likt.
Наденьте две балки 15L на длинные синие штифты. Верхняя балка сидит на одном штифте, нижняя сидит на двух. Другие концы балок совпадают.
Drücke zwei 15L-Träger auf die langen blauen Stifte. Der obere Träger sitzt auf einem Stift, der untere auf zwei. Die anderen Enden liegen bündig.
""")
way(z=-90)
for y in (3, 4):
    beam(15, 5, y, 20, 'x', 'z')

stage(28, 28, near_side, """
Push the grey fork over the ends of the two 15L beams. Lock it with two red 2L axles through the fork and the end holes.
Skyv den grå gaffelen over endene på de to 15L-bjelkene. Lås den med to røde 2L-aksler gjennom gaffelen og endehullene.
Наденьте серую вилку на концы двух балок 15L. Закрепите её двумя красными осями 2L через вилку и крайние отверстия.
Schiebe die graue Gabel über die Enden der zwei 15L-Träger. Sichere sie mit zwei roten 2L-Achsen durch die Gabel und die Endlöcher.
""")
put(92907, GREY, 13, 4, 20, 'ZXy')
pose([count()], 60)
for y in (3, 4):
    arrow((14.6, y, 20), (12.7, y, 20))
way(z=-90)
for y in (3, 4):
    axle(2, 12, y, 20, 'z')

stage(29, 29, [-.3, -1.1, -1], """
Close the mallet with a 5L beam on top and a red 11L beam below it. Press both evenly onto all pins.
Lukk hammeren med en 5L-bjelke øverst og en rød 11L-bjelke under. Trykk begge jevnt på alle pinnene.
Закройте молоток балкой 5L сверху и красной балкой 11L под ней. Равномерно наденьте обе на все штифты.
Schließe den Hammer oben mit einem 5L-Träger und darunter mit einem roten 11L-Träger. Drücke beide gleichmäßig auf alle Stifte.
""")
way(z=-90)
beam(5, -4, 3, 19, 'x', 'z')
beam(11, -6, 4, 19, 'x', 'z', RED)


# Page 30, substeps 1-3. The hubs face each other with a half bush between them.
# The tyres are a little wider than the rims, so they touch first.
def wheel(x, axes, bore, shift):
    way(shift)
    put(56145, BLACK, x, 4, 20, axes)
    put(44309, BLACK, x, 4, 20, axes)
    way(shift+60)
    bush(bore, 4, 20, 'x', True)


tip = [1, -.6, -1]
stage(30, 30, tip, """
Put one tyre on one large rim. Slide it onto the 8L axle up to the stop, with its hub away from the stop. Push a yellow half bush against the hub.
Sett ett dekk på én stor felg. Skyv hjulet på 8L-akselen helt til stoppen, med navet vendt bort fra stoppen. Skyv en gul halvbøssing inntil navet.
Наденьте одну шину на один большой диск. Надвиньте колесо на ось 8L до упора, ступицей от упора. Придвиньте жёлтую полувтулку к ступице.
Ziehe einen Reifen auf eine große Felge. Schiebe das Rad bis zum Anschlag auf die 8L-Achse, mit der Nabe vom Anschlag weg. Schiebe eine gelbe Halbbuchse an die Nabe.
""", BOX)
axle('8s', -10.8, 4, 20, 'X')
wheel(-14.7, 'zyX', -13.35, 260)
stage(30, 30, tip, """
Fit the second tyre to the second rim. Slide the wheel on so the hubs face each other. Lock it with the second yellow half bush.
Sett det andre dekket på den andre felgen. Skyv hjulet på slik at navene vender mot hverandre. Lås med den andre gule halvbøssingen.
Наденьте вторую шину на второй диск. Надвиньте колесо на ось так, чтобы ступицы смотрели друг на друга. Закрепите второй жёлтой полувтулкой.
Ziehe den zweiten Reifen auf die zweite Felge. Schiebe das Rad so auf, dass die Naben zueinander zeigen. Sichere es mit der zweiten gelben Halbbuchse.
""", MORE)
wheel(-12, 'Zyx', -11.75, 200)
stage(30, 31, near_side, """
Hold two yellow half bushes in each gap between the three grey pins. Push the wheel axle through the grey pins and the half bushes. Lay the mallet aside, it is only for the targets.
Hold to gule halvbøssinger i hvert mellomrom mellom de tre grå pinnene. Skyv hjulakselen gjennom de grå pinnene og halvbøssingene. Legg hammeren til side, den er bare til målene.
Держите по две жёлтые полувтулки в каждом промежутке между тремя серыми штифтами. Проденьте ось колёс через серые штифты и полувтулки. Отложите молоток, им бьют только по мишеням.
Halte je zwei gelbe Halbbuchsen in die Lücken zwischen den drei grauen Stiften. Schiebe die Radachse durch die grauen Stifte und die Halbbuchsen. Lege den Hammer beiseite, er ist nur für die Ziele.
""")
dock(-160, start=len(STEPS)-2)
for x in (-10.25, -9.75, -8.25, -7.75):
    bush(x, 4, 20, 'x', True)
    pose([count()], y=-70)
    arrow((x, 1.2, 20), (x, 3.4, 20))

ASIDE = range(first, len(STEPS)+1)
lean = 0

# Pages 32-59. The centre, on its own. x grows to the player's right.
begin()
hand = -1
right, left = [1, -.6, 1], [-1, -.6, 1]
right_rear, left_rear = [1, -.6, -1], [-1, -.6, -1]
on_side = [.6, 1, 1, 1, 0, 0]  # The motor lies on its side, as on pages 33 and 34.

# The flat nose is half a pitch in front of the motor's transverse
# pin row. Both upright 7L beams sit on that row (pages 34-37, 51).
stage(32, 33, on_side, """
Build the centre on the table. Lay the medium motor on its side and push a 5L axle halfway through its cross holes. Pin a red cross block to the last round hole on each side, its cross hole at the back.
Bygg midtdelen på bordet. Legg den mellomstore motoren på siden, og skyv en 5L-aksel halvveis gjennom krysshullene. Fest en rød kryssblokk i det siste runde hullet på hver side, med krysshullet bakerst.
Соберите центр на столе. Положите средний мотор на бок и проденьте ось 5L до середины через его крестовые отверстия. Закрепите чёрным штифтом по красному переходнику в последнем круглом отверстии с каждой стороны, крестовым отверстием назад.
Baue die Mitte auf dem Tisch. Lege den mittleren Motor auf die Seite und schiebe eine 5L-Achse zur Hälfte durch die Kreuzlöcher. Befestige am letzten runden Loch jeder Seite einen roten Kreuzblock, sein Kreuzloch hinten.
""")
put(99455, WHITE, 0, 0, -2.5, 'XyZ', 0)
way(150)
axle(5, 0, 2, -5)
for s in (-1, 1):
    way(110*s)
    put(6536, RED, 2*s, 3, -6, 'ZYX', 0)
    way(50*s)
    pin(s*1.5, 2, -6)

stage(34, 34, on_side, """
Push three pins into each side of the motor. From the front they are a long tan pin, a long blue pin and a black pin. The long pins go in short end first.
Skyv tre pinner inn i hver side av motoren. Forfra er det en lang beige pinne, en lang blå pinne og en svart pinne. De lange pinnene går inn med den korte enden først.
Вставьте по три штифта с каждой стороны мотора. Спереди назад: длинный бежевый, длинный синий и чёрный. Длинные штифты вставляются коротким концом.
Stecke drei Stifte in jede Seite des Motors. Von vorn sind es ein langer beiger, ein langer blauer und ein schwarzer Stift. Die langen Stifte kommen mit dem kurzen Ende hinein.
""")
for s in (-1, 1):
    way(70*s)
    pin(2*s, -1, -3, 'x' if s > 0 else 'X', '32556a')
    pin(2*s, 1, -3, 'x' if s > 0 else 'X', 6558)
    pin(s*1.5, 2, -4)

stage(35, 35, [.58, -.7, 1], """
Stand the motor on its feet. On each side, press a T beam onto the axle, the black pin and the long blue pin, with its crossbar at the front. Put a black pin into the lower hole of each crossbar.
Sett motoren på føttene. Trykk på hver side en T-bjelke på akselen, den svarte pinnen og den lange blå pinnen, med tverrstykket foran. Sett en svart pinne i det nederste hullet i hvert tverrstykke.
Поставьте мотор на лапы. С каждой стороны наденьте Т-образную балку на ось, чёрный штифт и длинный синий штифт, перекладиной вперёд. Вставьте чёрный штифт в нижнее отверстие каждой перекладины.
Stelle den Motor auf die Füße. Drücke auf jeder Seite einen T-Träger auf die Achse, den schwarzen und den langen blauen Stift, den Querbalken nach vorn. Stecke einen schwarzen Stift in das untere Loch jedes Querbalkens.
""")
for s in (-1, 1):
    way(120*s)
    put(60484, BLACK, 2*s, 2, -5, 'Yxz')
    way(190*s)
    pin(s*2.5, 3, -3)

stage(36, 36, [.6, -1.1, 1], """
Put two long blue pins, short end first, into an L beam: one into the corner, one into hole 3 of the long arm. Press the middle hole of the short arm onto the tan pin on the left. The long arm points forward.
Sett to lange blå pinner, den korte enden først, i en L-bjelke: én i hjørnet og én i hull 3 i den lange armen. Trykk det midterste hullet i den korte armen på den beige pinnen til venstre. Den lange armen peker fremover.
Вставьте два длинных синих штифта коротким концом в Г-образную балку: один в угол, другой в отверстие 3 длинного плеча. Наденьте среднее отверстие короткого плеча на бежевый штифт слева. Длинное плечо смотрит вперёд.
Stecke zwei lange blaue Stifte, kurzes Ende zuerst, in einen L-Träger: einen in die Ecke, einen in Loch 3 des langen Arms. Drücke das mittlere Loch des kurzen Arms auf den beigen Stift links. Der lange Arm zeigt nach vorn.
""")
way(-90)
put(32526, BLACK, -2, 0, 1, 'YXZ')
way(-170)
for z in (-1, -3):
    pin(-3, 0, z, 'X', 6558)

stage(37, 37, [.4, -1.1, 1], """
Press a 7L beam onto the pins on this side, its top hole on the tan pin. Put black pins into its two lowest holes from the inside. Put a blue axle pin, round end first, beside the corner of the L beam.
Trykk en 7L-bjelke på pinnene på denne siden, med det øverste hullet på den beige pinnen. Sett svarte pinner i de to nederste hullene fra innsiden. Sett en blå akselpinne, den runde enden først, i hullet ved hjørnet av L-bjelken.
Наденьте балку 7L на штифты с этой стороны, верхним отверстием на бежевый штифт. Вставьте изнутри чёрные штифты в два её нижних отверстия. Вставьте синий осевой штифт круглым концом в отверстие рядом с углом Г-образной балки.
Drücke einen 7L-Träger auf die Stifte dieser Seite, das oberste Loch auf den beigen Stift. Stecke von innen schwarze Stifte in seine zwei untersten Löcher. Stecke einen blauen Achsstift, rundes Ende zuerst, in das Loch neben der Ecke des L-Trägers.
""")
way(-100)
beam(7, -3, 2, -3, 'y')
way(60)
pin(-1.5, 0, -2, 'x', 43093)
way(-40)
for y in (4, 5):
    pin(-2.5, y, -3)

stage(38, 38, right, """
Push a red straight connector onto the blue axle pin. Its round hole lines up with the motor shaft. Push a second blue axle pin, cross end first, into its other end.
Skyv en rett rød kobling på den blå akselpinnen. Det runde hullet ligger rett foran motorakselen. Skyv en ny blå akselpinne, kryssenden først, inn i den andre enden.
Наденьте прямой красный соединитель на синий осевой штифт. Его круглое отверстие находится напротив вала мотора. Вставьте в другой конец второй синий осевой штифт крестовым концом.
Schiebe einen geraden roten Verbinder auf den blauen Achsstift. Sein rundes Loch liegt genau vor der Motorwelle. Schiebe einen zweiten blauen Achsstift, Kreuzende zuerst, in das andere Ende.
""")
way(70)
put(32034, RED, 0, 0, -2, 'zyX')
way(130)
pin(1.5, 0, -2, 'X', 43093)

stage(39, 39, right, """
Push a 3L axle through the round hole of the connector into the motor shaft. Push the small tan bevel gear onto it, with the teeth to the front.
Skyv en 3L-aksel gjennom det runde hullet i koblingen og inn i motorakselen. Skyv det lille beige koniske tannhjulet på, med tennene fremover.
Проденьте ось 3L через круглое отверстие соединителя в вал мотора. Наденьте на неё маленькую бежевую коническую шестерню зубьями вперёд.
Schiebe eine 3L-Achse durch das runde Loch des Verbinders in die Motorwelle. Schiebe das kleine beige Kegelrad mit den Zähnen nach vorn darauf.
""")
way(z=80)
axle(3, 0, 0, -2, 'z')
way(z=150)
put(6589, TAN, 0, 0, -1.3, 'xyz', 0)

# The two 13L rails sit on the sides of the frame. Their last holes
# meet the post one hole above the 9L front axle (pages 40-43 and 51).
stage(40, 40, right, """
Press the end hole of a 13L beam onto the upper black pin. It points forward. Press the small grey frame onto the lower black pin, with the rear hole of its side.
Trykk endehullet i en 13L-bjelke på den øverste svarte pinnen. Den peker fremover. Trykk den lille grå rammen på den nederste svarte pinnen, med det bakerste hullet i siden.
Наденьте балку 13L крайним отверстием на верхний чёрный штифт. Она смотрит вперёд. Наденьте маленькую серую раму на нижний чёрный штифт задним отверстием боковой стороны.
Drücke das Endloch eines 13L-Trägers auf den oberen schwarzen Stift. Er zeigt nach vorn. Drücke den kleinen grauen Rahmen mit dem hinteren Loch seiner Seite auf den unteren schwarzen Stift.
""")
way(90)
put(64179, GREY, 0, 5, -1, 'xyz', 0)
beam(13, -2, 4, 3)


# The two 32009 arches stand two holes in front of the 7L uprights.
# Their feet meet the middle side bore of the grey frame (pages 41 and 53).
def rear_arch(s):
    way()
    put(32009, BLACK, 3*s, -3, -1, 'zXY')
    pin(2.5*s, 5, -1, 'X' if s < 0 else 'x', 43093)
    beam_id, pin_id = count()-1, count()
    move([beam_id, pin_id], 100*s)
    # The detail shows the first operation on the table.
    DETAILS[len(STEPS)] = [(seen([s, .4, 1]), [], beam_id-1, pin_id)]
    PULL[label()+'a'] = [([pin_id], turned(-60*s, 0, 0))]



def rear_pin(page, eye, s):
    stage(page, page, eye, """
Push a long red pin, slotted end first, through the hole above the foot into the 13L beam. Push a 3L axle into the hollow end of the red pin.
Skyv en lang rød pinne, den splittede enden først, gjennom hullet over foten og inn i 13L-bjelken. Skyv en 3L-aksel inn i den hule enden av den røde pinnen.
Вставьте длинный красный штифт разрезным концом через отверстие над нижним концом в балку 13L. Вставьте ось 3L в полый конец красного штифта.
Schiebe einen langen roten Stift, geschlitztes Ende zuerst, durch das Loch über dem Fuß in den 13L-Träger. Schiebe eine 3L-Achse in das hohle Ende des roten Stifts.
""")
    way(80*s)
    pin(3*s, 4, -1, 'x' if s < 0 else 'X', 32054)
    # The outermost unit of each 32054 is a bush. The 3L axle seats in it.
    way(150*s)
    axle(3, 5*s, 4, -1)


stage(41, 41, left, """
Push the cross end of a blue axle pin into the foot of the double bent beam. Fit the beam on the long blue pin and press the round end into the frame at the same time.
Trykk kryssenden av en blå akselpinne inn i foten på den dobbeltbøyde bjelken. Sett bjelken på den lange blå pinnen og trykk samtidig den runde enden inn i rammen.
Вставьте крестовой конец синего осевого штифта в нижний конец дважды изогнутой балки. Наденьте балку на длинный синий штифт и одновременно вставьте круглый конец в раму.
Stecke das Kreuzende eines blauen Achsstifts in den Fuß des doppelt gebogenen Trägers. Setze den Träger auf den langen blauen Stift und drücke dabei das runde Ende in den Rahmen.
""")
rear_arch(-1)
rear_pin(41, left, -1)

stage(42, 42, [1, -1.1, 1], """
On the table, push a 5L axle through the end hole of a short bent beam. Slide the gear with 36 teeth on one side of the beam and a red bush on the other. The axle sticks out equally far at both ends.
Skyv på bordet en 5L-aksel gjennom endehullet i en kort bøyd bjelke. Skyv tannhjulet med 36 tenner på den ene siden av bjelken og en rød bøssing på den andre. Akselen stikker like langt ut i begge ender.
На столе проденьте ось 5L через крайнее отверстие короткой изогнутой балки. Наденьте с одной стороны балки шестерню на 36 зубьев, с другой наденьте красную втулку. Концы оси выступают одинаково.
Schiebe auf dem Tisch eine 5L-Achse durch das Endloch eines kurzen gebogenen Trägers. Schiebe das Zahnrad mit 36 Zähnen auf die eine Seite des Trägers und eine rote Buchse auf die andere. Die Achse steht an beiden Enden gleich weit vor.
""", True)
axle(5, 0, 0, 1)
way(-110)
bush(-1, 0, 1)
way(110)
put(32348, BLACK, 0, 0, 1, 'zxy')
way(150)
put(32498, BLACK, 1, 0, 1, 'yzx', 0)
stage(42, 42, right, """
Push the bush end of the axle into the free end hole of the L beam. The big gear meshes with the small tan gear. Turn it by hand to check.
Skyv akselenden med bøssingen inn i det ledige endehullet i L-bjelken. Det store tannhjulet griper inn i det lille beige. Drei det for hånd for å sjekke.
Вставьте конец оси с втулкой в свободное крайнее отверстие Г-образной балки. Большая шестерня входит в зацепление с маленькой бежевой. Поверните её рукой для проверки.
Schiebe das Achsende mit der Buchse in das freie Endloch des L-Trägers. Das große Zahnrad greift in das kleine beige. Drehe es zur Kontrolle von Hand.
""")
dock(110)

stage(43, 43, right, """
Prepare a second L beam as in step 42. Press it onto the tan pin, the blue axle pin and the 5L axle. Put black pins into the rear hole of the frame and the front hole of the 13L beam.
Gjør klar en ny L-bjelke som i trinn 42. Trykk den på den beige pinnen, den blå akselpinnen og 5L-akselen. Sett en svart pinne i det bakerste hullet i rammen og én i fronten av 13L-bjelken.
Подготовьте вторую Г-образную балку, как в шаге 42. Наденьте её на бежевый штифт, синий осевой штифт и ось 5L. Вставьте чёрный штифт в заднее отверстие рамы и ещё один в передний конец балки 13L.
Bereite einen zweiten L-Träger wie in Schritt 42 vor. Drücke ihn auf den beigen Stift, den blauen Achsstift und die 5L-Achse. Stecke einen schwarzen Stift in das hintere Loch des Rahmens und einen vorn in den 13L-Träger.
""")
way(110)
put(32526, BLACK, 2, 0, 1, 'YXZ')
way(190)
for z in (-1, -3):
    pin(3, 0, z, 'x', 6558)
way(60)
pin(2.5, 5, -3)
way(-60)
pin(-2.5, 4, 9)

stage(44, 44, [.6, -1.1, 1], """
On the table, put a long blue pin, short end first, into the end hole on each side of a small grey frame. Put a black pin from the inside into the middle hole of the crossbar at the other end.
Sett på bordet en lang blå pinne, den korte enden først, i det ytterste hullet på hver side av en liten grå ramme. Sett en svart pinne fra innsiden i det midterste hullet i tverrstykket i den andre enden.
На столе вставьте по длинному синему штифту коротким концом в крайнее отверстие с каждой стороны маленькой серой рамы. Вставьте изнутри чёрный штифт в среднее отверстие перекладины на другом конце.
Stecke auf dem Tisch je einen langen blauen Stift, kurzes Ende zuerst, in das äußere Loch jeder Seite eines kleinen grauen Rahmens. Stecke von innen einen schwarzen Stift in das mittlere Loch der Querstrebe am anderen Ende.
""", True)
put(64179, GREY, 0, -3, 5, 'xyz', 0)
for s in (-1, 1):
    way(80*s)
    pin(3*s, -3, 7, 'x' if s > 0 else 'X', 6558)
way(z=60)
pin(0, -3, 2.5, 'z')
stage(44, 44, [1, -1.1, .5], """
Hold a red bush inside the frame, at the hole next to the black pin. Push a 6L axle from the outside through the frame into the bush.
Hold en rød bøssing inne i rammen, ved hullet nærmest den svarte pinnen. Skyv en 6L-aksel utenfra gjennom rammen og inn i bøssingen.
Держите красную втулку внутри рамы, у отверстия рядом с чёрным штифтом. Вставьте снаружи ось 6L через раму во втулку.
Halte eine rote Buchse in den Rahmen, an das Loch neben dem schwarzen Stift. Schiebe von außen eine 6L-Achse durch den Rahmen in die Buchse.
""", MORE)
way(170)
axle(6, 3.5, -3, 3)
way()
bush(1, -3, 3)
pose([count()], y=-80)
arrow((1, -6.4, 3), (1, -3.6, 3))
stage(44, 44, [1, -1.1, .5], """
Press a red end connector onto the black pin, its cross hole facing away from the bush. Push a second 6L axle from the other side through the frame into this cross hole.
Trykk en rød endekobling på den svarte pinnen, med krysshullet bort fra bøssingen. Skyv en ny 6L-aksel fra den andre siden gjennom rammen og inn i dette krysshullet.
Наденьте красный концевой соединитель на чёрный штифт, крестовым отверстием от втулки. Вставьте с другой стороны вторую ось 6L через раму в это крестовое отверстие.
Drücke einen roten Endverbinder auf den schwarzen Stift, das Kreuzloch zeigt von der Buchse weg. Schiebe von der anderen Seite eine zweite 6L-Achse durch den Rahmen in dieses Kreuzloch.
""", MORE)
put(32013, RED, 0, -3, 3, 'zYx')
pose([count()], z=60)
arrow((0, -3, 5), (0, -3, 4))
way(-160)
axle(6, -3.5, -3, 3)
stage(44, 44, right, """
Push the frame onto the model from the side. The 6L axle with the red end connector goes through the cross hole at the top of the double bent beam. The two long blue pins are at the front.
Skyv rammen på modellen fra siden. 6L-akselen med den røde endekoblingen går gjennom krysshullet øverst i den dobbeltbøyde bjelken. De to lange blå pinnene sitter foran.
Наденьте раму на модель сбоку. Ось 6L с красным концевым соединителем проходит через верхнее крестовое отверстие дважды изогнутой балки. Два длинных синих штифта находятся спереди.
Schiebe den Rahmen von der Seite an das Modell. Die 6L-Achse mit dem roten Endverbinder geht durch das obere Kreuzloch des doppelt gebogenen Trägers. Die zwei langen blauen Stifte sitzen vorn.
""")
dock(130)


# Pages 57-59. The bridge below is one unit. The 5L beam and the inner double pins
# are on the player side, the outer ones and the red blocks on the motor side.
# Each 32138 spans two adjacent holes. The blue pins go up into the grey frame.
turned_over = [-1, .6, 1, 0, 1, 0]
stage(57, 57, turned_over, """
Turn the model upside down. Find the middle hole on each long side of the grey frame. Use the next hole towards the motor on each side in step 60.
Snu modellen opp ned. Finn det midterste hullet på hver langside av den grå rammen. I trinn 60 bruker du neste hull mot motoren på begge sider.
Переверните модель. Найдите среднее отверстие на каждой длинной стороне серой рамы. В шаге 60 используйте с обеих сторон соседнее отверстие ближе к мотору.
Drehe das Modell um, die Unterseite nach oben. Suche das mittlere Loch auf jeder Längsseite des grauen Rahmens. Nimm in Schritt 60 auf beiden Seiten das nächste Loch zum Motor hin.
""")
stage(58, 58, [-1, 1, .27, 0, 1, 0], """
On the table, press two grey double pins into a 5L beam, one into holes 1 and 2, the other into holes 4 and 5.
Trykk på bordet to grå dobbeltpinner i en 5L-bjelke, den ene i hull 1 og 2, den andre i hull 4 og 5.
На столе вставьте в балку 5L два серых двойных штифта: один в отверстия 1 и 2, другой в отверстия 4 и 5.
Drücke auf dem Tisch zwei graue Doppelstifte in einen 5L-Träger, einen in die Löcher 1 und 2, den anderen in die Löcher 4 und 5.
""", True)
beam(5, 0, -2, 8, 'x', 'z')
way(z=-60)
for s in (-1, 1):
    put(32138, GREY, s*1.5, -2, 7, 'zxy')
stage(58, 58, [-1, 1, 1, 0, 1, 0], """
Press a 15L beam onto each double pin with its last two holes. The beams point outward, one to each side. Press another double pin into holes 3 and 4 of each 15L beam, counted from the middle.
Trykk en 15L-bjelke på hver dobbeltpinne med de to siste hullene. Bjelkene peker utover, én til hver side. Trykk en ny dobbeltpinne i hull 3 og 4 i hver 15L-bjelke, talt fra midten.
Наденьте на каждый двойной штифт балку 15L двумя последними отверстиями. Балки смотрят наружу, по одной в каждую сторону. Вставьте ещё по двойному штифту в отверстия 3 и 4 каждой балки 15L, считая от середины.
Drücke auf jeden Doppelstift einen 15L-Träger mit seinen letzten zwei Löchern. Die Träger zeigen nach außen, einer zu jeder Seite. Drücke je einen weiteren Doppelstift in die Löcher 3 und 4 jedes 15L-Trägers, von der Mitte gezählt.
""", MORE)
way(z=-60)
for s in (-1, 1):
    beam(15, 8*s, -2, 6, 'x', 'z')
way(z=-120)
for s in (-1, 1):
    put(32138, GREY, s*3.5, -2, 5, 'zxy')
stage(58, 58, [-1, 1, 1, 0, 1, 0], """
Press a red 3L cross block onto each free double pin, its cross hole toward the middle. Push a blue axle pin, cross end first, into each cross hole. Both pins point the same way.
Trykk en rød 3L-kryssblokk på hver ledige dobbeltpinne, med krysshullet mot midten. Skyv en blå akselpinne, kryssenden først, inn i hvert krysshull. Begge pinnene peker samme vei.
Наденьте на каждый свободный двойной штифт красный переходник 3L, крестовым отверстием к середине. Вставьте в каждое крестовое отверстие синий осевой штифт крестовым концом. Оба штифта смотрят в одну сторону.
Drücke auf jeden freien Doppelstift einen roten 3L-Kreuzblock, das Kreuzloch zur Mitte. Schiebe in jedes Kreuzloch einen blauen Achsstift, Kreuzende zuerst. Beide Stifte zeigen in dieselbe Richtung.
""", MORE)
for s in (-1, 1):
    way(z=-70)
    put(42003, RED, s*3, -2, 4, 'Yxz' if s > 0 else 'yXz', 2)
    way(0, -60, -70)
    pin(2*s, -2.5, 4, 'y', 43093)
stage(58, 58, [-1, 1, -.45, 0, 1, 0], """
Slide the unit in from the side with the 5L beam at the front. Line up both blue pins with the holes from step 56. Press both pins straight into the frame.
Skyv enheten inn fra siden med 5L-bjelken foran. Rett inn de to blå pinnene mot hullene fra trinn 56. Trykk begge pinnene rett inn i rammen.
Заведите узел сбоку, балкой 5L вперёд. Совместите два синих штифта с отверстиями из шага 56. Вдавите оба штифта прямо в раму.
Schiebe die Einheit von der Seite ein, mit dem 5L-Träger vorne. Richte die beiden blauen Stifte auf die Löcher aus Schritt 56 aus. Drücke beide Stifte gerade in den Rahmen.
""")
dock(y=42)
behind([.24, .82, -.52, 0, 1, 0], [146, *docked], zoom=60)

# Page 45, insets. The lower bores carry the pivot across X. Only the upper axle
# sockets face the frame along Z. Their pins fill the cross bar of the frame.
def side_beam(s, shift):
    way(s*shift)
    beam(3, 2*s, -1, 9, 'y')
    way(s*(shift+70))
    for y in (-1, 0):
        pin(2.5*s, y, 9)
    way(s*(shift-50))
    pin(1.5*s, -2, 9)


def red_block(s, shift):
    way(s*shift)
    # Reflect the transverse bore. Both towers keep the axle hole up.
    put(42003, RED, s, -2, 9, 'Zyx', 2)
    way(s*shift, z=-60)
    pin(s, -3, 8.5, 'z', 43093)


stage(45, 45, [.3, -.5, -1], HOLDER, True)
side_beam(-1, 0)
stage(45, 45, [.6, -.6, -1], HOLDER_BLOCK, MORE)
red_block(-1, -100)
way(190)
pin(0, -1, 9, 'x', 6558)
stage(45, 45, [1, -.6, -.5], LEVER, MORE)
way(80)
put(32271, BLACK, 0, -1.8, 9.6, (0,-1,0,-.6,0,.8,-.8,0,-.6))
arm = [count()]
red_block(1, 150)
stage(45, 45, right_rear, """
Pin a second 3L beam to the middle of the second red block. Put two black pins into its free holes. Both beams stand on the outside.
Fest en ny 3L-bjelke midt på den andre røde blokken. Sett to svarte pinner i de ledige hullene. Begge bjelkene står på utsiden.
Закрепите вторую балку 3L чёрным штифтом в середине второго красного переходника. Вставьте два чёрных штифта в её свободные отверстия. Обе балки стоят снаружи.
Befestige einen zweiten 3L-Träger in der Mitte des zweiten roten Blocks. Stecke zwei schwarze Stifte in seine freien Löcher. Beide Träger stehen außen.
""", MORE)
side_beam(1, 120)
stage(45, 45, right, """
Push the two blue axle pins of the lever unit into the front crossbar of the upper frame, into the two outer holes. The short arm of the lever points back. The lever swings freely.
Skyv de to blå akselpinnene på vippearmenheten inn i det fremre tverrstykket på den øvre rammen, i de to ytterste hullene. Den korte armen på vippearmen peker bakover. Vippearmen svinger fritt.
Вставьте два синих осевых штифта узла с рычагом в переднюю перекладину верхней рамы, в два крайних отверстия. Короткое плечо рычага смотрит назад. Рычаг свободно качается.
Stecke die zwei blauen Achsstifte der Hebeleinheit in die vordere Querstrebe des oberen Rahmens, in die zwei äußeren Löcher. Der kurze Arm des Hebels zeigt nach hinten. Der Hebel schwingt frei.
""")
dock(z=100)

stage(46, 46, left, """
On the other side, press a double bent beam onto four pins. From the top these are the long blue pin, two black pins of the lever unit and the black pin in the 13L beam.
Trykk på den andre siden en dobbeltbøyd bjelke på fire pinner. Ovenfra er det den lange blå pinnen, to svarte pinner på vippearmenheten og den svarte pinnen i 13L-bjelken.
С другой стороны наденьте дважды изогнутую балку на четыре штифта. Сверху вниз это длинный синий штифт, два чёрных штифта узла с рычагом и чёрный штифт в балке 13L.
Drücke auf der anderen Seite einen doppelt gebogenen Träger auf vier Stifte. Von oben sind das der lange blaue Stift, zwei schwarze Stifte der Hebeleinheit und der schwarze Stift im 13L-Träger.
""")
way(-90)
put(32009, BLACK, -3, -3, 9, 'ZxY')


# Pages 47 and 54. The stop bush sits between the two 9L beams at the motor end.
def guard(page, s, eye, texts):
    stage(page, page, eye, texts[0], True)
    beam(9, 4*s, -3, 5)
    way(70*s)
    pin(4*s, -3, 1, 'X' if s > 0 else 'x', 32054)
    put(6536, RED, s*5, -3, 5, 'xyz', 0)
    arrow((8*s, -3, 5), (4.6*s, -3, 5))
    way(190*s)
    axle(6, s*3.5, -3, 5)
    stage(page, page, eye, texts[1], MORE)
    way(70*s)
    for z in (3, 7):
        put(48989, GREY, 5*s, -3, z, 'yzx', 0)
    way(150*s)
    beam(9, 6*s, -3, 5)
    stage(page, page, eye, texts[2])
    dock(110*s)


# The single straight socket on p. 47 spans the centre of the grey frame.
# Both 6L axles enter it. The red pin in the p. 54 tray is a 32054.
guard(47, -1, left, (GUARD, GUARD_BLOCKS, """
Hold a red straight connector inside the upper frame, its round hole upright. Push the unit on, its 6L axle through the frame into the connector. The long red pin goes into the double bent beam at the back.
Hold en rett rød kobling inne i den øvre rammen, med det runde hullet loddrett. Skyv enheten på, med 6L-akselen gjennom rammen og inn i koblingen. Den lange røde pinnen går inn i den bakre dobbeltbøyde bjelken.
Держите прямой красный соединитель внутри верхней рамы, круглым отверстием вертикально. Наденьте узел, его ось 6L проходит через раму в соединитель. Длинный красный штифт входит в заднюю дважды изогнутую балку.
Halte einen geraden roten Verbinder in den oberen Rahmen, das runde Loch senkrecht. Schiebe die Einheit an, ihre 6L-Achse durch den Rahmen in den Verbinder. Der lange rote Stift kommt in den hinteren doppelt gebogenen Träger.
"""))
put(32034, RED, 0, -3, 5, 'yzx')

stage(48, 48, [.5, .7, 1, 1, 0, 0], TARGET, True)
target(0)
wheel = [*since(len(STEPS))]
stage(48, 48, right, """
Drop the target axle from above through the round hole of the red connector. The target slides up and down easily.
Slipp målakselen ovenfra gjennom det runde hullet i den røde koblingen. Målet glir lett opp og ned.
Опустите ось мишени сверху через круглое отверстие красного соединителя. Мишень легко ходит вверх и вниз.
Stecke die Zielachse von oben durch das runde Loch des roten Verbinders. Das Ziel gleitet leicht auf und ab.
""")
dock(y=-150)
stage(49, 49, right, BUSH)
pose(arm, tilt=SWING, about=(-1, 9), pale=True)
way(y=70)
bush(0, 2, 5, 'y')
wheel += [count()]

stage(50, 50, right_rear, """
On the table, slide these onto a 9L axle: bush, red 3L cross block, bush, red 3L cross block, bush. The axle goes through the cross holes. It sticks out equally far at both ends.
Skyv dette inn på en 9L-aksel på bordet: bøssing, rød 3L-kryssblokk, bøssing, rød 3L-kryssblokk, bøssing. Akselen går gjennom krysshullene. Den stikker like langt ut i begge ender.
На столе наденьте на ось 9L: втулку, красный переходник 3L, втулку, красный переходник 3L, втулку. Ось проходит через крестовые отверстия. Она выступает с обеих сторон одинаково.
Schiebe auf dem Tisch auf eine 9L-Achse: Buchse, roter 3L-Kreuzblock, Buchse, roter 3L-Kreuzblock, Buchse. Die Achse geht durch die Kreuzlöcher. Sie steht an beiden Enden gleich weit vor.
""", True)
axle(9, 0, 5, 9)
for s in (-1, 1):
    way(s*150)
    put(42003, RED, s, 4, 9, 'XYz', 2)
    way(s*210)
    bush(2*s, 5, 9)
way(125)
bush(0, 5, 9)
stage(50, 50, right_rear, """
Put a black pin into the middle hole of each red block. Press a 3L beam onto them with its two end holes. Its middle hole stays free until step 85.
Sett en svart pinne i det midterste hullet i hver røde blokk. Trykk en 3L-bjelke på dem med de to endehullene. Det midterste hullet er ledig til trinn 85.
Вставьте чёрный штифт в среднее отверстие каждого красного переходника. Наденьте на них балку 3L двумя крайними отверстиями. Её среднее отверстие остаётся свободным до шага 85.
Stecke einen schwarzen Stift in das mittlere Loch jedes roten Blocks. Drücke einen 3L-Träger mit den zwei Endlöchern darauf. Sein mittleres Loch bleibt bis Schritt 85 frei.
""", MORE)
way(z=-60)
for s in (-1, 1):
    pin(s, 4, 8.5, 'z')
way(z=-120)
beam(3, 0, 4, 8, 'x', 'z')  # Its ball pin comes on page 58.
stage(50, 50, right, """
Slide the unit in from the side, its axle through the foot of the front double bent beam. The 3L beam faces the motor.
Skyv enheten inn fra siden, med akselen gjennom foten på den fremre dobbeltbøyde bjelken. 3L-bjelken vender mot motoren.
Вставьте узел сбоку, осью через нижний конец передней дважды изогнутой балки. Балка 3L обращена к мотору.
Schiebe die Einheit von der Seite ein, die Achse durch den Fuß des vorderen doppelt gebogenen Trägers. Der 3L-Träger zeigt zum Motor.
""")
dock(170)

stage(51, 51, right, """
Put a black pin into each end hole of a 13L beam and hold it beside the lower frame, pins to the outside. Press a 7L beam over all six pins at the back, its top hole on the tan pin.
Sett en svart pinne i hvert endehull i en 13L-bjelke, og hold den ved den nedre rammen med pinnene utover. Trykk en 7L-bjelke over alle seks pinnene bak, med det øverste hullet på den beige pinnen.
Вставьте по чёрному штифту в крайние отверстия балки 13L и держите её у нижней рамы, штифтами наружу. Наденьте сзади балку 7L на все шесть штифтов, верхним отверстием на бежевый штифт.
Stecke je einen schwarzen Stift in die Endlöcher eines 13L-Trägers und halte ihn neben den unteren Rahmen, die Stifte nach außen. Drücke hinten einen 7L-Träger über alle sechs Stifte, das oberste Loch auf den beigen Stift.
""")
way(220)
beam(7, 3, 2, -3, 'y')
way(100)
beam(13, 2, 4, 3)
way(160)
for z in (-3, 9):
    pin(2.5, 4, z)

stage(52, 52, right, """
Press a double bent beam onto the front of this side: four pins and the 9L axle at its foot. Push a red sleeve halfway onto each end of the axle.
Trykk en dobbeltbøyd bjelke på foran på denne siden: fire pinner og 9L-akselen nederst. Skyv en rød hylse halvveis inn på hver ende av akselen.
Наденьте спереди с этой стороны дважды изогнутую балку: четыре штифта и ось 9L внизу. Наденьте до половины по красной муфте на каждый конец оси.
Drücke vorn auf dieser Seite einen doppelt gebogenen Träger auf: vier Stifte und unten die 9L-Achse. Schiebe auf jedes Ende der Achse eine rote Hülse bis zur Hälfte.
""")
way(90)
put(32009, BLACK, 3, -3, 9, 'ZxY')
for s in (-1, 1):
    way(150*s)
    put(59443, RED, s*4.5, 5, 9, 'yzx')

stage(53, 53, right, """
Push the cross end of a blue axle pin into the foot of the double bent beam. Line up the 6L axle, the front long blue pin and the round end at the frame. Press all three in together.
Trykk kryssenden av en blå akselpinne inn i foten på den dobbeltbøyde bjelken. Rett inn 6L-akselen, den fremste lange blå pinnen og den runde enden ved rammen. Trykk inn alle tre samtidig.
Вставьте крестовой конец синего осевого штифта в нижний конец дважды изогнутой балки. Совместите ось 6L, передний длинный синий штифт и круглый конец у рамы с отверстиями. Вставьте все три одновременно.
Stecke das Kreuzende eines blauen Achsstifts in den Fuß des doppelt gebogenen Trägers. Richte die 6L-Achse, den vorderen langen blauen Stift und das runde Ende am Rahmen aus. Drücke alle drei zugleich hinein.
""")
rear_arch(1)
rear_pin(53, right, 1)

guard(54, 1, right, (GUARD, GUARD_BLOCKS, """
Push the unit on, its 6L axle through the frame into the red straight connector. The long red pin goes into the double bent beam at the back.
Skyv enheten på, med 6L-akselen gjennom rammen og inn i den rette røde koblingen. Den lange røde pinnen går inn i den bakre dobbeltbøyde bjelken.
Наденьте узел, его ось 6L проходит через раму в прямой красный соединитель. Длинный красный штифт входит в заднюю дважды изогнутую балку.
Schiebe die Einheit an, ihre 6L-Achse durch den Rahmen in den geraden roten Verbinder. Der lange rote Stift kommt in den hinteren doppelt gebogenen Träger.
"""))

stage(55, 55, [1, -1, -.58], """
Turn the model around. On each side of the motor, press a grey block with four pins onto the ends of the two long blue pins. Put a ball pin into the middle hole on top of each block.
Snu modellen så du ser den andre siden. Trykk på hver side av motoren en grå blokk med fire pinner på endene av de to lange blå pinnene. Sett en kulepinne i det midterste hullet på toppen av hver blokk.
Поверните модель другой стороной. С каждой стороны мотора наденьте серый блок с четырьмя штифтами на концы двух длинных синих штифтов. Вставьте шаровой штифт в среднее отверстие сверху каждого блока.
Drehe das Modell so, dass du die andere Seite siehst. Drücke auf jeder Seite des Motors einen grauen Block mit vier Stiften auf die Enden der zwei langen blauen Stifte. Stecke einen Kugelstift in das mittlere Loch oben auf jedem Block.
""")
for s in (-1, 1):
    # The pins at Z=-3 and -1 in steps 4 and 11 carry the end holes.
    # The ball pin goes into the vertical middle bore (page 55).
    way(80*s)
    put(48989, GREY, s*4, 0, -2, 'XZY')
    way(80*s, -60)
    pin(4*s, -.5, -2, 'y', 6628)

stage(56, 56, right_rear, """
Press the black link onto the two balls, one end on each. It lies across the motor.
Trykk den svarte lenken på de to kulene, én ende på hver. Den ligger på tvers over motoren.
Наденьте чёрную тягу на два шара, по одному концу на каждый. Она лежит поперёк мотора.
Drücke die schwarze Lenkstange auf die zwei Kugeln, ein Ende auf jede. Sie liegt quer über dem Motor.
""")
put(32293, BLACK, -4, -1, -2, 'Zyx')
pose([count()], y=-90)
for x in (-4, 4):
    arrow((x, -5, -2), (x, -1.7, -2))

stage(58, 59, [-.58, 1, 1, 0, 1, 0], """
Turn the model upside down.\nPush a long red pin from the front through each 15L beam into the red cross block behind it. Put a ball pin into the middle hole of the 3L beam, with the ball at the back.
Snu modellen opp ned.\nSkyv en lang rød pinne forfra gjennom hver 15L-bjelke og inn i den røde kryssblokken bak. Sett en kulepinne i det midterste hullet i 3L-bjelken, med kulen bak.
Переверните модель.\nВставьте спереди через каждую балку 15L длинный красный штифт в красный переходник за ней. Вставьте шаровой штифт в среднее отверстие балки 3L, шаром назад.
Drehe das Modell um, die Unterseite nach oben.\nSchiebe von vorn durch jeden 15L-Träger einen langen roten Stift in den roten Kreuzblock dahinter. Stecke einen Kugelstift in das mittlere Loch des 3L-Trägers, die Kugel nach hinten.
""")
way(z=80)
for s in (-1, 1):
    pin(s*5, -2, 6, 'Z', 32054)
# The ball pin of page 50. In its hole it would stop the lever before the bridge is in.
way(z=-60)
pin(0, 4, 7.5, 'z', 6628)

# Page 60, substeps 1-6, from the motor plug side. The studded axles run
# through the L beams into the cross holes of the red blocks on the motor.
hand = 1
sides = (-1, 1)
REAR = [1, -.6, -1]
above = [1, -1, -.58]
stage(60, 60, above, """
Build the rear bridge on the table. Push two tan 3L axles with stud through holes 2 and 6 of a 7L beam, up to the stud. Put black pins into holes 1 and 7 from the other side.
Bygg den bakre broen på bordet. Skyv to beige 3L-aksler med knott gjennom hull 2 og 6 i en 7L-bjelke, helt til knotten. Sett svarte pinner i hull 1 og 7 fra den andre siden.
Соберите заднюю перемычку на столе. Вставьте две бежевые оси 3L с шипом в отверстия 2 и 6 балки 7L до шипа. С другой стороны вставьте чёрные штифты в отверстия 1 и 7.
Baue die hintere Brücke auf dem Tisch. Schiebe zwei beige 3L-Achsen mit Noppe bis zur Noppe durch die Löcher 2 und 6 eines 7L-Trägers. Stecke von der anderen Seite schwarze Stifte in die Löcher 1 und 7.
""", True)
beam(7, 0, 3, -8, 'x', 'z')
way(z=-80)
for s in sides:
    pin(2*s, 3, -7, 'Z', 6587)
way(z=60)
for s in sides:
    pin(3*s, 3, -7.5, 'z')
stage(60, 60, above, """
At each end, press a small L beam onto the axle and the black pin, cross hole on the axle, short arm up.
Trykk i hver ende en liten L-bjelke på akselen og den svarte pinnen, med krysshullet på akselen og den korte armen opp.
С каждого конца наденьте маленькую Г-образную балку на ось и чёрный штифт, крестовым отверстием на ось, коротким плечом вверх.
Drücke an jedem Ende einen kleinen L-Träger auf die Achse und den schwarzen Stift, das Kreuzloch auf die Achse, den kurzen Arm nach oben.
""", MORE)
way(z=80)
for s in sides:
    put(32140, BLACK, 2*s, 3, -7, 'YZx' if s > 0 else 'YzX')
stage(60, 60, above, """
Put two black pins into each L beam from the stud side: one into the corner, one into the short arm.
Sett to svarte pinner i hver L-bjelke fra siden med knottene: én i hjørnet og én i den korte armen.
Вставьте со стороны шипов по два чёрных штифта в каждую Г-образную балку: один в угол, другой в короткое плечо.
Stecke von der Noppenseite zwei schwarze Stifte in jeden L-Träger: einen in die Ecke, einen in den kurzen Arm.
""", MORE)
way(z=-60)
for s in sides:
    for y in (2, 3):
        pin(5*s, y, -7.5, 'z')
stage(60, 60, above, """
At each end, press a T beam onto the two black pins, with its crossbar at the top. Put long blue pins, short end first, into the two outer holes of each crossbar.
Trykk i hver ende en T-bjelke på de to svarte pinnene, med tverrstykket øverst. Sett lange blå pinner, den korte enden først, i de to ytterste hullene i hvert tverrstykke.
С каждого конца наденьте Т-образную балку на два чёрных штифта, перекладиной вверх. Вставьте длинные синие штифты коротким концом в два крайних отверстия каждой перекладины.
Drücke an jedem Ende einen T-Träger auf die zwei schwarzen Stifte, den Querbalken oben. Stecke lange blaue Stifte, kurzes Ende zuerst, in die zwei äußeren Löcher jedes Querbalkens.
""", MORE)
way(z=-60)
for s in sides:
    put(60484, BLACK, 5*s, 3, -8, 'xzY')
way(z=-130)
for s in sides:
    for x in (4, 6):
        pin(s*x, 1, -9, 'Z', 6558)
stage(60, 60, above, """
At each end, press a grey 3L block onto the two blue pins, its cross hole on top.
Trykk i hver ende en grå 3L-blokk på de to blå pinnene, med krysshullet øverst.
С каждого конца наденьте серый блок 3L на два синих штифта, крестовым отверстием вверху.
Drücke an jedem Ende einen grauen 3L-Block auf die zwei blauen Stifte, das Kreuzloch oben.
""", MORE)
way(z=-70)
for s in sides:
    put(63869, GREY, 5*s, 0, -9, 'xyz')
stage(60, 60, above, """
At each end, push a 3L axle from the outside through the cross hole on top of the grey block. Push a yellow half bush onto its inner end, then a grey connector, tube first. The open cross hole of the connector stands upright.
Skyv i hver ende en 3L-aksel utenfra gjennom krysshullet øverst på den grå blokken. Skyv en gul halvbøssing på den indre enden, og så en grå kobling, med røret først. Det åpne krysshullet i koblingen står loddrett.
С каждого конца проденьте снаружи ось 3L через верхнее крестовое отверстие серого блока. Наденьте на её внутренний конец жёлтую полувтулку, затем серый соединитель трубкой вперёд. Открытое крестовое отверстие соединителя стоит вертикально.
Schiebe an jedem Ende eine 3L-Achse von außen durch das Kreuzloch oben am grauen Block. Schiebe auf ihr inneres Ende eine gelbe Halbbuchse und dann einen grauen Verbinder, das Rohr zuerst. Das offene Kreuzloch des Verbinders steht senkrecht.
""", MORE)
for s in sides:
    way(80*s)
    axle(3, 4.5*s, 0, -9)
    # The two connectors face each other, so bush and connector stay close to their seats.
    way(-15*s)
    bush(4.25*s, 0, -9, 'x', True)
    way(-30*s)
    put(32039, GREY, 3.5*s, 0, -9, 'yzx' if s > 0 else 'YzX')
stage(60, 60, above, """
Push a red 2L axle into the upright hole of each grey connector. Press a 2L beam onto each axle with its cross hole, the round hole toward the studs. Put a black pin into each round hole from above.
Skyv en rød 2L-aksel inn i det loddrette hullet i hver grå kobling. Trykk en 2L-bjelke på hver aksel med krysshullet, det runde hullet mot knottene. Sett en svart pinne i hvert runde hull ovenfra.
Вставьте красную ось 2L в вертикальное отверстие каждого серого соединителя. Наденьте на каждую ось балку 2L крестовым отверстием, круглым отверстием в сторону шипов. Вставьте сверху в каждое круглое отверстие чёрный штифт.
Schiebe eine rote 2L-Achse in das senkrechte Loch jedes grauen Verbinders. Drücke auf jede Achse einen 2L-Träger mit dem Kreuzloch, das runde Loch zu den Noppen. Stecke von oben einen schwarzen Stift in jedes runde Loch.
""", MORE)
for s in sides:
    way(y=-60)
    axle(2, 2.5*s, -.5, -9, 'y')
    way(y=-110)
    beam(2, 2.5*s, -1, -9, 'Z', 'y')
    way(y=-160)
    pin(2.5*s, -1.5, -10, 'y')
stage(60, 60, [1, -.5, -.6], """
Turn the model the right way up. Push the bridge on from behind, under the motor. Its two tan axles go into the cross holes of the two red cross blocks.
Snu modellen riktig vei opp. Skyv broen på bakfra, under motoren. De to beige akslene går inn i krysshullene i de to røde kryssblokkene.
Верните модель в нормальное положение. Наденьте перемычку сзади, под мотором. Две её бежевые оси входят в крестовые отверстия двух красных переходников.
Drehe das Modell wieder richtig herum. Schiebe die Brücke von hinten unter dem Motor an. Ihre zwei beigen Achsen kommen in die Kreuzlöcher der zwei roten Kreuzblöcke.
""")
dock(z=-130)

# Pages 61-65. The first bay joins the centre.
begin(1)


def join(page, eye, parts, side, text):
    """Pages 61 and 86: slide the bay on, with its front axle into the red sleeve."""
    stage(page, page, eye, text)
    move(parts, 130*side)


def lock(page, eye, side, texts):
    # Pages 62 and 87: the studded axle passes the round hole of the back block
    # into the cross hole of the front block. Pages 64 and 89: the long end of
    # the blue pin goes through the grey eye into the 13L centre rail.
    stage(page, page+1, eye, texts[0])
    way(z=-90)
    pin(15*side, -2, 6, 'Z', 6587)
    near(170)
    stage(page+2, page+3, [.7, 1, -1, 0, 1, 0], texts[1])
    way(80*side)
    pin(3*side, 4, 7, 'x' if side < 0 else 'X', 6558)
    near(170)


join(61, [.58, -.7, -1], first_bay, 1, """
Slide the first bay onto the side of the centre. Line up four places: 7L axle and long blue pin at the top, 3L axle and 6L axle at the bottom. Then press both parts together evenly.
Skyv det første feltet inn på siden av midtdelen. Rett inn fire steder først: 7L-akselen og den lange blå pinnen øverst, 3L-akselen og 6L-akselen nederst. Trykk så delene jevnt sammen.
Придвиньте первую секцию сбоку к центру. Сначала совместите четыре места: ось 7L и длинный синий штифт вверху, ось 3L и ось 6L внизу. Затем равномерно сожмите обе части.
Schiebe das erste Feld seitlich an die Mitte. Richte zuerst vier Stellen aus: oben die 7L-Achse und den langen blauen Stift, unten die 3L-Achse und die 6L-Achse. Drücke dann beide Teile gleichmäßig zusammen.
""")
lock(62, REAR, 1, (LOCK_AXLE, LOCK_PIN))

# Pages 66-90. The second bay goes on the other side.
begin()
second_bay = len(STEPS)+1
bay(1)
second_bay = since(second_bay)
begin(1)
RIGHT_FRONT = [-1, -.6, 1]
join(86, [-.58, -.7, 1], second_bay, -1, """
Turn the model the right way up. Slide the second bay onto the other side of the centre. As before, the 7L axle, the long blue pin, the 3L axle and the 6L axle must line up.
Snu modellen riktig vei opp. Skyv det andre feltet inn på den andre siden av midtdelen. Som før må 7L-akselen, den lange blå pinnen, 3L-akselen og 6L-akselen ligge rett.
Верните модель в нормальное положение. Придвиньте вторую секцию к центру с другой стороны. Как и раньше, ось 7L, длинный синий штифт, ось 3L и ось 6L должны совпасть с отверстиями.
Drehe das Modell wieder richtig herum. Schiebe das zweite Feld an die andere Seite der Mitte. Wie zuvor müssen die 7L-Achse, der lange blaue Stift, die 3L-Achse und die 6L-Achse fluchten.
""")
lock(87, RIGHT_FRONT, -1, (LOCK_AXLE, LOCK_PIN))

# Pages 91-95. A bracket behind each large motor carries a pair of panels.
def bracket(page, s, texts):
    """The L beam lies behind the 7L beam. The long blue pin and one black pin reach the outer
    and the inner of the three holes on the motor."""
    stage(page, page, [s, -.6, 1], texts[0], True)
    put(32140, BLACK, s*8, 1, -11, 'YZx' if s > 0 else 'YzX')
    way(z=70)
    pin(s*10, 1, -10, 'z', 6558)
    pin(s*9, 1, -10.5, 'z')
    for y in (0, 1):
        pin(s*11, y, -10.5, 'z')
    stage(page, page, [s, -1, 1], texts[1], MORE)
    way(z=80)
    put(42003, RED, s*11, 0, -10, 'xyz')
    put(41678, RED, s*11, -1, -10, 'xZy')
    way(60*s, z=80)
    axle(2, s*11, -1, -10)
    stage(page, page, [s, -1, .5], texts[2], MORE)
    way(z=80)
    beam(7, s*7, 1, -10, 'x', 'z')
    way(z=150)
    pin(s*8, 1, -9.5, 'z')
    way(z=-70)
    for x in (10.5, 11.5):
        pin(s*x, -2, -10.5, 'z')
    stage(page, page, [1, -1, -1], texts[3])
    dock(z=-110)


def panels(page, x, texts, *shift):
    stage(page, page, REAR, texts[0], True)
    put(64681, WHITE, x-.5, -3, -11, 'Yxz')
    way(60)
    for z in (-9, -7):
        pin(x, -3, z)
    way(120)
    put(64393, WHITE, x+.5, -3, -11, 'yXz')
    stage(page, page, [1, .2, -.4] if x else REAR, texts[1])
    if x:
        near(170)
    dock(*shift)


bracket(91, 1, ("""
On the table, put a long blue pin, short end first, into a small L beam, in the hole next to the corner. From the same side, put black pins into its three other round holes.
Sett på bordet en lang blå pinne, den korte enden først, i en liten L-bjelke, i hullet ved siden av hjørnet. Sett svarte pinner i de tre andre runde hullene fra samme side.
На столе вставьте длинный синий штифт коротким концом в маленькую Г-образную балку, в отверстие рядом с углом. С той же стороны вставьте чёрные штифты в три других круглых отверстия.
Stecke auf dem Tisch einen langen blauen Stift, kurzes Ende zuerst, in einen kleinen L-Träger, in das Loch neben der Ecke. Stecke von derselben Seite schwarze Stifte in die drei anderen runden Löcher.
""", FORK, BRACKET_BEAM, """
Turn the model the right way up, with the motors toward you. Push the bracket onto the large motor on the right and onto the two long blue pins of the rear bridge.
Snu modellen riktig vei opp, med motorene mot deg. Skyv festet på den store motoren til høyre og på de to lange blå pinnene på den bakre broen.
Верните модель в нормальное положение, моторами к себе. Наденьте кронштейн на правый большой мотор и на два длинных синих штифта задней перемычки.
Drehe das Modell wieder richtig herum, die Motoren zu dir. Drücke den Halter an den rechten großen Motor und auf die zwei langen blauen Stifte der hinteren Brücke.
"""))
panels(92, 11, (PANEL_PAIR, PANELS_ON), 0, 0, -100)
panels(93, 0, (PANEL_PAIR, """
Press this pair from above onto the two upright black pins at the back, beside the medium motor. The narrow end points to the centre target.
Trykk dette paret ovenfra på de to loddrette svarte pinnene bak, ved den mellomstore motoren. Den smale enden peker mot det midterste målet.
Наденьте эту пару сверху на два вертикальных чёрных штифта сзади, у среднего мотора. Узкий конец смотрит на среднюю мишень.
Drücke dieses Paar von oben auf die zwei senkrechten schwarzen Stifte hinten, am mittleren Motor. Das schmale Ende zeigt zum mittleren Ziel.
"""), 0, -90)
bracket(94, -1, ("""
Build a mirror image of the first bracket on the table. Put a long blue pin, short end first, into a small L beam, next to its corner. Put black pins into the three other round holes from the same side.
Bygg et speilbilde av det første festet på bordet. Sett en lang blå pinne, den korte enden først, i en liten L-bjelke, ved siden av hjørnet. Sett svarte pinner i de tre andre runde hullene fra samme side.
Соберите на столе зеркальное отражение первого кронштейна. Вставьте длинный синий штифт коротким концом в маленькую Г-образную балку, рядом с углом. Вставьте с той же стороны чёрные штифты в три других круглых отверстия.
Baue auf dem Tisch ein Spiegelbild des ersten Halters. Stecke einen langen blauen Stift, kurzes Ende zuerst, in einen kleinen L-Träger, neben die Ecke. Stecke von derselben Seite schwarze Stifte in die drei anderen runden Löcher.
""", FORK, BRACKET_BEAM, """
Push the bracket onto the other large motor and onto the last two long blue pins of the rear bridge.
Skyv festet på den andre store motoren og på de to siste lange blå pinnene på den bakre broen.
Наденьте кронштейн на другой большой мотор и на два последних длинных синих штифта задней перемычки.
Drücke den Halter an den anderen großen Motor und auf die letzten zwei langen blauen Stifte der hinteren Brücke.
"""))
panels(95, -11, (PANEL_PAIR, PANELS_ON), 0, 0, -100)

# Pages 96-99. The EV3 lies upside down on the table.
begin()
upside_down = [1, .6, -1, 0, 1, 0]
stage(96, 96, upside_down, """
Put two black pins into the long arm of each of two long bent beams. Use holes 2 and 6, counted from the end with the cross hole. Lay the beams as mirror images.
Sett to svarte pinner i den lange armen på hver av to lange bøyde bjelker. Bruk hull 2 og 6, talt fra enden med krysshullet. Legg bjelkene som speilbilder.
Вставьте по два чёрных штифта в длинное плечо каждой из двух длинных изогнутых балок. Используйте отверстия 2 и 6, считая от конца с крестовым отверстием. Положите балки зеркально друг к другу.
Stecke je zwei schwarze Stifte in den langen Arm von zwei langen gebogenen Trägern. Nimm die Löcher 2 und 6, vom Ende mit dem Kreuzloch gezählt. Lege die Träger spiegelbildlich hin.
""")
for s in (-1, 1):
    way()
    put(32271, BLACK, -17, 5, 3+6*s, 'zyX' if s > 0 else 'ZYX')
    way(y=-60)
    for x in (-18, -22):
        pin(x, 4.5, 3+6*s, 'y')
stage(97, 97, upside_down, """
Fit the rechargeable pack or six AA cells. Lay the EV3 screen down. Press the beams into the middle holes, bends away from USB.
Sett i batteripakken eller seks AA-batterier. Legg EV3 med skjermen ned. Trykk bjelkene i de midterste hullene, bøyene bort fra USB.
Вставьте аккумулятор или шесть батареек AA. Положите EV3 экраном вниз. Вставьте балки в средние отверстия изгибами от USB.
Setze den Akku oder sechs AA-Batterien ein. Lege den EV3 aufs Display. Drücke die Träger in die mittleren Löcher, Biegungen weg vom USB-Anschluss.
""")
way(y=-110)
put(95646, WHITE, -20, 0, 3, 'XyZ', 0)
brick = count()
# The grey block enters the rear arch of the right bay. The 5L beam goes over the long
# blue pin that stands out of its front arch.
stage(97, 98, upside_down, """
On the side with the USB socket, press a grey block into the upright holes by ports A to D. Press a 5L beam with two black pins into the level row by ports 1 to 4. Its free end points to these ports.
Trykk en grå blokk i den loddrette hullraden ved port A til D, på siden med USB-kontakten. Trykk en 5L-bjelke med to svarte pinner i den vannrette raden ved port 1 til 4. Den frie enden peker mot disse portene.
На стороне с USB-разъёмом вставьте серый блок в вертикальный ряд отверстий у портов A–D. Вставьте балку 5L с двумя чёрными штифтами в горизонтальный ряд у портов 1–4. Её свободный конец смотрит на эти порты.
Drücke auf der Seite mit der USB-Buchse einen grauen Block in die senkrechte Lochreihe bei den Anschlüssen A bis D. Drücke einen 5L-Träger mit zwei schwarzen Stiften in die waagerechte Reihe bei den Anschlüssen 1 bis 4. Sein freies Ende zeigt zu diesen Anschlüssen.
""")
way(90)
put(48989, GREY, -15, 1, -1, 'zyX')
for z in (5, 7):
    pin(-15.5, 0, z)
way(170)
beam(5, -15, 0, 7)
ev3 = since(home)
begin(1)
stage(99, 99, RIGHT_FRONT, """
Seen from the front, push the EV3 on from the right, screen up. The grey block goes into holes 4 and 6 of the rear bent beam, counted from below. The 5L beam goes onto the front long blue pin.
Skyv EV3 på fra høyre, sett forfra, med skjermen opp. Den grå blokken går i hull 4 og 6 i den bakre bøyde bjelken, talt nedenfra. 5L-bjelken går på den fremre lange blå pinnen.
Глядя спереди, наденьте EV3 справа, экраном вверх. Серый блок входит в отверстия 4 и 6 задней изогнутой балки, считая снизу. Балка 5L надевается на передний длинный синий штифт.
Schiebe den EV3, von vorn gesehen, von rechts an, Display nach oben. Der graue Block kommt in die Löcher 4 und 6 des hinteren gebogenen Trägers, von unten gezählt. Der 5L-Träger kommt auf den vorderen langen blauen Stift.
""")
move(ev3, -160)

# Pages 100-102. The four output sockets lie 28 LDU apart in the end of the EV3.
SOCKETS = [-1, -.6, -1]


def lead(page, eye, length, text, *points):
    stage(page, page, eye, text)
    CABLES[len(STEPS)] = {length: 1}
    arrow(*points)


lead(100, SOCKETS, '35 cm', """
Look at the model from behind. Plug a 35 cm cable into port A, the port nearest the targets. Plug the other end into the medium motor in the middle.
Se på modellen bakfra. Koble en 35 cm-kabel til port A, porten nærmest målene. Koble den andre enden til den mellomstore motoren i midten.
Посмотрите на модель сзади. Подключите кабель 35 см к порту A, ближайшему к мишеням. Другой конец подключите к среднему мотору в центре.
Schau das Modell von hinten an. Stecke ein 35-cm-Kabel in Anschluss A, der den Zielen am nächsten ist. Stecke das andere Ende in den mittleren Motor in der Mitte.
""", (-17.1, .9, -3.7), (-16, 4.5, -11), (-5, 5, -15), (0, 1, -14.5), (0, 0, -11.4))
lead(101, SOCKETS, '35 cm', """
Plug the second 35 cm cable into port B. Plug the other end into the large motor farthest from the EV3.
Koble den andre 35 cm-kabelen til port B. Koble den andre enden til den store motoren lengst unna EV3.
Подключите второй кабель 35 см к порту B. Другой конец подключите к большому мотору, самому дальнему от EV3.
Stecke das zweite 35-cm-Kabel in Anschluss B. Stecke das andere Ende in den großen Motor, der am weitesten vom EV3 entfernt ist.
""", (-18.5, .9, -3.7), (-16, 5, -13), (4, 5.5, -17), (9, 4, -14.5), (9, 3, -10.8))
lead(102, SOCKETS, '25 cm', """
Plug a 25 cm cable into port C and into the large motor next to the EV3. Port D stays empty. Keep all three cables behind the motors, away from the targets.
Koble en 25 cm-kabel til port C og til den store motoren ved siden av EV3. Port D er tom. Hold alle tre kablene bak motorene, unna målene.
Подключите кабель 25 см к порту C и к большому мотору рядом с EV3. Порт D остаётся пустым. Держите все три кабеля позади моторов, подальше от мишеней.
Stecke ein 25-cm-Kabel in Anschluss C und in den großen Motor neben dem EV3. Anschluss D bleibt leer. Halte alle drei Kabel hinter den Motoren, weg von den Zielen.
""", (-19.9, .9, -3.7), (-18, 5, -10), (-12, 5.5, -16), (-9, 4, -14.5), (-9, 3, -10.8))

# Pages 103-113. The IR sensor. The bent arm stands beside the grey block, which plugs into
# the free side of the brick. Two long arms clasp it and carry the 5L axle
# (x = -20.2, y = -6.6). The sensor looks along the row of targets.
begin()
ARM = [1, -.6, 1]
stage(103, 104, ARM, """
Build the sensor arm on the table. Put a blue axle pin, cross end first, into one end hole of a short bent beam. Put a black pin into hole 3, counted from this end.
Bygg sensorarmen på bordet. Sett en blå akselpinne, kryssenden først, i det ene endehullet i en kort bøyd bjelke. Sett en svart pinne i hull 3, talt fra denne enden.
Соберите кронштейн датчика на столе. Вставьте синий осевой штифт крестовым концом в крайнее отверстие короткой изогнутой балки. Вставьте чёрный штифт в отверстие 3, считая от этого конца.
Baue den Sensorarm auf dem Tisch. Stecke einen blauen Achsstift, Kreuzende zuerst, in ein Endloch eines kurzen gebogenen Trägers. Stecke einen schwarzen Stift in Loch 3, von diesem Ende gezählt.
""")
put(32348, BLACK, -25, 2, 6, 'xzY')
way(z=80)
pin(-25, 0, 6.5, 'z')
pin(-25, 2, 6.5, 'Z', 43093)
stage(105, 105, [1, -1.4, .35], """
Press a grey block with four pins onto the two pins. Push two 3L axles through the hole at the bend and the other end hole. From the far side, press a long bent beam onto both axles, holes 1 and 4.
Trykk en grå blokk med fire pinner på de to pinnene. Skyv to 3L-aksler gjennom hullet ved bøyen og det andre endehullet. Trykk en lang bøyd bjelke på begge akslene fra baksiden, hull 1 og 4.
Наденьте серый блок с четырьмя штифтами на два штифта. Проденьте две оси 3L через отверстие на изгибе и через другое крайнее отверстие. С обратной стороны наденьте на обе оси длинную изогнутую балку, отверстия 1 и 4.
Drücke einen grauen Block mit vier Stiften auf die zwei Stifte. Schiebe zwei 3L-Achsen durch das Loch am Knick und das andere Endloch. Drücke von der Rückseite einen langen gebogenen Träger auf beide Achsen, Löcher 1 und 4.
""")
way(z=60)
put(48989, GREY, -25, 1, 7, 'zyX')
way(z=100)
for k in (0, 3):
    # Turned with the slope, so that the cross fits the sloping arm ends.
    put(4519, GREY, -25+.8*k, -1-.6*k, 6, (0,.8,.6,0,-.6,.8,1,0,0))
# The 4:3 slope of these arms keeps both ends upright.
way(z=-90)
put(32271, BLACK, -25, -1, 5, (-.6,0,.8,-.8,0,-.6,0,-1,0))
stage(106, 106, [1, -1, .58], """
Push a 5L axle through the top end hole of the long bent beam. Slide a small L beam onto it from the far side, by its cross hole. Put two black pins into the corner and the short arm of the L beam.
Skyv en 5L-aksel gjennom det øverste endehullet i den lange bøyde bjelken. Skyv en liten L-bjelke på fra baksiden, med krysshullet. Sett to svarte pinner i hjørnet og den korte armen på L-bjelken.
Проденьте ось 5L через верхнее крайнее отверстие длинной изогнутой балки. С обратной стороны наденьте на неё маленькую Г-образную балку крестовым отверстием. Вставьте два чёрных штифта в угол и короткое плечо Г-образной балки.
Schiebe eine 5L-Achse durch das obere Endloch des langen gebogenen Trägers. Schiebe von der Rückseite einen kleinen L-Träger mit dem Kreuzloch darauf. Stecke zwei schwarze Stifte in die Ecke und den kurzen Arm des L-Trägers.
""")
way(z=90)
axle(5, -20.2, -6.6, 6, 'z')
way(z=-60)
put(32140, BLACK, -20.2, -6.6, 4, 'xzY')
way(z=-120)
for x in (-20.2, -19.2):
    pin(x, -9.6, 3.5, 'z')
stage(107, 107, ARM, """
Press a curved white panel onto the two black pins from the far side. There are two, and they are mirror images: take the one in the picture.
Trykk et buet hvitt panel på de to svarte pinnene fra baksiden. Det finnes to, og de er speilbilder: Ta det på bildet.
С обратной стороны наденьте на два чёрных штифта изогнутую белую панель. Таких панелей две, они зеркальны: возьмите ту, что на рисунке.
Drücke von der Rückseite eine gewölbte weiße Verkleidung auf die zwei schwarzen Stifte. Es gibt zwei, sie sind spiegelbildlich: Nimm die auf dem Bild.
""")
way(z=-90)
put(61070, WHITE, -20.2, -9.6, 3, 'Zyx')
stage(108, 108, [1, -.5, -.6], """
Plug a 25 cm cable into the infrared sensor first. Slide its middle hole onto the 5L axle. The black front faces the way the arm leans.
Koble først en 25 cm-kabel til IR-sensoren. Skyv det midterste hullet inn på 5L-akselen. Den svarte fronten vender dit armen heller.
Сначала подключите кабель 25 см к ИК-датчику. Наденьте датчик средним отверстием на ось 5L. Чёрная сторона смотрит туда, куда наклонён кронштейн.
Stecke zuerst ein 25-cm-Kabel in den Infrarotsensor. Schiebe das mittlere Loch auf die 5L-Achse. Die schwarze Vorderseite zeigt in die Richtung, in die sich der Arm neigt.
""")
way(z=140)
put(95654, WHITE, -20.2, -6.6, 6, 'zyX', 0)
stage(109, 109, [1, -1, 1], """
Press the second long bent beam onto the two 3L axles and the 5L axle. The sensor now sits between the two beams.
Trykk den andre lange bøyde bjelken på de to 3L-akslene og 5L-akselen. Sensoren sitter nå mellom de to bjelkene.
Наденьте вторую длинную изогнутую балку на две оси 3L и ось 5L. Теперь датчик находится между двумя балками.
Drücke den zweiten langen gebogenen Träger auf die zwei 3L-Achsen und die 5L-Achse. Der Sensor sitzt jetzt zwischen den zwei Trägern.
""")
way(z=90)
put(32271, BLACK, -25, -1, 7, (-.6,0,.8,-.8,0,-.6,0,-1,0))
stage(110, 110, ARM, """
Put two black pins into the corner and the short arm of a small L beam. Press the second curved panel onto them, the mirror image of the first. Slide the L beam onto the 5L axle by its cross hole.
Sett to svarte pinner i hjørnet og den korte armen på en liten L-bjelke. Trykk det andre buede panelet på dem, speilbildet av det første. Skyv L-bjelken inn på 5L-akselen med krysshullet.
Вставьте два чёрных штифта в угол и короткое плечо маленькой Г-образной балки. Наденьте на них вторую изогнутую панель, зеркальную первой. Наденьте Г-образную балку на ось 5L крестовым отверстием.
Stecke zwei schwarze Stifte in die Ecke und den kurzen Arm eines kleinen L-Trägers. Drücke die zweite gewölbte Verkleidung darauf, das Spiegelbild der ersten. Schiebe den L-Träger mit dem Kreuzloch auf die 5L-Achse.
""")
way(z=70)
put(32140, BLACK, -20.2, -6.6, 8, 'xzY')
way(z=110)
for x in (-20.2, -19.2):
    pin(x, -9.6, 8.5, 'z')
way(z=240)
put(61071, WHITE, -20.2, -9.6, 9, 'Zyx')
SIDE = [-1, -.6, -1]
stage(111, 111, SIDE, """
On the table, put black pins into holes 5 and 7 of a 7L beam. Turn the beam around and put a black pin into hole 1, counted from the same end.
Sett på bordet svarte pinner i hull 5 og 7 i en 7L-bjelke. Snu bjelken, og sett en svart pinne i hull 1, talt fra samme ende.
На столе вставьте чёрные штифты в отверстия 5 и 7 балки 7L. Поверните балку другой стороной и вставьте чёрный штифт в отверстие 1, считая от того же конца.
Stecke auf dem Tisch schwarze Stifte in die Löcher 5 und 7 eines 7L-Trägers. Drehe den Träger um und stecke einen schwarzen Stift in Loch 1, vom selben Ende gezählt.
""", True)
beam(7, -25, 2, 2)
way(60)
pin(-24.5, 2, -1)
way(-60)
for z in (3, 5):
    pin(-25.5, 2, z)
stage(111, 111, SIDE, """
Press the long arm of an L beam onto the two pins, with its holes 3 and 5. The corner is hole 1 and sticks out past the 7L beam. Put black pins into holes 2 and 4.
Trykk den lange armen på en L-bjelke på de to pinnene, med hull 3 og 5. Hjørnet er hull 1 og stikker ut forbi 7L-bjelken. Sett svarte pinner i hull 2 og 4.
Наденьте Г-образную балку длинным плечом на два штифта, отверстиями 3 и 5. Угол у отверстия 1 выступает за балку 7L. Вставьте чёрные штифты в отверстия 2 и 4.
Drücke den langen Arm eines L-Trägers mit den Löchern 3 und 5 auf die zwei Stifte. Die Ecke ist Loch 1 und steht über den 7L-Träger hinaus. Stecke schwarze Stifte in die Löcher 2 und 4.
""", MORE)
way(-70)
put(32526, BLACK, -26, 2, 3, (0,1,0,-1,0,0,0,0,1))
way(-130)
for z in (4, 6):
    pin(-26.5, 2, z)
stage(111, 111, SIDE, """
Press the corner and the short arm of the L beam onto the two free pins of the grey block.
Trykk hjørnet og den korte armen på L-bjelken på de to ledige pinnene på den grå blokken.
Наденьте угол и короткое плечо Г-образной балки на два свободных штифта серого блока.
Drücke die Ecke und den kurzen Arm des L-Trägers auf die zwei freien Stifte des grauen Blocks.
""")
dock(-110)
stage(112, 112, [-.5, .22, .97], """
Check that the cable comes down between the two white panels. Run it along the arm and leave the plug free.
Sjekk at kabelen går ned mellom de to hvite panelene. Før den langs armen og la pluggen være løs.
Проверьте, что кабель спускается между белыми панелями. Проведите его вдоль кронштейна и оставьте штекер свободным.
Prüfe, ob das Kabel zwischen den weißen Verkleidungen nach unten läuft. Führe es am Arm entlang und lass den Stecker frei.
""")
CABLES[154] = {'25 cm': 1}
sensor = since(home)
begin(1)
stage(113, 113, [-1, -1, 1], """
Press the arm onto the free side of the EV3. The grey block goes into the upright holes by ports 1 to 4, the black pin into the lowest upright hole by ports A to D. The sensor looks along the row of targets.
Trykk armen på den frie siden av EV3. Den grå blokken går i den loddrette hullraden ved port 1 til 4, den svarte pinnen i det nederste hullet i den loddrette raden ved port A til D. Sensoren ser langs rekken av mål.
Наденьте кронштейн датчика на свободную сторону EV3. Серый блок входит в вертикальный ряд отверстий у портов 1–4, чёрный штифт входит в нижнее отверстие вертикального ряда у портов A–D. Датчик смотрит вдоль ряда мишеней.
Drücke den Arm an die freie Seite des EV3. Der graue Block kommt in die senkrechten Löcher bei den Anschlüssen 1 bis 4, der schwarze Stift ins unterste Loch der senkrechten Reihe bei A bis D. Der Sensor blickt die Reihe der Ziele entlang.
""")
move(sensor, -130)
stage(113, 113, RIGHT_FRONT, """
Plug the free end of the infrared sensor cable into port 4, the port nearest the arm.
Koble den frie enden av kabelen fra IR-sensoren til port 4, porten nærmest armen.
Подключите свободный конец кабеля инфракрасного датчика к порту 4, ближайшему к кронштейну.
Stecke das freie Ende des Kabels vom Infrarotsensor in Anschluss 4, der dem Arm am nächsten ist.
""")
near(130)
move([*sensor, brick])
arrow((-26, -1, 10.5), (-24.5, 1.5, 13), (-23, 1.3, 11.5), (-22.9, .9, 9.8))

# Pages 114-123. The stand for the mallet with the touch sensor.
begin()
Z0 = 2
back = Z0+4.8
FOOT = [-1, -.6, 1]
stage(114, 115, FOOT, """
Build the stand on the table. Push 3L axles into both end holes of a long bent beam. Press a grey block with four pins into holes 2 and 4 of its long arm, counted from the end.
Bygg stativet på bordet. Skyv 3L-aksler inn i begge endehullene i en lang bøyd bjelke. Trykk en grå blokk med fire pinner i hull 2 og 4 i den lange armen, talt fra enden.
Соберите стойку на столе. Вставьте оси 3L в оба крайних отверстия длинной изогнутой балки. Вставьте серый блок с четырьмя штифтами в отверстия 2 и 4 её длинного плеча, считая от конца.
Baue den Ständer auf dem Tisch. Schiebe 3L-Achsen in beide Endlöcher eines langen gebogenen Trägers. Drücke einen grauen Block mit vier Stiften in die Löcher 2 und 4 seines langen Arms, vom Ende gezählt.
""")
put(32271, BLACK, -27, 2, Z0, 'Yxz')
way(-70)
put(48989, GREY, -28, 2, Z0+2, 'yzx')
axle(3, -28, 2, Z0)
put(4519, GREY, -28, .4, Z0+7.2, (1,0,0,0,-.6,.8,0,-.8,-.6))
stage(116, 116, FOOT, """
Press the end hole of the short arm of a second long bent beam onto the axle beside the grey block. Its long arm slopes up over the foot. Push a 3L axle into its top end hole.
Trykk endehullet i den korte armen på en ny lang bøyd bjelke på akselen ved den grå blokken. Den lange armen skrår oppover, over foten. Skyv en 3L-aksel inn i det øverste endehullet.
Наденьте вторую длинную изогнутую балку крайним отверстием короткого плеча на ось у серого блока. Её длинное плечо идёт наклонно вверх над опорой. Вставьте ось 3L в её верхнее крайнее отверстие.
Drücke das Endloch des kurzen Arms eines zweiten langen gebogenen Trägers auf die Achse beim grauen Block. Sein langer Arm zeigt schräg nach oben über den Fuß. Schiebe eine 3L-Achse in sein oberes Endloch.
""")
way(-70)
put(32271, BLACK, -28, -3.6, back, (0,1,0,.8,0,.6,.6,0,-.8))
way(-130)
put(4519, GREY, -28, -3.6, Z0+4.8, (1,0,0,0,.8,-.6,0,.6,.8))
stage(117, 117, [-.2, -1.2, 1], """
Press a third long bent beam onto the upper axle with the hole at its bend, long arm straight up. Push a 3L axle through its lower end hole and hole 3 of the sloping beam.
Trykk en tredje lang bøyd bjelke på den øvre akselen med hullet ved bøyen, den lange armen rett opp. Skyv en 3L-aksel gjennom det nedre endehullet og hull 3 i den skrå bjelken.
Наденьте третью длинную изогнутую балку на верхнюю ось отверстием на изгибе, длинным плечом прямо вверх. Проденьте ось 3L через её нижнее крайнее отверстие и отверстие 3 наклонной балки.
Drücke einen dritten langen gebogenen Träger mit dem Loch am Knick auf die obere Achse, den langen Arm gerade nach oben. Schiebe eine 3L-Achse durch sein unteres Endloch und Loch 3 des schrägen Trägers.
""")
way(70)
put(32271, BLACK, -27, -9.6, back, 'ZXy')
way(-70)
put(4519, GREY, -28, -2.4, Z0+3.2, (1,0,0,0,.8,-.6,0,.6,.8))
BACK = [-.58, -.9, -1]
stage(118, 118, BACK, """
On the table, join the two medium white panels with two black pins. The pins go into the two outer holes of the row of three.
Fest på bordet de to mellomstore hvite panelene sammen med to svarte pinner. Pinnene går i de to ytterste hullene i raden på tre.
На столе соедините две средние белые панели двумя чёрными штифтами. Штифты вставляются в два крайних отверстия ряда из трёх.
Verbinde auf dem Tisch die zwei mittleren weißen Verkleidungen mit zwei schwarzen Stiften. Die Stifte kommen in die zwei äußeren Löcher der Dreierreihe.
""", True)
put(64683, WHITE, -28.5, -8.6, back+2, 'zxy')
way(60)
for y in (-6.6, -4.6):
    pin(-28, y, back+2)
way(130)
put(64391, WHITE, -27.5, -8.6, back+2, 'ZXy')
stage(118, 118, BACK, """
Push a long tan pin halfway through the rear end hole of each panel. Press a red double block onto the pins from above and another from below. Push a 3L axle through the cross hole of each red block.
Skyv en lang beige pinne halvveis gjennom det bakre endehullet i hvert panel. Trykk en rød dobbeltblokk på pinnene ovenfra og en til nedenfra. Skyv en 3L-aksel gjennom krysshullet i hver røde blokk.
Проденьте длинный бежевый штифт до половины через заднее крайнее отверстие каждой панели. Наденьте на штифты красный двойной блок сверху и ещё один снизу. Проденьте ось 3L через крестовое отверстие каждого красного блока.
Schiebe je einen langen beigen Stift zur Hälfte durch das hintere Endloch jeder Verkleidung. Drücke einen roten Doppelblock von oben auf die Stifte und einen weiteren von unten. Schiebe eine 3L-Achse durch das Kreuzloch jedes roten Blocks.
""", MORE)
way(y=-60)
for x in (-28.5, -27.5):
    pin(x, -8.6, back+1, 'y', '32556a')
for y, shift in ((-9.6, -120), (-7.6, 60)):
    way(y=shift)
    put(32291, RED, -28, y, back, 'Xzy', 0)
    way(-90, shift)
    axle(3, -28, y, back)
stage(118, 118, BACK, """
Push a blue axle pin, round end first, into the front end hole of each panel. Push a white tooth onto each pin. The tips point outward and lie along the panels.
Skyv en blå akselpinne, den runde enden først, inn i det fremre endehullet i hvert panel. Skyv en hvit tann på hver pinne. Spissene peker utover og ligger langs panelene.
Вставьте синий осевой штифт круглым концом в переднее крайнее отверстие каждой панели. Наденьте на каждый штифт белый зуб. Острия смотрят наружу и лежат вдоль панелей.
Schiebe einen blauen Achsstift, rundes Ende zuerst, in das vordere Endloch jeder Verkleidung. Schiebe auf jeden Stift einen weißen Zahn. Die Spitzen zeigen nach außen und liegen an den Verkleidungen an.
""", MORE)
# The teeth lie back along the curved rims of the panels (pages 118 and 122).
for s in (-1, 1):
    sn, cs = -s*sin(radians(64)), cos(radians(64))
    way(y=-60)
    put(43093, BLUE, -28+.5*s, -9.1, back+2, (0,-sn,cs,-1,0,0,0,-cs,-sn))
    way(y=-110)
    put(41669, WHITE, -28+.5*s, -9.6, back+2, (cs,0,sn,0,1,0,-sn,0,cs))
stage(118, 118, BACK, """
Push the two 3L axles of the panel unit into the upright beam, into holes 1 and 3 from the top. The panels point down.
Skyv de to 3L-akslene på panelenheten inn i den loddrette bjelken, i hull 1 og 3 ovenfra. Panelene peker ned.
Вставьте две оси 3L узла с панелями в вертикальную балку, в отверстия 1 и 3 сверху. Панели смотрят вниз.
Schiebe die zwei 3L-Achsen der Verkleidungseinheit in den senkrechten Träger, in die Löcher 1 und 3 von oben. Die Verkleidungen zeigen nach unten.
""")
dock(-110)
stage(119, 119, BACK, """
Press a fourth long bent beam onto the four axle ends. It mirrors the upright beam on the other side.
Trykk en fjerde lang bøyd bjelke på de fire akselendene. Den ligger likt med den loddrette bjelken på den andre siden.
Наденьте четвёртую длинную изогнутую балку на четыре конца осей. Она расположена так же, как вертикальная балка с другой стороны.
Drücke einen vierten langen gebogenen Träger auf die vier Achsenden. Er liegt genau wie der senkrechte Träger auf der anderen Seite.
""")
way(-80)
put(32271, BLACK, -29, -9.6, back, 'ZXy')
stage(120, 120, [-1, -1, 1], """
Turn the stand around. Slide the touch sensor onto the free axle at the front of the foot, by its middle hole. The red button points up and forward.
Snu stativet. Skyv trykksensoren inn på den ledige akselen foran på foten, med det midterste hullet. Den røde knappen peker opp og fremover.
Поверните стойку другой стороной. Наденьте датчик касания средним отверстием на свободную ось спереди опоры. Красная кнопка смотрит вверх и вперёд.
Drehe den Ständer um. Schiebe den Berührungssensor mit dem mittleren Loch auf die freie Achse vorn am Fuß. Der rote Taster zeigt nach oben und vorn.
""")
way(-90)
put(95648, WHITE, -28, .4, Z0+7.2, (1,0,0,0,-.6,.8,0,-.8,-.6), 0)
lead(120, [-1, .5, -.3], '25 cm', """
From below, plug a 25 cm cable into the touch sensor. Loop it forward under the sensor, clear of the foot and the stack of beams. Leave the other end free.
Sett en 25 cm-kabel i trykksensoren nedenfra. Legg en løkke fremover under sensoren, utenom foten og stabelen med bjelker. La den andre enden være løs.
Снизу подключите кабель 25 см к датчику касания. Выведите петлю вперёд под датчиком, в обход опоры и стопки балок. Оставьте второй конец свободным.
Stecke von unten ein 25-cm-Kabel in den Berührungssensor. Lege eine Schlaufe unter dem Sensor nach vorne, am Fuß und am Trägerstapel vorbei. Lass das andere Ende frei.
""", (-28, 6, 1), (-28, 6, 6), (-28, 4.4, 9.2), (-28, 3, 10.2))
stage(121, 121, FOOT, """
Close the foot with the last long bent beam. It goes onto the two axle ends and the two pins of the grey block. Do not pinch the cable.
Lukk foten med den siste lange bøyde bjelken. Den går på de to akselendene og de to pinnene på den grå blokken. Ikke klem kabelen.
Закройте опору последней длинной изогнутой балкой. Она надевается на два конца осей и два штифта серого блока. Не зажмите кабель.
Schließe den Fuß mit dem letzten langen gebogenen Träger. Er kommt auf die zwei Achsenden und die zwei Stifte des grauen Blocks. Klemme das Kabel nicht ein.
""")
way(-90)
put(32271, BLACK, -29, 2, Z0, 'Yxz')
stage(122, 122, [1, -.4, .5, 0, 0, 1], """
On the table, put long blue pins, short end first, into the two end holes of a 5L beam. Press two more 5L beams onto them. Put black pins into holes 2 and 4 from the free side.
Sett på bordet lange blå pinner, den korte enden først, i de to endehullene i en 5L-bjelke. Trykk to 5L-bjelker til på dem. Sett svarte pinner i hull 2 og 4 fra den frie siden.
На столе вставьте длинные синие штифты коротким концом в два крайних отверстия балки 5L. Наденьте на них ещё две балки 5L. Вставьте чёрные штифты в отверстия 2 и 4 со свободной стороны.
Stecke auf dem Tisch lange blaue Stifte, kurzes Ende zuerst, in die zwei Endlöcher eines 5L-Trägers. Drücke zwei weitere 5L-Träger darauf. Stecke schwarze Stifte von der freien Seite in die Löcher 2 und 4.
""", True)
way(y=60)
for z in (Z0, Z0+4):
    pin(-28, 4, z, 'Y', 6558)
way(y=100)
beam(5, -28, 5, Z0+2, 'z', 'y')
way()
for y in (4, 3):
    beam(5, -28, y, Z0+2, 'z', 'y')
way(y=-60)
for z in (Z0+1, Z0+3):
    pin(-28, 2.5, z, 'y')
stage(122, 122, [-1, .6, 1, 0, -1, 0], """
Look at the stand from below. Push the two black pins of the stack into the two round holes of the grey block in the foot.
Se på stativet nedenfra. Skyv de to svarte pinnene på stabelen inn i de to runde hullene i den grå blokken i foten.
Посмотрите на стойку снизу. Вставьте два чёрных штифта стопки в два круглых отверстия серого блока в опоре.
Schau den Ständer von unten an. Drücke die zwei schwarzen Stifte des Stapels in die zwei runden Löcher des grauen Blocks im Fuß.
""")
dock(y=80)
stand = since(home)
begin(1)
stage(123, 123, [-.58, -.7, 1], """
Push the stand onto the two black pins of the L beam beside the EV3. They go into holes 3 and 5 of the long arm of the foot, counted from the back.
Skyv stativet på de to svarte pinnene på L-bjelken ved siden av EV3. De går i hull 3 og 5 i den lange armen på foten, talt bakfra.
Наденьте стойку на два чёрных штифта Г-образной балки рядом с EV3. Они входят в отверстия 3 и 5 длинного плеча опоры, считая сзади.
Drücke den Ständer auf die zwei schwarzen Stifte des L-Trägers neben dem EV3. Sie kommen in die Löcher 3 und 5 des langen Arms des Fußes, von hinten gezählt.
""")
move(stand, -130)
stage(123, 123, [-1, -.6, 1.2], """
Plug the free end of the touch sensor cable into port 1, the port nearest the targets. Move each lever by hand: every target must rise and fall freely, with no cable in its way.
Koble den frie enden av kabelen fra trykksensoren til port 1, porten nærmest målene. Beveg hver vippearm for hånd: Alle målene må gå fritt opp og ned, uten kabler i veien.
Подключите свободный конец кабеля датчика касания к порту 1, ближайшему к мишеням. Подвигайте рукой каждый рычаг: все мишени должны свободно подниматься и опускаться, кабели не должны мешать.
Stecke das freie Ende des Kabels vom Berührungssensor in Anschluss 1, der den Zielen am nächsten ist. Bewege jeden Hebel von Hand: Alle Ziele müssen frei auf und ab gehen, ohne dass ein Kabel im Weg ist.
""")
near(130)
move([*stand, brick])
arrow((-28, 3, 12), (-22, 3, 14), (-17.5, 1.7, 12), (-17.2, .9, 9.8))

MARKS = True

# Complementary views of the receiving holes and exposed pin ends.
from assembly import again, section
CLOSE, SECTIONS = {}, {}
again(globals(), 4, [0.35, -0.57, 0.74], close=65)
again(globals(), 6, [-0.67, -0.57, 0.47], close=65)
again(globals(), 9, [0.33, -0.88, 0.33], close=65)
again(globals(), 13, [-0.39, -0.37, -0.84], close=65)
again(globals(), 16, [-0.28, -0.74, 0.61], close=65)
again(globals(), 19, [-0.58, -0.57, 0.58], close=65)
again(globals(), 25, [-0.39, 0.37, -0.84], close=65)
again(globals(), 31, [-0.58, -0.57, -0.58], close=65)
again(globals(), 33, [-0.39, 0.37, -0.84], close=65)
again(globals(), 38, [0.38, -0.88, -0.27], close=75)
POSE["38a"] = POSE["38"]
again(globals(), 40, [0.33, 0.62, 0.71], close=65)
again(globals(), 41, [-0.39, 0.37, 0.84], close=65)
again(globals(), 43, [-0.47, -0.57, 0.67], close=65)
again(globals(), 44, [0.35, -0.57, 0.74], close=65)
again(globals(), 52, [-0.33, -0.88, 0.33], close=65)
again(globals(), 55, [-0.58, -0.57, 0.58], close=65)
again(globals(), 61, [-0.39, -0.37, -0.84], close=65)
again(globals(), 69, [-0.35, -0.57, 0.74], close=65)
again(globals(), 76, [-0.35, -0.57, -0.74], close=65)
again(globals(), 82, [0.35, -0.57, 0.74], close=65)
again(globals(), 83, [-0.38, -0.74, -0.55], close=65)
again(globals(), 57, [0.71, 0.62, 0.33], close=65)
again(globals(), 85, [0.15, 0.82, -0.55], close=65)
again(globals(), 93, [0.84, 0.37, -0.39], close=65)
again(globals(), 94, [-0.38, -0.88, -0.27], close=65)
again(globals(), 100, [-0.35, -0.57, 0.74], close=65)
again(globals(), 102, [0.67, -0.57, 0.47], close=65)
again(globals(), 105, [-0.33, -0.88, 0.33], close=65)
again(globals(), 110, [0.35, -0.57, -0.74], close=65)
# Isolate the receiving block. Its transverse pins hide the end of the arrow.
again(globals(), 111, [.59, -.57, -.74], close=65)
eye, _, first, last = DETAILS[111][0]
DETAILS[111][0] = (eye, [290], first, last)
again(globals(), 112, [0.28, -0.74, 0.61], close=65)
again(globals(), 115, [0.58, -0.57, 0.58], close=65)
again(globals(), 121, [0.39, 0.37, -0.84], close=65)
again(globals(), 126, [0.38, -0.74, 0.55], close=65)
again(globals(), 126, [-0.47, -0.74, 0.47], close=65)
again(globals(), 131, [0.38, -0.74, 0.55], close=65)
again(globals(), 132, [0.07, -0.57, -0.82], close=65)
again(globals(), 136, [0.66, 0.37, -0.66], close=65)
again(globals(), 139, [-0.38, -0.74, 0.55], close=65)
again(globals(), 146, [-0.35, -0.57, 0.74], close=65)
again(globals(), 151, [0.74, -0.57, 0.35], close=65)
again(globals(), 153, [0.74, -0.57, -0.35], close=65)
again(globals(), 154, [0.7, -0.17, -0.7], close=65)
again(globals(), 155, [0.28, -0.74, 0.61], close=65)
again(globals(), 165, [-0.38, -0.74, 0.55], close=65)
again(globals(), 176, [0.35, -0.57, 0.74], close=65)
section(SECTIONS, 2, 1, 2, 6, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 3, 1, 2, 6, 7, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 6, 1, 2, 6, 7, 16, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 12, 1, 2, 6, 7, 16, 29, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 8, 23, 7, 10, 21, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 10, 23, 7, 10, 21, 25, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 11, 23, 7, 10, 21, 25, 26, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 67, 183, 180, 182, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 68, 183, 180, 182, 186, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 94, 23, 7, 10, 21, 25, 26, 181, 186, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 18, 42, 40, 43, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 25, 42, 40, 43, 58, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 94, 42, 40, 43, 58, 208, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 20, 47, 48, 50, 51, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 22, 47, 46, 48, 50, 51, 52, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 32, 82, 81, 83, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 35, 82, 81, 83, 91, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 34, 89, 86, 88, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 36, 93, 94, 96, eye=[0, 0, -1.0], width=64)
section(SECTIONS, 37, 93, 94, 96, 97, 99, eye=[0, 0, -1.0], width=64)
section(SECTIONS, 38, 93, 72, 73, 74, 94, 96, 97, 99, 100, 101, 102, 103, eye=[0, 0, -1.0], width=64)
section(SECTIONS, 39, 105, 104, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 41, 105, 104, 116, 118, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 45, 129, 104, 127, 130, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 94, 136, 28, 135, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 48, 136, 135, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 49, 137, 138, 139, 140, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 51, 137, 120, 138, 139, 140, 141, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 53, 150, 146, 151, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 78, 150, 146, 151, 210, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 80, 217, 214, 216, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 81, 217, 214, 216, 220, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 82, 150, 146, 151, 210, 214, 218, 220, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 55, 153, 133, 146, 152, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 54, 153, 146, 152, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 69, 183, 146, 179, 180, 182, 186, 187, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 70, 188, 189, 191, 192, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 72, 188, 187, 189, 191, 192, 193, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 126, 213, 212, 289, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 86, 230, 229, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 93, 230, 108, 229, 234, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 87, 230, 229, 234, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 91, 248, 246, 249, 250, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 92, 254, 250, 255, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 95, 260, 59, 60, 157, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 98, 262, 263, 267, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 99, 262, 263, 267, 268, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 102, 262, 263, 267, 268, 277, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 108, 262, 263, 267, 268, 277, 290, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 104, 284, 268, 271, 282, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 126, 284, 215, 220, 268, 271, 282, 286, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 106, 284, 268, 271, 282, 286, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 113, 303, 301, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 114, 303, 301, 304, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 120, 316, 314, 317, 318, 319, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 126, 303, 209, 301, 304, 319, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 116, 308, 309, 311, 312, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 118, 308, 307, 309, 311, 312, 313, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 127, 332, 158, 320, 321, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 130, 341, 339, 340, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 138, 361, 359, 360, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 151, 385, 381, 387, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 155, 385, 381, 387, 394, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 152, 388, 387, 389, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 154, 388, 387, 389, 393, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 156, 388, 387, 389, 393, 394, 395, eye=[-1.0, 0, 0], width=64)
section(SECTIONS, 164, 408, 406, 410, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 173, 408, 406, 410, 430, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 171, 409, 406, 429, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 165, 411, 410, 412, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 170, 411, 410, 412, 428, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 169, 421, 412, 420, eye=[0, -1.0, 0], width=64)
section(SECTIONS, 167, 421, 420, eye=[0, -1.0, 0], width=64)
def wire(device, cm, step, points):
    return dict(brick=376, device=device, cm=cm, ways=[
        (step, dict(ends='device brick', points=points))])

LEADS = {
    'A': wire(104, 35, 147, [(0,-2,-236),(0,-2,-288),(-38,-34,-340),(-180,-44,-354),(-300,-36,-328),(-343,18,-202),(-343,18,-84)]),
    'B': wire(16, 35, 148, [(180,59,-224),(180,59,-260),(138,48,-313),(-95,27,-338),(-312,29,-306),(-371,18,-158),(-371,18,-84)]),
    'C': wire(277, 25, 149, [(-180,59,-224),(-180,59,-268),(-219,73,-320),(-328,83,-313),(-398,65,-232),(-399,18,-136),(-399,18,-84)]),
    '4': wire(393, 25, 162, [(-438,-178,120),(-440,-178,120),(-447,-170,120),(-464,-128,143),
                             (-480,-86,197),(-487,-43,277),(-466,1,311),(-457,18,266),(-457,18,204)]),
    '1': wire(429, 25, 177, [(-560,63,200),(-560,71,194),(-560,89,190),(-560,99,195),
                             (-550,98,229),(-485,71,324),(-399,60,356),(-343,18,276),(-343,18,204)]),
}
# Fold immediately below the curved white panels. The sensor end goes in first.
LEADS['4']['ways'][0][1]['fold'] = True
for port, first in [('4', 155), ('1', 172)]:
    ways = LEADS[port]['ways']
    ways.insert(0, (first, dict(ways[0][1], ends='device')))
for n in (147, 148, 149, 160, 162, 172, 177):
    ARROWS.pop(str(n), None)

EXTRA = [(178, ['Change the batteries', 'Bytt batterier', 'Замена батареек', 'Batterien wechseln'])]
OFF = {178, 179}
GONE = [(179, 179, [373, 374, 375])]
LID = {'179': (brick, 90)}
stage(123, 123, [-.55, 1, .95], """
Switch off the EV3. Lift the robot at the EV3 end. Pull off the bent beam under ports 1 to 4 with both pins.
Slå av EV3. Løft roboten i enden med EV3. Trekk av den bøyde bjelken under port 1 til 4 med begge pinnene.
Выключите EV3. Приподнимите робота со стороны EV3. Снимите изогнутую балку под портами 1–4 вместе с двумя штифтами.
Schalte den EV3 aus. Hebe den Roboter am Ende mit dem EV3 an. Ziehe den gebogenen Träger unter den Anschlüssen 1 bis 4 mit beiden Stiften ab.
""")
move([373, 374, 375], y=85)
near(100)
stage(123, 123, [0.4, 1, 0.65], """
Lift the lid and change all six AA cells. Close the lid. Press the beam back into the same holes.
Løft lokket og bytt alle seks AA-batteriene. Lukk lokket. Trykk bjelken tilbake i de samme hullene.
Снимите крышку и замените все шесть батареек AA. Закройте крышку. Вставьте балку в те же отверстия.
Öffne den Deckel und wechsle alle sechs AA-Batterien. Schließe den Deckel. Drücke den Träger wieder in dieselben Löcher.
""")
move([brick])
near(105)


# The plug needs more room than the slot between the curved panels.
# Carry the loose end with the sensor while sliding it onto the axle.
loose = LEADS['4']['ways'][0][1]
LEADS['4']['ways'].insert(0, (154, dict(loose, away=True,
    points=[(x, y, z+140) for x, y, z in loose['points']])))
DETAILS[154].append(([-.5, .22, .97], [], 392, 393))
PULL['154b'] = [([393], (0, 0, 140))]
