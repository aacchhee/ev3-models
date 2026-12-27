"""Rocking Ice Bird, our own upright bird that nods on its two ankles. Static model, not built yet."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ownguide import build, cable
from walkers import CABLES, SIDES, XY, XZ, both, fill, head_unit, p, step

a = 20  # Z of the ankles, below the centre of mass
BACK = (0, 0, -1)  # up while the robot lies on its back
ev3 = p(95646, 15, 0, 0, 0, "xzY")
top = head_unit(95652, -200, a - 80, upright=True)
sensor = top[0]["parts"][0]


def beam(d, text, **drawing):
    return step([p(32278, 15, d*100, -60, a, XY)], text, **drawing)


def motor(d):
    return p(95658, 15, d*140, 100, a, "xZy")


steps = [
    step([ev3], fill(
        "You need sets 45544 and 45560 and {cables}. Put the battery in now and stand the EV3 upright: ports A–D on top, screen to the front. Left and right are the robot's own sides, seen from behind."
        "|Du trenger settene 45544 og 45560 og {cables}. Sett batteriet i EV3-klossen nå, og still den på høykant: portene A–D øverst, skjermen fremover. Venstre og høyre er robotens egne sider, sett bakfra."
        "|Нужны наборы 45544 и 45560 и {cables}. Вставьте батарею в блок EV3 сейчас и поставьте его вертикально: порты A–D сверху, экран вперёд. Левая и правая стороны указаны для самого робота, если смотреть сзади."
        "|Du brauchst die Sets 45544 und 45560 und {cables}. Setze die Batterien oder den Akku jetzt in den EV3 ein und stelle ihn hochkant: Anschlüsse A–D oben, Display nach vorn. Links und rechts sind die eigenen Seiten des Roboters, von hinten gesehen.",
        cables=CABLES["2x25+35"]), eye=(.6, -.5, -1)),
    step(both(lambda d: [p(6558, 1, d*100, -80, a, "XyZ" if d < 0 else "xyz"), p(2780, 0, d*90, 80, a)]),
         "Each side of the EV3 has a level row of three holes near the top and near the bottom. Push a long blue pin, short end first, into the middle of each top row. Push a black pin into the middle of each bottom row."
         "|Hver side av EV3-klossen har en vannrett rad med tre hull nær toppen og en til nær bunnen. Skyv en lang blå pinne inn i det midterste hullet i hver øvre rad, med den korte enden først. Skyv en svart pinne inn i det midterste hullet i hver nedre rad."
         "|На каждой стороне блока EV3 есть горизонтальный ряд из трёх отверстий вверху и такой же внизу. В среднее отверстие каждого верхнего ряда вставьте длинный синий штифт коротким концом. В среднее отверстие каждого нижнего ряда вставьте чёрный штифт."
         "|Jede Seite des EV3 hat oben eine waagerechte Reihe mit drei Löchern und unten noch eine. Stecke in das mittlere Loch jeder oberen Reihe einen langen blauen Stift mit dem kurzen Ende voran. Stecke in das mittlere Loch jeder unteren Reihe einen schwarzen Stift.",
         eye=(.8, -.4, -1)),
    beam(1, "Press a white 15L beam onto the two left pins with holes 7 and 15, counted from the top. The right beam comes later."
         "|Trykk en hvit 15L-bjelke på de to venstre pinnene med hull 7 og 15, talt ovenfra. Den høyre bjelken kommer senere."
         "|Наденьте белую балку 15L на два левых штифта отверстиями 7 и 15, считая сверху. Правая балка будет позже."
         "|Drücke einen weißen 15L-Balken mit Loch 7 und 15, von oben gezählt, auf die zwei linken Stifte. Der rechte Balken kommt später.",
         eye=(.8, -.4, -1)),
    *top,
    step([], "Hold the head above the EV3, the eyes to the front. Push its two left pins from the inner side into holes 1 and 2 of the left white beam, counted from the top."
         "|Hold hodet over EV3-klossen med øynene fremover. Skyv de to venstre pinnene fra innsiden inn i hull 1 og 2 i den venstre hvite bjelken, talt ovenfra."
         "|Держите голову над блоком EV3 глазами вперёд. Вставьте два её левых штифта с внутренней стороны в отверстия 1 и 2 левой белой балки, считая сверху."
         "|Halte den Kopf über den EV3, die Augen nach vorn. Stecke seine zwei linken Stifte von innen in Loch 1 und 2 des linken weißen Balkens, von oben gezählt.",
         join=["head"], pull=[("head", (-130, 0, 0))]),
    beam(-1, "Press a white 15L beam onto the four right pins. The pins of the EV3 go into holes 7 and 15, the pins of the head into holes 1 and 2."
         "|Trykk en hvit 15L-bjelke på de fire høyre pinnene. Pinnene i EV3-klossen går i hull 7 og 15, pinnene i hodet i hull 1 og 2."
         "|Наденьте белую балку 15L на четыре правых штифта. Штифты блока EV3 входят в отверстия 7 и 15, штифты головы в отверстия 1 и 2."
         "|Drücke einen weißen 15L-Balken auf die vier rechten Stifte. Die Stifte des EV3 kommen in Loch 7 und 15, die Stifte des Kopfs in Loch 1 und 2.",
         eye=(-.8, -.4, -1)),
    step([], "Plug the 35 cm cable into the sensor. Lead it down the back of the EV3 and into port 4 from below."
         "|Sett kabelen på 35 cm i sensoren. Før den ned langs ryggen på EV3-klossen og nedenfra inn i port 4."
         "|Вставьте кабель 35 см в датчик. Проведите его вниз по спине блока EV3 и снизу в порт 4."
         "|Stecke das 35-cm-Kabel in den Sensor. Führe es am Rücken des EV3 hinunter und von unten in Anschluss 4.",
         arrows=[cable(sensor, ev3, "4", (20, -190, 70), (66, -60, 120), (102, 105, 105))], eye=(.45, .4, 1)),
    step(both(lambda d: [p(43093, 1, d*110, -60, a, "xyz" if d > 0 else "XyZ"), p(2780, 0, d*110, -40, a)]),
         "Push a blue axle pin from outside into hole 8 of each white beam, round end first. Push a black pin into hole 9. Both sit right below the long blue pin."
         "|Skyv en blå akselpinne utenfra inn i hull 8 i hver hvite bjelke, med den runde enden først. Skyv en svart pinne inn i hull 9. Begge sitter rett under den lange blå pinnen."
         "|В отверстие 8 каждой белой балки вставьте снаружи синий осевой штифт круглым концом. В отверстие 9 вставьте чёрный штифт. Оба находятся сразу под длинным синим штифтом."
         "|Stecke von außen einen blauen Achsstift mit dem runden Ende voran in Loch 8 jedes weißen Balkens. Stecke einen schwarzen Stift in Loch 9. Beide sitzen direkt unter dem langen blauen Stift."),
    step([motor(d) for d in SIDES],
         "Hold a large motor on each side: cable socket on top, red hub at the bottom, white shell to the rear. Near the socket it has three holes in a row. Press them onto the three pins of the white beam."
         "|Hold en stor motor på hver side: kabelkontakten øverst, det røde navet nederst og det hvite skallet bakover. Nær kontakten har den tre hull på rad på siden. Trykk dem på de tre pinnene i den hvite bjelken."
         "|С каждой стороны держите большой мотор: разъём сверху, красная ступица снизу, белый корпус назад. Сбоку у разъёма у него три отверстия в ряд. Наденьте их на три штифта белой балки."
         "|Halte auf jeder Seite einen großen Motor: den Kabelanschluss oben, die rote Nabe unten, die weiße Schale nach hinten. Nahe am Kabelanschluss hat er seitlich drei Löcher in einer Reihe. Drücke sie auf die drei Stifte des weißen Balkens."),
    step([], "Plug a 25 cm cable into each motor. The left motor goes to port B, the right one to port C."
         "|Sett en kabel på 25 cm i hver motor. Den venstre motoren går til port B, den høyre til port C."
         "|Вставьте в каждый мотор кабель 25 см. Левый мотор ведёт в порт B, правый в порт C."
         "|Stecke in jeden Motor ein 25-cm-Kabel. Der linke Motor kommt an Anschluss B, der rechte an Anschluss C.",
         arrows=[cable(motor(1), ev3, "B", (95, -190, 0), out=80), cable(motor(-1), ev3, "C", out=36)], eye=(.35, -.8, 1)),
    step([p(2780, 0, d*170, y, a) for d in SIDES for y in (-80, -40)],
         "Now the wings. The motor has the same three holes on its outer side. Push black pins into the top one and the bottom one."
         "|Nå kommer vingene. Motoren har de samme tre hullene på yttersiden. Skyv svarte pinner inn i det øverste og det nederste."
         "|Теперь крылья. На наружной стороне мотора такие же три отверстия. Вставьте чёрные штифты в верхнее и нижнее."
         "|Jetzt kommen die Flügel. Der Motor hat außen die gleichen drei Löcher. Stecke schwarze Stifte in das obere und das untere."),
    step([p(32009, 15, d*180, 40, a, "zxy") for d in SIDES],
         "Hold a white bent beam upright on each side, its long part on top and its tip pointing back. Press holes 3 and 5 onto the pins, counted from the top."
         "|Hold en hvit bøyd bjelke loddrett på hver side, med den lange delen øverst og tuppen bakover. Trykk hull 3 og 5 på pinnene, talt ovenfra."
         "|С каждой стороны держите белую изогнутую балку вертикально: длинная часть сверху, конец смотрит назад. Наденьте на штифты отверстия 3 и 5, считая сверху."
         "|Halte auf jeder Seite einen weißen gebogenen Balken senkrecht: der lange Teil oben, die Spitze nach hinten. Drücke Loch 3 und 5, von oben gezählt, auf die Stifte."),
    step([p(2780, 0, d*170, 100, a + z) for d in SIDES for z in (-20, 20)],
         "Lay the robot on its back. Turn each red hub until its four round holes stand as in the drawing: head end, foot end, up and down. Push black pins into the upper and the lower hole."
         "|Legg roboten på ryggen. Drei hvert røde nav til de fire runde hullene står som på tegningen: mot hodet, mot føttene, oppe og nede. Skyv svarte pinner inn i det øvre og det nedre hullet."
         "|Положите робота на спину. Поверните каждую красную ступицу так, чтобы её четыре круглых отверстия стояли, как на рисунке: к голове, к ногам, сверху и снизу. Вставьте чёрные штифты в верхнее и нижнее отверстия."
         "|Lege den Roboter auf den Rücken. Drehe jede rote Nabe, bis ihre vier runden Löcher wie in der Zeichnung stehen: zum Kopf, zu den Füßen, oben und unten. Stecke schwarze Stifte in das obere und das untere Loch.",
         eye=(1, .55, -.4), up=BACK),
    step([p(32526, 71, d*180, 180, a - 20, "zXY") for d in SIDES],
         "Press a grey L beam onto each pair of pins. The corner goes onto the upper pin, the last hole of the short arm onto the lower pin. The long arm points away from the head."
         "|Trykk en grå L-bjelke på hvert par pinner. Hjørnet går på den øvre pinnen, det siste hullet i kortarmen på den nedre. Langarmen peker bort fra hodet."
         "|На каждую пару штифтов наденьте серую угловую балку. Угол идёт на верхний штифт, последнее отверстие короткого плеча на нижний. Длинное плечо смотрит от головы."
         "|Drücke auf jedes Stiftpaar einen grauen Winkelbalken. Die Ecke kommt auf den oberen Stift, das letzte Loch des kurzen Arms auf den unteren. Der lange Arm zeigt vom Kopf weg.",
         eye=(1, .55, -.4), up=BACK),
    step(both(lambda d: [p(32526, 71, d*200, 140, a - 20, "zxy"), *(p(2780, 0, d*190, 220, a + z) for z in (-20, 0, 20))]),
         "Build two feet on the table, mirrored. Hold two grey L beams with the long arm up. Push black pins from the inner side into the three holes of each short arm."
         "|Bygg to føtter på bordet, speilvendt. Hold to grå L-bjelker med langarmen opp. Skyv svarte pinner fra innsiden inn i de tre hullene i hver kortarm."
         "|Соберите на столе две ступни, зеркально. Держите две серые угловые балки длинным плечом вверх. С внутренней стороны вставьте чёрные штифты в три отверстия каждого короткого плеча."
         "|Baue auf dem Tisch zwei Füße, spiegelbildlich. Halte zwei graue Winkelbalken mit dem langen Arm nach oben. Stecke von innen schwarze Stifte in die drei Löcher jedes kurzen Arms.",
         unit="feet"),
    step(both(lambda d: [p(32278, 15, d*180, 220, a, XZ), *(p(2780, 0, d*190, y, a - 20) for y in (140, 160, 180))]),
         "Press a white 15L beam onto each short arm with holes 7, 8 and 9, counted from the front. This is the sole, and the corner sits at hole 7. From inside push black pins into the three top holes of each long arm."
         "|Trykk en hvit 15L-bjelke på hver kortarm med hull 7, 8 og 9, talt forfra. Dette er sålen, og hjørnet sitter ved hull 7. Skyv svarte pinner fra innsiden inn i de tre øverste hullene i hver langarm."
         "|На каждое короткое плечо наденьте белую балку 15L отверстиями 7, 8 и 9, считая спереди. Это подошва, угол находится у отверстия 7. С внутренней стороны вставьте чёрные штифты в три верхних отверстия каждого длинного плеча."
         "|Drücke auf jeden kurzen Arm einen weißen 15L-Balken mit Loch 7, 8 und 9, von vorn gezählt. Das ist die Sohle, und die Ecke sitzt bei Loch 7. Stecke von innen schwarze Stifte in die drei oberen Löcher jedes langen Arms.",
         unit="feet"),
    step([], "Press each foot from outside onto the three lowest holes of its leg. Stand the robot up, and check that both soles lie flat on the floor."
         "|Trykk hver fot utenfra på de tre nederste hullene i beinet. Reis roboten opp, og sjekk at begge sålene ligger flatt på gulvet."
         "|Наденьте каждую ступню снаружи на три нижних отверстия ноги. Поставьте робота и проверьте, что обе подошвы ровно лежат на полу."
         "|Drücke jeden Fuß von außen auf die drei untersten Löcher seines Beins. Stelle den Roboter auf und prüfe, ob beide Sohlen flach auf dem Boden liegen.",
         join=["feet"]),
]

build(__file__, "Rocking Ice Bird", steps, "2 × 25 cm, 1 × 35 cm", [
    ("The feet stay on the floor and the body rocks on the two motor hubs. A positive speed on B and C leans the bird forward, a negative speed leans it back. It does not walk.",
     "Føttene står på gulvet, og kroppen gynger på de to motornavene. Positiv fart på B og C lener fuglen fremover, negativ fart lener den bakover. Den går ikke.",
     "Ступни стоят на полу, а тело качается на ступицах двух моторов. Положительная скорость на B и C наклоняет птицу вперёд, отрицательная назад. Она не ходит.",
     "Die Füße bleiben auf dem Boden, und der Körper schaukelt auf den zwei Motornaben. Eine positive Geschwindigkeit auf B und C neigt den Vogel nach vorn, eine negative nach hinten. Er läuft nicht."),
    ("Stand the body upright before you start a program. Turn B and C together by the same angle, at most 30° forward or back from upright. Drive slowly, at speed 20 or less. When the motors are off, the body may sink forward or back. In that range the balance is calculated, not tested.",
     "Still kroppen loddrett før du starter et program. Drei B og C samtidig like langt, høyst 30° fremover eller bakover fra loddrett. Kjør sakte, med fart 20 eller mindre. Når motorene er av, kan kroppen synke fremover eller bakover. I dette området er balansen regnet ut, ikke prøvd.",
     "Перед запуском программы поставьте тело вертикально. Поворачивайте B и C вместе на одинаковый угол, не больше 30° вперёд или назад от вертикали. Двигайте медленно, со скоростью не больше 20. Когда моторы выключены, тело может опуститься вперёд или назад. Равновесие в этих пределах рассчитано, но не проверено.",
     "Stelle den Körper aufrecht, bevor du ein Programm startest. Drehe B und C zusammen um denselben Winkel, höchstens 30° nach vorn oder hinten. Fahre langsam, höchstens mit Geschwindigkeit 20. Bei ausgeschalteten Motoren kann der Körper nach vorn oder hinten sinken. In diesem Bereich ist das Gleichgewicht gerechnet, nicht getestet."),
    ("Charge the rechargeable battery through the socket below ports 1–4 on the underside. Lay the robot on its back for that. To change AA cells or take the battery out, first pull the left motor with its wing and leg off its three pins. It covers one of the two tabs of the battery cover.",
     "Lad det oppladbare batteriet gjennom kontakten ved portene 1–4 på undersiden. Legg roboten på ryggen når du gjør det. For å bytte AA-batterier eller ta ut batteriet trekker du først den venstre motoren med vinge og bein av de tre pinnene. Den dekker den ene av de to tappene på batterilokket.",
     "Аккумулятор заряжайте через разъём у портов 1–4 снизу. Для этого положите робота на спину. Чтобы сменить батарейки AA или вынуть аккумулятор, сначала снимите левый мотор с крылом и ногой с трёх штифтов. Он закрывает одну из двух защёлок крышки батарейного отсека.",
     "Lade den Akku über die Buchse bei den Anschlüssen 1–4 an der Unterseite. Lege den Roboter dafür auf den Rücken. Zum Wechseln der AA-Batterien oder zum Herausnehmen des Akkus ziehst du zuerst den linken Motor mit Flügel und Bein von seinen drei Stiften. Er verdeckt eine der zwei Laschen des Batteriedeckels.")],
      cover=(.5, -.36, -1), front=(.05, -.15, -1), back=(-.05, -.16, 1), underside=(.2, 1, -.28))
