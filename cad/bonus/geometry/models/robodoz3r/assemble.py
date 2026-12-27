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
FOCUS, DETAILS, PARKED, PULL, ARROWS, ZOOM, CABLES = {}, {}, {}, {}, {}, {}, {}  # See bonus.py.
SHA256 = '59e660be8c1bacc43d7dae3153ec19cea93a960012127375f1d08e3dc534f2d8'
SITE = dict(title='ROBODOZ3R', designer='Mark Crosbie', cables={'25 cm': 3, '35 cm': 2}, ports={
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


def cable(*points):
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
Put six AA batteries into the EV3, the rechargeable battery is too deep here. Lay the EV3 on its screen, ports A to D are the front of the robot. Push a black pin into the middle hole at each corner.
Sett seks AA-batterier i EV3, det oppladbare batteriet er for dypt her. Legg EV3 med skjermen ned, portene A til D er fronten på roboten. Skyv en svart pinne inn i det midterste hullet i hvert hjørne.
Вставьте в EV3 шесть батареек AA, аккумулятор здесь слишком глубокий. Положите EV3 экраном вниз, сторона с портами A–D будет передом робота. В каждом углу вставьте чёрный штифт в среднее отверстие.
Setze sechs AA-Batterien in den EV3 ein, der Akku ist hier zu tief. Lege den EV3 auf das Display, die Anschlüsse A bis D sind vorn am Roboter. Stecke in jeder Ecke einen schwarzen Stift in das mittlere Loch.
""")
p(95646,15,0,0,0,'xY')
way(y=-70)
for s in sides:
    for z in (-120,120):
        pin(40*s,-90,z,'yx')

stage(3,3,FRONT_LEFT,"""
Press a 13L beam onto the two pins on each side.
Trykk en 13L-bjelke på de to pinnene på hver side.
Наденьте с каждой стороны балку 13L на два штифта.
Drücke auf jeder Seite einen 13L-Träger auf die zwei Stifte.
""")
way(y=-70)
for s in sides:
    beam(13,40*s,-100,0)

stage(4,4,[1,-.6,-.87],"""
Count the holes from the front. Long blue pins go into holes 2 and 4, short end first. Black pins go into holes 6 and 9.
Tell hullene forfra. Lange blå pinner skal i hull 2 og 4 med den korte enden først. Svarte pinner skal i hull 6 og 9.
Считайте отверстия спереди. Длинные синие штифты вставьте в отверстия 2 и 4 коротким концом. Чёрные штифты вставьте в отверстия 6 и 9.
Zähle die Löcher von vorn. Lange blaue Stifte kommen in Loch 2 und 4, kurzes Ende zuerst. Schwarze Stifte kommen in Loch 6 und 9.
""")
way(y=-70)
for s in sides:
    for z in (-100,-60):
        pin(40*s,-120,z,'Yx',6558)
    for z in (-20,40):
        pin(40*s,-110,z,'yx')

stage(4,4,FRONT_LEFT,"""
Press a 5L beam onto the three front pins on each side. The black pin behind them stays free.
Trykk en 5L-bjelke på de tre fremste pinnene på hver side. Den svarte pinnen bak dem står fri.
Наденьте с каждой стороны балку 5L на три передних штифта. Чёрный штифт за ними остаётся свободным.
Drücke auf jeder Seite einen 5L-Träger auf die drei vorderen Stifte. Der schwarze Stift dahinter bleibt frei.
""")
way(y=-80)
for s in sides:
    beam(5,40*s,-120,-60)

stage(5,5,FRONT_LEFT,"""
Press a 3L beam onto the long blue pins on each side.
Trykk en 3L-bjelke på de lange blå pinnene på hver side.
Наденьте с каждой стороны балку 3L на длинные синие штифты.
Drücke auf jeder Seite einen 3L-Träger auf die langen blauen Stifte.
""")
way(y=-70)
for s in sides:
    beam(3,40*s,-140,-80)

stage(5,5,FRONT_LEFT,"""
Plug a 25 cm cable into port A. Plug a 35 cm cable into port B and another into port C. Lay all three between the beams, loose ends to the back.
Sett en 25 cm kabel i port A. Sett en 35 cm kabel i port B og en til i port C. Legg alle tre mellom bjelkene med de løse endene bakover.
Подключите кабель 25 см к порту A. Подключите по кабелю 35 см к портам B и C. Проложите все три между балками свободными концами назад.
Stecke ein 25-cm-Kabel in Anschluss A. Stecke je ein 35-cm-Kabel in Anschluss B und C. Lege alle drei zwischen die Träger, die losen Enden nach hinten.
""")
CABLES[len(STEPS)] = {'25 cm': 1, '35 cm': 2}
# Ports A to D lie at X=-57, -30, 2 and 28 in the front, 1 to 4 at X=-57, -20, 20 and 57 in the back.
for port,x in ((-57,-20), (-30,0), (2,20)):
    cable((port,-18,-141), (port,-20,-180), (x,-75,-185), (x,-105,-140), (x,-100,-40), (x,-100,80), (x,-125,180), (x,-200,215))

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
    # The cross ends sit in the block, the round ends in the outer holes below the motor.
    way(x=70*s)
    p(32184,4,40*s,-120,40,'xz')
    for z in (20,60):
        pin(30*s,-120,z,out(s),43093)


stage(6,6,FRONT_LEFT,"""
Push two blue axle pins into a red block, cross end first. Press them into the two outer holes below the motor, on the right side.
Skyv to blå akselpinner inn i en rød blokk med kryssenden først. Trykk dem inn i de to ytterste hullene under motoren, på høyre side.
Вставьте в красный блок два синих осевых штифта крестообразным концом. Вставьте их справа в два крайних отверстия под мотором.
Stecke zwei blaue Achsstifte mit dem Kreuzende in einen roten Block. Drücke sie rechts in die beiden äußeren Löcher unter dem Motor.
""",True)
rail_block(1)

stage(7,7,FRONT_RIGHT,"""
Turn the motor to its other side. Fit the second red block in the same way. Push a grey 3L axle into the red hub.
Snu motoren til den andre siden. Fest den andre røde blokken på samme måte. Skyv en grå 3L-aksel inn i det røde navet.
Поверните мотор другой стороной. Так же закрепите второй красный блок. Вставьте в красную ступицу серую ось 3L.
Drehe den Motor auf die andere Seite. Befestige den zweiten roten Block genauso. Stecke eine graue 3L-Achse in die rote Nabe.
""",True)
rail_block(-1)
# With both cranks upright the teeth of the two bevels only mesh when the motor shaft
# stands half a tooth, 15°, further. The hub is part of the motor drawing and stays put.
half_tooth = 15
way(z=-70)
p(4519,71,0,-160,-20,'zx',half_tooth,'z')

stage(7,7,FRONT_RIGHT,"""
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
Hold the tan gear against the far arm of the fork, teeth towards the black gear. Push a grey 5L axle through the fork and the gear until both ends stick out the same.
Hold det lysebrune tannhjulet inntil den bortre armen på gaffelen, med tennene mot det svarte hjulet. Skyv en grå 5L-aksel gjennom gaffelen og tannhjulet til begge endene stikker like langt ut.
Прижмите бежевую шестерню к дальнему плечу вилки зубьями к чёрной шестерне. Проденьте серую ось 5L через вилку и шестерню, чтобы концы выступали одинаково.
Halte das beige Zahnrad an den hinteren Gabelarm, die Zähne zum schwarzen Zahnrad. Schiebe eine graue 5L-Achse durch Gabel und Zahnrad, bis beide Enden gleich weit herausstehen.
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
Set the lift motor on the robot, gears to the front. The two free black pins go into the middle of the red blocks. Plug the cable from port A into the motor.
Sett løftemotoren på roboten med tannhjulene foran. De to ledige svarte pinnene går inn i midten av de røde blokkene. Koble kabelen fra port A til motoren.
Поставьте подъёмный мотор на робота шестернями вперёд. Два свободных чёрных штифта войдут в середину красных блоков. Подключите к мотору кабель от порта A.
Setze den Hubmotor auf den Roboter, die Zahnräder nach vorn. Die zwei freien schwarzen Stifte gehen in die Mitte der roten Blöcke. Stecke das Kabel von Anschluss A in den Motor.
""")
dock(y=-110)
cable((-20,-100,0), (-20,-102,90), (-15,-120,170), (0,-200,215), (0,-268,215), (0,-272,166))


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
Build the first blade arm on the table. Push a blue axle pin into the cross hole at each end of the long beam, cross end first. Push a black pin into the hole beside the front blue pin. Press on the T beam with the two holes of its stem.
Bygg den første skjærarmen på bordet. Skyv en blå akselpinne inn i krysshullet i hver ende av den lange bjelken med kryssenden først. Skyv en svart pinne inn i hullet ved siden av den fremste blå. Trykk på T-bjelken med de to hullene i stammen.
Соберите на столе первый рычаг отвала. В крестообразные отверстия на концах длинной балки вставьте крестообразным концом по синему осевому штифту. В отверстие рядом с передним синим штифтом вставьте чёрный. Наденьте Т-образную балку двумя отверстиями ножки.
Baue den ersten Schildarm auf dem Tisch. Stecke in das Kreuzloch an jedem Ende des langen Trägers einen blauen Achsstift, Kreuzende zuerst. Stecke einen schwarzen Stift in das Loch neben dem vorderen blauen. Drücke den T-Träger mit den zwei Löchern seines Stiels auf.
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
Build the second blade arm as a mirror image of the first. The T beam goes on with the two holes of its stem.
Bygg den andre skjærarmen som et speilbilde av den første. T-bjelken skal på med de to hullene i stammen.
Соберите второй рычаг отвала зеркально первому. Т-образную балку наденьте двумя отверстиями ножки.
Baue den zweiten Schildarm als Spiegelbild des ersten. Der T-Träger kommt mit den zwei Löchern seines Stiels auf die Stifte.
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
    p(32526,0,60*s,-200,0,'zx')
    for y,z in [(-120,0),(-120,20),(-120,40),(-200,0)]:
        pin(70*s,y,z)
    beam(7,80*s,-180,0,'zx')
    beam(3,80*s,-120,40,'yx')
    apart((range(2,6),(50*s,0,0)), ([6],(110*s,0,0)), ([7],(130*s,0,0)))


stage(18,18,FRONT_LEFT,"""
Build a post on the table. Push black pins into an L beam: one into the top hole of the long leg, three into the short leg. Press on the 7L beam: holes 3 and 7 from the top. Press on the 3L beam beside it.
Bygg en stolpe på bordet. Skyv svarte pinner inn i en vinkelbjelke: én i det øverste hullet i det lange beinet, tre i det korte beinet. Trykk på 7L-bjelken: hull 3 og 7 ovenfra. Trykk på 3L-bjelken ved siden av.
Соберите на столе стойку. Вставьте в угловую балку чёрные штифты: один в верхнее отверстие длинного плеча, три в короткое плечо. Наденьте балку 7L отверстиями 3 и 7, считая сверху. Рядом наденьте балку 3L.
Baue einen Pfosten auf dem Tisch. Stecke schwarze Stifte in einen Winkelträger: einen in das oberste Loch des langen Schenkels, drei in den kurzen Schenkel. Drücke den 7L-Träger auf: Loch 3 und 7 von oben. Drücke daneben den 3L-Träger auf.
""",BOX)
post(1)
behind(FRONT_RIGHT, 6, 90, -1)

stage(18,18,FRONT_LEFT,"""
Turn the robot around. Press the post onto the grey pins of the lift motor on the speaker side.
Snu roboten. Trykk stolpen på de grå pinnene på løftemotoren på høyttalersiden.
Поверните робота. Наденьте стойку на серые штифты подъёмного мотора со стороны динамика.
Drehe den Roboter um. Drücke den Pfosten auf der Lautsprecherseite auf die grauen Stifte des Hubmotors.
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

stage(19,19,UPSIDE_DOWN,"""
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

stage(20,20,UPSIDE_DOWN,"""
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

stage(23,24,REAR_LEFT,"""
Turn the back of the robot to you. Push the black pin at the front of the frame into the top hole of the post on the speaker side. Plug a 25 cm cable into the infrared sensor and into port 4.
Snu baksiden av roboten mot deg. Skyv den svarte pinnen foran på rammen inn i det øverste hullet i stolpen på høyttalersiden. Koble en 25 cm kabel fra IR-sensoren til port 4.
Поверните робота задней стороной к себе. Вставьте чёрный штифт спереди рамы в верхнее отверстие стойки со стороны динамика. Соедините ИК-датчик кабелем 25 см с портом 4.
Drehe die Rückseite des Roboters zu dir. Drücke den schwarzen Stift vorn am Rahmen in das oberste Loch des Pfostens auf der Lautsprecherseite. Verbinde den Infrarotsensor mit einem 25-cm-Kabel mit Anschluss 4.
""")
dock(x=-90)
CABLES[len(STEPS)] = {'25 cm': 1}
cable((-90,-343,172), (-90,-335,215), (-40,-230,235), (40,-110,225), (57,-30,185), (57,-18,143))

stage(25,25,FRONT_RIGHT,"""
Build the second post as a mirror image of the first. The 7L beam goes on with holes 3 and 7 from the top.
Bygg den andre stolpen som et speilbilde av den første. 7L-bjelken skal på med hull 3 og 7 ovenfra.
Соберите вторую стойку зеркально первой. Балку 7L наденьте отверстиями 3 и 7, считая сверху.
Baue den zweiten Pfosten als Spiegelbild des ersten. Der 7L-Träger kommt mit Loch 3 und 7 von oben auf die Stifte.
""",BOX)
post(-1)
behind(FRONT_LEFT, 6, -90, -1)

stage(25,25,FRONT_RIGHT,"""
Turn the robot around. Press the post onto the grey pins of the lift motor and onto the black pin of the sensor frame.
Snu roboten. Trykk stolpen på de grå pinnene på løftemotoren og på den svarte pinnen på sensorrammen.
Поверните робота. Наденьте стойку на серые штифты подъёмного мотора и на чёрный штифт рамы датчика.
Drehe den Roboter um. Drücke den Pfosten auf die grauen Stifte des Hubmotors und auf den schwarzen Stift des Sensorrahmens.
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

stage(28,28,FRONT_RIGHT,"""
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
Set the hood between the two posts from above. Push a dark tan 3L axle with stop through each post and the white panel into the hood.
Sett panseret ned mellom de to stolpene ovenfra. Skyv en mørk beige 3L-aksel med stopp gjennom hver stolpe og det hvite panelet og inn i panseret.
Опустите капот сверху между двумя стойками. С каждой стороны проденьте тёмно-бежевую ось 3L с упором через стойку и белую панель в капот.
Setze die Haube von oben zwischen die beiden Pfosten. Schiebe auf jeder Seite eine dunkelbeige 3L-Achse mit Anschlag durch den Pfosten und die weiße Verkleidung in die Haube.
""")
dock()
for s in sides:
    way(x=80*s)
    p(6587,28,60*s,-220,0,out(s))
cable((0,-330,-90), (0,-234,-90))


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
Build the left support roller on the table. Hold a double-bent beam with its long leg down. Count from the bottom and push everything in from the back side. Blue axle pin into hole 1, cross end first. Black pin into hole 2. Dark grey 4L axle with stop through hole 3.
Bygg venstre støtterulle på bordet. Hold en dobbeltbøyd bjelke med det lange beinet ned. Tell nedenfra, og skyv alt inn fra baksiden. Blå akselpinne i hull 1 med kryssenden først. Svart pinne i hull 2. Mørkegrå 4L-aksel med stopp gjennom hull 3.
Соберите левый опорный ролик на столе. Держите балку с двойным изгибом длинным плечом вниз. Считайте снизу и вставляйте всё с обратной стороны. Синий осевой штифт в отверстие 1 крестообразным концом. Чёрный штифт в отверстие 2. Тёмно-серую ось 4L с упором в отверстие 3.
Baue die linke Stützrolle auf dem Tisch. Halte einen doppelt gebogenen Träger mit dem langen Schenkel nach unten. Zähle von unten und stecke alles von der Rückseite ein. Blauer Achsstift in Loch 1, Kreuzende zuerst. Schwarzer Stift in Loch 2. Dunkelgraue 4L-Achse mit Anschlag durch Loch 3.
""",True)
support(1)

stage(31,31,[.5,-.6,1],"""
Slide a large gear, a red bush and a second large gear onto the axle.
Skyv et stort tannhjul, en rød bøssing og et stort tannhjul til på akselen.
Наденьте на ось большую шестерню, красную втулку и вторую большую шестерню.
Schiebe ein großes Zahnrad, eine rote Buchse und ein zweites großes Zahnrad auf die Achse.
""",True)
roller(1)

stage(32,32,REAR_LEFT,"""
Turn the robot around. Press the roller into the EV3 on the speaker side: rear group of holes, black pin into the top hole, blue pin into the hole below it.
Snu roboten. Trykk rullen inn i EV3 på høyttalersiden: bakerste hullgruppe, svart pinne i øverste hull og blå pinne i hullet under.
Поверните робота. Вставьте ролик в EV3 со стороны динамика: задняя группа отверстий, чёрный штифт в верхнее отверстие, синий в отверстие под ним.
Drehe den Roboter um. Drücke die Rolle auf der Lautsprecherseite in den EV3: hintere Lochgruppe, schwarzer Stift in das oberste Loch, blauer Stift in das Loch darunter.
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
Push the rear blue pin of the bracket into the middle hole of the red beam. The L beams point up.
Skyv den bakre blå pinnen på festet inn i det midterste hullet i den røde bjelken. Vinkelbjelkene peker opp.
Вставьте задний синий штифт скобы в среднее отверстие красной балки. Угловые балки смотрят вверх.
Drücke den hinteren blauen Stift der Halterung in das mittlere Loch des roten Trägers. Die Winkelträger zeigen nach oben.
""",True)
dock(z=-90)

stage(35,35,[-.35,-.75,1],"""
Slide the crossbar in from behind, over the lift motor. Push its two black pins on the speaker side into the first two holes of the roller support. The end hole stays free.
Skyv tverrbjelken inn bakfra over løftemotoren. Skyv de to svarte pinnene på høyttalersiden inn i de to første hullene i rullestøtten. Det ytterste hullet skal stå fritt.
Вдвиньте поперечину сзади над подъёмным мотором. Вставьте два её чёрных штифта со стороны динамика в первые два отверстия опоры ролика. Крайнее отверстие остаётся свободным.
Schiebe den Querträger von hinten über den Hubmotor. Drücke seine zwei schwarzen Stifte auf der Lautsprecherseite in die ersten zwei Löcher der Rollenstütze. Das Endloch bleibt frei.
""")
dock(x=-60)
near(100)

# The leads as seen from above: C on the speaker side, 1 in the middle, B on the USB side.
stage(35,35,[.45,-.8,1],"""
Lay the loose ends of cables B and C over the red beam to the back. C lies on the speaker side, B on the USB side. Plug a 25 cm cable into port 1 and lead it up behind the red beam.
Legg de løse endene av kabel B og C over den røde bjelken og bakover. C ligger på høyttalersiden, B på USB-siden. Sett en 25 cm kabel i port 1, og før den opp bak den røde bjelken.
Перекиньте свободные концы кабелей B и C через красную балку назад. C лежит со стороны динамика, B со стороны USB. Подключите кабель 25 см к порту 1 и выведите его вверх позади красной балки.
Lege die losen Enden der Kabel B und C über den roten Träger nach hinten. C liegt auf der Lautsprecherseite, B auf der USB-Seite. Stecke ein 25-cm-Kabel in Anschluss 1 und führe es hinter dem roten Träger nach oben.
""")
CABLES[len(STEPS)] = {'25 cm': 1}
for s in sides:
    cable((50*s,-130,108), (50*s,-200,118), (50*s,-240,138), (50*s,-245,175), (50*s,-190,215))
cable((-57,-18,143), (-57,-30,185), (-35,-90,210), (-10,-180,200), (-5,-260,190))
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
Press a large motor onto the two blue pins on the right side. The red hub is at the bottom and points away from you.
Trykk en stor motor på de to blå pinnene på høyre side. Det røde navet er nederst og peker bort fra deg.
Наденьте большой мотор на два синих штифта справа. Красная ступица находится внизу, дальше от вас.
Drücke einen großen Motor auf die zwei blauen Stifte rechts. Die rote Nabe ist unten auf der von dir abgewandten Seite.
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

stage(40,40,UPSIDE_DOWN,"""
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
From outside, push a red pin through the short leg of each L beam. The hollow end stays outside. Push a grey 3L axle into the hollow end on the left side only.
Skyv en rød pinne gjennom det korte beinet på hver vinkelbjelke fra utsiden. Den hule enden blir på utsiden. Skyv en grå 3L-aksel inn i den hule enden bare på venstre side.
Снаружи проденьте через короткое плечо каждой угловой балки красный штифт. Полый конец остаётся снаружи. Серую ось 3L вставьте в полый конец только слева.
Schiebe von außen einen roten Stift durch den kurzen Schenkel jedes Winkelträgers. Das hohle Ende bleibt außen. Stecke eine graue 3L-Achse nur links in das hohle Ende.
""",True)
for s in sides:
    way(x=70*s)
    pin(60*s,-180,160,into(s),32054)
way()
p(4519,71,-100,-180,160)
slip(-160, -130)

stage(42,42,[.25,-1,.3,0,0,-1],"""
Set the drive unit behind the robot. Plug the cable from port C into the motor on the speaker side. Plug the cable from port B into the motor on the USB side. Plug the cable from port 1 into the touch sensor.
Sett drivenheten bak roboten. Koble kabelen fra port C til motoren på høyttalersiden. Koble kabelen fra port B til motoren på USB-siden. Koble kabelen fra port 1 til trykksensoren.
Поставьте блок привода позади робота. Подключите кабель от порта C к мотору со стороны динамика. Подключите кабель от порта B к мотору со стороны USB. Подключите кабель от порта 1 к датчику касания.
Stelle die Antriebseinheit hinter den Roboter. Stecke das Kabel von Anschluss C in den Motor auf der Lautsprecherseite. Stecke das Kabel von Anschluss B in den Motor auf der USB-Seite. Stecke das Kabel von Anschluss 1 in den Berührungssensor.
""")
dock(z=150)
for s in sides:
    cable((50*s,-130,108), (50*s,-200,118), (50*s,-240,138), (55*s,-300,240), (60*s,-320,330), (60*s,-290,385), (60*s,-243,388))
cable((-57,-18,143), (-55,-20,185), (-42,-80,240), (-22,-190,285), (-5,-275,325), (0,-292,350), (0,-286,378))
near(40)

stage(42,42,REAR_LEFT,"""
Slide the drive unit straight against the back of the robot. Lift the robot a little until the free end hole of the roller support meets the red pin. Hold both together.
Skyv drivenheten rett inn mot baksiden av roboten. Løft roboten litt til det ledige ytterste hullet i rullestøtten står rett ved den røde pinnen. Hold delene sammen.
Придвиньте блок привода прямо к задней стороне робота. Немного приподнимите робота, чтобы свободное крайнее отверстие опоры ролика совпало с красным штифтом. Держите обе части вместе.
Schiebe die Antriebseinheit gerade an die Rückseite des Roboters. Hebe den Roboter etwas an, bis das freie Endloch der Rollenstütze vor dem roten Stift steht. Halte beide Teile zusammen.
""")
dock(z=110)
# The red pins stop behind the end holes of the roller supports. No joint closes in this direction.
for s in sides:
    cable((90*s,-180,256), (90*s,-180,174))

stage(42,42,[1,-.7,.8],"""
From outside, push a grey 3L axle through the free end hole of the roller support into the red pin. Now the drive unit holds on this side.
Skyv en grå 3L-aksel fra utsiden gjennom det ledige ytterste hullet i rullestøtten og inn i den røde pinnen. Nå sitter drivenheten fast på denne siden.
Снаружи проденьте серую ось 3L через свободное крайнее отверстие опоры ролика в красный штифт. Теперь блок привода держится с этой стороны.
Schiebe von außen eine graue 3L-Achse durch das freie Endloch der Rollenstütze in den roten Stift. Jetzt hält die Antriebseinheit auf dieser Seite.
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
Turn the robot around. Push black pins into holes 2 and 4 of a 9L beam. Press the beam onto the red pin and the three blue pins on the speaker side.
Snu roboten. Skyv svarte pinner inn i hull 2 og 4 i en 9L-bjelke. Trykk bjelken på den røde pinnen og de tre blå pinnene på høyttalersiden.
Поверните робота. Вставьте чёрные штифты в отверстия 2 и 4 балки 9L. Наденьте балку на красный штифт и три синих со стороны динамика.
Drehe den Roboter um. Stecke schwarze Stifte in Loch 2 und 4 eines 9L-Trägers. Drücke den Träger auf der Lautsprecherseite auf den roten Stift und die drei blauen Stifte.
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
Push the short end of a long blue pin into the round hole of a second 2L beam. Slide the beam onto the axle, long end of the pin outwards. Slide a third 2L beam onto the axle and the pin.
Skyv den korte enden av en lang blå pinne inn i det runde hullet i en ny 2L-bjelke. Skyv bjelken på akselen med den lange enden av pinnen utover. Skyv en tredje 2L-bjelke på akselen og pinnen.
Вставьте короткий конец длинного синего штифта в круглое отверстие второй балки 2L. Наденьте балку на ось длинным концом штифта наружу. Наденьте третью балку 2L на ось и штифт.
Stecke das kurze Ende eines langen blauen Stifts in das runde Loch eines zweiten 2L-Trägers. Schiebe den Träger auf die Achse, das lange Ende des Stifts nach außen. Schiebe einen dritten 2L-Träger auf die Achse und den Stift.
""",MORE)
bridge_end(1)

stage(45,45,FRONT_LEFT,"""
Push the axle of the bridge into hole 6 of the 15L beam and its black pin into hole 7.
Skyv akselen på broen inn i hull 6 i 15L-bjelken og den svarte pinnen inn i hull 7.
Вставьте ось мостика в отверстие 6 балки 15L, а чёрный штифт в отверстие 7.
Stecke die Achse der Brücke in Loch 6 des 15L-Trägers und den schwarzen Stift in Loch 7.
""",True)
dock(x=80)

stage(45,45,FRONT_LEFT,"""
From the inner side, push the dark grey axle with stop through hole 3 until the stop touches the beam. Slide on a black rim and a yellow half bush.
Fra innsiden skyver du den mørkegrå akselen med stopp gjennom hull 3 til stoppen møter bjelken. Skyv på en svart felg og en gul halvbøssing.
С внутренней стороны проденьте тёмно-серую ось с упором через отверстие 3, пока упор не коснётся балки. Наденьте чёрный обод и жёлтую полувтулку.
Schiebe von der Innenseite die dunkelgraue Achse mit Anschlag durch Loch 3, bis der Anschlag den Träger berührt. Schiebe eine schwarze Felge und eine gelbe Halbbuchse auf.
""",True)
front_wheel(1)

stage(46,46,FRONT_LEFT,"""
Build the outer rail. From outside, push the dark grey 8L axle with stop through the second hole from the rear of a 13L beam. Slide on a yellow half bush and a black rim.
Bygg den ytre skinnen. Skyv den mørkegrå 8L-akselen med stopp fra utsiden gjennom det nest bakerste hullet i en 13L-bjelke. Skyv på en gul halvbøssing og en svart felg.
Соберите наружную балку. Снаружи проденьте тёмно-серую ось 8L с упором через второе сзади отверстие балки 13L. Наденьте жёлтую полувтулку и чёрный обод.
Baue die äußere Schiene. Schiebe die dunkelgraue 8L-Achse mit Anschlag von außen durch das zweite Loch von hinten eines 13L-Trägers. Schiebe eine gelbe Halbbuchse und eine schwarze Felge auf.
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
Stretch a rubber belt around both rims and over the two large gears. The wide ribs are outside, the small teeth inside. Turn it once around by hand.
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
Build the right support roller on the table as a mirror image of the left one. Blue axle pin in hole 1 from the bottom, black pin in hole 2, dark grey 4L axle with stop in hole 3.
Bygg høyre støtterulle på bordet som et speilbilde av den venstre. Blå akselpinne i hull 1 nedenfra, svart pinne i hull 2 og mørkegrå 4L-aksel med stopp i hull 3.
Соберите на столе правый опорный ролик зеркально левому. Считая снизу: синий осевой штифт в отверстие 1, чёрный штифт в отверстие 2, тёмно-серая ось 4L с упором в отверстие 3.
Baue die rechte Stützrolle auf dem Tisch als Spiegelbild der linken. Von unten: blauer Achsstift in Loch 1, schwarzer Stift in Loch 2, dunkelgraue 4L-Achse mit Anschlag in Loch 3.
""",True)
support(-1)

stage(50,50,[-.5,-.6,-1],"""
Slide on a large gear, a red bush and the last large gear.
Skyv på et stort tannhjul, en rød bøssing og det siste store tannhjulet.
Наденьте большую шестерню, красную втулку и последнюю большую шестерню.
Schiebe ein großes Zahnrad, eine rote Buchse und das letzte große Zahnrad auf.
""",True)
roller(-1)

stage(51,51,FRONT_RIGHT,"""
Turn the robot around. Press the roller onto the USB side. At the top, the two black pins of the crossbar and the 3L axle go into the support. At the bottom, its own two pins go into the rear holes of the EV3.
Snu roboten. Trykk rullen på USB-siden. Øverst går de to svarte pinnene på tverrbjelken og 3L-akselen inn i støtten. Nederst går de to pinnene på støtten inn i de bakre hullene i EV3.
Поверните робота. Прижмите ролик со стороны USB. Вверху два чёрных штифта поперечины и ось 3L входят в опору. Внизу два её собственных штифта входят в задние отверстия EV3.
Drehe den Roboter um. Drücke die Rolle auf die USB-Seite. Oben gehen die zwei schwarzen Stifte des Querträgers und die 3L-Achse in die Stütze. Unten gehen ihre eigenen zwei Stifte in die hinteren Löcher des EV3.
""")
dock(x=-90)

stage(52,52,FRONT_RIGHT,"""
Push black pins into holes 2 and 4 of a 9L beam. Press the beam onto the red pin and the three blue pins on the USB side.
Skyv svarte pinner inn i hull 2 og 4 i en 9L-bjelke. Trykk bjelken på den røde pinnen og de tre blå pinnene på USB-siden.
Вставьте чёрные штифты в отверстия 2 и 4 балки 9L. Наденьте балку на красный штифт и три синих со стороны USB.
Stecke schwarze Stifte in Loch 2 und 4 eines 9L-Trägers. Drücke den Träger auf der USB-Seite auf den roten Stift und die drei blauen Stifte.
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
Push the short end of a long blue pin into a 2L beam. Slide this beam and then the last 2L beam onto the axle.
Skyv den korte enden av en lang blå pinne inn i en 2L-bjelke. Skyv denne bjelken og så den siste 2L-bjelken på akselen.
Вставьте короткий конец длинного синего штифта в балку 2L. Наденьте на ось эту балку, а затем последнюю балку 2L.
Stecke das kurze Ende eines langen blauen Stifts in einen 2L-Träger. Schiebe diesen Träger und dann den letzten 2L-Träger auf die Achse.
""",MORE)
bridge_end(-1)

stage(54,54,FRONT_RIGHT,"""
Push the axle of the bridge into hole 6 of the 15L beam and its black pin into hole 7, counted from the front.
Skyv akselen på broen inn i hull 6 i 15L-bjelken og den svarte pinnen inn i hull 7, talt forfra.
Вставьте ось мостика в отверстие 6 балки 15L, а чёрный штифт в отверстие 7, считая спереди.
Stecke die Achse der Brücke in Loch 6 des 15L-Trägers und den schwarzen Stift in Loch 7, von vorn gezählt.
""",True)
dock(x=-80)

stage(54,54,FRONT_RIGHT,"""
From the inner side, push the dark grey axle with stop through hole 3 until the stop touches the beam. Slide on a black rim and a yellow half bush.
Fra innsiden skyver du den mørkegrå akselen med stopp gjennom hull 3 til stoppen møter bjelken. Skyv på en svart felg og en gul halvbøssing.
С внутренней стороны проденьте тёмно-серую ось с упором через отверстие 3, пока упор не коснётся балки. Наденьте чёрный обод и жёлтую полувтулку.
Schiebe von der Innenseite die dunkelgraue Achse mit Anschlag durch Loch 3, bis der Anschlag den Träger berührt. Schiebe eine schwarze Felge und eine gelbe Halbbuchse auf.
""",True)
front_wheel(-1)

stage(55,55,FRONT_RIGHT,"""
Build the second outer rail as a mirror image of the first.
Bygg den andre ytre skinnen som et speilbilde av den første.
Соберите вторую наружную балку зеркально первой.
Baue die zweite äußere Schiene als Spiegelbild der ersten.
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
Stretch the second belt around both rims and over the two large gears. Turn it once around by hand. Both belts must lie flat on the table.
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

stage(61,61,REAR_LEFT,"""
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
Turn the robot around: your ROBODOZ3R is ready, with the remote control beside it. Compare the cables with the small pictures. The first shows B to the right motor and C to the left motor. The second shows A to the blade motor, 1 to the touch sensor and 4 to the infrared sensor. No cable may touch the blade links or the tracks. Original building instructions by Mark Crosbie and Philippe “Philo” Hurbain.
Snu roboten: ROBODOZ3R er ferdig, med fjernkontrollen ved siden av. Sammenlign kablene med de små bildene. Det første viser B til høyre motor og C til venstre motor. Det andre viser A til skjærmotoren, 1 til trykksensoren og 4 til IR-sensoren. Ingen kabel må ta borti skjærstengene eller beltene. Original byggeveiledning av Mark Crosbie og Philippe «Philo» Hurbain.
Поверните робота: ROBODOZ3R готов, пульт лежит рядом. Сравните кабели с маленькими рисунками. На первом B идёт к правому мотору, C к левому. На втором A идёт к мотору отвала, 1 к датчику касания, 4 к ИК-датчику. Кабели не должны касаться тяг отвала и гусениц. Оригинальная инструкция: Mark Crosbie и Philippe «Philo» Hurbain.
Drehe den Roboter um: Dein ROBODOZ3R ist fertig, die Fernbedienung liegt daneben. Vergleiche die Kabel mit den kleinen Bildern. Das erste zeigt B zum rechten und C zum linken Motor. Das zweite zeigt A zum Schildmotor, 1 zum Berührungssensor und 4 zum Infrarotsensor. Kein Kabel darf die Schildstangen oder die Ketten berühren. Originalbauanleitung von Mark Crosbie und Philippe „Philo“ Hurbain.
""")
p(72156,15,-320,-5,-100,'zy')
pulled().append((range(1,count()+1), WAY))  # The finished robot in full colour.

# Page 63. Only the brick, motors and sensors: first cables B and C, then A, 1 and 4
# without the large motors, which hide the rear ports.
placed = [row.split()[-1] for step in STEPS for row in step[3]]
short = [i for i,name in enumerate(placed) if name in ('95646.dat','99455.dat','95654.dat','95648.dat')]
long = sorted(short+[i for i,name in enumerate(placed) if name == '95658.dat'])
DETAILS[len(STEPS)] = [([1,-.8,-.35], long, count(), count()), ([.8,-.8,.6], short, count(), count())]
ARROWS[f'{len(STEPS)}a'] = [
    [(-30,-18,-141), (-30,-20,-180), (-15,-75,-185), (0,-105,-140), (-10,-100,60), (-50,-150,108), (-50,-240,140), (-60,-300,190), (-60,-290,236), (-60,-243,238)],
    [(2,-18,-141), (2,-20,-180), (15,-75,-185), (20,-105,-140), (25,-100,60), (50,-150,108), (50,-240,140), (60,-300,190), (60,-290,236), (60,-243,238)]]
ARROWS[f'{len(STEPS)}b'] = [
    [(-57,-18,-141), (-57,-20,-180), (-35,-75,-185), (-20,-105,-140), (-15,-102,90), (-15,-105,165), (-5,-125,205), (0,-160,210), (0,-162,166)],
    [(-57,-18,143), (-57,-30,185), (-35,-90,210), (-10,-200,200), (0,-270,190), (0,-290,200), (0,-286,228)],
    [(57,-18,143), (57,-30,185), (60,-110,215), (50,-230,215), (20,-335,215), (0,-343,172)]]
