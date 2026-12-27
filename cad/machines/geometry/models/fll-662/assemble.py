"""Open Rocker, our own switch with a motor arm that pushes back. Static model, not built yet. +Y down, the rocker points to -Z."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import basis
from ownguide import Steps, apart, build

steps = Steps()
add = steps.add
# Front is -Z. Seen from the rear, +X is on the right.
FRONT, REAR = (.7, -.45, -1), (-.65, -.48, 1)
RIGHT, LEFT = (1, -.32, -.42), (-1, -.32, -.42)
UNDER, OVER = (.75, 1, -.6), (0, 1, 0)
STAY = 0, 0, 0
# Full beams have local holes along Y and length along Z.
along_z, along_y = "yxZ", "zxy"


def p(pid, colour, x, y, z, axis="xyz"):
    return pid, colour, x, y, z, basis(axis)


def pair(pid, colour, x, y, z, axis="xyz"):
    return [p(pid, colour, s*x, y, z, axis) for s in (-1, 1)]


def bush(x, y, z):
    return p(3713, 71, x, y, z, "zyX")


pivot = -200
# Ways of the cables from the socket to the port.
PORT_1 = [(0, 14, -62), (-8, 16, -51), (-24, 14, -52), (-46, 4, -62), (-75, -18, -74), (-120, -42, -76), (-175, -48, -68), (-195, -32, -58), (-197, 12, -51)]
PORT_A = [(0, 57, 249), (-3, 30, 272), (-30, -15, 285), (-100, -42, 285), (-170, -42, 278), (-196, -28, 266), (-197, 10, 257)]
motor = add(FRONT,
    "Lay the large motor down with the red hub high and at the front. The thick end lies on the table at the rear. The front is the side where you will press the rocker."
    "|Legg den store motoren med det røde navet høyt og foran. Den tykke enden ligger på bordet bak. Foran er den siden der du skal trykke på vippen."
    "|Положите большой мотор так, чтобы красная ступица была сверху и спереди. Толстый конец лежит на столе сзади. Спереди — сторона, где вы будете нажимать на качалку."
    "|Lege den großen Motor so hin, dass die rote Nabe oben und vorn ist. Das dicke Ende liegt hinten auf dem Tisch. Vorn ist die Seite, an der du später auf die Wippe drückst.",
    (STAY, [p(95658, 15, 0, 0, 0, "xYZ")]))
add(LEFT,
    "The EV3 will sit on the side you see here. Behind the hub are three upper holes. Push the short end of a long blue pin into the front and the rear one. Slide a black 3L beam onto both pins, tight against the motor."
    "|EV3-klossen skal sitte på siden du ser her. Bak navet er det tre øvre hull. Skyv kortenden av en lang blå pinne inn i det fremre og det bakre. Skyv en svart 3L-bjelke på begge pinnene, helt inn mot motoren."
    "|Блок EV3 будет стоять с той стороны, которую вы видите. За ступицей сверху три отверстия. В переднее и заднее вставьте длинные синие штифты коротким концом. Наденьте на оба штифта чёрную балку 3L вплотную к мотору."
    "|Der EV3 kommt auf die Seite, die du hier siehst. Hinter der Nabe sind drei obere Löcher. Stecke in das vordere und das hintere je das kurze Ende eines langen blauen Stifts. Schiebe einen schwarzen 3L-Balken auf beide Stifte, dicht an den Motor.",
    ((-60, 0, 0), [p(6558, 1, -40, 0, z, "XyZ") for z in (140, 180)]), ((-130, 0, 0), [p(32523, 0, -40, 0, 160, along_z)]))
rail = add((1, -.4, -.6),
    "Take a white 15L beam and count the holes from the front. Push the short ends of three long blue pins into holes 7, 13 and 15."
    "|Ta en hvit 15L-bjelke og tell hullene forfra. Skyv kortenden av tre lange blå pinner inn i hull 7, 13 og 15."
    "|Возьмите белую балку 15L и считайте отверстия спереди. В отверстия 7, 13 и 15 вставьте короткими концами три длинных синих штифта."
    "|Nimm einen weißen 15L-Balken und zähle die Löcher von vorn. Stecke die kurzen Enden von drei langen blauen Stiften in Loch 7, 13 und 15.",
    ((70, 0, 0), [p(6558, 1, 0, 60, z) for z in (-80, 40, 80)]), (STAY, [p(32278, 15, -20, 60, -60, along_z)]), show=[])
add((-1, -.2, -.6),
    "Below the motor hub is a narrow rib with three holes. Slide the pins in holes 13 and 15 through the front and the rear hole of this rib. The long free end of the beam points forward."
    "|Under motornavet er det en smal ribbe med tre hull. Skyv pinnene i hull 13 og 15 gjennom det fremre og det bakre hullet i denne ribben. Den lange ledige enden av bjelken peker fremover."
    "|Под ступицей мотора есть узкое ребро с тремя отверстиями. Проведите штифты из отверстий 13 и 15 через переднее и заднее отверстия этого ребра. Длинный свободный конец балки смотрит вперёд."
    "|Unter der Motornabe ist ein schmaler Steg mit drei Löchern. Schiebe die Stifte aus Loch 13 und 15 durch das vordere und das hintere Loch dieses Stegs. Das lange freie Ende des Balkens zeigt nach vorn.",
    carry=[((-120, 0, 0), rail)])
sensor = add((.35, -.3, -1),
    "First plug a 25 cm cable into the touch sensor. Hold the sensor with the red button forward and the three-hole rib down. Slide the rear hole of the rib onto the front blue pin."
    "|Sett først en kabel på 25 cm i berøringssensoren. Hold sensoren med den røde knappen forover og ribben med tre hull ned. Skyv det bakre hullet i ribben på den fremste blå pinnen."
    "|Сначала вставьте кабель 25 см в датчик касания. Держите датчик красной кнопкой вперёд, ребром с тремя отверстиями вниз. Наденьте заднее отверстие ребра на передний синий штифт."
    "|Stecke zuerst ein 25-cm-Kabel in den Berührungssensor. Halte den Sensor mit dem roten Knopf nach vorn und dem Steg mit drei Löchern nach unten. Schiebe das hintere Loch des Stegs auf den vordersten blauen Stift.",
    ((150, 0, 0), [p(95648, 15, 0, 60, -100)]), zoom=130)
add((1, -.1, -.95),
    "Push a grey 3L axle through the cross hole in the middle of the rib. Push it on into hole 6 of the white beam."
    "|Skyv en grå 3L-aksel gjennom krysshullet i midten av ribben. Skyv den videre inn i hull 6 i den hvite bjelken."
    "|Вставьте серую ось 3L через крестовое отверстие в середине ребра. Проведите её дальше в отверстие 6 белой балки."
    "|Stecke eine graue 3L-Achse durch das Kreuzloch in der Mitte des Stegs. Schiebe sie weiter in Loch 6 des weißen Balkens.",
    ((90, 0, 0), [p(4519, 71, 0, 60, -100)]), zoom=130)
add(RIGHT,
    "Press a second white 15L beam onto the outer side. Holes 7, 13 and 15 go onto the blue pins, hole 6 goes onto the axle. The motor and the sensor now sit between the two beams."
    "|Trykk en hvit 15L-bjelke til på yttersiden. Hull 7, 13 og 15 går på de blå pinnene, hull 6 går på akselen. Motoren og sensoren sitter nå mellom de to bjelkene."
    "|Наденьте с наружной стороны вторую белую балку 15L. Отверстия 7, 13 и 15 идут на синие штифты, отверстие 6 — на ось. Теперь мотор и датчик находятся между двумя балками."
    "|Drücke einen zweiten weißen 15L-Balken auf die Außenseite. Loch 7, 13 und 15 kommen auf die blauen Stifte, Loch 6 auf die Achse. Motor und Sensor sitzen jetzt zwischen den zwei Balken.",
    ((90, 0, 0), [p(32278, 15, 20, 60, -60, along_z)]))
add((.75, -.5, -1),
    "Work on both white beams and count from the front. Push the short end of a long blue pin from outside into holes 1 and 5 of each beam."
    "|Arbeid på begge de hvite bjelkene og tell forfra. Skyv kortenden av en lang blå pinne utenfra inn i hull 1 og 5 i hver bjelke."
    "|Работайте на обеих белых балках и считайте спереди. Снаружи вставьте в отверстия 1 и 5 каждой балки длинные синие штифты коротким концом."
    "|Arbeite an beiden weißen Balken und zähle von vorn. Stecke von außen je einen langen blauen Stift mit dem kurzen Ende in Loch 1 und 5 jedes Balkens.",
    *apart((60, 0, 0), [p(6558, 1, s*40, 60, z, "xyz" if s > 0 else "XyZ") for s in (-1, 1) for z in (pivot, pivot + 80)]), zoom=130)
add((.75, -.5, -1),
    "Slide a grey L beam onto each pair of blue pins. The corner goes on hole 1. The short arm points down. These are the front legs."
    "|Skyv en grå L-bjelke på hvert par blå pinner. Hjørnet går på hull 1. Den korte armen peker ned. Dette er forbeina."
    "|На каждую пару синих штифтов наденьте серую угловую балку. Угол приходится на отверстие 1. Короткое плечо смотрит вниз. Это передние ножки."
    "|Schiebe auf jedes Paar blaue Stifte einen grauen Winkelbalken. Die Ecke kommt auf Loch 1. Der kurze Arm zeigt nach unten. Das sind die Vorderbeine.",
    *apart((90, 0, 0), pair(32526, 71, 40, 60, pivot + 80, along_z)), zoom=130)
frames = add((.75, -.5, -1),
    "Stand a grey 5 × 7 frame outside each leg. The long sides stand upright. Press the two lowest corner holes onto the blue pins."
    "|Sett en grå 5 × 7-ramme utenpå hvert bein. Langsidene står loddrett. Trykk de to nederste hjørnehullene på de blå pinnene."
    "|Поставьте снаружи каждой ножки серую рамку 5 × 7. Длинные стороны стоят вертикально. Наденьте два нижних угловых отверстия на синие штифты."
    "|Stelle außen an jedes Bein einen grauen 5 × 7-Rahmen. Die langen Seiten stehen aufrecht. Drücke die zwei untersten Ecklöcher auf die blauen Stifte.",
    *apart((90, 0, 0), pair(64179, 71, 60, 0, pivot + 40, along_y)), zoom=170)
rocker = add((.55, -.4, -1),
    "Build the rocker on the table. Push the short ends of two long blue pins into holes 3 and 4 of a grey 13L beam, counted from the front."
    "|Bygg vippen på bordet. Skyv kortenden av to lange blå pinner inn i hull 3 og 4 i en grå 13L-bjelke, talt forfra."
    "|Соберите качалку на столе. Вставьте короткие концы двух длинных синих штифтов в отверстия 3 и 4 серой балки 13L, считая спереди."
    "|Baue die Wippe auf dem Tisch. Stecke die kurzen Enden von zwei langen blauen Stiften in Loch 3 und 4 eines grauen 13L-Balkens, von vorn gezählt.",
    (STAY, [p(41239, 71, -20, -60, pivot + 40, along_z)]), ((70, 0, 0), [p(6558, 1, 0, -60, pivot - d) for d in (20, 40)]), show=[])
rocker += add((.55, -.4, -1),
    "Slide a white L beam onto the pins, its short arm forward and its long arm down. Press a second grey 13L beam onto the pins."
    "|Skyv en hvit L-bjelke på pinnene med den korte armen forover og den lange armen ned. Trykk en grå 13L-bjelke til på pinnene."
    "|Наденьте на штифты белую угловую балку коротким плечом вперёд, длинным вниз. Наденьте на штифты вторую серую балку 13L."
    "|Schiebe einen weißen Winkelbalken auf die Stifte, den kurzen Arm nach vorn, den langen Arm nach unten. Drücke einen zweiten grauen 13L-Balken auf die Stifte.",
    ((70, 0, 0), [p(32526, 15, 0, 20, pivot, "ZxY")]), ((130, 0, 0), [p(41239, 71, 20, -60, pivot + 40, along_z)]), show=rocker)
add((.75, -.5, -1),
    "Hold the rocker between the two frames. The white arm hangs in front of the red button."
    "|Hold vippen mellom de to rammene. Den hvite armen henger foran den røde knappen."
    "|Держите качалку между двумя рамками. Белое плечо висит перед красной кнопкой."
    "|Halte die Wippe zwischen die zwei Rahmen. Der weiße Arm hängt vor dem roten Knopf.",
    carry=[((0, -150, 0), rocker)], zoom=130)
add((.75, -.5, -1),
    "Push a grey 7L axle through the top front corner of one frame. Thread on a grey bush, the rocker and a second bush. Use hole 5 of the rocker, counted from the front. Push the axle into the other frame."
    "|Skyv en grå 7L-aksel gjennom det øverste hjørnet foran i den ene rammen. Tre på en grå bøssing, vippen og en bøssing til. Bruk hull 5 i vippen, talt forfra. Skyv akselen inn i den andre rammen."
    "|Вставьте серую ось 7L в верхний передний угол одной рамки. Наденьте на неё серую втулку, качалку и вторую втулку. Используйте отверстие 5 качалки, считая спереди. Введите ось в другую рамку."
    "|Schiebe eine graue 7L-Achse durch die obere vordere Ecke eines Rahmens. Fädle eine graue Buchse, die Wippe und eine zweite Buchse auf. Nimm Loch 5 der Wippe, von vorn gezählt. Schiebe die Achse in den anderen Rahmen.",
    ((155, 0, 0), [p(44294, 71, 0, -60, pivot)]), (STAY, [bush(-40, -60, pivot), bush(40, -60, pivot)]), carry=[(STAY, rocker)], zoom=130)
add((1, -.35, .3),
    "Turn the red hub until two of its round holes stand one above the other. Push black pins into these two holes on both sides."
    "|Drei det røde navet til to av de runde hullene står rett over hverandre. Skyv svarte pinner i disse to hullene på begge sider."
    "|Поверните красную ступицу так, чтобы два круглых отверстия стояли одно над другим. С обеих сторон вставьте в них чёрные штифты."
    "|Drehe die rote Nabe, bis zwei ihrer runden Löcher genau übereinander stehen. Stecke auf beiden Seiten schwarze Stifte in diese zwei Löcher.",
    *apart((60, 0, 0), [p(2780, 0, s*30, y, 0) for s in (-1, 1) for y in (-20, 20)]), zoom=130)
arms = add((1, -.35, .3),
    "Press a grey 9L beam onto each pair of black pins with holes 1 and 3 from the bottom. Both beams stand straight up. These are the arms."
    "|Trykk en grå 9L-bjelke på hvert par svarte pinner med hull 1 og 3 nedenfra. Begge bjelkene står rett opp. Dette er armene."
    "|На каждую пару чёрных штифтов наденьте серую балку 9L отверстиями 1 и 3 снизу. Обе балки стоят вертикально. Это рычаги."
    "|Drücke auf jedes Paar schwarze Stifte einen grauen 9L-Balken mit Loch 1 und 3 von unten. Beide Balken stehen senkrecht. Das sind die Arme.",
    *apart((90, 0, 0), pair(40490, 71, 40, -60, 0, along_y)), zoom=130)
add((1, -.35, .3),
    "Push a grey 5L axle through the top hole of one arm. Thread on three grey bushes. Push the axle flush into the other arm. The bushes are the roller that presses on the rocker."
    "|Skyv en grå 5L-aksel gjennom det øverste hullet i den ene armen. Tre på tre grå bøssinger. Skyv akselen helt inn i den andre armen. Bøssingene er rullen som trykker på vippen."
    "|Вставьте серую ось 5L в верхнее отверстие одного рычага. Наденьте на неё три серые втулки. Вставьте ось заподлицо в другой рычаг. Втулки — это ролик, который давит на качалку."
    "|Schiebe eine graue 5L-Achse durch das oberste Loch eines Arms. Fädle drei graue Buchsen auf. Schiebe die Achse bündig in den anderen Arm. Die Buchsen sind die Rolle, die auf die Wippe drückt.",
    ((130, 0, 0), [p(32073, 71, 0, -140, 0)]), (STAY, [bush(x, -140, 0) for x in (-20, 0, 20)]), zoom=130)
brick = add(UNDER,
    "Put the battery into the EV3. Turn the EV3 over, so that the screen is at the bottom. Push a black pin into the outermost hole at both corners near ports 1–4."
    "|Sett batteriet i EV3-klossen. Snu klossen så skjermen er nederst. Skyv en svart pinne inn i det ytterste hullet i begge hjørnene ved port 1–4."
    "|Вставьте батарею в блок EV3. Переверните блок экраном вниз. Вставьте чёрный штифт в крайнее отверстие у обоих углов возле портов 1–4."
    "|Setze die Batterien oder den Akku in den EV3. Drehe den EV3 um, sodass das Display unten ist. Stecke in das äußerste Loch an beiden Ecken bei den Anschlüssen 1–4 einen schwarzen Stift.",
    (STAY, [p("95646c01", 15, -140, 0, 100)]), ((0, 70, 0), [p(2780, 0, x, 90, -20, "yXz") for x in (-200, -80)]), up=OVER, show=[])
brick += add(UNDER,
    "Press a white 15L beam across the two pins with holes 1 and 7. Its long end sticks out on the side with the speaker, the small slots in the EV3."
    "|Trykk en hvit 15L-bjelke på tvers over de to pinnene med hull 1 og 7. Den lange enden stikker ut på siden med høyttaleren, de små spaltene i EV3-klossen."
    "|Наденьте поперёк на два штифта белую балку 15L отверстиями 1 и 7. Её длинный конец выступает со стороны динамика, где в блоке EV3 маленькие прорези."
    "|Drücke einen weißen 15L-Balken mit Loch 1 und 7 quer auf die zwei Stifte. Sein langes Ende steht auf der Seite mit dem Lautsprecher heraus, das sind die kleinen Schlitze im EV3.",
    ((0, 90, 0), [p(32278, 15, -60, 100, -20, "Zyx")]), up=OVER, show=brick)
brick += add(UNDER,
    "Push a black pin into the outermost hole at both corners near ports A–D. Press a grey 7L beam across them with its end holes. The two beams are the feet of the EV3."
    "|Skyv en svart pinne inn i det ytterste hullet i begge hjørnene ved port A–D. Trykk en grå 7L-bjelke på tvers over dem med endehullene. De to bjelkene er føttene til EV3-klossen."
    "|Вставьте чёрный штифт в крайнее отверстие у обоих углов возле портов A–D. Наденьте на них поперёк серую балку 7L крайними отверстиями. Эти две балки — опоры блока EV3."
    "|Stecke in das äußerste Loch an beiden Ecken bei den Anschlüssen A–D einen schwarzen Stift. Drücke einen grauen 7L-Balken mit den Endlöchern quer darauf. Die zwei Balken sind die Füße des EV3.",
    ((0, 60, 0), [p(2780, 0, x, 90, 220, "yXz") for x in (-200, -80)]), ((0, 120, 0), [p(32524, 71, -140, 100, 220, "Zyx")]), up=OVER, show=brick)
add((-.35, -.75, .8),
    "Turn the EV3 back, screen up, and stand it beside the motor. Ports 1–4 are at the front. Press it onto the two free blue pins with the two outer holes of the row of three near ports A–D."
    "|Snu EV3-klossen tilbake med skjermen opp, og sett den ved siden av motoren. Port 1–4 er foran. Trykk den på de to ledige blå pinnene med de to ytterste hullene i raden på tre nær port A–D."
    "|Переверните блок обратно экраном вверх и поставьте рядом с мотором. Порты 1–4 спереди. Наденьте его на два свободных синих штифта двумя крайними отверстиями ряда из трёх возле портов A–D."
    "|Drehe den EV3 zurück, das Display oben, und stelle ihn neben den Motor. Die Anschlüsse 1–4 sind vorn. Drücke ihn auf die zwei freien blauen Stifte, mit den zwei äußeren Löchern der Dreierreihe bei den Anschlüssen A–D.",
    carry=[((-140, 0, 0), brick)])
add((-.6, -.6, -1),
    "Lead the cable of the touch sensor out below the arm. Plug it into port 1."
    "|Før kabelen fra berøringssensoren ut under armen. Sett den i port 1."
    "|Выведите кабель датчика касания под рычагом наружу. Вставьте его в порт 1."
    "|Führe das Kabel des Berührungssensors unter dem Arm heraus. Stecke es in Anschluss 1.",
    carry=[(STAY, [sensor[0], *brick])], arrows=[PORT_1], zoom=20)
add((-.35, -.45, 1),
    "Look from the rear. Connect the motor to port A with the second 25 cm cable. Keep both cables away from the arms."
    "|Se bakfra. Koble motoren til port A med den andre kabelen på 25 cm. Hold begge kablene unna armene."
    "|Смотрите сзади. Соедините мотор с портом A вторым кабелем 25 см. Оба кабеля держите подальше от рычагов."
    "|Schau von hinten. Verbinde den Motor mit dem zweiten 25-cm-Kabel mit Anschluss A. Halte beide Kabel von den Armen fern.",
    carry=[(STAY, [motor[0], *brick])], arrows=[PORT_A], zoom=20)
add((.75, -.5, -1),
    "Test by hand. Press the front of the rocker, and the white arm pushes the red button. Let go, and the button comes out again."
    "|Prøv for hånd. Trykk foran på vippen, så trykker den hvite armen inn den røde knappen. Slipp, så kommer knappen ut igjen."
    "|Проверьте рукой. Нажмите на качалку спереди, и белое плечо нажмёт красную кнопку. Отпустите, и кнопка выйдет обратно."
    "|Prüfe von Hand. Drücke vorn auf die Wippe, dann drückt der weiße Arm den roten Knopf. Lass los, dann kommt der Knopf wieder heraus.",
    carry=[(STAY, [*rocker, sensor[0]])], arrows=[[(0, -160, pivot - 65), (0, -78, pivot - 65)]], zoom=130)

build(__file__, "Open Rocker", steps, "25 cm × 2",
      [("Press the front of the rocker and it pushes the button of the touch sensor. Then the motor arm comes down on the other end and pushes your finger back up.",
        "Trykk foran på vippen, så trykker den inn knappen på berøringssensoren. Da kommer motorarmen ned på den andre enden og skyver fingeren din opp igjen.",
        "Нажмите на качалку спереди, и она нажмёт кнопку датчика касания. Тогда рычаг мотора опустится на другой конец и поднимет ваш палец обратно.",
        "Drücke vorn auf die Wippe, dann drückt sie den Knopf des Berührungssensors. Danach kommt der Motorarm auf das andere Ende und schiebt deinen Finger wieder hoch."),
       ("You need only set 45544. Cables: 2 × 25 cm, touch sensor to port 1 and large motor to port A.",
        "Du trenger bare settet 45544. Kabler: 2 × 25 cm, berøringssensor til port 1 og stor motor til port A.",
        "Нужен только набор 45544. Кабели: 2 × 25 см, датчик касания в порт 1 и большой мотор в порт A.",
        "Du brauchst nur das Set 45544. Kabel: 2 × 25 cm, Berührungssensor an Anschluss 1 und großer Motor an Anschluss A."),
       ("Stand the arms straight up by hand before you start the program. A negative speed on motor A moves the arms forward onto the rocker, a positive speed moves them back up. When the button on port 1 is pressed, turn motor A by 60° with speed −20, then back by 60° with speed 20. Never go past 65°. There the rocker lies on the sensor and the motor would push against it.",
        "Still armene rett opp for hånd før du starter programmet. Negativ fart på motor A fører armene fremover og ned på vippen, positiv fart fører dem opp igjen. Når knappen på port 1 er trykket, dreier du motor A 60° med fart −20 og så 60° tilbake med fart 20. Gå aldri forbi 65°. Der ligger vippen på sensoren, og motoren ville presse mot den.",
        "Перед запуском программы поставьте рычаги рукой вертикально. Отрицательная скорость мотора A ведёт рычаги вперёд на качалку, положительная — обратно вверх. Когда нажата кнопка на порту 1, поверните мотор A на 60° со скоростью −20, затем на 60° обратно со скоростью 20. Никогда не заходите дальше 65°. Там качалка лежит на датчике, и мотор давил бы на неё.",
        "Stelle die Arme von Hand senkrecht, bevor du das Programm startest. Eine negative Geschwindigkeit an Motor A bewegt die Arme nach vorn auf die Wippe, eine positive wieder nach oben. Wenn der Knopf an Anschluss 1 gedrückt ist, drehe Motor A um 60° mit Geschwindigkeit −20, dann um 60° zurück mit Geschwindigkeit 20. Gehe nie über 65°. Dort liegt die Wippe auf dem Sensor und der Motor würde dagegen drücken."),
       ("The rechargeable battery and the cover for six AA cells both fit. To change a battery, unplug the cables and pull the EV3 off the two blue pins beside the motor. Turn it over. If the cover catches, pull off the grey foot.",
        "Både det oppladbare batteriet og lokket for seks AA-batterier passer. Når du skal bytte batteri, tar du ut kablene og drar EV3-klossen av de to blå pinnene ved siden av motoren. Snu den opp ned. Hvis lokket henger fast, tar du av den grå foten.",
        "Подходят и аккумулятор, и крышка для шести батареек AA. Чтобы сменить батарею, отключите кабели и снимите блок EV3 с двух синих штифтов рядом с мотором. Переверните его. Если крышка цепляется, снимите серую опору.",
        "Der Akku und der Deckel für sechs AA-Batterien passen beide. Zum Batteriewechsel ziehe die Kabel ab und den EV3 von den zwei blauen Stiften neben dem Motor. Drehe ihn um. Wenn der Deckel klemmt, ziehe den grauen Fuß ab.")],
      sets="45544", cover=(.78, -.55, -1), front=(.12, -.18, -1), back=(-.18, -.28, 1), underside=(.02, 1, -.3))
