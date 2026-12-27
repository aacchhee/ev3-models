"""Twin-belt Collector, our own robot with two upright belts that pull a box in. Static model, not built yet."""
from math import atan2, cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import chassis
from chassis import FRONT, LEFT, both, p
from ownguide import Steps, apart, build

steps = Steps()
add = steps.add
STAY = 0, 0, 0


def turned(row, degrees):
    """Turn a part on the cross shaft about X."""
    c, s = cos(degrees*pi/180), sin(degrees*pi/180)
    m = row[5]
    return (*row[:5], (*m[:3], *(c*a - s*b for a, b in zip(m[3:6], m[6:])), *(s*a + c*b for a, b in zip(m[3:6], m[6:]))))


def belt(x, y, z, length):
    """Closed belt of 57518 links round two upright axles, one at z and one at z + length."""
    r, straight = .75/sin(pi/10), round(length/1.5)
    path = [(-r, length - 1.5*k) for k in range(straight)]
    path += [(-r*cos(k*pi/5), -r*sin(k*pi/5)) for k in range(5)]
    path += [(r, 1.5*k) for k in range(straight)]
    path += [(r*cos(k*pi/5), length + r*sin(k*pi/5)) for k in range(5)]
    links = []
    for (u, w), (u1, w1) in zip(path, path[1:] + path[:1]):
        a = atan2(u1 - u, w - w1)
        c, s = cos(a), sin(a)
        links.append(("57518", 0, (x - u)*20, y*20, (z + w)*20, (0, -c, s, 1, 0, 0, 0, s, c)))
    return links


chassis.long_front(steps)
drives = chassis.motors(steps)
chassis.rear_bar(steps)
chassis.wheels(steps)
# Cross shaft with a bevel gear at each end, between two L beams. Both stop beams hang behind it.
add(FRONT,
    "Push black pins from inside into holes 2 and 3 of the white beams. Count from the front."
    "|Skyv svarte pinner innenfra inn i hull 2 og 3 i de hvite bjelkene. Tell forfra."
    "|Изнутри вставьте чёрные штифты в отверстия 2 и 3 белых балок. Считайте спереди."
    "|Stecke von innen schwarze Stifte in Loch 2 und 3 der weißen Balken. Zähle von vorn.",
    *apart((-45, 0, 0), [q for z in (5, 6) for q in both(2780, 0, 4.5, -7, z)]))
chassis.cables(steps, drives, [(140, -61, -249), (146, -75, -272), (152, -140, -240), (150, -178, -80), (128, -190, 15), (68, -200, 60), (0, -180, 68), (0, -130, 57)],
    "Lead the cables up between the white beams and back over the motors."
    "|Legg kablene opp mellom de hvite bjelkene og bakover over motorene."
    "|Проведите кабели вверх между белыми балками и назад над моторами."
    "|Führe die Kabel zwischen den weißen Balken nach oben und über die Motoren nach hinten.")
add(FRONT,
    "Press a grey L beam from inside onto the two pins on each side. Its corner is in front. The short arm points back, the long arm down."
    "|Trykk en grå L-bjelke innenfra på de to pinnene på hver side. Hjørnet er foran. Den korte armen peker bakover, den lange nedover."
    "|С каждой стороны изнутри наденьте на два штифта серую угловую балку. Угол спереди. Короткое плечо смотрит назад, длинное вниз."
    "|Drücke auf jeder Seite von innen einen grauen Winkelbalken auf die zwei Stifte. Die Ecke ist vorn. Der kurze Arm zeigt nach hinten, der lange nach unten.",
    *apart((-50, 0, 0), both(32526, 71, 4, -3, 6, "ZxY")))
for side, eye, pins, beam, words in (
        (1, (-.55, -.6, 1), -60, -60, ("left", "venstre", "левой", "linken")),
        (-1, (.55, -.6, 1), 45, 54, ("right", "høyre", "правой", "rechten"))):
    add(eye,
        "Look from the front. Push the short ends of two long blue pins from inside into the two lowest holes of the {} L beam."
        "|Se forfra. Skyv den korte enden av to lange blå pinner innenfra inn i de to nederste hullene i den {} L-bjelken."
        "|Смотрите спереди. Изнутри вставьте два длинных синих штифта коротким концом в два нижних отверстия {} угловой балки."
        "|Schau von vorn. Stecke von innen zwei lange blaue Stifte mit dem kurzen Ende in die zwei untersten Löcher des {} Winkelbalkens.".format(*words),
        ((pins, 0, 0), [q for y in (-4, -3) for q in both(6558, 1, 3, y, 6, "XyZ", "xyz") if q[2]*side > 0]), zoom=170)
    add(eye,
        "Slide a grey 3L beam onto the two blue pins, with its two lower holes."
        "|Tre en grå 3L-bjelke på de to blå pinnene, med de to nederste hullene."
        "|Наденьте на два синих штифта серую балку 3L двумя нижними отверстиями."
        "|Schiebe einen grauen 3L-Balken mit den zwei unteren Löchern auf die zwei blauen Stifte.",
        ((beam, 0, 0), [q for q in both(32523, 71, 3, -4, 6, "ZXy") if q[2]*side > 0]), zoom=170)
    add(eye,
        "Slide a grey 7L beam onto the blue pins, with its two top holes. It will stop the box."
        "|Tre en grå 7L-bjelke på de blå pinnene, med de to øverste hullene. Den skal stoppe esken."
        "|Наденьте на синие штифты серую балку 7L двумя верхними отверстиями. Она будет останавливать коробку."
        "|Schiebe einen grauen 7L-Balken mit den zwei obersten Löchern auf die blauen Stifte. Er hält später die Schachtel an.",
        ((beam, 0, 0), [q for q in both(32524, 71, 2, -1, 6, "ZXy") if q[2]*side > 0]), zoom=170)
shaft = sum(len(s["parts"]) for s in steps)
add((.35, -.5, 1),
    "Build the two halves of the cross shaft on the table. Push a small black gear flush onto the end of a black 6L axle and onto the end of a grey 5L axle."
    "|Bygg de to halvdelene av tverrakselen på bordet. Skyv et lite svart tannhjul helt ytterst på en svart 6L-aksel og på en grå 5L-aksel."
    "|Соберите на столе две половины поперечного вала. Наденьте по маленькой чёрной шестерне вровень с концом чёрной оси 6L и серой оси 5L."
    "|Baue die zwei Hälften der Querwelle auf dem Tisch. Schiebe je ein kleines schwarzes Zahnrad bündig auf das Ende einer schwarzen 6L-Achse und einer grauen 5L-Achse.",
    ((-30, 0, 0), [turned(p(3706, 0, -2.5, -5, 6), 15)]), ((30, 0, 0), [turned(p(32073, 71, 3, -5, 6), 15)]), *apart((90, 0, 0), [turned(q, 15) for q in both(32270, 0, 5, -5, 6, "zyX")]), show=[])
add((.35, -.5, 1),
    "Look from the front. Push the black axle from the right and the grey one from the left through the middle holes of the L beams. Hold the red sleeve in between and push both axles halfway in. The shaft must turn easily."
    "|Se forfra. Skyv den svarte akselen fra høyre og den grå fra venstre gjennom de midterste hullene i L-bjelkene. Hold den røde hylsen imellom og skyv begge akslene halvveis inn. Akselen skal gå lett."
    "|Смотрите спереди. Вставьте чёрную ось справа и серую слева через средние отверстия угловых балок. Держите между ними красную муфту и вдвиньте обе оси до половины. Вал должен легко вращаться."
    "|Schau von vorn. Schiebe die schwarze Achse von rechts und die graue von links durch die mittleren Löcher der Winkelbalken. Halte die rote Hülse dazwischen und schiebe beide Achsen halb hinein. Die Welle muss leicht laufen.",
    (STAY, [turned(p(59443, 4, .5, -5, 6, "zyX"), 15)]), carry=[((-150, 0, 0), [shaft, shaft + 3]), ((130, 0, 0), [shaft + 1, shaft + 2])], zoom=110)
frames = add(LEFT,
    "Push black pins from outside into holes 1 and 4 of the white beams. Press a grey 5 × 11 frame flat onto them on each side. Of the side holes on its inner edge, use the last one and the fifth from the front."
    "|Skyv svarte pinner utenfra inn i hull 1 og 4 i de hvite bjelkene. Trykk en grå 5 × 11-ramme flatt på dem på hver side. Av sidehullene i innerkanten bruker du det bakerste og det femte forfra."
    "|Снаружи вставьте чёрные штифты в отверстия 1 и 4 белых балок. С каждой стороны наденьте на них плашмя серую рамку 5 × 11. Из боковых отверстий внутреннего края используйте последнее и пятое спереди."
    "|Stecke von außen schwarze Stifte in Loch 1 und 4 der weißen Balken. Drücke auf jeder Seite einen grauen 5 × 11-Rahmen flach darauf. Nimm von den Seitenlöchern am inneren Rand das hinterste und das fünfte von vorn.",
    *apart((60, 0, 0), [q for z in (4, 7) for q in both(2780, 0, 5.5, -7, z)]), *apart((130, 0, 0), both(64178, 71, 8, -7, 9)))
add((.55, -.45, 1),
    "Count the side holes of both frames from the front. Push black pins from inside into holes 1 and 2 of the inner edge. Push black pins from outside into holes 2 and 6 of the outer edge."
    "|Tell sidehullene i begge rammene forfra. Skyv svarte pinner innenfra inn i hull 1 og 2 i innerkanten. Skyv svarte pinner utenfra inn i hull 2 og 6 i ytterkanten."
    "|Считайте боковые отверстия обеих рамок спереди. Изнутри вставьте чёрные штифты в отверстия 1 и 2 внутреннего края. Снаружи вставьте чёрные штифты в отверстия 2 и 6 наружного края."
    "|Zähle die Seitenlöcher beider Rahmen von vorn. Stecke von innen schwarze Stifte in Loch 1 und 2 des inneren Rands. Stecke von außen schwarze Stifte in Loch 2 und 6 des äußeren Rands.",
    *apart((60, 0, 0), [q for z in (13, 5) for q in both(2780, 0, 10.5, -7, z)]), *apart((-45, 0, 0), [q for z in (14, 13) for q in both(2780, 0, 5.5, -7, z)]))
low = add((.45, -.6, 1),
    "Lay two more grey 5 × 11 frames flat on the table. Push black pins into side holes 2 and 6 of the outer edge and into side hole 1 of the inner edge. Count from the front. The two frames are mirrored."
    "|Legg to grå 5 × 11-rammer til flatt på bordet. Skyv svarte pinner inn i sidehull 2 og 6 i ytterkanten og i sidehull 1 i innerkanten. Tell forfra. De to rammene er speilvendt."
    "|Положите плашмя на стол ещё две серые рамки 5 × 11. Вставьте чёрные штифты в боковые отверстия 2 и 6 наружного края и в боковое отверстие 1 внутреннего края. Считайте спереди. Две рамки зеркальны."
    "|Lege noch zwei graue 5 × 11-Rahmen flach auf den Tisch. Stecke schwarze Stifte in die Seitenlöcher 2 und 6 des äußeren Rands und in Seitenloch 1 des inneren Rands. Zähle von vorn. Die zwei Rahmen sind spiegelbildlich.",
    (STAY, both(64178, 71, 8, -3, 9)), *apart((60, 0, 0), [q for z in (13, 5) for q in both(2780, 0, 10.5, -3, z)]),
    *apart((-60, 0, 0), both(2780, 0, 5.5, -3, 14)), show=[])
add((.45, -.5, 1),
    "Hold a frame with three pins under the upper frame on each side. Press a grey L beam from inside onto the pins of both frames, corner at the top in front, short arm back. Hold the lower frames until the next step."
    "|Hold en ramme med tre pinner under den øvre rammen på hver side. Trykk en grå L-bjelke innenfra på pinnene i begge rammene, med hjørnet øverst foran og den korte armen bakover. Hold de nedre rammene til neste steg."
    "|С каждой стороны держите рамку с тремя штифтами под верхней рамкой. Изнутри наденьте серую угловую балку на штифты обеих рамок, углом вверх и вперёд, коротким плечом назад. Держите нижние рамки до следующего шага."
    "|Halte auf jeder Seite einen Rahmen mit drei Stiften unter den oberen Rahmen. Drücke von innen einen grauen Winkelbalken auf die Stifte beider Rahmen, die Ecke oben vorn, der kurze Arm nach hinten. Halte die unteren Rahmen bis zum nächsten Schritt fest.",
    *apart((-60, 0, 0), both(32526, 71, 5, -3, 14, "ZxY")), carry=[(STAY, low)])
add((.8, -.4, 1),
    "On the outside, press a grey 5L beam onto the two rear pins on each side. Press a grey 11L beam onto the two front pins with holes 1 and 5 from the top. Its lower end is a foot, just above the floor."
    "|På yttersiden trykker du en grå 5L-bjelke på de to bakre pinnene på hver side. Trykk en grå 11L-bjelke på de to fremre pinnene med hull 1 og 5 ovenfra. Den nedre enden er en fot, like over gulvet."
    "|Снаружи с каждой стороны наденьте серую балку 5L на два задних штифта. На два передних штифта наденьте серую балку 11L отверстиями 1 и 5, считая сверху. Её нижний конец — опора над самым полом."
    "|Drücke außen auf jeder Seite einen grauen 5L-Balken auf die zwei hinteren Stifte. Drücke einen grauen 11L-Balken mit Loch 1 und 5 von oben auf die zwei vorderen Stifte. Sein unteres Ende ist ein Fuß knapp über dem Boden.",
    *apart((100, 0, 0), both(32316, 71, 11, -5, 5, "ZXy") + both(32525, 71, 11, -2, 13, "ZXy")))
add((.04, -.3, 1),
    "Push a black pin from above into the inner edge of each lower frame, second hole from the front. Slide a white 15L beam in from the side between the upper and lower frames. Press it down onto the pins with holes 2 and 14."
    "|Skyv en svart pinne ovenfra inn i innerkanten av hver nedre ramme, andre hull forfra. Skyv en hvit 15L-bjelke inn fra siden mellom de øvre og nedre rammene. Trykk den ned på pinnene med hull 2 og 14."
    "|Сверху вставьте чёрный штифт во внутренний край каждой нижней рамки, во второе отверстие спереди. Вдвиньте сбоку белую балку 15L между верхними и нижними рамками. Прижмите её к штифтам отверстиями 2 и 14."
    "|Stecke von oben einen schwarzen Stift in den inneren Rand jedes unteren Rahmens, zweites Loch von vorn. Schiebe einen weißen 15L-Balken von der Seite zwischen die oberen und unteren Rahmen. Drücke ihn mit Loch 2 und 14 auf die Stifte.",
    ((0, -34, 0), both(2780, 0, 6, -3.5, 10, "yxZ")), ((330, -25, 0), [p(32278, 15, 0, -4, 10, "zyX")], True),
    arrows=[[(176, -105, 200), (128, -105, 200)]], zoom=70)
V = "xZy"


def below(z):
    """What goes onto both upright axles at z from below."""
    return [((0, way, 0), both(pid, 0 if pid == 57519 else 71, 6, y, z, axis))
            for pid, y, way, axis in ((3713, -1.95, 114, V), (3713, -.95, 128, V), (57519, .5, 142, "ZXy"), (3713, 1.95, 156, V))]


drive = add((-.35, -.12, 1),
    "Seen from the front, push a black 12L axle down through the rear inner hole of the left upper frame. Thread on a small black gear and two grey bushes. Push it on into the lower frame. Turn the cross shaft until the gears mesh."
    "|Sett forfra skyver du en svart 12L-aksel ned gjennom det bakerste indre hullet i den venstre øvre rammen. Tre på et lite svart tannhjul og to grå bøssinger. Skyv akselen videre inn i den nedre rammen. Drei tverrakselen til tannhjulene griper i hverandre."
    "|Если смотреть спереди, вставьте чёрную ось 12L сверху через заднее внутреннее отверстие левой верхней рамки. Наденьте маленькую чёрную шестерню и две серые втулки. Протолкните ось дальше в нижнюю рамку. Поворачивайте поперечный вал, пока шестерни не зацепятся."
    "|Schiebe von vorn gesehen eine schwarze 12L-Achse von oben durch das hinterste innere Loch des linken oberen Rahmens. Fädle ein kleines schwarzes Zahnrad und zwei graue Buchsen auf. Schiebe die Achse weiter in den unteren Rahmen. Drehe die Querwelle, bis die Zahnräder ineinandergreifen.",
    ((0, -215, 0), [p(3708, 0, 6, -3.5, 6, "yxZ")]), (STAY, [p(32270, 0, 6, -6, 6, V)] + [p(3713, 71, 6, y, 6, V) for y in (-5, -4)]), zoom=110)
drive += add((.35, -.12, 1),
    "Push a black 10L axle down through the same hole on the right. Thread on a small black gear and two grey bushes. Push the axle on into the lower frame. Turn the cross shaft until the gears mesh here too."
    "|Skyv en svart 10L-aksel ned gjennom det samme hullet på høyre side. Tre på et lite svart tannhjul og to grå bøssinger. Skyv akselen videre inn i den nedre rammen. Drei tverrakselen til tannhjulene griper i hverandre her også."
    "|Справа вставьте сверху чёрную ось 10L через такое же отверстие. Наденьте маленькую чёрную шестерню и две серые втулки. Протолкните ось дальше в нижнюю рамку. Поворачивайте поперечный вал, пока и здесь шестерни не зацепятся."
    "|Schiebe rechts eine schwarze 10L-Achse von oben durch das gleiche Loch. Fädle ein kleines schwarzes Zahnrad und zwei graue Buchsen auf. Schiebe die Achse weiter in den unteren Rahmen. Drehe die Querwelle, bis die Zahnräder auch hier ineinandergreifen.",
    ((0, -215, 0), [p(3737, 0, -6, -2.5, 6, "yxZ")]), (STAY, [p(32270, 0, -6, -6, 6, V)] + [p(3713, 71, -6, y, 6, V) for y in (-5, -4)]), zoom=110)
drive += add((.6, .25, 1),
    "Under the lower frame slide two grey bushes, a black sprocket and another grey bush onto each axle. The last bush is flush with the end of the axle. The gears sit right under the upper frames and mesh with the cross shaft."
    "|Under den nedre rammen trer du to grå bøssinger, et svart kjedehjul og en grå bøssing til på hver aksel. Den siste bøssingen er i flukt med enden av akselen. Tannhjulene sitter rett under de øvre rammene og griper inn i tverrakselen."
    "|Под нижней рамкой наденьте на каждую ось две серые втулки, чёрную звёздочку и ещё одну серую втулку. Последняя втулка вровень с концом оси. Шестерни стоят прямо под верхними рамками и зацепляются с поперечным валом."
    "|Schiebe unter dem unteren Rahmen zwei graue Buchsen, ein schwarzes Kettenrad und noch eine graue Buchse auf jede Achse. Die letzte Buchse ist bündig mit dem Achsende. Die Zahnräder sitzen direkt unter den oberen Rahmen und greifen in die Querwelle.",
    *below(6), zoom=120)
drive += add((.04, -.25, 1),
    "Push a black 10L axle from above through the front hole of the inner edge of each upper frame. Slide a grey bush onto it just above the lower frame. Push the axle on through the lower frame."
    "|Skyv en svart 10L-aksel ovenfra gjennom det fremste hullet i innerkanten av hver øvre ramme. Tre en grå bøssing på den like over den nedre rammen. Skyv akselen videre gjennom den nedre rammen."
    "|Сверху вставьте чёрную ось 10L в переднее отверстие внутреннего края каждой верхней рамки. Над самой нижней рамкой наденьте на неё серую втулку. Протолкните ось дальше через нижнюю рамку."
    "|Schiebe eine schwarze 10L-Achse von oben durch das vorderste Loch im inneren Rand jedes oberen Rahmens. Schiebe knapp über dem unteren Rahmen eine graue Buchse darauf. Schiebe die Achse weiter durch den unteren Rahmen.",
    ((0, -215, 0), both(3737, 0, 6, -2.5, 12, "yxZ")), (STAY, both(3713, 71, 6, -4, 12, V)))
drive += add((.6, .25, 1),
    "Slide two grey bushes, a black sprocket and another grey bush onto each front axle from below. All four sprockets are at the same height."
    "|Tre to grå bøssinger, et svart kjedehjul og en grå bøssing til på hver fremre aksel nedenfra. Alle fire kjedehjulene er i samme høyde."
    "|Снизу наденьте на каждую переднюю ось две серые втулки, чёрную звёздочку и ещё одну серую втулку. Все четыре звёздочки находятся на одной высоте."
    "|Schiebe von unten zwei graue Buchsen, ein schwarzes Kettenrad und noch eine graue Buchse auf jede vordere Achse. Alle vier Kettenräder sind auf gleicher Höhe.",
    *below(12), zoom=120)
add((1, -.6, .7),
    "On the left, push black pins from above into holes 2 and 3 of the upper frame's inner edge. Count from the front. Lower a grey 7L beam onto them with holes 2 and 4. The long axle comes up through hole 6."
    "|På venstre side skyver du svarte pinner ovenfra inn i hull 2 og 3 i innerkanten av den øvre rammen. Tell forfra. Senk en grå 7L-bjelke ned på dem med hull 2 og 4. Den lange akselen kommer opp gjennom hull 6."
    "|Слева сверху вставьте чёрные штифты в отверстия 2 и 3 внутреннего края верхней рамки. Считайте спереди. Опустите на них серую балку 7L отверстиями 2 и 4. Длинная ось проходит вверх через отверстие 6."
    "|Stecke links von oben schwarze Stifte in Loch 2 und 3 des inneren Rands des oberen Rahmens. Zähle von vorn. Senke einen grauen 7L-Balken mit Loch 2 und 4 darauf. Die lange Achse kommt durch Loch 6 nach oben.",
    ((0, -55, 0), [p(2780, 0, 6, -7.5, z, "yxZ") for z in (8, 10)]), ((0, -120, 0), [p(32524, 71, 6, -8, 8)]), zoom=130)
motor = add((1, -.45, .7),
    "Push black pins from above into holes 5 and 7 of the grey 7L beam. Press the medium motor down onto these pins and onto the axle, red hub down. If the axle doesn't go in, turn the cross shaft a little."
    "|Skyv svarte pinner ovenfra inn i hull 5 og 7 i den grå 7L-bjelken. Trykk den mellomstore motoren ned på disse pinnene og på akselen, med det røde navet ned. Hvis akselen ikke går inn, dreier du tverrakselen litt."
    "|Сверху вставьте чёрные штифты в отверстия 5 и 7 серой балки 7L. Наденьте средний мотор на эти штифты и на ось красной ступицей вниз. Если ось не входит, немного поверните поперечный вал."
    "|Stecke von oben schwarze Stifte in Loch 5 und 7 des grauen 7L-Balkens. Drücke den mittleren Motor auf diese Stifte und auf die Achse, die rote Nabe nach unten. Wenn die Achse nicht hineingeht, drehe die Querwelle ein wenig.",
    ((0, -55, 0), [p(2780, 0, 6, -8.5, z, "yxZ") for z in (5, 7)]), ((0, -130, 0), [p(99455, 15, 6, -8.5, 6, "XZY")]), zoom=150)
add((.12, -.5, 1),
    "Connect the medium motor to port D with the 25 cm cable. Lead the cable down in front of the EV3, clear of the gears."
    "|Koble den mellomstore motoren til port D med kabelen på 25 cm. Før kabelen ned foran EV3-en, unna tannhjulene."
    "|Подключите средний мотор к порту D кабелем 25 см. Проведите кабель вниз перед EV3, подальше от шестерён."
    "|Verbinde den mittleren Motor mit dem 25-cm-Kabel mit Anschluss D. Führe das Kabel vor dem EV3 nach unten, weg von den Zahnrädern.",
    carry=[(STAY, [0, motor[-1]])], arrows=[[(120, -359, 122), (120, -405, 112), (90, -400, 95), (50, -300, 85), (30, -200, 78), (28, -165, 66), (27, -130, 57)]], zoom=30)
links = add((-.5, .45, 1),
    "Snap 18 black belt links together. Lay the strip around the two sprockets on the right, ribs outside. Close it."
    "|Klikk sammen 18 svarte belteledd. Legg båndet rundt de to kjedehjulene til høyre med ribbene ut. Lukk det."
    "|Соедините 18 чёрных звеньев гусеницы. Оберните ленту вокруг двух звёздочек справа рёбрами наружу. Замкните её."
    "|Klicke 18 schwarze Kettenglieder zusammen. Lege das Band rechts um die zwei Kettenräder, Rippen nach außen. Schließe es.",
    (STAY, belt(-6, .5, 6, 6)), zoom=170)
belts = links + add((.5, .45, 1),
    "Snap together a second strip of 18 links. Lay it around the two sprockets on the left, ribs outside, and close it."
    "|Klikk sammen et bånd til med 18 ledd. Legg det rundt de to kjedehjulene til venstre med ribbene ut, og lukk det."
    "|Соедините ещё одну ленту из 18 звеньев. Оберните её вокруг двух звёздочек слева рёбрами наружу и замкните."
    "|Klicke ein zweites Band aus 18 Gliedern zusammen. Lege es links um die zwei Kettenräder, Rippen nach außen, und schließe es.",
    (STAY, belt(6, .5, 6, 6)), zoom=170)
add((.12, .75, 1),
    "Turn a belt by hand. Both inner sides must run in the same direction. No cable may touch the wheels, gears or belts."
    "|Drei et belte for hånd. Begge innersidene skal gå i samme retning. Ingen kabel må ta borti hjulene, tannhjulene eller beltene."
    "|Поверните гусеницу рукой. Обе внутренние стороны должны двигаться в одну сторону. Кабели не должны касаться колёс, шестерён и гусениц."
    "|Drehe eine Kette von Hand. Beide Innenseiten müssen in dieselbe Richtung laufen. Kein Kabel darf Räder, Zahnräder oder Ketten berühren.",
    carry=[(STAY, belts)], arrows=[[(x, 48, 255), (x, 48, 125)] for x in (-52, 52)], zoom=90)
build(__file__, "Twin-belt Collector", steps, "2 × 35 cm, 1 × 25 cm", [
    ("Two upright belts pull a light box in from the floor and hold it. The gap between the belts is 46 mm. Use a cardboard box 47 to 48 mm wide, up to 50 mm high and up to 60 mm long.",
     "To stående belter trekker en lett eske inn fra gulvet og holder den. Åpningen mellom beltene er 46 mm. Bruk en pappeske som er 47 til 48 mm bred, opptil 50 mm høy og opptil 60 mm lang.",
     "Две вертикальные гусеницы втягивают лёгкую коробку с пола и держат её. Промежуток между гусеницами 46 мм. Возьмите картонную коробку шириной 47–48 мм, высотой до 50 мм и длиной до 60 мм.",
     "Zwei aufrechte Ketten ziehen eine leichte Schachtel vom Boden herein und halten sie fest. Der Abstand zwischen den Ketten ist 46 mm. Nimm eine Pappschachtel mit 47 bis 48 mm Breite, bis 50 mm Höhe und bis 60 mm Länge."),
    ("You need sets 45544 and 45560. Cables: 2 × 35 cm, left large motor to port B and right large motor to port C, seen from behind. 1 × 25 cm, medium motor to port D.",
     "Du trenger settene 45544 og 45560. Kabler: 2 × 35 cm, venstre store motor til port B og høyre store motor til port C, sett bakfra. 1 × 25 cm, mellomstor motor til port D.",
     "Нужны наборы 45544 и 45560. Кабели: 2 × 35 см, левый большой мотор в порт B и правый большой мотор в порт C, если смотреть сзади. 1 × 25 см, средний мотор в порт D.",
     "Du brauchst die Sets 45544 und 45560. Kabel: 2 × 35 cm, linker großer Motor an Anschluss B und rechter großer Motor an Anschluss C, von hinten gesehen. 1 × 25 cm, mittlerer Motor an Anschluss D."),
    ("A positive speed on motors B and C drives forward, belts first. A positive speed on motor D pulls the box in, a negative speed pushes it out. Half a turn moves the box 6 cm. Try it at low speed first. If the box is pushed out instead of in, swap the signs.",
     "Positiv fart på motor B og C kjører framover med beltene først. Positiv fart på motor D trekker esken inn, negativ fart skyver den ut. En halv omdreining flytter esken 6 cm. Prøv med lav fart først. Hvis esken skyves ut i stedet for inn, bytter du fortegn.",
     "Положительная скорость моторов B и C — движение вперёд, гусеницами вперёд. Положительная скорость мотора D втягивает коробку, отрицательная выталкивает. Пол-оборота передвигают коробку на 6 см. Сначала попробуйте на малой скорости. Если коробка выталкивается, поменяйте знаки.",
     "Eine positive Geschwindigkeit an Motor B und C fährt vorwärts, Ketten voran. Eine positive Geschwindigkeit an Motor D zieht die Schachtel herein, eine negative schiebt sie hinaus. Eine halbe Umdrehung bewegt die Schachtel 6 cm. Probiere es zuerst mit wenig Tempo. Wenn die Schachtel hinausgeschoben wird, tausche die Vorzeichen."),
    ("Stop the belts when the box reaches the two grey stop beams. Keep fingers, hair and cables away from the belts. The USB socket is at the front beside port D.",
     "Stopp beltene når esken når de to grå stoppbjelkene. Hold fingre, hår og kabler unna beltene. USB-kontakten er foran ved siden av port D.",
     "Остановите гусеницы, когда коробка дойдёт до двух серых балок-упоров. Держите пальцы, волосы и кабели подальше от гусениц. Гнездо USB находится спереди рядом с портом D.",
     "Halte die Ketten an, wenn die Schachtel die zwei grauen Anschlagbalken erreicht. Halte Finger, Haare und Kabel von den Ketten fern. Die USB-Buchse ist vorn neben Anschluss D."), chassis.BATTERY],
      cover=(.65, -.5, 1), front=(.05, -.2, 1), back=(-.1, -.4, -1), underside=(.5, 1, .6))
