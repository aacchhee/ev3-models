"""Frame Clock, our own clock with two motors and an open dial. Static model, not built yet. +Y down, the front is -Z."""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import basis
from ownguide import Steps, build

steps = Steps()
add = steps.add
# Seen from the front, +X is on the right.
FRONT, RIGHT = (.42, -.38, -1), (1, -.5, -.6)
STAY = 0, 0, 0
REAR_LEFT = (-.6, -.45, 1)
# Ways of the cables from the motors to the ports, and the way the hands turn.
PORT_B = [(-59, 249, -80), (-60, 280, -74), (-68, 292, -30), (-72, 290, 60), (-72, 280, 125), (-60, 245, 165), (-20, 200, 185), (30, 182, 180), (51, 196, 166), (51, 230, 157)]
PORT_C = [(-59, 249, 80), (-57, 266, 88), (-50, 262, 118), (-42, 225, 150), (-20, 175, 185), (30, 152, 190), (70, 158, 185), (79, 192, 166), (79, 230, 157)]
TURN = [(128*sin(radians(a)), -128*cos(radians(a)), -20) for a in range(15, 76, 10)]


def p(pid, colour, x, y, z, axis="xyz"):
    return pid, colour, x, y, z, basis(axis)


def into(*places):
    """Arrows from a pulled link to the cross holes of the dial."""
    return [[(x, y, -88), (x, y, -12)] for x, y in places]


base = add(RIGHT,
    "Take two grey 5L beams. Push a black pin from above into both end holes of each beam."
    "|Ta to grå 5L-bjelker. Skyv en svart pinne ovenfra inn i begge endehullene i hver bjelke."
    "|Возьмите две серые балки 5L. Сверху вставьте по чёрному штифту в оба крайних отверстия каждой балки."
    "|Nimm zwei graue 5L-Balken. Stecke von oben je einen schwarzen Stift in beide Endlöcher jedes Balkens.",
    (STAY, [p(32316, 71, -60, 320, z, "Zyx") for z in (-80, 80)]), ((0, -60, 0), [p(2780, 0, x, 310, z, "yXz") for z in (-80, 80) for x in (-100, -20)]))
base += add(RIGHT,
    "Stand two grey 5 × 11 frames on the pins with the long side down. Use the second hole from each end of the lower edge."
    "|Sett to grå 5 × 11-rammer på pinnene med langsiden ned. Bruk det andre hullet fra hver ende i den nederste kanten."
    "|Поставьте на штифты длинной стороной вниз две серые рамки 5 × 11. Используйте второе отверстие от каждого конца нижнего края."
    "|Stelle zwei graue 5 × 11-Rahmen mit der langen Seite nach unten auf die Stifte. Nimm an der unteren Kante das zweite Loch von jedem Ende.",
    ((0, -80, 0), [p(64178, 71, x, 260, 0, "yXz") for x in (-100, -20)]))
brick = add((.5, 1, -.7),
    "Put the battery into the EV3 and turn it upside down. Push a black pin into the outermost hole at each of the four corners."
    "|Sett batteriet i EV3-klossen og snu den opp ned. Skyv en svart pinne inn i det ytterste hullet i hvert av de fire hjørnene."
    "|Вставьте батарею в блок EV3 и переверните его. В крайнее отверстие у каждого из четырёх углов вставьте чёрный штифт."
    "|Setze die Batterien oder den Akku in den EV3 und drehe ihn um. Stecke in das äußerste Loch an jeder der vier Ecken einen schwarzen Stift.",
    (STAY, [p("95646c01", 15, 80, 220, 0)]), ((0, 60, 0), [p(2780, 0, x, 310, z, "yXz") for z in (-120, 120) for x in (20, 140)]), show=[], up=(0, 1, 0))
brick += add((-.5, 1, -.7),
    "Press a white 15L beam across the two pins near ports 1–4 and another one near ports A–D. Use holes 1 and 7. The long ends point to the side with the USB socket."
    "|Trykk en hvit 15L-bjelke på tvers over de to pinnene ved port 1–4 og en til ved port A–D. Bruk hull 1 og 7. De lange endene peker mot siden med USB-kontakten."
    "|Наденьте поперёк на два штифта возле портов 1–4 белую балку 15L и ещё одну возле портов A–D. Используйте отверстия 1 и 7. Длинные концы смотрят в сторону разъёма USB."
    "|Drücke einen weißen 15L-Balken quer auf die zwei Stifte bei den Anschlüssen 1–4 und einen zweiten bei den Anschlüssen A–D. Nimm Loch 1 und 7. Die langen Enden zeigen zur Seite mit der USB-Buchse.",
    ((0, 90, 0), [p(32278, 15, 0, 320, z, "Zyx") for z in (-120, 120)]), show=brick, up=(0, 1, 0))
frame = add(FRONT,
    "From now on, left and right are seen from the front. Look at the right frame from the right. Push black pins into the first and the last of its four top holes."
    "|Fra nå av er venstre og høyre sett forfra. Se på den høyre rammen fra høyre. Skyv svarte pinner inn i det første og det siste av de fire øverste hullene."
    "|Дальше лево и право — если смотреть спереди. Посмотрите на правую рамку справа. Вставьте чёрные штифты в первое и последнее из её четырёх верхних отверстий."
    "|Ab jetzt gelten links und rechts von vorn gesehen. Schau von rechts auf den rechten Rahmen. Stecke schwarze Stifte in das erste und das letzte seiner vier obersten Löcher.",
    ((60, 0, 0), [p(2780, 0, -10, 220, z) for z in (-60, 60)]), show=base)
add(FRONT,
    "Turn the EV3 back, ports 1–4 to the front. Press its left side onto the two pins. Use the middle hole of each upper row of three."
    "|Snu EV3-klossen tilbake med port 1–4 fremover. Trykk venstre side på de to pinnene. Bruk det midterste hullet i hver øvre rad på tre."
    "|Переверните блок EV3 обратно, портами 1–4 вперёд. Наденьте его левым боком на два штифта. Используйте среднее отверстие каждого верхнего ряда из трёх."
    "|Drehe den EV3 zurück, die Anschlüsse 1–4 nach vorn. Drücke seine linke Seite auf die zwei Stifte. Nimm das mittlere Loch jeder oberen Dreierreihe.",
    carry=[((120, 0, 0), brick)])
frame += add((-.5, -.6, -1),
    "Push black pins into the upper edge of both frames. Use the second hole from each end. The motors will stand on them."
    "|Skyv svarte pinner inn i den øverste kanten på begge rammene. Bruk det andre hullet fra hver ende. På dem skal motorene stå."
    "|Вставьте чёрные штифты в верхний край обеих рамок. Используйте второе отверстие от каждого конца. На них будут стоять моторы."
    "|Stecke schwarze Stifte in die obere Kante beider Rahmen. Nimm das zweite Loch von jedem Ende. Darauf stehen später die Motoren.",
    ((0, -60, 0), [p(2780, 0, x, 210, z, "yXz") for z in (-80, 80) for x in (-100, -20)]), zoom=130)
front = add((.7, .55, -1),
    "Plug the 35 cm cable into a large motor. This is the front motor."
    "|Sett kabelen på 35 cm i en stor motor. Dette er den fremre motoren."
    "|Вставьте кабель 35 см в большой мотор. Это передний мотор."
    "|Stecke das 35-cm-Kabel in einen großen Motor. Das ist der vordere Motor.",
    (STAY, [p(95658, 15, 0, 0, -80, "ZxY")]), arrows=[[(-59, 335, -80), (-59, 252, -80)]], show=[])
add((-.5, -.6, -1),
    "Hold the front motor upright, the red hub on top and the two forks on the right. Press it onto the two front pins with the middle hole of each lower row. Lead the cable out to the rear between the frames."
    "|Hold den fremre motoren loddrett med det røde navet øverst og de to gaflene til høyre. Trykk den på de to fremste pinnene med det midterste hullet i hver nedre rad. Før kabelen ut bak mellom rammene."
    "|Держите передний мотор вертикально: красная ступица сверху, две вилки справа. Наденьте его на два передних штифта средним отверстием каждого нижнего ряда. Выведите кабель назад между рамками."
    "|Halte den vorderen Motor senkrecht, die rote Nabe oben, die zwei Gabeln rechts. Drücke ihn mit dem mittleren Loch jeder unteren Reihe auf die zwei vorderen Stifte. Führe das Kabel zwischen den Rahmen nach hinten hinaus.",
    carry=[((0, -110, 0), front)])
hand = add((.6, -.4, 1),
    "Look at the front motor from the rear. Turn the hub until two round holes are side by side. Push the short ends of two long blue pins into them."
    "|Se på den fremre motoren bakfra. Drei navet til to runde hull er ved siden av hverandre. Skyv kortendene av to lange blå pinner inn i dem."
    "|Посмотрите на передний мотор сзади. Поверните ступицу так, чтобы два круглых отверстия были рядом по горизонтали. Вставьте в них короткие концы двух длинных синих штифтов."
    "|Schau von hinten auf den vorderen Motor. Drehe die Nabe, bis zwei runde Löcher nebeneinander sind. Stecke die kurzen Enden von zwei langen blauen Stiften hinein.",
    ((0, 0, 60), [p(6558, 1, x, 0, -40, "zxy") for x in (-20, 20)]), zoom=200)
hand += add((.6, -.4, 1),
    "Slide a red 3L beam onto the pins with its end holes. Slide on a grey 5L beam with holes 1 and 3. This is the short hand, and it points to the EV3."
    "|Skyv en rød 3L-bjelke på pinnene med endehullene. Skyv på en grå 5L-bjelke med hull 1 og 3. Dette er den korte viseren, og den peker mot EV3-klossen."
    "|Наденьте на штифты крайними отверстиями красную балку 3L. Затем наденьте серую балку 5L отверстиями 1 и 3. Это короткая стрелка, она смотрит на блок EV3."
    "|Schiebe einen roten 3L-Balken mit den Endlöchern auf die Stifte. Schiebe einen grauen 5L-Balken mit Loch 1 und 3 darauf. Das ist der kurze Zeiger, er zeigt zum EV3.",
    ((0, 0, 60), [p(32523, 4, 0, 0, -40, "yzx")]), ((0, 0, 90), [p(32316, 71, 20, 0, -20, "yzx")]), zoom=200)
dial = add((.12, -.12, -1),
    "Build the dial on the table. Lay four white double bent beams as a square with cut corners. Start at the top left. The long arms point right, then down, then left, then up. Leave a gap of three holes on each side."
    "|Bygg skiven på bordet. Legg fire hvite dobbeltbøyde bjelker som en firkant med avskårne hjørner. Begynn øverst til venstre. De lange armene peker mot høyre, så ned, så mot venstre og så opp. La det være en åpning på tre hull på hver side."
    "|Соберите циферблат на столе. Разложите четыре белые дважды изогнутые балки квадратом со срезанными углами. Начните слева вверху. Длинные плечи смотрят вправо, затем вниз, затем влево, затем вверх. На каждой стороне оставьте промежуток в три отверстия."
    "|Baue das Zifferblatt auf dem Tisch. Lege vier weiße doppelt gebogene Balken als Quadrat mit abgeschrägten Ecken. Beginne oben links. Die langen Arme zeigen nach rechts, dann nach unten, dann nach links, dann nach oben. Lass auf jeder Seite eine Lücke von drei Löchern.",
    (STAY, [p(32009, 15, x, y, 0, axis) for x, y, axis in [(-160, -160, "yZX"), (160, -160, "XZY"), (160, 160, "YZx"), (-160, 160, "xZy")]]), show=[])
dial += add((.95, -.5, -1),
    "Lay a thin black 5L link over the top gap and another one over the bottom gap. Push a red 2L axle through each pair of cross holes, level with the back. Leave the pair in the middle of the bottom side free."
    "|Legg et tynt svart 5L-ledd over åpningen øverst og ett til over åpningen nederst. Skyv en rød 2L-aksel gjennom hvert par med krysshull, jevnt med baksiden. La paret nederst i midten stå åpent."
    "|Накройте тонкой чёрной планкой 5L промежуток вверху и ещё одной промежуток внизу. Вставьте через каждую пару крестовых отверстий красную ось 2L вровень с задней стороной. Пару в середине нижней стороны оставьте свободной."
    "|Lege einen dünnen schwarzen 5L-Verbinder über die obere Lücke und einen zweiten über die untere Lücke. Stecke durch jedes Paar Kreuzlöcher eine rote 2L-Achse, bündig mit der Rückseite. Lass das Paar in der Mitte der unteren Seite frei.",
    ((0, 0, -80), [p(11478, 0, 40, -160, -15, "yzx"), p(11478, 0, -40, 160, -15, "yzx")]),
    ((0, 0, -150), [p(32062, 4, x, y, -10, "zxy") for x, y in [(0, -160), (80, -160), (-80, 160)]]), show=dial, arrows=into((0, -160), (80, -160), (-80, 160), (0, 160)))
dial += add((.95, -.5, -1),
    "Lay a thin black 5L link over the left gap and another one over the right gap. Push a red 2L axle through each of the four pairs of cross holes. The red axles in the middle mark 12, 3 and 9 o’clock."
    "|Legg et tynt svart 5L-ledd over åpningen til venstre og ett til over åpningen til høyre. Skyv en rød 2L-aksel gjennom hvert av de fire parene med krysshull. De røde akslene i midten merker klokka 12, 3 og 9."
    "|Накройте тонкой чёрной планкой 5L промежуток слева и ещё одной промежуток справа. Вставьте по красной оси 2L через каждую из четырёх пар крестовых отверстий. Красные оси в середине отмечают 12, 3 и 9 часов."
    "|Lege einen dünnen schwarzen 5L-Verbinder über die linke Lücke und einen zweiten über die rechte Lücke. Stecke durch jedes der vier Paare Kreuzlöcher eine rote 2L-Achse. Die roten Achsen in der Mitte zeigen 12, 3 und 9 Uhr an.",
    ((0, 0, -80), [p(11478, 0, 160, 40, -15, "xZy"), p(11478, 0, -160, -40, -15, "xZy")]),
    ((0, 0, -150), [p(32062, 4, x, y, -10, "zxy") for x, y in [(160, 0), (160, 80), (-160, -80), (-160, 0)]]), show=dial, arrows=into((160, 0), (160, 80), (-160, -80), (-160, 0)))
axle = add((1, -.4, .3),
    "Push a black 12L axle from the front through the middle cross holes of the two right forks of the front motor. Slide a grey bush and a yellow half bush onto its rear end."
    "|Skyv en svart 12L-aksel forfra gjennom de midterste krysshullene i de to høyre gaflene på den fremre motoren. Skyv en grå bøssing og en gul halvbøssing på den bakre enden."
    "|Вставьте спереди чёрную ось 12L через средние крестовые отверстия двух правых вилок переднего мотора. На её задний конец наденьте серую втулку и жёлтую полувтулку."
    "|Schiebe eine schwarze 12L-Achse von vorn durch die mittleren Kreuzlöcher der zwei rechten Gabeln des vorderen Motors. Schiebe eine graue Buchse und eine gelbe Halbbuchse auf ihr hinteres Ende.",
    ((0, 0, -245), [p(3708, 0, 0, 160, 0, "zxy")]), ((0, 0, 175), [p(3713, 71, 0, 160, -40)]), ((0, 0, 200), [p("32123a", 14, 0, 160, -25)]), zoom=110, show=[*base, *brick, *frame, *front, *hand])
add((1, -.4, .3),
    "Hold the dial behind the front motor, the black links to the front. Slide its free cross hole onto the axle. Slide on two grey bushes. Push all tight together."
    "|Hold skiven bak den fremre motoren med de svarte leddene fremover. Skyv det ledige krysshullet på akselen. Skyv på to grå bøssinger. Skyv alt tett sammen."
    "|Держите циферблат за передним мотором чёрными планками вперёд. Наденьте его свободным крестовым отверстием на ось. Затем наденьте две серые втулки. Сдвиньте всё вплотную."
    "|Halte das Zifferblatt hinter den vorderen Motor, die schwarzen Verbinder nach vorn. Schiebe es mit dem freien Kreuzloch auf die Achse. Schiebe zwei graue Buchsen auf. Schiebe alles dicht zusammen.",
    ((0, 0, 190), [p(3713, 71, 0, 160, 20)]), ((0, 0, 210), [p(3713, 71, 0, 160, 40)]), carry=[((0, 0, 160), dial)])
second = add((.7, .55, -1),
    "Plug the 25 cm cable into the second large motor. This is the rear motor."
    "|Sett kabelen på 25 cm i den andre store motoren. Dette er den bakre motoren."
    "|Вставьте кабель 25 см во второй большой мотор. Это задний мотор."
    "|Stecke das 25-cm-Kabel in den zweiten großen Motor. Das ist der hintere Motor.",
    (STAY, [p(95658, 15, 0, 0, 80, "ZxY")]), arrows=[[(-59, 335, 80), (-59, 252, 80)]], show=[])
second += add((.75, -.35, -1),
    "Hold the rear motor upright, the red hub on top and the two forks on the right. Turn the hub until two round holes stand one above the other. Push the short ends of two long blue pins into them from the front."
    "|Hold den bakre motoren loddrett med det røde navet øverst og de to gaflene til høyre. Drei navet til to runde hull står rett over hverandre. Skyv kortendene av to lange blå pinner inn i dem forfra."
    "|Держите задний мотор вертикально: красная ступица сверху, две вилки справа. Поверните ступицу так, чтобы два круглых отверстия стояли одно над другим. Спереди вставьте в них короткие концы двух длинных синих штифтов."
    "|Halte den hinteren Motor senkrecht, die rote Nabe oben, die zwei Gabeln rechts. Drehe die Nabe, bis zwei runde Löcher übereinander stehen. Stecke von vorn die kurzen Enden von zwei langen blauen Stiften hinein.",
    ((0, 0, -60), [p(6558, 1, 0, y, 40, "ZxY") for y in (-20, 20)]), show=second)
second += add((.75, -.35, -1),
    "Slide a red 3L beam onto the pins with its end holes. Slide on a grey 7L beam with holes 1 and 3 from the bottom. This is the long hand, and it points up."
    "|Skyv en rød 3L-bjelke på pinnene med endehullene. Skyv på en grå 7L-bjelke med hull 1 og 3 nedenfra. Dette er den lange viseren, og den peker opp."
    "|Наденьте на штифты крайними отверстиями красную балку 3L. Затем наденьте серую балку 7L отверстиями 1 и 3, считая снизу. Это длинная стрелка, она смотрит вверх."
    "|Schiebe einen roten 3L-Balken mit den Endlöchern auf die Stifte. Schiebe einen grauen 7L-Balken mit Loch 1 und 3 von unten darauf. Das ist der lange Zeiger, er zeigt nach oben.",
    ((0, 0, -60), [p(32523, 4, 0, 0, 40, "xZy")]), ((0, 0, -90), [p(32524, 71, 0, -40, 20, "xZy")]), show=second)
stop = add((1, -.4, -.45),
    "Push a yellow half bush onto the front end of the 12L axle. Pull the axle forward until its rear end is level with the last grey bush."
    "|Skyv en gul halvbøssing på den fremre enden av 12L-akselen. Trekk akselen fremover til den bakre enden er jevn med den siste grå bøssingen."
    "|Наденьте жёлтую полувтулку на передний конец оси 12L. Вытяните ось вперёд, чтобы её задний конец был вровень с последней серой втулкой."
    "|Schiebe eine gelbe Halbbuchse auf das vordere Ende der 12L-Achse. Ziehe die Achse nach vorn, bis ihr hinteres Ende bündig mit der letzten grauen Buchse ist.",
    ((0, 0, -135), [p("32123a", 14, 0, 160, -115)], True), carry=[((0, 0, -70), axle[:1], True)], arrows=[[(0, 160, -244), (0, 160, -194)]], zoom=60)
add(REAR_LEFT,
    "Set the rear motor from above onto the two rear pins. The two forks are on the right, and the long hand is behind the short one. Lead its cable out to the rear between the frames."
    "|Sett den bakre motoren ovenfra på de to bakre pinnene. De to gaflene er til høyre, og den lange viseren er bak den korte. Før kabelen ut bak mellom rammene."
    "|Поставьте задний мотор сверху на два задних штифта. Две вилки справа, а длинная стрелка позади короткой. Выведите его кабель назад между рамками."
    "|Setze den hinteren Motor von oben auf die zwei hinteren Stifte. Die zwei Gabeln sind rechts, und der lange Zeiger ist hinter dem kurzen. Führe sein Kabel zwischen den Rahmen nach hinten hinaus.",
    carry=[((0, 0, -70), [axle[0], *stop], True), ((0, -190, 0), second, True)],
    arrows=[[(x, 25, 80), (x, 185, 80)] for x in (-100, -20)], second=dict(eye=(1, -.35, -.55), zoom=60))
add((1, -.55, .7),
    "Push the axle back through both forks of the rear motor. Push a yellow half bush onto its rear end."
    "|Skyv akselen tilbake gjennom begge gaflene på den bakre motoren. Skyv en gul halvbøssing på den bakre enden."
    "|Протолкните ось назад через обе вилки заднего мотора. На её задний конец наденьте жёлтую полувтулку."
    "|Schiebe die Achse durch beide Gabeln des hinteren Motors zurück. Schiebe auf ihr hinteres Ende eine gelbe Halbbuchse.",
    ((0, 0, 80), [p("32123a", 14, 0, 160, 115)], True), carry=[((0, 0, -70), [axle[0], *stop], True)],
    arrows=[[(0, 160, -265), (0, 160, -196)], [(0, 160, 188), (0, 160, 128)]], zoom=60)
add((.2, -.35, 1),
    "Look from the rear. Plug the long cable of the front motor into port B. Plug the short cable of the rear motor into port C. Keep both cables away from the hands."
    "|Se bakfra. Sett den lange kabelen fra den fremre motoren i port B. Sett den korte kabelen fra den bakre motoren i port C. Hold begge kablene unna viserne."
    "|Смотрите сзади. Вставьте длинный кабель переднего мотора в порт B. Вставьте короткий кабель заднего мотора в порт C. Кабели не должны касаться стрелок."
    "|Schau von hinten. Stecke das lange Kabel des vorderen Motors in Anschluss B. Stecke das kurze Kabel des hinteren Motors in Anschluss C. Halte beide Kabel von den Zeigern fern.",
    carry=[(STAY, [front[0], second[0], *brick])], arrows=[PORT_B, PORT_C], zoom=20)
add(FRONT,
    "Turn each hand once around by hand. Nothing may touch. Set the hands to 3 o’clock, the long one up and the short one to the right."
    "|Drei hver viser én gang rundt for hånd. Ingenting må ta borti. Still viserne på klokka 3, den lange opp og den korte mot høyre."
    "|Поверните рукой каждую стрелку на полный круг. Ничего не должно задевать. Поставьте стрелки на 3 часа: длинную вверх, короткую вправо."
    "|Drehe jeden Zeiger von Hand einmal herum. Nichts darf anstoßen. Stelle die Zeiger auf 3 Uhr, den langen nach oben und den kurzen nach rechts.",
    carry=[(STAY, [*hand[2:], *second[3:]])], arrows=[TURN], zoom=130)

build(__file__, "Frame Clock", steps, "25 cm × 1, 35 cm × 1",
      [("Two motors stand one behind the other. Each one turns its own clock hand inside an open dial. You can look right through the clock. Between 6 and 8 o’clock the front motor hides the hands.",
        "To motorer står bak hverandre. Hver av dem dreier sin egen viser inne i en åpen skive. Du kan se tvers gjennom klokka. Mellom klokka 6 og 8 skjuler den fremre motoren viserne.",
        "Два мотора стоят один за другим. Каждый вращает свою стрелку внутри открытого циферблата. Сквозь часы можно смотреть. Между 6 и 8 часами передний мотор закрывает стрелки.",
        "Zwei Motoren stehen hintereinander. Jeder dreht seinen eigenen Zeiger in einem offenen Zifferblatt. Du kannst durch die Uhr hindurchsehen. Zwischen 6 und 8 Uhr verdeckt der vordere Motor die Zeiger."),
       ("Cables: 1 × 35 cm, front motor with the short hand to port B. 1 × 25 cm, rear motor with the long hand to port C.",
        "Kabler: 1 × 35 cm, fremre motor med den korte viseren til port B. 1 × 25 cm, bakre motor med den lange viseren til port C.",
        "Кабели: 1 × 35 см, передний мотор с короткой стрелкой в порт B. 1 × 25 см, задний мотор с длинной стрелкой в порт C.",
        "Kabel: 1 × 35 cm, vorderer Motor mit dem kurzen Zeiger an Anschluss B. 1 × 25 cm, hinterer Motor mit dem langen Zeiger an Anschluss C."),
       ("The second grey 5 × 11 frame and the four thin black 5L links come from set 45560. The rest is in 45544.",
        "Den andre grå 5 × 11-rammen og de fire tynne svarte 5L-leddene er fra settet 45560. Resten er i 45544.",
        "Вторая серая рамка 5 × 11 и четыре тонкие чёрные планки 5L — из набора 45560. Остальное есть в 45544.",
        "Der zweite graue 5 × 11-Rahmen und die vier dünnen schwarzen 5L-Verbinder kommen aus dem Set 45560. Der Rest ist in 45544."),
       ("Before you start the program, set the hands by hand to 3 o’clock. A positive speed turns both hands clockwise, seen from the front. One turn of the motor is one turn of the hand. In a real clock the long hand is 12 times as fast: 360° on motor C for every 30° on motor B.",
        "Still viserne på klokka 3 for hånd før du starter programmet. Positiv fart dreier begge viserne med klokka, sett forfra. Én omdreining på motoren er én omdreining på viseren. I en ekte klokke går den lange viseren 12 ganger så fort: 360° på motor C for hver 30° på motor B.",
        "Перед запуском программы поставьте стрелки рукой на 3 часа. Положительная скорость вращает обе стрелки по часовой стрелке, если смотреть спереди. Один оборот мотора — один оборот стрелки. В настоящих часах длинная стрелка в 12 раз быстрее: 360° мотора C на каждые 30° мотора B.",
        "Stelle die Zeiger von Hand auf 3 Uhr, bevor du das Programm startest. Eine positive Geschwindigkeit dreht beide Zeiger im Uhrzeigersinn, von vorn gesehen. Eine Umdrehung des Motors ist eine Umdrehung des Zeigers. In einer echten Uhr ist der lange Zeiger 12-mal so schnell: 360° an Motor C für je 30° an Motor B."),
       ("The rechargeable battery and the cover for six AA cells both fit. To change a battery, unplug the cables. Hold the motors and pull the EV3 off to the right. Then lay the clock down, because it can tip over without the EV3. If the cover catches, pull off a white beam.",
        "Både det oppladbare batteriet og lokket for seks AA-batterier passer. Ta ut kablene når du skal bytte batteri. Hold i motorene og dra EV3-klossen av mot høyre. Legg så klokka ned, for den kan velte uten EV3-klossen. Hvis lokket henger fast, tar du av en hvit bjelke.",
        "Подходят и аккумулятор, и крышка для шести батареек AA. Чтобы сменить батарею, отключите кабели. Держите моторы и снимите блок EV3 вправо. Затем положите часы, потому что без блока EV3 они могут опрокинуться. Если крышка цепляется, снимите одну белую балку.",
        "Der Akku und der Deckel für sechs AA-Batterien passen beide. Ziehe zum Batteriewechsel die Kabel ab. Halte die Motoren fest und ziehe den EV3 nach rechts ab. Lege die Uhr dann hin, denn ohne den EV3 kann sie umkippen. Wenn der Deckel klemmt, ziehe einen weißen Balken ab.")],
      sets="45544 + 45560", cover=(.42, -.38, -1), front=(.07, -.06, -1), back=(-.32, -.25, 1), underside=(.4, 1, -.48))
