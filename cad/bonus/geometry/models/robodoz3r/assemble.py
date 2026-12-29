"""ROBODOZ3R by Mark Crosbie, instructions with Philippe "Philo" Hurbain. The front faces -Z, the speaker side +X."""
import sys
from pathlib import Path
from math import acos, atan2, cos, degrees, hypot, pi, sin, radians
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import basis, part

STEPS = []
EYE = [.78, -.52, -1]
# The four sides from which the booklet shows the robot.
FRONT_LEFT, FRONT_RIGHT, REAR_LEFT, REAR_RIGHT = [1,-.6,-1], [-1,-.6,-1], [1,-.6,1], [-1,-.6,1]
UPSIDE_DOWN = [1,.6,1,0,1,0]  # From behind, for a sensor that lies on its head.
MARKS = True
FOCUS, DETAILS, PARKED, PULL, ARROWS, ZOOM, CABLES = {}, {}, {}, {}, {}, {}, {}  # See bonus.py.
SHA256 = '59e660be8c1bacc43d7dae3153ec19cea93a960012127375f1d08e3dc534f2d8'
SITE = dict(title='ROBODOZ3R', designer='Mark Crosbie, Philippe "Philo" Hurbain', cables={'25 cm': 3, '35 cm': 2}, ports={
    'A': ['medium motor, blade', 'mellomstor motor, skjær', 'средний мотор, отвал', 'mittlerer Motor, Schild'],
    'B': ['large motor, right track (USB side)', 'stor motor, høyre belte (USB-siden)', 'большой мотор, правая гусеница (сторона USB)', 'großer Motor, rechte Kette (USB-Seite)'],
    'C': ['large motor, left track (speaker side)', 'stor motor, venstre belte (høyttalersiden)', 'большой мотор, левая гусеница (сторона динамика)', 'großer Motor, linke Kette (Lautsprecherseite)'],
    '1': ['touch sensor', 'trykksensor', 'датчик касания', 'Berührungssensor'],
    '4': ['infrared sensor', 'infrarød sensor', 'инфракрасный датчик', 'Infrarotsensor']})
WHITE, BLACK, RED, BLUE, GREY, DARK, TAN, GOLD, YELLOW = 15,0,4,1,71,72,19,28,14
sides = (-1,1)
WAY = 0,0,0
BOX, MORE = 'box', 'more'
unit = None  # Step that began the unit on the table.
docked = ()  # The #n of the last unit that dock() moved.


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


def count():
    return sum(len(step[3]) for step in STEPS)


def way(x=0, y=0, z=0):
    """Draw the next parts of this step pulled back by this much."""
    global WAY
    WAY = x,y,z


def pulled():
    return PULL.setdefault(f'{len(STEPS):02}', [])


def dock(x=0, y=0, z=0):
    """The unit from the table goes in now. Draw it in full colour and pulled back.

    It keeps its colour in the steps after it, as long as they call dock() too.
    """
    global docked
    if start := FOCUS.get(len(STEPS)-1):
        docked = range(1+sum(len(step[3]) for step in STEPS[:start-1]), count()+1)
    pulled().append((docked, (x,y,z)))


def apart(*moves):
    """Pull parts of this step apart. Moves name them from 1 on in this step."""
    base = count()-len(rows)
    pulled().extend(([base+i for i in ids], vector) for ids,vector in moves)


def aim(*points):
    """An arrow of its own."""
    ARROWS.setdefault(f'{len(STEPS):02}', []).append(points)


def behind(eye, part=None, x=0, end=0):
    """Draw the step from the side where the holes of the part that goes on last can be seen.

    part is counted from 1 in this step and comes in from x. The last parts stay out with end=-1.
    Without part the whole robot is drawn as in the main picture.
    """
    base = count()-len(rows)
    label = f'{len(STEPS):02}'
    DETAILS[len(STEPS)] = [(eye, [] if part else range(base), base, count()+end)]
    PULL[label+'a'] = [([base+part], (x,0,0))] if part else PULL[label]


def near(distance=150):
    """Frame the new parts with this much of the robot around them."""
    ZOOM[f'{len(STEPS):02}'] = distance


def slip(end, shift):
    """Draw the last part beside its seat and aim an arrow from there at the point end on the same line.

    For an axle and a hollow red pin: pull() takes the axle for the hole and refuses.
    """
    step, x = len(STEPS), rows[-1].split()[2]
    y,z = map(float, rows[-1].split()[3:5])
    PARKED[count()] = step, (shift,0,0)
    side = 1 if shift>0 else -1
    ARROWS.setdefault(f'{step:02}', []).append([(float(x)+shift-30*side,y,z), (end+2*side,y,z)])


def matrix(code, angle=0, axis='x'):
    # First two local axes in world space, third chosen by the right-hand rule.
    if len(code) == 2:
        u,v = code
        w = next(a for a in 'xyz' if a not in code.lower())
        code += w if ((u+v+w).lower() in ('xyz','yzx','zxy')) == (u.isupper()==v.isupper()) else w.upper()
    m = list(basis(code))
    i = ('xyz'.index(axis)+1)%3
    j = (i+1)%3
    c,s = cos(radians(angle)), sin(radians(angle))
    for a,b in zip(range(i*3,i*3+3),range(j*3,j*3+3)):
        m[a],m[b] = c*m[a]-s*m[b], s*m[a]+c*m[b]
    return m


def p(pid, col, x, y, z, code='xy', angle=0, axis='x'):
    part(rows, pid, col, x, y, z, matrix(code,angle,axis) if isinstance(code,str) else code)
    if any(WAY):
        pulled().append(([count()], WAY))


def pin(x,y,z,code='xy',pid=2780,*,roll=0):
    p(pid, {2780:0,6558:1,43093:1,32054:4,3673:71,6628:0,87082:71,32556:19}[pid], x,y,z,code,roll)


def beam(n,x,y,z,code='xy',col=0,angle=0,axis='x'):
    p({2:60483,3:32523,5:32316,7:32524,9:40490,11:32525,13:41239,15:32278}[n],
      col,x,y,z,code,angle,axis)


def out(s):
    # Local +X points away from the robot. That is the cross end of 43093 and the long end of 6558.
    return 'xy' if s>0 else 'Xy'


def into(s):
    return out(-s)


stage(2,3,FRONT_LEFT,"""
Put the charged rechargeable battery or six AA batteries into the EV3. Lay the EV3 on its screen, ports A to D are the front of the robot. Push a black pin into the outer hole at each corner.
Sett det oppladede batteriet eller seks AA-batterier i EV3. Legg EV3 med skjermen ned, portene A til D er fronten på roboten. Skyv en svart pinne inn i det ytterste hullet i hvert hjørne.
Вставьте в EV3 заряженный аккумулятор или шесть батареек AA. Положите EV3 экраном вниз, сторона с портами A–D будет передом робота. В каждом углу вставьте чёрный штифт в крайнее наружное отверстие.
Setze den geladenen Akku oder sechs AA-Batterien in den EV3 ein. Lege den EV3 auf das Display, die Anschlüsse A bis D sind vorn am Roboter. Stecke in jeder Ecke einen schwarzen Stift in das äußere Loch.
""")
p(95646,15,0,0,0,'xY')
way(y=-70)
for s in sides:
    for z in (-120,120):
        pin(60*s,-90,z,'yx')

stage(3,3,[.58,-.57,-.58],"""
Press a 13L beam onto the two pins on each side.
Trykk en 13L-bjelke på de to pinnene på hver side.
Наденьте с каждой стороны балку 13L на два штифта.
Drücke auf jeder Seite einen 13L-Träger auf die zwei Stifte.
""")
way(y=-70)
for s in sides:
    beam(13,60*s,-100,0)

stage(4,4,[.58,-.57,-.58],"""
Count the holes from the front. Long blue pins go into holes 2 and 4, short end first. Black pins go into holes 6 and 9.
Tell hullene forfra. Lange blå pinner skal i hull 2 og 4 med den korte enden først. Svarte pinner skal i hull 6 og 9.
Считайте отверстия спереди. Длинные синие штифты вставьте в отверстия 2 и 4 коротким концом. Чёрные штифты вставьте в отверстия 6 и 9.
Zähle die Löcher von vorn. Lange blaue Stifte kommen in Loch 2 und 4, kurzes Ende zuerst. Schwarze Stifte kommen in Loch 6 und 9.
""")
way(y=-70)
for s in sides:
    for z in (-100,-60):
        pin(60*s,-120,z,'Yx',6558)
    for z in (-20,40):
        pin(60*s,-110,z,'yx')

stage(4,4,FRONT_LEFT,"""
Press a 5L beam onto the three front pins on each side. The black pin behind them stays free.
Trykk en 5L-bjelke på de tre fremste pinnene på hver side. Den svarte pinnen bak dem står fri.
Наденьте с каждой стороны балку 5L на три передних штифта. Чёрный штифт за ними остаётся свободным.
Drücke auf jeder Seite einen 5L-Träger auf die drei vorderen Stifte. Der schwarze Stift dahinter bleibt frei.
""")
way(y=-80)
for s in sides:
    beam(5,60*s,-120,-60)

stage(5,5,FRONT_LEFT,"""
Press a 3L beam onto the long blue pins on each side.
Trykk en 3L-bjelke på de lange blå pinnene på hver side.
Наденьте с каждой стороны балку 3L на длинные синие штифты.
Drücke auf jeder Seite einen 3L-Träger auf die langen blauen Stifte.
""")
way(y=-70)
for s in sides:
    beam(3,60*s,-140,-80)

stage(5,5,FRONT_LEFT,"""
Plug a 25 cm cable into port A. Plug a 35 cm cable into port B and another into port C. Lay A and B along the outside of the 13L beam on the USB side and C along the speaker side, loose ends to the back.
Sett en 25 cm kabel i port A. Sett en 35 cm kabel i port B og en til i port C. Legg A og B langs utsiden av 13L-bjelken på USB-siden og C langs høyttalersiden, med de løse endene bakover.
Подключите кабель 25 см к порту A. Подключите по кабелю 35 см к портам B и C. Проложите A и B снаружи вдоль балки 13L со стороны USB, а C со стороны динамика, свободными концами назад.
Stecke ein 25-cm-Kabel in Anschluss A. Stecke je ein 35-cm-Kabel in Anschluss B und C. Lege A und B außen am 13L-Träger auf der USB-Seite entlang und C auf der Lautsprecherseite, die losen Enden nach hinten.
""")
CABLES[len(STEPS)] = {'25 cm': 1, '35 cm': 2}
# The rechargeable battery leaves no room under the lift motor. The cables lie in the
# free strip between the 13L beams and the edge of the EV3, X=70 to 90. LEADS holds their ways.

# Pages 6–9. Lift motor.
stage(6,6,FRONT_LEFT,"""
Build the lift motor on the table. Hold the medium motor with the red hub towards you and the three holes below. Press a grey block with four pins onto each side.
Bygg løftemotoren på bordet. Hold den mellomstore motoren med det røde navet mot deg og de tre hullene ned. Trykk en grå blokk med fire pinner på hver side.
Соберите подъёмный мотор на столе. Держите средний мотор красной ступицей к себе, тремя отверстиями вниз. С каждой стороны прижмите серый блок с четырьмя штифтами.
Baue den Hubmotor auf dem Tisch. Halte den mittleren Motor mit der roten Nabe zu dir und den drei Löchern nach unten. Drücke auf jede Seite einen grauen Block mit vier Stiften.
""",True)
p(99455,15,0,-160,-10)
for s in sides:
    way(x=60*s)
    p(48989,71,40*s,-160,0,'Zy')


def rail_block(s):
    # The inner block sits against the motor, the outer one above the 13L beam. The 3L axle
    # crosses both and ends in the front hole below the motor, the blue pin goes into the rear one.
    p(32184,4,40*s,-120,40,'xz')
    pin(30*s,-120,60,out(s),43093)
    p(4519,71,40*s,-120,20)
    p(32184,4,60*s,-120,40,'xz')
    apart(([1,2,3],(55*s,0,0)), ([4],(120*s,0,0)))


stage(6,6,FRONT_LEFT,"""
Push a blue axle pin into one end hole of a red block, cross end first. Push a grey 3L axle halfway through the other end hole. Slide a second red block onto the axle. Press the pin and the axle into the two outer holes below the motor on the right side, the axle nearer to the red hub.
Skyv en blå akselpinne inn i det ene endehullet i en rød blokk med kryssenden først. Skyv en grå 3L-aksel halvveis gjennom det andre endehullet. Skyv en rød blokk til på akselen. Trykk pinnen og akselen inn i de to ytterste hullene under motoren på høyre side, med akselen nærmest det røde navet.
Вставьте в крайнее отверстие красного блока синий осевой штифт крестообразным концом. В другое крайнее отверстие вставьте серую ось 3L до середины. Наденьте на ось второй красный блок. Вставьте штифт и ось справа в два крайних отверстия под мотором, ось ближе к красной ступице.
Stecke einen blauen Achsstift mit dem Kreuzende in ein Endloch eines roten Blocks. Schiebe eine graue 3L-Achse bis zur Mitte durch das andere Endloch. Schiebe einen zweiten roten Block auf die Achse. Drücke Stift und Achse rechts in die beiden äußeren Löcher unter dem Motor, die Achse näher an der roten Nabe.
""",True)
rail_block(1)

stage(7,7,FRONT_RIGHT,"""
Turn the motor to its other side. Build a second unit from two red blocks, a blue axle pin and a grey 3L axle, and fit it in the same way. Push a grey 3L axle into the red hub. Two holes of it still stick out.
Snu motoren til den andre siden. Bygg en ny del av to røde blokker, en blå akselpinne og en grå 3L-aksel, og fest den på samme måte. Skyv en grå 3L-aksel inn i det røde navet. To hull av den stikker fortsatt ut.
Поверните мотор другой стороной. Соберите второй такой же узел из двух красных блоков, синего осевого штифта и серой оси 3L и закрепите его так же. Вставьте в красную ступицу серую ось 3L. Снаружи остаётся длина в два отверстия.
Drehe den Motor auf die andere Seite. Baue eine zweite Einheit aus zwei roten Blöcken, einem blauen Achsstift und einer grauen 3L-Achse und befestige sie genauso. Stecke eine graue 3L-Achse in die rote Nabe. Zwei Löcher davon schauen noch heraus.
""",True)
rail_block(-1)
# With both cranks upright the teeth of the two bevels only mesh when the motor shaft
# stands half a tooth, 15°, further. The hub is part of the motor drawing and stays put.
half_tooth = 15
way(z=-70)
p(4519,71,0,-160,-20,'zx',half_tooth,'z')

stage(7,7,[-1,-1,-1],"""
Push two blue axle pins into the back of the black fork, one on each side of the middle hole, cross end first. Slide the fork over the axle and press it firmly onto the motor.
Skyv to blå akselpinner inn i baksiden av den svarte gaffelen, én på hver side av hullet i midten, med kryssenden først. Skyv gaffelen over akselen og trykk den godt inn på motoren.
Вставьте сзади в чёрную вилку два синих осевых штифта крестообразным концом, по одному с каждой стороны от среднего отверстия. Наденьте вилку на ось и плотно прижмите к мотору.
Stecke hinten in die schwarze Gabel zwei blaue Achsstifte, je einen neben das mittlere Loch, Kreuzende zuerst. Schiebe die Gabel über die Achse und drücke sie fest an den Motor.
""",True)
way(z=-90)
p(87408,0,0,-160,-10,'yz')
for s in sides:
    pin(20*s,-160,-10,'Zx',43093)

stage(7,7,FRONT_RIGHT,"""
Slide the black gear with 12 teeth onto the axle, into the fork.
Skyv det svarte tannhjulet med 12 tenner på akselen, inn i gaffelen.
Наденьте на ось чёрную шестерню с 12 зубьями, внутрь вилки.
Schiebe das schwarze Zahnrad mit 12 Zähnen auf die Achse, in die Gabel.
""",True)
way(z=-80)
p(32270,0,0,-160,-40,'xy',half_tooth,'z')

# The tan bevel backs onto the inside face of the fork at X=20.
stage(8,8,FRONT_RIGHT,"""
Lay the unit with the motor on your left and the red blocks below. Hold the tan gear against the far arm of the fork, teeth towards the black gear. Push a grey 5L axle through the fork and the gear until both ends stick out the same.
Legg enheten med motoren til venstre for deg og de røde blokkene ned. Hold det lysebrune tannhjulet inntil den bortre armen på gaffelen, med tennene mot det svarte hjulet. Skyv en grå 5L-aksel gjennom gaffelen og tannhjulet til begge endene stikker like langt ut.
Положите узел мотором влево от вас, красными блоками вниз. Прижмите бежевую шестерню к дальнему плечу вилки зубьями к чёрной шестерне. Проденьте серую ось 5L через вилку и шестерню, чтобы концы выступали одинаково.
Lege die Einheit so, dass der Motor links von dir und die roten Blöcke unten sind. Halte das beige Zahnrad an den hinteren Gabelarm, die Zähne zum schwarzen Zahnrad. Schiebe eine graue 5L-Achse durch Gabel und Zahnrad, bis beide Enden gleich weit herausstehen.
""",True)
p(6589,19,17,-160,-60,'zy')
way(x=-110)
p(32073,71,0,-160,-60)

crank_y, crank_z = -200, -60
stage(8,8,FRONT_RIGHT,"""
Push a grey ball pin into the end hole of each red block. Press the blocks onto the axle, both upright, balls at the top and outside. If the teeth don't fit, turn the motor axle a little.
Skyv en grå kulepinne inn i det ytterste hullet i hver røde blokk. Trykk blokkene på akselen, begge rett opp, med kulene øverst og utover. Vri motorakselen litt hvis tennene ikke passer.
Вставьте в крайнее отверстие каждого красного блока серый шаровой штифт. Наденьте блоки на ось вертикально, шарами вверх и наружу. Если зубья не сходятся, немного поверните ось мотора.
Stecke in das Endloch jedes roten Blocks einen grauen Kugelstift. Drücke die Blöcke auf die Achse, beide senkrecht, Kugeln oben und außen. Drehe die Motorachse etwas, wenn die Zähne nicht passen.
""",True)
for s in sides:
    way(x=70*s)
    p(32184,4,40*s,-180,-60)
    p(2736,71,50*s,crank_y,crank_z,into(s))

stage(9,9,FRONT_LEFT,"""
Set the lift motor on the robot, gears to the front. The two free black pins go into the middle of the outer red blocks.
Sett løftemotoren på roboten med tannhjulene foran. De to ledige svarte pinnene går inn i midten av de ytterste røde blokkene.
Поставьте подъёмный мотор на робота шестернями вперёд. Два свободных чёрных штифта войдут в середину наружных красных блоков.
Setze den Hubmotor auf den Roboter, die Zahnräder nach vorn. Die zwei freien schwarzen Stifte gehen in die Mitte der äußeren roten Blöcke.
""")
dock(y=-110)

stage(9,9,REAR_RIGHT,"""
Turn the back of the robot to you. Plug the loose end of cable A into the lift motor.
Snu baksiden av roboten mot deg. Sett den løse enden av kabel A i løftemotoren.
Поверните робота задней стороной к себе. Подключите свободный конец кабеля A к подъёмному мотору.
Drehe die Rückseite des Roboters zu dir. Stecke das lose Ende von Kabel A in den Hubmotor.
""")


# Pages 10–17. The 32348 front leg and 60484 stem share two holes.
# With the T stem horizontal, the blade ball lies at (Y,Z) relative
# to the brick pivot. Three pitches lead to the bend, four to the T
# crossbar and four back up the blade. The 2736 ball is 12 LDU out.
bend = atan2(4,3)
dy = 60*sin(bend) - 80
dz = -60*cos(bend) - 80
# Solve the 160 LDU link with 60 LDU of lateral offset, blade forward.
cy,cz = crank_y + 40, crank_z + 80
projection = (dy**2 + dz**2 + cy**2 + cz**2 - (160**2 - 60**2)) / 2
pitch = atan2(cz,cy) - atan2(dz,dy) + acos(projection / (hypot(dy,dz)*hypot(cy,cz))) - 2*pi
tip_y = -40 + dy*cos(pitch) - dz*sin(pitch)
tip_z = -80 + dy*sin(pitch) + dz*cos(pitch)
assert abs(hypot(60,tip_y-crank_y,tip_z-crank_z)-160) < 1e-6


def blade(t):
    return tip_y+t*cos(pitch), tip_z+t*sin(pitch)


def pivot(s):
    arm_roll = degrees(pitch+bend)
    blade_roll = degrees(pitch)
    p(32348,0,100*s,-40,-80,'YX',arm_roll)
    # The two axle keys follow different legs of the bent beam.
    pin(90*s,-40,-80,out(s),43093,roll=arm_roll)
    y,z = blade(80)
    # The two sockets on the stem are one and two pitches behind the crossbar.
    u,v = -20*sin(pitch),20*cos(pitch)
    p(60484,0,s*120,y+2*u,z+2*v,'yx',blade_roll)
    pin(s*110,y+2*u,z+2*v)
    pin(s*110,y+u,z+v,into(s),43093,roll=blade_roll)
    apart(([2],(-60*s,0,0)), ([3],(150*s,0,0)), ([4,5],(70*s,0,0)))


stage(10,10,FRONT_LEFT,"""
Build the first blade arm on the table: push a blue axle pin into the cross hole at each end of the long beam, cross end first. The rear one goes in from the other side than the front one (small picture). Push a black pin into the hole beside the front blue pin. Press on the T beam with the two holes of its stem.
Bygg den første skjærarmen på bordet: Skyv en blå akselpinne inn i krysshullet i hver ende av den lange bjelken med kryssenden først. Den bakre skal inn fra motsatt side av den fremste (lite bilde). Skyv en svart pinne inn i hullet ved siden av den fremste blå. Trykk på T-bjelken med de to hullene i stammen.
Соберите на столе первый рычаг отвала: в крестообразные отверстия на концах длинной балки вставьте крестообразным концом по синему осевому штифту. Задний входит с другой стороны, чем передний (малый рисунок). В отверстие рядом с передним синим штифтом вставьте чёрный. Наденьте Т-образную балку двумя отверстиями ножки.
Baue den ersten Schildarm auf dem Tisch: Stecke in das Kreuzloch an jedem Ende des langen Trägers einen blauen Achsstift, Kreuzende zuerst. Der hintere kommt von der anderen Seite als der vordere (kleines Bild). Stecke einen schwarzen Stift in das Loch neben dem vorderen blauen. Drücke den T-Träger mit den zwei Löchern seines Stiels auf.
""",BOX)
pivot(1)
behind(FRONT_RIGHT, 3, 80)

stage(10,10,FRONT_LEFT,"""
Press the blue pin of the arm into the EV3 on the speaker side: front group of holes, top hole. The arm must swing easily.
Trykk den blå pinnen på armen inn i EV3 på høyttalersiden: fremste hullgruppe, øverste hull. Armen skal svinge lett.
Вставьте синий штифт рычага в EV3 со стороны динамика: передняя группа отверстий, верхнее отверстие. Рычаг должен легко качаться.
Drücke den blauen Stift des Arms auf der Lautsprecherseite in den EV3: vordere Lochgruppe, oberstes Loch. Der Arm muss leicht schwingen.
""")
dock(x=80)

# Pages 11–14. Each new pair of long pins starts in the last beam and joins the next two.
def ribs(*places):
    for i,x in enumerate(places):
        way(x=-70-40*i)
        p(32271,0,x,tip_y,tip_z,'ZX',degrees(pitch))


def keys(x, first, shift):
    way(x=shift)
    for t in (first, first+60):
        pin(x,*blade(t),'Xy',6558)


stage(11,11,FRONT_RIGHT,"""
Build the blade on the table. Count the holes of a bent 3×7 beam from the top of its long leg. Push long blue pins into holes 3 and 6, short end first. Push black pins into holes 4 and 5 from the other side.
Bygg skjæret på bordet. Tell hullene i en bøyd 3×7-bjelke fra toppen av det lange beinet. Skyv lange blå pinner inn i hull 3 og 6 med den korte enden først. Skyv svarte pinner inn i hull 4 og 5 fra den andre siden.
Соберите отвал на столе. Считайте отверстия изогнутой балки 3×7 сверху по длинному плечу. В отверстия 3 и 6 вставьте длинные синие штифты коротким концом. С другой стороны вставьте чёрные штифты в отверстия 4 и 5.
Baue das Schild auf dem Tisch. Zähle die Löcher eines gebogenen 3×7-Trägers am langen Schenkel von oben. Stecke lange blaue Stifte in Loch 3 und 6, kurzes Ende zuerst. Stecke schwarze Stifte von der anderen Seite in Loch 4 und 5.
""",True)
p(32271,0,100,tip_y,tip_z,'ZX',degrees(pitch))
way(x=60)
for t in (60,80):
    pin(110,*blade(t))
keys(80,40,-60)

stage(11,11,FRONT_RIGHT,"""
Slide two more beams onto the long blue pins. Push two more long blue pins into holes 2 and 5, short end first.
Skyv to bjelker til på de lange blå pinnene. Skyv to nye lange blå pinner inn i hull 2 og 5 med den korte enden først.
Наденьте на длинные синие штифты ещё две балки. Вставьте ещё два длинных синих штифта в отверстия 2 и 5 коротким концом.
Schiebe zwei weitere Träger auf die langen blauen Stifte. Stecke zwei neue lange blaue Stifte in Loch 2 und 5, kurzes Ende zuerst.
""",True)
ribs(80,60)
keys(40,20,-160)

stage(12,12,FRONT_RIGHT,"""
Slide on beams 4 and 5. Push two long blue pins into holes 3 and 6.
Skyv på bjelke 4 og 5. Skyv to lange blå pinner inn i hull 3 og 6.
Наденьте балки 4 и 5. Вставьте два длинных синих штифта в отверстия 3 и 6.
Schiebe Träger 4 und 5 auf. Stecke zwei lange blaue Stifte in Loch 3 und 6.
""",True)
ribs(40,20)
keys(0,40,-160)

stage(12,13,FRONT_RIGHT,"""
Slide on beams 6 and 7. Push two long blue pins into holes 2 and 5.
Skyv på bjelke 6 og 7. Skyv to lange blå pinner inn i hull 2 og 5.
Наденьте балки 6 и 7. Вставьте два длинных синих штифта в отверстия 2 и 5.
Schiebe Träger 6 und 7 auf. Stecke zwei lange blaue Stifte in Loch 2 und 5.
""",True)
ribs(0,-20)
keys(-40,20,-160)

stage(13,13,FRONT_RIGHT,"""
Slide on beams 8 and 9. Push the last two long blue pins into holes 3 and 6.
Skyv på bjelke 8 og 9. Skyv de to siste lange blå pinnene inn i hull 3 og 6.
Наденьте балки 8 и 9. Вставьте последние два длинных синих штифта в отверстия 3 и 6.
Schiebe Träger 8 und 9 auf. Stecke die letzten zwei langen blauen Stifte in Loch 3 und 6.
""",True)
ribs(-40,-60)
keys(-80,40,-160)

stage(14,14,FRONT_RIGHT,"""
Slide on beams 10 and 11. Push two black pins into holes 4 and 5.
Skyv på bjelke 10 og 11. Skyv to svarte pinner inn i hull 4 og 5.
Наденьте балки 10 и 11. Вставьте два чёрных штифта в отверстия 4 и 5.
Schiebe Träger 10 und 11 auf. Stecke zwei schwarze Stifte in Loch 4 und 5.
""",True)
ribs(-80,-100)
way(x=-160)
for t in (60,80):
    pin(-110,*blade(t))

stage(14,14,FRONT_LEFT,"""
Turn the blade to its other side. Push a grey ball pin into the top hole at each end.
Snu skjæret til den andre siden. Skyv en grå kulepinne inn i det øverste hullet i hver ende.
Поверните отвал другой стороной. С обоих концов вставьте в верхнее отверстие серый шаровой штифт.
Drehe das Schild auf die andere Seite. Stecke an beiden Enden einen grauen Kugelstift in das oberste Loch.
""",True)
for s in sides:
    way(x=50*s)
    p(2736,71,s*110,tip_y,tip_z,into(s),degrees(pitch))

stage(15,15,FRONT_LEFT,"""
Hold the blade with the balls at the top. Push its two black pins into the T beam of the arm: the two upper holes of the three.
Hold skjæret med kulene øverst. Skyv de to svarte pinnene inn i T-bjelken på armen: de to øverste av de tre hullene.
Держите отвал шарами вверх. Вставьте два его чёрных штифта в Т-образную балку рычага: в два верхних отверстия из трёх.
Halte das Schild mit den Kugeln nach oben. Drücke seine zwei schwarzen Stifte in den T-Träger des Arms: in die zwei oberen der drei Löcher.
""")
dock(x=-90)
behind([-.6,-.6,-1])

stage(16,16,FRONT_RIGHT,"""
Build the second blade arm as a mirror image of the first. The rear axle pin again goes in from the other side than the front one. The T beam goes on with the two holes of its stem.
Bygg den andre skjærarmen som et speilbilde av den første. Den bakre akselpinnen skal igjen inn fra motsatt side av den fremste. T-bjelken skal på med de to hullene i stammen.
Соберите второй рычаг отвала зеркально первому. Задний осевой штифт снова входит с другой стороны, чем передний. Т-образную балку наденьте двумя отверстиями ножки.
Baue den zweiten Schildarm als Spiegelbild des ersten. Der hintere Achsstift kommt wieder von der anderen Seite als der vordere. Der T-Träger kommt mit den zwei Löchern seines Stiels auf die Stifte.
""",BOX)
pivot(-1)
behind(FRONT_LEFT, 3, -80)

stage(16,16,FRONT_RIGHT,"""
Turn the robot around. Press the blue pin of the arm into the same hole of the EV3 on the USB side. The two black pins of the blade go into the two upper holes of the T beam. The blade must swing easily.
Snu roboten. Trykk den blå pinnen på armen inn i det samme hullet i EV3 på USB-siden. De to svarte pinnene på skjæret går inn i de to øverste hullene i T-bjelken. Skjæret skal svinge lett.
Поверните робота. Вставьте синий штифт рычага в такое же отверстие EV3 со стороны USB. Два чёрных штифта отвала входят в два верхних отверстия Т-образной балки. Отвал должен легко качаться.
Drehe den Roboter um. Drücke den blauen Stift des Arms auf der USB-Seite in das gleiche Loch des EV3. Die zwei schwarzen Stifte des Schilds kommen in die zwei oberen Löcher des T-Trägers. Das Schild muss leicht schwingen.
""")
dock(x=-80)

def link(s, a, b):
    # Orient the local Z axis from the ball of the crank to that of the blade.
    v = [j-i for i,j in zip(a,b)]
    x,y,z = (i/hypot(*v) for i in v)
    h = hypot(y,z)
    # The 32293 socket opens towards local +Y. Keep the strap
    # on -Y outside the ball, clear of the stem on both sides.
    p(32293,0,*a,[0,-s*h,x,s*z/h,s*x*y/h,y,-s*y/h,s*x*z/h,z])
    outside = s*h, -s*x*y/h, -s*x*z/h
    pulled().append(([count()], tuple(60*k for k in outside)))
    ARROWS.setdefault(f'{len(STEPS):02}', []).extend(
        [tuple(i+k*j for i,j in zip(ball,outside)) for k in (52,14)] for ball in (a,b))


stage(17,17,FRONT_RIGHT,"""
Snap a long black link onto the ball of the blade and the ball of the red block on each side. Press it on from outside. Both red blocks still point straight up.
Knepp en lang svart stang på kulen på skjæret og kulen på den røde blokken på hver side. Trykk den på fra utsiden. Begge de røde blokkene peker fortsatt rett opp.
С каждой стороны наденьте длинную чёрную тягу на шар отвала и на шар красного блока. Защёлкните её снаружи. Оба красных блока по-прежнему стоят вертикально.
Raste auf jeder Seite eine lange schwarze Stange auf die Kugel am Schild und auf die Kugel am roten Block. Drücke sie von außen auf. Beide roten Blöcke zeigen weiter gerade nach oben.
""")
for s in sides:
    link(s, (s*62,crank_y,crank_z), (s*122,tip_y,tip_z))


def post(s):
    beam(5,60*s,-160,0,'zx')
    for y in (-120,-200):
        pin(70*s,y,0)
    beam(7,80*s,-180,0,'zx')
    apart(([2,3],(50*s,0,0)), ([4],(110*s,0,0)))


stage(18,18,FRONT_LEFT,"""
Build a post on the table. Push black pins into the top and bottom holes of a 5L beam. Press on the 7L beam: holes 3 and 7 from the top.
Bygg en stolpe på bordet. Skyv svarte pinner inn i det øverste og det nederste hullet i en 5L-bjelke. Trykk på 7L-bjelken: hull 3 og 7 ovenfra.
Соберите на столе стойку. Вставьте чёрные штифты в верхнее и нижнее отверстия балки 5L. Наденьте балку 7L отверстиями 3 и 7, считая сверху.
Baue einen Pfosten auf dem Tisch. Stecke schwarze Stifte in das oberste und das unterste Loch eines 5L-Trägers. Drücke den 7L-Träger auf: Loch 3 und 7 von oben.
""",BOX)
post(1)
behind(FRONT_RIGHT, 4, 90)

stage(18,18,FRONT_LEFT,"""
Turn the robot around. On the speaker side, press holes 2 and 4 of the 5L beam onto the grey pins of the lift motor.
Snu roboten. Trykk hull 2 og 4 i 5L-bjelken på de grå pinnene på løftemotoren på høyttalersiden.
Поверните робота. Со стороны динамика наденьте балку 5L отверстиями 2 и 4 на серые штифты подъёмного мотора.
Drehe den Roboter um. Drücke auf der Lautsprecherseite den 5L-Träger mit Loch 2 und 4 auf die grauen Stifte des Hubmotors.
""")
dock(x=80)

# Pages 19–24. Sensor frame. The 5L axle passes the cross hole of the sensor, the 7L axle runs behind it.
stage(19,19,UPSIDE_DOWN,"""
Build the sensor frame on the table. Lay the infrared sensor upside down with its back to you. Push a grey 5L axle through the middle cross hole until both ends stick out the same.
Bygg sensorrammen på bordet. Legg IR-sensoren opp ned med baksiden mot deg. Skyv en grå 5L-aksel gjennom det midterste krysshullet til begge endene stikker like langt ut.
Соберите раму датчика на столе. Положите ИК-датчик вверх дном, задней стороной к себе. Проденьте серую ось 5L через среднее крестообразное отверстие, чтобы концы выступали одинаково.
Baue den Sensorrahmen auf dem Tisch. Lege den Infrarotsensor auf den Kopf, die Rückseite zu dir. Schiebe eine graue 5L-Achse durch das mittlere Kreuzloch, bis beide Enden gleich weit herausstehen.
""",True)
p(95654,15,0,-300,140)
way(x=-90)
p(32073,71,0,-300,140)

stage(19,19,[1,1.1,1,0,1,0],"""
Push a grey 7L axle through the end hole of a red block. Slide the other end hole onto the 5L axle. The 7L axle lies on the side nearest to you.
Skyv en grå 7L-aksel gjennom det ytterste hullet i en rød blokk. Skyv det andre ytterste hullet på 5L-akselen. 7L-akselen ligger på siden nærmest deg.
Проденьте серую ось 7L через крайнее отверстие красного блока. Другое крайнее отверстие наденьте на ось 5L. Ось 7L лежит с ближней к вам стороны.
Schiebe eine graue 7L-Achse durch das Endloch eines roten Blocks. Schiebe das andere Endloch auf die 5L-Achse. Die 7L-Achse liegt auf der Seite, die dir am nächsten ist.
""",True)
way(x=-90)
p(44294,71,0,-300,180)
p(32184,4,-20,-300,160,'xz')

stage(20,20,UPSIDE_DOWN,"""
Slide the second red block onto both axles from the other side. Each axle must stick out the same on both sides.
Skyv den andre røde blokken på begge akslene fra den andre siden. Hver aksel skal stikke like langt ut på begge sider.
Наденьте второй красный блок на обе оси с другой стороны. Каждая ось должна выступать с обеих сторон одинаково.
Schiebe den zweiten roten Block von der anderen Seite auf beide Achsen. Jede Achse muss auf beiden Seiten gleich weit herausstehen.
""",True)
way(x=90)
p(32184,4,20,-300,160,'xz')

stage(20,20,[1,1.1,1,0,1,0],"""
Slide a red bush onto each end of the 7L axle. Push a red pin onto each of the four axle ends, hollow end first.
Skyv en rød bøssing på hver ende av 7L-akselen. Skyv en rød pinne på hver av de fire akselendene med den hule enden først.
Наденьте на оба конца оси 7L по красной втулке. На все четыре конца осей наденьте красные штифты полым концом.
Schiebe auf jedes Ende der 7L-Achse eine rote Buchse. Stecke auf jedes der vier Achsenden einen roten Stift, hohles Ende zuerst.
""",True)
for s in sides:
    way(x=60*s)
    p(3713,4,40*s,-300,180,'zy')
    way()
    # Each axle end seats in a red stop bush. Stagger them by a stud.
    pin(60*s,-300,140,out(s),32054)
    slip(50*s, 70*s)
    pin(80*s,-300,180,out(s),32054)
    slip(110*s, 110*s)


def arch(s):
    way(x=80*s)
    p(32009,0,60*s,-300,0,'yx')
    pin(70*s,-240,0)
    pin(70*s,-300,100)


def shoulder(s):
    way(x=85*s)
    p(32526,0,80*s,-300,100,'yX')
    way(x=140*s)
    pin(90*s,-300,160,out(s),43093)
    pin(100*s,-260,180,out(s),6558)


stage(21,21,FRONT_RIGHT,"""
Turn the sensor the right way up, its front to you. Count the holes of a double-bent beam from the rear end: a black pin goes into hole 4, another into the middle hole of the front leg. Push hole 2 onto the red pin of the 5L axle.
Snu sensoren rett vei med forsiden mot deg. Tell hullene i en dobbeltbøyd bjelke bakfra: En svart pinne skal i hull 4, en annen i det midterste hullet i det fremste beinet. Skyv hull 2 på den røde pinnen på 5L-akselen.
Переверните датчик в обычное положение, передней стороной к себе. Считайте отверстия балки с двойным изгибом от заднего конца: чёрный штифт вставьте в отверстие 4, ещё один в среднее отверстие переднего плеча. Отверстие 2 наденьте на красный штифт оси 5L.
Drehe den Sensor richtig herum, die Vorderseite zu dir. Zähle die Löcher eines doppelt gebogenen Trägers vom hinteren Ende: Ein schwarzer Stift kommt in Loch 4, ein anderer in das mittlere Loch des vorderen Schenkels. Schiebe Loch 2 auf den roten Stift der 5L-Achse.
""",True)
arch(-1)

stage(21,21,FRONT_RIGHT,"""
Press a 3×5 L beam onto the black pin and the two red pins, short leg down. Push a blue axle pin into the hole between the red pins, round end first. Push a long blue pin into the lowest hole, short end first.
Trykk en 3×5-vinkelbjelke på den svarte pinnen og de to røde pinnene med det korte beinet ned. Skyv en blå akselpinne inn i hullet mellom de røde pinnene med den runde enden først. Skyv en lang blå pinne inn i det nederste hullet med den korte enden først.
Наденьте угловую балку 3×5 на чёрный штифт и два красных, коротким плечом вниз. В отверстие между красными штифтами вставьте синий осевой штифт круглым концом. В самое нижнее отверстие вставьте длинный синий штифт коротким концом.
Drücke einen 3×5-Winkelträger auf den schwarzen Stift und die zwei roten Stifte, kurzer Schenkel nach unten. Stecke einen blauen Achsstift mit dem runden Ende in das Loch zwischen den roten Stiften. Stecke einen langen blauen Stift mit dem kurzen Ende in das unterste Loch.
""",True)
shoulder(-1)

stage(22,22,REAR_LEFT,"""
Turn the sensor around again. Fit the second double-bent beam with its two black pins as a mirror image.
Snu sensoren igjen. Fest den andre dobbeltbøyde bjelken med to svarte pinner speilvendt.
Снова поверните датчик. Зеркально установите вторую балку с двойным изгибом и двумя чёрными штифтами.
Drehe den Sensor wieder um. Befestige den zweiten doppelt gebogenen Träger mit zwei schwarzen Stiften spiegelverkehrt.
""",True)
arch(1)

stage(22,22,REAR_LEFT,"""
Add the second 3×5 L beam, the blue axle pin and the long blue pin as on the first side.
Fest den andre 3×5-vinkelbjelken, den blå akselpinnen og den lange blå pinnen som på den første siden.
Установите вторую угловую балку 3×5, синий осевой штифт и длинный синий штифт, как на первой стороне.
Ergänze den zweiten 3×5-Winkelträger, den blauen Achsstift und den langen blauen Stift wie auf der ersten Seite.
""",True)
shoulder(1)

stage(23,23,REAR_LEFT,"""
Turn the back of the robot to you. Push the black pin at the front of the frame into the top hole of the post on the speaker side. The frame hangs on this one pin and can turn until step 42.
Snu baksiden av roboten mot deg. Skyv den svarte pinnen foran på rammen inn i det øverste hullet i stolpen på høyttalersiden. Rammen henger i denne ene pinnen og kan dreie frem til trinn 42.
Поверните робота задней стороной к себе. Вставьте чёрный штифт спереди рамы в верхнее отверстие стойки со стороны динамика. Рама держится на одном этом штифте и может поворачиваться до шага 42.
Drehe die Rückseite des Roboters zu dir. Drücke den schwarzen Stift vorn am Rahmen in das oberste Loch des Pfostens auf der Lautsprecherseite. Der Rahmen hängt an diesem einen Stift und kann sich bis Schritt 42 drehen.
""")
dock(x=-90)

stage(24,24,REAR_LEFT,"""
Plug a 25 cm cable into the infrared sensor. Lead it straight down and plug it into port 4 on the speaker side.
Sett en 25 cm kabel i IR-sensoren. Før den rett ned, og sett den i port 4 på høyttalersiden.
Подключите к ИК-датчику кабель 25 см. Проведите его прямо вниз и подключите к порту 4 со стороны динамика.
Stecke ein 25-cm-Kabel in den Infrarotsensor. Führe es gerade nach unten und stecke es in Anschluss 4 auf der Lautsprecherseite.
""")
CABLES[len(STEPS)] = {'25 cm': 1}

stage(25,25,FRONT_RIGHT,"""
Build the second post as a mirror image of the first. The 7L beam goes on with holes 3 and 7 from the top.
Bygg den andre stolpen som et speilbilde av den første. 7L-bjelken skal på med hull 3 og 7 ovenfra.
Соберите вторую стойку зеркально первой. Балку 7L наденьте отверстиями 3 и 7, считая сверху.
Baue den zweiten Pfosten als Spiegelbild des ersten. Der 7L-Träger kommt mit Loch 3 und 7 von oben auf die Stifte.
""",BOX)
post(-1)
behind(FRONT_LEFT, 4, -90)

stage(25,25,FRONT_RIGHT,"""
Turn the robot around. Press holes 2 and 4 of the 5L beam onto the grey pins of the lift motor. The top hole of the 7L beam goes onto the black pin of the sensor frame. Now the frame sits firmly.
Snu roboten. Trykk hull 2 og 4 i 5L-bjelken på de grå pinnene på løftemotoren. Det øverste hullet i 7L-bjelken skal på den svarte pinnen på sensorrammen. Nå sitter rammen fast.
Поверните робота. Наденьте балку 5L отверстиями 2 и 4 на серые штифты подъёмного мотора. Верхнее отверстие балки 7L наденьте на чёрный штифт рамы датчика. Теперь рама держится прочно.
Drehe den Roboter um. Drücke den 5L-Träger mit Loch 2 und 4 auf die grauen Stifte des Hubmotors. Das oberste Loch des 7L-Trägers kommt auf den schwarzen Stift des Sensorrahmens. Jetzt sitzt der Rahmen fest.
""")
dock(x=-80)

# Pages 26–30. Hood.
def cover(*places):
    for i,x in enumerate(places):
        way(x=-70-40*i)
        p(32009,0,x,-220,-160,'yx')


def lamp(s):
    p(32184,4,s*60,-160,-160)
    pin(50*s,-180,-160,out(s),43093)
    p(32062,4,50*s,-140,-160)
    pin(60*s,-160,-170,'zx')
    p(42610,71,s*60,-160,-180)
    apart(([2],(-50*s,0,0)), ([3],(-75*s,0,0)), ([4],(0,0,-45)), ([5],(0,0,-95)))


stage(26,26,FRONT_RIGHT,"""
Build the hood on the table. Count the holes of a double-bent beam from the rear end of its long leg. Push long blue pins into holes 3 and 6, short end first. Push black pins into holes 4 and 5 from the other side.
Bygg panseret på bordet. Tell hullene i en dobbeltbøyd bjelke fra den bakre enden av det lange beinet. Skyv lange blå pinner inn i hull 3 og 6 med den korte enden først. Skyv svarte pinner inn i hull 4 og 5 fra den andre siden.
Соберите капот на столе. Считайте отверстия балки с двойным изгибом от заднего конца длинного плеча. В отверстия 3 и 6 вставьте длинные синие штифты коротким концом. С другой стороны вставьте чёрные штифты в отверстия 4 и 5.
Baue die Haube auf dem Tisch. Zähle die Löcher eines doppelt gebogenen Trägers vom hinteren Ende des langen Schenkels. Stecke lange blaue Stifte in Loch 3 und 6, kurzes Ende zuerst. Stecke schwarze Stifte von der anderen Seite in Loch 4 und 5.
""",True)
p(32009,0,40,-220,-160,'yx')
way(x=60)
for z in (-60,-80):
    pin(50,-220,z)
way(x=-60)
for z in (-40,-100):
    pin(20,-220,z,'Xy',6558)

stage(26,26,FRONT_LEFT,"""
Build the first lamp. Push a blue axle pin into the upper end hole of a red block, cross end first. Push a red 2L axle into the lower end hole. Push a black pin into the middle hole and a grey rim onto the pin.
Bygg den første lykten. Skyv en blå akselpinne inn i det øverste endehullet i en rød blokk med kryssenden først. Skyv en rød 2L-aksel inn i det nederste endehullet. Skyv en svart pinne inn i det midterste hullet og en grå felg på pinnen.
Соберите первую фару. В верхнее крайнее отверстие красного блока вставьте крестообразным концом синий осевой штифт. В нижнее крайнее отверстие вставьте красную ось 2L. В среднее отверстие вставьте чёрный штифт и наденьте на него серый обод.
Baue die erste Lampe. Stecke einen blauen Achsstift mit dem Kreuzende in das obere Endloch eines roten Blocks. Stecke eine rote 2L-Achse in das untere Endloch. Stecke einen schwarzen Stift in das mittlere Loch und eine graue Felge auf den Stift.
""",BOX)
lamp(1)

stage(26,26,FRONT_RIGHT,"""
Press the lamp onto the beam, on the side with the black pins. The red axle goes into the cross hole at the bottom, the blue pin into the third hole from the bottom.
Trykk lykten på bjelken, på siden med de svarte pinnene. Den røde akselen skal i krysshullet nederst, den blå pinnen i det tredje hullet nedenfra.
Прикрепите фару к балке со стороны чёрных штифтов. Красная ось входит в крестообразное отверстие внизу, синий штифт в третье отверстие снизу.
Drücke die Lampe an den Träger, auf der Seite mit den schwarzen Stiften. Die rote Achse kommt in das Kreuzloch unten, der blaue Stift in das dritte Loch von unten.
""",True)
dock(x=70)

stage(27,27,FRONT_RIGHT,"""
Slide on two more double-bent beams. Push two long blue pins into holes 2 and 5, short end first.
Skyv på to dobbeltbøyde bjelker til. Skyv to lange blå pinner inn i hull 2 og 5 med den korte enden først.
Наденьте ещё две балки с двойным изгибом. Вставьте два длинных синих штифта в отверстия 2 и 5 коротким концом.
Schiebe zwei weitere doppelt gebogene Träger auf. Stecke zwei lange blaue Stifte in Loch 2 und 5, kurzes Ende zuerst.
""",True)
cover(20,0)
way(x=-160)
for z in (-20,-80):
    pin(-20,-220,z,'Xy',6558)

stage(28,28,FRONT_RIGHT,"""
Slide on the last two double-bent beams. Push black pins into holes 4 and 6.
Skyv på de to siste dobbeltbøyde bjelkene. Skyv svarte pinner inn i hull 4 og 6.
Наденьте последние две балки с двойным изгибом. Вставьте чёрные штифты в отверстия 4 и 6.
Schiebe die letzten zwei doppelt gebogenen Träger auf. Stecke schwarze Stifte in Loch 4 und 6.
""",True)
cover(-20,-40)
way(x=-160)
for z in (-60,-100):
    pin(-50,-220,z)

stage(28,28,FRONT_RIGHT,"""
Build the second lamp as a mirror image of the first.
Bygg den andre lykten som et speilbilde av den første.
Соберите вторую фару зеркально первой.
Baue die zweite Lampe als Spiegelbild der ersten.
""",BOX)
lamp(-1)

stage(28,28,[-.42,-.17,-.89],"""
Press the lamp onto this side of the hood, into the same two holes.
Trykk lykten på denne siden av panseret, i de samme to hullene.
Прикрепите фару к капоту с этой стороны в такие же два отверстия.
Drücke die Lampe auf dieser Seite an die Haube, in die gleichen zwei Löcher.
""",True)
dock(x=-70)

stage(29,29,[-1,-1.6,-1],"""
Press a white panel onto the black pins on each side. The smooth side is up, the pointed end faces the lamps.
Trykk et hvitt panel på de svarte pinnene på hver side. Den glatte siden er opp, og spissen peker mot lyktene.
С каждой стороны наденьте на чёрные штифты белую панель. Гладкая сторона вверху, острый конец смотрит на фары.
Drücke auf jeder Seite eine weiße Verkleidung auf die schwarzen Stifte. Die glatte Seite ist oben, die Spitze zeigt zu den Lampen.
""",True)
# Page 29. The exhaust enters the USB-side socket at (-100,-200,-40) from above.
for s in sides:
    way(x=70*s)
    p(64683 if s>0 else 64391,15,60*s,-220,-20,'YX' if s>0 else 'yx')

stage(29,29,FRONT_RIGHT,"""
Build the exhaust from two grey tubes, three black pins and a grey rim. Push it into the round hole of the white panel on this side.
Bygg eksosrøret av to grå rør, tre svarte pinner og en grå felg. Skyv det ned i det runde hullet i det hvite panelet på denne siden.
Соберите выхлопную трубу из двух серых трубок, трёх чёрных штифтов и серого обода. Вставьте её в круглое отверстие белой панели с этой стороны.
Baue das Auspuffrohr aus zwei grauen Hülsen, drei schwarzen Stiften und einer grauen Felge. Stecke es in das runde Loch der weißen Verkleidung auf dieser Seite.
""",True)
for d,y in ((-45,-230),(-90,-270)):
    way(y=d)
    pin(-100,y+20,-40,'yx')
    p(62462,71,-100,y,-40,'yx')
way(y=-135)
pin(-100,-290,-40,'yx')
p(42610,71,-100,-300,-40,'xz')

stage(30,30,FRONT_RIGHT,"""
Set the hood between the two posts from above. On each side, push a dark tan 3L axle with stop into the hood. It goes through the second hole of the post from the top and the leg of the double-bent beam behind it.
Sett panseret ned mellom de to stolpene ovenfra. På hver side skyver du en mørk beige 3L-aksel med stopp inn i panseret. Den går gjennom det andre hullet ovenfra i stolpen og beinet på den dobbeltbøyde bjelken bak den.
Опустите капот сверху между двумя стойками. С каждой стороны вставьте в капот тёмно-бежевую ось 3L с упором. Она проходит через второе сверху отверстие стойки и ножку балки с двойным изгибом за ней.
Setze die Haube von oben zwischen die beiden Pfosten. Schiebe auf jeder Seite eine dunkelbeige 3L-Achse mit Anschlag in die Haube. Sie geht durch das zweite Loch des Pfostens von oben und den Schenkel des doppelt gebogenen Trägers dahinter.
""")
dock()
for s in sides:
    way(x=80*s)
    p(6587,28,60*s,-220,0,out(s))
aim((0,-330,-90), (0,-234,-90))


# Pages 31–32 and 50–51. Upper roller under the belt, separate from the rear output.
def support(s):
    p(32009,0,100*s,-180,80,'zX')
    way(x=-60*s)
    pin(90*s,-20,80,out(s),43093)
    pin(90*s,-40,80)
    way(x=-100*s)
    p(87083,72,130*s,-60,80,into(s))


def roller(s):
    for x,d in ((120,90),(140,150),(160,210)):
        way(x=d*s)
        p(*((3713,4) if x==140 else (32498,0)),x*s,-60,80,'zy')


stage(31,31,REAR_LEFT,"""
Build the left roller support on the table. Hold a double-bent beam with its long leg down and count its holes from the bottom. From the back, push a blue axle pin into hole 1, cross end first, and a black pin into hole 2. Push a dark grey 4L axle with stop through hole 3.
Bygg venstre rullestøtte på bordet. Hold en dobbeltbøyd bjelke med det lange beinet ned, og tell hullene nedenfra. Skyv fra baksiden en blå akselpinne inn i hull 1 med kryssenden først og en svart pinne inn i hull 2. Skyv en mørkegrå 4L-aksel med stopp gjennom hull 3.
Соберите левую опору ролика на столе. Держите балку с двойным изгибом длинным плечом вниз и считайте отверстия снизу. С обратной стороны вставьте синий осевой штифт крестообразным концом в отверстие 1 и чёрный штифт в отверстие 2. Проденьте тёмно-серую ось 4L с упором через отверстие 3.
Baue die linke Rollenstütze auf dem Tisch. Halte einen doppelt gebogenen Träger mit dem langen Schenkel nach unten und zähle die Löcher von unten. Stecke von der Rückseite einen blauen Achsstift mit dem Kreuzende zuerst in Loch 1 und einen schwarzen Stift in Loch 2. Schiebe eine dunkelgraue 4L-Achse mit Anschlag durch Loch 3.
""",True)
support(1)

stage(31,31,[.5,-.6,1],"""
Slide a large gear, a red bush and a second large gear onto the axle. The last gear ends level with the axle.
Skyv et stort tannhjul, en rød bøssing og et stort tannhjul til på akselen. Det siste tannhjulet slutter jevnt med akselen.
Наденьте на ось большую шестерню, красную втулку и вторую большую шестерню. Последняя шестерня должна быть вровень с концом оси.
Schiebe ein großes Zahnrad, eine rote Buchse und ein zweites großes Zahnrad auf die Achse. Das letzte Zahnrad schließt bündig mit der Achse ab.
""",True)
roller(1)

stage(32,32,[.53,-.37,.76],"""
Turn the robot around. Press the roller support into the EV3 on the speaker side: rear group of holes, black pin into the top hole, blue pin into the hole below it.
Snu roboten. Trykk rullestøtten inn i EV3 på høyttalersiden: bakerste hullgruppe, svart pinne i øverste hull og blå pinne i hullet under.
Поверните робота. Вставьте опору ролика в EV3 со стороны динамика: задняя группа отверстий, чёрный штифт в верхнее отверстие, синий в отверстие под ним.
Drehe den Roboter um. Drücke die Rollenstütze auf der Lautsprecherseite in den EV3: hintere Lochgruppe, schwarzer Stift in das oberste Loch, blauer Stift in das Loch darunter.
""")
dock(x=80)

# Pages 33–35. The pins at Z=120 and 140 leave the end hole of the roller support free for the drive unit.
stage(33,33,FRONT_LEFT,"""
Build the crossbar on the table. Push a blue axle pin into the second hole from each end of the red 11L beam, round end first. Press a red block onto each cross end, its two holes below.
Bygg tverrbjelken på bordet. Skyv en blå akselpinne inn i det andre hullet fra hver ende av den røde 11L-bjelken med den runde enden først. Trykk en rød blokk på hver kryssende med de to hullene nederst.
Соберите поперечину на столе. Во второе отверстие от каждого конца красной балки 11L вставьте синий осевой штифт круглым концом. На крестообразные концы наденьте красные блоки двумя отверстиями вниз.
Baue den Querträger auf dem Tisch. Stecke in das zweite Loch von jedem Ende des roten 11L-Trägers einen blauen Achsstift, rundes Ende zuerst. Drücke auf jedes Kreuzende einen roten Block, die zwei Löcher unten.
""",True)
beam(11,0,-200,150,'yz',4)
for s in sides:
    way(z=-50)
    pin(80*s,-200,140,'Zx',43093)
    way(z=-100)
    p(32291,4,80*s,-200,130,'zy')

stage(34,34,FRONT_LEFT,"""
Push two black pins into each red block from outside.
Skyv to svarte pinner inn i hver røde blokk fra utsiden.
Снаружи вставьте в каждый красный блок по два чёрных штифта.
Stecke von außen zwei schwarze Stifte in jeden roten Block.
""",True)
for s in sides:
    way(x=50*s)
    for z in (120,140):
        pin(90*s,-180,z)

stage(34,34,FRONT_LEFT,"""
Build the bracket on the table. Push a blue axle pin into each end of the red axle joiner, cross end first. Push a long blue pin through the middle hole until both ends stick out the same.
Bygg festet på bordet. Skyv en blå akselpinne inn i hver ende av den røde akselkoblingen med kryssenden først. Skyv en lang blå pinne gjennom hullet i midten til begge endene stikker like langt ut.
Соберите скобу на столе. В каждый конец красного соединителя осей вставьте крестообразным концом синий осевой штифт. Проденьте длинный синий штифт через среднее отверстие, чтобы концы выступали одинаково.
Baue die Halterung auf dem Tisch. Stecke in jedes Ende des roten Achsverbinders einen blauen Achsstift, Kreuzende zuerst. Schiebe einen langen blauen Stift durch das mittlere Loch, bis beide Enden gleich weit herausstehen.
""",BOX)
p(32034,4,0,-200,110)
for z,axis in ((140,'Zx'), (80,'zx')):
    pin(0,-200,z,axis,43093)
pin(0,-200,110,'xy',6558)
apart(([2],(0,0,50)), ([3],(0,0,-50)), ([4],(-70,0,0)))

stage(34,34,FRONT_LEFT,"""
Press the middle hole of a 3L beam onto the front blue pin. Press the corner hole of a 2×4 L beam onto the far end of the long blue pin. Its short leg points to the front, its cross hole is at the top.
Trykk det midterste hullet i en 3L-bjelke på den fremste blå pinnen. Trykk hjørnehullet i en 2×4-vinkelbjelke på den bortre enden av den lange blå pinnen. Det korte beinet peker fremover, og krysshullet er øverst.
Наденьте среднее отверстие балки 3L на передний синий штифт. Угловое отверстие балки 2×4 наденьте на дальний конец длинного синего штифта. Её короткое плечо смотрит вперёд, крестообразное отверстие находится вверху.
Drücke das mittlere Loch eines 3L-Trägers auf den vorderen blauen Stift. Drücke das Eckloch eines 2×4-Winkelträgers auf das hintere Ende des langen blauen Stifts. Der kurze Schenkel zeigt nach vorn, das Kreuzloch ist oben.
""",MORE)
way(z=-60)
beam(3,0,-200,70,'yz')
way(x=-70)
p(32140,0,-20,-260,110,'ZX')

stage(34,34,FRONT_LEFT,"""
Stand a red cross block beside the L beam, cross hole at the top. Push a grey 3L axle through both cross holes. Press the second L beam onto the axle and the long blue pin.
Sett en rød kryssblokk på høykant ved siden av vinkelbjelken med krysshullet øverst. Skyv en grå 3L-aksel gjennom begge krysshullene. Trykk den andre vinkelbjelken på akselen og den lange blå pinnen.
Поставьте рядом с угловой балкой красный крестовый блок крестообразным отверстием вверх. Проденьте серую ось 3L через оба крестообразных отверстия. Наденьте вторую угловую балку на ось и длинный синий штифт.
Stelle einen roten Kreuzblock neben den Winkelträger, das Kreuzloch oben. Schiebe eine graue 3L-Achse durch beide Kreuzlöcher. Drücke den zweiten Winkelträger auf die Achse und den langen blauen Stift.
""",MORE)
p(42003,4,0,-240,110)
p(4519,71,0,-260,110)
p(32140,0,20,-260,110,'ZX')
apart(([1],(45,0,0)), ([2],(110,0,0)), ([3],(190,0,0)))

stage(34,34,FRONT_LEFT,"""
Push the rear blue pin of the bracket into the middle hole of the red beam. The L beams point straight up. Only this pin holds the bracket, so it can still turn.
Skyv den bakre blå pinnen på festet inn i det midterste hullet i den røde bjelken. Vinkelbjelkene peker rett opp. Bare denne pinnen holder festet, så det kan fortsatt dreie.
Вставьте задний синий штифт скобы в среднее отверстие красной балки. Угловые балки смотрят прямо вверх. Скоба держится только на этом штифте, поэтому может поворачиваться.
Drücke den hinteren blauen Stift der Halterung in das mittlere Loch des roten Trägers. Die Winkelträger zeigen gerade nach oben. Nur dieser Stift hält die Halterung, sie lässt sich also noch drehen.
""",True)
dock(z=-90)

stage(35,35,[.35,-.57,.74],"""
Slide the crossbar in from behind, over the lift motor. Push its two black pins on the speaker side into the first two holes of the roller support, the end hole stays free. The USB side has no support until step 92. Cable 4 ends up in front of its red beam and goes back over it to the sensor.
Skyv tverrbjelken inn bakfra over løftemotoren. Skyv de to svarte pinnene på høyttalersiden inn i de to første hullene i rullestøtten, det ytterste hullet skal stå fritt. USB-siden har ingen støtte før trinn 92. Kabel 4 skal ligge foran den røde bjelken og gå bakover over den til sensoren.
Вдвиньте поперечину сзади над подъёмным мотором. Вставьте два её чёрных штифта со стороны динамика в первые два отверстия опоры ролика, крайнее отверстие остаётся свободным. Сторона USB остаётся без опоры до шага 92. Кабель 4 должен оказаться перед красной балкой поперечины и идти над ней назад к датчику.
Schiebe den Querträger von hinten über den Hubmotor. Drücke seine zwei schwarzen Stifte auf der Lautsprecherseite in die ersten zwei Löcher der Rollenstütze, das Endloch bleibt frei. Die USB-Seite hat bis Schritt 92 keine Stütze. Kabel 4 liegt danach vor dem roten Träger und führt über ihn zurück zum Sensor.
""")
dock(x=-60)
near(100)

# The leads as seen from above: C on the speaker side, 1 in the middle, B on the USB side.
stage(35,35,[.7,-.41,.59],"""
Lay the loose ends of cables B and C over the red beam to the back. C lies on the speaker side, B on the USB side. Plug a 25 cm cable into port 1 and lead it up behind the red beam.
Legg de løse endene av kabel B og C over den røde bjelken og bakover. C ligger på høyttalersiden, B på USB-siden. Sett en 25 cm kabel i port 1, og før den opp bak den røde bjelken.
Перекиньте свободные концы кабелей B и C через красную балку назад. C лежит со стороны динамика, B со стороны USB. Подключите кабель 25 см к порту 1 и выведите его вверх позади красной балки.
Lege die losen Enden der Kabel B und C über den roten Träger nach hinten. C liegt auf der Lautsprecherseite, B auf der USB-Seite. Stecke ein 25-cm-Kabel in Anschluss 1 und führe es hinter dem roten Träger nach oben.
""")
CABLES[len(STEPS)] = {'25 cm': 1}
near(60)

# Pages 36–42. Drive unit with the touch sensor.
stage(36,36,REAR_RIGHT,"""
Build the drive unit on the table. Stand the grey 5×7 frame upright. On each side, push two long blue pins into the top hole and the middle hole, short end first.
Bygg drivenheten på bordet. Sett den grå 5×7-rammen på høykant. På hver side skyver du to lange blå pinner inn i det øverste og det midterste hullet med den korte enden først.
Соберите блок привода на столе. Поставьте серую раму 5×7 вертикально. С каждой стороны вставьте в верхнее и среднее отверстия по длинному синему штифту коротким концом.
Baue die Antriebseinheit auf dem Tisch. Stelle den grauen 5×7-Rahmen aufrecht. Stecke auf jeder Seite zwei lange blaue Stifte in das obere und das mittlere Loch, kurzes Ende zuerst.
""",True)
p(64179,71,0,-40,240,'xz')
for s in sides:
    way(x=60*s)
    for y in (-40,-80):
        pin(60*s,y,240,out(s),6558)


def engine(s):
    way(x=90*s)
    p(95658,15,60*s,0,180,'xZ')


stage(36,36,REAR_RIGHT,"""
Press a large motor onto the two blue pins on the right side. The cable socket points up. The red hub is at the bottom, on the far side of the frame.
Trykk en stor motor på de to blå pinnene på høyre side. Kabelkontakten peker opp. Det røde navet er nederst, på den bortre siden av rammen.
Наденьте большой мотор на два синих штифта справа. Разъём кабеля смотрит вверх. Красная ступица находится внизу, с дальней стороны рамы.
Drücke einen großen Motor auf die zwei blauen Stifte rechts. Der Kabelanschluss zeigt nach oben. Die rote Nabe ist unten, auf der hinteren Seite des Rahmens.
""",True)
engine(-1)

stage(37,37,REAR_RIGHT,"""
Press the second large motor onto the two pins on the left side.
Trykk den andre store motoren på de to pinnene på venstre side.
Наденьте второй большой мотор на два штифта слева.
Drücke den zweiten großen Motor auf die zwei Stifte links.
""",True)
engine(1)

stage(37,38,REAR_RIGHT,"""
Press a 5L beam onto the ends of the blue pins on each side: holes 1 and 3 from the top. Push black pins into holes 2 and 4.
Trykk en 5L-bjelke på endene av de blå pinnene på hver side: hull 1 og 3 ovenfra. Skyv svarte pinner inn i hull 2 og 4.
С каждой стороны наденьте на концы синих штифтов балку 5L отверстиями 1 и 3, считая сверху. В отверстия 2 и 4 вставьте чёрные штифты.
Drücke auf jeder Seite einen 5L-Träger auf die Enden der blauen Stifte: Loch 1 und 3 von oben. Stecke schwarze Stifte in Loch 2 und 4.
""",True)
for s in sides:
    way(x=60*s)
    beam(5,80*s,-40,240,'zx')
    way(x=110*s)
    for y in (-60,-20):
        pin(90*s,y,240)

stage(38,38,REAR_RIGHT,"""
Press a white panel onto the black pins on each side. The pointed end is down.
Trykk et hvitt panel på de svarte pinnene på hver side. Spissen peker ned.
С каждой стороны наденьте на чёрные штифты белую панель. Острый конец смотрит вниз.
Drücke auf jeder Seite eine weiße Verkleidung auf die schwarzen Stifte. Die Spitze zeigt nach unten.
""",True)
for s in sides:
    way(x=70*s)
    p(64391 if s>0 else 64683,15,100*s,-100,240,'ZX' if s>0 else 'zx')

stage(39,39,[-1,-1,1],"""
Push black pins into the outer holes in front of and behind the cable sockets of both motors. Press a 9L beam onto the four front pins and another onto the four rear pins.
Skyv svarte pinner inn i de ytterste hullene foran og bak kabelkontaktene på begge motorene. Trykk en 9L-bjelke på de fire fremste pinnene og en på de fire bakerste.
Вставьте чёрные штифты в крайние отверстия спереди и сзади от разъёмов обоих моторов. Наденьте одну балку 9L на четыре передних штифта, другую на четыре задних.
Stecke schwarze Stifte in die äußeren Löcher vor und hinter den Kabelanschlüssen beider Motoren. Drücke einen 9L-Träger auf die vier vorderen Stifte und einen auf die vier hinteren.
""",True)
way(y=-50)
for s in sides:
    for z in (200,280):
        for x in (40,80):
            pin(s*x,-210,z,'yx')
way(y=-110)
for z in (200,280):
    beam(9,0,-220,z,'Zy')

stage(40,40,UPSIDE_DOWN,"""
Lay the touch sensor upside down. Push a grey 3L axle through the middle cross hole. Push a long blue pin through the hole farthest from the red button. Both must stick out the same on both sides.
Legg trykksensoren opp ned. Skyv en grå 3L-aksel gjennom krysshullet i midten. Skyv en lang blå pinne gjennom hullet lengst fra den røde knappen. Begge skal stikke like langt ut på begge sider.
Положите датчик касания вверх дном. Проденьте серую ось 3L через среднее крестообразное отверстие. Проденьте длинный синий штифт через отверстие, самое дальнее от красной кнопки. Они должны выступать с обеих сторон одинаково.
Lege den Berührungssensor auf den Kopf. Schiebe eine graue 3L-Achse durch das mittlere Kreuzloch. Schiebe einen langen blauen Stift durch das Loch, das am weitesten vom roten Knopf entfernt ist. Beide müssen auf beiden Seiten gleich weit herausstehen.
""",BOX)
p(95648,15,0,-240,260,'Xy')
way(x=-70)
pin(0,-240,240,'xy',6558)
p(4519,71,0,-240,260)

stage(40,40,[1,1.1,1,0,1,0],"""
Press a red cross block onto the axle and the long blue pin from each side. Push a blue axle pin into the cross hole of each block, cross end first.
Trykk en rød kryssblokk på akselen og den lange blå pinnen fra hver side. Skyv en blå akselpinne inn i krysshullet i hver blokk med kryssenden først.
С каждой стороны наденьте красный крестовый блок на ось и длинный синий штифт. В крестообразное отверстие каждого блока вставьте крестообразным концом синий осевой штифт.
Drücke von jeder Seite einen roten Kreuzblock auf die Achse und den langen blauen Stift. Stecke in das Kreuzloch jedes Blocks einen blauen Achsstift, Kreuzende zuerst.
""",MORE)
for s in sides:
    way(x=60*s)
    p(42003,4,s*20,-240,260,'yZ')
    way(x=60*s,y=50)
    pin(20*s,-230,280,'Yx',43093)

stage(40,40,REAR_RIGHT,"""
Turn the sensor the right way up. Push its two blue pins into holes 4 and 6 of the rear 9L beam. The red button points to the back.
Snu sensoren rett vei. Skyv de to blå pinnene inn i hull 4 og 6 i den bakerste 9L-bjelken. Den røde knappen peker bakover.
Переверните датчик в обычное положение. Вставьте два его синих штифта в отверстия 4 и 6 задней балки 9L. Красная кнопка смотрит назад.
Drehe den Sensor richtig herum. Drücke seine zwei blauen Stifte in Loch 4 und 6 des hinteren 9L-Trägers. Der rote Knopf zeigt nach hinten.
""",True)
dock(y=-80)

stage(41,41,FRONT_LEFT,"""
Turn the unit around. Put a 2×4 L beam into the slot of each motor, short leg to the front, cross hole at the bottom. From outside, push two long blue pins through motor and beam, long end first.
Snu delen. Sett en 2×4-vinkelbjelke i sporet på hver motor med det korte beinet fremover og krysshullet nederst. Skyv to lange blå pinner gjennom motor og bjelke fra utsiden med den lange enden først.
Поверните узел. Вставьте в паз каждого мотора угловую балку 2×4 коротким плечом вперёд, крестообразным отверстием вниз. Снаружи проденьте через мотор и балку по два длинных синих штифта длинным концом.
Drehe die Einheit um. Setze in den Schlitz jedes Motors einen 2×4-Winkelträger, kurzer Schenkel nach vorn, Kreuzloch unten. Schiebe von außen je zwei lange blaue Stifte durch Motor und Träger, langes Ende zuerst.
""",True)
for s in sides:
    way()
    p(32140,0,60*s,-120,180,'Zx')
    way(x=80*s)
    for y in (-140,-180):
        pin(80*s,y,180,into(s),6558)

stage(41,41,FRONT_LEFT,"""
Turn the unit so that the red button points away from you. From outside, push a red pin through the short leg of each L beam, the hollow end stays outside. Push a grey 3L axle into the hollow end on your left only, two holes of it still stick out.
Snu enheten slik at den røde knappen peker bort fra deg. Skyv en rød pinne gjennom det korte beinet på hver vinkelbjelke fra utsiden, den hule enden blir på utsiden. Skyv en grå 3L-aksel inn i den hule enden bare til venstre for deg, to hull av den stikker fortsatt ut.
Поверните блок так, чтобы красная кнопка смотрела от вас. Снаружи проденьте через короткое плечо каждой угловой балки красный штифт, полый конец остаётся снаружи. Серую ось 3L вставьте только в полый конец слева от вас, снаружи остаётся длина в два отверстия.
Drehe die Einheit so, dass der rote Knopf von dir weg zeigt. Schiebe von außen einen roten Stift durch den kurzen Schenkel jedes Winkelträgers, das hohle Ende bleibt außen. Stecke eine graue 3L-Achse nur in das hohle Ende links von dir, zwei Löcher davon schauen noch heraus.
""",True)
for s in sides:
    way(x=70*s)
    pin(60*s,-180,160,into(s),32054)
way()
p(4519,71,-100,-180,160)
slip(-160, -130)

stage(42,42,[-.24,-.71,.66],"""
Set the drive unit behind the robot. Plug the cable from port C into the motor on the speaker side. Plug the cable from port B into the motor on the USB side. Plug the cable from port 1 into the touch sensor.
Sett drivenheten bak roboten. Koble kabelen fra port C til motoren på høyttalersiden. Koble kabelen fra port B til motoren på USB-siden. Koble kabelen fra port 1 til trykksensoren.
Поставьте блок привода позади робота. Подключите кабель от порта C к мотору со стороны динамика. Подключите кабель от порта B к мотору со стороны USB. Подключите кабель от порта 1 к датчику касания.
Stelle die Antriebseinheit hinter den Roboter. Stecke das Kabel von Anschluss C in den Motor auf der Lautsprecherseite. Stecke das Kabel von Anschluss B in den Motor auf der USB-Seite. Stecke das Kabel von Anschluss 1 in den Berührungssensor.
""")
dock(z=130)
near(40)

stage(42,42,REAR_LEFT,"""
Slide the drive unit straight against the back of the robot. Lift the robot a little until the free end hole of the roller support meets the red pin. Hold both together.
Skyv drivenheten rett inn mot baksiden av roboten. Løft roboten litt til det ledige ytterste hullet i rullestøtten står rett ved den røde pinnen. Hold delene sammen.
Придвиньте блок привода прямо к задней стороне робота. Немного приподнимите робота, чтобы свободное крайнее отверстие опоры ролика совпало с красным штифтом. Держите обе части вместе.
Schiebe die Antriebseinheit gerade an die Rückseite des Roboters. Hebe den Roboter etwas an, bis das freie Endloch der Rollenstütze vor dem roten Stift steht. Halte beide Teile zusammen.
""")
dock(z=130)
# The red pins stop behind the end holes of the roller supports. No joint closes in this direction.
for s in sides:
    aim((90*s,-180,256), (90*s,-180,174))

stage(42,42,[.67,-.57,.47],"""
From outside, push a grey 3L axle through the free end hole of the roller support into the red pin. One hole of it still sticks out. Now the drive unit holds on this side.
Skyv en grå 3L-aksel fra utsiden gjennom det ledige ytterste hullet i rullestøtten og inn i den røde pinnen. Ett hull av den stikker fortsatt ut. Nå sitter drivenheten fast på denne siden.
Снаружи проденьте серую ось 3L через свободное крайнее отверстие опоры ролика в красный штифт. Снаружи остаётся длина в одно отверстие. Теперь блок привода держится с этой стороны.
Schiebe von außen eine graue 3L-Achse durch das freie Endloch der Rollenstütze in den roten Stift. Ein Loch davon schaut noch heraus. Jetzt hält die Antriebseinheit auf dieser Seite.
""")
# The bent support stands in the way of this axle until the unit is in place.
p(4519,71,100,-180,160)
slip(110, 70)
near()


def strut(s):
    way(x=90*s)
    beam(9,100*s,-220,180,'zx')
    way(x=140*s)
    for y in (-240,-280):
        pin(110*s,y,180)
    near()


stage(43,43,FRONT_LEFT,"""
Turn the robot around. Count the holes of a 9L beam from the top and push black pins into holes 2 and 4. On the speaker side, press the beam onto the red pin at the top and the three blue pins below it.
Snu roboten. Tell hullene i en 9L-bjelke ovenfra, og skyv svarte pinner inn i hull 2 og 4. Trykk bjelken på den røde pinnen øverst og de tre blå pinnene under den på høyttalersiden.
Поверните робота. Считайте отверстия балки 9L сверху и вставьте чёрные штифты в отверстия 2 и 4. Со стороны динамика наденьте балку на красный штифт вверху и три синих под ним.
Drehe den Roboter um. Zähle die Löcher eines 9L-Trägers von oben und stecke schwarze Stifte in Loch 2 und 4. Drücke den Träger auf der Lautsprecherseite auf den roten Stift oben und die drei blauen Stifte darunter.
""")
strut(1)


# Pages 44–46 and 53–55. Track frames. Holes count from the front of the 15L inner rail.
def hole(k):
    return -80 + 20*(k-1)


def rail(s):
    beam(15,100*s,0,hole(8),'yx')
    way(x=-70*s)
    pin(100*s,0,hole(2),out(s),6558)
    for k in (1,8,9):
        pin(90*s,0,hole(k))


def spacers(s):
    way(x=50*s)
    for k in (4,13,15):
        pin(110*s,0,hole(k))
    way(x=110*s)
    for k in (3,14):
        beam(3,120*s,0,hole(k),'yx')


def bridge(s):
    way(x=-100*s)
    p(32073,71,140*s,0,hole(6))
    way(x=-50*s)
    pin(110*s,0,hole(7))
    # 60483 has its axle hole at local Z=0 and its pin hole at +20.
    way()
    beam(2,120*s,0,hole(6),'yX')


def bridge_end(s):
    for x in (140,160):
        beam(2,x*s,0,hole(6),'yX')
    pin(160*s,0,hole(7),out(s),6558)
    apart(([1],(80*s,0,0)), ([2],(200*s,0,0)), ([3],(130*s,0,0)))


def front_wheel(s):
    way(x=-130*s)
    p(32209,72,125*s,0,hole(3),out(s))
    way(x=70*s)
    p(56145,0,140*s,0,hole(3),'zy' if s>0 else 'Zy')
    way(x=100*s)
    p('32123b',14,165*s,0,hole(3),'Zy')


def outer_rail(s):
    beam(13,180*s,0,hole(9),'yx')
    p(55013,72,110*s,0,hole(14),out(s))
    p('32123b',14,165*s,0,hole(14),'Zy')
    p(56145,0,140*s,0,hole(14),'zy' if s>0 else 'Zy')
    apart(([2],(175*s,0,0)), ([3],(-40*s,0,0)), ([4],(-90*s,0,0)))


def belt(s):
    # Support contour in (Z,Y), sampled at equal pitch around the three centres.
    # The middle of a straight tread's running face is local (0,-40,0).
    support = []
    for k in range(720):
        a = pi*k/360
        c,d = cos(a),sin(a)
        z,y,r = max([(-40,0,40),(180,0,40),(80,-60,51)], key=lambda t:t[0]*c+t[1]*d+t[2])
        support.append((z+c*r,y+d*r))
    support.append(support[0])
    edges = [(a,b,hypot(b[0]-a[0],b[1]-a[1])) for a,b in zip(support,support[1:])]
    pitch = sum(l for a,b,l in edges)/36
    def at(t):
        t %= 36*pitch
        for (u,v),(w,h),length in edges:
            if t <= length:
                return (u+(w-u)*t/length,v+(h-v)*t/length)
            t -= length
        return support[0]
    for k in range(36):
        z,y = at(k*pitch)
        a,b = at((k-.5)*pitch)
        c,d = at((k+.5)*pitch)
        tz,ty = (c-a)/hypot(c-a,d-b),(d-b)/hypot(c-a,d-b)
        p('53992k01',256,s*140,y+40*tz,z-40*ty,[0,0,-1,ty,tz,0,tz,-ty,0])


def corner(s):
    way(x=70*s)
    p(32140,0,120*s,-180,160,'zX')
    near()


stage(44,44,FRONT_LEFT,"""
Build the left track frame on the table. Count the holes of a 15L beam from the front and push the pins in from the inner side. Long blue pin into hole 2, long end first. Black pins into holes 1, 8 and 9.
Bygg venstre belteramme på bordet. Tell hullene i en 15L-bjelke forfra, og skyv pinnene inn fra innsiden. Lang blå pinne i hull 2 med den lange enden først. Svarte pinner i hull 1, 8 og 9.
Соберите левую раму гусеницы на столе. Считайте отверстия балки 15L спереди и вставляйте штифты с внутренней стороны. Длинный синий штифт в отверстие 2 длинным концом. Чёрные штифты в отверстия 1, 8 и 9.
Baue den linken Kettenrahmen auf dem Tisch. Zähle die Löcher eines 15L-Trägers von vorn und stecke die Stifte von der Innenseite ein. Langer blauer Stift in Loch 2, langes Ende zuerst. Schwarze Stifte in Loch 1, 8 und 9.
""",True)
rail(1)

stage(44,44,FRONT_LEFT,"""
From the outer side, push black pins into holes 4, 13 and 15. Press a 3L beam onto the two front pins and another onto the two rear pins.
Fra yttersiden skyver du svarte pinner inn i hull 4, 13 og 15. Trykk en 3L-bjelke på de to fremste pinnene og en på de to bakerste.
С наружной стороны вставьте чёрные штифты в отверстия 4, 13 и 15. Наденьте одну балку 3L на два передних штифта, другую на два задних.
Stecke von der Außenseite schwarze Stifte in Loch 4, 13 und 15. Drücke einen 3L-Träger auf die zwei vorderen Stifte und einen auf die zwei hinteren.
""",True)
spacers(1)

stage(45,45,FRONT_LEFT,"""
Build the bridge on the table. Push a black pin into the round hole of a 2L beam. Push a grey 5L axle through the cross hole until it sticks out as far as the pin on that side.
Bygg broen på bordet. Skyv en svart pinne inn i det runde hullet i en 2L-bjelke. Skyv en grå 5L-aksel gjennom krysshullet til den stikker like langt ut som pinnen på den siden.
Соберите мостик на столе. Вставьте чёрный штифт в круглое отверстие балки 2L. Проденьте серую ось 5L через крестообразное отверстие, чтобы с этой стороны она выступала так же, как штифт.
Baue die Brücke auf dem Tisch. Stecke einen schwarzen Stift in das runde Loch eines 2L-Trägers. Schiebe eine graue 5L-Achse durch das Kreuzloch, bis sie auf dieser Seite so weit heraussteht wie der Stift.
""",BOX)
bridge(1)

stage(45,45,FRONT_LEFT,"""
Push a long blue pin into the round hole of a second 2L beam, short end first. Slide this beam onto the axle, with the pin pointing away from the first 2L beam. Slide a third 2L beam onto the axle and the pin.
Skyv en lang blå pinne inn i det runde hullet i en ny 2L-bjelke med den korte enden først. Skyv denne bjelken på akselen, med pinnen pekende bort fra den første 2L-bjelken. Skyv en tredje 2L-bjelke på akselen og pinnen.
Вставьте длинный синий штифт коротким концом в круглое отверстие второй балки 2L. Наденьте эту балку на ось так, чтобы штифт смотрел от первой балки 2L. Наденьте третью балку 2L на ось и штифт.
Stecke einen langen blauen Stift in das runde Loch eines zweiten 2L-Trägers, kurzes Ende zuerst. Schiebe diesen Träger auf die Achse, der Stift zeigt vom ersten 2L-Träger weg. Schiebe einen dritten 2L-Träger auf die Achse und den Stift.
""",MORE)
bridge_end(1)

stage(45,45,[1,-.5,-.7],"""
Push the axle of the bridge into hole 6 of the 15L beam and its black pin into hole 7.
Skyv akselen på broen inn i hull 6 i 15L-bjelken og den svarte pinnen inn i hull 7.
Вставьте ось мостика в отверстие 6 балки 15L, а чёрный штифт в отверстие 7.
Stecke die Achse der Brücke in Loch 6 des 15L-Trägers und den schwarzen Stift in Loch 7.
""",True)
dock(x=80)

stage(45,45,FRONT_LEFT,"""
From the inner side, push the dark grey axle with stop through hole 3 until the stop touches the beam. Slide on a black rim and a yellow half bush. The axle sticks out 3 mm.
Fra innsiden skyver du den mørkegrå akselen med stopp gjennom hull 3 til stoppen møter bjelken. Skyv på en svart felg og en gul halvbøssing. Akselen stikker ut 3 mm.
С внутренней стороны проденьте тёмно-серую ось с упором через отверстие 3, пока упор не коснётся балки. Наденьте чёрный обод и жёлтую полувтулку. Ось выступает на 3 мм.
Schiebe von der Innenseite die dunkelgraue Achse mit Anschlag durch Loch 3, bis der Anschlag den Träger berührt. Schiebe eine schwarze Felge und eine gelbe Halbbuchse auf. Die Achse schaut 3 mm heraus.
""",True)
front_wheel(1)

stage(46,46,FRONT_LEFT,"""
Build the outer rail. From outside, push the dark grey 8L axle with stop through the second hole from the rear of a 13L beam. Slide on a yellow half bush and a black rim. Four holes of the axle stay free beyond the rim.
Bygg den ytre skinnen. Skyv den mørkegrå 8L-akselen med stopp fra utsiden gjennom det nest bakerste hullet i en 13L-bjelke. Skyv på en gul halvbøssing og en svart felg. Fire hull av akselen er fri utenfor felgen.
Соберите наружную балку. Снаружи проденьте тёмно-серую ось 8L с упором через второе сзади отверстие балки 13L. Наденьте жёлтую полувтулку и чёрный обод. За ободом остаётся свободная часть оси длиной в четыре отверстия.
Baue die äußere Schiene. Schiebe die dunkelgraue 8L-Achse mit Anschlag von außen durch das zweite Loch von hinten eines 13L-Trägers. Schiebe eine gelbe Halbbuchse und eine schwarze Felge auf. Hinter der Felge bleiben vier Löcher der Achse frei.
""",BOX)
outer_rail(1)

stage(46,46,FRONT_LEFT,"""
Press the outer rail onto the front axle, the bridge and the long blue pin. The long axle goes through hole 14 of the 15L beam. Both rims must turn easily.
Trykk den ytre skinnen på den fremste akselen, broen og den lange blå pinnen. Den lange akselen skal gjennom hull 14 i 15L-bjelken. Begge felgene skal gå lett rundt.
Наденьте наружную балку на переднюю ось, мостик и длинный синий штифт. Длинная ось проходит через отверстие 14 балки 15L. Оба обода должны легко вращаться.
Drücke die äußere Schiene auf die vordere Achse, die Brücke und den langen blauen Stift. Die lange Achse kommt durch Loch 14 des 15L-Trägers. Beide Felgen müssen sich leicht drehen.
""",True)
dock(x=120)

stage(47,47,FRONT_LEFT,"""
Press the track frame onto the speaker side of the robot. The pins and the short axle go into the EV3, the long axle into the red hub of the motor.
Trykk belterammen på høyttalersiden av roboten. Pinnene og den korte akselen går inn i EV3, og den lange akselen går inn i det røde navet på motoren.
Прижмите раму гусеницы к роботу со стороны динамика. Штифты и короткая ось входят в EV3, длинная ось входит в красную ступицу мотора.
Drücke den Kettenrahmen an die Lautsprecherseite des Roboters. Die Stifte und die kurze Achse gehen in den EV3, die lange Achse in die rote Nabe des Motors.
""")
dock(x=110)

stage(48,48,[1,-.6,-.3],"""
Stretch a rubber track around both rims and over the two large gears. The wide ribs are outside, the small teeth inside. Turn it once around by hand.
Legg et gummibelte rundt begge felgene og over de to store tannhjulene. De brede ribbene er utvendig og de små tennene innvendig. Vri det rundt én gang for hånd.
Натяните резиновую гусеницу на оба обода и на две большие шестерни. Широкие рёбра снаружи, мелкие зубцы внутри. Прокрутите её один раз рукой.
Lege eine Gummikette um beide Felgen und über die zwei großen Zahnräder. Die breiten Rippen sind außen, die kleinen Zähne innen. Drehe sie einmal von Hand herum.
""")
belt(1)
near(120)

stage(49,49,FRONT_LEFT,"""
Press a 2×4 L beam onto the 9L beam, short leg at the top and to the back. Its cross hole goes onto the 3L axle.
Trykk en 2×4-vinkelbjelke på 9L-bjelken med det korte beinet øverst og bakover. Krysshullet går på 3L-akselen.
Наденьте на балку 9L угловую балку 2×4 коротким плечом вверху и назад. Крестообразное отверстие наденьте на ось 3L.
Drücke einen 2×4-Winkelträger auf den 9L-Träger, der kurze Schenkel oben und nach hinten. Das Kreuzloch kommt auf die 3L-Achse.
""")
corner(1)

stage(50,50,FRONT_RIGHT,"""
Build the right roller support on the table as a mirror image of the left one. Blue axle pin in hole 1 from the bottom, black pin in hole 2, dark grey 4L axle with stop in hole 3.
Bygg høyre rullestøtte på bordet som et speilbilde av den venstre. Blå akselpinne i hull 1 nedenfra, svart pinne i hull 2 og mørkegrå 4L-aksel med stopp i hull 3.
Соберите на столе правую опору ролика зеркально левой. Считая снизу: синий осевой штифт в отверстие 1, чёрный штифт в отверстие 2, тёмно-серая ось 4L с упором в отверстие 3.
Baue die rechte Rollenstütze auf dem Tisch als Spiegelbild der linken. Von unten: blauer Achsstift in Loch 1, schwarzer Stift in Loch 2, dunkelgraue 4L-Achse mit Anschlag in Loch 3.
""",True)
support(-1)

stage(50,50,[-.5,-.6,-1],"""
Slide on a large gear, a red bush and the last large gear. The last gear ends level with the axle.
Skyv på et stort tannhjul, en rød bøssing og det siste store tannhjulet. Det siste tannhjulet slutter jevnt med akselen.
Наденьте большую шестерню, красную втулку и последнюю большую шестерню. Последняя шестерня должна быть вровень с концом оси.
Schiebe ein großes Zahnrad, eine rote Buchse und das letzte große Zahnrad auf. Das letzte Zahnrad schließt bündig mit der Achse ab.
""",True)
roller(-1)

stage(51,51,[-.7,-.5,-1],"""
Turn the robot around. Press the roller support onto the USB side. At the top, the two black pins of the crossbar and the 3L axle go into it. At the bottom, its own two pins go into the rear holes of the EV3.
Snu roboten. Trykk rullestøtten på USB-siden. Øverst går de to svarte pinnene på tverrbjelken og 3L-akselen inn i den. Nederst går de to pinnene på støtten inn i de bakre hullene i EV3.
Поверните робота. Прижмите опору ролика со стороны USB. Вверху в неё входят два чёрных штифта поперечины и ось 3L. Внизу два её собственных штифта входят в задние отверстия EV3.
Drehe den Roboter um. Drücke die Rollenstütze auf die USB-Seite. Oben gehen die zwei schwarzen Stifte des Querträgers und die 3L-Achse hinein. Unten gehen ihre eigenen zwei Stifte in die hinteren Löcher des EV3.
""")
dock(x=-90)

stage(52,52,FRONT_RIGHT,"""
Count the holes of a 9L beam from the top and push black pins into holes 2 and 4. On the USB side, press the beam onto the red pin at the top and the three blue pins below it.
Tell hullene i en 9L-bjelke ovenfra, og skyv svarte pinner inn i hull 2 og 4. Trykk bjelken på den røde pinnen øverst og de tre blå pinnene under den på USB-siden.
Считайте отверстия балки 9L сверху и вставьте чёрные штифты в отверстия 2 и 4. Со стороны USB наденьте балку на красный штифт вверху и три синих под ним.
Zähle die Löcher eines 9L-Trägers von oben und stecke schwarze Stifte in Loch 2 und 4. Drücke den Träger auf der USB-Seite auf den roten Stift oben und die drei blauen Stifte darunter.
""")
strut(-1)

stage(53,53,FRONT_RIGHT,"""
Build the right track frame on the table as a mirror image of the left one. Push the pins in from the inner side. Long blue pin into hole 2 from the front, long end first. Black pins into holes 1, 8 and 9.
Bygg høyre belteramme på bordet som et speilbilde av den venstre. Skyv pinnene inn fra innsiden. Lang blå pinne i hull 2 forfra med den lange enden først. Svarte pinner i hull 1, 8 og 9.
Соберите на столе правую раму гусеницы зеркально левой. Вставляйте штифты с внутренней стороны. Длинный синий штифт во второе спереди отверстие длинным концом. Чёрные штифты в отверстия 1, 8 и 9.
Baue den rechten Kettenrahmen auf dem Tisch als Spiegelbild des linken. Stecke die Stifte von der Innenseite ein. Langer blauer Stift in Loch 2 von vorn, langes Ende zuerst. Schwarze Stifte in Loch 1, 8 und 9.
""",True)
rail(-1)

stage(53,53,FRONT_RIGHT,"""
From the outer side, push black pins into holes 4, 13 and 15. Press on the two 3L beams.
Fra yttersiden skyver du svarte pinner inn i hull 4, 13 og 15. Trykk på de to 3L-bjelkene.
С наружной стороны вставьте чёрные штифты в отверстия 4, 13 и 15. Наденьте две балки 3L.
Stecke von der Außenseite schwarze Stifte in Loch 4, 13 und 15. Drücke die zwei 3L-Träger auf.
""",True)
spacers(-1)

stage(54,54,FRONT_RIGHT,"""
Build the second bridge as a mirror image of the first. A black pin and a grey 5L axle go into a 2L beam and stick out equally far on one side.
Bygg den andre broen som et speilbilde av den første. En svart pinne og en grå 5L-aksel skal inn i en 2L-bjelke og stikke like langt ut på den ene siden.
Соберите второй мостик зеркально первому. Вставьте в балку 2L чёрный штифт и серую ось 5L, чтобы с одной стороны они выступали одинаково.
Baue die zweite Brücke als Spiegelbild der ersten. Ein schwarzer Stift und eine graue 5L-Achse kommen in einen 2L-Träger und stehen auf einer Seite gleich weit heraus.
""",BOX)
bridge(-1)

stage(54,54,FRONT_RIGHT,"""
Push a long blue pin into the round hole of a 2L beam, short end first. Slide this beam onto the axle, with the pin pointing away from the first 2L beam. Slide the last 2L beam onto the axle and the pin.
Skyv en lang blå pinne inn i det runde hullet i en 2L-bjelke med den korte enden først. Skyv denne bjelken på akselen, med pinnen pekende bort fra den første 2L-bjelken. Skyv den siste 2L-bjelken på akselen og pinnen.
Вставьте длинный синий штифт коротким концом в круглое отверстие балки 2L. Наденьте эту балку на ось так, чтобы штифт смотрел от первой балки 2L. Наденьте последнюю балку 2L на ось и штифт.
Stecke einen langen blauen Stift in das runde Loch eines 2L-Trägers, kurzes Ende zuerst. Schiebe diesen Träger auf die Achse, der Stift zeigt vom ersten 2L-Träger weg. Schiebe den letzten 2L-Träger auf die Achse und den Stift.
""",MORE)
bridge_end(-1)

stage(54,54,[-1,-1,-1],"""
Push the axle of the bridge into hole 6 of the 15L beam and its black pin into hole 7, counted from the front.
Skyv akselen på broen inn i hull 6 i 15L-bjelken og den svarte pinnen inn i hull 7, talt forfra.
Вставьте ось мостика в отверстие 6 балки 15L, а чёрный штифт в отверстие 7, считая спереди.
Stecke die Achse der Brücke in Loch 6 des 15L-Trägers und den schwarzen Stift in Loch 7, von vorn gezählt.
""",True)
dock(x=-80)

stage(54,54,FRONT_RIGHT,"""
From the inner side, push the dark grey axle with stop through hole 3 until the stop touches the beam. Slide on a black rim and a yellow half bush. The axle sticks out 3 mm.
Fra innsiden skyver du den mørkegrå akselen med stopp gjennom hull 3 til stoppen møter bjelken. Skyv på en svart felg og en gul halvbøssing. Akselen stikker ut 3 mm.
С внутренней стороны проденьте тёмно-серую ось с упором через отверстие 3, пока упор не коснётся балки. Наденьте чёрный обод и жёлтую полувтулку. Ось выступает на 3 мм.
Schiebe von der Innenseite die dunkelgraue Achse mit Anschlag durch Loch 3, bis der Anschlag den Träger berührt. Schiebe eine schwarze Felge und eine gelbe Halbbuchse auf. Die Achse schaut 3 mm heraus.
""",True)
front_wheel(-1)

stage(55,55,FRONT_RIGHT,"""
Build the second outer rail as a mirror image of the first. Four holes of the axle stay free beyond the rim.
Bygg den andre ytre skinnen som et speilbilde av den første. Fire hull av akselen er fri utenfor felgen.
Соберите вторую наружную балку зеркально первой. За ободом остаётся свободная часть оси длиной в четыре отверстия.
Baue die zweite äußere Schiene als Spiegelbild der ersten. Hinter der Felge bleiben vier Löcher der Achse frei.
""",BOX)
outer_rail(-1)

stage(55,55,FRONT_RIGHT,"""
Press the rail onto the front axle, the bridge and the long blue pin. The long axle goes through hole 14 of the 15L beam. Both rims must turn easily.
Trykk skinnen på den fremste akselen, broen og den lange blå pinnen. Den lange akselen skal gjennom hull 14 i 15L-bjelken. Begge felgene skal gå lett rundt.
Наденьте балку на переднюю ось, мостик и длинный синий штифт. Длинная ось проходит через отверстие 14 балки 15L. Оба обода должны легко вращаться.
Drücke die Schiene auf die vordere Achse, die Brücke und den langen blauen Stift. Die lange Achse kommt durch Loch 14 des 15L-Trägers. Beide Felgen müssen sich leicht drehen.
""",True)
dock(x=-120)

stage(56,56,FRONT_RIGHT,"""
Press the frame onto the USB side. The pins and the short axle go into the EV3, the long axle into the red hub of the motor.
Trykk rammen på USB-siden. Pinnene og den korte akselen går inn i EV3, og den lange akselen går inn i det røde navet på motoren.
Прижмите раму со стороны USB. Штифты и короткая ось входят в EV3, длинная ось входит в красную ступицу мотора.
Drücke den Rahmen an die USB-Seite. Die Stifte und die kurze Achse gehen in den EV3, die lange Achse in die rote Nabe des Motors.
""")
dock(x=-110)

stage(57,57,[-1,-.6,-.3],"""
Stretch the second track around both rims and over the two large gears. Turn it once around by hand. Both tracks must lie flat on the table.
Legg det andre beltet rundt begge felgene og over de to store tannhjulene. Vri det rundt én gang for hånd. Begge beltene skal ligge flatt på bordet.
Натяните вторую гусеницу на оба обода и на две большие шестерни. Прокрутите её один раз рукой. Обе гусеницы должны ровно лежать на столе.
Lege die zweite Kette um beide Felgen und über die zwei großen Zahnräder. Drehe sie einmal von Hand herum. Beide Ketten müssen flach auf dem Tisch liegen.
""")
belt(-1)
near(120)

stage(58,58,FRONT_RIGHT,"""
Press the second 2×4 L beam onto the 9L beam on this side, short leg at the top and to the back.
Trykk den andre 2×4-vinkelbjelken på 9L-bjelken på denne siden med det korte beinet øverst og bakover.
Наденьте вторую угловую балку 2×4 на балку 9L с этой стороны коротким плечом вверху и назад.
Drücke den zweiten 2×4-Winkelträger auf dieser Seite auf den 9L-Träger, der kurze Schenkel oben und nach hinten.
""")
corner(-1)


def fender(s):
    p(32140,0,120*s,-280,240,'yx')
    pin(110*s,-280,220)
    pin(110*s,-280,240,out(s),43093)
    p(61071 if s>0 else 61070,15,s*100,-280,240,'Xy')
    apart(([1],(60*s,0,0)), ([4],(-60*s,0,0)))


stage(59,59,[-1,-1.6,-1],"""
Push a blue axle pin into the cross hole of a 2×4 L beam, cross end first. Push a black pin into the hole next to it. Press a curved white cover onto both pins.
Skyv en blå akselpinne inn i krysshullet i en 2×4-vinkelbjelke med kryssenden først. Skyv en svart pinne inn i hullet ved siden av. Trykk et buet hvitt deksel på begge pinnene.
Вставьте синий осевой штифт крестообразным концом в крестообразное отверстие угловой балки 2×4. Вставьте чёрный штифт в соседнее отверстие. Наденьте на оба штифта изогнутый белый кожух.
Stecke einen blauen Achsstift mit dem Kreuzende in das Kreuzloch eines 2×4-Winkelträgers. Stecke einen schwarzen Stift in das Loch daneben. Drücke eine gebogene weiße Abdeckung auf beide Stifte.
""",BOX)
fender(-1)

stage(59,59,[-1,-1.5,-1],"""
Push the L beam onto the upper black pin and the blue pin below it on the USB side. The short leg points down and the cover lies behind the 9L beam.
Trykk vinkelbjelken på den øverste svarte pinnen og den blå pinnen under den på USB-siden. Det korte beinet peker ned, og dekselet ligger bak 9L-bjelken.
Наденьте угловую балку со стороны USB на верхний чёрный штифт и синий штифт под ним. Короткое плечо смотрит вниз, кожух находится позади балки 9L.
Drücke den Winkelträger auf der USB-Seite auf den oberen schwarzen Stift und den blauen Stift darunter. Der kurze Schenkel zeigt nach unten, die Abdeckung liegt hinter dem 9L-Träger.
""")
dock(x=-80)
near()

stage(60,60,[1,-1.6,-1],"""
Build the second cover as a mirror image of the first.
Bygg det andre dekselet som et speilbilde av det første.
Соберите второй кожух зеркально первому.
Baue die zweite Abdeckung als Spiegelbild der ersten.
""",BOX)
fender(1)

stage(60,60,[1,-1.5,-1],"""
Turn the robot around. Push the L beam onto the same two pins on the speaker side.
Snu roboten. Trykk vinkelbjelken på de samme to pinnene på høyttalersiden.
Поверните робота. Наденьте угловую балку на такие же два штифта со стороны динамика.
Drehe den Roboter um. Drücke den Winkelträger auf der Lautsprecherseite auf die gleichen zwei Stifte.
""")
dock(x=80)
near()

stage(61,61,[1,-1,1],"""
Turn the back of the robot to you. Push a red tooth onto the blue axle pin on each side of the cab. The point faces the front, the smooth side is outside.
Snu baksiden av roboten mot deg. Skyv en rød tann på den blå akselpinnen på hver side av førerhuset. Spissen peker fremover, og den glatte siden er utvendig.
Поверните робота задней стороной к себе. С каждой стороны кабины наденьте на синий осевой штифт красный зуб. Остриё смотрит вперёд, гладкая сторона наружу.
Drehe die Rückseite des Roboters zu dir. Drücke auf jeder Seite des Fahrerhauses einen roten Zahn auf den blauen Achsstift. Die Spitze zeigt nach vorn, die glatte Seite nach außen.
""")
for s in sides:
    way(x=70*s)
    p(41669,4,100*s,-300,160,'yX' if s>0 else 'Yx')
near()

stage(62,63,FRONT_RIGHT,"""
Turn the robot around: your ROBODOZ3R is ready, with the remote control beside it. Compare the cables with the small pictures: B and C in the first, A, 1 and 4 in the second. No cable may touch the blade links or the tracks.
Snu roboten: ROBODOZ3R er ferdig, med fjernkontrollen ved siden av. Sammenlign kablene med de små bildene: B og C i det første, A, 1 og 4 i det andre. Ingen kabel må ta borti skjærstengene eller beltene.
Поверните робота: ROBODOZ3R готов, пульт лежит рядом. Сравните кабели с маленькими рисунками: B и C на первом, A, 1 и 4 на втором. Кабели не должны касаться тяг отвала и гусениц.
Drehe den Roboter um: Dein ROBODOZ3R ist fertig, die Fernbedienung liegt daneben. Vergleiche die Kabel mit den kleinen Bildern: B und C im ersten, A, 1 und 4 im zweiten. Kein Kabel darf die Schildstangen oder die Ketten berühren.
""")
p(72156,15,-320,-5,-100,'zy')
pulled().append((range(1,count()+1), WAY))  # The finished robot in full colour.

# Page 63. Only the brick, motors and sensors with their cables: first B and C, then A, 1 and 4
# without the large motors, which hide the rear ports.
placed = [row.split()[-1] for step in STEPS for row in step[3]]
short = [i for i,name in enumerate(placed) if name in ('95646.dat','99455.dat','95654.dat','95648.dat')]
long = [i for i,name in enumerate(placed) if name in ('95646.dat','95658.dat')]
DETAILS[len(STEPS)] = [([1,-.8,-.35], long, count(), count()), ([-.45,-.8,.55], short, count(), count())]

# Page 63 again. Change the batteries: our own steps, with the fewest parts to take off. The order was checked on
# the model part by part: every unit slides free in the direction drawn.
FINISHED = len(STEPS)
GONE, OFF, POSE = [], set(), {}
LAST = FINISHED+11
EXTRA = [(FINISHED+1, ['Change the batteries', 'Bytt batterier', 'Замена батареек', 'Batterien wechseln'])]


def of(*spans):
    """The #n of all parts of these steps, each span being (first, last)."""
    ends = [0]
    for step in STEPS:
        ends.append(ends[-1]+len(step[3]))
    return [i for a,b in spans for i in range(ends[a-1]+1, ends[b]+1)]


CAB, CROSSBAR, LINKS = of((2,14),(29,52),(109,109)), of((56,62)), of((28,28))
SPEAKER, USB = of((78,78),(89,89),(107,107)), of((93,93),(104,105))
SUPPORT, BELT, REMOTE = of((90,91)), of((103,103)), of((110,110))
GONE.append((FINISHED+1, LAST, REMOTE))


def off(ids, x=0, y=0, z=0, until=LAST):
    """Draw these parts taken off, and leave them out of the steps after this one."""
    n = len(STEPS)
    OFF.add(n)
    pulled().append((ids, (x,y,z)))
    GONE.append((n+1, until, ids))


def shifted():
    """The red beam has moved one hole towards the USB side."""
    POSE.setdefault(f'{len(STEPS):02}', []).append((CROSSBAR, lambda pos,m: ([pos[0]-22,*pos[1:]],m)))


def hang():
    """The links hang down in front of the blade on their lower balls."""
    c,d = cos(LINK_TURN), sin(LINK_TURN)

    def move(pos, m):
        y,z = pos[1]-tip_y, pos[2]-tip_z
        return [pos[0], tip_y+c*y-d*z, tip_z+d*y+c*z], [
            *m[:3], *(c*a-d*b for a,b in zip(m[3:6],m[6:])), *(d*a+c*b for a,b in zip(m[3:6],m[6:]))]

    POSE.setdefault(f'{len(STEPS):02}', []).append((LINKS, move))


LINK_TURN = radians(100)

stage(63,63,[-.7,-.4,-1],"""
Follow these steps only to change AA batteries. The rechargeable battery is charged in the finished robot. Switch off the EV3. Unplug cables A, B and C from the front of the EV3 and cable 4 from the infrared sensor.
Følg disse trinnene bare når du skal bytte AA-batterier. Det oppladbare batteriet lades i den ferdige roboten. Slå av EV3. Trekk ut kabel A, B og C foran på EV3 og kabel 4 fra IR-sensoren.
Эти шаги нужны только для замены батареек AA. Аккумулятор заряжается прямо в готовом роботе. Выключите EV3. Отсоедините кабели A, B и C спереди от EV3 и кабель 4 от ИК-датчика.
Folge diesen Schritten nur, um AA-Batterien zu wechseln. Der Akku wird im fertigen Roboter geladen. Schalte den EV3 aus. Ziehe die Kabel A, B und C vorn aus dem EV3 und Kabel 4 aus dem Infrarotsensor.
""")
OFF.add(len(STEPS))
whole = [i for i in range(count()) if i+1 not in REMOTE]
DETAILS[len(STEPS)] = [([.56,-.71,-.44], sorted(i for i in {*short,*long} if placed[i] not in ('95654.dat','95648.dat')), count(), count()), (REAR_LEFT, whole, count(), count())]

stage(63,63,REAR_LEFT,"""
Turn the back of the robot to you. Pull the loose ends of cables B and C out to the back over the red beam, one after the other. Pull the loose end of cable 4 off the red beam too, and down and out at the speaker side. B and C stay plugged into the large motors, cable 4 into port 4.
Snu baksiden av roboten mot deg. Trekk de løse endene av kabel B og C ut bakover over den røde bjelken, én om gangen. Trekk også den løse enden av kabel 4 av den røde bjelken, ned og ut på høyttalersiden. B og C blir sittende i de store motorene, kabel 4 i port 4.
Поверните робота задней стороной к себе. Вытяните свободные концы кабелей B и C назад над красной балкой, один за другим. Свободный конец кабеля 4 тоже снимите с красной балки и выведите вниз и наружу со стороны динамика. B и C остаются в больших моторах, кабель 4 в порту 4.
Drehe die Rückseite des Roboters zu dir. Ziehe die losen Enden der Kabel B und C nacheinander über den roten Träger nach hinten heraus. Ziehe auch das lose Ende von Kabel 4 vom roten Träger und nach unten zur Lautsprecherseite heraus. B und C bleiben in den großen Motoren stecken, Kabel 4 in Anschluss 4.
""")
for s in sides:
    aim((100*s,-150,-50), (80*s,-215,130), (80*s,-240,330))
aim((60,-215,130), (165,-150,120), (225,-75,190))  # Cable 4 comes down off the red beam.

stage(63,63,FRONT_LEFT,"""
On the speaker side, pull the 9L beam with both L beams and the white cover off in one piece. The track stays on.
Trekk 9L-bjelken med begge vinkelbjelkene og det hvite dekselet av i ett stykke på høyttalersiden. Beltet blir sittende.
Со стороны динамика снимите одним куском балку 9L с обеими угловыми балками и белым кожухом. Гусеница остаётся на месте.
Ziehe auf der Lautsprecherseite den 9L-Träger mit beiden Winkelträgern und der weißen Abdeckung in einem Stück ab. Die Kette bleibt dran.
""")
off(SPEAKER, x=90)

stage(63,63,FRONT_RIGHT,"""
Turn the robot around. Pull the same piece off the USB side.
Snu roboten. Trekk det samme stykket av på USB-siden.
Поверните робота. Снимите такой же кусок со стороны USB.
Drehe den Roboter um. Ziehe das gleiche Stück auf der USB-Seite ab.
""")
off(USB, x=-90)

stage(63,63,FRONT_RIGHT,"""
Take the rubber track off its rims and gears on this side.
Ta gummibeltet av felgene og tannhjulene på denne siden.
Снимите с этой стороны резиновую гусеницу с ободов и шестерён.
Nimm auf dieser Seite die Gummikette von den Felgen und Zahnrädern.
""")
off(BELT, x=-110)
for y,z in ((20,-65), (20,205), (-95,80)):
    ARROWS.setdefault(f'{len(STEPS):02}', []).append([(-150,y,z), (-222,y,z)])

stage(63,63,FRONT_RIGHT,"""
Pull the roller support out sideways.
Trekk rullestøtten rett ut til siden.
Вытяните вбок опору ролика.
Ziehe die Rollenstütze seitlich heraus.
""")
off(SUPPORT, x=-90)

stage(63,63,[-.8,-.8,1],"""
Pull the red beam above the EV3 towards the USB side, by one hole. Its two black pins must come out of the roller support on the speaker side. Now the beam lies loose.
Trekk den røde bjelken over EV3 ett hull mot USB-siden. De to svarte pinnene må komme ut av rullestøtten på høyttalersiden. Nå ligger bjelken løs.
Сдвиньте красную балку над EV3 в сторону USB на одно отверстие. Два её чёрных штифта должны выйти из опоры ролика со стороны динамика. Теперь балка лежит свободно.
Ziehe den roten Träger über dem EV3 um ein Loch zur USB-Seite. Seine zwei schwarzen Stifte müssen aus der Rollenstütze auf der Lautsprecherseite kommen. Jetzt liegt der Träger lose.
""")
shifted()
pulled().append((CROSSBAR, (0,0,0)))
ARROWS[f'{len(STEPS):02}'] = [[(-136,-180,z), (-190,-180,z)] for z in (120,140)]
near(90)

stage(63,63,[1,-.2,-1],"""
Unclip the upper end of the black link from its ball on each side. Pull it outwards and let the link hang down.
Knepp den øverste enden av den svarte stangen av kulen på hver side. Trekk den utover, og la stangen henge ned.
С каждой стороны снимите верхний конец чёрной тяги с шара. Тяните наружу, потом опустите тягу вниз.
Löse auf jeder Seite das obere Ende der schwarzen Stange von der Kugel. Ziehe es nach außen und lass die Stange herunterhängen.
""")
shifted()
for s in sides:
    ARROWS.setdefault(f'{len(STEPS):02}', []).append([(78*s,crank_y,crank_z), (150*s,crank_y,crank_z)])
pulled().append((LINKS, (0,0,0)))
near(60)

stage(63,63,FRONT_LEFT,"""
Hold the cab below the lift motor and hold the red beam with it. Lift both straight up off the EV3, with cable A. The blade, the drive unit, cables 1, 4, B and C and the other track stay where they are.
Hold førerhuset under løftemotoren, og hold den røde bjelken sammen med det. Løft begge rett opp fra EV3, sammen med kabel A. Skjæret, drivenheten, kabel 1, 4, B og C og det andre beltet blir der de er.
Возьмите кабину под подъёмным мотором вместе с красной балкой. Снимите их с EV3 прямо вверх вместе с кабелем A. Отвал, привод, кабели 1, 4, B и C и вторая гусеница остаются на месте.
Fasse das Fahrerhaus unter dem Hubmotor und halte den roten Träger mit fest. Hebe beides gerade nach oben vom EV3 ab, zusammen mit Kabel A. Schild, Antriebseinheit, die Kabel 1, 4, B und C und die andere Kette bleiben, wo sie sind.
""")
shifted()
hang()
off(CAB+CROSSBAR, y=-150, until=LAST-1)

stage(63,63,[.55,-1.5,-1],"""
Now the battery lid is free. Press its two tabs on the speaker side and lift it off. Put in six new AA batteries, or the rechargeable battery, and close it.
Nå er batterilokket fritt. Trykk inn de to tappene på høyttalersiden, og løft det av. Sett i seks nye AA-batterier eller det oppladbare batteriet, og lukk igjen.
Теперь крышка батарейного отсека свободна. Нажмите на две её защёлки со стороны динамика и снимите её. Вставьте шесть новых батареек AA или аккумулятор и закройте отсек.
Jetzt ist der Batteriedeckel frei. Drücke seine zwei Laschen auf der Lautsprecherseite und nimm ihn ab. Setze sechs neue AA-Batterien oder den Akku ein und schließe das Fach.
""")
hang()
pulled().append(([1], (0,0,0)))
for z in (-46,46):
    aim((128,-138,z), (92,-80,z))  # The two tabs of the battery lid.

stage(63,63,FRONT_LEFT,f"""
Put everything back in reverse order, from step {len(STEPS)-1} to step {FINISHED+1}. Start with the cab: it goes onto the four black pins at the corners. At step {FINISHED+2}, lead B and C forward over the red beam, and cable 4 up in front of it and back over it to the infrared sensor. Compare the cables with step {FINISHED}.
Sett alt på plass igjen i omvendt rekkefølge, fra trinn {len(STEPS)-1} til trinn {FINISHED+1}. Begynn med førerhuset: Det skal ned på de fire svarte pinnene i hjørnene. På trinn {FINISHED+2} fører du B og C fremover over den røde bjelken, og kabel 4 opp foran den og bakover over den til IR-sensoren. Sammenlign kablene med trinn {FINISHED}.
Соберите всё в обратном порядке, от шага {len(STEPS)-1} до шага {FINISHED+1}. Начните с кабины: она надевается на четыре чёрных штифта по углам. На шаге {FINISHED+2} проведите B и C вперёд над красной балкой, а кабель 4 вверх перед ней и назад над ней к ИК-датчику. Сверьте кабели с шагом {FINISHED}.
Setze alles in umgekehrter Reihenfolge wieder zusammen, von Schritt {len(STEPS)-1} bis Schritt {FINISHED+1}. Beginne mit dem Fahrerhaus: Es kommt auf die vier schwarzen Stifte an den Ecken. Bei Schritt {FINISHED+2} führst du B und C über den roten Träger nach vorn, und Kabel 4 vor ihm nach oben und über ihn zurück zum Infrarotsensor. Vergleiche die Kabel mit Schritt {FINISHED}.
""")
shifted()
hang()
pulled().append((CAB+CROSSBAR, (0,-150,0)))
assert len(STEPS) == LAST


def also(n, eye):
    """Show step n from another side too, for the holes its picture hides."""
    first = [0]
    for step in STEPS:
        first.append(first[-1]+len(step[3]))
    views = DETAILS.setdefault(n, [])
    label, new = f'{n:02}', f"{n:02}{'abc'[len(views)]}"
    views.append((eye, range(first[FOCUS.get(n,1)-1], first[n-1]), first[n-1], first[n]))
    for table in (PULL, ARROWS, ZOOM, POSE):
        if label in table:
            table[new] = table[label]


for n, eye in {7: FRONT_RIGHT, 14: [.2,-1,.6], 24: FRONT_RIGHT, 30: FRONT_RIGHT, 42: FRONT_LEFT, 50: [-.6,1.2,-.6],
               52: [1,-.6,1], 58: REAR_RIGHT, 62: [.79,-.57,.21], 64: REAR_LEFT, 68: FRONT_LEFT, 73: FRONT_RIGHT, 74: FRONT_RIGHT, 75: [.61,-.71,-.35],
               86: [-.4,-.6,1], 87: [.56,.62,-.56], 101: [.4,-.6,1], 102: [-.56,.62,-.56]}.items():
    also(n, eye)
PULL['52a'] = PULL['52'][::2]  # Only the axle on the near side.
# The exhaust once more from below, leaning, with all six parts apart, to show the holes at the lower ends.
exhaust = range(136, 142)
DETAILS[51] = [([1,.7,.45,1,0,0], range(0), exhaust.start, exhaust.stop)]
PULL['51a'] = [([i+1], (0,-42*k,0)) for k,i in enumerate(exhaust) if k]
# How far an axle goes in, cut open along it: the axle and the parts around it, the hindmost first.
UP, SIDE = [0,-1,0], [1,0,0]
SECTIONS = {step: [dict(axis=axis, show=show, eye=eye, width=110)] for step,axis,show,eye in (
    (9, 31, [20], SIDE), (12, 37, [32,36], UP), (31, 86, [85], UP), (34, 87, [88,89,90,92,93,95], UP),
    (54, 148, [145,149,150,151], UP), (58, 164, [161], UP), (70, 197, [195], UP), (74, 210, [202,208], UP),
    (77, 211, [205,209,145], UP), (81, 225, [226,227], UP), (96, 295, [296,297], UP), (84, 231, [215,223,232,233], UP), (85, 235, [234,236,237], UP),
    (91, 278, [275,279,280,281], UP), (99, 301, [285,293,302,303], UP), (100, 305, [304,306,307], UP))}
# The circle on the rim in step 51 shows, but its raised middle covers half of what the check looks for.
# The big unit in step 121 goes back on in one move. Its pins and holes show in step 62.
UNSEEN = {51: dict(hole=1), 121: dict(hole=2, pin=2)}


def SWEEP(step):
    """The blade from the floor to its highest place, for the check of the cables."""
    if not 28 <= step <= FINISHED:  # It rests while the batteries are changed.
        return []
    cranks, arms, links = [i for i in of((8,13)) if i in range(38,42)], of((16,26)), of((28,28))
    ball = crank_y+160, crank_z+60  # From the motor axle, which turns the red blocks.
    moves = []

    def turned(y, z, a):
        return cos(a)*y-sin(a)*z, sin(a)*y+cos(a)*z

    def about(y, z, a, to=None):
        """Turn by a about the line through y and z, and take that line to another place."""
        def move(at, m):
            j,k = turned(at[1]-y, at[2]-z, a)
            v = [turned(i,j, a) for i,j in zip(m[3:6], m[6:])]
            return [at[0], j+(to or (y,z))[0], k+(to or (y,z))[1]], [*m[:3], *(i for i,_ in v), *(j for _,j in v)]
        return move

    for crank in map(radians, (-30, -15, 12, 24)):
        y,z = turned(*ball, crank)
        y,z = y-160, z-60
        cy,cz = y+40, z+80
        lean = (dy**2 + dz**2 + cy**2 + cz**2 - (160**2 - 60**2)) / 2
        arm = atan2(cz,cy) - atan2(dz,dy) + acos(lean / (hypot(dy,dz)*hypot(cy,cz))) - 2*pi - pitch
        j,k = turned(tip_y+40, tip_z+80, arm)
        link = atan2(k-80-z, j-40-y) - atan2(tip_z-crank_z, tip_y-crank_y)
        moves += [(i, about(-160, -60, crank)) for i in cranks]
        moves += [(i, about(-40, -80, arm)) for i in arms]
        moves += [(i, about(crank_y, crank_z, link, (y,z))) for i in links]
    return moves


# Ways of the flat cables from the device to the EV3 with their first step, see cables.py.
LEADS = {
    "A": dict(cm=25, device=20, brick=1, by=1, ways=[
        (6, dict(ends="brick", points=[(-94.5, -167.1, 237.8), (-98.8, -169.3, 178.3), (-93.5, -161.5, 130.3),
            (-99.4, -132.1, 81.8), (-116.5, -82.3, 60.2), (-122.6, -69.2, 50.5), (-119.8, -77.4, -11.7),
            (-97.8, -92.5, -74.9), (-86.2, -100, -125.2), (-66.7, -60.7, -182.3), (-38.8, 18.4, -111.6),
            (-57, -18, -130)],
            flat={2: (0.24, 0.9, 0.36), 3: (-0.22, -0.15, 0.96), 4: (-0.92, -0.11, 0.38), 5: (-0.41, -0.61, 0.68),
                  6: (-0.56, -0.4, -0.72), 7: (-0.12, -0.09, -0.99), 8: (-0.99, 0.11, -0.07),
                  9: (-0.99, -0.1, -0.03)},
            level=[[0, -1, 0], [0, 0, 1]])),
        (15, dict(ends="device brick", points=[(0, -162, 162), (40.7, -128.3, 136.6), (-2.1, -126.6, 191.6),
            (-14.1, -116.3, 157.9), (-46.2, -123.9, 110.4), (-78.9, -135.8, 60.4), (-107.6, -91.4, -1),
            (-114.3, -89.4, -12.7), (-119.6, -96.1, -59.7), (-107.4, -92.2, -130.5), (-81.7, -64.1, -168.3),
            (6.5, -26.6, -151.3), (-57, -18, -130)],
            flat={2: (-0.98, -0.21, -0.05), 3: (-0.14, 0.01, 0.99), 4: (-0.65, 0.49, 0.57), 5: (-0.68, 0.09, 0.73),
                  6: (-0.94, 0.27, 0.2), 7: (-0.9, -0.43, -0.04), 8: (-0.71, -0.31, -0.63), 9: (-0.4, -0.2, 0.9),
                  10: (-0.64, 0.56, -0.52)})),
        (111, dict(ends="device", points=[(0, -162, 162), (37.7, -124.9, 134.5), (4.8, -128, 191.1),
            (8.7, -100.2, 160.3), (-43.7, -130.7, 98.8), (-94.2, -133.7, 38.2), (-113.8, -94.5, 6.1),
            (-114.4, -92.5, 2.9), (-130.7, -54.2, -78.4), (-132.8, -57.1, -126), (-127.8, -80.9, -196.3)],
            flat={2: (-0.4, 0.24, 0.89), 3: (-0.31, 0.08, 0.95), 4: (-0.7, -0.46, -0.54), 5: (0.04, -0.57, 0.82),
                  6: (-0.84, -0.3, -0.46), 7: (-0.02, -0.46, 0.89)},
            level=[[0, -1, 0], [0, -1, 0]])),
        (119, dict(ends="device", away=True, points=[(0, -312, 162), (-103, -381.5, 208.5), (-41.2, -356.5, 272.5),
            (-147.8, -338.9, 187.5), (-137.1, -225.7, 84.5), (-126.1, -189.1, 56.8), (-117.2, -120, 10.8)],
            flat={2: (-0.34, 0.73, 0.59), 3: (-0.29, 0.32, 0.9), 4: (0.16, 0.8, 0.57)},
            level=[[0, -1, 0], [0, 0, 1]])),
    ]),
    "B": dict(cm=35, device=175, brick=1, by=1, ways=[
        (6, dict(ends="brick", points=[(-117.7, -189.8, 279.4), (-159.8, -230.5, 286.3), (-156.4, -252.4, 254.1),
            (-123.1, -156.7, 226.6), (-97.8, -82.4, 179), (-133, -114.7, 130.2), (-106.8, -116.9, 51),
            (-100, -87.6, 26.9), (-92.2, -81.6, -14.6), (-97.5, -80, -39.7), (-96.5, -73.2, -73.5),
            (-86.1, -78.2, -134.6), (-33.9, -64.2, -170.2), (-54.7, 7.1, -138.6), (-29, -18, -130)],
            flat={2: (-0.81, 0.04, -0.58), 3: (-0.39, 0.82, -0.41), 4: (-0.75, 0.42, -0.51), 5: (-0.23, 0.91, 0.33),
                  6: (-0.73, -0.67, 0.14), 7: (-0.99, 0.11, 0.09), 8: (-0.44, 0.25, -0.86), 9: (-0.45, 0.5, -0.74),
                  10: (-0.52, 0.82, 0.22), 11: (-0.54, 0.28, 0.79), 12: (-0.98, -0.2, -0.03)},
            level=[[0, -1, 0], [0, 0, 1]])),
        (63, dict(ends="brick", until=63, points=[(-86.3, -174.9, 224.6), (-79.9, -219.1, 226.4),
            (-35.1, -273.3, 201.8), (-52.7, -259.7, 104.5), (-60, -198.7, 124.3), (-64, -159.2, 116.1),
            (-98.3, -137.6, 69.7), (-94.8, -88.6, 19.3), (-94.9, -82, -10.9), (-94.6, -93.2, -45.3),
            (-92.2, -95, -83.9), (-85.8, -91.1, -128.2), (-37.1, -58.5, -173.7), (-150.4, -17.7, -147.1),
            (-29, -18, -130)],
            flat={2: (0.82, -0.02, -0.56), 3: (0.88, -0.47, 0.01), 4: (0.19, 0.6, -0.78), 5: (0.26, -0.91, -0.32),
                  6: (-0.5, -0.85, -0.14), 7: (-0.8, 0.4, -0.44), 8: (-0.81, 0.5, -0.32), 9: (-0.61, -0.02, -0.8),
                  10: (-0.95, 0.31, -0.09), 11: (-0.44, 0.9, 0.01), 12: (-0.69, 0.54, -0.48)},
            level=[[0, -1, 0], [0, 0, 1]])),
        (75, dict(ends="device brick", away=True, points=[(-60, -230, 369), (-45.8, -229.8, 356),
            (-90, -280.6, 297.4), (-65.8, -259.2, 261.2), (-54.7, -242, 236.7), (-80, -238.2, 177.5),
            (-81.9, -234.7, 145.8), (-58.9, -203.3, 122.1), (-62.3, -166.5, 113.7), (-102.3, -134.8, 84.4),
            (-99.1, -90.6, 28.3), (-98.3, -83.8, -15.4), (-101.3, -85.9, -30.2), (-103.8, -82.9, -91.8),
            (-73.8, -89.5, -140.9), (-28.7, -63.5, -169.5), (-125, 2.7, -122), (-29, -18, -130)],
            flat={2: (0.28, 0.62, -0.74), 3: (0.33, 0.94, 0.05), 4: (-0.72, 0.68, 0.16), 5: (-0.97, 0.19, -0.15),
                  6: (-1, 0, 0), 7: (-0.29, -0.33, -0.9), 8: (-0.33, 0.27, -0.9), 9: (0.1, -0.88, 0.46),
                  10: (-0.65, 0.68, -0.34), 11: (-0.36, 0.91, 0.2), 12: (-0.45, 0.5, -0.74), 13: (-0.01, 0.93, 0.38),
                  14: (-0.59, 0.8, 0.14), 15: (-0.53, -0.8, -0.29)})),
        (77, dict(ends="device brick", points=[(-60, -230, 239), (-80.5, -252.7, 248.6), (-27.6, -271.9, 174.5),
            (-78.1, -234.1, 158), (-99, -255.5, 74.1), (-89.3, -227, 68.9), (-117.8, -171.5, 60.8),
            (-104.3, -127.1, 51.1), (-95.3, -90, 24.4), (-98.1, -84.1, -13.3), (-95.2, -95.1, -43.2),
            (-93.5, -98, -80.9), (-86, -91, -133.5), (-37.3, -59.5, -174), (-128.3, -7.5, -164), (-29, -18, -130)],
            flat={2: (0.58, 0.65, 0.49), 3: (0.75, 0.65, 0.09), 4: (-0.95, 0.28, -0.16), 5: (-0.78, 0.34, 0.52),
                  6: (-0.77, -0.31, -0.56), 7: (-0.53, -0.84, 0.13), 8: (-0.8, 0.4, -0.44), 9: (-0.58, 0.44, -0.69),
                  10: (-0.01, -0.16, -0.99), 11: (0.2, 0.91, 0.38), 12: (-0.64, 0.61, 0.47),
                  13: (-0.87, 0.2, -0.44)})),
        (111, dict(ends="device", points=[(-60, -230, 239), (-99.7, -254.3, 234), (-27.6, -271.9, 174.5),
            (-78.1, -234.1, 158), (-124.2, -273.5, 88.4), (-99.2, -241.2, 48.4), (-117.8, -171.5, 60.8),
            (-104.3, -127.1, 51.1), (-95.3, -90, 24.4), (-98.1, -84.1, -13.3), (-95.2, -95.1, -43.2),
            (-87.9, -95.6, -82.5), (-84, -98, -138), (-52, -80, -168), (-32, -49, -173), (-52.7, 1.5, -167.7)],
            flat={2: (0.58, 0.65, 0.49), 3: (0.87, 0.44, 0.22), 4: (-0.46, 0.18, 0.87), 5: (-0.84, 0.08, -0.53),
                  6: (-0.48, -0.88, -0.07), 7: (-0.53, -0.84, 0.13), 8: (-0.8, 0.4, -0.44), 9: (-0.86, 0.49, 0.14),
                  10: (-0.49, 0.38, -0.79), 11: (-0.23, 0.79, -0.57)},
            level=[[0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])),
        (112, dict(ends="device", points=[(-60, -230, 239), (-130.5, -222.4, 201), (-101.6, -250.4, 284.9),
            (-122, -215.7, 284.4), (-158.2, -99, 395.8), (-202.8, -32.6, 332.7), (-118.4, 17.7, 416.3),
            (-108.2, -30.9, 432.7), (-242.2, -150.5, 447.3)],
            flat={2: (0.59, 0.67, 0.46), 3: (0.2, 0.96, 0.2), 4: (0.98, 0.03, -0.17), 5: (1, 0, 0),
                  6: (-0.78, 0.26, 0.57)},
            level=[[0, -1, 0], [0, -1, 0]])),
    ]),
    "C": dict(cm=35, device=176, brick=1, by=1, ways=[
        (6, dict(ends="brick", points=[(111.2, -206.9, 319.9), (124.3, -236.6, 295.1), (153.7, -303.4, 212.5),
            (146.8, -279.4, 145.2), (126, -204.6, 101.4), (122.2, -139.3, 54), (97.8, -91.6, -29.6),
            (99.9, -104.6, -59.7), (115.5, -128.8, -85.5), (124.2, -123.2, -117.2), (48.6, -89.4, -158.7),
            (30.9, -80.7, -166), (-62.6, -5.5, -129.3), (-1, -18, -130)],
            flat={2: (0.82, 0.38, -0.42), 3: (0.85, -0.45, 0.27), 4: (0.65, 0.06, 0.76), 5: (-0.15, 0.11, 0.98),
                  6: (-0.95, -0.31, -0.04), 7: (-0.88, -0.47, 0.07), 8: (-0.74, -0.41, -0.54),
                  9: (-0.29, -0.94, 0.19), 10: (-0.08, -0.84, 0.53), 11: (-0.18, -0.67, 0.73)},
            level=[[0, -1, 0], [0, 0, 1]])),
        (63, dict(ends="brick", until=63, points=[(39.2, -157.3, 245), (41.1, -200.2, 237.2), (45.4, -234.6, 200.5),
            (50.2, -259.4, 177.2), (60.4, -225.2, 109.5), (90.5, -212.9, 105.3), (122, -117.7, 46.8),
            (104.8, -103.8, -10), (103.5, -126, -38.5), (115, -135.9, -89.4), (102.4, -108, -115),
            (85.5, -93.9, -142.9), (34.6, -87.6, -162.7), (-61.1, -10.6, -139.9), (-1, -18, -130)],
            flat={2: (0.72, 0.03, 0.69), 3: (0.98, -0.09, -0.17), 4: (-0.3, -0.95, -0.12), 5: (0, -0.71, -0.71),
                  6: (-0.97, -0.23, -0.1), 7: (-0.83, 0.12, 0.54), 8: (-0.76, -0.15, -0.63), 9: (-0.51, -0.8, 0.33),
                  10: (-0.76, -0.59, -0.26), 11: (0.35, -0.94, 0), 12: (0.26, -0.88, 0.39)},
            level=[[0, -1, 0], [0, 0, 1]])),
        (75, dict(ends="device brick", away=True, points=[(60, -230, 369), (72.7, -242.4, 282.6), (56.9, -273, 312.8),
            (63.1, -244.5, 253.1), (68.1, -209.5, 205), (59.4, -217.2, 169.4), (61.1, -221.9, 151.7),
            (68.9, -218, 117), (82.6, -151.9, 66.6), (97.8, -91.6, -29.6), (98.9, -109.8, -61.5),
            (117.6, -129.5, -98.1), (124.2, -123.2, -117.2), (92.7, -96.8, -140), (60.1, -87.1, -153.8),
            (-62.6, -5.5, -129.3), (-1, -18, -130)],
            flat={2: (0.85, -0.05, -0.52), 3: (0.58, -0.81, -0.09), 4: (0.83, -0.55, -0.07), 5: (0.98, 0.04, 0.19),
                  6: (0.9, 0.37, 0.22), 7: (0.9, 0.33, -0.27), 8: (-0.02, 0.97, 0.22), 9: (-0.98, -0.13, -0.12),
                  10: (-0.84, -0.37, -0.39), 11: (-0.8, -0.36, -0.48), 12: (-0.77, -0.04, -0.64),
                  13: (-0.21, -0.61, 0.77), 14: (0.1, -0.57, 0.82)})),
        (77, dict(ends="device brick", points=[(60, -230, 239), (56.3, -264.2, 250.3), (55.9, -281, 207.6),
            (55.7, -263.4, 171.6), (51.6, -207.4, 112.8), (60.2, -204.3, 85.9), (115.8, -172.6, 65.8),
            (122.2, -139.3, 54), (97.8, -91.6, -29.6), (99.9, -104.6, -59.7), (120.3, -130.3, -96),
            (124.2, -123.2, -117.2), (79, -90.5, -140.8), (30.9, -80.7, -166), (-62.6, -5.5, -129.3),
            (-1, -18, -130)],
            flat={2: (0.68, -0.03, -0.73), 3: (0.44, 0.64, -0.62), 4: (0.78, 0.39, 0.49), 5: (-0.15, 0.44, 0.88),
                  6: (-0.47, -0.06, 0.88), 7: (-0.15, 0.11, 0.98), 8: (-1, 0, 0), 9: (-0.98, 0.03, 0.19),
                  10: (-0.82, -0.46, -0.34), 11: (-0.69, -0.62, -0.38), 12: (-0.56, -0.54, 0.63),
                  13: (0.1, -0.57, 0.82)})),
        (111, dict(ends="device", points=[(60, -230, 239), (56.3, -264.2, 250.3), (55.9, -281, 207.6),
            (41.9, -274.1, 175.4), (58, -239.8, 97.6), (108.1, -182.4, 66.3), (115.8, -172.6, 65.8),
            (122.2, -139.3, 54), (98, -98.4, 2.6), (99.9, -104.6, -59.7), (120.3, -130.3, -96),
            (124.2, -123.2, -117.2), (90.4, -89.7, -146.4), (30.9, -80.7, -166), (4.1, -48.9, -172.6),
            (2.2, 3.9, -162)],
            flat={2: (0.68, -0.03, -0.73), 3: (0.9, 0.44, 0.05), 4: (0.26, 0.96, -0.09), 5: (-0.33, -0.72, 0.6),
                  6: (-0.53, -0.62, 0.58), 7: (0.02, -0.59, 0.8), 8: (-1, 0, 0), 9: (-0.94, -0.28, -0.18),
                  10: (-0.82, -0.46, -0.34), 11: (-0.69, -0.62, -0.38), 12: (-0.56, -0.54, 0.63),
                  13: (0.1, -0.57, 0.82)},
            level=[[0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])),
        (112, dict(ends="device", points=[(60, -230, 239), (66.5, -216.1, 217.7), (94.1, -260.4, 273.3),
            (128.8, -226.1, 285.6), (91, -67.6, 433.5), (25.9, -86, 347.4), (75.7, -134.8, 417.4),
            (113, -48.3, 480.2), (188, -61.2, 526.5)],
            flat={2: (0.97, 0.23, -0.03), 3: (0.69, -0.44, -0.58), 4: (0.96, 0.27, 0.06), 5: (1, 0, 0),
                  6: (-0.3, 0.87, -0.4)},
            level=[[0, -1, 0], [0, -1, 0]])),
    ]),
    "1": dict(cm=25, device=195, brick=1, by=1, ways=[
        (63, dict(ends="brick", until=63, fold=True, points=[(0.9, -255.9, 256.2), (-7.2, -271.6, 240.6),
            (-27.2, -239, 186.9), (-46.2, -166, 254.9), (-12, -105.9, 301.6), (-8.8, -71.3, 193.6),
            (-34, -53.7, 178.6), (-52.7, -29.1, 164.2), (-89.4, -5, 118.6), (-57, -18, 130)],
            flat={2: (1, 0, 0), 3: (0.85, -0.23, 0.46), 4: (0.29, -0.86, 0.42), 5: (0.71, 0.31, 0.63)},
            level=[[0, -1, 0], [0, 0, 1]],
            pulled=dict(points=[(0.9, -255.9, 256.2), (-7.2, -271.6, 240.6), (-27.2, -239, 186.9),
                (-46.2, -166, 254.9), (-26.4, -124.3, 299.4), (-12, -105.9, 301.6), (0.3, -92.8, 278.1),
                (4.9, -86.1, 248.3), (3.5, -80.6, 220), (-7.7, -69.2, 193.9), (-24, -60.6, 197.2),
                (-76.7, -44.3, 176.9), (-57, -18, 130)],
                flat={2: (1, 0, 0), 3: (0.85, -0.23, 0.46), 5: (0.29, -0.86, 0.42), 6: (0.96, -0.1, 0.24),
                      7: (0.9, 0.41, 0.13), 9: (0.58, 0.63, 0.51)}))),
        (75, dict(ends="device brick", away=True, fold=True, points=[(0, -286, 370), (4.5, -272.9, 329.1),
            (-5.9, -271.8, 273.8), (-10.9, -217.1, 267.6), (-0.3, -172.5, 247.9), (-6.1, -121.8, 268.7),
            (-83.5, -90, 251.2), (-58.6, -61.8, 173), (-57.4, -21, 154.2), (-86.7, 19.5, 112.8), (-57, -18, 130)],
            flat={2: (0.41, -0.74, 0.53), 3: (0.83, -0.33, 0.45), 4: (0.77, -0.48, 0.41), 5: (0.24, -0.12, 0.96),
                  6: (0.25, 0.87, 0.42)})),
        (77, dict(ends="device brick", fold=True, points=[(0, -286, 240), (-63.5, -250.3, 229.6),
            (-37.5, -251.3, 194.6), (-90.9, -256.4, 218.4), (-114.8, -229, 256.6), (-159.1, -185, 242.1),
            (-112.6, -117, 180.7), (-91.6, -102.2, 158.9), (-61.7, -53.6, 158.9), (-57.5, -30.8, 153.9),
            (-65.7, 8.8, 128.1), (-57, -18, 130)],
            flat={2: (0.03, 0.98, 0.21), 3: (0.49, 0.11, -0.86), 4: (0.03, 0.96, -0.28), 5: (0.41, -0.61, -0.67),
                  6: (-0.14, -0.67, 0.73), 7: (0.58, -0.81, 0.06)})),
    ]),
    "4": dict(cm=25, device=85, brick=1, by=1, ways=[
        (40, dict(ends="device brick", fold=True, points=[(0, -346, 160), (67.1, -351.4, 194.4), (24.4, -310, 220.1),
            (34.7, -264.1, 199.9), (20.2, -231.7, 142.9), (41.9, -195.8, 129), (56, -151, 129.1),
            (93.6, -133.4, 157.2), (111.6, -100.1, 162.5), (60.5, -37, 153.2), (84, -8.5, 112.3), (57, -18, 130)],
            flat={2: (-0.76, -0.64, 0.11), 3: (-0.69, 0.62, 0.37), 4: (-0.66, 0.66, 0.35), 5: (-0.28, 0.91, -0.3),
                  6: (-0.97, -0.23, 0.1), 7: (-0.87, -0.33, 0.36)}, carry=[0, 480])),
        (111, dict(ends="brick", fold=True, points=[(-11.9, -362.8, 202), (17.8, -359.9, 210.4), (24.4, -313.2, 222),
            (21.4, -262.7, 212.1), (17.4, -229.4, 141.1), (37.7, -206, 126.9), (69.5, -148, 117.5),
            (91.4, -137.4, 154.8), (108.5, -100.6, 162.4), (60.3, -39.5, 154), (87.9, -12.5, 112.3), (57, -18, 130)],
            flat={2: (-0.65, 0.69, 0.33), 3: (-0.72, -0.57, 0.4), 4: (-0.15, 0.97, -0.19), 5: (-0.8, 0.52, -0.31),
                  6: (-0.81, 0.45, 0.38), 7: (-0.9, -0.3, 0.31)},
            level=[[0, -1, 0], [0, 0, 1]])),
        (112, dict(ends="brick", fold=True, named=True, points=[(191.1, -27.5, 359.3), (180, -35, 256.7),
            (198.8, -121.7, 153.6), (174, -145.2, 113.4), (87.6, -100.8, 129.8), (79.5, -89.6, 141.1),
            (61, -39.2, 153.1), (82.7, 79.4, 107.6), (57, -18, 130)],
            flat={2: (0.4, 0.39, -0.83), 3: (-0.49, 0.33, -0.81), 4: (0.95, 0.15, 0.27)},
            level=[[0, -1, 0], [0, 0, 1]])),
    ]),
}
for port, step, since in (("A", 110, 15), ("B", 110, 77), ("C", 110, 77), ("1", 110, 77), ("4", 110, 40)):
    # The same way again, with the port letters.
    LEADS[port]["ways"].append((step, dict(LEADS[port]["ways"])[since] | {"named": True}))
    LEADS[port]["ways"].sort(key=lambda way: way[0])
# End of the ways.
