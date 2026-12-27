"""Rocking Gorilla, our own design. Dimensions in studs, +Y down, -Z to the front (the end with ports 1 to 4)."""
from math import asin, atan2, cos, degrees, hypot, sin, sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from assembly import tilt
from ownguide import build, cable
from walkers import KIT, SIDES, brick, step


def part(pid, colour, x, y, z, axes="xyz", angle=0):
    return pid, colour, 20*x, 20*y, 20*z, tilt(axes, degrees(angle))


# S is the shoulder pivot. In this pose the motor shaft lies 6 down and 3 back
# from S. Its lower crank pin Q is one stud further down. R is the rear pivot.
pitch = asin(58 / (12 * sqrt(58))) - atan2(3, 7)
c, s = cos(pitch), sin(pitch)


def frame(x, y, z):
    return x, c*y + s*z, c*z - s*y


def fixed(pid, colour, x, y, z, axes="xyz"):
    return part(pid, colour, *frame(x, y, z), axes, -pitch)


def out(d):
    """Long pin across the robot, short end towards the EV3."""
    return "xyz" if d > 0 else "XyZ"


_, sy, sz = frame(0, 2, -3)
_, ry, rz = frame(0, 2, 3)
my, mz = sy + 6, sz + 3
qy, qz = my + 1, mz
assert abs(hypot(qy-ry, qz-rz) - 6) < 1e-9
swing = atan2(qz-rz, qy-ry)

# A 7 by 9 by 14 triangle fixes the angle of each rear leg. The leg is 21 long.
_, hy, hz = frame(0, 0, 10)
_, ay, az = frame(0, 0, 3)
rake = asin((14**2 - 9**2 - 7**2) / (2*9*7)) - pitch
by, bz = hy+9*cos(rake), hz+9*sin(rake)
brace = atan2(bz-az, by-ay)
assert abs(hypot(by-ay, bz-az) - 14) < 1e-8
# The feet end 2 studs above the soles here, so the robot leans back 5 degrees more on the floor.
assert 2 < my + 18.5 - (hy + 21*cos(rake) + .45) < 2.1


def strut(pid, col, x, t, axes="ZxY"):
    return part(pid, col, x, hy+t*cos(rake), hz+t*sin(rake), axes, rake)


def motor(d):
    return part(95658, 15, d*8, my, mz, "xzY")


def way(*points):
    return [[20*a for a in frame(*q)] for q in points]


start = brick(0, 0, "25+2x35", fixed(95646, 15, 0, 0, 0)[5])
ev3 = start["parts"][0]
sensor = fixed(95652, 15, 0, 0, -9)
steps = [
    start,
    step([fixed(2780, 0, d*4.5, 2, z) for d in SIDES for z in (-4, 4)],
         "Each side of the EV3 has two groups of five holes. Push a black pin into the lowest hole of each group."
         "|Hver side av EV3-klossen har to grupper med fem hull. Skyv en svart pinne inn i det nederste hullet i hver gruppe."
         "|На каждой стороне блока EV3 две группы по пять отверстий. Вставьте чёрный штифт в самое нижнее отверстие каждой группы."
         "|Jede Seite des EV3 hat zwei Gruppen mit fünf Löchern. Stecke einen schwarzen Stift in das unterste Loch jeder Gruppe."),
    step([fixed(40490, 71, d*5, 2, 0, "Yxz") for d in SIDES] + [fixed(6558, 1, d*6, 2, z, out(d)) for d in SIDES for z in (-1, 1)],
         "Press a grey 9L beam onto the two black pins on each side, with its end holes. Push long blue pins from outside into holes 4 and 6, short end first. 2L of each pin sticks out."
         "|Trykk en grå 9L-bjelke på de to svarte pinnene på hver side med endehullene. Skyv lange blå pinner utenfra inn i hull 4 og 6, med den korte enden først. 2L av hver pinne stikker ut."
         "|С каждой стороны наденьте на два чёрных штифта серую балку 9L крайними отверстиями. Снаружи вставьте длинные синие штифты в отверстия 4 и 6, коротким концом вперёд. Каждый штифт торчит на 2L."
         "|Drücke auf jeder Seite einen grauen 9L-Balken mit den Endlöchern auf die zwei schwarzen Stifte. Stecke von außen lange blaue Stifte in Loch 4 und 6, das kurze Ende voran. Von jedem Stift schauen 2L heraus."),
    step([fixed(pid, 71, d*x, 2, 0, "Yxz") for d in SIDES for pid, x in ((32523, 6), (32316, 7))],
         "On each side press a grey 3L beam onto the two blue pins with its end holes. Then press a grey 5L beam on with holes 2 and 4."
         "|Trykk en grå 3L-bjelke på de to blå pinnene på hver side med endehullene. Trykk så på en grå 5L-bjelke med hull 2 og 4."
         "|С каждой стороны наденьте на два синих штифта серую балку 3L крайними отверстиями. Затем наденьте серую балку 5L отверстиями 2 и 4."
         "|Drücke auf jeder Seite einen grauen 3L-Balken mit den Endlöchern auf die zwei blauen Stifte. Drücke dann einen grauen 5L-Balken mit Loch 2 und 4 auf."),
    step([fixed(6558, 1, d*8, 2, z, out(d)) for d in SIDES for z in (-2, 2)],
         "Push long blue pins from outside into both end holes of each 5L beam, short end first. Again 2L sticks out."
         "|Skyv lange blå pinner utenfra inn i begge endehullene i hver 5L-bjelke, med den korte enden først. Igjen stikker 2L ut."
         "|Снаружи вставьте длинные синие штифты в оба крайних отверстия каждой балки 5L, коротким концом вперёд. Снова торчит 2L."
         "|Stecke von außen lange blaue Stifte in beide Endlöcher jedes 5L-Balkens, das kurze Ende voran. Wieder schauen 2L heraus."),
    step([fixed(2780, 0, d*4.5, 0, z) for d in SIDES for z in (-4, 2)] + [fixed(32278, 15, 5, 0, -3, "Yxz")],
         "On each side of the EV3 find the top row of holes. Push black pins into its front hole and the first hole behind the gap. Press a white 15L beam onto the left pins only, with holes 7 and 13 from the front."
         "|Se på den øverste hullraden på hver side av EV3-klossen. Skyv en svart pinne inn i det fremste hullet og en i det første hullet bak mellomrommet. Trykk en hvit 15L-bjelke bare på de to venstre pinnene, med hull 7 og 13 forfra."
         "|Найдите верхний ряд отверстий на каждой стороне блока EV3. Вставьте чёрный штифт в самое переднее отверстие и ещё один в первое за промежутком. Наденьте белую балку 15L только на два левых штифта, отверстиями 7 и 13 спереди."
         "|Sieh dir die obere Lochreihe auf jeder Seite des EV3 an. Stecke einen schwarzen Stift in das vorderste Loch und einen in das erste Loch hinter der Lücke. Drücke einen weißen 15L-Balken nur auf die zwei linken Stifte, mit Loch 7 und 13 von vorn."),
    step([], "Plug the 25 cm cable into port 4 now. Later the axles of the head lie close in front of this port. The other end stays free."
         "|Sett kabelen på 25 cm i port 4 nå. Senere ligger akslene i hodet tett foran denne porten. Den andre enden er ledig så lenge."
         "|Вставьте кабель 25 см в порт 4 сейчас. Позже прямо перед этим портом будут оси головы. Другой конец пока остаётся свободным."
         "|Stecke das 25-cm-Kabel jetzt in Anschluss 4. Später liegen die Achsen des Kopfs dicht vor diesem Anschluss. Das andere Ende bleibt noch frei.",
         arrows=[cable(sensor, ev3, "4", out=110, lift=35)[-2:]], eye=(-.4, -.45, -1)),
    step([sensor] + [fixed(3708, 0, 0, 0, z) for z in (-9, -10)],
         "Build the head on the table. Hold the ultrasonic sensor with the eyes to the front. Push a 12L axle through its cross hole and one through the round hole in front of it, equally far out on both sides."
         "|Bygg hodet på bordet. Hold ultralydsensoren med øynene fremover. Skyv en 12L-aksel gjennom krysshullet og en gjennom det runde hullet foran, like langt ut på begge sider."
         "|Соберите голову на столе. Держите ультразвуковой датчик глазами вперёд. Проденьте одну ось 12L через крестовое отверстие, другую через круглое перед ним, чтобы с обеих сторон торчало поровну."
         "|Baue den Kopf auf dem Tisch. Halte den Ultraschallsensor mit den Augen nach vorn. Schiebe eine 12L-Achse durch das Kreuzloch und eine durch das runde Loch davor, auf beiden Seiten gleich weit.",
         unit="head", pull=[(1, (0, 0, 0)), ((2, 3), (-230, 0, 0))]),
    step([fixed(3713, 71, d, 0, -9, "Zyx") for d in SIDES] + [fixed(32526, 71, -4, -4, -10, "zxy")],
         "Push a grey bush onto each end of the rear axle, up to the sensor. Press a grey L beam onto the right axle ends. Its corner goes onto the front axle, the next short-arm hole onto the rear one. The long arm points up."
         "|Skyv en grå bøssing på hver ende av den bakre akselen, helt inn til sensoren. Trykk en grå L-bjelke på de to høyre akselendene. Hjørnehullet går på den fremre akselen, det neste hullet i kortarmen på den bakre. Langarmen peker opp."
         "|На каждый конец задней оси наденьте серую втулку вплотную к датчику. На два правых конца осей наденьте серую угловую балку. Угловое отверстие идёт на переднюю ось, соседнее отверстие короткого плеча на заднюю. Длинное плечо смотрит вверх."
         "|Stecke auf jedes Ende der hinteren Achse eine graue Buchse, bis an den Sensor. Drücke auf die zwei rechten Achsenden einen grauen Winkelbalken. Das Eckloch kommt auf die vordere Achse, das nächste Loch des kurzen Arms auf die hintere. Der lange Arm zeigt nach oben.",
         unit="head", pull=[(1, (135, 0, 0)), (2, (-135, 0, 0)), (3, (-170, 0, 0))]),
    step([fixed(3737, 0, 0, -4, -10)] + [fixed(3713, 71, x, -4, -10, "Zyx") for x in (.5, 1.5, 2.5, -.5, -1.5, -2.5)],
         "Now the brow, also on the table. Slide six grey bushes onto the middle of a 10L axle, tight against each other. 2L sticks out on both sides."
         "|Så kommer øyenbrynet, også på bordet. Skyv seks grå bøssinger inn på midten av en 10L-aksel, tett inntil hverandre. På begge sider stikker 2L ut."
         "|Теперь надбровье, тоже на столе. Наденьте на середину оси 10L шесть серых втулок вплотную друг к другу. С обеих сторон торчит по 2L."
         "|Jetzt kommt die Augenbraue, auch auf dem Tisch. Schiebe sechs graue Buchsen auf die Mitte einer 10L-Achse, dicht aneinander. Auf beiden Seiten schauen 2L heraus.",
         unit="brow", pull=[(1, (0, 0, 0)), *((n + 3*(d < 0), (d*(90 + 20*n), 0, 0)) for d in SIDES for n in (2, 3, 4))]),
    step([fixed("32123a", 14, d*3.25, -4, -10, "Zyx") for d in SIDES],
         "Push a yellow half bush onto each end of the axle, up to the grey bushes. 1.5L still sticks out on both sides."
         "|Skyv en gul halvbøssing på hver ende av akselen, helt inn til de grå bøssingene. På begge sider stikker fortsatt 1,5L ut."
         "|На каждый конец оси наденьте жёлтую полувтулку вплотную к серым втулкам. С обеих сторон по-прежнему торчит по 1,5L."
         "|Stecke auf jedes Ende der Achse eine gelbe Halbbuchse, bis an die grauen Buchsen. Auf beiden Seiten schauen noch 1,5L heraus.",
         unit="brow"),
    step([], "Push the brow from the left into the top hole of the L beam, up to the half bush."
         "|Skyv øyenbrynet fra venstre inn i det øverste hullet i L-bjelken, helt inn til halvbøssingen."
         "|Вставьте надбровье слева в верхнее отверстие угловой балки до полувтулки."
         "|Schiebe die Augenbraue von links in das oberste Loch des Winkelbalkens, bis an die Halbbuchse.",
         unit="head", join=["brow"], pull=[("brow", (110, 0, 0))]),
    step([fixed(32526, 71, 4, -4, -10, "zxy")] + [fixed("32123a", 14, d*4.75, -4, -10, "Zyx") for d in SIDES],
         "Press the second grey L beam onto the three left axle ends. The corner hole goes onto the front axle again. Push a yellow half bush onto both ends of the brow."
         "|Trykk den andre grå L-bjelken på de tre venstre akselendene. Hjørnehullet går på den fremre akselen igjen. Skyv en gul halvbøssing på begge endene av øyenbrynet."
         "|Наденьте вторую серую угловую балку на три левых конца осей. Угловое отверстие снова идёт на переднюю ось. На оба конца надбровья наденьте по жёлтой полувтулке."
         "|Drücke den zweiten grauen Winkelbalken auf die drei linken Achsenden. Das Eckloch kommt wieder auf die vordere Achse. Stecke auf beide Enden der Augenbraue eine gelbe Halbbuchse.",
         unit="head", pull=[(1, (90, 0, 0)), (2, (150, 0, 0)), (3, (-70, 0, 0))]),
    step([], "Hold the head in front of the EV3, the eyes to the front. The cable from port 4 stays below the axles. Push the two axles from the inner side into holes 1 and 2 of the left white beam, counted from the front."
         "|Hold hodet foran EV3-klossen med øynene fremover. Kabelen fra port 4 går under akslene. Skyv de to akslene fra innsiden inn i hull 1 og 2 i den venstre hvite bjelken, talt forfra."
         "|Держите голову перед блоком EV3 глазами вперёд. Кабель из порта 4 остаётся под осями. Вставьте обе оси с внутренней стороны в отверстия 1 и 2 левой белой балки, считая спереди."
         "|Halte den Kopf vor den EV3, die Augen nach vorn. Das Kabel aus Anschluss 4 bleibt unter den Achsen. Schiebe die zwei Achsen von innen in Loch 1 und 2 des linken weißen Balkens, von vorn gezählt.",
         join=["head"], pull=[("head", (-140, 0, 0))]),
    step([fixed(32278, 15, -5, 0, -3, "Yxz")],
         "Press a white 15L beam onto the right side. The two axles go into holes 1 and 2, the black pins into holes 7 and 13, counted from the front."
         "|Trykk en hvit 15L-bjelke på høyre side. De to akslene går i hull 1 og 2, de svarte pinnene i hull 7 og 13, talt forfra."
         "|Наденьте белую балку 15L с правой стороны. Обе оси входят в отверстия 1 и 2, чёрные штифты в отверстия 7 и 13, считая спереди."
         "|Drücke einen weißen 15L-Balken auf die rechte Seite. Die zwei Achsen kommen in Loch 1 und 2, die schwarzen Stifte in Loch 7 und 13, von vorn gezählt."),
    step([fixed("32123a", 14, d*5.75, 0, z, "Zyx") for d in SIDES for z in (-9, -10)],
         "Push a yellow half bush onto each of the four axle ends, up to the white beams."
         "|Skyv en gul halvbøssing på hver av de fire akselendene, helt inn til de hvite bjelkene."
         "|На каждый из четырёх концов осей наденьте жёлтую полувтулку вплотную к белым балкам."
         "|Stecke auf jedes der vier Achsenden eine gelbe Halbbuchse, bis an die weißen Balken."),
    step([], "Lead the free end of the cable from port 4 up behind the axles. Plug it into the back of the sensor."
         "|Før den ledige enden av kabelen fra port 4 opp bak akslene. Sett den bak i sensoren."
         "|Проведите свободный конец кабеля из порта 4 вверх за осями. Вставьте его в датчик сзади."
         "|Führe das freie Ende des Kabels aus Anschluss 4 hinter den Achsen nach oben. Stecke es hinten in den Sensor.",
         arrows=[cable(sensor, ev3, "4", *way((1.2, -2.6, -5.5), (2.7, -1.2, -7.9)), out=25)[::-1]], eye=(.9, -.8, .3)),
    step([fixed(32316, 71, d*6, 0, 5, "Yxz") for d in SIDES] + [fixed(32524, 71, d*5, 0, 8, "Yxz") for d in SIDES] +
         [fixed(2780, 0, d*5.5, 0, z) for d in SIDES for z in (5, 6)],
         "Build two extensions on the table, mirrored. Push black pins from the inner side into holes 3 and 4 of two grey 5L beams. Press the first two holes of a grey 7L beam onto each pair of pins."
         "|Bygg to forlengere på bordet, speilvendt. Skyv svarte pinner fra innsiden inn i hull 3 og 4 i to grå 5L-bjelker. Trykk de to første hullene i en grå 7L-bjelke på hvert par pinner."
         "|Соберите на столе два удлинителя, зеркально. С внутренней стороны вставьте чёрные штифты в отверстия 3 и 4 двух серых балок 5L. На каждую пару штифтов наденьте серую балку 7L двумя первыми отверстиями."
         "|Baue auf dem Tisch zwei Verlängerungen, spiegelbildlich. Stecke von innen schwarze Stifte in Loch 3 und 4 von zwei grauen 5L-Balken. Drücke auf jedes Stiftpaar einen grauen 7L-Balken mit seinen ersten zwei Löchern.",
         unit="tails", apart=90, pull=[((1, 2), (0, 0, 0)), ((5, 6), (-60, 0, 0)), ((7, 8), (60, 0, 0)), (3, (-120, 0, 0)), (4, (120, 0, 0))]),
    step([part for d in SIDES for part in (fixed(6558, 1, d*6, 0, 3, out(d)), fixed(2780, 0, d*5.5, 0, 4))],
         "Push a long blue pin from outside into hole 14 of each white beam, counted from the front, short end first. Push a black pin into hole 15. Press an extension onto both pins with holes 1 and 2 of its 5L beam."
         "|Skyv en lang blå pinne utenfra inn i hull 14 i hver hvite bjelke, talt forfra, med den korte enden først. Skyv en svart pinne inn i hull 15. Trykk en forlenger på de to pinnene med hull 1 og 2 i 5L-bjelken."
         "|Снаружи вставьте длинный синий штифт коротким концом в отверстие 14 каждой белой балки, считая спереди. В отверстие 15 вставьте чёрный штифт. Наденьте на оба штифта удлинитель отверстиями 1 и 2 его балки 5L."
         "|Stecke von außen einen langen blauen Stift mit dem kurzen Ende voran in Loch 14 jedes weißen Balkens, von vorn gezählt. Stecke in Loch 15 einen schwarzen Stift. Drücke auf beide Stifte eine Verlängerung mit Loch 1 und 2 ihres 5L-Balkens.",
         join=["tails"], pull=[((1, 2), (75, 0, 0)), ((3, 4), (-75, 0, 0)), ("tails left", (150, 0, 0)), ("tails right", (-150, 0, 0))]),

    step([motor(d) for d in SIDES] + [part(6558, 1, d*8, my+y, mz-3, out(d)) for d in SIDES for y in (2, 4)],
         "Build two arms on the table, mirrored. Hold each large motor with the red hub up. From the inner side push one long blue pin, long end first, through each round hole of its front rib. 1L sticks out on each side."
         "|Bygg to armer på bordet, speilvendt. Hold hver store motor med det røde navet opp. Skyv én lang blå pinne gjennom hvert av de to runde hullene i ribben på forsiden, fra innsiden og med den lange enden først. 1L stikker ut på hver side."
         "|Соберите на столе две руки, зеркально. Держите каждый большой мотор красной ступицей вверх. Через каждое из двух круглых отверстий ребра спереди проденьте с внутренней стороны по длинному синему штифту длинным концом вперёд. С каждой стороны торчит 1L."
         "|Baue auf dem Tisch zwei Arme, spiegelbildlich. Halte jeden großen Motor mit der roten Nabe nach oben. Schiebe von innen durch jedes der zwei runden Löcher der Rippe vorn einen langen blauen Stift, das lange Ende voran. Auf jeder Seite schaut 1L heraus.",
         unit="arms", apart=40, pull=[(1, (0, 0, 0)), (2, (0, 0, 0)), ((3, 4), (-100, 0, 0)), ((5, 6), (100, 0, 0))]),
    step([part(3673, 71, d*(8+k*1.5), qy, qz) for d in SIDES for k in SIDES],
         "Turn each hub until one of its four round holes is at the bottom. Push a smooth grey pin into this hole from both sides."
         "|Drei hvert nav til ett av de fire runde hullene er nederst. Skyv en glatt grå pinne inn i dette hullet fra begge sider."
         "|Поверните каждую ступицу так, чтобы одно из её четырёх круглых отверстий было внизу. Вставьте в него с обеих сторон по гладкому серому штифту."
         "|Drehe jede Nabe, bis eines ihrer vier runden Löcher unten ist. Stecke von beiden Seiten einen glatten grauen Stift in dieses Loch.",
         unit="arms"),
    step([part(2780, 0, d*8+k, my+10.5, mz+z, "yXz") for d in SIDES for k in SIDES for z in (-1, -5)],
         "Turn both arms upside down. The motor end with the cable socket has two rows of three holes. Push a black pin into both outer holes of each row."
         "|Snu begge armene opp ned. Enden av motoren med kabelkontakten har to rader med tre hull. Skyv en svart pinne inn i begge de ytterste hullene i hver rad."
         "|Переверните обе руки. На торце мотора с разъёмом два ряда по три отверстия. Вставьте чёрные штифты в оба крайних отверстия каждого ряда."
         "|Drehe beide Arme auf den Kopf. Das Motorende mit dem Kabelanschluss hat zwei Reihen mit drei Löchern. Stecke in beide äußeren Löcher jeder Reihe einen schwarzen Stift.",
         unit="arms", flip=True),
    step([part(32316, 0, d*8, my+11, mz+z, "Zyx") for d in SIDES for z in (-1, -5)],
         "Press a black 5L beam onto each pair of pins with holes 2 and 4."
         "|Trykk en svart 5L-bjelke på hvert par pinner med hull 2 og 4."
         "|На каждую пару штифтов наденьте чёрную балку 5L отверстиями 2 и 4."
         "|Drücke auf jedes Stiftpaar einen schwarzen 5L-Balken mit Loch 2 und 4.",
         unit="arms", flip=True),
    step([part(2780, 0, d*8+2*k, my+11.5, mz+z, "yXz") for d in SIDES for k in SIDES for z in (-1, -5)],
         "Push a black pin into both end holes of each black beam."
         "|Skyv en svart pinne inn i begge endehullene i hver svarte bjelke."
         "|Вставьте чёрные штифты в оба крайних отверстия каждой чёрной балки."
         "|Stecke in beide Endlöcher jedes schwarzen Balkens einen schwarzen Stift.",
         unit="arms", flip=True),
    step([], "Plug a 35 cm cable into each motor now. The frames of the next step stand close to the sockets."
         "|Sett en kabel på 35 cm i hver motor nå. Rammene i neste trinn står tett ved kontaktene."
         "|Вставьте в каждый мотор кабель 35 см сейчас. Рамы следующего шага стоят вплотную к разъёмам."
         "|Stecke jetzt in jeden Motor ein 35-cm-Kabel. Die Rahmen im nächsten Schritt stehen dicht an den Anschlüssen.",
         unit="arms", flip=True, arrows=[cable(motor(d), ev3, "B", out=110)[1::-1] for d in SIDES]),
    step([part(64179, 71, d*8+2*k, my+14, mz-3, "yXz") for d in SIDES for k in SIDES],
         "Press two grey 5 × 7 frames onto the four pins of each arm, each with a long side. Lead the cable out between the two frames, on the side away from the rib."
         "|Trykk to grå 5 × 7-rammer på de fire pinnene på hver arm, hver med en langside. Før kabelen ut mellom de to rammene, på siden bort fra ribben."
         "|Наденьте на четыре штифта каждой руки две серые рамы 5 × 7 длинной стороной. Выведите кабель между двумя рамами на сторону, противоположную ребру."
         "|Drücke auf die vier Stifte jedes Arms zwei graue 5 × 7-Rahmen, jeden mit einer langen Seite. Führe das Kabel zwischen den zwei Rahmen heraus, auf der Seite gegenüber der Rippe.",
         unit="arms", flip=True),
    step([part(6558, 1, d*8+2*k, my+17, mz-5, "yXz") for d in SIDES for k in SIDES] +
         [part(32316, 71, d*8, my+y, mz-5, "Zyx") for d in SIDES for y in (17, 18)],
         "Push a long blue pin, short end first, into the top of each frame, into the hole nearest the rib side. Press two grey 5L beams onto each pair of pins with their end holes, one above the other. The robot stands on them."
         "|Skyv den korte enden av en lang blå pinne inn i oversiden av hver ramme, i hullet nærmest siden med ribben. Trykk to grå 5L-bjelker oppå hverandre på pinnene på hver arm med endehullene. Roboten står på disse bjelkene."
         "|Вставьте короткий конец длинного синего штифта в верхнюю сторону каждой рамы, в отверстие, ближайшее к стороне ребра. На штифты каждой руки наденьте крайними отверстиями две серые балки 5L, одну на другую. Робот стоит на этих балках."
         "|Stecke das kurze Ende eines langen blauen Stifts in die Oberseite jedes Rahmens, in das Loch, das der Rippenseite am nächsten ist. Drücke auf die Stifte jedes Arms zwei graue 5L-Balken übereinander mit den Endlöchern. Auf diesen Balken steht der Roboter.",
         unit="arms", flip=True),
    step([part(32525, 71, d*7, sy+5, sz, "ZxY") for d in SIDES] + [part(32556, 19, d*8, sy, sz, out(d)) for d in SIDES],
         "Turn the arms the right way up, inner sides facing. Press a grey 11L beam onto the inner ends of the blue pins, with holes 1 and 3 from the bottom. Push a long tan pin from outside into its top hole, short end first."
         "|Snu armene riktig vei, med innsidene mot hverandre. Trykk en grå 11L-bjelke på de indre endene av de blå pinnene, med hull 1 og 3 nedenfra. Skyv en lang lysebrun pinne utenfra inn i det øverste hullet, med den korte enden først."
         "|Поверните руки обратно, внутренними сторонами друг к другу. На внутренние концы синих штифтов наденьте серую балку 11L отверстиями 1 и 3 снизу. В её верхнее отверстие вставьте снаружи длинный бежевый штифт коротким концом."
         "|Drehe die Arme wieder richtig herum, die Innenseiten zueinander. Drücke auf die inneren Enden der blauen Stifte einen grauen 11L-Balken, mit Loch 1 und 3 von unten. Stecke von außen einen langen beigen Stift mit dem kurzen Ende voran in sein oberstes Loch.",
         unit="arms"),
    step([fixed(40490, 71, d*8, 2, 0, "Yxz") for d in SIDES] + [part(32525, 71, d*9, sy+5, sz, "ZxY") for d in SIDES],
         "Hang a grey 9L beam on each tan pin from outside with hole 2, the longer part to the rear. Press a second grey 11L beam on from outside. It goes onto the tan pin and the two blue pins."
         "|Heng en grå 9L-bjelke utenfra på hver lysebrune pinne med hull 2, med den lengste delen bakover. Trykk på en grå 11L-bjelke til utenfra. Den går på den lysebrune pinnen og de to blå pinnene."
         "|На каждый бежевый штифт повесьте снаружи серую балку 9L отверстием 2, более длинной частью назад. Снаружи наденьте вторую серую балку 11L. Она идёт на бежевый штифт и два синих."
         "|Hänge auf jeden beigen Stift von außen einen grauen 9L-Balken mit Loch 2, den längeren Teil nach hinten. Drücke von außen einen zweiten grauen 11L-Balken auf. Er kommt auf den beigen Stift und die zwei blauen Stifte.",
         unit="arms"),
    step([part(32524, 71, d*6, (ry+qy)/2, (rz+qz)/2, "ZxY", swing) for d in SIDES],
         "Press the end hole of a grey 7L beam onto the inner grey pin of each hub. The beam points up and to the rear. It must turn freely."
         "|Trykk endehullet i en grå 7L-bjelke på den indre grå pinnen på hvert nav. Bjelken peker oppover og bakover. Den skal dreie lett."
         "|Наденьте серую балку 7L крайним отверстием на внутренний серый штифт каждой ступицы. Балка смотрит вверх и назад. Она должна легко вращаться."
         "|Drücke das Endloch eines grauen 7L-Balkens auf den inneren grauen Stift jeder Nabe. Der Balken zeigt nach oben und nach hinten. Er muss sich leicht drehen.",
         unit="arms", eye=(.6, -.35, 1)),
    step([part(3673, 71, d*5.5, ry, rz) for d in SIDES],
         "Now the body again. Push a smooth grey pin from outside into the lower 9L beam on each side, into the second hole from the rear."
         "|Så er det kroppen igjen. Skyv en glatt grå pinne utenfra inn i den nedre 9L-bjelken på hver side, i det nest bakerste hullet."
         "|Теперь снова корпус. С каждой стороны вставьте снаружи гладкий серый штифт в нижнюю балку 9L, во второе отверстие сзади."
         "|Jetzt wieder der Körper. Stecke auf jeder Seite von außen einen glatten grauen Stift in den unteren 9L-Balken, in das zweite Loch von hinten."),
    step([], "Bring both arms in from the sides. The 9L beam of each arm goes onto the two long blue pins with holes 3 and 7. The top hole of the inner 7L beam goes onto the grey pin."
         "|Før begge armene inn fra sidene. 9L-bjelken på hver arm går på de to lange blå pinnene med hull 3 og 7. Det øverste hullet i den indre 7L-bjelken går på den grå pinnen."
         "|Подведите обе руки с боков. Балка 9L каждой руки идёт на два длинных синих штифта отверстиями 3 и 7. Верхнее отверстие внутренней балки 7L идёт на серый штифт."
         "|Führe beide Arme von den Seiten heran. Der 9L-Balken jedes Arms kommt mit Loch 3 und 7 auf die zwei langen blauen Stifte. Das obere Loch des inneren 7L-Balkens kommt auf den grauen Stift.",
         join=["arms"]),
    step([fixed(32524, 71, d*9, 2, 1, "Yxz") for d in SIDES] + [part(3673, 71, d*9.5, ry, rz) for d in SIDES],
         "Press a grey 7L beam onto the ends of the two long blue pins on each side, with holes 1 and 5 from the front. Push a smooth grey pin from outside into its second hole from the rear."
         "|Trykk en grå 7L-bjelke på endene av de to lange blå pinnene på hver side, med hull 1 og 5 forfra. Skyv en glatt grå pinne utenfra inn i det nest bakerste hullet."
         "|С каждой стороны наденьте на концы двух длинных синих штифтов серую балку 7L отверстиями 1 и 5 спереди. Во второе отверстие сзади вставьте снаружи гладкий серый штифт."
         "|Drücke auf jeder Seite einen grauen 7L-Balken auf die Enden der zwei langen blauen Stifte, mit Loch 1 und 5 von vorn. Stecke von außen einen glatten grauen Stift in sein zweites Loch von hinten."),
    step([part(32524, 71, d*10, (ry+qy)/2, (rz+qz)/2, "ZxY", swing) for d in SIDES],
         "Press another grey 7L beam onto this pin and onto the grey pin of the hub. Turn both hubs until their grey pins are at the bottom. Both arms must always move the same way."
         "|Trykk en grå 7L-bjelke til på denne pinnen og på den grå pinnen på navet. Drei begge navene til de grå pinnene er nederst. Begge armene må alltid gå likt."
         "|Наденьте ещё одну серую балку 7L на этот штифт и на серый штифт ступицы. Поверните обе ступицы так, чтобы их серые штифты были внизу. Обе руки всегда должны двигаться одинаково."
         "|Drücke einen weiteren grauen 7L-Balken auf diesen Stift und auf den grauen Stift der Nabe. Drehe beide Naben, bis ihre grauen Stifte unten sind. Beide Arme müssen sich immer gleich bewegen."),
    step([strut(32278, 15, d*6, 7) for d in SIDES] + [strut(2780, 0, d*5.5, t, "xyz") for d in SIDES for t in (10, 14)] +
         [strut(41239, 71, d*5, 15) for d in SIDES],
         "Build two rear legs on the table, mirrored. Push black pins from the inner side into holes 11 and 15 of two white 15L beams. Press a grey 13L beam onto each pair with holes 2 and 6. Seven holes of it stick out below."
         "|Bygg to bakbein på bordet, speilvendt. Skyv svarte pinner fra innsiden inn i hull 11 og 15 i to hvite 15L-bjelker. Trykk en grå 13L-bjelke på hvert par med hull 2 og 6. Sju av hullene stikker ut nedenfor."
         "|Соберите на столе две задние ноги, зеркально. С внутренней стороны вставьте чёрные штифты в отверстия 11 и 15 двух белых балок 15L. На каждую пару наденьте серую балку 13L отверстиями 2 и 6. Снизу выступают семь её отверстий."
         "|Baue auf dem Tisch zwei Hinterbeine, spiegelbildlich. Stecke von innen schwarze Stifte in Loch 11 und 15 von zwei weißen 15L-Balken. Drücke auf jedes Paar einen grauen 13L-Balken mit Loch 2 und 6. Sieben seiner Löcher stehen unten über.",
         unit="legs", apart=40, pull=[((1, 2), (0, 0, 0)), ((3, 4), (-60, 0, 0)), ((5, 6), (60, 0, 0)), (7, (-120, 0, 0)), (8, (120, 0, 0))]),
    step([strut(2780, 0, d*5.5, 0, "xyz") for d in SIDES],
         "Push a black pin from outside into the second hole from the rear of each long body beam. Hang a leg on it with the free end hole of its white beam. The grey beam is on the inner side."
         "|Skyv en svart pinne utenfra inn i det nest bakerste hullet i hver av de lange kroppsbjelkene. Heng et bein på den med det frie endehullet i den hvite bjelken. Den grå bjelken er på innsiden."
         "|Снаружи вставьте чёрный штифт во второе отверстие сзади каждой длинной балки корпуса. Повесьте на него ногу свободным крайним отверстием её белой балки. Серая балка находится с внутренней стороны."
         "|Stecke von außen einen schwarzen Stift in das zweite Loch von hinten jedes langen Körperbalkens. Hänge daran ein Bein mit dem freien Endloch seines weißen Balkens. Der graue Balken ist innen.",
         join=["legs"]),
    step([strut(2780, 0, d*6.5, 9, "xyz") for d in SIDES] + [part(32278, 15, d*7, (by+ay)/2, (bz+az)/2, "ZxY", brace) for d in SIDES],
         "Push a black pin from outside into hole 10 of each leg's white beam, counted from the top. Press a white 15L beam with its end holes onto this pin and onto the long blue pin of the body. Now the legs cannot fold."
         "|Skyv en svart pinne utenfra inn i hull 10 i den hvite bjelken på hvert bein, talt ovenfra. Trykk en hvit 15L-bjelke med endehullene på denne pinnen og på den lange blå pinnen på kroppen. Nå kan ikke beina folde seg."
         "|Снаружи вставьте чёрный штифт в отверстие 10 белой балки каждой ноги, считая сверху. Наденьте белую балку 15L крайними отверстиями на этот штифт и на длинный синий штифт корпуса. Теперь ноги не сложатся."
         "|Stecke von außen einen schwarzen Stift in Loch 10 des weißen Balkens jedes Beins, von oben gezählt. Drücke einen weißen 15L-Balken mit den Endlöchern auf diesen Stift und auf den langen blauen Stift am Körper. Jetzt können die Beine nicht einknicken."),
    step([], "Plug the left motor into port B and the right motor into port C. Leave a loose loop behind each arm. Put the robot on a flat, smooth floor. It rocks on the spot and does not walk."
         "|Sett den venstre motoren i port B og den høyre i port C. La det være en løs bue bak hver arm. Sett roboten på et flatt og glatt gulv. Den gynger på stedet og går ikke."
         "|Подключите левый мотор к порту B, правый к порту C. Оставьте за каждой рукой свободную петлю кабеля. Поставьте робота на ровный гладкий пол. Он качается на месте и не ходит."
         "|Stecke den linken Motor in Anschluss B und den rechten in Anschluss C. Lass hinter jedem Arm eine lose Schlaufe. Stelle den Roboter auf einen ebenen, glatten Boden. Er schaukelt auf der Stelle und läuft nicht.",
         arrows=[cable(motor(d), ev3, port, (d*150, 20*my + 230, 20*mz + 130), (d*165, 20*my + 60, 20*mz + 190), *way((d*4.5 - 1, -3.6, 9.5)), out=30, lift=45) for d, port in zip(SIDES, "BC")], eye=(.15, -.45, 1)),
]

build(__file__, "Rocking Gorilla", steps, "1 × 25 cm, 2 × 35 cm", [
    ("The large motors on ports B (left) and C (right) swing the two arms. The robot rocks on the spot. It does not walk. The ultrasonic sensor is on port 4.",
     "De store motorene på port B (venstre) og C (høyre) svinger de to armene. Roboten gynger på stedet. Den går ikke. Ultralydsensoren sitter på port 4.",
     "Большие моторы в портах B (левый) и C (правый) качают две руки. Робот качается на месте. Он не ходит. Ультразвуковой датчик подключён к порту 4.",
     "Die großen Motoren an den Anschlüssen B (links) und C (rechts) schwingen die zwei Arme. Der Roboter schaukelt auf der Stelle. Er läuft nicht. Der Ultraschallsensor ist an Anschluss 4."),
    ("Before each start turn both red hubs by hand until their grey pins are at the bottom, as in step 34. Always use the same speed on B and C, forward or backward. Never run one motor alone. The motors may turn all the way round. One turn makes one rocking movement. This is calculated, not tested.",
     "Drei begge de røde navene for hånd før hver start, til de grå pinnene står nederst, som i trinn 34. Bruk alltid samme fart på B og C, fremover eller bakover. Kjør aldri bare én motor. Motorene kan dreie helt rundt. Én runde gir én gyngebevegelse. Dette er regnet ut, ikke prøvd.",
     "Перед каждым запуском поверните рукой обе красные ступицы так, чтобы их серые штифты были внизу, как на шаге 34. Всегда задавайте для B и C одинаковую скорость, вперёд или назад. Никогда не включайте только один мотор. Моторы могут делать полные обороты. Один оборот даёт одно качание. Это расчёт, а не испытание.",
     "Drehe vor jedem Start beide roten Naben von Hand, bis ihre grauen Stifte unten stehen, wie in Schritt 34. Nimm für B und C immer dieselbe Geschwindigkeit, vorwärts oder rückwärts. Lass nie nur einen Motor laufen. Die Motoren dürfen ganz herum drehen. Eine Umdrehung ergibt eine Schaukelbewegung. Das ist gerechnet, nicht getestet."),
    ("Use a flat, smooth floor. The hands and the rear tips move apart and together again in each turn, so one pair has to slide.",
     "Bruk et flatt og glatt gulv. Hendene og de bakre spissene går fra hverandre og sammen igjen i hver runde, så ett av parene må gli.",
     "Нужен ровный гладкий пол. При каждом обороте руки и задние концы расходятся и снова сходятся, поэтому одна пара должна скользить.",
     "Nimm einen ebenen, glatten Boden. Die Hände und die hinteren Spitzen gehen bei jeder Umdrehung auseinander und wieder zusammen, deshalb muss ein Paar rutschen."),
    KIT,
    ("To change the battery, turn the robot over. The battery comes out of the open underside.",
     "For å bytte batteri snur du roboten. Batteriet kommer ut på den åpne undersiden.",
     "Чтобы заменить батарею, переверните робота. Она вынимается с открытой нижней стороны.",
     "Zum Batteriewechsel drehst du den Roboter um. Die Batterien oder der Akku kommen an der offenen Unterseite heraus.")],
      cover=(.95, -.54, -1), front=[.15, -.12, -1], back=[-.4, -.28, 1], underside=[.2, 1, .35])
