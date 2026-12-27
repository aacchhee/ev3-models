"""Ball Ramp Carrier, our own two-lane ball ramp on wheels. Static model, not built yet."""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from assembly import basis
import chassis
from chassis import BEHIND, FRONT, LEFT, both
from ownguide import Steps, apart, build

steps = Steps()
add = steps.add
STAY = 0, 0, 0


def way(x, v, w):
    """A direction on the ramp grid: x to the left, v down, w to the front."""
    return x, 12/13*v + 5/13*w, 12/13*w - 5/13*v


def at(x, v, w):
    """A point on the ramp grid, in LDU."""
    _, y, z = way(0, v, w - 15)
    return x*20, 20*(y - 11), 20*(z - 2)


def tray(pid, colour, x, v, w, axis="xyz"):
    """Ramp grid: 12 forward and 5 down for 13 along. Hole w = 15 is the front support, w = 2 the rear one."""
    m, (_, c, s) = basis(axis), way(0, 1, 0)
    turned = (*m[:3], *(c*a - s*b for a, b in zip(m[3:6], m[6:])), *(c*b + s*a for a, b in zip(m[3:6], m[6:])))
    return pid, colour, *at(x, v, w), turned


UP = way(0, -1, 0)                                  # the ramp lies flat while it is built on the table
TABLE = dict(up=UP)

chassis.brick(steps, -6)
add(LEFT,
    "The upper row on each side of the EV3 has three holes in front and three at the back. Push black pins into the middle front hole and into the first and third back hole, counted from the front."
    "|Den øverste raden på hver side av EV3-klossen har tre hull foran og tre bak. Skyv svarte pinner inn i det midterste hullet foran og i det første og tredje hullet bak, talt forfra."
    "|В верхнем ряду на каждой стороне блока EV3 три отверстия спереди и три сзади. Вставьте чёрные штифты в среднее переднее отверстие и в первое и третье задние, считая спереди."
    "|Die obere Reihe hat auf jeder Seite des EV3 vorn drei Löcher und hinten drei. Stecke schwarze Stifte in das mittlere Loch vorn und in das erste und dritte Loch hinten, von vorn gezählt.",
    *apart((60, 0, 0), [q for z in (-3, -8, -10) for q in both(2780, 0, 4.5, -7, z)]))
rails = add(LEFT,
    "Press a white 15L beam onto the three pins on each side. Count its holes from the front. The pins go into holes 4, 9 and 11."
    "|Trykk en hvit 15L-bjelke på de tre pinnene på hver side. Tell hullene forfra. Pinnene går i hull 4, 9 og 11."
    "|С каждой стороны наденьте на три штифта белую балку 15L. Считайте отверстия спереди. Штифты входят в отверстия 4, 9 и 11."
    "|Drücke auf jeder Seite einen weißen 15L-Balken auf die drei Stifte. Zähle die Löcher von vorn. Die Stifte gehören in Loch 4, 9 und 11.",
    *apart((90, 0, 0), both(32278, 15, 5, -7, -7, "yxZ")))
add(LEFT,
    "Push black pins from outside into holes 3, 5, 7 and 15 of both white beams. Count from the front."
    "|Skyv svarte pinner utenfra inn i hull 3, 5, 7 og 15 i begge de hvite bjelkene. Tell forfra."
    "|Снаружи вставьте чёрные штифты в отверстия 3, 5, 7 и 15 обеих белых балок. Считайте спереди."
    "|Stecke von außen schwarze Stifte in Loch 3, 5, 7 und 15 beider weißer Balken. Zähle von vorn.",
    *apart((60, 0, 0), [q for z in (-2, -4, -6, -14) for q in both(2780, 0, 5.5, -7, z)]))
posts = add(LEFT,
    "Press the middle hole of a grey 9L beam onto the front pin on each side. The beam stands upright. Press a grey L beam onto the next two pins. Its corner goes onto the front one, the long arm points down."
    "|Trykk det midterste hullet i en grå 9L-bjelke på den fremste pinnen på hver side. Bjelken står loddrett. Trykk en grå L-bjelke på de to neste pinnene. Hjørnet skal på den fremste av dem, den lange armen peker ned."
    "|С каждой стороны наденьте среднее отверстие серой балки 9L на передний штифт. Балка стоит вертикально. На следующие два штифта наденьте серую угловую балку. Угол идёт на передний из них, длинное плечо смотрит вниз."
    "|Drücke auf jeder Seite das mittlere Loch eines grauen 9L-Balkens auf den vordersten Stift. Der Balken steht senkrecht. Drücke einen grauen Winkelbalken auf die nächsten zwei Stifte. Die Ecke kommt auf den vorderen, der lange Arm zeigt nach unten.",
    *apart((90, 0, 0), both(40490, 71, 6, -7, -2, "ZXy") + both(32526, 71, 6, -3, -4, "ZxY")))
add(LEFT,
    "Push a black pin from outside into the lowest hole of all four grey beams."
    "|Skyv en svart pinne utenfra inn i det nederste hullet i alle fire grå bjelkene."
    "|Снаружи вставьте чёрный штифт в самое нижнее отверстие каждой из четырёх серых балок."
    "|Stecke von außen einen schwarzen Stift in das unterste Loch aller vier grauen Balken.",
    *apart((60, 0, 0), [q for z in (-2, -4) for q in both(2780, 0, 6.5, -3, z)]))
drives = chassis.motors(steps)
chassis.rear_bar(steps)
chassis.wheels(steps)
struts = add(BEHIND,
    "Press a grey 11L beam onto the last pin of each white beam. Use the second hole from the bottom. The beam stands upright."
    "|Trykk en grå 11L-bjelke på den bakerste pinnen på hver hvite bjelke. Bruk det andre hullet nedenfra. Bjelken står loddrett."
    "|На последний штифт каждой белой балки наденьте серую балку 11L. Используйте второе отверстие снизу. Балка стоит вертикально."
    "|Drücke auf den hintersten Stift jedes weißen Balkens einen grauen 11L-Balken. Nimm das zweite Loch von unten. Der Balken steht senkrecht.",
    *apart((90, 0, 0), both(32525, 71, 6, -11, -14, "ZXy")))
chassis.cables(steps, drives, [(140, -61, -249), (146, -75, -272), (155, -118, -262), (155, -145, -180), (155, -160, -60), (138, -180, 10), (70, -198, 36), (0, -178, 44), (0, -130, 36)],
    "Lay the cables over the motors, away from the wheels."
    "|Legg kablene over motorene, unna hjulene."
    "|Проложите кабели над моторами, подальше от колёс."
    "|Lege die Kabel über die Motoren, weg von den Rädern.")

bars = (1, 7, 12, 20, 22)
floor = add((.45, -.75, 1),
    "Now build the ramp on the table. Lay five white 15L beams across, holes up. The front of the ramp is nearest to you. Counted from the front, leave gaps of 1, 7, 4 and 5 holes."
    "|Nå bygger du rampen på bordet. Legg fem hvite 15L-bjelker på tvers med hullene opp. Fronten av rampen er nærmest deg. Talt forfra er det 1, 7, 4 og 5 hull mellom dem."
    "|Теперь соберите рампу на столе. Положите поперёк пять белых балок 15L отверстиями вверх. Перёд рампы ближе к вам. Считая спереди, оставьте промежутки в 1, 7, 4 и 5 отверстий."
    "|Jetzt baust du die Rampe auf dem Tisch. Lege fünf weiße 15L-Balken quer hin, Löcher nach oben. Die Vorderseite der Rampe ist bei dir. Lass von vorn gezählt 1, 7, 4 und 5 Löcher Abstand.",
    (STAY, [tray(32278, 15, 0, 1, w, "zyX") for w in bars]), show=[], **TABLE)
floor += add((.45, -.75, 1),
    "Push black pins from above into holes 3, 6, 10 and 13 of every beam."
    "|Skyv svarte pinner ovenfra inn i hull 3, 6, 10 og 13 i hver bjelke."
    "|Сверху вставьте чёрные штифты в отверстия 3, 6, 10 и 13 каждой балки."
    "|Stecke von oben schwarze Stifte in Loch 3, 6, 10 und 13 jedes Balkens.",
    (way(0, -60, 0), [tray(2780, 0, x, .5, w, "yxZ") for w in bars for x in (-5, -2, 2, 5)]), show=floor, **TABLE)
lane = add((.45, -.75, 1),
    "Fit the two inner rows. Press a white 15L beam onto the pins of the three front beams. Press a grey 7L beam behind it. The row ends level with the last cross beam."
    "|Monter de to indre radene. Trykk en hvit 15L-bjelke på pinnene til de tre fremste bjelkene. Trykk en grå 7L-bjelke bak den. Raden slutter i flukt med den bakerste tverrbjelken."
    "|Установите два внутренних ряда. Наденьте белую балку 15L на штифты трёх передних балок. За ней наденьте серую балку 7L. Ряд кончается вровень с последней поперечной балкой."
    "|Setze die zwei inneren Reihen ein. Drücke einen weißen 15L-Balken auf die Stifte der drei vorderen Balken. Drücke dahinter einen grauen 7L-Balken auf. Die Reihe endet bündig mit dem letzten Querbalken.",
    (way(0, -70, 0), [tray(32278, 15, x, 0, 15) for x in (-2, 2)] + [tray(32524, 71, x, 0, 4) for x in (-2, 2)]), show=floor, **TABLE)
lane += add((.45, -.75, 1),
    "Fit the two outer rows the other way round, with the grey 7L beam in front and the white 15L beam behind. Push all eight beams down to the same height. The balls roll on them."
    "|Monter de to ytre radene motsatt vei, med den grå 7L-bjelken foran og den hvite 15L-bjelken bak. Trykk alle åtte bjelkene ned til samme høyde. Ballene ruller på dem."
    "|Два наружных ряда установите наоборот: спереди серая балка 7L, сзади белая балка 15L. Прижмите все восемь балок до одной высоты. По ним катятся мячи."
    "|Setze die zwei äußeren Reihen umgekehrt ein, vorn den grauen 7L-Balken und hinten den weißen 15L-Balken. Drücke alle acht Balken auf die gleiche Höhe. Auf ihnen rollen die Bälle.",
    (way(0, -70, 0), [tray(32278, 15, x, 0, 8) for x in (-5, 5)] + [tray(32524, 71, x, 0, 19) for x in (-5, 5)]), show=floor + lane, **TABLE)
floor += lane
floor += add((.45, -.75, 1),
    "Push black pins into holes 1, 8 and 15 of the four rear cross beams. Leave the front beam free."
    "|Skyv svarte pinner inn i hull 1, 8 og 15 i de fire bakerste tverrbjelkene. La den fremste være."
    "|Вставьте чёрные штифты в отверстия 1, 8 и 15 четырёх задних поперечных балок. Переднюю балку не трогайте."
    "|Stecke schwarze Stifte in Loch 1, 8 und 15 der vier hinteren Querbalken. Lass den vordersten frei.",
    (way(0, -60, 0), [tray(2780, 0, x, .5, w, "yxZ") for w in bars[:4] for x in (-7, 0, 7)]), show=floor, **TABLE)
walls = add((.45, -.75, 1),
    "Stand six grey 5 × 11 frames upright on these pins. Two frames stand in line on the left, two in the middle and two on the right. The frames make two lanes."
    "|Sett seks grå 5 × 11-rammer på høykant på disse pinnene. To rammer står etter hverandre til venstre, to i midten og to til høyre. Rammene lager to baner."
    "|Поставьте на эти штифты шесть серых рамок 5 × 11 вертикально. Две рамки стоят друг за другом слева, две в середине и две справа. Рамки образуют две дорожки."
    "|Stelle sechs graue 5 × 11-Rahmen hochkant auf diese Stifte. Zwei Rahmen stehen links hintereinander, zwei in der Mitte und zwei rechts. Die Rahmen bilden zwei Bahnen.",
    (way(0, -90, 0), [tray(64178, 71, x, -2, w, "yXz") for w in (5, 16) for x in (-7, 0, 7)]), show=floor, **TABLE)
ramp = floor + walls
ramp += add((1, -.45, .35),
    "Look at the upper edge of the outer frames. On each outer side push four black pins into the side holes next to the joint, two in each frame."
    "|Se på overkanten av de ytre rammene. Skyv fire svarte pinner inn i sidehullene nærmest skjøten på hver ytterside, to i hver ramme."
    "|Посмотрите на верхний край наружных рамок. С каждой наружной стороны вставьте четыре чёрных штифта в боковые отверстия у стыка, по два в каждую рамку."
    "|Schau auf den oberen Rand der äußeren Rahmen. Stecke auf jeder Außenseite vier schwarze Stifte in die Seitenlöcher neben der Fuge, zwei in jeden Rahmen.",
    *apart((60, 0, 0), [tray(2780, 0, x, -4, w) for x in (-7.5, 7.5) for w in (6, 8, 13, 15)]), show=ramp, **TABLE)
ramp += add((1, -.45, .35),
    "Press a grey 11L beam onto the four pins on each side. Its front hole goes onto the front pin."
    "|Trykk en grå 11L-bjelke på de fire pinnene på hver side. Det fremste hullet skal på den fremste pinnen."
    "|С каждой стороны наденьте на четыре штифта серую балку 11L. Её переднее отверстие идёт на передний штифт."
    "|Drücke auf jeder Seite einen grauen 11L-Balken auf die vier Stifte. Sein vorderstes Loch kommt auf den vordersten Stift.",
    *apart((90, 0, 0), [tray(32525, 71, x, -4, 10, "yxZ") for x in (-8, 8)]), show=ramp, **TABLE)
ramp += add((.6, -.6, -1),
    "Go to the back of the ramp. Push a black pin from above into the last hole of each row of frames. Press a white 15L beam across with holes 1, 8 and 15."
    "|Gå til baksiden av rampen. Skyv en svart pinne ovenfra inn i det siste hullet i hver rammerad. Trykk en hvit 15L-bjelke på tvers med hull 1, 8 og 15."
    "|Перейдите к заднему краю рампы. Сверху вставьте чёрный штифт в последнее отверстие каждого ряда рамок. Наденьте поперёк белую балку 15L отверстиями 1, 8 и 15."
    "|Geh zum hinteren Ende der Rampe. Stecke von oben einen schwarzen Stift in das letzte Loch jeder Rahmenreihe. Drücke einen weißen 15L-Balken mit Loch 1, 8 und 15 quer darauf.",
    (way(0, -60, 0), [tray(2780, 0, x, -4.5, 0, "yxZ") for x in (-7, 0, 7)]), (way(0, -130, 0), [tray(32278, 15, 0, -5, 0, "zyX")]), show=ramp, **TABLE)
motor = add((.5, -.35, 1),
    "Look at the ramp from the front. Push black pins from the left into the two front side holes at the bottom edge of the left frame. Press the medium motor onto them, red hub to the front."
    "|Se på rampen forfra. Skyv svarte pinner fra venstre inn i de to fremste sidehullene i underkanten av den venstre rammen. Trykk den mellomstore motoren på dem med det røde navet framover."
    "|Посмотрите на рампу спереди. Слева вставьте чёрные штифты в два передних боковых отверстия нижнего края левой рамки. Наденьте на них средний мотор красной ступицей вперёд."
    "|Schau von vorn auf die Rampe. Stecke von links schwarze Stifte in die zwei vordersten Seitenlöcher am unteren Rand des linken Rahmens. Drücke den mittleren Motor darauf, die rote Nabe zeigt nach vorn.",
    ((60, 0, 0), [tray(2780, 0, 7.5, 0, w) for w in (17, 19)]), ((130, 0, 0), [tray(99455, 15, 9, -2, 20.5, "XyZ")]), show=ramp, zoom=150, **TABLE)
rest = add((.5, -.8, 1),
    "Push the short end of a long blue pin from above into the last hole on the right of the front beam. The gate will rest on this pin."
    "|Skyv den korte enden av en lang blå pinne ovenfra inn i det siste hullet til høyre i den fremste bjelken. Porten skal hvile på denne pinnen."
    "|Сверху вставьте длинный синий штифт коротким концом в крайнее правое отверстие передней балки. На этом штифте будет лежать шлагбаум."
    "|Stecke das kurze Ende eines langen blauen Stifts von oben in das letzte Loch rechts im vordersten Balken. Auf diesem Stift liegt später die Schranke.",
    (way(0, -70, 0), [tray(6558, 1, -7, 0, 22, "Yxz")]), show=ramp + motor, zoom=420, **TABLE)
ramp += motor + rest
gate = add((.55, -.5, 1),
    "Build the gate on the table. Push black pins from the front into the two leftmost holes of a white 15L beam. Press a small grey L beam onto them. Its corner goes onto the second hole, the short arm points up."
    "|Bygg porten på bordet. Skyv svarte pinner forfra inn i de to hullene lengst til venstre i en hvit 15L-bjelke. Trykk en liten grå L-bjelke på dem. Hjørnet skal på det andre hullet, den korte armen peker opp."
    "|Соберите шлагбаум на столе. Спереди вставьте чёрные штифты в два крайних левых отверстия белой балки 15L. Наденьте на них маленькую серую угловую балку. Угол идёт на второе отверстие, короткое плечо смотрит вверх."
    "|Baue die Schranke auf dem Tisch. Stecke von vorn schwarze Stifte in die zwei Löcher ganz links in einem weißen 15L-Balken. Drücke einen kleinen grauen Winkelbalken darauf. Die Ecke kommt auf das zweite Loch, der kurze Arm zeigt nach oben.",
    (STAY, [tray(32278, 15, 0, -2, 22, "yzx")]), (way(0, 0, 60), [tray(2780, 0, x, -2, 22.5, "zxy") for x in (6, 7)]),
    (way(0, 0, 130), [tray(32140, 71, 9, -2, 23, "YzX")]), show=[], **TABLE)
add((1, -.45, .7),
    "Lay the gate across the front of the ramp. Its free end lies on the blue pin. The end hole of the small L beam is in front of the red hub of the motor."
    "|Legg porten tvers over fronten av rampen. Den frie enden ligger på den blå pinnen. Endehullet i den lille L-bjelken er foran det røde navet på motoren."
    "|Положите шлагбаум поперёк переднего края рампы. Свободный конец лежит на синем штифте. Крайнее отверстие маленькой угловой балки находится перед красной ступицей мотора."
    "|Lege die Schranke quer vor die Rampe. Ihr freies Ende liegt auf dem blauen Stift. Das Endloch des kleinen Winkelbalkens ist vor der roten Nabe des Motors.",
    show=ramp, carry=[(way(0, 0, 90), gate, True)], arrows=[(at(-7, -2, 26), at(-7, -2, 22.8)), (at(9, -2, 27.2), at(9, -2, 24))], **TABLE)
ramp += gate + add((1, -.45, .7),
    "Hold two grey bushes between the small L beam and the motor. Push a grey 5L axle with a third bush on its end from the front through the L beam and the two bushes. Push it into the red hub until everything is tight."
    "|Hold to grå bøssinger mellom den lille L-bjelken og motoren. Skyv en grå 5L-aksel med en tredje bøssing ytterst forfra gjennom L-bjelken og de to bøssingene. Skyv den inn i det røde navet til alt sitter tett."
    "|Держите две серые втулки между маленькой угловой балкой и мотором. Спереди вставьте серую ось 5L с третьей втулкой на конце через угловую балку и обе втулки. Вдвиньте её в красную ступицу, чтобы всё прилегало вплотную."
    "|Halte zwei graue Buchsen zwischen den kleinen Winkelbalken und den Motor. Schiebe von vorn eine graue 5L-Achse mit einer dritten Buchse am Ende durch den Winkelbalken und die zwei Buchsen. Schiebe sie in die rote Nabe, bis alles dicht sitzt.",
    (way(0, 0, 130), [tray(32073, 71, 9, -2, 22, "zxy")]), (STAY, [tray(3713, 71, 9, -2, w) for w in (21, 22)]), (way(0, 0, 130), [tray(3713, 71, 9, -2, 24)]),
    show=ramp + gate, zoom=130, **TABLE)
add((1, -.3, .7),
    "Lower the ramp over the four posts. The posts stand on the inner side of the outer frames."
    "|Senk rampen ned over de fire stolpene. Stolpene står på innsiden av de ytre rammene."
    "|Опустите рампу на четыре стойки. Стойки стоят с внутренней стороны наружных рамок."
    "|Senke die Rampe über die vier Pfosten. Die Pfosten stehen an der Innenseite der äußeren Rahmen.",
    carry=[((0, -190, 0), ramp, True)], arrows=[[(x, y - 160, z), (x, y - 22, z)] for x, y, z in ((120, -220, -40), (120, -320, -280))])
add((1, -.3, .7),
    "Push a long blue pin from outside, long end first, into the top hole of each post. Go through the third side hole of the front frames and the last one of the rear frames. The front left hole is just under the medium motor."
    "|Skyv en lang blå pinne utenfra, den lange enden først, inn i det øverste hullet i hver stolpe. Gå gjennom det tredje sidehullet i de fremre rammene og det siste i de bakre. Hullet foran til venstre er rett under den mellomstore motoren."
    "|Снаружи вставьте длинный синий штифт длинным концом вперёд в верхнее отверстие каждой стойки. Проходите через третье боковое отверстие передних рамок и последнее боковое отверстие задних. Переднее левое отверстие находится прямо под средним мотором."
    "|Stecke von außen einen langen blauen Stift, das lange Ende voran, in das oberste Loch jedes Pfostens. Gehe durch das dritte Seitenloch der vorderen Rahmen und das letzte Seitenloch der hinteren. Das Loch vorn links ist direkt unter dem mittleren Motor.",
    *apart((90, 0, 0), [tray(6558, 1, x, 0, w, a) for x, a in ((-7, "xyz"), (7, "XyZ")) for w in (2, 15)]), second=dict(eye=(1, .42, .5), zoom=90))
add((.55, .22, 1),
    "Connect the medium motor to port D with the 25 cm cable. Lead the cable under the ramp."
    "|Koble den mellomstore motoren til port D med kabelen på 25 cm. Før kabelen under rampen."
    "|Соедините средний мотор с портом D кабелем 25 см. Проведите кабель под рампой."
    "|Verbinde den mittleren Motor mit dem 25-cm-Kabel mit Anschluss D. Führe das Kabel unter der Rampe entlang.",
    carry=[(STAY, [0, motor[-1]])], arrows=[[(180, -289, -99), (184, -284, -130), (186, -240, -140), (180, -190, -100), (160, -162, -20), (115, -152, 36), (62, -154, 52), (34, -150, 50), (28, -128, 37)]], zoom=30, second=dict(eye=(1, -.35, -.9)))
add((.5, -.4, 1),
    "Lift the gate by hand and let it down again. It must not touch the ramp."
    "|Løft porten for hånd og legg den ned igjen. Den skal ikke ta borti rampen."
    "|Поднимите шлагбаум рукой и снова опустите. Он не должен касаться рампы."
    "|Hebe die Schranke von Hand und lege sie wieder ab. Sie darf die Rampe nicht berühren.",
    carry=[(STAY, gate)], arrows=[[at(9 - 14.5*cos(radians(a)), -2 - 14.5*sin(radians(a)), 23) for a in range(4, 50, 7)]], zoom=110)
build(__file__, "Ball Ramp Carrier", steps, "2 × 35 cm, 1 × 25 cm", [
    ("The ramp carries eight table tennis balls of 40 mm, four in each lane. A lane is 48 mm wide. Two balls cannot lie side by side, so they cannot wedge. Fill the lanes from above with the gate closed.",
     "Rampen tar åtte bordtennisballer på 40 mm, fire i hver bane. En bane er 48 mm bred. To baller kan ikke ligge ved siden av hverandre, så de kan ikke kile seg fast. Fyll banene ovenfra med porten lukket.",
     "Рампа вмещает восемь мячей для настольного тенниса диаметром 40 мм, по четыре на каждой дорожке. Ширина дорожки 48 мм. Два мяча не помещаются рядом и поэтому не заклинивают. Заполняйте дорожки сверху при закрытом шлагбауме.",
     "Die Rampe trägt acht Tischtennisbälle mit 40 mm, vier in jeder Bahn. Eine Bahn ist 48 mm breit. Zwei Bälle passen nicht nebeneinander und können sich deshalb nicht verkeilen. Fülle die Bahnen von oben bei geschlossener Schranke."),
    ("You need sets 45544 and 45560. Cables: 2 × 35 cm, left large motor to port B and right large motor to port C, seen from behind. 1 × 25 cm, medium motor to port D.",
     "Du trenger settene 45544 og 45560. Kabler: 2 × 35 cm, venstre store motor til port B og høyre store motor til port C, sett bakfra. 1 × 25 cm, mellomstor motor til port D.",
     "Нужны наборы 45544 и 45560. Кабели: 2 × 35 см, левый большой мотор в порт B и правый большой мотор в порт C, если смотреть сзади. 1 × 25 см, средний мотор в порт D.",
     "Du brauchst die Sets 45544 und 45560. Kabel: 2 × 35 cm, linker großer Motor an Anschluss B und rechter großer Motor an Anschluss C, von hinten gesehen. 1 × 25 cm, mittlerer Motor an Anschluss D."),
    ("A positive speed on motors B and C drives forward, gate first. A negative speed on motor D opens the gate, a positive speed closes it. Start with the gate closed and turn it 90°. Try it at low speed first. If the gate presses down instead of opening, swap the signs.",
     "Positiv fart på motor B og C kjører framover med porten først. Negativ fart på motor D åpner porten, positiv fart lukker den. Start med lukket port og drei den 90°. Prøv med lav fart først. Hvis porten presser ned i stedet for å åpne seg, bytter du fortegn.",
     "Положительная скорость моторов B и C — движение вперёд, шлагбаумом вперёд. Отрицательная скорость мотора D открывает шлагбаум, положительная закрывает. Начинайте с закрытого шлагбаума и поворачивайте его на 90°. Сначала попробуйте на малой скорости. Если шлагбаум давит вниз, а не открывается, поменяйте знаки.",
     "Eine positive Geschwindigkeit an Motor B und C fährt vorwärts, Schranke voran. Eine negative Geschwindigkeit an Motor D öffnet die Schranke, eine positive schließt sie. Starte mit geschlossener Schranke und drehe sie um 90°. Probiere es zuerst mit wenig Tempo. Wenn die Schranke nach unten drückt, statt sich zu öffnen, tausche die Vorzeichen."),
    ("Reach the EV3 buttons from behind, under the ramp. The USB socket is at the front beside port D.",
     "Du når knappene på EV3-klossen bakfra, under rampen. USB-kontakten er foran ved siden av port D.",
     "До кнопок блока EV3 можно дотянуться сзади, под рампой. Гнездо USB находится спереди рядом с портом D.",
     "Die Tasten des EV3 erreichst du von hinten unter der Rampe. Die USB-Buchse ist vorn neben Anschluss D."), chassis.BATTERY],
      cover=(.6, -.55, 1), front=(.05, -.2, 1), back=(-.1, -.4, -1), underside=(.5, 1, .6))
