"""Sample Lab, our own bench with a motor paddle, two sensors and a pinch lever. Static model, not built yet. +Y down, the front is +Z."""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import basis
from ownguide import Steps, apart, build

steps = Steps()
add = steps.add
# Left and right are seen from the rear, looking to the front: +X is on the right.
BASE = (-.3, -.85, -1)
REAR, LEFT, FRONT = (-.86, -.4, -1), (-.7, -.4, 1), (.7, -.42, 1)
CLIP = (.45, -.9, -.8)
STAY = 0, 0, 0
# Full beams have local holes along Y and length along Z.
along_x, along_y, flat_x = "yzx", "zxy", "Zyx"
up = "yXz"                                      # pins that stand upright
eye = -660                                      # sensor cross hole at the top of the tower, high enough for the upright arm


def p(pid, colour, x, y, z, axis="xyz"):
    return pid, colour, x, y, z, basis(axis)


def pair(pid, colour, x, y, z, axis="xyz"):
    return [p(pid, colour, s*x, y, z, axis) for s in (-1, 1)]


def pins(x, *places):
    """Black pins from outside, on both sides."""
    return [q for y, z in places for q in pair(2780, 0, x, y, z)]


def stand(y, *places):
    """Black pins that stand upright."""
    return [p(2780, 0, x, y, z, up) for x, z in places]


# Ways of the cables, from the socket to the port, and the way of the arm's front bar.
PORT_A = [(0, -71, -159), (0, -45, -172), (-14, -44, -240), (-55, -66, -290), (-98, -96, -288), (-121, -94, -262), (-123, -84, -230)]
PORT_1 = [(0, -61, 114), (0, -38, 122), (-60, -44, 135), (-105, -60, 135), (-123, -80, 110), (-123, -82, 70)]
PORT_4 = [(0, -679, 94), (0, -735, 100), (0, -745, 180), (-8, -720, 268), (-40, -580, 285), (-160, -330, 230), (-228, -200, 165), (-238, -112, 115), (-237, -82, 72)]
SWING = [(85, -320 - 260*sin(radians(a)), -100 + 260*cos(radians(a))) for a in range(2, 87, 7)]

# base
add(BASE,
    "You need sets 45544 and 45560, two 25 cm cables and one 50 cm cable. Left and right are seen from the rear. Lay three beams across: white 15L at the rear, grey 11L, white 15L in front. Their right ends are in line."
    "|Du trenger settene 45544 og 45560, to kabler på 25 cm og én på 50 cm. Venstre og høyre er sett bakfra. Legg tre bjelker på tvers: hvit 15L bakerst, grå 11L, hvit 15L foran. De høyre endene er på linje."
    "|Нужны наборы 45544 и 45560, два кабеля 25 см и один 50 см. Лево и право — если смотреть сзади. Положите поперёк три балки: белую 15L сзади, серую 11L, белую 15L спереди. Правые концы на одной линии."
    "|Du brauchst die Sets 45544 und 45560, zwei Kabel mit 25 cm und eins mit 50 cm. Links und rechts gelten von hinten gesehen. Lege drei Balken quer: weiß 15L hinten, grau 11L, weiß 15L vorn. Die rechten Enden liegen auf einer Linie.",
    (STAY, [p(32278, 15, -40, 0, z, flat_x) for z in (-200, 40)] + [p(32525, 71, 0, 0, -120, flat_x)]))
add(BASE,
    "Count from the left. Push black pins into holes 7 and 15 of both white beams and holes 3 and 11 of the grey one. Press two white 15L beams lengthwise onto the pins with holes 3, 7 and 15, counted from the rear."
    "|Tell fra venstre. Skyv svarte pinner ovenfra inn i hull 7 og 15 i begge de hvite bjelkene og hull 3 og 11 i den grå. Trykk to hvite 15L-bjelker på langs på pinnene med hull 3, 7 og 15, talt bakfra."
    "|Считайте слева. Сверху вставьте чёрные штифты в отверстия 7 и 15 обеих белых балок и 3 и 11 серой. Наденьте вдоль на штифты две белые балки 15L отверстиями 3, 7 и 15, считая сзади."
    "|Zähle von links. Stecke von oben schwarze Stifte in Loch 7 und 15 beider weißen Balken und Loch 3 und 11 des grauen. Drücke zwei weiße 15L-Balken längs mit Loch 3, 7 und 15 auf die Stifte, von hinten gezählt.",
    ((0, -60, 0), stand(-10, *((x, z) for z in (-200, -120, 40) for x in (-60, 100)))),
    ((0, -120, 0), [p(32278, 15, x, -20, -100) for x in (-60, 100)]))
add(BASE,
    "Count from the left. Push black pins into holes 2 and 4 of both white crossbars, for the EV3. Push black pins into holes 9 and 11 of the rear white crossbar and holes 5 and 7 of the grey one, for the motor."
    "|Tell fra venstre. Skyv svarte pinner inn i hull 2 og 4 i begge de hvite tverrbjelkene, til EV3-klossen. Skyv svarte pinner inn i hull 9 og 11 i den bakerste hvite tverrbjelken og hull 5 og 7 i den grå, til motoren."
    "|Считайте слева. Вставьте чёрные штифты в отверстия 2 и 4 обеих белых поперечин, для блока EV3. Вставьте чёрные штифты в отверстия 9 и 11 задней белой поперечины и 5 и 7 серой, для мотора."
    "|Zähle von links. Stecke schwarze Stifte in Loch 2 und 4 beider weißen Querbalken, für den EV3. Stecke schwarze Stifte in Loch 9 und 11 des hinteren weißen Querbalkens und Loch 5 und 7 des grauen, für den Motor.",
    ((0, -70, 0), stand(-10, *((x, z) for z in (-200, 40) for x in (-160, -120)), *((x, z) for z in (-200, -120) for x in (-20, 20)))))
bars = add(BASE,
    "Lay three more crossbars in front: grey 13L, grey 13L, grey 11L. The first lies two holes in front of the white crossbar, the others four holes further each time. The picture shows their places from left to right."
    "|Legg tre tverrbjelker til foran: grå 13L, grå 13L, grå 11L. Den første ligger to hull foran den hvite tverrbjelken, de andre fire hull lenger fram hver gang. Bildet viser plassen deres fra venstre mot høyre."
    "|Положите впереди ещё три поперечины: серую 13L, серую 13L, серую 11L. Первая лежит на два отверстия впереди белой поперечины, каждая следующая — ещё на четыре отверстия дальше. На рисунке видно их место слева направо."
    "|Lege vorn noch drei Querbalken hin: grau 13L, grau 13L, grau 11L. Der erste liegt zwei Löcher vor dem weißen Querbalken, die anderen jeweils vier Löcher weiter vorn. Das Bild zeigt ihren Platz von links nach rechts.",
    (STAY, [p(41239, 71, 80, 0, z, flat_x) for z in (80, 160)] + [p(32525, 71, 0, 0, 240, flat_x)]))
add(BASE,
    "Count from the left. Push black pins into holes 8 and 12 of the front white crossbar and holes 1 and 5 of both 13L beams. Push black pins into holes 4 and 8 of the front 11L beam. The pins form two straight rows."
    "|Tell fra venstre. Skyv svarte pinner inn i hull 8 og 12 i den fremste hvite tverrbjelken og hull 1 og 5 i begge 13L-bjelkene. Skyv svarte pinner inn i hull 4 og 8 i den fremste 11L-bjelken. Pinnene står i to rette rekker."
    "|Считайте слева. Вставьте чёрные штифты в отверстия 8 и 12 передней белой поперечины и 1 и 5 обеих балок 13L. Вставьте чёрные штифты в отверстия 4 и 8 передней балки 11L. Штифты стоят двумя прямыми рядами."
    "|Zähle von links. Stecke schwarze Stifte in Loch 8 und 12 des vorderen weißen Querbalkens und Loch 1 und 5 beider 13L-Balken. Stecke schwarze Stifte in Loch 4 und 8 des vorderen 11L-Balkens. Die Stifte stehen in zwei geraden Reihen.",
    ((0, -70, 0), stand(-10, *((x, z) for z in (40, 80, 160, 240) for x in (-40, 40)))))
add(BASE,
    "Press two white 15L beams lengthwise onto the two rows of pins. Count from the rear. Holes 4, 6, 10 and 14 go onto the pins."
    "|Trykk to hvite 15L-bjelker på langs på de to pinnerekkene. Tell bakfra. Hull 4, 6, 10 og 14 går på pinnene."
    "|Наденьте вдоль на два ряда штифтов две белые балки 15L. Считайте сзади. На штифты идут отверстия 4, 6, 10 и 14."
    "|Drücke zwei weiße 15L-Balken längs auf die zwei Stiftreihen. Zähle von hinten. Loch 4, 6, 10 und 14 kommen auf die Stifte.",
    ((0, -90, 0), [p(32278, 15, x, -20, 120) for x in (-40, 40)]))
# motor and arm
add(REAR,
    "Stand two grey 5 × 7 frames across on the four pins between the rear beams, long side down. The lower edge has three holes. Use the left one and the middle one. Push black pins into the same two holes of the upper edges."
    "|Sett to grå 5 × 7-rammer på tvers på de fire pinnene mellom de bakre bjelkene, med langsiden ned. Den nederste kanten har tre hull. Bruk det venstre og det midterste. Skyv svarte pinner inn i de samme to hullene i de øverste kantene."
    "|Поставьте поперёк на четыре штифта между задними балками две серые рамки 5 × 7 длинной стороной вниз. В нижнем крае три отверстия. Используйте левое и среднее. В такие же два отверстия верхних краёв вставьте чёрные штифты."
    "|Stelle zwei graue 5 × 7-Rahmen quer auf die vier Stifte zwischen den hinteren Balken, lange Seite unten. Die untere Kante hat drei Löcher. Nimm das linke und das mittlere. Stecke schwarze Stifte in die gleichen zwei Löcher der oberen Kanten.",
    ((0, -80, 0), [p(64179, 71, 20, -60, z, "yzx") for z in (-200, -120)]), ((0, -140, 0), stand(-110, *((x, z) for z in (-200, -120) for x in (-20, 20)))))
motor = add((-.6, .55, -1),
    "Take the large motor. Plug a 25 cm cable into it from below. Hold the motor upright, the red hub on top, the side with two forks to the front."
    "|Ta den store motoren. Sett en kabel på 25 cm inn i den nedenfra. Hold motoren loddrett med det røde navet øverst og siden med to gafler fremover."
    "|Возьмите большой мотор. Снизу вставьте в него кабель 25 см. Держите мотор вертикально, красной ступицей вверх, стороной с двумя вилками вперёд."
    "|Nimm den großen Motor. Stecke von unten ein 25-cm-Kabel hinein. Halte den Motor senkrecht, die rote Nabe oben, die Seite mit zwei Gabeln nach vorn.",
    (STAY, [p(95658, 15, 0, -320, -100, "xzY")]), show=[], arrows=[[(0, 20, -159), (0, -71, -159)]])
add(REAR,
    "Lead the free end of the cable down between the two frames and out to the rear through the rear frame. Press the motor onto the four pins with the outer holes of both lower rows."
    "|Før den ledige enden av kabelen ned mellom de to rammene og ut bak gjennom den bakre rammen. Trykk motoren på de fire pinnene med de ytterste hullene i begge de nederste radene."
    "|Проведите свободный конец кабеля вниз между двумя рамками и назад через заднюю рамку. Наденьте мотор на четыре штифта крайними отверстиями обоих нижних рядов."
    "|Führe das freie Ende des Kabels zwischen den zwei Rahmen nach unten und durch den hinteren Rahmen nach hinten hinaus. Drücke den Motor mit den äußeren Löchern beider unteren Reihen auf die vier Stifte.",
    carry=[((0, -100, 0), motor)], arrows=[[(0, -173, -159), (0, -120, -159), (2, -75, -168), (10, -52, -215), (24, -50, -300)]])
hub = add(FRONT,
    "Turn the red hub until two round holes are level with the cross. Hold a red 3L beam on each side. Push long blue pins, long end first, through its end holes into the two round holes. Each pin sticks out 1L."
    "|Drei det røde navet til to runde hull er i høyde med krysset. Hold en rød 3L-bjelke på hver side. Skyv lange blå pinner, den lange enden først, gjennom endehullene og inn i de to runde hullene. Hver pinne stikker ut 1L."
    "|Поверните красную ступицу так, чтобы два круглых отверстия были на одной высоте с крестом. С каждой стороны держите красную балку 3L. Вставьте длинные синие штифты длинным концом вперёд через её крайние отверстия в два круглых отверстия. Каждый штифт выступает на 1L."
    "|Drehe die rote Nabe, bis zwei runde Löcher auf der Höhe des Kreuzes sind. Halte auf jeder Seite einen roten 3L-Balken. Schiebe lange blaue Stifte mit dem langen Ende voran durch seine Endlöcher in die zwei runden Löcher. Jeder Stift steht 1L heraus.",
    *apart((130, 0, 0), [p(6558, 1, d*40, -320, z, "XyZ" if d > 0 else "xyz") for d in (-1, 1) for z in (-120, -80)]),
    *apart((50, 0, 0), [p(32523, 4, d*40, -320, -100, "Yxz") for d in (-1, 1)]), zoom=130)
frame = add((.6, -.6, 1),
    "Take a grey 5 × 7 frame. The outer face of each long side has three holes. Push black pins from outside into the first and the last."
    "|Ta en grå 5 × 7-ramme. Yttersiden av hver langside har tre hull. Skyv svarte pinner utenfra inn i det første og det siste."
    "|Возьмите серую рамку 5 × 7. Снаружи на каждой длинной стороне три отверстия. Снаружи вставьте чёрные штифты в первое и последнее."
    "|Nimm einen grauen 5 × 7-Rahmen. Die Außenfläche jeder langen Seite hat drei Löcher. Stecke von außen schwarze Stifte in das erste und das letzte.",
    (STAY, [p(64179, 71, 0, -320, 100)]), *apart((60, 0, 0), pins(50, (-320, 60), (-320, 140))), show=[])
arm = add(FRONT,
    "Hold the frame level in front of the red hub. Press a white 15L beam on from each side. Counted from the rear, holes 1 and 3 go onto the blue pins, holes 10 and 14 onto the frame pins. This is the arm."
    "|Hold rammen vannrett foran det røde navet. Trykk på en hvit 15L-bjelke fra hver side. Talt bakfra går hull 1 og 3 på de blå pinnene, hull 10 og 14 på pinnene i rammen. Dette er armen."
    "|Держите рамку горизонтально перед красной ступицей. С каждой стороны наденьте белую балку 15L. Считая сзади, отверстия 1 и 3 идут на синие штифты, отверстия 10 и 14 — на штифты рамки. Это рычаг."
    "|Halte den Rahmen waagerecht vor die rote Nabe. Drücke von jeder Seite einen weißen 15L-Balken auf. Von hinten gezählt kommen Loch 1 und 3 auf die blauen Stifte, Loch 10 und 14 auf die Stifte des Rahmens. Das ist der Arm.",
    *apart((90, 0, 0), [p(32278, 15, d*60, -320, 20, "Yxz") for d in (-1, 1)]), carry=[(STAY, frame)], zoom=150)
shaft = add((1, -.35, -.35),
    "Push a black 8L axle through hole 2 of both white beams and through the hub. Slide a yellow half bush onto each end, tight against the beams."
    "|Skyv en svart 8L-aksel gjennom hull 2 i begge de hvite bjelkene og gjennom navet. Skyv en gul halvbøssing på hver ende, helt inn mot bjelkene."
    "|Вставьте чёрную ось 8L через отверстие 2 обеих белых балок и через ступицу. На каждый конец наденьте жёлтую полувтулку вплотную к балке."
    "|Schiebe eine schwarze 8L-Achse durch Loch 2 beider weißen Balken und durch die Nabe. Schiebe auf jedes Ende eine gelbe Halbbuchse, dicht an den Balken.",
    ((180, 0, 0), [p(3707, 0, 0, -320, -100)]), ((265, 0, 0), [p("32123a", 14, 75, -320, -100, "Zyx")]),
    ((-70, 0, 0), [p("32123a", 14, -75, -320, -100, "Zyx")]), zoom=130)
# touch sensor and tower
touch = add((.75, -.4, 1),
    "Build the button unit on the table. Push the short end of a long blue pin into hole 3 of a grey 7L beam, counted from the bottom. Slide the lower hole of the touch sensor onto it, red button up."
    "|Bygg knappdelen på bordet. Skyv kortenden av en lang blå pinne inn i hull 3 i en grå 7L-bjelke, talt nedenfra. Skyv det nederste hullet i trykksensoren på den, med den røde knappen opp."
    "|Соберите на столе узел с кнопкой. Вставьте короткий конец длинного синего штифта в отверстие 3 серой балки 7L, считая снизу. Наденьте на него нижнее отверстие датчика касания, красной кнопкой вверх."
    "|Baue den Teil mit dem Knopf auf dem Tisch. Stecke das kurze Ende eines langen blauen Stifts in Loch 3 eines grauen 7L-Balkens, von unten gezählt. Schiebe das untere Loch des Berührungssensors darauf, der rote Knopf zeigt nach oben.",
    (STAY, [p(32524, 71, -20, -100, 160, along_y)]), ((60, 0, 0), [p(6558, 1, 0, -80, 160)]), ((160, 0, 0), [p(95648, 15, 0, -100, 160, "Xzy")]), show=[])
touch += add((.75, -.4, 1),
    "Press a second grey 7L beam onto the blue pin, level with the first one. Push a grey 3L axle through the middle holes of both beams and the sensor."
    "|Trykk en grå 7L-bjelke til på den blå pinnen, i høyde med den første. Skyv en grå 3L-aksel gjennom midthullene i begge bjelkene og sensoren."
    "|Наденьте на синий штифт вторую серую балку 7L вровень с первой. Вставьте серую ось 3L через средние отверстия обеих балок и датчик."
    "|Drücke einen zweiten grauen 7L-Balken auf den blauen Stift, auf gleicher Höhe wie der erste. Schiebe eine graue 3L-Achse durch die Mittellöcher beider Balken und den Sensor.",
    ((60, 0, 0), [p(32524, 71, 20, -100, 160, along_y)]), ((145, 0, 0), [p(4519, 71, 0, -100, 160)]), show=touch)
touch += add((.75, -.4, 1),
    "Plug a 25 cm cable into the touch sensor. Push black pins from outside into the first and the last hole of both 7L beams."
    "|Sett en kabel på 25 cm i trykksensoren. Skyv svarte pinner utenfra inn i det første og det siste hullet i begge 7L-bjelkene."
    "|Подключите к датчику касания кабель 25 см. Снаружи вставьте чёрные штифты в первое и последнее отверстия обеих балок 7L."
    "|Stecke ein 25-cm-Kabel in den Berührungssensor. Stecke von außen schwarze Stifte in das erste und das letzte Loch beider 7L-Balken.",
    *apart((60, 0, 0), pins(30, (-160, 160), (-40, 160))), show=touch)
posts = add((.75, -.4, 1),
    "Take two white 15L beams and hold them upright. Push black pins from outside into holes 2 and 4 from the bottom. These are the posts of the tower."
    "|Ta to hvite 15L-bjelker og hold dem loddrett. Skyv svarte pinner utenfra inn i hull 2 og 4 nedenfra. Dette er stolpene i tårnet."
    "|Возьмите две белые балки 15L и держите их вертикально. Снаружи вставьте чёрные штифты в отверстия 2 и 4 снизу. Это стойки башни."
    "|Nimm zwei weiße 15L-Balken und halte sie senkrecht. Stecke von außen schwarze Stifte in Loch 2 und 4 von unten. Das sind die Pfosten des Turms.",
    *apart((60, 0, 0), pair(32278, 15, 20, -240, 240, along_y)), *apart((120, 0, 0), pins(30, (-160, 240), (-120, 240))), show=[])
foot = touch + posts + add((-1, -.3, .75),
    "Hold the posts in front of the touch sensor. Press an upright grey 5 × 7 frame on from each side. At the rear, its first and last hole go onto the 7L beams. At the front, its two upper holes go onto the posts."
    "|Hold stolpene foran trykksensoren. Trykk på en stående grå 5 × 7-ramme fra hver side. Det første og det siste hullet bak går på 7L-bjelkene. De to øverste hullene foran går på stolpene."
    "|Держите стойки перед датчиком касания. С каждой стороны наденьте вертикально серую рамку 5 × 7. Сзади первое и последнее отверстия идут на балки 7L. Спереди два верхних отверстия идут на стойки."
    "|Halte die Pfosten vor den Berührungssensor. Drücke von jeder Seite einen stehenden grauen 5 × 7-Rahmen auf. Hinten kommen das erste und das letzte Loch auf die 7L-Balken. Vorn kommen die zwei oberen Löcher auf die Pfosten.",
    *apart((110, 0, 0), pair(64179, 71, 40, -100, 200, along_y)), show=[], carry=[(STAY, touch + posts)])
add((-.75, -.5, 1),
    "On the two front beams of the base, count from the rear. Push black pins from above into holes 11 and 13 of both."
    "|Tell bakfra på de to fremste bjelkene i bunnen. Skyv svarte pinner ovenfra inn i hull 11 og 13 i begge."
    "|На двух передних балках основания считайте сзади. Сверху вставьте в обе чёрные штифты в отверстия 11 и 13."
    "|Zähle an den zwei vorderen Balken der Grundplatte von hinten. Stecke von oben in beide schwarze Stifte in Loch 11 und 13.",
    ((0, -60, 0), stand(-30, *((x, z) for z in (180, 220) for x in (-40, 40)))), show=[i for i in range(foot[0])], zoom=230)
add((-.75, -.5, 1),
    "Move the foot of the tower in under the arm from the front. Set it onto the pins with the two outer holes under each frame. The red button is now under the arm."
    "|Før foten av tårnet inn under armen forfra. Sett den på pinnene med de to ytterste hullene under hver ramme. Den røde knappen er nå under armen."
    "|Введите основание башни спереди под рычаг. Поставьте его на штифты двумя крайними отверстиями снизу каждой рамки. Красная кнопка теперь под рычагом."
    "|Bewege den Fuß des Turms von vorn unter den Arm. Setze ihn mit den zwei äußeren Löchern unter jedem Rahmen auf die Stifte. Der rote Knopf ist jetzt unter dem Arm.",
    carry=[((0, -25, 230), foot, True)], arrows=[[(x, -60, 395), (x, -60, 270), (x, -56, 225), (x, -42, 220)] for x in (-40, 40)])
upper = add((.75, -.4, 1),
    "Build the upper posts on the table. Hold two white 15L beams upright. Push black pins from outside into holes 1 and 3 from the bottom. Press a grey 7L beam onto each pair with its top hole and hole 5 from the bottom."
    "|Bygg de øvre stolpene på bordet. Hold to hvite 15L-bjelker loddrett. Skyv svarte pinner utenfra inn i hull 1 og 3 nedenfra. Trykk en grå 7L-bjelke på hvert par med det øverste hullet og hull 5 nedenfra."
    "|Соберите на столе верхние стойки. Держите две белые балки 15L вертикально. Снаружи вставьте чёрные штифты в отверстия 1 и 3 снизу. На каждую пару наденьте серую балку 7L верхним отверстием и отверстием 5 снизу."
    "|Baue die oberen Pfosten auf dem Tisch. Halte zwei weiße 15L-Balken senkrecht. Stecke von außen schwarze Stifte in Loch 1 und 3 von unten. Drücke auf jedes Paar einen grauen 7L-Balken mit dem obersten Loch und Loch 5 von unten.",
    *apart((60, 0, 0), pair(32278, 15, 20, -540, 240, along_y)), *apart((120, 0, 0), pins(30, (-440, 240), (-400, 240))),
    *apart((180, 0, 0), pair(32524, 71, 40, -380, 240, along_y)), show=[])
add((-.75, -.4, 1),
    "Count from the top. Push black pins from outside into holes 1 and 3 of both lower posts. Press on the upper posts from outside with holes 2 and 4 of their 7L beams, counted from the bottom. The white beams meet end to end."
    "|Tell ovenfra. Skyv svarte pinner utenfra inn i hull 1 og 3 i begge de nedre stolpene. Trykk på de øvre stolpene utenfra med hull 2 og 4 i 7L-bjelkene, talt nedenfra. De hvite bjelkene står ende mot ende."
    "|Считайте сверху. Снаружи вставьте чёрные штифты в отверстия 1 и 3 обеих нижних стоек. Снаружи наденьте верхние стойки отверстиями 2 и 4 их балок 7L, считая снизу. Белые балки стоят встык."
    "|Zähle von oben. Stecke von außen schwarze Stifte in Loch 1 und 3 beider unteren Pfosten. Drücke die oberen Pfosten von außen mit Loch 2 und 4 ihrer 7L-Balken auf, von unten gezählt. Die weißen Balken stehen Ende an Ende.",
    *apart((60, 0, 0), pins(30, (-380, 240), (-340, 240))), carry=steps.aside((130, 0, 0), upper), zoom=170)
head = add((.9, -.35, .9),
    "Build the sensor head on the table. Push the short end of a long blue pin into the short arm of a white L beam, in the hole next to the corner. Slide on the ultrasonic sensor, eyes down."
    "|Bygg sensorhodet på bordet. Skyv kortenden av en lang blå pinne inn i den korte armen på en hvit L-bjelke, i hullet ved siden av hjørnet. Skyv på ultralydsensoren med øynene ned."
    "|Соберите головку датчика на столе. Вставьте короткий конец длинного синего штифта в короткое плечо белой угловой балки, в отверстие рядом с углом. Наденьте на него ультразвуковой датчик глазами вниз."
    "|Baue den Sensorkopf auf dem Tisch. Stecke das kurze Ende eines langen blauen Stifts in den kurzen Arm eines weißen Winkelbalkens, in das Loch neben der Ecke. Schiebe den Ultraschallsensor darauf, die Augen nach unten.",
    (STAY, [p(32526, 15, -20, eye, 220, "YXZ")]), ((60, 0, 0), [p(6558, 1, 0, eye-20, 140)]), ((160, 0, 0), [p(95652, 15, 0, eye, 140, "xzY")]), show=[])
head += add((.9, -.35, .9),
    "Press a second white L beam onto the blue pin, turned the same way as the first one. Push a grey 3L axle through both corner holes and the sensor."
    "|Trykk en hvit L-bjelke til på den blå pinnen, vendt samme vei som den første. Skyv en grå 3L-aksel gjennom begge hjørnehullene og sensoren."
    "|Наденьте на синий штифт вторую белую угловую балку, повёрнутую так же, как первая. Вставьте серую ось 3L через оба угловых отверстия и датчик."
    "|Drücke einen zweiten weißen Winkelbalken auf den blauen Stift, genauso gedreht wie der erste. Schiebe eine graue 3L-Achse durch beide Ecklöcher und den Sensor.",
    ((90, 0, 0), [p(32526, 15, 20, eye, 220, "YXZ")]), ((180, 0, 0), [p(4519, 71, 0, eye, 140)]), show=head)
cheeks = add((.75, -.35, 1),
    "Take two more white L beams, one for each side of the tower. Push black pins from inside into holes 3 and 5 of the long arms, counted from the corner."
    "|Ta to hvite L-bjelker til, én til hver side av tårnet. Skyv svarte pinner innenfra inn i hull 3 og 5 i de lange armene, talt fra hjørnet."
    "|Возьмите ещё две белые угловые балки, по одной для каждой стороны башни. Изнутри вставьте чёрные штифты в отверстия 3 и 5 длинных плеч, считая от угла."
    "|Nimm zwei weitere weiße Winkelbalken, einen für jede Seite des Turms. Stecke von innen schwarze Stifte in Loch 3 und 5 der langen Arme, von der Ecke gezählt.",
    *apart((130, 0, 0), pair(32526, 15, 40, eye, 160, "yXz")), *apart((60, 0, 0), pins(30, (eye, 160), (eye, 200))), show=[])
add((-.75, -.4, 1),
    "Push black pins from outside into holes 2 and 4 of both tower posts, counted from the top."
    "|Skyv svarte pinner utenfra inn i hull 2 og 4 i begge tårnstolpene, talt ovenfra."
    "|Снаружи вставьте чёрные штифты в отверстия 2 и 4 обеих стоек башни, считая сверху."
    "|Stecke von außen schwarze Stifte in Loch 2 und 4 beider Turmpfosten, von oben gezählt.",
    *apart((60, 0, 0), pins(30, (eye, 240), (eye+40, 240))), show=[i for i in range(head[0])], zoom=150)
add((-.75, -.4, 1),
    "Hold the sensor head behind the tower. From each side, press on a white L beam, its short arm down. Its two pins go into holes 2 and 4 of the head beams, counted from the sensor."
    "|Hold sensorhodet bak tårnet. Trykk på en hvit L-bjelke fra hver side med den korte armen ned. De to pinnene går i hull 2 og 4 i bjelkene på hodet, talt fra sensoren."
    "|Держите головку датчика позади башни. С каждой стороны наденьте белую угловую балку коротким плечом вниз. Её два штифта входят в отверстия 2 и 4 балок головки, считая от датчика."
    "|Halte den Sensorkopf hinter den Turm. Drücke von jeder Seite einen weißen Winkelbalken auf, der kurze Arm zeigt nach unten. Seine zwei Stifte kommen in Loch 2 und 4 der Balken am Kopf, vom Sensor aus gezählt.",
    carry=[(STAY, head), *steps.aside((110, 0, 0), cheeks)], zoom=50)
# pinch lever
clip = add(CLIP,
    "Build the clip on the two grey 13L beams. Count from the right. Push black pins into hole 6 of both and hole 2 of the rear one. Push a long blue pin, short end first, into hole 2 of the front one."
    "|Bygg klemmen på de to grå 13L-bjelkene. Tell fra høyre. Skyv svarte pinner inn i hull 6 i begge og hull 2 i den bakre. Skyv en lang blå pinne, kortenden først, inn i hull 2 i den fremre."
    "|Соберите зажим на двух серых балках 13L. Считайте справа. Вставьте чёрные штифты в отверстие 6 обеих и отверстие 2 задней. Вставьте длинный синий штифт коротким концом вперёд в отверстие 2 передней."
    "|Baue die Klemme auf den zwei grauen 13L-Balken. Zähle von rechts. Stecke schwarze Stifte in Loch 6 von beiden und Loch 2 des hinteren. Stecke einen langen blauen Stift mit dem kurzen Ende voran in Loch 2 des vorderen.",
    ((0, -60, 0), stand(-10, (100, 80), (100, 160), (180, 80)) + [p(6558, 1, 180, -20, 160, "Yxz")]), zoom=110)
clip += add(CLIP,
    "Press two grey 5L beams lengthwise onto the pins with their end holes. The blue pin sticks out on top."
    "|Trykk to grå 5L-bjelker på langs på pinnene med endehullene. Den blå pinnen stikker opp."
    "|Наденьте вдоль на штифты две серые балки 5L крайними отверстиями. Синий штифт выступает сверху."
    "|Drücke zwei graue 5L-Balken längs mit den Endlöchern auf die Stifte. Der blaue Stift steht oben heraus.",
    ((0, -60, 0), [p(32316, 71, x, -20, 120) for x in (100, 180)]), zoom=110)
add(CLIP,
    "Count both 5L beams from the rear. Push black pins into hole 2 of both and hole 4 of the left one. Press a grey 7L beam across onto the two pins in holes 2, with its holes 1 and 5 from the left."
    "|Tell hullene i begge 5L-bjelkene bakfra. Skyv svarte pinner inn i hull 2 i begge og hull 4 i den venstre. Trykk en grå 7L-bjelke på tvers på de to pinnene i hull 2, med hull 1 og 5 fra venstre."
    "|Считайте отверстия обеих балок 5L сзади. Вставьте чёрные штифты в отверстие 2 обеих и отверстие 4 левой. На два штифта в отверстиях 2 наденьте поперёк серую балку 7L отверстиями 1 и 5, считая слева."
    "|Zähle die Löcher beider 5L-Balken von hinten. Stecke schwarze Stifte in Loch 2 von beiden und Loch 4 des linken. Drücke auf die zwei Stifte in Loch 2 quer einen grauen 7L-Balken, mit Loch 1 und 5 von links.",
    ((0, -60, 0), stand(-30, (100, 100), (180, 100), (100, 140))), ((0, -120, 0), [p(32524, 71, 160, -40, 100, flat_x)]), zoom=110)
lever = add(CLIP,
    "Build the lever on the table. Take a grey 9L beam and count from the left. Push black pins from above into holes 7 and 9. Press a red 3L beam onto them as a grip."
    "|Bygg spaken på bordet. Ta en grå 9L-bjelke og tell fra venstre. Skyv svarte pinner ovenfra inn i hull 7 og 9. Trykk en rød 3L-bjelke på dem som håndtak."
    "|Соберите рычажок на столе. Возьмите серую балку 9L и считайте слева. Сверху вставьте чёрные штифты в отверстия 7 и 9. Наденьте на них как ручку красную балку 3L."
    "|Baue den Hebel auf dem Tisch. Nimm einen grauen 9L-Balken und zähle von links. Stecke von oben schwarze Stifte in Loch 7 und 9. Drücke als Griff einen roten 3L-Balken darauf.",
    (STAY, [p(40490, 71, 180, -40, 140, flat_x)]), ((0, -60, 0), [p(2780, 0, x, -50, 140, up) for x in (220, 260)]),
    ((0, -110, 0), [p(32523, 4, 240, -60, 140, flat_x)]), show=[])
add(CLIP,
    "Press hole 1 of the lever onto the free black pin. Push the grip to the rear to close the clip. On the way back, the blue pin stops the lever."
    "|Trykk hull 1 i spaken på den ledige svarte pinnen. Skyv håndtaket bakover for å lukke klemmen. På vei tilbake stopper den blå pinnen spaken."
    "|Наденьте отверстие 1 рычажка на свободный чёрный штифт. Нажмите ручку назад, чтобы закрыть зажим. На обратном пути рычажок остановит синий штифт."
    "|Drücke Loch 1 des Hebels auf den freien schwarzen Stift. Schiebe den Griff nach hinten, um die Klemme zu schließen. Auf dem Rückweg hält der blaue Stift den Hebel an.",
    carry=[((0, -80, 0), lever)], zoom=110)
brick = add((-.8, -.6, .8),
    "Put the battery into the EV3. Turn the screen up and ports 1–4 to the front. Press the EV3 onto the four free pins beside the motor. They go into the outer holes of the three-hole rows next to the motor."
    "|Sett batteriet i EV3-klossen. Snu skjermen opp og port 1–4 fremover. Trykk EV3-klossen på de fire ledige pinnene ved siden av motoren. De går i de ytterste hullene i radene med tre hull nærmest motoren."
    "|Вставьте батарею в блок EV3. Поверните его экраном вверх, портами 1–4 вперёд. Наденьте блок EV3 на четыре свободных штифта рядом с мотором. Они входят в крайние отверстия ближних к мотору рядов по три отверстия."
    "|Setze die Batterien oder den Akku in den EV3. Drehe das Display nach oben und die Anschlüsse 1–4 nach vorn. Drücke den EV3 auf die vier freien Stifte neben dem Motor. Sie kommen in die äußeren Löcher der Dreierreihen neben dem Motor.",
    ((0, -140, 0), [p("95646c01", 15, -180, -100, -80, "XyZ")]))
add((-.3, -.4, -1),
    "Look from the rear. Plug the cable of the large motor into port A. Lay its spare length flat under the motor."
    "|Se bakfra. Sett kabelen fra den store motoren i port A. Legg det som er til overs, flatt under motoren."
    "|Смотрите сзади. Вставьте кабель большого мотора в порт A. Лишнюю длину уложите плашмя под мотором."
    "|Schau von hinten. Stecke das Kabel des großen Motors in Anschluss A. Lege die übrige Länge flach unter den Motor.",
    carry=[(STAY, [motor[0], *brick])], arrows=[PORT_A], zoom=20)
add((-.45, -.45, 1),
    "Look from the front. Plug the cable of the touch sensor into port 1."
    "|Se forfra. Sett kabelen fra trykksensoren i port 1."
    "|Смотрите спереди. Вставьте кабель датчика касания в порт 1."
    "|Schau von vorn. Stecke das Kabel des Berührungssensors in Anschluss 1.",
    carry=[(STAY, [touch[2], *brick])], arrows=[PORT_1], zoom=40)
add((.22, -.42, 1),
    "Plug the 50 cm cable into the top of the ultrasonic sensor. Lead it over the top of the tower and down in front of it. Plug it into port 4. No cable may touch the arm."
    "|Sett kabelen på 50 cm inn øverst i ultralydsensoren. Før den over toppen av tårnet og ned foran det. Sett den i port 4. Ingen kabel må komme borti armen."
    "|Вставьте кабель 50 см сверху в ультразвуковой датчик. Проведите его через верх башни и вниз перед ней. Вставьте его в порт 4. Кабели не должны касаться рычага."
    "|Stecke das 50-cm-Kabel oben in den Ultraschallsensor. Führe es über die Spitze des Turms und vor ihm nach unten. Stecke es in Anschluss 4. Kein Kabel darf den Arm berühren.",
    carry=[(STAY, [head[2], *brick])], arrows=[PORT_4])
add((1, -.35, .35),
    "Swing the arm up by hand until it stands upright. The ultrasonic sensor now looks straight down onto the button. Swing the arm down again until it presses the button."
    "|Sving armen opp for hånd til den står loddrett. Nå ser ultralydsensoren rett ned på knappen. Sving armen ned igjen til den trykker på knappen."
    "|Поднимите рычаг рукой, чтобы он встал вертикально. Теперь ультразвуковой датчик смотрит прямо вниз на кнопку. Снова опустите рычаг, чтобы он нажал кнопку."
    "|Schwenke den Arm von Hand nach oben, bis er senkrecht steht. Jetzt schaut der Ultraschallsensor gerade nach unten auf den Knopf. Schwenke den Arm wieder nach unten, bis er den Knopf drückt.",
    carry=[(STAY, [*hub, *frame, *arm, *shaft, touch[2], head[2]])], arrows=[SWING])

build(__file__, "Sample Lab", steps, "25 cm × 2, 50 cm × 1",
      [("A small bench for measuring soft things such as a sponge, a foam ball or a balloon. The motor arm presses on the sample from above. The button below tells when the sample is pressed. When the arm stands upright, the ultrasonic sensor looks straight down onto the sample. The clip on the right pinches the neck of a balloon.",
        "En liten benk for å måle myke ting som en svamp, en skumball eller en ballong. Motorarmen trykker på prøven ovenfra. Knappen under sier fra når prøven blir trykket. Når armen står loddrett, ser ultralydsensoren rett ned på prøven. Klemmen til høyre klemmer sammen halsen på en ballong.",
        "Маленький стенд для измерения мягких вещей: губки, поролонового мячика или воздушного шарика. Рычаг мотора давит на образец сверху. Кнопка внизу сообщает, что образец прижат. Когда рычаг стоит вертикально, ультразвуковой датчик смотрит прямо вниз на образец. Зажим справа сжимает горлышко шарика.",
        "Ein kleiner Messtisch für weiche Dinge wie einen Schwamm, einen Schaumstoffball oder einen Luftballon. Der Motorarm drückt von oben auf die Probe. Der Knopf darunter meldet, wenn die Probe gedrückt wird. Wenn der Arm senkrecht steht, schaut der Ultraschallsensor gerade nach unten auf die Probe. Die Klemme rechts drückt den Hals eines Luftballons zu."),
       ("Cables: 2 × 25 cm, large motor to port A and touch sensor to port 1. 1 × 50 cm, ultrasonic sensor to port 4.",
        "Kabler: 2 × 25 cm, stor motor til port A og trykksensor til port 1. 1 × 50 cm, ultralydsensor til port 4.",
        "Кабели: 2 × 25 см, большой мотор в порт A и датчик касания в порт 1. 1 × 50 см, ультразвуковой датчик в порт 4.",
        "Kabel: 2 × 25 cm, großer Motor an Anschluss A und Berührungssensor an Anschluss 1. 1 × 50 cm, Ultraschallsensor an Anschluss 4."),
       ("A positive speed on motor A lowers the arm, a negative speed raises it. First without a sample: hold the arm level by hand and start the program. Lower the arm with speed 5 until the button is pressed, and set the angle to 0. Raise it by 120°. It now stands upright. Never raise it by more than 140°.",
        "Positiv fart på motor A senker armen, negativ fart løfter den. Først uten prøve: Hold armen vannrett for hånd og start programmet. Senk armen med fart 5 til knappen er trykket, og sett vinkelen til 0. Løft den 120°. Nå står den loddrett. Løft den aldri mer enn 140°.",
        "Положительная скорость мотора A опускает рычаг, отрицательная поднимает. Сначала без образца: держите рычаг рукой горизонтально и запустите программу. Опускайте рычаг со скоростью 5, пока не нажмётся кнопка, и обнулите угол. Поднимите его на 120°. Теперь он стоит вертикально. Никогда не поднимайте его больше чем на 140°.",
        "Eine positive Geschwindigkeit an Motor A senkt den Arm, eine negative hebt ihn. Zuerst ohne Probe: Halte den Arm von Hand waagerecht und starte das Programm. Senke den Arm mit Geschwindigkeit 5, bis der Knopf gedrückt ist, und setze den Winkel auf 0. Hebe ihn um 120°. Jetzt steht er senkrecht. Hebe ihn nie um mehr als 140°."),
       ("Measuring with the arm: lay a sample up to 6 cm high on the button. Lower the arm until the button is pressed. Each degree less than the first time means about 1.7 mm of height.",
        "Måle med armen: Legg en prøve på opptil 6 cm på knappen. Senk armen til knappen er trykket. Hver grad mindre enn første gang betyr omtrent 1,7 mm høyde.",
        "Измерение рычагом: положите на кнопку образец высотой до 6 см. Опускайте рычаг, пока не нажмётся кнопка. Каждый градус меньше, чем в первый раз, — это примерно 1,7 мм высоты.",
        "Messen mit dem Arm: Lege eine bis zu 6 cm hohe Probe auf den Knopf. Senke den Arm, bis der Knopf gedrückt ist. Jedes Grad weniger als beim ersten Mal bedeutet etwa 1,7 mm Höhe."),
       ("Measuring with the ultrasonic sensor: the arm must stand upright, otherwise the sensor sees the arm. Without a sample it reads about 16 cm, above a balloon 6 cm high about 10 cm. Let air out with the clip and watch how the distance grows.",
        "Måle med ultralydsensoren: Armen må stå loddrett, ellers ser sensoren armen. Uten prøve viser den omtrent 16 cm, over en ballong på 6 cm omtrent 10 cm. Slipp ut luft med klemmen og se hvordan avstanden øker.",
        "Измерение ультразвуковым датчиком: рычаг должен стоять вертикально, иначе датчик видит рычаг. Без образца он показывает около 16 см, над шариком высотой 6 см — около 10 см. Выпускайте воздух зажимом и смотрите, как растёт расстояние.",
        "Messen mit dem Ultraschallsensor: Der Arm muss senkrecht stehen, sonst sieht der Sensor den Arm. Ohne Probe zeigt er etwa 16 cm, über einem 6 cm hohen Luftballon etwa 10 cm. Lass mit der Klemme Luft heraus und beobachte, wie der Abstand wächst."),
       ("The rechargeable battery and the cover for six AA cells both fit. To change the battery, lift the EV3 off its four pins.",
        "Både det oppladbare batteriet og lokket for seks AA-batterier passer. Løft EV3-klossen av de fire pinnene når du skal bytte batteri.",
        "Подходят и аккумулятор, и крышка для шести батареек AA. Чтобы сменить батарею, снимите блок EV3 с четырёх штифтов.",
        "Der Akku und der Deckel für sechs AA-Batterien passen beide. Hebe den EV3 zum Batteriewechsel von den vier Stiften ab.")],
      sets="45544 + 45560", cover=(.82, -.36, .85), front=(.12, -.15, 1), back=(.3, -.25, -1), underside=(.4, 1, -.55))
