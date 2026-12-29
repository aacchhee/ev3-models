"""Laurens Valk's RAC3 TRUCK. Steering output at (0,0,0), forward is -Z."""
import sys
from contextlib import contextmanager
from pathlib import Path
from math import cos, sin, radians
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import again, basis, detail, part, section

STEPS = []
MARKS = True  # A green ring or cross on every hole that takes a part.
EYE = [.78, -.52, -1]
COVER = [-.78, -.52, -1]  # The side with the motor cables.
FOCUS, DETAILS, PARKED, PULL, ARROWS, ZOOM, CLOSE, CABLES, SECTIONS, POSE = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}  # See bonus.py.
SITE = dict(title='RAC3 TRUCK', designer='Laurens Valk', cables={'25 cm': 4}, ports={
    'A': ['medium motor, steering', 'mellomstor motor, styring', 'средний мотор, рулевое управление', 'mittlerer Motor, Lenkung'],
    'B': ['left drive motor seen from behind', 'venstre drivmotor sett bakfra', 'левый приводной мотор, если смотреть сзади', 'linker Antriebsmotor von hinten gesehen'],
    'C': ['right drive motor seen from behind', 'høyre drivmotor sett bakfra', 'правый приводной мотор, если смотреть сзади', 'rechter Antriebsmotor von hinten gesehen'],
    '4': ['infrared sensor', 'infrarød sensor', 'инфракрасный датчик', 'Infrarotsensor']})
WHITE, BLACK, RED, BLUE, GREY, DARK, TAN, GOLD, YELLOW = 15,0,4,1,71,72,19,28,14


def stage(page, caption, eye=EYE, alone=None, zoom=0):
    """Start a step. alone names the step that began the unit on the table, 0 begins one."""
    global rows, label
    rows = []
    STEPS.append((page, page, caption.split('|'), rows, eye))
    if alone is not None:
        FOCUS[len(STEPS)] = alone or len(STEPS)
    label = f'{len(STEPS):02}'
    if zoom:
        ZOOM[label] = zoom
    return len(STEPS)


def count():
    return sum(len(step[3]) for step in STEPS)


def first(step):
    return 1 + sum(len(done[3]) for done in STEPS[:step-1])


def since(step):
    return range(first(step), count()+1)


def side(n):
    """Which side of the truck part #n is on."""
    x = float([row for step in STEPS for row in step[3]][n-1].split()[2])
    return 1 if x > 0 else -1


def pull(parts, x=0, y=0, z=0):
    PULL.setdefault(label, []).append((list(parts), (x,y,z)))


@contextmanager
def out(x=0, y=0, z=0):
    """Draw the parts placed here pulled back by this much."""
    start = count()+1
    yield
    pull(range(start, count()+1), x, y, z)


def arrow(*points):
    ARROWS.setdefault(label, []).append(points)


def look(eye, zoom=0):
    """A second picture of this step. Later pulls and arrows belong to it."""
    global label
    detail(DETAILS, STEPS, eye, first(FOCUS.get(len(STEPS), 1))-1)
    label = f"{len(STEPS):02}{'abc'[len(DETAILS[len(STEPS)])-1]}"
    if zoom:
        ZOOM[label] = zoom


def park(step, x=0, z=0):
    """The pin just placed waits off its seat until this step pushes it home."""
    PARKED[count()] = step, (x,0,z)


def over(x, y, z):
    """Camera for the truck lying upside down."""
    return [x,y,z,0,1,0]


def matrix(code, angle=0, axis='x'):
    # First two local axes in world space, third chosen by the right-hand rule.
    if len(code) == 2:
        u,v = code
        w = next(a for a in 'xyz' if a not in code.lower())
        code += w if ((u+v+w).lower() in ('xyz','yzx','zxy')) == (u.isupper()==v.isupper()) else w.upper()
    return turned(basis(code),angle,axis)


def turned(v, angle, axis):
    # Rotate a position or the rows of a matrix about a world axis.
    v, n = list(v), len(v)//3
    i = ('xyz'.index(axis)+1)%3
    j = (i+1)%3
    c,s = cos(radians(angle)), sin(radians(angle))
    for a,b in zip(range(i*n,i*n+n),range(j*n,j*n+n)):
        v[a],v[b] = c*v[a]-s*v[b], s*v[a]+c*v[b]
    return v


HINGE = None  # (point, angle, axis) while the parts of a pivoted group are placed.


def p(pid, col, x, y, z, code='xy', angle=0, axis='x'):
    at, m = (x,y,z), matrix(code,angle,axis)
    if HINGE:
        point, *turn = HINGE
        at = [a+b for a,b in zip(point,turned([a-b for a,b in zip(at,point)],*turn))]
        m = turned(m,*turn)
    part(rows, pid, col, *at, m)


def pin(x,y,z,code='xy',pid=2780):
    p(pid, {2780:0,6558:1,43093:1,32054:4,3673:71,6628:0,87082:71,32556:19}[pid], x,y,z,code)


def beam(n,x,y,z,code='xy',col=0,angle=0,axis='x'):
    p({2:60483,3:32523,5:32316,7:32524,9:40490,11:32525,13:41239,15:32278}[n],
      col,x,y,z,code,angle,axis)


def wheel(x,y,z):
    p(56145,0,x,y,z,'Zy' if x>0 else 'zy')
    p(44309,256,x,y,z,'Zy')


SHA256 = '7a87d2a9d6d47ac31e2078bf5c1cb0d986df42ca67775cce8212dca82d073555'
sides = (-1,1)

# ---- page 3
stage(3, (
    "Lay the medium motor with both grey mounts up. The red hub is the front of the truck. The truck stays upside down up to and including step 23.|"
    "Legg den mellomstore motoren med begge de grå festene opp. Det røde navet er fronten på bilen. Bilen ligger opp ned til og med trinn 23.|"
    "Положите средний мотор серыми проушинами вверх. Красная ступица смотрит вперёд. Машина лежит вверх дном до шага 23 включительно.|"
    "Lege den mittleren Motor so hin, dass beide grauen Laschen oben sind. Die rote Nabe ist die Front des Trucks. Bis einschließlich Schritt 23 liegt der Truck auf dem Kopf."), over(.78,.7,-1))
p(99455,15,0,0,0)
for s in sides:
    with out(60*s):
        for z in (30,70):
            pin(30*s,40,z)
    with out(z=-60):
        pin(20*s,0,0,'zx')

stage(3, (
    "Count the holes of the 9L beams from the front. The motor pins go into holes 1 and 3, the outer pins into holes 7 and 9.|"
    "Tell hullene i 9L-bjelkene forfra. Motorpinnene går i hull 1 og 3, de ytre pinnene i hull 7 og 9.|"
    "Считайте отверстия балок 9L спереди. Штифты мотора входят в отверстия 1 и 3, наружные штифты в отверстия 7 и 9.|"
    "Zähle die Löcher der 9L-Träger von vorn. Die Motorstifte sitzen in Loch 1 und 3, die äußeren Stifte in Loch 7 und 9."), over(.78,.7,-1))
for s in sides:
    with out(60*s):
        beam(9,40*s,40,110,'yx')
    with out(110*s):
        for z in (150,190):
            pin(50*s,40,z)

post = stage(3, (
    "Build this part on the table. Push the long blue pin through the 3L beam with the long end first, up to its collar. The short blue pin goes into the red elbow with its axle end.|"
    "Bygg denne delen på bordet. Skyv den lange blå pinnen gjennom 3L-bjelken med den lange enden først, helt til kragen. Den korte blå pinnen går inn i den røde vinkelen med akselenden.|"
    "Соберите эту часть на столе. Вставьте длинный синий штифт в балку 3L длинным концом, до буртика. Короткий синий штифт входит в красный уголок осевым концом.|"
    "Baue diesen Teil auf dem Tisch. Schiebe den langen blauen Stift mit dem langen Ende voran bis zum Bund durch den 3L-Träger. Der kurze blaue Stift steckt mit dem Achsende im roten Winkel."), over(.78,.5,-1), alone=0)
beam(3,40,0,10,'zx')
with out(-50):
    pin(30,20,10)
with out(60):
    pin(40,-20,10,'Xy',6558)
with out(130):
    p(32013,4,60,-20,10,'xZ')
with out(130,-60):
    pin(60,-50,10,'yX',43093)

stage(3, (
    "Press the black and the long blue pin into the two corner holes of the motor. The red elbow is on the outside.|"
    "Trykk den svarte og den lange blå pinnen inn i de to hjørnehullene på motoren. Den røde vinkelen er på utsiden.|"
    "Вдавите чёрный и длинный синий штифты в два угловых отверстия мотора. Красный уголок находится снаружи.|"
    "Drücke den schwarzen und den langen blauen Stift in die zwei Ecklöcher des Motors. Der rote Winkel sitzt außen."), over(.78,.7,-1))
pull(since(post),80)

# ---- page 4
stage(4, (
    "Push the axle through hole 5 of the 13L beam, counted from the end beside the red elbow. Its stop sits between the beam and the motor. The axle must turn freely.|"
    "Skyv akselen gjennom hull 5 i 13L-bjelken, regnet fra enden ved den røde vinkelen. Stoppen sitter mellom bjelken og motoren. Akselen skal gå lett rundt.|"
    "Вставьте ось в отверстие 5 балки 13L, считая от конца у красного уголка. Упор оси находится между балкой и мотором. Ось должна свободно вращаться.|"
    "Schiebe die Achse durch Loch 5 des 13L-Trägers, gezählt vom Ende beim roten Winkel. Ihr Anschlag sitzt zwischen Träger und Motor. Die Achse muss sich leicht drehen."), over(.78,.7,-1))
with out(z=-90):
    beam(13,0,0,-10,'yz')
    p(87083,72,40,0,-40,'zx',45,'z')

stage(4, (
    "The tan axle goes into the red motor hub. Turn one knob wheel by 45° so that the knobs mesh. When you turn the red connector, both wheels must turn.|"
    "Den lysebrune akselen går inn i det røde motornavet. Vri det ene knasthjulet 45° så knastene griper inn i hverandre. Når du vrir på den røde hylsen, skal begge hjulene gå rundt.|"
    "Бежевая ось входит в красную ступицу мотора. Поверните одно кулачковое колесо на 45°, чтобы кулачки вошли в зацепление. Когда вы поворачиваете красный соединитель, должны вращаться оба колеса.|"
    "Die beige Achse steckt in der roten Motornabe. Drehe ein Knopfrad um 45°, damit die Knöpfe ineinandergreifen. Wenn du den roten Verbinder drehst, müssen sich beide Räder drehen."), over(.78,.7,-1))
with out(z=-80):
    p(99008,19,0,0,-20,'zx')
with out(z=-150):
    p(32072,0,0,0,-30)
with out(z=-190):
    p(59443,4,0,0,-60)
with out(z=-115):
    p(32072,0,40,0,-30,'xy',45,'z')

# ---- page 5
stage(5, (
    "Slide on the black fork with its arms to the front, then the 12-tooth gear with its sloping teeth to the front.|"
    "Skyv på den svarte gaffelen med armene fremover, og så tannhjulet med 12 tenner med de skrå tennene fremover.|"
    "Наденьте чёрную вилку концами вперёд, затем шестерню с 12 зубьями скошенными зубьями вперёд.|"
    "Schiebe die schwarze Gabel mit den Armen nach vorn auf, dann das 12er-Zahnrad mit den schrägen Zähnen nach vorn."), over(.78,.7,-1))
with out(z=-90):
    p(87408,0,40,0,-40,'xz')
with out(z=-145):
    p(6589,19,40,0,-63,'xY',45,'z')

bracket = stage(5, (
    "Build the next part on the table. The long blue pin goes into the red elbow with its short end, up to the collar.|"
    "Bygg neste del på bordet. Den lange blå pinnen går inn i den røde vinkelen med den korte enden, helt til kragen.|"
    "Следующую часть соберите на столе. Длинный синий штифт входит в красный уголок коротким концом, до буртика.|"
    "Baue den nächsten Teil auf dem Tisch. Der lange blaue Stift steckt mit dem kurzen Ende bis zum Bund im roten Winkel."), over(.78,.5,-1), alone=0)
p(32013,4,-60,-20,10,'xZ')
with out(60):
    pin(-40,-20,10,'xy',6558)
with out(y=-60):
    pin(-60,-50,10,'yx',43093)

stage(5, (
    "The pin of the red elbow goes through the end hole of the short arm. The black pin goes into the corner hole from the other side. Push the two long blue pins in from the side of the elbow, long end first, up to the collar.|"
    "Pinnen i den røde vinkelen går gjennom endehullet i den korte armen. Den svarte pinnen går i hjørnehullet fra den andre siden. Skyv de to lange blå pinnene inn fra samme side som vinkelen, den lange enden først, helt til kragen.|"
    "Штифт красного уголка входит в крайнее отверстие короткого плеча. Чёрный штифт входит в угловое отверстие с другой стороны. Два длинных синих штифта вставьте со стороны уголка длинным концом вперёд, до буртика.|"
    "Der Stift des roten Winkels steckt im Endloch des kurzen Arms. Der schwarze Stift kommt von der anderen Seite in das Eckloch. Schiebe die zwei langen blauen Stifte von der Seite des Winkels bis zum Bund ein, das lange Ende voran."), over(.42,.3,-.89), alone=bracket)
with out(70):
    p(32526,0,-40,20,-70,'Yx')
with out(130):
    pin(-30,20,10)
with out(10):
    for z in (-50,-70):
        pin(-40,20,z,'xy',6558)

stage(5, (
    "Push the red blocks on from both sides until they touch the L beam. The short blue pins go in with the axle end first.|"
    "Skyv de røde blokkene på fra begge sider til de ligger inntil L-bjelken. De korte blå pinnene settes inn med akselenden først.|"
    "Наденьте красные блоки с двух сторон вплотную к L-балке. Короткие синие штифты вставьте осевым концом.|"
    "Schiebe die roten Blöcke von beiden Seiten bis an den L-Träger. Die kurzen blauen Stifte kommen mit dem Achsende zuerst hinein."), over(.45,.62,-.65), alone=bracket)
for x,d in ((-60,-60),(-20,60)):
    with out(d):
        p(42003,4,x,20,-70,'yz')
    with out(d,-60):
        pin(x,10,-90,'yx',43093)

stage(5, (
    "Push the 13L beam onto the round ends of the two blue pins. They go into holes 4 and 6, counted from the end nearer to the rings in the picture.|"
    "Skyv 13L-bjelken på de runde endene av de to blå pinnene. De går i hull 4 og 6, regnet fra enden nærmest ringene på bildet.|"
    "Наденьте балку 13L на круглые концы двух синих штифтов. Они входят в отверстия 4 и 6, считая от конца, который на рисунке ближе к кольцам.|"
    "Drücke den 13L-Träger auf die runden Enden der zwei blauen Stifte. Sie stecken in Loch 4 und 6, gezählt vom Ende, das im Bild näher an den Ringen liegt."), over(.78,.7,-1), alone=bracket)
with out(y=-70):
    beam(13,0,0,-90,'Zy')

stage(5, (
    "Slide this part in from the side. The front beam goes between the arms of the black fork, and the two pins go into the free corner holes of the motor.|"
    "Skyv denne delen inn fra siden. Den fremste bjelken går mellom armene på den svarte gaffelen, og de to pinnene går i de ledige hjørnehullene på motoren.|"
    "Вставьте эту часть сбоку. Передняя балка проходит между концами чёрной вилки, а два штифта входят в свободные угловые отверстия мотора.|"
    "Schiebe diesen Teil von der Seite ein. Der vordere Träger geht zwischen die Arme der schwarzen Gabel, die zwei Stifte in die freien Ecklöcher des Motors."), over(.78,.7,-1))
pull(since(bracket),-150)

# ---- page 6
stage(6, (
    "Hold the gear above the beam with its teeth down and the yellow half bush below the beam. Push the axle up until three holes of it stick out above the beam (small picture). When you turn the red connector, the axle must turn too.|"
    "Hold tannhjulet over bjelken med tennene ned og den gule halvbøssingen under bjelken. Skyv akselen opp til tre hull av den stikker ut over bjelken (lite bilde). Når du vrir på den røde hylsen, skal akselen gå rundt.|"
    "Держите шестерню над балкой зубьями вниз, а жёлтую полувтулку под балкой. Проденьте ось снизу, чтобы над балкой выступала длина в три отверстия (малый рисунок). При повороте красного соединителя ось тоже должна вращаться.|"
    "Halte das Zahnrad mit den Zähnen nach unten über den Träger und die gelbe Halbbuchse darunter. Schiebe die Achse von unten ein, bis drei Löcher davon über den Träger hinausragen (kleines Bild). Wenn du den roten Verbinder drehst, muss sich die Achse mitdrehen."), over(.78,.6,-1))
p('32198a',19,40,17,-90,'xZ')
p('32123b',14,40,-15,-90,'xz')
with out(y=-120):
    p(60485,71,40,-20,-90,'yx')

stage(6, (
    "From each end, the black pin goes into hole 2 and the long blue pin into hole 3. The blue pins go in with the short end.|"
    "Fra hver ende går den svarte pinnen i hull 2 og den lange blå pinnen i hull 3. De blå pinnene settes inn med den korte enden.|"
    "С каждого конца чёрный штифт входит в отверстие 2, длинный синий в отверстие 3. Синие штифты вставьте коротким концом.|"
    "Von jedem Ende aus steckt der schwarze Stift in Loch 2 und der lange blaue Stift in Loch 3. Die blauen Stifte kommen mit dem kurzen Ende hinein."), over(.78,.7,-1))
with out(y=60):
    for s in sides:
        pin(s*100,10,-90,'yx')
        pin(s*80,20,-90,'yx',6558)

# ---- page 7
stage(7, (
    "The cross holes of the two grey blocks are at the front. The red crank must point straight back to the motor. If it doesn't, turn the red connector first.|"
    "Krysshullene i de to grå blokkene er foran. Den røde sveiven skal peke rett bakover mot motoren. Hvis ikke, vrir du først på den røde hylsen.|"
    "Крестовые отверстия двух серых блоков находятся спереди. Красный кривошип должен смотреть точно назад, на мотор. Если нет, сначала поверните красный соединитель.|"
    "Die Kreuzlöcher der zwei grauen Blöcke liegen vorn. Die rote Kurbel muss gerade nach hinten zum Motor zeigen. Wenn nicht, drehe zuerst den roten Verbinder."), over(.78,.7,-1))
with out(y=70):
    for s in sides:
        # Pages 7 and 11. The grey axle boss projects one hole ahead of the rail.
        p(63869,71,100*s,20,-110,'xz')
    # The crank links the vertical shaft to the movable 13L tie bar on page 13.
    p(32184,4,40,40,-70,'yz')

stage(7, (
    "Push all three blue pins in with the axle end first. The red elbows point straight to the front.|"
    "Skyv inn alle de tre blå pinnene med akselenden først. De røde vinklene peker rett fremover.|"
    "Вставьте все три синих штифта осевым концом. Красные уголки смотрят точно вперёд.|"
    "Stecke alle drei blauen Stifte mit dem Achsende zuerst ein. Die roten Winkel zeigen gerade nach vorn."), over(1.1,.9,-.55))
for s in sides:
    with out(y=60):
        p(32013,4,80*s,40,-90,'yX')
    with out(y=60,z=-60):
        pin(80*s,40,-120,'zx',43093)
with out(y=60):
    pin(40,50,-50,'Yx',43093)

# ---- page 8
stage(8, (
    "The axle goes through the beam hole between the two red blocks. The round hole of the lower connector faces the front.|"
    "Akselen går gjennom hullet i bjelken mellom de to røde blokkene. Det runde hullet i den nederste hylsen peker fremover.|"
    "Ось проходит через отверстие балки между двумя красными блоками. Круглое отверстие нижнего соединителя смотрит вперёд.|"
    "Die Achse geht durch das Trägerloch zwischen den zwei roten Blöcken. Das runde Loch des unteren Verbinders zeigt nach vorn."), over(.78,.4,-1))
with out(y=-70):
    p(4519,71,-40,0,-90,'yx')
    p(32034,4,-40,-40,-90,'zx')
with out(y=60):
    p(59443,4,-40,30,-90,'xz')

stage(8, (
    "One end of the grey double pin points to the front, the other to the rear. Push it up to the black fork, then the red bush up to the pin. Both blue pins go in with the axle end first.|"
    "Den ene enden av den grå dobbeltpinnen peker fremover, den andre bakover. Skyv den opp til den svarte gaffelen, og så den røde bøssingen opp til pinnen. Begge de blå pinnene settes inn med akselenden først.|"
    "Один конец серого двойного штифта смотрит вперёд, другой назад. Сдвиньте его вверх вплотную к чёрной вилке, затем красную втулку вплотную к штифту. Оба синих штифта вставьте осевым концом.|"
    "Ein Ende des grauen Doppelstifts zeigt nach vorn, das andere nach hinten. Schiebe ihn hoch bis an die schwarze Gabel, dann die rote Buchse bis an den Stift. Beide blauen Stifte kommen mit dem Achsende zuerst hinein."), over(.53,.37,-.76))
with out(y=50):
    pin(-40,50,-90,'Yx',43093)
with out(y=-50):
    pin(-40,-70,-90,'yx',43093)
with out(z=-50):
    pin(-40,-40,-100,'zx')
with out(y=-95):
    pin(40,-40,-90,'zy',87082)
with out(y=-130):
    p(3713,4,40,-60,-90,'xz')

# ---- page 9
rear = stage(9, (
    "Build the rear part on the table. Push all three pins into the T beam with the short end, up to the collar.|"
    "Bygg den bakre delen på bordet. Skyv alle tre pinnene inn i T-bjelken med den korte enden, helt til kragen.|"
    "Соберите заднюю часть на столе. Вставьте все три штифта в T-образную балку коротким концом, до буртика.|"
    "Baue den hinteren Teil auf dem Tisch. Stecke alle drei Stifte mit dem kurzen Ende bis zum Bund in den T-Träger."), [.8,-.7,1], alone=0)
p(60484,0,0,0,350,'xY')
with out(y=-60):
    for s in sides:
        pin(20*s,-20,310,'Yx',6558)
    p('32556a',19,0,-20,350,'Yx')

stage(9, (
    "Lower a long side of the frame onto the two blue pins. The other four pins go into the short sides with the short end. The middle hole of each short side stays empty.|"
    "Senk en langside av rammen ned på de to blå pinnene. De andre fire pinnene går inn i kortsidene med den korte enden. Midthullet på hver kortside står tomt.|"
    "Опустите раму длинной стороной на два синих штифта. Остальные четыре штифта вставьте в короткие стороны коротким концом. Среднее отверстие каждой короткой стороны остаётся пустым.|"
    "Setze den Rahmen mit einer langen Seite auf die zwei blauen Stifte. Die anderen vier Stifte stecken mit dem kurzen Ende in den kurzen Seiten. Das mittlere Loch jeder kurzen Seite bleibt frei."), [.8,-.7,1], alone=rear)
with out(y=-80):
    p(64179,71,0,-20,270,'zy')
for s in sides:
    with out(60*s,-80):
        for z in (250,290):
            pin(80*s,-20,z,'xy' if s>0 else 'Xy',6558)

stage(9, (
    "Press the second T beam onto the three pins on top. The red motor hub is at the end with the T beams. The two blue pins go through the motor and into holes 2 and 4 of the bent beam, counted from the end of its long arm.|"
    "Trykk den andre T-bjelken på de tre pinnene på toppen. Det røde motornavet er i enden med T-bjelkene. De to blå pinnene går gjennom motoren og inn i hull 2 og 4 i den bøyde bjelken, regnet fra enden av den lange armen.|"
    "Наденьте вторую Т-образную балку на три штифта сверху. Красная ступица мотора находится у Т-образных балок. Два синих штифта проходят сквозь мотор в отверстия 2 и 4 гнутой балки, считая от конца длинного плеча.|"
    "Drücke den zweiten T-Träger auf die drei Stifte oben. Die rote Motornabe liegt am Ende mit den T-Trägern. Die zwei blauen Stifte gehen durch den Motor in Loch 2 und 4 des gebogenen Trägers, gezählt vom Ende des langen Arms."), [.8,-.7,1], alone=rear)
with out(y=-60):
    p(60484,0,0,-40,350,'xY')
with out(80):
    p(95658,15,80,40,330)
    drives = [count()]
with out(140):
    p(32009,0,100,-20,390,'yX')

stage(9, (
    "Turn this part over. Push the motor onto the two black pins of the 9L beam. The red elbow of step 4 is on the same side.|"
    "Snu denne delen opp ned. Skyv motoren inn på de to svarte pinnene i 9L-bjelken. Den røde vinkelen fra trinn 4 er på samme side.|"
    "Переверните эту часть. Наденьте мотор на два чёрных штифта балки 9L. Красный уголок из шага 4 находится с той же стороны.|"
    "Drehe diesen Teil um. Schiebe den Motor auf die zwei schwarzen Stifte des 9L-Trägers. Der rote Winkel aus Schritt 4 liegt auf derselben Seite."), over(.78,.7,-1))
pull(since(rear),100)

# ---- page 10
stage(10, (
    "The second motor goes on two black and two blue pins at the same time. The blue pins come out on the other side. Press the bent beam onto them as in step 21.|"
    "Den andre motoren går inn på to svarte og to blå pinner samtidig. De blå pinnene kommer ut på den andre siden. Trykk den bøyde bjelken på dem som i trinn 21.|"
    "Второй мотор наденьте сразу на два чёрных и два синих штифта. Синие штифты выходят с другой стороны. Наденьте на них гнутую балку, как в шаге 21.|"
    "Der zweite Motor kommt gleichzeitig auf zwei schwarze und zwei blaue Stifte. Die blauen Stifte kommen auf der anderen Seite heraus. Drücke den gebogenen Träger darauf wie in Schritt 21."), over(.33,.82,-.47))
with out(-80):
    p(95658,15,-80,40,330)
    drives.append(count())
with out(-140):
    p(32009,0,-100,-20,390,'yX')

stage(10, (
    "Turn the truck right way up. The black pins sit in holes 1, 2, 8 and 9 of the 9L beam. The beam goes above the cable sockets of the motors.|"
    "Snu bilen rett vei. De svarte pinnene sitter i hull 1, 2, 8 og 9 i 9L-bjelken. Bjelken sitter over kabelkontaktene på motorene.|"
    "Переверните машину в обычное положение. Чёрные штифты стоят в отверстиях 1, 2, 8 и 9 балки 9L. Балка находится над кабельными разъёмами моторов.|"
    "Drehe den Truck richtig herum. Die schwarzen Stifte sitzen in Loch 1, 2, 8 und 9 des 9L-Trägers. Der Träger liegt über den Kabelbuchsen der Motoren."), [-.8,-.6,-1])
with out(z=-75):
    beam(9,0,-60,110,'yz')
    for s in sides:
        for x in (60,80):
            pin(x*s,-60,120,'zx')

# ---- page 11
arch = stage(11, (
    "Build the front arch on the table. On each short side the blue pin goes into the middle hole with its round end, and the black pin into the front hole.|"
    "Bygg den fremre buen på bordet. På hver kortside går den blå pinnen i midthullet med den runde enden, og den svarte pinnen i det fremste hullet.|"
    "Соберите переднюю арку на столе. На каждой короткой стороне синий штифт входит круглым концом в среднее отверстие, чёрный в переднее.|"
    "Baue den vorderen Bogen auf dem Tisch. An jeder kurzen Seite steckt der blaue Stift mit dem runden Ende im mittleren Loch und der schwarze Stift im vorderen."), [-.8,-.7,-1], alone=0)
p(64179,71,0,-60,50,'zy')
for s in sides:
    with out(60*s):
        pin(70*s,-60,30)
        pin(70*s,-60,50,'xy' if s>0 else 'Xy',43093)

stage(11, (
    "Push the three red pins in from inside, but only until their tips are level with the frame. You push them home in step 29.|"
    "Skyv de tre røde pinnene inn fra innsiden, men bare til tuppene er jevne med rammen. Du skyver dem helt inn i trinn 29.|"
    "Вставьте три красных штифта изнутри, но только вровень с наружной стороной рамы. До конца вы вдвинете их в шаге 29.|"
    "Schiebe die drei roten Stifte von innen ein, aber nur bis ihre Spitzen bündig mit dem Rahmen sind. Ganz hinein kommen sie in Schritt 29."), [-.8,-.9,-1], alone=arch)
for x in (-40,0,40):
    pin(x,-60,90,'zx',32054)
    park(29, z=-20)

stage(11, (
    "On each bent beam the blue pin goes into hole 1, the black pin into hole 2 and the red pins into holes 4 and 5. Push the red pins in only until their tips are level with the outside. You push them home in step 74.|"
    "I hver bøyd bjelke går den blå pinnen i hull 1, den svarte i hull 2 og de røde i hull 4 og 5. Skyv de røde pinnene bare inn til tuppene er jevne med utsiden. Du skyver dem helt inn i trinn 74.|"
    "В каждой гнутой балке синий штифт входит в отверстие 1, чёрный в отверстие 2, красные в отверстия 4 и 5. Красные штифты вставьте только вровень с наружной стороной. До конца вы вдвинете их в шаге 74.|"
    "In jedem gebogenen Träger steckt der blaue Stift in Loch 1, der schwarze in Loch 2, die roten in Loch 4 und 5. Schiebe die roten Stifte nur ein, bis ihre Spitzen außen bündig sind. Ganz hinein kommen sie in Schritt 74."), [-.8,-.7,-1], alone=arch)
for s in sides:
    with out(90*s):
        p(32009,0,s*80,-60,-110,'yx')
    # Page 24 pushes these pins on into the cab pillars.
    with out(30*s):
        for z in (-10,-30):
            pin(80*s,-60,z,'xy' if s>0 else 'Xy',32054)
            park(74, x=-20*s)

stage(11, (
    "The two blue pins go into the front corner holes of the frame from below. The rear of the frame touches the black 9L beam.|"
    "De to blå pinnene går inn i de fremre hjørnehullene i rammen nedenfra. Baksiden av rammen ligger inntil den svarte 9L-bjelken.|"
    "Два синих штифта входят снизу в передние угловые отверстия рамы. Задняя сторона рамы прилегает к чёрной балке 9L.|"
    "Die zwei blauen Stifte gehen von unten in die vorderen Ecklöcher des Rahmens. Die Rückseite des Rahmens liegt am schwarzen 9L-Träger an."), [-.8,-.6,-1])
pull(since(arch),y=-90)

stage(11, (
    "Push the three red pins back into the black 9L beam until their bushes touch the frame. Push the red axles through the grey blocks into the end holes of the bent beams, until they end level with the blocks.|"
    "Skyv de tre røde pinnene bakover inn i den svarte 9L-bjelken til kragene ligger inntil rammen. Skyv de røde akslene gjennom de grå blokkene og inn i endehullene på de bøyde bjelkene, til de ender i flukt med blokkene.|"
    "Вдвиньте три красных штифта назад в чёрную балку 9L, пока их втулки не упрутся в раму. Красные оси проденьте через серые блоки в крайние отверстия гнутых балок вровень с блоками.|"
    "Schiebe die drei roten Stifte nach hinten in den schwarzen 9L-Träger, bis ihre Buchsen am Rahmen anliegen. Schiebe die roten Achsen durch die grauen Blöcke in die Endlöcher der gebogenen Träger, bis sie bündig mit den Blöcken enden."), [-.6,-.9,-1])
for x in (-40,0,40):
    arrow((x,-78,40),(x,-78,78))
for s in sides:
    with out(60*s):
        p(32062,4,90*s,20,-110)

# ---- page 12
axle = stage(12, (
    "Build the front axle on the table. The grey connectors go into holes 2 and 14 of the 15L beam. Their other pins stay free beside the beam.|"
    "Bygg forakselen på bordet. De grå koblingene går i hull 2 og 14 i 15L-bjelken. De andre pinnene deres står fritt ved siden av bjelken.|"
    "Соберите переднюю ось на столе. Серые соединители входят в отверстия 2 и 14 балки 15L. Их другие штифты остаются свободными рядом с балкой.|"
    "Baue die Vorderachse auf dem Tisch. Die grauen Verbinder stecken in Loch 2 und 14 des 15L-Trägers. Ihre anderen Stifte bleiben frei neben dem Träger."), [-.8,-.7,-1], alone=0)
beam(15,0,60,-90,'Zy')
with out(y=-70):
    for s in sides:
        p(48989,71,s*120,40,-70,'xz')

stage(12, (
    "Press the ball pins in until they click.|"
    "Trykk kulepinnene inn til de klikker.|"
    "Вдавите шаровые штифты до щелчка.|"
    "Drücke die Kugelstifte ein, bis sie einrasten."), [-.8,-.7,-1], alone=axle)
with out(y=-60):
    for s in sides:
        pin(s*120,30,-70,'yx',6628)

stage(12, (
    "Push each axle outwards through the hole right above the beam until its collar stops. Then put on the red bush from outside.|"
    "Skyv hver aksel utover gjennom hullet rett over bjelken til kragen stopper. Sett så på den røde bøssingen fra utsiden.|"
    "Проденьте каждую ось изнутри наружу через отверстие прямо над балкой, до упора. Затем снаружи наденьте красную втулку.|"
    "Schiebe jede Achse nach außen durch das Loch direkt über dem Träger, bis ihr Bund anliegt. Stecke dann von außen die rote Buchse auf."), [-.8,-.7,-1], alone=axle)
for s in sides:
    with out(-105*s):
        p(32209,72,s*147,40,-90,'xy' if s>0 else 'Xy')
    with out(90*s):
        p(3713,4,s*140,40,-90,'zy')

stage(12, (
    "Put the tyres on the rims first. Leave a tiny gap at the yellow half bush. Both wheels must spin freely.|"
    "Sett dekkene på felgene først. La det være en liten glipe ved den gule halvbøssingen. Begge hjulene skal snurre fritt.|"
    "Сначала наденьте шины на диски. У жёлтой полувтулки оставьте маленький зазор. Оба колеса должны свободно вращаться.|"
    "Ziehe zuerst die Reifen auf die Felgen. Lass an der gelben Halbbuchse einen winzigen Spalt. Beide Räder müssen sich frei drehen."), [-.8,-.7,-1], alone=axle)
for s in sides:
    with out(75*s if s>0 else -110):
        wheel(s*170,40,-90)
    with out(150*s if s>0 else -185):
        p('32123b',14,s*175,40,-90,'zy')

# ---- page 13
stage(13, (
    "Turn the truck upside down again, with the rear towards you, and turn the axle over too. The blue pin and the grey axle go into hole 6 of the 15L beam, counted from each end. The lower pins of the wheel holders go into the grey blocks and can turn there.|"
    "Snu bilen opp ned igjen, med baksiden mot deg, og snu forakselen også. Den blå pinnen og den grå akselen går i hull 6 i 15L-bjelken, regnet fra hver sin ende. De nedre pinnene på hjulholderne går i de grå blokkene og kan dreie der.|"
    "Снова переверните машину вверх дном, задней частью к себе, и переверните переднюю ось. Синий штифт и серая ось входят в отверстие 6 балки 15L, считая каждый от своего конца. Нижние штифты держателей колёс входят в серые блоки и вращаются в них.|"
    "Drehe den Truck wieder auf den Kopf, das Heck zu dir, und drehe auch die Vorderachse um. Der blaue Stift und die graue Achse gehen in Loch 6 des 15L-Trägers, jeweils vom nächsten Ende gezählt. Die unteren Stifte der Radhalter stecken in den grauen Blöcken und drehen sich dort."), over(.8,.7,1))
pull(since(axle),y=100)

stage(13, (
    "Set the wheels straight. The blue pin of the red crank goes into hole 5 of the 13L beam, counted from the end nearer to the gears. When you push the beam gently to both sides, the front wheels must steer.|"
    "Still hjulene rett. Den blå pinnen i den røde sveiven går i hull 5 i 13L-bjelken, regnet fra enden nærmest tannhjulene. Når du skyver bjelken forsiktig til begge sider, skal forhjulene svinge.|"
    "Поставьте колёса прямо. Синий штифт красного кривошипа входит в отверстие 5 балки 13L, считая от конца ближе к шестерням. При осторожном сдвиге балки в обе стороны передние колёса должны поворачиваться.|"
    "Stelle die Räder gerade. Der blaue Stift der roten Kurbel steckt in Loch 5 des 13L-Trägers, gezählt vom Ende näher an den Zahnrädern. Wenn du den Träger sanft nach beiden Seiten schiebst, müssen die Vorderräder lenken."), over(.8,.7,1))
with out(y=80):
    beam(13,0,60,-50,'Zy')


# ---- pages 14 to 17
def sill(s, page, texts):
    inner = over(-s,.7,.6)
    axis = 'xy' if s>0 else 'Xy'
    texts = iter(texts)
    # Pages 14 and 16. The 7L lies on the panel lugs, the 15L stands inside it.
    start = stage(page, next(texts), inner, alone=0)
    p(64681 if s>0 else 64393,15,140*s,0,10)
    with out(y=60):
        for z in (70,90):
            pin(140*s,20,z,'yx',6558)
    with out(z=60):
        # Pushed forward last, through the panel into the 13L crossbeam.
        pin(120*s,0,10,'Zx',32054)
        red = park(start+5, z=20)
    stage(page, next(texts), inner, alone=start)
    with out(y=70):
        beam(7,140*s,20,90)
    with out(y=120):
        pin(140*s,30,30,'yx')
    stage(page, next(texts), inner, alone=start)
    with out(y=70):
        p(42003,4,140*s,40,90,'xZ')
        p(6536,4,140*s,40,50,'xZ')
    with out(-60*s,70):
        pin(130*s,40,110,axis,43093)
    stage(page, next(texts), inner, alone=start)
    with out(-80*s):
        beam(15,120*s,40,250,'yx')
    with out(-140*s):
        pin(120*s,40,150,axis,6558)
        pin(110*s,40,190)
    stage(page, next(texts), over(-.65*s,.62,.45), alone=start)
    with out(100*s):
        p(41669,4,140*s,40,170,'yX' if s>0 else 'Yx',180,'x')
        p(4519,71,120*s,40,170)
    with out(70*s):
        p(6536,4,140*s,40,130,'yz')
    stage(page+1, next(texts), over(-.8*s,.8,1))
    pull(since(start),110*s)
    look(over(-.8*s,1.1,1), zoom=100)
    arrow((120*s,24,70),(120*s,24,20))


sill(-1,14,[(
    "Build the side part on the table. The long blue pins go in with the short end. Push the red pin in only until its tip is level with the thick end of the panel. You push it home in step 41.|"
    "Bygg sidedelen på bordet. De lange blå pinnene settes inn med den korte enden. Skyv den røde pinnen bare inn til tuppen er jevn med den tykke enden av panelet. Du skyver den helt inn i trinn 41.|"
    "Соберите боковую часть на столе. Длинные синие штифты вставьте коротким концом. Красный штифт вставьте только вровень с толстым концом панели. До конца вы вдвинете его в шаге 41.|"
    "Baue das Seitenteil auf dem Tisch. Die langen blauen Stifte kommen mit dem kurzen Ende hinein. Schiebe den roten Stift nur ein, bis seine Spitze bündig mit dem dicken Ende der Verkleidung ist. Ganz hinein kommt er in Schritt 41."),(
    "The blue pins go through holes 3 and 4 of the 7L beam, counted from the thick end of the panel. The black pin goes into hole 1.|"
    "De blå pinnene går gjennom hull 3 og 4 i 7L-bjelken, regnet fra den tykke enden av panelet. Den svarte pinnen går i hull 1.|"
    "Синие штифты проходят через отверстия 3 и 4 балки 7L, считая от толстого конца панели. Чёрный штифт входит в отверстие 1.|"
    "Die blauen Stifte gehen durch Loch 3 und 4 des 7L-Trägers, gezählt vom dicken Ende der Verkleidung. Der schwarze Stift steckt in Loch 1."),(
    "Push the short blue pin into the long red block with its axle end. Its round end points to the inside. Press the long red block onto the two blue pins and the short red block onto the black pin.|"
    "Skyv den korte blå pinnen inn i den lange røde blokken med akselenden. Den runde enden peker innover. Trykk den lange røde blokken på de to blå pinnene og den korte røde på den svarte pinnen.|"
    "Вставьте короткий синий штифт в длинный красный блок осевым концом. Круглый конец смотрит внутрь. Наденьте длинный красный блок на два синих штифта, а короткий на чёрный штифт.|"
    "Stecke den kurzen blauen Stift mit dem Achsende in den langen roten Block. Das runde Ende zeigt nach innen. Drücke den langen roten Block auf die zwei blauen Stifte und den kurzen auf den schwarzen Stift."),(
    "Hole 1 of the 15L beam goes on the short blue pin. Push the long blue pin into hole 3 with the long end first, and the black pin into hole 5.|"
    "Hull 1 i 15L-bjelken går på den korte blå pinnen. Skyv den lange blå pinnen inn i hull 3 med den lange enden først, og den svarte pinnen inn i hull 5.|"
    "Отверстие 1 балки 15L наденьте на короткий синий штифт. В отверстие 3 вставьте длинный синий штифт длинным концом, в отверстие 5 чёрный штифт.|"
    "Loch 1 des 15L-Trägers kommt auf den kurzen blauen Stift. Stecke den langen blauen Stift mit dem langen Ende zuerst in Loch 3 und den schwarzen Stift in Loch 5."),(
    "Press the short red block onto the blue pin at hole 3, cross hole up. The axle goes through hole 4 and sticks out one stud on the inside. The red tooth points to the thin end of the panel.|"
    "Trykk den korte røde blokken på den blå pinnen ved hull 3 med krysshullet opp. Akselen går gjennom hull 4 og stikker én knott ut på innsiden. Den røde tannen peker mot den tynne enden av panelet.|"
    "Наденьте короткий красный блок на синий штифт у отверстия 3 крестовым отверстием вверх. Ось проходит через отверстие 4 и выступает изнутри на один модуль. Красный зуб направлен к тонкому концу панели.|"
    "Drücke den kurzen roten Block auf den blauen Stift bei Loch 3, das Kreuzloch nach oben. Die Achse geht durch Loch 4 und steht innen eine Noppe heraus. Der rote Zahn zeigt zum dünnen Ende der Verkleidung."),(
    "Press the blue pin, the axle and the black pin into the outer mount of the motor. Then push the red pin forward into the end hole of the 13L beam until its bush touches the panel.|"
    "Trykk den blå pinnen, akselen og den svarte pinnen inn i det ytre festet på motoren. Skyv så den røde pinnen fremover inn i endehullet på 13L-bjelken til kragen ligger inntil panelet.|"
    "Вдавите синий штифт, ось и чёрный штифт в наружную проушину мотора. Затем вдвиньте красный штифт вперёд в крайнее отверстие балки 13L, пока его втулка не упрётся в панель.|"
    "Drücke den blauen Stift, die Achse und den schwarzen Stift in die äußere Lasche des Motors. Schiebe dann den roten Stift nach vorn in das Endloch des 13L-Trägers, bis seine Buchse an der Verkleidung anliegt.")])
sill(1,16,[(
    "Build the other side as a mirror image, with the other panel. Push the red pin in only until its tip is level with the thick end of the panel. You push it home in step 47.|"
    "Bygg den andre siden speilvendt, med det andre panelet. Skyv den røde pinnen bare inn til tuppen er jevn med den tykke enden av panelet. Du skyver den helt inn i trinn 47.|"
    "Другую сторону соберите зеркально, с другой панелью. Красный штифт вставьте только вровень с толстым концом панели. До конца вы вдвинете его в шаге 47.|"
    "Baue die andere Seite spiegelbildlich mit der anderen Verkleidung. Schiebe den roten Stift nur ein, bis seine Spitze bündig mit dem dicken Ende der Verkleidung ist. Ganz hinein kommt er in Schritt 47."),(
    "Again the blue pins go through holes 3 and 4 and the black pin into hole 1, counted from the thick end.|"
    "Også her går de blå pinnene gjennom hull 3 og 4 og den svarte i hull 1, regnet fra den tykke enden.|"
    "Здесь тоже синие штифты проходят через отверстия 3 и 4, чёрный входит в отверстие 1, считая от толстого конца.|"
    "Auch hier gehen die blauen Stifte durch Loch 3 und 4 und der schwarze in Loch 1, gezählt vom dicken Ende."),(
    "The round end of the short blue pin points to the inside. Press both red blocks on as in step 38.|"
    "Den runde enden av den korte blå pinnen peker innover. Trykk på begge de røde blokkene som i trinn 38.|"
    "Круглый конец короткого синего штифта смотрит внутрь. Наденьте оба красных блока, как в шаге 38.|"
    "Das runde Ende des kurzen blauen Stifts zeigt nach innen. Drücke beide roten Blöcke auf wie in Schritt 38."),(
    "The short blue pin goes into hole 1, the long blue pin into hole 3 with the long end first, and the black pin into hole 5.|"
    "Den korte blå pinnen går i hull 1, den lange blå i hull 3 med den lange enden først, og den svarte i hull 5.|"
    "Короткий синий штифт входит в отверстие 1, длинный синий в отверстие 3 длинным концом, чёрный в отверстие 5.|"
    "Der kurze blaue Stift steckt in Loch 1, der lange blaue mit dem langen Ende zuerst in Loch 3, der schwarze in Loch 5."),(
    "Press on the short red block and push the axle in as in step 40. The axle sticks out one stud on the inside. Compare both side parts. They must be mirror images.|"
    "Trykk på den korte røde blokken og skyv inn akselen som i trinn 40. Akselen stikker én knott ut på innsiden. Sammenlign de to sidedelene. De skal være speilbilder.|"
    "Наденьте короткий красный блок и вставьте ось, как в шаге 40. Ось выступает изнутри на один модуль. Сравните обе боковые части. Они должны быть зеркальными.|"
    "Drücke den kurzen roten Block auf und schiebe die Achse ein wie in Schritt 40. Die Achse steht innen eine Noppe heraus. Vergleiche beide Seitenteile. Sie müssen spiegelbildlich sein."),(
    "Turn the truck by a quarter turn. Fit this side as in step 41, and push its red pin forward too.|"
    "Vri bilen en kvart omdreining. Fest denne siden som i trinn 41, og skyv den røde pinnen fremover her også.|"
    "Поверните машину на четверть оборота. Закрепите эту сторону как в шаге 41 и тоже вдвиньте красный штифт вперёд.|"
    "Drehe den Truck um eine Vierteldrehung. Befestige diese Seite wie in Schritt 41 und schiebe auch hier den roten Stift nach vorn.")])

# ---- page 18
wheels = stage(18, (
    "Build both rear wheels on the table. Slide each half bush along the axle up to the stop.|"
    "Bygg begge bakhjulene på bordet. Skyv hver halvbøssing langs akselen helt til stoppen.|"
    "Соберите оба задних колеса на столе. Сдвиньте каждую полувтулку по оси до упора.|"
    "Baue beide Hinterräder auf dem Tisch. Schiebe jede Halbbuchse auf der Achse bis zum Anschlag."), [.7,-.5,1], alone=0)
for s in sides:
    # Side by side on the table. The parts slide on from the plain end of the axle.
    with out(-90*s,z=80*s):
        p(55013,72,102*s,40,330,'xy' if s>0 else 'Xy')
        with out(-175*s):
            p('32123b',14,175*s,40,330,'zy')

stage(18, (
    "Put the tyres on the rims first. Push the wheel up to the yellow half bush and the red bush up to the wheel.|"
    "Sett dekkene på felgene først. Skyv hjulet inntil den gule halvbøssingen og den røde bøssingen inntil hjulet.|"
    "Сначала наденьте шины на диски. Придвиньте колесо к жёлтой полувтулке, а красную втулку к колесу.|"
    "Ziehe zuerst die Reifen auf die Felgen. Schiebe das Rad bis an die gelbe Halbbuchse und die rote Buchse bis an das Rad."), [.7,-.5,1], alone=wheels)
for s in sides:
    pull([n for n in since(wheels) if side(n)==s],-90*s,z=80*s)
for s in sides:
    with out(-90*s,z=80*s):
        with out(-245*s):
            wheel(170*s,40,330)
        with out(-320*s):
            p(3713,4,140*s,40,330,'zy')

stage(18, (
    "Each axle goes through hole 4 of the 15L beam, counted from the rear, and through the red motor hub, until the red bush touches the beam. Turn each wheel once around by hand. Nothing may rub.|"
    "Hver aksel går gjennom hull 4 i 15L-bjelken, regnet bakfra, og gjennom det røde motornavet, til den røde bøssingen ligger inntil bjelken. Drei hvert hjul en runde for hånd. Ingenting skal ta borti.|"
    "Каждая ось проходит через отверстие 4 балки 15L, считая сзади, и через красную ступицу мотора, пока красная втулка не упрётся в балку. Поверните каждое колесо рукой на полный оборот. Ничто не должно задевать.|"
    "Jede Achse geht durch Loch 4 des 15L-Trägers, von hinten gezählt, und durch die rote Motornabe, bis die rote Buchse am Träger anliegt. Drehe jedes Rad einmal ganz von Hand. Nichts darf streifen."), over(-.33,.62,.71))
for s in sides:
    pull([n for n in since(wheels) if side(n)==s],140*s)

# ---- page 19
BUMPER = 22
SPREAD = 45  # The inner ends of the loose panels hang down while their pins and bushes go in.

def spread(s):
    """Turn a panel with its pin further around the plain pin that carries it."""
    axis = 60*s,40,0
    def move(at, m):
        at = [a+b for a,b in zip(axis,turned([a-b for a,b in zip(at,axis)],-SPREAD*s,'z'))]
        return at, turned(m,-SPREAD*s,'z')
    return move

def panel(s):
    """The #n of a bumper panel and everything on it."""
    return [n for n in range(panels, count()+1) if side(n) == s]

bumper = stage(19, (
    "Build the bumper on the table. The black pins go into holes 2 and 8, the ball pins into holes 4 and 6.|"
    "Bygg støtfangeren på bordet. De svarte pinnene går i hull 2 og 8, kulepinnene i hull 4 og 6.|"
    "Соберите бампер на столе. Чёрные штифты входят в отверстия 2 и 8, шаровые в отверстия 4 и 6.|"
    "Baue den Stoßfänger auf dem Tisch. Die schwarzen Stifte stecken in Loch 2 und 8, die Kugelstifte in Loch 4 und 6."), [.6,-.5,-1], alone=0)
beam(9,0,40,-130,'yz')
with out(z=-60):
    for s in sides:
        pin(60*s,40,-140,'zx')
        pin(20*s,40,-140,'zx',6628)

stage(19, (
    "The thin ends of both panels point outwards and up. Each panel hangs on one pin and can still turn. Step 54 holds them.|"
    "De tynne endene på begge panelene peker utover og opp. Hvert panel henger på én pinne og kan fortsatt vippe. Trinn 54 holder dem fast.|"
    "Тонкие концы обеих панелей смотрят наружу и вверх. Каждая панель держится на одном штифте и пока может поворачиваться. Их закрепит шаг 54.|"
    "Die dünnen Enden beider Verkleidungen zeigen nach außen und oben. Jede Verkleidung hängt an einem Stift und lässt sich noch drehen. Schritt 54 hält sie fest."), [1,-.5,-.6], alone=bumper)
panels = count()+1
for s in sides:
    # Page 19, step 23. The panel turns on the plain pin until its red bush
    # rests on the ball pin.
    HINGE = (60*s,40,0), -BUMPER*s, 'z'
    with out(z=-100):
        p(64391 if s>0 else 64683,15,40*s,0,-170,'zY' if s>0 else 'ZY')
    HINGE = None

stage(19, (
    "Look at the bumper from slightly below. The blue pins go into the lowest hole at the inner end of each panel, with the round end first.|"
    "Se på støtfangeren litt nedenfra. De blå pinnene går i det nederste hullet i den indre enden av hvert panel, med den runde enden først.|"
    "Посмотрите на бампер немного снизу. Синие штифты входят круглым концом в самое нижнее отверстие на внутреннем конце каждой панели.|"
    "Schau den Stoßfänger leicht von unten an. Die blauen Stifte kommen mit dem runden Ende zuerst in das unterste Loch am inneren Ende jeder Verkleidung."), [.15,.6,-1], alone=bumper)
for s in sides:
    HINGE = (60*s,40,0), -BUMPER*s, 'z'
    with out(*turned((-60*s,0,0),-(BUMPER+SPREAD)*s,'z')):
        pin(30*s,40,-150,'Xy' if s>0 else 'xy',43093)
    HINGE = None
    POSE.setdefault(label, []).append((panel(s), spread(s)))

stage(19, (
    "Push the red bushes onto the blue pins. Then let the outer ends of the panels sink until the bushes rest against the ball pins.|"
    "Skyv de røde bøssingene på de blå pinnene. La så de ytre endene av panelene synke til bøssingene hviler mot kulepinnene.|"
    "Наденьте красные втулки на синие штифты. Затем опустите внешние концы панелей, пока втулки не упрутся в шаровые штифты.|"
    "Stecke die roten Buchsen auf die blauen Stifte. Lass dann die äußeren Enden der Verkleidungen sinken, bis die Buchsen an den Kugelstiften anliegen."), [.15,.6,-1], alone=bumper)
for s in sides:
    HINGE = (60*s,40,0), -BUMPER*s, 'z'
    with out(*turned((-60*s,0,0),-(BUMPER+SPREAD)*s,'z')):
        p(3713,4,20*s,40,-150,'zy')
    HINGE = None
    POSE.setdefault(label, []).append((panel(s), spread(s)))

stage(19, (
    "Turn the truck right way up, with the front towards you. The two blue pins go into the end holes of the 9L beam.|"
    "Snu bilen rett vei, med fronten mot deg. De to blå pinnene går i endehullene på 9L-bjelken.|"
    "Переверните машину в обычное положение, передней частью к себе. Два синих штифта входят в крайние отверстия балки 9L.|"
    "Drehe den Truck richtig herum, die Front zu dir. Die zwei blauen Stifte gehen in die Endlöcher des 9L-Trägers."), EYE)
pull(since(bumper),z=-100)

# ---- page 20
stage(20, (
    "Plug a 25 cm cable into the sensor until it clicks. Lead it over the front of the grey frame, down inside, under the black 9L beam and out between the motors. Press the two rear holes of the sensor onto the grey double pin and the black pin at the front.|"
    "Sett en 25 cm-kabel i sensoren til den klikker. Før den over forkanten av den grå rammen, ned på innsiden, under den svarte 9L-bjelken og ut mellom motorene. Trykk de to hullene bak på sensoren på den grå dobbeltpinnen og den svarte pinnen foran.|"
    "Подключите к датчику кабель 25 см до щелчка. Проведите его над передней стороной серой рамы, вниз внутрь, под чёрной балкой 9L и наружу между моторами. Наденьте датчик двумя задними отверстиями на серый двойной штифт и чёрный штифт спереди.|"
    "Stecke ein 25-cm-Kabel in den Sensor, bis es klickt. Führe es über die Vorderseite des grauen Rahmens, innen nach unten, unter dem schwarzen 9L-Träger durch und zwischen den Motoren heraus. Drücke die zwei hinteren Löcher des Sensors auf den grauen Doppelstift und den schwarzen Stift vorn."), EYE)
CABLES[len(STEPS)] = {'25 cm': 1}
with out(z=-140):
    p(95654,15,0,-80,-90,'XY')
    sensor = count()
look([.7,-1.1,.5], zoom=110)
pull([count()])

# ---- page 21
frame = stage(21, (
    "Build this part on the table. The pins go into the end holes of the 5L beam and the middle holes of the long arms.|"
    "Bygg denne delen på bordet. Pinnene går i endehullene på 5L-bjelken og i midthullene på de lange armene.|"
    "Соберите эту часть на столе. Штифты входят в крайние отверстия балки 5L и в средние отверстия длинных плеч.|"
    "Baue diesen Teil auf dem Tisch. Die Stifte stecken in den Endlöchern des 5L-Trägers und in den mittleren Löchern der langen Arme."), [.7,-.6,-1], alone=0)
beam(5,0,-100,-130,'Zy')
for s in sides:
    with out(y=60):
        pin(40*s,-90,-130,'yx')
    with out(y=110):
        p(32526,0,40*s,-80,-90,'xY' if s>0 else 'Xy')

stage(21, (
    "The rear holes go over the blue pin and the grey steering axle. The grey axle must still turn freely.|"
    "De bakre hullene går over den blå pinnen og den grå styreakselen. Den grå akselen skal fortsatt gå lett rundt.|"
    "Задние отверстия садятся на синий штифт и серую рулевую ось. Серая ось должна по-прежнему свободно вращаться.|"
    "Die hinteren Löcher kommen über den blauen Stift und die graue Lenkachse. Die graue Achse muss sich weiter frei drehen."), [.58,-.57,-.58])
pull(since(frame),y=-100)

HUB = 15
stage(21, (
    "Set the front wheels straight. One arm of the grey hub must point straight back. Push the hub down until its top is level with the end of the axle.|"
    "Still forhjulene rett. En av armene på det grå navet skal peke rett bakover. Skyv navet ned til toppen er jevn med enden av akselen.|"
    "Поставьте передние колёса прямо. Один луч серого тройника должен смотреть точно назад. Опустите тройник, пока его верх не сравняется с концом оси.|"
    "Stelle die Vorderräder gerade. Ein Arm der grauen Nabe muss gerade nach hinten zeigen. Drücke die Nabe hinunter, bis sie oben bündig mit dem Achsende ist."), EYE, zoom=110)
with out(y=-60):
    p(57585,71,40,-100,-90)
for angle in (0,120,240):
    dx,dz = sin(radians(angle)),cos(radians(angle))
    with out(45*dx,-60,45*dz):
        p('32123b',14,40+HUB*dx,-100,-90+HUB*dz,'xy',angle,'y')

# ---- page 22
DASH = 24
def dash(y):
    return turned((0,y,0),-DASH,'x')

cab = stage(22, (
    "Build the cab on the table. Push the axles down through the end holes of the 9L beam until the stops touch it. Push a yellow half bush up each axle to the beam.|"
    "Bygg førerhuset på bordet. Skyv akslene ned gjennom endehullene på 9L-bjelken til stoppen ligger inntil den. Skyv en gul halvbøssing opp på hver aksel til bjelken.|"
    "Соберите кабину на столе. Вставьте оси сверху в крайние отверстия балки 9L до упора. Снизу наденьте на каждую ось жёлтую полувтулку вплотную к балке.|"
    "Baue das Fahrerhaus auf dem Tisch. Schiebe die Achsen von oben durch die Endlöcher des 9L-Trägers, bis die Anschläge aufliegen. Schiebe auf jede Achse von unten eine gelbe Halbbuchse bis an den Träger."), [.6,-.3,-1], alone=0)
# The dashboard turns on the two pins through the red blocks.
HINGE = (0,-108,-66), -DASH, 'x'
beam(9,0,-138,-86,'Zy')
for s in sides:
    with out(*dash(-100)):
        p(87083,72,80*s,-108,-86,'Yx')
    with out(*dash(75)):
        p('32123b',14,80*s,-123,-86,'xz')

stage(22, (
    "Push a red block and a short black beam onto each axle. The end of the red block with the round hole points to the rear. The short black beams point outwards.|"
    "Skyv en rød blokk og en kort svart bjelke på hver aksel. Enden med det runde hullet på den røde blokken peker bakover. De korte svarte bjelkene peker utover.|"
    "Наденьте на каждую ось красный блок и короткую чёрную балку. Конец красного блока с круглым отверстием смотрит назад. Короткие чёрные балки смотрят наружу.|"
    "Schiebe auf jede Achse einen roten Block und einen kurzen schwarzen Träger. Das Ende des roten Blocks mit dem runden Loch zeigt nach hinten. Die kurzen schwarzen Träger zeigen nach außen."), [.67,-.57,-.47], alone=cab)
for s in sides:
    with out(*dash(65)):
        p(6536,4,80*s,-108,-86,'yz')
    with out(*dash(110)):
        beam(2,80*s,-88,-86,'Zy' if s>0 else 'zy')
HINGE = None

stage(22, (
    "The black pins go into hole 4 of each bent beam, counted from the end of the long arm. The short arms point to the rear.|"
    "De svarte pinnene går i hull 4 i hver bøyd bjelke, regnet fra enden av den lange armen. De korte armene peker bakover.|"
    "Чёрные штифты входят в отверстие 4 каждой гнутой балки, считая от конца длинного плеча. Короткие плечи смотрят назад.|"
    "Die schwarzen Stifte stecken in Loch 4 jedes gebogenen Trägers, gezählt vom Ende des langen Arms. Die kurzen Arme zeigen nach hinten."), [.6,-.4,-1], alone=cab)
for s in sides:
    with out(50*s):
        pin(90*s,-108,-66)
    with out(100*s):
        # Page 24, step 28. The bend and the next hole of each pillar sit on the arch.
        p(32271,0,100*s,-156,-102,'Yx',-53.130102354)

pulleys = stage(22, (
    "The 3L axle ends level with the lower grey wheel. The blue pins go in with the round end, one in every second hole.|"
    "3L-akselen slutter jevnt med det nederste grå hjulet. De blå pinnene settes inn med den runde enden, én i annethvert hull.|"
    "Ось 3L стоит вровень с нижним серым шкивом. Синие штифты вставьте круглым концом, через одно отверстие.|"
    "Die 3L-Achse endet bündig mit dem unteren grauen Rad. Die blauen Stifte kommen mit dem runden Ende hinein, in jedes zweite Loch."), [.6,.35,-1], alone=0)
HINGE = (0,-108,-66), -DASH, 'x'
p('4185a',71,40,-113,-86,'xz')
with out(*dash(-45)):
    p(4519,71,40,-138,-86,'yx')
with out(*dash(60)):
    for dx,dz in [(0,-20),(17.32,10),(-17.32,10)]:
        pin(40+dx,-108,-86+dz,'yx',43093)
with out(*dash(-110)):
    p('4185a',71,40,-123,-86,'xz')

stage(22, (
    "The axle goes up through hole 3 of the 9L beam, counted from the right in the picture. The wheel with the rubber ring sits level with the end of the axle. Both must turn freely.|"
    "Akselen går opp gjennom hull 3 i 9L-bjelken, regnet fra høyre på bildet. Hjulet med gummiring sitter jevnt med enden av akselen. Begge deler skal gå lett rundt.|"
    "Ось проходит снизу через отверстие 3 балки 9L, считая справа на рисунке. Шкив с резиновым кольцом стоит вровень с концом оси. Всё должно свободно вращаться.|"
    "Die Achse geht von unten durch Loch 3 des 9L-Trägers, im Bild von rechts gezählt. Das Rad mit dem Gummiring sitzt bündig mit dem Achsende. Beides muss sich frei drehen."), [.67,-.57,-.47], alone=cab)
pull(since(pulleys),*dash(90))
with out(*dash(-60)):
    p('4185a',71,40,-163,-86,'xz')
    p(2815,0,40,-163,-86,'xz')
HINGE = None

mirrors = stage(22, (
    "Build both mirrors on the table. The black pins point towards each other. The blue pins go in with the axle end first.|"
    "Bygg begge speilene på bordet. De svarte pinnene peker mot hverandre. De blå pinnene settes inn med akselenden først.|"
    "Соберите оба зеркала на столе. Чёрные штифты смотрят друг на друга. Синие штифты вставьте осевым концом.|"
    "Baue beide Spiegel auf dem Tisch. Die schwarzen Stifte zeigen zueinander. Die blauen Stifte kommen mit dem Achsende zuerst hinein."), [.6,-.4,-1], alone=0)
def tilt(y):
    return turned((0,y,0),-45,'x')
for s in sides:
    near = -40*s  # Closer together than on the truck.
    with out(near):
        p(32192,4,120*s,-140,-90)
    with out(near-40*s):
        pin(110*s,-140,-90)
    with out(near,z=-60):
        pin(120*s,-140,-120,'zx',43093)
    HINGE = (0,-140,-90), -45, 'x'
    x,y,z = tilt(-50)
    with out(near+x,y,z):
        p(32062,4,120*s,-170,-90,'yx')
    x,y,z = tilt(-100)
    with out(near+x,y,z):
        beam(2,120*s,-180,-90,'Zy' if s>0 else 'zy')
    HINGE = None

stage(22, (
    "The black pins go into hole 2 of the bent beams, counted from the top. The blue pins point to the front.|"
    "De svarte pinnene går i hull 2 i de bøyde bjelkene, regnet ovenfra. De blå pinnene peker fremover.|"
    "Чёрные штифты входят в отверстие 2 гнутых балок, считая сверху. Синие штифты смотрят вперёд.|"
    "Die schwarzen Stifte stecken in Loch 2 der gebogenen Träger, von oben gezählt. Die blauen Stifte zeigen nach vorn."), [.6,-.4,-1], alone=cab)
for s in sides:
    pull([n for n in since(mirrors) if side(n)==s],80*s)

# ---- page 23
nose = stage(23, (
    "Build the front of the cab on the table. The black pins go into holes 5, 7 and 9 of the 13L beam.|"
    "Bygg fronten på førerhuset på bordet. De svarte pinnene går i hull 5, 7 og 9 i 13L-bjelken.|"
    "Соберите переднюю часть кабины на столе. Чёрные штифты входят в отверстия 5, 7 и 9 балки 13L.|"
    "Baue die Front des Fahrerhauses auf dem Tisch. Die schwarzen Stifte stecken in Loch 5, 7 und 9 des 13L-Trägers."), [.6,-.5,-1], alone=0)
beam(13,0,-140,-130,'yz')
with out(z=-60):
    for x in (-40,0,40):
        pin(x,-140,-140,'zx')

stage(23, (
    "From each end, the grey block sits over holes 2 and 3. Push the red axles in from behind until they are level with the block.|"
    "Fra hver ende sitter den grå blokken over hull 2 og 3. Skyv de røde akslene inn bakfra til de er jevne med blokken.|"
    "С каждого конца серый блок стоит на отверстиях 2 и 3. Вставьте красные оси сзади вровень с блоком.|"
    "Von jedem Ende aus sitzt der graue Block über Loch 2 und 3. Schiebe die roten Achsen von hinten ein, bis sie bündig mit dem Block sind."), [.6,-.5,-1], alone=nose)
for s in sides:
    # p. 23, inset 2. The wedge straddles the rail. Its upper bore runs across the cab.
    p(92907,71,80*s,-160,-130,'zy' if s>0 else 'Zy')
    with out(z=100):
        for x in (80,100):
            p(32062,4,x*s,-140,-130,'zx')

skin = stage(23, (
    "Build the bonnet on the table. The thick ends of the two panels meet at the grey connector.|"
    "Bygg panseret på bordet. De tykke endene av de to panelene møtes ved den grå koblingen.|"
    "Соберите капот на столе. Толстые концы двух панелей сходятся у серого соединителя.|"
    "Baue die Haube auf dem Tisch. Die dicken Enden der zwei Verkleidungen treffen sich am grauen Verbinder."), [.6,-.5,-1], alone=0)
p(48989,71,0,-120,-150,'Zy')
for s in sides:
    with out(70*s):
        p(64683 if s>0 else 64391,15,20*s,-100,-170,'Zy' if s>0 else 'zy')

stage(23, (
    "Look at the part from below. On each side the black pins go into the two holes nearest to the middle.|"
    "Se på delen nedenfra. På hver side går de svarte pinnene i de to hullene nærmest midten.|"
    "Посмотрите на деталь снизу. С каждой стороны чёрные штифты входят в два отверстия ближе к середине.|"
    "Schau das Teil von unten an. Auf jeder Seite stecken die schwarzen Stifte in den zwei Löchern, die der Mitte am nächsten sind."), [.53,.37,-.76], alone=skin)
with out(y=60):
    for s in sides:
        for x in (60,80):
            pin(x*s,-90,-170,'yx')

stage(23, (
    "The middle pin goes into the upper hole of the grey connector. Press the ball pins into the grey blocks from outside.|"
    "Den midterste pinnen går i det øverste hullet i den grå koblingen. Trykk kulepinnene inn i de grå blokkene fra utsiden.|"
    "Средний штифт входит в верхнее отверстие серого соединителя. Шаровые штифты вдавите в серые блоки снаружи.|"
    "Der mittlere Stift steckt im oberen Loch des grauen Verbinders. Drücke die Kugelstifte von außen in die grauen Blöcke."), [.6,-.5,-1], alone=nose)
pull(since(skin),z=-90)
for s in sides:
    with out(50*s):
        pin(90*s,-160,-130,'Xy' if s>0 else 'xy',6628)

stage(23, (
    "Press the end holes of the 13L beam onto the blue pins of the mirrors.|"
    "Trykk endehullene på 13L-bjelken inn på de blå pinnene i speilene.|"
    "Наденьте крайние отверстия балки 13L на синие штифты зеркал.|"
    "Drücke die Endlöcher des 13L-Trägers auf die blauen Stifte der Spiegel."), [.6,-.5,-1], alone=cab)
pull(since(nose),z=-110)

# ---- page 24
stage(24, (
    "Set the front wheels straight. Lower the cab with its rear beams outside the arch. The three blue pins must go between the three yellow half bushes, the black pins into the black L beams.|"
    "Still forhjulene rett. Senk førerhuset med de bakre bjelkene utenfor buen. De tre blå pinnene skal ned mellom de tre gule halvbøssingene, de svarte pinnene i de svarte L-bjelkene.|"
    "Поставьте передние колёса прямо. Опустите кабину так, чтобы её задние балки прошли снаружи арки. Три синих штифта должны войти между тремя жёлтыми полувтулками, чёрные штифты в чёрные L-балки.|"
    "Stelle die Vorderräder gerade. Setze das Fahrerhaus auf, die hinteren Träger außen am Bogen. Die drei blauen Stifte müssen zwischen die drei gelben Halbbuchsen, die schwarzen Stifte in die schwarzen L-Träger."), EYE)
pull(since(cab),y=-120)

stage(24, (
    "Turn the truck around and look from above. Push the four red pins outwards into the bent beams of the cab until their bushes touch the arch.|"
    "Snu bilen rundt og se på den ovenfra. Skyv de fire røde pinnene utover inn i de bøyde bjelkene på førerhuset til kragene ligger inntil buen.|"
    "Разверните машину и посмотрите сверху. Вдвиньте четыре красных штифта наружу в гнутые балки кабины, пока их втулки не упрутся в арку.|"
    "Drehe den Truck herum und schau von oben darauf. Schiebe die vier roten Stifte nach außen in die gebogenen Träger des Fahrerhauses, bis ihre Buchsen am Bogen anliegen."), [.45,-.88,.12], zoom=70)
for s in sides:
    for z in (-10,-30):
        arrow((20*s,-76,z),(64*s,-76,z))

# ---- page 25
for s,text in ((1,(
    "Turn the front towards you again. The grey double pin goes into the two rear holes inside the mudguard (small picture). Then push it into the bend of the arch, one pin into the round hole and one into the long slot.|"
    "Snu fronten mot deg igjen. Den grå dobbeltpinnen går i de to bakerste hullene på innsiden av skjermen (lite bilde). Skyv den så inn i knekken på buen, én pinne i det runde hullet og én i det lange sporet.|"
    "Снова разверните машину передней частью к себе. Серый двойной штифт входит в два задних отверстия внутри крыла (малый рисунок). Затем вставьте его в изгиб арки: один штифт в круглое отверстие, другой в длинную прорезь.|"
    "Drehe die Front wieder zu dir. Der graue Doppelstift steckt in den zwei hinteren Löchern innen im Kotflügel (kleines Bild). Stecke ihn dann in den Knick des Bogens, einen Stift in das runde Loch und einen in den langen Schlitz.")),(-1,(
    "Fit the other mudguard in the same way. Both slope down to the front. When you steer to both sides, the wheels must not touch them.|"
    "Fest den andre skjermen på samme måte. Begge skrår ned fremover. Når du svinger til begge sider, skal hjulene ikke ta borti dem.|"
    "Так же закрепите второе крыло. Оба наклонены вниз к передней части. При повороте в обе стороны колёса не должны их задевать.|"
    "Befestige den anderen Kotflügel genauso. Beide fallen nach vorn ab. Wenn du nach beiden Seiten lenkst, dürfen die Räder sie nicht berühren."))):
    stage(25, text, [.9*s,-.35,-1], zoom=140)
    # Page 25. The block spans the upper corner hole and the slot of the bend,
    # so the guard slopes 45 degrees. Its short, slotted lip points to the rear.
    HINGE = (0,-60,-70), 45, 'x'
    with out(70*s):
        p(32138,71,s*100,-60,-80,'xz')
    with out(130*s):
        p(61070 if s>0 else 61071,15,s*120,-60,-90,'Xy')
    # The two holes are on the inside of the mudguard.
    DETAILS[len(STEPS)] = [([-.75*s,.1,-.66], range(count()-2, count()-2), count()-2, count())]
    PULL[f'{len(STEPS):02}a'] = [([count()], (70*s,0,0))]
    HINGE = None

# ---- page 26
def lying(x, y, z):
    return [x,y,z,0,0,-1]  # The front of the truck points up.

roof = stage(26, (
    "Build the roof on the table. The blue pins go into holes 1, 8 and 15 with the round end, the black pins into holes 2, 3, 13 and 14 from the other side.|"
    "Bygg taket på bordet. De blå pinnene går i hull 1, 8 og 15 med den runde enden, de svarte i hull 2, 3, 13 og 14 fra den andre siden.|"
    "Соберите крышу на столе. Синие штифты входят круглым концом в отверстия 1, 8 и 15, чёрные с другой стороны в отверстия 2, 3, 13 и 14.|"
    "Baue das Dach auf dem Tisch. Die blauen Stifte stecken mit dem runden Ende in Loch 1, 8 und 15, die schwarzen von der anderen Seite in Loch 2, 3, 13 und 14."), lying(-.7,.8,-.8), alone=0)
beam(15,0,-280,10,'Zy')
with out(y=-60):
    for x in (-140,0,140):
        pin(x,-290,10,'Yx',43093)
with out(y=60):
    for s in sides:
        for x in (100,120):
            pin(x*s,-270,10,'yx')

stage(26, (
    "The tips of the three white teeth all point up in the picture.|"
    "Tuppene på de tre hvite tennene peker alle opp på bildet.|"
    "Острия всех трёх белых зубьев на рисунке смотрят вверх.|"
    "Die Spitzen der drei weißen Zähne zeigen im Bild alle nach oben."), lying(-.7,.8,-.8), alone=roof)
with out(y=-70):
    for x in (-140,0,140):
        p(41669,15,x,-300,10,'xy')

stage(26, (
    "The two panels are different. Their smooth sides face outwards. The black pins underneath go into the two holes nearest to the 15L beam.|"
    "De to panelene er forskjellige. De glatte sidene vender utover. De svarte pinnene på undersiden går i de to hullene nærmest 15L-bjelken.|"
    "Панели разные. Их гладкие стороны обращены наружу. Чёрные штифты снизу входят в два отверстия ближе к балке 15L.|"
    "Die zwei Verkleidungen sind verschieden. Ihre glatten Seiten zeigen nach außen. Die schwarzen Stifte unten stecken in den zwei Löchern, die dem 15L-Träger am nächsten sind."), lying(-.7,.8,-.8), alone=roof)
for s in sides:
    with out(y=80):
        p(64393 if s>0 else 64681,15,s*120,-260,10,'Xz')
    with out(y=80,z=60):
        for y in (-220,-200):
            pin(120*s,y,20,'zx')

hinges = stage(26, (
    "Build two mirror images on the table. The blue pin goes in with the axle end. The red axle joins the red block and the grey connector.|"
    "Bygg to speilbilder på bordet. Den blå pinnen settes inn med akselenden. Den røde akselen holder den røde blokken og den grå koblingen sammen.|"
    "Соберите на столе две зеркальные части. Синий штифт вставьте осевым концом. Красная ось соединяет красный блок и серый соединитель.|"
    "Baue zwei spiegelbildliche Teile auf dem Tisch. Der blaue Stift kommt mit dem Achsende hinein. Die rote Achse verbindet den roten Block mit dem grauen Verbinder."), lying(-.7,.8,-.8), alone=0)
for s in sides:
    near = -30*s
    with out(near):
        p(32184,4,s*80,-280,-30,'yx')
    with out(near,45):
        p(32062,4,s*60,-270,-30,'yx')
    with out(near,60):
        pin(100*s,-270,-30,'Yx',43093)
    with out(near,95):
        p(32039,71,s*60,-260,-30,'xz')

stage(26, (
    "The blue pins go into the panels. The grey connectors are on the inside.|"
    "De blå pinnene går inn i panelene. De grå koblingene er på innsiden.|"
    "Синие штифты входят в панели. Серые соединители находятся внутри.|"
    "Die blauen Stifte stecken in den Verkleidungen. Die grauen Verbinder liegen innen."), lying(-.7,.8,-.8), alone=roof)
pull(since(hinges),y=-80)

# ---- page 27
stage(27, (
    "Set a red block upright between each panel and its grey connector. Push the tan axle from outside through the panel, the lower hole of the block and the connector, up to its head. Push the grey ball from outside into the upper hole.|"
    "Sett en rød blokk på høykant mellom hvert panel og den grå koblingen. Skyv den lysebrune akselen fra utsiden gjennom panelet, det nederste hullet i blokken og koblingen, helt til hodet. Skyv den grå kulen utenfra inn i det øverste hullet.|"
    "Поставьте красный блок вертикально между каждой панелью и серым соединителем. Проденьте бежевую ось снаружи через панель, нижнее отверстие блока и соединитель до упора. Серый шар вставьте снаружи в верхнее отверстие.|"
    "Stelle einen roten Block aufrecht zwischen jede Verkleidung und ihren grauen Verbinder. Schiebe die beige Achse von außen durch die Verkleidung, das untere Loch des Blocks und den Verbinder bis zum Kopf. Stecke die graue Kugel von außen in das obere Loch."), lying(-.7,.8,-.8), alone=roof)
for s in sides:
    # The tan pivot passes through the white side panel, red carrier and grey bush.
    p(32184,4,s*80,-240,-50,'xz')
    with out(50*s):
        p(2736,71,s*90,-240,-70,'Xy' if s>0 else 'xy')
    with out(100*s):
        p(6587,28,s*80,-240,-30,'xy' if s>0 else 'Xy')

visor = stage(27, (
    "Build the visor on the table. Each black pin goes into the middle one of the three holes.|"
    "Bygg solskjermen på bordet. Hver svarte pinne går i det midterste av de tre hullene.|"
    "Соберите козырёк на столе. Каждый чёрный штифт входит в среднее из трёх отверстий.|"
    "Baue die Blende auf dem Tisch. Jeder schwarze Stift steckt im mittleren der drei Löcher."), lying(-.41,.82,-.41), alone=0)
p(48989,71,0,-260,-70,'yz')
for s in sides:
    with out(70*s):
        p(64391 if s>0 else 64683,15,20*s,-280,-50,'yz' if s>0 else 'Yz')
    with out(70*s,z=60):
        pin(80*s,-280,-40,'zx')

stage(27, (
    "The black pins go into the middle holes of the two red blocks that lie flat.|"
    "De svarte pinnene går i midthullene på de to røde blokkene som ligger flatt.|"
    "Чёрные штифты входят в средние отверстия двух красных блоков, которые лежат плашмя.|"
    "Die schwarzen Stifte stecken in den mittleren Löchern der zwei roten Blöcke, die flach liegen."), lying(-.65,.62,-.45), alone=roof)
pull(since(visor),z=-90)

# ---- page 28
stage(28, (
    "Put the rechargeable battery or six AA batteries into the EV3 first. Lay it on its screen with ports A to D on the left. On each side, the hole farthest from you stays empty.|"
    "Sett først det oppladbare batteriet eller seks AA-batterier i EV3. Legg den på skjermen med port A til D til venstre. På hver side står hullet lengst fra deg tomt.|"
    "Сначала вставьте в EV3 аккумулятор или шесть батареек AA. Положите его экраном вниз, портами A–D влево. С каждой стороны самое дальнее от вас отверстие остаётся пустым.|"
    "Setze zuerst den Akku oder sechs AA-Batterien in den EV3 ein. Lege ihn auf das Display, die Anschlüsse A bis D links. Auf jeder Seite bleibt das von dir am weitesten entfernte Loch frei."), lying(-.7,.8,-.8), alone=roof)
pull(range(first(roof),count()+1),z=-100)
p(95646,15,0,-180,110,'yZ')
brick = count()

feet = stage(28, (
    "Build two mirror images on the table. The two black pins on one side are for the EV3. On the other side, the blue pin goes into the end hole with its axle end and the black pin into hole 3 counted from there.|"
    "Bygg to speilbilder på bordet. De to svarte pinnene på den ene siden er til EV3. På den andre siden går den blå pinnen i endehullet med akselenden, og den svarte i hull 3 regnet derfra.|"
    "Соберите на столе две зеркальные части. Два чёрных штифта с одной стороны нужны для EV3. С другой стороны синий штифт входит осевым концом в крайнее отверстие, чёрный в третье отверстие, считая от него.|"
    "Baue zwei spiegelbildliche Teile auf dem Tisch. Die zwei schwarzen Stifte auf einer Seite sind für den EV3. Auf der anderen Seite steckt der blaue Stift mit dem Achsende im Endloch und der schwarze in Loch 3, von dort gezählt."), lying(-.7,.8,-.8), alone=0)
for s in sides:
    p(32140,0,s*20,-80,90,'zY' if s>0 else 'zy')
    with out(y=-60):
        for z in (90,110):
            pin(80*s,-90,z,'yx')
    with out(y=60):
        pin(60*s,-70,90,'yx')
        pin(20*s,-70,90,'Yx',43093)

stage(28, (
    "Press both parts into the side of the EV3 that faces you, the one with the speaker. The two blue pins are next to each other in the middle.|"
    "Trykk begge delene inn i den siden av EV3 som vender mot deg, den med høyttaleren. De to blå pinnene er ved siden av hverandre på midten.|"
    "Вдавите обе части в ту сторону EV3, которая обращена к вам, с динамиком. Два синих штифта стоят рядом посередине.|"
    "Drücke beide Teile in die Seite des EV3, die zu dir zeigt, die mit dem Lautsprecher. Die zwei blauen Stifte sitzen in der Mitte nebeneinander."), lying(-.7,.8,-.8), alone=roof)
pull(since(feet),y=90)

# ---- page 29
stage(29, (
    "Turn the truck around, with the rear towards you. The screen faces you. Hold the sensor cable aside and press the four pins into the rear side of the grey frame, right in front of the black 9L beam.|"
    "Snu bilen rundt, med baksiden mot deg. Skjermen vender mot deg. Hold sensorkabelen unna, og trykk de fire pinnene inn i baksiden av den grå rammen, rett foran den svarte 9L-bjelken.|"
    "Разверните машину задней частью к себе. Экран смотрит на вас. Отведите кабель датчика и вдавите четыре штифта в заднюю сторону серой рамы, прямо перед чёрной балкой 9L.|"
    "Drehe den Truck herum, das Heck zu dir. Das Display zeigt zu dir. Halte das Sensorkabel zur Seite und drücke die vier Stifte in die Rückseite des grauen Rahmens, direkt vor dem schwarzen 9L-Träger."), [.53,-.37,.76])
pull(since(roof),y=-130)

stage(29, (
    "Turn the front towards you. Snap each link onto the black ball below first, then onto the grey ball above.|"
    "Snu fronten mot deg. Knepp hvert stag først på den svarte kulen nede, så på den grå kulen oppe.|"
    "Разверните машину передней частью к себе. Защёлкните каждую тягу сначала на нижнем чёрном шаре, затем на верхнем сером.|"
    "Drehe die Front zu dir. Raste jede Stange zuerst unten auf der schwarzen Kugel ein, dann oben auf der grauen."), EYE)
for s in sides:
    with out(60*s):
        p(32005,0,101*s,-160,-130,'Yx',53.130102354)
    for y,z in ((-160,-130),(-240,-70)):
        arrow((150*s,y,z),(112*s,y,z))

# ---- pages 30 to 32
stage(30, (
    "Turn the rear towards you. Lead the sensor cable from between the motors over the left motor to port 4. It is the lowest port on the left.|"
    "Snu baksiden mot deg. Før sensorkabelen fra mellomrommet mellom motorene over venstre motor til port 4. Det er den nederste porten til venstre.|"
    "Разверните машину задней частью к себе. Проведите кабель датчика из промежутка между моторами над левым мотором к порту 4. Это самый нижний порт слева.|"
    "Drehe das Heck zu dir. Führe das Sensorkabel zwischen den Motoren heraus und über den linken Motor zu Anschluss 4. Das ist der unterste Anschluss links."), [.9,-.6,1])
pull([sensor, brick])

stage(31, (
    "Look at the truck from behind. Plug a 25 cm cable into each large motor from the front (small picture from below). Lead the cable of the left motor under the EV3 to port B on the right. Lead the cable of the right motor up beside it to port C.|"
    "Se på bilen bakfra. Sett en 25 cm-kabel i hver av de store motorene forfra (lite bilde nedenfra). Før kabelen fra venstre motor under EV3-klossen til port B på høyre side. Før kabelen fra høyre motor opp ved siden av til port C.|"
    "Смотрите на машину сзади. Подключите к каждому большому мотору спереди кабель 25 см (малый рисунок снизу). Кабель левого мотора проведите под блоком EV3 направо к порту B. Кабель правого мотора проведите рядом вверх к порту C.|"
    "Schau von hinten auf den Truck. Stecke in jeden großen Motor von vorn ein 25-cm-Kabel (kleines Bild von unten). Führe das Kabel des linken Motors unter dem EV3-Stein nach rechts zu Anschluss B. Führe das Kabel des rechten Motors daneben nach oben zu Anschluss C."), [-.8,-.6,1])
CABLES[len(STEPS)] = {'25 cm': 2}
pull([*drives, brick])
look([0,.79,-.61])

stage(32, (
    "Plug a 25 cm cable into the medium motor and lead it up through the rear grey frame to port A. When you steer to both sides, no cable may touch a wheel or the steering. For remote control you also need the IR beacon.|"
    "Sett en 25 cm-kabel i den mellomstore motoren, og før den opp gjennom den bakre grå rammen til port A. Når du svinger til begge sider, skal ingen kabel ta borti hjul eller styring. For å fjernstyre bilen trenger du også IR-senderen.|"
    "Подключите кабель 25 см к среднему мотору и проведите его вверх через заднюю серую раму к порту A. При повороте в обе стороны кабели не должны задевать колёса и рулевое управление. Для дистанционного управления нужен ещё ИК-маяк.|"
    "Stecke ein 25-cm-Kabel in den mittleren Motor und führe es durch den hinteren grauen Rahmen nach oben zu Anschluss A. Wenn du nach beiden Seiten lenkst, darf kein Kabel Räder oder Lenkung berühren. Zum Fernsteuern brauchst du noch die IR-Fernsteuerung."), [-.8,-.6,1])
CABLES[len(STEPS)] = {'25 cm': 1}
pull([1, brick])
look([.1,-.81,.57], [40, 40, 40, 38.83])

# Change the batteries: our own steps, with the fewest parts to take off. The EV3 comes up out of the grey frame with
# the roof on. On the model it is free once the two links are off the grey balls. Then the roof comes off the lid.
FINISHED, LAST = len(STEPS), len(STEPS)+7
EXTRA = [(FINISHED+1, ['Change the batteries', 'Bytt batterier', 'Замена батареек', 'Batterien wechseln'])]
OFF, GONE = {FINISHED+1, FINISHED+2, FINISHED+3, FINISHED+4}, []
BARE = {FINISHED+3}  # A second row of arrows would seem to lift the roof off the EV3.
ROOF, BLOCK = range(first(roof), brick), [brick, *range(first(feet), first(feet+2))]
top, links = [*ROOF, *BLOCK], [count()-1, count()]
GONE.append((FINISHED+4, FINISHED+5, [n for n in range(1, count()+1) if n not in top]))
GONE.append((FINISHED+5, FINISHED+5, ROOF))

stage(32, (
    "Follow these steps only to change AA batteries. The rechargeable battery is charged in the finished truck. Switch off the EV3. Unplug cables A, B and C on the right and cable 4 on the left (small picture).|"
    "Følg disse trinnene bare når du skal bytte AA-batterier. Det oppladbare batteriet lades i den ferdige bilen. Slå av EV3. Trekk ut kabel A, B og C til høyre og kabel 4 til venstre (lite bilde).|"
    "Эти шаги нужны только для замены батареек AA. Аккумулятор заряжается прямо в готовой машине. Выключите EV3. Отсоедините справа кабели A, B и C, а слева кабель 4 (малый рисунок).|"
    "Folge diesen Schritten nur, um AA-Batterien zu wechseln. Der Akku wird im fertigen Truck geladen. Schalte den EV3 aus. Ziehe rechts die Kabel A, B und C und links das Kabel 4 ab (kleines Bild)."), [-.41,-.57,.71])
look([.9,-.6,1])

stage(32, (
    "Turn the front towards you. Pull the upper end of each link outwards off the grey ball. The links stay on the black balls.|"
    "Snu fronten mot deg. Trekk den øverste enden av hvert stag utover av den grå kulen. Stagene blir sittende på de svarte kulene.|"
    "Разверните машину передней частью к себе. Снимите верхний конец каждой тяги с серого шара, потянув наружу. Тяги остаются на чёрных шарах.|"
    "Drehe die Front zu dir. Ziehe das obere Ende jeder Stange nach außen von der grauen Kugel. Die Stangen bleiben auf den schwarzen Kugeln."), EYE)
pull(links)
for s in sides:
    arrow((112*s,-240,-70),(165*s,-240,-70))

stage(32, (
    "Turn the rear towards you. Hold the EV3 with the roof and lift it straight up out of the grey frame.|"
    "Snu baksiden mot deg. Hold EV3 sammen med taket, og løft rett opp av den grå rammen.|"
    "Разверните машину задней частью к себе. Возьмите EV3 вместе с крышей и поднимите прямо вверх из серой рамы.|"
    "Drehe das Heck zu dir. Halte den EV3 mit dem Dach fest und hebe ihn gerade nach oben aus dem grauen Rahmen."), [.8,-.5,1])
pull(top,y=-130)

stage(32, (
    "Lay the EV3 on its screen. Pull the roof off in one piece. Its four black pins come out of the EV3.|"
    "Legg EV3 på skjermen. Trekk av taket i ett stykke. De fire svarte pinnene kommer ut av EV3.|"
    "Положите EV3 экраном вниз. Снимите крышу целиком. Её четыре чёрных штифта выйдут из EV3.|"
    "Lege den EV3 auf das Display. Ziehe das Dach in einem Stück ab. Seine vier schwarzen Stifte kommen aus dem EV3 heraus."), lying(-.7,.8,-.8))
pull(ROOF,z=-100)

stage(32, (
    "Now the battery lid is free. Open it and put in six new AA batteries, or the rechargeable battery. Close it.|"
    "Nå er batterilokket fritt. Åpne det, og sett i seks nye AA-batterier eller det oppladbare batteriet. Lukk igjen.|"
    "Теперь крышка батарейного отсека свободна. Откройте её и вставьте шесть новых батареек AA или аккумулятор. Закройте отсек.|"
    "Jetzt ist der Batteriedeckel frei. Öffne ihn und setze sechs neue AA-Batterien oder den Akku ein. Schließe das Fach."), lying(-.7,.8,-.8))
pull(BLOCK)

stage(32, (
    f"Press the roof onto the EV3 as in step {feet-1}. Lay the sensor cable out to the back between the motors and the three motor cables to the right. Press the EV3 into the grey frame, no cable may be pinched.|"
    f"Trykk taket på EV3 som i trinn {feet-1}. Legg sensorkabelen ut bakover mellom motorene og de tre motorkablene til høyre. Trykk EV3 inn i den grå rammen, ingen kabel må komme i klem.|"
    f"Прижмите крышу к EV3, как в шаге {feet-1}. Выведите кабель датчика назад между моторами, а три кабеля моторов вправо. Вдавите EV3 в серую раму, не защемите кабели.|"
    f"Drücke das Dach auf den EV3 wie in Schritt {feet-1}. Lege das Sensorkabel zwischen den Motoren nach hinten heraus und die drei Motorkabel nach rechts. Drücke den EV3 in den grauen Rahmen und klemme kein Kabel ein."), [.8,-.5,1])
pull(top,y=-130)

stage(32, (
    f"Snap each link onto its grey ball again. Plug in the cables as in steps {FINISHED-2} to {FINISHED}, cable 4 on the left and cables A, B and C on the right.|"
    f"Knepp hvert stag på den grå kulen igjen. Sett i kablene som i trinn {FINISHED-2} til {FINISHED}, kabel 4 til venstre og kabel A, B og C til høyre.|"
    f"Снова защёлкните каждую тягу на сером шаре. Подключите кабели, как в шагах {FINISHED-2}–{FINISHED}: кабель 4 слева, кабели A, B и C справа.|"
    f"Raste jede Stange wieder auf ihrer grauen Kugel ein. Stecke die Kabel an wie in den Schritten {FINISHED-2} bis {FINISHED}, Kabel 4 links und die Kabel A, B und C rechts."), [-.41,-.57,.71])
look([.9,-.6,1])
look(EYE)
pull(links)
for s in sides:
    arrow((165*s,-240,-70),(112*s,-240,-70))
assert len(STEPS) == LAST

# Holes that the main picture hides show their rings from another side.
for step, *options in (
        (1, (-.42,-.17,-.89)), (3, (.66,-.37,-.66)), (8, (.66,-.37,-.66)),
        (12, (-.45,-.88,-.12)), (18, (.53,-.37,-.76)), (20, (.61,-.74,.28)), (25, (.35,-.57,-.74)),
        (26, (-.74,-.57,.35)), (29, (-.33,-.88,.33), 0, 40), (52, (.74,-.57,.35)), (55, (.74,-.57,.35), 0, 60),
        (56, (.2,-.88,.43), 0, 60), (60, (.67,-.57,-.47)), (65, (.6,.6,-1)), (69, (-.78,-.4,-1)), (80, (.78,-.52,1)), (79, (-.76,-.37,.53)), (81, (-.53,-.37,-.76)), (87, (-.56,-.17,-.81))):
    again(globals(), step, *options)
del PULL['29a']  # This one is for the red pins. The red axles are in.
# The same side as the main picture, closer, where a whole truck makes the rings small.
for step in (22, 23, 34, 35, 41, 47, 50, 58, 73, 88):
    again(globals(), step, STEPS[step-1][4][:3], close=40)
again(globals(), LAST-1, (.53,-.37,.76), close=40)
ZOOM |= {'24': 40, '28': 40, '29': 40, '75': 120, '76': 120}
# How far the shafts go in. turn stands an upright shaft on end, as in the step.
section(SECTIONS, 6, 21, 1, 19, 22, 23, width=90)
section(SECTIONS, 7, 20, 1, 19, 24, 25, 26, width=90)
section(SECTIONS, 13, 41, 39, 38, 40, eye=(0,0,-1), width=90, turn=1)
section(SECTIONS, 18, 41, 25, 39, 38, 40, 60, 61, eye=(0,0,-1), width=90, turn=1)
section(SECTIONS, 33, 104, 109, 99, 105, 111, eye=(0,0,-1), width=90)
section(SECTIONS, 49, 145, 150, 146, 152, eye=(0,0,-1), width=90)
section(SECTIONS, 50, 145, 150, 72, 137, 146, 152, eye=(0,0,-1), width=90)
section(SECTIONS, 61, 177, 174, 178, 181, 182, eye=(1,0,0), turn=1)
section(SECTIONS, 64, 188, 187, 192, 174, 193, 194, eye=(1,0,0), width=80, turn=-1)


def SWEEP(step):
    """The front wheels steered to both sides, for the check of the cables."""
    if step < 35:
        return []
    moves = []
    for i in range(first(32), first(34)):
        x = 120*side(i)
        for angle in (-30, -15, 15, 30):
            moves.append((i, lambda at, m, x=x, angle=angle: (
                [a+b for a, b in zip((x, 0, -70), turned([a-b for a, b in zip(at, (x, 0, -70))], angle, 'y'))],
                turned(m, angle, 'y'))))
    return moves


# Ways of the flat cables from the device to the EV3 with their first step, see cables.py.
LEADS = {
    "4": dict(cm=25, device=164, brick=264, ways=[
        (56, dict(ends="device", points=[(0, -34, -70), (5.5, -11.2, -123.4), (-17.9, -80.4, -2.9),
            (-22, -80.1, 23.3), (-18.5, -45.9, 62.1), (-11.3, -39.4, 94.3), (6.4, -46.5, 162.4), (23.3, -65.6, 201.7),
            (57.3, -90.3, 237.6), (109, -110.2, 254.2), (189.9, -130, 263.9)],
            flat={2: (0.96, -0.25, -0.11), 3: (0.53, 0.24, 0.81), 4: (1, 0.07, 0.03), 5: (0.78, 0.21, 0.59),
                  6: (0.87, -0.38, 0.3), 7: (0.61, -0.75, 0.26), 8: (-0.3, -0.86, -0.42)},
            level=[[0, 1, 0], [0, -1, 0]])),
        (90, dict(ends="device brick", points=[(0, -34, -70), (98.2, -58.6, -48.4), (0.2, -83.2, 4.6),
            (-0.8, -65.7, 41.4), (5, -56.9, 45.9), (8.3, -40.5, 111.4), (14.5, -66.6, 172.9), (60.9, -79.7, 166.8),
            (187.3, -92.1, 144.1), (175.6, -121.7, 98.4), (115, -108.6, 94.2), (130, -123, 92)],
            flat={2: (0.94, -0.01, 0.35), 3: (0.64, -0.7, 0.32), 4: (0.71, -0.7, 0.07), 5: (0.99, -0.1, 0.01),
                  6: (-0.03, 1, -0.07), 7: (1, 0.03, -0.03), 8: (-0.38, 0.88, 0.3), 9: (-0.65, 0.14, -0.74)},
            carry=[0, 240])),
        (93, dict(ends="device", points=[(0, -34, -70), (4.8, -11.3, -123.6), (-14.3, -81.6, -0.8),
            (-21.3, -80.8, 23.4), (-18.5, -45.9, 62.3), (-12.3, -39.3, 92.8), (6.5, -47.4, 156.2),
            (25.7, -67.2, 200.3), (57.7, -89.5, 237.6), (104.5, -110, 260.3), (182, -133.3, 283.7)],
            flat={2: (0.98, -0.12, -0.16), 3: (0.5, 0.12, 0.86), 4: (1, 0.06, 0.05), 5: (0.76, 0.2, 0.61),
                  6: (0.82, -0.39, 0.41), 7: (0.53, -0.85, -0.04), 8: (-0.36, -0.88, -0.3)},
            level=[[0, 1, 0], [0, -1, 0]])),
    ]),
    "B": dict(cm=25, device=72, brick=264, ways=[
        (91, dict(ends="device brick", points=[(80, -19, 100), (192.5, -33.7, 64.8), (101.3, -46.6, 44),
            (98.3, -80.3, 120.4), (52.1, -78.5, 134), (10.3, -77.8, 130.5), (-47.8, -83.4, 131.3),
            (-103.9, -84, 130.9), (-126.9, -86.2, 131.7), (-162.3, -149.4, 132.9), (-171.8, -177.7, 127.2),
            (-126, -166.3, 65.2), (-130, -209, 92)],
            flat={2: (0.43, 0.86, -0.27), 3: (0.39, -0.58, 0.72), 4: (-0.52, -0.55, 0.66), 5: (-0.83, -0.11, 0.54),
                  6: (-0.15, 0, 0.99), 7: (0.55, 0.27, 0.8), 8: (-0.08, 0.06, 0.99), 9: (0.84, -0.06, 0.54),
                  10: (0.34, -0.4, 0.85)}, carry=[0, 260])),
        (93, dict(ends="device", points=[(80, -19, 100), (205, -44.2, 100.8), (101.3, -46.6, 44),
            (98.3, -80.3, 120.4), (52.1, -78.5, 134), (10.3, -77.8, 130.5), (-47.8, -83.4, 131.3),
            (-102.9, -85, 131.4), (-123.6, -94.8, 138.6), (-159.4, -126.7, 136.3), (-163.2, -177, 147.9),
            (-215.6, -193.7, 125.6), (-233, -201.6, 109.6)],
            flat={2: (0.71, 0.69, 0.1), 3: (0.72, -0.67, -0.16), 4: (-0.52, -0.55, 0.66), 5: (0.21, -0.17, 0.96),
                  6: (0.75, -0.52, 0.42), 7: (0.9, -0.34, 0.27), 8: (-0.01, -0.7, 0.71), 9: (0.17, 0.86, 0.47),
                  10: (0.19, 0.59, 0.79)},
            level=[[0.0, -1.0, 0.0], [0.0, 0.0, 1.0]])),
    ]),
    "C": dict(cm=25, device=74, brick=264, ways=[
        (91, dict(ends="device brick", points=[(-80, -19, 100), (-148.2, -92.3, 124.5), (-123.4, -70.8, 70.2),
            (-143.3, -70.1, 111.9), (-164.5, -56.4, 136.8), (-285, -108.4, 183.5), (-233.4, -116.1, 57.5),
            (-130, -181, 92)],
            flat={2: (0.98, -0.19, 0.07), 3: (0.71, -0.52, 0.47), 4: (0.12, -0.57, 0.81), 5: (0.68, -0.51, 0.53)})),
        (93, dict(ends="device", points=[(-80, -19, 100), (-148.2, -92.3, 124.5), (-123.4, -70.8, 70.2),
            (-150.8, -79.3, 98.6), (-180.5, -65.7, 177.3), (-299.2, -137.3, 199.2), (-226, -174.7, 100),
            (-190, -181, 92)],
            flat={2: (0.71, -0.5, 0.49), 3: (0.67, -0.72, 0.18), 4: (0.51, -0.82, 0.28), 5: (0.5, -0.6, 0.63)},
            level=[[0.0, -1.0, 0.0], [0.0, 0.0, 1.0]])),
    ]),
    "A": dict(cm=25, device=1, brick=264, ways=[
        (92, dict(ends="device brick", points=[(0, -2, 172), (-23.1, -61.5, 165.1), (-16.5, -53.1, 209.3),
            (-18.1, -85, 206.1), (-91.9, -132.3, 225.4), (-129.2, -147.3, 227.9), (-179.2, -174.2, 229.7),
            (-217.3, -240.1, 184.2), (-126.9, -222.9, 71.9), (-130, -237, 92)],
            flat={2: (-0.72, -0.64, -0.27), 3: (-0.51, -0.01, -0.86), 4: (-0.4, 0.45, -0.8), 5: (-0.36, 0.7, -0.61),
                  6: (-0.09, 0.56, -0.82), 7: (-0.85, 0.38, 0.37)}, carry=[300, 0])),
        (93, dict(ends="device", points=[(0, -2, 172), (-23.1, -61.5, 165.1), (-16.5, -53.1, 209.3),
            (-18.1, -85, 206.1), (-91.1, -131.9, 225.1), (-118.2, -145.1, 228.1), (-155.3, -166.7, 219.7),
            (-248.5, -242.6, 207.2), (-235, -237, 92), (-191.2, -240.7, 84.8)],
            flat={2: (-0.72, -0.64, -0.27), 3: (-0.51, -0.01, -0.86), 4: (0.2, 0.65, -0.73), 5: (-0.43, 0.83, -0.35),
                  6: (-0.49, 0.79, -0.37), 7: (-0.74, 0.58, 0.33)},
            level=[[0.0, -1.0, 0.0], [0.0, 0.0, 1.0]])),
    ]),
}
for port, step, since in (("4", 99, 90), ("B", 99, 91), ("C", 99, 91), ("A", 99, 92)):  # The same way again.
    LEADS[port]["ways"].append((step, dict(LEADS[port]["ways"])[since]))
# End of the ways.
