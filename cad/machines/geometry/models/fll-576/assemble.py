"""Low Tower Crane, our own crane with a tilting arm and a gripper. Static model, not built yet."""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from assembly import basis
from ownguide import Steps, apart, build

steps = Steps()
add = steps.add
# +Z is the screen side, +Y points down. Seen from the screen side, +X is on the left.
FRONT, FRONT_LEFT, HALVES = (.6, -.4, 1), (1, -.35, .7), (1, -.45, .55)
STAY = 0, 0, 0
MID = 140


def p(pid, colour, x, y, z, axis="xyz"):
    return pid, colour, x, y, z, basis(axis)


def pair(pid, colour, spread, y, z, axis="xyz"):
    return [p(pid, colour, MID + s*spread, y, z, axis) for s in (-1, 1)]


def pins(zs, y=-370):
    return [q for z in zs for q in pair(2780, 0, 30, y, z)]


def halves(way, rows):
    """The two halves of the arm stand apart on the table."""
    return apart((way + 160, 0, 0), rows, MID)


def ready():
    """What is built of the arm so far, in the same place on the table."""
    return dict(show=[], beside=steps.aside((160, 0, 0), arm, MID))


add(FRONT,
    "You need sets 45544 and 45560 and two 25 cm cables. Put the battery into the EV3. Stand the EV3 upright, screen towards you, ports A–D on top. Left and right are as you see them now."
    "|Du trenger settene 45544 og 45560 og to kabler på 25 cm. Sett batteriet i EV3-klossen. Still klossen på høykant med skjermen mot deg og port A–D øverst. Venstre og høyre er slik du ser det nå."
    "|Нужны наборы 45544 и 45560 и два кабеля 25 см. Вставьте батарею в блок EV3. Поставьте блок вертикально, экраном к себе, портами A–D вверх. Лево и право указаны так, как вы видите сейчас."
    "|Du brauchst die Sets 45544 und 45560 und zwei Kabel mit 25 cm. Setze die Batterien oder den Akku in den EV3. Stelle den EV3 hochkant, das Display zu dir und die Anschlüsse A–D oben. Links und rechts gelten so, wie du es jetzt siehst.",
    (STAY, [p("95646c01", 15, 0, -150, 0, "XZY")]))
add(FRONT,
    "Near the bottom of each side are three holes above each other. Push a black pin into the two lower ones on both sides."
    "|Nederst på hver side er det tre hull over hverandre. Skyv en svart pinne inn i de to nederste på begge sider."
    "|Внизу на каждой боковой стороне есть три отверстия друг над другом. С обеих сторон вставьте чёрные штифты в два нижних."
    "|Unten an jeder Seite sind drei Löcher übereinander. Stecke auf beiden Seiten je einen schwarzen Stift in die zwei unteren.",
    *apart((60, 0, 0), [p(2780, 0, x, y, 0) for x in (-90, 90) for y in (-70, -90)]))
add((.8, -.35, 1),
    "Press a grey L beam onto the pins on each side with the two end holes of its long arm. The short arm is at the bottom and points to the front."
    "|Trykk en grå L-bjelke på pinnene på hver side med de to ytterste hullene i den lange armen. Den korte armen er nederst og peker framover."
    "|С каждой стороны наденьте на штифты серую угловую балку двумя крайними отверстиями длинного плеча. Короткое плечо внизу и смотрит вперёд."
    "|Drücke auf jeder Seite einen grauen Winkelbalken mit den zwei Endlöchern des langen Arms auf die Stifte. Der kurze Arm ist unten und zeigt nach vorn.",
    *apart((70, 0, 0), [p(32526, 71, x, -90, 0, "zxy") for x in (-100, 100)]))
add((.8, -.35, 1),
    "On each side, push black pins from outside into the first and the last hole of the short arm."
    "|Skyv svarte pinner utenfra inn i det første og det siste hullet i den korte armen på hver side."
    "|С каждой стороны снаружи вставьте чёрные штифты в первое и последнее отверстия короткого плеча."
    "|Stecke auf jeder Seite von außen schwarze Stifte in das erste und das letzte Loch des kurzen Arms.",
    *apart((70, 0, 0), [p(2780, 0, x, -10, z) for x in (-110, 110) for z in (0, 40)]))
add((.8, -.35, 1),
    "Press a white 15L beam onto the pins on each side as a foot. Count from the back. Use holes 8 and 10."
    "|Trykk en hvit 15L-bjelke på pinnene på hver side som fot. Tell bakfra. Bruk hull 8 og 10."
    "|С каждой стороны наденьте на штифты белую балку 15L. Это опоры. Считая сзади, используйте отверстия 8 и 10."
    "|Drücke auf jeder Seite einen weißen 15L-Balken als Fuß auf die Stifte. Zähle von hinten. Nimm Loch 8 und 10.",
    *apart((90, 0, 0), [p(32278, 15, x, -10, 0, "yxZ") for x in (-120, 120)]))
add(FRONT_LEFT,
    "Near the top of the left side are three holes above each other. Push the short end of a long blue pin into the upper and the lower one. Slide a black 3L beam onto both pins, tight against the EV3."
    "|Øverst på venstre side er det tre hull over hverandre. Skyv den korte enden av en lang blå pinne inn i det øverste og det nederste. Skyv en svart 3L-bjelke på begge pinnene, helt inn mot klossen."
    "|Вверху на левой боковой стороне есть три отверстия друг над другом. В верхнее и нижнее вставьте длинные синие штифты коротким концом. Наденьте на оба штифта чёрную балку 3L вплотную к блоку."
    "|Oben an der linken Seite sind drei Löcher übereinander. Stecke in das obere und das untere je das kurze Ende eines langen blauen Stifts. Schiebe einen schwarzen 3L-Balken auf beide Stifte, dicht an den EV3.",
    ((60, 0, 0), [p(6558, 1, 100, y, 0) for y in (-230, -190)]), ((130, 0, 0), [p(32523, 0, 100, -210, 0, "zxy")]))
drive = add(FRONT_LEFT,
    "Hold the large motor upright, red hub on top, flat face to the front. Press it onto the two blue pins. Its cross hole is between them."
    "|Hold den store motoren loddrett med det røde navet øverst og den flate siden framover. Trykk den på de to blå pinnene. Krysshullet er mellom dem."
    "|Держите большой мотор вертикально, красной ступицей вверх, плоской стороной вперёд. Наденьте его на два синих штифта. Крестовое отверстие находится между ними."
    "|Halte den großen Motor senkrecht, die rote Nabe oben, die flache Seite nach vorn. Drücke ihn auf die zwei blauen Stifte. Das Kreuzloch sitzt dazwischen.",
    ((110, 0, 0), [p(95658, 15, MID, -370, 0, "xzY")]))
add((.6, -.5, -1),
    "Look from behind. The socket of the large motor points down. Connect it to port A with a 25 cm cable. Lead the cable up behind the EV3."
    "|Se bakfra. Kontakten på den store motoren peker ned. Koble den til port A med en kabel på 25 cm. Før kabelen opp bak EV3-en."
    "|Смотрите сзади. Гнездо большого мотора смотрит вниз. Соедините его с портом A кабелем 25 см. Проведите кабель вверх позади EV3."
    "|Schau von hinten. Die Buchse des großen Motors zeigt nach unten. Verbinde sie mit einem 25-cm-Kabel mit Anschluss A. Führe das Kabel hinter dem EV3 nach oben.",
    carry=[(STAY, [0, *drive])], arrows=[[(140, -120, -59), (140, -84, -64), (130, -78, -95), (108, -130, -125), (80, -260, -120), (62, -345, -75), (57, -350, -35), (57, -302, -20)]], zoom=30)
# The arm: an outer layer of white beams, black pins, an inner layer of grey beams.
arm = add(HALVES,
    "Build the arm on the table as two mirrored halves. Take two white 15L beams. Push black pins into holes 1, 3, 13 and 15 of each, on the sides that face each other."
    "|Bygg armen på bordet som to speilvendte halvdeler. Ta to hvite 15L-bjelker. Skyv svarte pinner inn i hull 1, 3, 13 og 15 i begge, på sidene som vender mot hverandre."
    "|Соберите стрелу на столе из двух зеркальных половин. Возьмите две белые балки 15L. Вставьте чёрные штифты в отверстия 1, 3, 13 и 15 каждой балки, на обращённых друг к другу сторонах."
    "|Baue den Arm auf dem Tisch als zwei spiegelbildliche Hälften. Nimm zwei weiße 15L-Balken. Stecke schwarze Stifte in Loch 1, 3, 13 und 15 von beiden, auf den Seiten, die zueinander zeigen.",
    *halves(0, pair(32278, 15, 40, -370, 0, "yxZ")), *halves(-55, pins((-140, -100, 100, 140))), show=[])
arm += add(HALVES,
    "Press a grey 9L beam onto the pins in holes 1 and 3 of each white beam. Use holes 7 and 9 of the grey beam, counted from its free end."
    "|Trykk en grå 9L-bjelke på pinnene i hull 1 og 3 i hver hvite bjelke. Bruk hull 7 og 9 i den grå bjelken, talt fra den frie enden."
    "|На каждой белой балке наденьте на штифты в отверстиях 1 и 3 серую балку 9L. Используйте отверстия 7 и 9 серой балки, считая от её свободного конца."
    "|Drücke auf die Stifte in Loch 1 und 3 jedes weißen Balkens einen grauen 9L-Balken. Nimm Loch 7 und 9 des grauen Balkens, von seinem freien Ende gezählt.",
    *halves(-60, pair(40490, 71, 20, -370, -180, "yxZ")), **ready())
arm += add(HALVES,
    "Press a grey 13L beam onto the pins in holes 13 and 15 of each white beam. Use holes 1 and 3 of the grey beam. The ends with the 13L beams are the front."
    "|Trykk en grå 13L-bjelke på pinnene i hull 13 og 15 i hver hvite bjelke. Bruk hull 1 og 3 i den grå bjelken. Endene med 13L-bjelkene er foran."
    "|На каждой белой балке наденьте на штифты в отверстиях 13 и 15 серую балку 13L. Используйте отверстия 1 и 3 серой балки. Концы с балками 13L — перёд стрелы."
    "|Drücke auf die Stifte in Loch 13 und 15 jedes weißen Balkens einen grauen 13L-Balken. Nimm Loch 1 und 3 des grauen Balkens. Die Enden mit den 13L-Balken sind vorn.",
    *halves(-60, pair(41239, 71, 20, -370, 220, "yxZ")), **ready())
arm += add(HALVES,
    "Turn to the other side of the grey 13L beams, where the white beams are. Count from the back. Push black pins into holes 7, 9, 10 and 12."
    "|Gå til den andre siden av de grå 13L-bjelkene, der de hvite bjelkene er. Tell bakfra. Skyv svarte pinner inn i hull 7, 9, 10 og 12."
    "|Перейдите к другой стороне серых балок 13L, где находятся белые балки. Считайте сзади. Вставьте чёрные штифты в отверстия 7, 9, 10 и 12."
    "|Geh zur anderen Seite der grauen 13L-Balken, dort, wo die weißen Balken sind. Zähle von hinten. Stecke schwarze Stifte in Loch 7, 9, 10 und 12.",
    *halves(60, pins((220, 260, 280, 320))), zoom=110, **ready())
arm += add(HALVES,
    "Press two white L beams onto these pins on each half. One corner goes onto hole 7, the other corner onto hole 12. The short arms point to each other, the long arms point down."
    "|Trykk to hvite L-bjelker på disse pinnene på hver halvdel. Det ene hjørnet skal på hull 7, det andre på hull 12. De korte armene peker mot hverandre, de lange peker ned."
    "|На каждой половине наденьте на эти штифты две белые угловые балки. Один угол идёт на отверстие 7, другой на отверстие 12. Короткие плечи смотрят друг на друга, длинные вниз."
    "|Drücke auf jeder Hälfte zwei weiße Winkelbalken auf diese Stifte. Eine Ecke kommt auf Loch 7, die andere auf Loch 12. Die kurzen Arme zeigen zueinander, die langen nach unten.",
    *halves(80, pair(32526, 15, 40, -290, 220, "zXY") + pair(32526, 15, 40, -290, 320, "ZxY")), zoom=110, **ready())
arm += add(HALVES,
    "On each half take the rear white L beam. Count down from its corner. Push black pins from the grey side into the first and the fourth hole below the corner."
    "|Ta den bakre hvite L-bjelken på hver halvdel. Tell nedover fra hjørnet. Skyv svarte pinner fra den grå siden inn i det første og det fjerde hullet under hjørnet."
    "|На каждой половине возьмите заднюю белую угловую балку. Считайте вниз от её угла. С серой стороны вставьте чёрные штифты в первое и четвёртое отверстия под углом."
    "|Nimm auf jeder Hälfte den hinteren weißen Winkelbalken. Zähle von seiner Ecke nach unten. Stecke von der grauen Seite schwarze Stifte in das erste und das vierte Loch unter der Ecke.",
    *halves(-60, pins((220,), -350) + pins((220,), -290)), zoom=110, **ready())
arm += add(HALVES,
    "Press a grey L beam onto these two pins on each half. The short arm is at the bottom and points to the front."
    "|Trykk en grå L-bjelke på disse to pinnene på hver halvdel. Den korte armen er nederst og peker framover."
    "|На каждой половине наденьте на эти два штифта серую угловую балку. Короткое плечо внизу и смотрит вперёд."
    "|Drücke auf jeder Hälfte einen grauen Winkelbalken auf diese zwei Stifte. Der kurze Arm ist unten und zeigt nach vorn.",
    *halves(-70, pair(32526, 71, 20, -350, 220, "zxy")), zoom=110, **ready())
add(FRONT_LEFT,
    "Turn the red hub until two round holes are level with the cross. Push black pins into these two holes on each side."
    "|Drei det røde navet til to av de runde hullene er i høyde med krysset. Skyv svarte pinner inn i disse to hullene på hver side."
    "|Поверните красную ступицу так, чтобы два круглых отверстия были на одной высоте с крестом. С каждой стороны вставьте чёрные штифты в эти два отверстия."
    "|Drehe die rote Nabe, bis zwei ihrer runden Löcher auf der Höhe des Kreuzes sind. Stecke auf jeder Seite schwarze Stifte in diese zwei Löcher.",
    *apart((60, 0, 0), pins((-20, 20)), MID), show=range(min(arm)), zoom=125)
add(FRONT_LEFT,
    "Press one arm half onto each side of the hub. Use holes 7 and 9 of the white beam, counted from the back. Hold the arm level while you build on."
    "|Trykk en halvdel av armen på hver side av navet. Bruk hull 7 og 9 i den hvite bjelken, talt bakfra. Hold armen vannrett mens du bygger videre."
    "|С каждой стороны наденьте на ступицу половину стрелы. Используйте отверстия 7 и 9 белой балки, считая сзади. Держите стрелу горизонтально, пока собираете дальше."
    "|Drücke auf jede Seite der Nabe eine Hälfte des Arms. Nimm Loch 7 und 9 des weißen Balkens, von hinten gezählt. Halte den Arm waagerecht, während du weiterbaust.",
    carry=steps.aside((110, 0, 0), arm, MID))
rear = add((.8, -.45, -1),
    "Go to the back. Push a black 12L axle through the end holes of the grey beams. Between them it goes through a grey bush. Slide one more bush onto each side, tight against the beams."
    "|Gå til baksiden. Skyv en svart 12L-aksel gjennom endehullene i de grå bjelkene. Mellom dem går den gjennom en grå bøssing. Tre en bøssing til på hver side, helt inn mot bjelkene."
    "|Перейдите назад. Вставьте чёрную ось 12L через крайние отверстия серых балок. Между ними она проходит через серую втулку. Наденьте ещё по одной втулке с каждой стороны вплотную к балкам."
    "|Geh nach hinten. Schiebe eine schwarze 12L-Achse durch die Endlöcher der grauen Balken. Dazwischen geht sie durch eine graue Buchse. Schiebe auf jede Seite noch eine Buchse, dicht an die Balken.",
    ((230, 0, 0), [p(3708, 0, MID, -370, -260)]), (STAY, [p(3713, 71, MID, -370, -260, "zyX")]),
    ((32, 0, 0), [p(3713, 71, 180, -370, -260, "zyX")]), ((-32, 0, 0), [p(3713, 71, 100, -370, -260, "zyX")]), zoom=170)
wheels = add((.35, -.4, -1),
    "Take two rims and two tyres. Pull a tyre onto each rim."
    "|Ta to felger og to dekk. Trekk et dekk på hver felg."
    "|Возьмите два диска и две шины. Наденьте на каждый диск шину."
    "|Nimm zwei Felgen und zwei Reifen. Ziehe auf jede Felge einen Reifen.",
    *apart((0, 0, 0), [p(56908, 71, MID + s*70, -370, -260, "zyX" if s < 0 else "Zyx") for s in (-1, 1)], MID),
    *apart((150, 0, 0), [p(41897, 0, MID + s*70, -370, -260, "zyX" if s < 0 else "Zyx") for s in (-1, 1)], MID), show=[],
    arrows=[[(MID + s*186, -370, -260), (MID + s*112, -370, -260)] for s in (-1, 1)])
add((.5, -.4, -1),
    "Slide a wheel onto each end of the axle. The round tube in the middle of the rim points outwards. Push a grey bush on after it, so that the wheel cannot slide off. The two wheels balance the gripper."
    "|Skyv et hjul på hver ende av akselen. Det runde røret midt i felgen peker utover. Skyv en grå bøssing på utenfor, så hjulet ikke kan gli av. De to hjulene er motvekt til griperen."
    "|Наденьте колесо на каждый конец оси. Круглая трубка в середине диска смотрит наружу. Снаружи наденьте серую втулку, чтобы колесо не соскользнуло. Два колеса уравновешивают захват."
    "|Schiebe auf jedes Ende der Achse ein Rad. Das runde Rohr in der Mitte der Felge zeigt nach außen. Schiebe außen eine graue Buchse auf, damit das Rad nicht abrutscht. Die zwei Räder sind das Gegengewicht zum Greifer.",
    *apart((170, 0, 0), [p(3713, 71, x, -370, -260, "zyX") for x in (40, 240)], MID), carry=steps.aside((110, 0, 0), wheels, MID), zoom=130)
motor = add((-.55, -.3, 1),
    "Look at the screen. On the right front L beam, push black pins from the right into the second and the fourth hole below the corner. Press the medium motor onto them, in front of the EV3."
    "|Se på skjermen. Skyv svarte pinner fra høyre inn i det andre og det fjerde hullet under hjørnet på den høyre L-bjelken foran. Trykk den mellomstore motoren på dem, foran EV3-en."
    "|Смотрите на экран. Справа вставьте чёрные штифты во второе и четвёртое отверстия под углом правой передней угловой балки. Наденьте на них средний мотор, перед блоком EV3."
    "|Schau auf das Display. Stecke am rechten vorderen Winkelbalken von rechts schwarze Stifte in das zweite und das vierte Loch unter der Ecke. Drücke den mittleren Motor darauf, vor den EV3.",
    ((-60, 0, 0), [p(2780, 0, 90, y, 320) for y in (-330, -290)]), ((-140, 0, 0), [p(99455, 15, 90, -310, 320, "YzX")]), zoom=150)
add((-.5, -.75, 1),
    "Connect the medium motor to port D with the other 25 cm cable. Leave a loose loop so that the arm can move."
    "|Koble den mellomstore motoren til port D med den andre kabelen på 25 cm. La det være en løs bue, så armen kan bevege seg."
    "|Соедините средний мотор с портом D вторым кабелем 25 см. Оставьте свободную петлю, чтобы стрела могла двигаться."
    "|Verbinde den mittleren Motor mit dem anderen 25-cm-Kabel mit Anschluss D. Lass eine lose Schlaufe, damit sich der Arm bewegen kann.",
    carry=[(STAY, [0, motor[-1]])], arrows=[[(-99, -310, 318), (-150, -318, 300), (-168, -350, 220), (-120, -400, 100), (-64, -402, 40), (-36, -366, 12), (-33, -294, -3)]], zoom=30)
jaw = add((-.9, -.35, .7),
    "Build the moving gripper half on the table. Push two long blue pins, long end first, through holes 2 and 3 of a red 3L beam. Push them on into the short arm of a red L beam."
    "|Bygg den bevegelige halvdelen av griperen på bordet. Skyv to lange blå pinner, den lange enden først, gjennom hull 2 og 3 i en rød 3L-bjelke. Skyv dem videre inn i den korte armen på en rød L-bjelke."
    "|Соберите подвижную половину захвата на столе. Вставьте два длинных синих штифта длинным концом вперёд через отверстия 2 и 3 красной балки 3L. Вдвиньте их дальше в короткое плечо красной угловой балки."
    "|Baue die bewegliche Hälfte des Greifers auf dem Tisch. Schiebe zwei lange blaue Stifte, langes Ende voran, durch Loch 2 und 3 eines roten 3L-Balkens. Schiebe sie weiter in den kurzen Arm eines roten Winkelbalkens.",
    (STAY, [p(32140, 4, 160, -310, 320, "ZXy")]), ((-60, 0, 0), [p(32523, 4, MID, -250, 300, "yxZ")]),
    ((-140, 0, 0), [p(6558, 1, MID, -250, z) for z in (300, 320)]), show=[])
jaw += add((-.9, -.35, .7),
    "Press a second red L beam onto the short ends of the pins. The long arms stand side by side. Both cross holes are at the top."
    "|Trykk en rød L-bjelke til på de korte pinneendene. De lange armene står ved siden av hverandre. Begge krysshullene er øverst."
    "|На короткие концы штифтов наденьте вторую красную угловую балку. Длинные плечи стоят рядом. Оба крестовых отверстия сверху."
    "|Drücke einen zweiten roten Winkelbalken auf die kurzen Stiftenden. Die langen Arme stehen nebeneinander. Beide Kreuzlöcher sind oben.",
    ((-70, 0, 0), [p(32140, 4, 120, -310, 320, "ZXy")]), show=jaw)
axle = add((.9, -.35, .7),
    "Push a grey bush flush onto the end of a grey 7L axle."
    "|Skyv en grå bøssing helt ytterst på en grå 7L-aksel."
    "|Наденьте серую втулку вровень с концом серой оси 7L."
    "|Schiebe eine graue Buchse bündig auf das Ende einer grauen 7L-Achse.",
    (STAY, [p(44294, 71, MID, -310, 320)]), ((60, 0, 0), [p(3713, 71, 200, -310, 320, "zyX")]), show=[])
add((.9, -.3, .8),
    "Hold the red gripper between the front L beams, short arms to the back, a grey bush between its cross holes. Push the axle from the left through everything. Turn the gripper a little until the axle slides into the red hub of the motor."
    "|Hold den røde griperen mellom L-bjelkene foran, de korte armene bakover, med en grå bøssing mellom krysshullene. Skyv akselen fra venstre gjennom alt. Drei griperen litt til akselen glir inn i det røde navet på motoren."
    "|Держите красный захват между передними угловыми балками, короткими плечами назад, с серой втулкой между крестовыми отверстиями. Вставьте ось слева через всё. Немного поверните захват, чтобы ось вошла в красную ступицу мотора."
    "|Halte den roten Greifer zwischen die vorderen Winkelbalken, die kurzen Arme nach hinten, mit einer grauen Buchse zwischen den Kreuzlöchern. Schiebe die Achse von links durch alles. Drehe den Greifer ein wenig, bis die Achse in die rote Nabe des Motors gleitet.",
    (STAY, [p(3713, 71, MID, -310, 320, "zyX")]), carry=[(STAY, jaw), ((190, 0, 0), axle)], zoom=130)
add((.9, -.3, .8),
    "Swing the gripper open to the front and back by hand. Move the arm up and down. Both must move freely and no cable may be pulled tight."
    "|Sving griperen åpen framover og tilbake for hånd. Beveg armen opp og ned. Begge skal gå lett, og ingen kabel må bli stram."
    "|Рукой откройте захват вперёд и верните назад. Поднимите и опустите стрелу. Оба должны двигаться свободно, кабели не должны натягиваться."
    "|Schwenke den Greifer von Hand nach vorn auf und zurück. Bewege den Arm auf und ab. Beide müssen leicht gehen und kein Kabel darf sich spannen.",
    carry=[(STAY, jaw)], arrows=[[(MID, -310 + 82*cos(radians(a)), 320 + 82*sin(radians(a))) for a in range(0, 85, 12)], [(MID, -400, 352), (MID, -470, 335)]], zoom=130)

build(__file__, "Low Tower Crane", steps, "2 × 25 cm", [
    ("You need sets 45544 and 45560. Cables: 2 × 25 cm, large motor to port A and medium motor to port D. The large motor moves the arm, the medium motor moves the gripper. Two wheels at the back balance the gripper.",
     "Du trenger settene 45544 og 45560. Kabler: 2 × 25 cm, stor motor til port A og mellomstor motor til port D. Den store motoren beveger armen, den mellomstore beveger griperen. To hjul bak er motvekt til griperen.",
     "Нужны наборы 45544 и 45560. Кабели: 2 × 25 см, большой мотор в порт A и средний мотор в порт D. Большой мотор двигает стрелу, средний — захват. Два колеса сзади уравновешивают захват.",
     "Du brauchst die Sets 45544 und 45560. Kabel: 2 × 25 cm, großer Motor an Anschluss A und mittlerer Motor an Anschluss D. Der große Motor bewegt den Arm, der mittlere den Greifer. Zwei Räder hinten sind das Gegengewicht zum Greifer."),
    ("Start with the arm level and the gripper closed. There are no stops for the arm. Limit the program to 20° up and 40° down. Open the gripper 90° at most.",
     "Start med vannrett arm og lukket griper. Armen har ingen stoppere. Begrens programmet til 20° opp og 40° ned. Åpne griperen høyst 90°.",
     "Начинайте с горизонтальной стрелой и закрытым захватом. Упоров у стрелы нет. Ограничьте ход в программе: 20° вверх и 40° вниз. Открывайте захват не больше чем на 90°.",
     "Starte mit waagerechtem Arm und geschlossenem Greifer. Der Arm hat keine Anschläge. Begrenze das Programm auf 20° nach oben und 40° nach unten. Öffne den Greifer höchstens 90°."),
    ("A positive speed on motor A lowers the gripper, a negative speed lifts it. A negative speed on motor D opens the gripper, a positive speed closes it. Try it at low speed first. If something moves the wrong way, swap the signs.",
     "Positiv fart på motor A senker griperen, negativ fart løfter den. Negativ fart på motor D åpner griperen, positiv fart lukker den. Prøv med lav fart først. Hvis noe går feil vei, bytter du fortegn.",
     "Положительная скорость мотора A опускает захват, отрицательная поднимает. Отрицательная скорость мотора D открывает захват, положительная закрывает. Сначала попробуйте на малой скорости. Если что-то движется не туда, поменяйте знаки.",
     "Eine positive Geschwindigkeit an Motor A senkt den Greifer, eine negative hebt ihn. Eine negative Geschwindigkeit an Motor D öffnet den Greifer, eine positive schließt ihn. Probiere es zuerst mit wenig Tempo. Wenn sich etwas falsch herum bewegt, tausche die Vorzeichen."),
    ("The gripper reaches from 3 cm to 13 cm above the table. Lift only light things, up to 50 g, such as a paper cube on a cup. Use a cup 7 to 9 cm high and place it under the open gripper while the arm is level. Hold the arm when you switch the EV3 off.",
     "Griperen når fra 3 cm til 13 cm over bordet. Løft bare lette ting, opptil 50 g, for eksempel en papirterning på en kopp. Bruk en kopp som er 7 til 9 cm høy, og sett den under den åpne griperen mens armen er vannrett. Hold armen når du slår av EV3-klossen.",
     "Захват достаёт на высоте от 3 до 13 см над столом. Поднимайте только лёгкие предметы до 50 г, например бумажный кубик на чашке. Возьмите чашку высотой 7–9 см и поставьте её под открытый захват, когда стрела горизонтальна. Придерживайте стрелу, когда выключаете блок EV3.",
     "Der Greifer reicht von 3 cm bis 13 cm über dem Tisch. Hebe nur leichte Dinge bis 50 g, zum Beispiel einen Papierwürfel auf einem Becher. Nimm einen Becher mit 7 bis 9 cm Höhe und stelle ihn unter den offenen Greifer, während der Arm waagerecht ist. Halte den Arm fest, wenn du den EV3 ausschaltest."),
    ("The back of the EV3 stays free, so you can change the battery at any time. The rechargeable battery and the cover for six AA cells both fit.",
     "Baksiden av EV3-klossen er fri, så du kan bytte batteri når som helst. Både det oppladbare batteriet og lokket for seks AA-batterier passer.",
     "Задняя сторона блока EV3 свободна, поэтому батарею можно сменить в любой момент. Подходят и аккумулятор, и крышка для шести батареек AA.",
     "Die Rückseite des EV3 bleibt frei, du kannst die Batterien also jederzeit wechseln. Der Akku und der Deckel für sechs AA-Batterien passen beide.")],
      cover=(.75, -.4, 1), front=(.1, -.18, 1), back=(-.18, -.28, -1), underside=(.24, 1, .3))
