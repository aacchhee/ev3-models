"""Twin Ball Collector, our own robot with a paddle shaft over two lanes. Static model, not built yet."""
from math import cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import chassis
from chassis import LEFT, both, p
from ownguide import Steps, apart, build

steps = Steps()
add = steps.add
STAY = 0, 0, 0


def turned(row, degrees):
    """Turn a part on the cross shaft about X."""
    c, s = cos(degrees*pi/180), sin(degrees*pi/180)
    m = row[5]
    return (*row[:5], (*m[:3], *(c*a - s*b for a, b in zip(m[3:6], m[6:])), *(s*a + c*b for a, b in zip(m[3:6], m[6:]))))


chassis.long_front(steps)
drives = chassis.motors(steps)
chassis.rear_bar(steps)
chassis.wheels(steps)
add(LEFT,
    "Push black pins from outside into holes 1 and 5 of the white beams. Count from the front."
    "|Skyv svarte pinner utenfra inn i hull 1 og 5 i de hvite bjelkene. Tell forfra."
    "|Снаружи вставьте чёрные штифты в отверстия 1 и 5 белых балок. Считайте спереди."
    "|Stecke von außen schwarze Stifte in Loch 1 und 5 der weißen Balken. Zähle von vorn.",
    *apart((60, 0, 0), [q for z in (3, 7) for q in both(2780, 0, 5.5, -7, z)]))
chassis.cables(steps, drives, [(140, -61, -249), (146, -75, -272), (152, -140, -240), (150, -178, -80), (128, -190, 15), (68, -200, 60), (0, -180, 68), (0, -130, 57)],
    "Lead the cables up between the white beams and back over the motors."
    "|Legg kablene opp mellom de hvite bjelkene og bakover over motorene."
    "|Проведите кабели вверх между белыми балками и назад над моторами."
    "|Führe die Kabel zwischen den weißen Balken nach oben und über die Motoren nach hinten.")
add(LEFT,
    "Hang a grey 5 × 7 frame upright on the two front pins on each side. Use the first and the third side hole of its upper edge. Push black pins from outside into the first two side holes of its lower edge."
    "|Heng en grå 5 × 7-ramme på høykant på de to fremste pinnene på hver side. Bruk det første og det tredje sidehullet i overkanten. Skyv svarte pinner utenfra inn i de to første sidehullene i underkanten."
    "|С каждой стороны повесьте на два передних штифта серую рамку 5 × 7 вертикально. Используйте первое и третье боковые отверстия верхнего края. Снаружи вставьте чёрные штифты в два первых боковых отверстия нижнего края."
    "|Hänge auf jeder Seite einen grauen 5 × 7-Rahmen hochkant auf die zwei vorderen Stifte. Nimm das erste und das dritte Seitenloch des oberen Rands. Stecke von außen schwarze Stifte in die ersten zwei Seitenlöcher des unteren Rands.",
    *apart((80, 0, 0), both(64179, 71, 6, -5, 4, "yXz")), *apart((150, 0, 0), [q for z in (5, 7) for q in both(2780, 0, 6.5, -3, z)]))
walls = add(LEFT,
    "Press a grey 5 × 11 frame upright onto the two pins on each side. Use the last two side holes of its upper edge. These frames are the side walls for the balls."
    "|Trykk en grå 5 × 11-ramme på høykant på de to pinnene på hver side. Bruk de to bakerste sidehullene i overkanten. Rammene er sidevegger for ballene."
    "|С каждой стороны наденьте на два штифта серую рамку 5 × 11 вертикально. Используйте два последних боковых отверстия верхнего края. Эти рамки служат боковыми стенками для мячей."
    "|Drücke auf jeder Seite einen grauen 5 × 11-Rahmen hochkant auf die zwei Stifte. Nimm die zwei hintersten Seitenlöcher des oberen Rands. Diese Rahmen sind die Seitenwände für die Bälle.",
    *apart((90, 0, 0), both(64178, 71, 7, -1, 8, "yXz")))
stop = add((.35, -.7, 1),
    "Build the ball stop on the table. Lay a white 15L beam across. Push black pins from above into holes 6 and 8 from the left. Press the short arm of a white L beam onto holes 6 to 8, long arm to the front."
    "|Bygg ballstopperen på bordet. Legg en hvit 15L-bjelke på tvers. Skyv svarte pinner ovenfra inn i hull 6 og 8 fra venstre. Trykk den korte armen av en hvit L-bjelke på hull 6 til 8, med den lange armen framover."
    "|Соберите упор для мячей на столе. Положите поперёк белую балку 15L. Сверху вставьте чёрные штифты в отверстия 6 и 8 слева. Наденьте короткое плечо белой угловой балки на отверстия 6–8, длинным плечом вперёд."
    "|Baue den Ballstopper auf dem Tisch. Lege einen weißen 15L-Balken quer hin. Stecke von oben schwarze Stifte in Loch 6 und 8 von links. Drücke den kurzen Arm eines weißen Winkelbalkens auf Loch 6 bis 8, der lange Arm zeigt nach vorn.",
    (STAY, [p(32278, 15, 0, 2, 3, "zyX")]), ((0, -60, 0), [p(2780, 0, x, 1.5, 3, "yxZ") for x in (0, 2)]), ((0, -130, 0), [p(32526, 15, 0, 1, 7, "xYZ")]), show=[])
stop += add((.35, -.7, 1),
    "Push black pins from above into the third and the last hole of the long arm. Press a grey 11L beam onto them with holes 2 and 4, counted from the back. It divides the two lanes."
    "|Skyv svarte pinner ovenfra inn i det tredje og det siste hullet i den lange armen. Trykk en grå 11L-bjelke på dem med hull 2 og 4, talt bakfra. Den skiller de to banene."
    "|Сверху вставьте чёрные штифты в третье и последнее отверстия длинного плеча. Наденьте на них серую балку 11L отверстиями 2 и 4, считая сзади. Она разделяет две дорожки."
    "|Stecke von oben schwarze Stifte in das dritte und das letzte Loch des langen Arms. Drücke einen grauen 11L-Balken mit Loch 2 und 4, von hinten gezählt, darauf. Er trennt die zwei Bahnen.",
    ((0, -60, 0), [p(2780, 0, 0, .5, z, "yxZ") for z in (5, 7)]), ((0, -130, 0), [p(32525, 71, 0, 0, 9)]), show=stop)
stop += add((.55, .35, 1),
    "Push black pins from above into both end holes of the white beam. Press the ball stop from below into the last hole under each side wall."
    "|Skyv svarte pinner ovenfra inn i begge endehullene i den hvite bjelken. Trykk ballstopperen nedenfra inn i det bakerste hullet under hver sidevegg."
    "|Сверху вставьте чёрные штифты в оба крайних отверстия белой балки. Снизу вдавите упор в последнее отверстие под каждой боковой стенкой."
    "|Stecke von oben schwarze Stifte in beide Endlöcher des weißen Balkens. Drücke den Ballstopper von unten in das hinterste Loch unter jeder Seitenwand.",
    ((0, 60, 0), both(2780, 0, 7, 1.5, 3, "yxZ")), carry=[((0, 130, 0), stop)])


# The paddle shaft is turned 15 degrees so that its gear meshes with the gear of the motor.
def paddle(x):
    return turned(p(32140, *((71, x, -3, 11, "zXY") if abs(x) == 3 else (4, x, -3, 11, "ZXy"))), 15)


def shaft(*rows):
    return [turned(p(*row), 15) for row in rows]


INSIDE = -.5, -.6, 1
drive = add(INSIDE,
    "Put a small black gear flush on the end of a grey 9L axle. Seen from the front, push it from the left through the first upper side hole of the wall. Thread on two grey bushes inside the wall."
    "|Sett et lite svart tannhjul helt ytterst på en grå 9L-aksel. Sett forfra skyver du den fra venstre gjennom det første øvre sidehullet i veggen. Tre på to grå bøssinger innenfor veggen."
    "|Наденьте маленькую чёрную шестерню вровень с концом серой оси 9L. Если смотреть спереди, вставьте ось слева через первое верхнее боковое отверстие стенки. С внутренней стороны стенки наденьте две серые втулки."
    "|Stecke ein kleines schwarzes Zahnrad bündig auf das Ende einer grauen 9L-Achse. Schiebe sie von vorn gesehen von links durch das erste obere Seitenloch der Wand. Fädle innen an der Wand zwei graue Buchsen auf.",
    ((230, 0, 0), shaft((60485, 71, 4, -3, 11))), ((280, 0, 0), shaft((32270, 0, 8, -3, 11, "zyX"))),
    *(((way, 0, 0), shaft((3713, 71, x, -3, 11, "zyX"))) for x, way in ((6, -30), (5, -44))), zoom=130)
blades = drive + add(INSIDE,
    "Pull the axle back level with the last bush. In front of it, hold a red, a grey and a red small L beam and a bush in a row. Red points down, grey up. Push the axle through the cross holes and the bush."
    "|Trekk akselen tilbake til den er jevn med den siste bøssingen. Hold en rød, en grå og en rød liten L-bjelke og en bøssing på rad foran den. Rød peker ned, grå opp. Skyv akselen gjennom krysshullene og bøssingen."
    "|Оттяните ось назад вровень с последней втулкой. Держите перед ней в ряд красную, серую и красную маленькие угловые балки и втулку. Красные смотрят вниз, серая вверх. Проденьте ось через крестовые отверстия и втулку."
    "|Ziehe die Achse zurück, bis sie bündig mit der letzten Buchse ist. Halte einen roten, einen grauen und einen roten kleinen Winkelbalken und eine Buchse in einer Reihe davor. Rot zeigt nach unten, Grau nach oben. Schiebe die Achse durch die Kreuzlöcher und die Buchse.",
    *((STAY, [paddle(x)]) for x in (4, 3, 2)), (STAY, shaft((3713, 71, 1, -3, 11, "zyX"))), carry=[((104, 0, 0), drive[:2], True)],
    arrows=[[(245, -92, 222), (170, -92, 222)]], zoom=130)
follow = add((.5, -.6, 1),
    "Push the red sleeve halfway onto the end of the grey axle. Put a grey bush flush on the end of a black 8L axle. Push it from the right through the same hole of the other wall. Thread on two grey bushes."
    "|Skyv den røde hylsen halvveis inn på enden av den grå akselen. Sett en grå bøssing helt ytterst på en svart 8L-aksel. Skyv den fra høyre gjennom det samme hullet i den andre veggen. Tre på to grå bøssinger."
    "|Наденьте красную муфту до половины на конец серой оси. Наденьте серую втулку вровень с концом чёрной оси 8L. Вставьте её справа через такое же отверстие другой стенки. Наденьте две серые втулки."
    "|Schiebe die rote Hülse halb auf das Ende der grauen Achse. Stecke eine graue Buchse bündig auf das Ende einer schwarzen 8L-Achse. Schiebe sie von rechts durch das gleiche Loch der anderen Wand. Fädle zwei graue Buchsen auf.",
    ((-230, 0, 0), shaft((3707, 0, -4.5, -3, 11))), ((-280, 0, 0), shaft((3713, 71, -8, -3, 11, "zyX"))), ((-40, 0, 0), shaft((59443, 4, -.5, -3, 11, "zyX"))),
    *(((way, 0, 0), shaft((3713, 71, x, -3, 11, "zyX"))) for x, way in ((-6, 30), (-5, 44))), zoom=130)
blades += follow + add((.5, -.6, 1),
    "Pull the black axle back the same way. Between the bushes and the sleeve, hold a red, a grey and a red small L beam. Red points down, grey up, as on the left. Push the axle through them and halfway into the sleeve."
    "|Trekk den svarte akselen tilbake på samme måte. Hold en rød, en grå og en rød liten L-bjelke mellom bøssingene og hylsen. Rød peker ned, grå opp, som til venstre. Skyv akselen gjennom dem og halvveis inn i hylsen."
    "|Так же оттяните чёрную ось назад. Держите между втулками и муфтой красную, серую и красную маленькие угловые балки. Красные смотрят вниз, серая вверх, как слева. Проденьте ось через них и вдвиньте до половины в муфту."
    "|Ziehe die schwarze Achse genauso zurück. Halte einen roten, einen grauen und einen roten kleinen Winkelbalken zwischen die Buchsen und die Hülse. Rot zeigt nach unten, Grau nach oben, wie links. Schiebe die Achse hindurch und halb in die Hülse.",
    *((STAY, [paddle(x)]) for x in (-4, -3, -2)), carry=[((-84, 0, 0), follow[:2], True)], arrows=[[(-240, -92, 222), (-168, -92, 222)]], zoom=130)
add(LEFT,
    "On top of the left wall, count the holes from the front. Push the short ends of two long blue pins into holes 2 and 3. Push a black pin into hole 4."
    "|Tell hullene på oversiden av den venstre veggen forfra. Skyv den korte enden av to lange blå pinner inn i hull 2 og 3. Skyv en svart pinne inn i hull 4."
    "|Сверху на левой стенке считайте отверстия спереди. Вставьте два длинных синих штифта коротким концом в отверстия 2 и 3. Вставьте чёрный штифт в отверстие 4."
    "|Zähle oben auf der linken Wand die Löcher von vorn. Stecke zwei lange blaue Stifte mit dem kurzen Ende in Loch 2 und 3. Stecke einen schwarzen Stift in Loch 4.",
    ((0, -60, 0), [p(6558, 1, 7, -4, z, "Yxz") for z in (12, 10)] + [p(2780, 0, 7, -3.5, 8, "yxZ")]), zoom=130)
add(LEFT,
    "Press a grey 5 × 7 frame flat onto the three pins. The hole in its rear corner goes onto the black pin. The frame sticks out to the left."
    "|Trykk en grå 5 × 7-ramme flatt på de tre pinnene. Hullet i det bakre hjørnet skal på den svarte pinnen. Rammen stikker ut til venstre."
    "|Наденьте плашмя на три штифта серую рамку 5 × 7. Отверстие в её заднем углу идёт на чёрный штифт. Рамка выступает влево."
    "|Drücke einen grauen 5 × 7-Rahmen flach auf die drei Stifte. Das Loch in seiner hinteren Ecke kommt auf den schwarzen Stift. Der Rahmen steht nach links über.",
    ((0, -90, 0), [p(64179, 71, 9, -4, 11)]), zoom=150)
unit = add((.8, -.45, 1),
    "Build the motor unit on the table. Push black pins into two opposite round holes in the face of the medium motor. Press the middle hole of a grey 5L beam onto each pin."
    "|Bygg motordelen på bordet. Skyv svarte pinner inn i to motstående runde hull i enden av den mellomstore motoren. Trykk det midterste hullet i en grå 5L-bjelke på hver pinne."
    "|Соберите узел мотора на столе. Вставьте чёрные штифты в два противоположных круглых отверстия на торце среднего мотора. На каждый штифт наденьте среднее отверстие серой балки 5L."
    "|Baue die Motoreinheit auf dem Tisch. Stecke schwarze Stifte in zwei gegenüberliegende runde Löcher in der Stirnseite des mittleren Motors. Drücke auf jeden Stift das mittlere Loch eines grauen 5L-Balkens.",
    (STAY, [p(99455, 15, 9, -5.5, 11, "XZY")]), ((0, 60, 0), [p(2780, 0, 9, -5.5, z, "yxZ") for z in (10, 12)]), ((0, 130, 0), [p(32316, 71, 9, -5, z, "zyX") for z in (10, 12)]), show=[], up=(1, 0, 0))
unit += add((.8, -.45, 1),
    "Push a black 4L axle into the red hub of the motor. Slide on a grey bush, a small black gear and another grey bush."
    "|Skyv en svart 4L-aksel inn i det røde navet på motoren. Tre på en grå bøssing, et lite svart tannhjul og en grå bøssing til."
    "|Вставьте чёрную ось 4L в красную ступицу мотора. Наденьте серую втулку, маленькую чёрную шестерню и ещё одну серую втулку."
    "|Schiebe eine schwarze 4L-Achse in die rote Nabe des Motors. Schiebe eine graue Buchse, ein kleines schwarzes Zahnrad und noch eine graue Buchse auf.",
    ((0, 60, 0), [p(3705, 0, 9, -4.5, 11, "yxZ")]), *(((0, way, 0), [p(pid, c, 9, y, 11, "xZy")]) for pid, c, y, way in ((3713, 71, -5, 140), (32270, 0, -4, 165), (3713, 71, -3, 190))), show=unit, up=(1, 0, 0))
add((.9, -.6, 1),
    "Push black pins from above into the second and third hole of the frame's outer edge."
    "|Skyv svarte pinner ovenfra inn i det andre og tredje hullet i ytterkanten av rammen."
    "|Сверху вставьте чёрные штифты во второе и третье отверстия наружного края рамки."
    "|Stecke von oben schwarze Stifte in das zweite und dritte Loch des äußeren Rands des Rahmens.",
    ((0, -60, 0), [p(2780, 0, 11, -4.5, z, "yxZ") for z in (10, 12)]), show=range(min(unit)), zoom=130)
add((.9, -.35, 1),
    "Lower the motor unit onto the four pins. Turn the paddle shaft a little until the two gears mesh. Press the grey 5L beams down onto the frame."
    "|Senk motordelen ned på de fire pinnene. Drei skovlakselen litt til de to tannhjulene griper i hverandre. Trykk de grå 5L-bjelkene ned på rammen."
    "|Опустите узел мотора на четыре штифта. Немного поверните вал с лопастями, чтобы обе шестерни зацепились. Прижмите серые балки 5L к рамке."
    "|Senke die Motoreinheit auf die vier Stifte. Drehe die Schaufelwelle ein wenig, bis die zwei Zahnräder ineinandergreifen. Drücke die grauen 5L-Balken auf den Rahmen.",
    carry=[((0, -140, 0), unit)], zoom=130)
add((.2, -.45, 1),
    "Connect the medium motor to port D with the 25 cm cable. Lead the cable over the EV3, clear of the paddles."
    "|Koble den mellomstore motoren til port D med kabelen på 25 cm. Legg kabelen over EV3-en, unna skovlene."
    "|Подключите средний мотор к порту D кабелем 25 см. Проведите кабель над EV3, подальше от лопастей."
    "|Verbinde den mittleren Motor mit dem 25-cm-Kabel mit Anschluss D. Führe das Kabel über den EV3, weg von den Schaufeln.",
    carry=[(STAY, [0, unit[0]])], arrows=[[(180, -299, 222), (180, -345, 215), (150, -350, 170), (90, -285, 110), (40, -200, 78), (29, -165, 66), (27, -130, 57)]], zoom=30)
add((.45, -.45, 1),
    "Turn the shaft by hand. The paddles must not touch anything."
    "|Drei akselen for hånd. Skovlene skal ikke ta borti noe."
    "|Поверните вал рукой. Лопасти не должны ничего задевать."
    "|Drehe die Welle von Hand. Die Schaufeln dürfen nichts berühren.",
    carry=[(STAY, blades)], arrows=[[(0, -60 - 95*sin(a*pi/180), 220 + 95*cos(a*pi/180)) for a in range(-20, 100, 12)]], zoom=130)
build(__file__, "Twin Ball Collector", steps, "2 × 35 cm, 1 × 25 cm", [
    ("The robot collects two table tennis balls of 40 mm, one in each lane. Drive slowly at the balls while the paddles turn. A paddle rolls the ball back to the white stop beam.",
     "Roboten samler to bordtennisballer på 40 mm, en i hver bane. Kjør sakte mot ballene mens skovlene går rundt. En skovl ruller ballen bak til den hvite stoppbjelken.",
     "Робот собирает два мяча для настольного тенниса диаметром 40 мм, по одному на каждой дорожке. Медленно подъезжайте к мячам, пока лопасти вращаются. Лопасть закатывает мяч назад к белой балке-упору.",
     "Der Roboter sammelt zwei Tischtennisbälle mit 40 mm, einen in jeder Bahn. Fahre langsam auf die Bälle zu, während sich die Schaufeln drehen. Eine Schaufel rollt den Ball nach hinten zum weißen Anschlagbalken."),
    ("You need sets 45544 and 45560. Cables: 2 × 35 cm, left large motor to port B and right large motor to port C, seen from behind. 1 × 25 cm, medium motor to port D.",
     "Du trenger settene 45544 og 45560. Kabler: 2 × 35 cm, venstre store motor til port B og høyre store motor til port C, sett bakfra. 1 × 25 cm, mellomstor motor til port D.",
     "Нужны наборы 45544 и 45560. Кабели: 2 × 35 см, левый большой мотор в порт B и правый большой мотор в порт C, если смотреть сзади. 1 × 25 см, средний мотор в порт D.",
     "Du brauchst die Sets 45544 und 45560. Kabel: 2 × 35 cm, linker großer Motor an Anschluss B und rechter großer Motor an Anschluss C, von hinten gesehen. 1 × 25 cm, mittlerer Motor an Anschluss D."),
    ("A positive speed on motors B and C drives forward, paddles first. A negative speed on motor D rolls the balls in, a positive speed pushes them out. Try it at low speed first. If the balls roll out instead of in, swap the signs.",
     "Positiv fart på motor B og C kjører framover med skovlene først. Negativ fart på motor D ruller ballene inn, positiv fart skyver dem ut. Prøv med lav fart først. Hvis ballene ruller ut i stedet for inn, bytter du fortegn.",
     "Положительная скорость моторов B и C — движение вперёд, лопастями вперёд. Отрицательная скорость мотора D закатывает мячи внутрь, положительная выталкивает их. Сначала попробуйте на малой скорости. Если мячи выкатываются, поменяйте знаки.",
     "Eine positive Geschwindigkeit an Motor B und C fährt vorwärts, Schaufeln voran. Eine negative Geschwindigkeit an Motor D rollt die Bälle herein, eine positive schiebt sie hinaus. Probiere es zuerst mit wenig Tempo. Wenn die Bälle hinausrollen statt herein, tausche die Vorzeichen."),
    ("Stop the shaft with the red or the grey paddles pointing down. Then the balls cannot roll out. The USB socket is at the front beside port D.",
     "Stopp akselen med de røde eller de grå skovlene pekende ned. Da kan ikke ballene rulle ut. USB-kontakten er foran ved siden av port D.",
     "Останавливайте вал так, чтобы красные или серые лопасти смотрели вниз. Тогда мячи не выкатятся. Гнездо USB находится спереди рядом с портом D.",
     "Halte die Welle so an, dass die roten oder die grauen Schaufeln nach unten zeigen. Dann können die Bälle nicht herausrollen. Die USB-Buchse ist vorn neben Anschluss D."), chassis.BATTERY],
      cover=(.65, -.5, 1), front=(.05, -.2, 1), back=(-.1, -.4, -1), underside=(.5, 1, .6))
