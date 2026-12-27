"""Steps that several of our own robots share: the frame below the EV3, the sensor head and the motors.

The nose points to -Z. X > 0 is the robot's left. Texts hold four languages, split by |.
"""
from assembly import basis, tilt
from ownguide import cable

SIDES = (1, -1)
# Beams: hole axis and length along XZ, XY.
XZ, XY = "Yxz", "zxy"
CABLES = {
    "3x25+35": "three 25 cm cables and one 35 cm cable|tre kabler på 25 cm og én på 35 cm|три кабеля по 25 см и один на 35 см|drei Kabel mit 25 cm und eins mit 35 cm",
    "2x25": "two 25 cm cables|to kabler på 25 cm|два кабеля по 25 см|zwei Kabel mit 25 cm",
    "3x25": "three 25 cm cables|tre kabler på 25 cm|три кабеля по 25 см|drei Kabel mit 25 cm",
    "2x25+35": "two 25 cm cables and one 35 cm cable|to kabler på 25 cm og én på 35 cm|два кабеля по 25 см и один на 35 см|zwei Kabel mit 25 cm und eins mit 35 cm",
    "25+2x35": "one 25 cm cable and two 35 cm cables|én kabel på 25 cm og to på 35 cm|один кабель 25 см и два по 35 см|ein Kabel mit 25 cm und zwei mit 35 cm",
}
KIT = ("The rechargeable battery and the cover for six AA cells both fit. No parts from other sets are needed.",
       "Både det oppladbare batteriet og lokket for seks AA-batterier passer. Du trenger ingen deler fra andre sett.",
       "Подходят и аккумулятор, и крышка для шести батареек AA. Детали из других наборов не нужны.",
       "Der Akku und der Deckel für sechs AA-Batterien passen beide. Teile aus anderen Sets brauchst du nicht.")


def p(pid, colour, x, y, z, axis="xyz"):
    return pid, colour, x, y, z, basis(axis) if isinstance(axis, str) else axis


def step(parts, text, **drawing):
    return dict(parts=parts, text=text.split("|"), **drawing)


def both(function):
    """The parts of the left and then of the right side."""
    return [part for d in SIDES for part in function(d)]


def fill(text, **words):
    """Put a word into each of the four languages."""
    texts = text.split("|")
    for key, value in words.items():
        texts = [t.replace("{" + key + "}", v) for t, v in zip(texts, value.split("|"), strict=True)]
    return "|".join(texts)


def brick(y, z, cables, axis="xyz", **drawing):
    return step([p(95646, 15, 0, y, z, axis)], fill(
        "You need sets 45544 and 45560 and {cables}. Put the battery into the EV3 now and turn ports 1–4 to the front. Left and right are the robot's own sides, seen from behind."
        "|Du trenger settene 45544 og 45560 og {cables}. Sett batteriet i EV3-klossen nå, og vend portene 1–4 fremover. Venstre og høyre er robotens egne sider, sett bakfra."
        "|Нужны наборы 45544 и 45560 и {cables}. Вставьте батарею в блок EV3 сейчас и поверните порты 1–4 вперёд. Левая и правая стороны указаны для самого робота, если смотреть сзади."
        "|Du brauchst die Sets 45544 und 45560 und {cables}. Setze die Batterien oder den Akku jetzt in den EV3 ein und drehe die Anschlüsse 1–4 nach vorn. Links und rechts sind die eigenen Seiten des Roboters, von hinten gesehen.",
        cables=CABLES[cables]), **(dict(eye=(.85, -.45, -1)) | drawing))


# The beams that hang down from the EV3.
GREY = "grey 11L beam|grå 11L-bjelke|серую балку 11L|grauen 11L-Balken"
WHITE = "white 15L beam|hvit 15L-bjelke|белую балку 15L|weißen 15L-Balken"


def upright(d, z, white):
    return p(32278, 15, d*100, -60, z, XY) if white else p(32525, 71, d*100, -100, z, XY)


def frame(front, white=False):
    """Pins in the EV3, both rear beams and the left front beam. front: Z of the front beams."""
    beam = WHITE if white else GREY
    return [
        step(both(lambda d: [p(2780, 0, d*90, y, z) for z in (front, front + 160) for y in (-200, -160)]),
             "Each side of the EV3 has two upright rows of three holes. Push a black pin into the top and the bottom hole of every row."
             "|Hver side av EV3-klossen har to loddrette rader med tre hull. Skyv en svart pinne inn i det øverste og det nederste hullet i hver rad."
             "|На каждой стороне блока EV3 есть два вертикальных ряда по три отверстия. Вставьте чёрный штифт в верхнее и нижнее отверстие каждого ряда."
             "|Jede Seite des EV3 hat zwei senkrechte Reihen mit drei Löchern. Stecke einen schwarzen Stift in das obere und das untere Loch jeder Reihe.",
             eye=(.62, -.75, -1), pull=[(range(1, 5), (90, 0, 0)), (range(5, 9), (-90, 0, 0))]),
        step([upright(d, front + 160, white) for d in SIDES], fill(
             "Press a {beam} onto the two rear pins on each side. The pins go into holes 1 and 3, counted from the top. The rest of the beam hangs down."
             "|Trykk en {beam} på de to bakre pinnene på hver side. Pinnene går i hull 1 og 3, talt ovenfra. Resten av bjelken henger ned."
             "|С каждой стороны наденьте {beam} на два задних штифта. Штифты входят в отверстия 1 и 3, считая сверху. Остальная часть балки свисает вниз."
             "|Drücke auf jeder Seite einen {beam} auf die zwei hinteren Stifte. Die Stifte kommen in Loch 1 und 3, von oben gezählt. Der Rest des Balkens hängt nach unten.",
             beam=beam)),
        step([upright(1, front, white)], fill(
             "Press a {beam} onto the two front pins on the left side. Use holes 1 and 3 again. The right front beam comes later."
             "|Trykk en {beam} på de to fremre pinnene på venstre side. Bruk hull 1 og 3 igjen. Den høyre fremre bjelken kommer senere."
             "|С левой стороны наденьте {beam} на два передних штифта. Снова используйте отверстия 1 и 3. Правая передняя балка будет позже."
             "|Drücke auf der linken Seite einen {beam} auf die zwei vorderen Stifte. Nimm wieder Loch 1 und 3. Der rechte vordere Balken kommt später.",
             beam=beam), eye=(.85, -.45, -1)),
    ]


SENSORS = {
    95652: ("ultrasonic sensor|ultralydsensoren|ультразвуковой датчик|Ultraschallsensor",
            "the eyes|øynene|глаза смотрят|die Augen"),
    95648: ("touch sensor|trykksensoren|датчик касания|Berührungssensor",
            "the red button|den røde knappen|красная кнопка смотрит|der rote Knopf"),
}


def hang(front, left, right, white=False, far=130, **drawing):
    """Push the head into the left front beam, then press the right front beam on."""
    beam = WHITE if white else GREY
    return [
        step([], left, join=["head"], pull=[("head", (-far, 0, 0))], **drawing),
        step([upright(-1, front, white)], fill(right, beam=beam), eye=(-.85, -.45, -1)),
    ]


def head_unit(sensor, y, z, upright=False):
    """The sensor between two L beams, built on the table. Its front axle lies at y and z."""
    name, face = SENSORS[sensor]
    lay = ("Hold the {name} the right way up, {face} to the front."
           "|Hold {name} riktig vei opp med {face} fremover."
           "|Держите {name} верхом вверх: {face} вперёд."
           "|Halte den {name} richtig herum, {face} nach vorn.") if upright else (
           "Lay the {name} upside down, {face} to the front."
           "|Legg {name} opp ned med {face} fremover."
           "|Положите {name} вверх дном: {face} вперёд."
           "|Lege den {name} kopfüber hin, {face} nach vorn.")
    return [
        step([p(sensor, 15, 0, y, z, "xyz" if upright else "XYz")] + [p(3737, 0, 0, y, z + a) for a in (0, 20)], fill(
             "Build the head on the table. {lay} Push a 10L axle through its cross hole and one through the round hole behind it, equally far out on both sides."
             "|Bygg hodet på bordet. {lay} Skyv en 10L-aksel gjennom krysshullet og en gjennom det runde hullet bak, like langt ut på begge sider."
             "|Соберите голову на столе. {lay} Проденьте одну ось 10L через крестовое отверстие, другую через круглое за ним, чтобы с обеих сторон торчало поровну."
             "|Baue den Kopf auf dem Tisch. {lay} Schiebe eine 10L-Achse durch das Kreuzloch und eine durch das runde Loch dahinter, auf beiden Seiten gleich weit.",
             lay=lay, name=name, face=face), unit="head"),
        step([p(3713, 71, d*x, y, z, "Zyx") for d in SIDES for x in (20, 40, 60)],
             "Slide three grey bushes onto each end of the front axle, right up to the sensor."
             "|Skyv tre grå bøssinger på hver ende av den fremre akselen, helt inn til sensoren."
             "|Наденьте по три серые втулки на каждый конец передней оси, вплотную к датчику."
             "|Schiebe drei graue Buchsen auf jedes Ende der vorderen Achse, bis an den Sensor.", unit="head"),
        step([p(32526, 71, d*80, y, z, "yXz") for d in SIDES] +
             [p("32123a", 14, d*95, y, z + a, "Zyx") for d in SIDES for a in (0, 20)],
             "Press a grey L beam onto the axle ends on each side, with the last two holes of its long arm. The short arms are at the rear and point down. Push a yellow half bush onto each of the four axle ends."
             "|Trykk en grå L-bjelke på akselendene på hver side med de to siste hullene i langarmen. Kortarmene er bak og peker ned. Skyv en gul halvbøssing på hver av de fire akselendene."
             "|С каждой стороны наденьте на концы осей серую угловую балку двумя крайними отверстиями длинного плеча. Короткие плечи находятся сзади и смотрят вниз. На все четыре конца осей наденьте по жёлтой полувтулке."
             "|Drücke auf jeder Seite einen grauen Winkelbalken auf die Achsenden, mit den zwei letzten Löchern des langen Arms. Die kurzen Arme sind hinten und zeigen nach unten. Stecke auf jedes der vier Achsenden eine gelbe Halbbuchse.",
             unit="head"),
        step([p(2780, 0, d*90, y + a, z + 80) for d in SIDES for a in (0, 20)],
             "Push black pins from outside into the corner hole of each L beam and into the hole below it. Half of every pin sticks out."
             "|Skyv svarte pinner utenfra inn i hjørnehullet i hver L-bjelke og i hullet under. Halve pinnen stikker ut."
             "|Снаружи вставьте чёрные штифты в угловое отверстие каждой угловой балки и в отверстие под ним. Половина каждого штифта торчит наружу."
             "|Stecke von außen schwarze Stifte in das Eckloch jedes Winkelbalkens und in das Loch darunter. Jeder Stift schaut zur Hälfte heraus.", unit="head", eye=(.71, -.55, .71)),
    ]


def head(sensor, front, white=False):
    """The sensor head, built upside down on the table and hung between the front beams."""
    face = SENSORS[sensor][1]
    return [
        *head_unit(sensor, -80, front - 80),
        *hang(front, fill(
             "Hold the head below the ports, {face} to the front. Push its two left pins from the inner side into holes 7 and 8 of the left front beam, counted from the top."
             "|Hold hodet under portene med {face} fremover. Skyv de to venstre pinnene fra innsiden inn i hull 7 og 8 i den venstre fremre bjelken, talt ovenfra."
             "|Держите голову под портами: {face} вперёд. Вставьте два её левых штифта с внутренней стороны в отверстия 7 и 8 левой передней балки, считая сверху."
             "|Halte den Kopf unter die Anschlüsse, {face} nach vorn. Stecke seine zwei linken Stifte von innen in Loch 7 und 8 des linken vorderen Balkens, von oben gezählt.",
             face=face),
             "Press a {beam} onto the right front pins. The pins of the EV3 go into holes 1 and 3, the pins of the head into holes 7 and 8."
             "|Trykk en {beam} på de fremre pinnene på høyre side. Pinnene i EV3-klossen går i hull 1 og 3, pinnene i hodet i hull 7 og 8."
             "|Наденьте {beam} на передние штифты с правой стороны. Штифты блока EV3 входят в отверстия 1 и 3, штифты головы в отверстия 7 и 8."
             "|Drücke einen {beam} auf die vorderen Stifte der rechten Seite. Die Stifte des EV3 kommen in Loch 1 und 3, die Stifte des Kopfs in Loch 7 und 8.",
             white),
    ]


MOTOR_PINS = (
    "Each motor has three holes on its outer side near the cable socket. Push a blue axle pin into the middle one, a cross hole, and a black pin into the hole nearest the socket.",
    "Hver motor har tre hull på yttersiden nær kabelkontakten. Skyv en blå akselpinne inn i det midterste, et krysshull, og en svart pinne inn i hullet nærmest kontakten.",
    "У каждого мотора с наружной стороны у разъёма есть три отверстия. Вставьте синий осевой штифт в среднее, крестовое, а чёрный штифт в отверстие у самого разъёма.",
    "Jeder Motor hat außen nahe am Kabelanschluss drei Löcher. Stecke einen blauen Achsstift in das mittlere, ein Kreuzloch, und einen schwarzen Stift in das Loch direkt am Kabelanschluss.")


def motor(d):
    return p(95658, 15, d*60, 0, 0, "XyZ")


def motor_pins():
    """Two pins on the outer side of each motor, then the red beam and the long pin."""
    def turned(d):
        return "XyZ" if d > 0 else "xyz"
    return (both(lambda d: [p(43093, 1, d*90, 0, 160, turned(d)), p(2780, 0, d*90, 0, 180)]),
            both(lambda d: [p(32523, 4, d*100, 0, 160, XZ), p(6558, 1, d*100, 0, 140, turned(d))]),
            "Press a red 3L beam onto both pins of each motor. Push a long blue pin from outside through its free hole into the motor. 1L sticks out."
            "|Trykk en rød 3L-bjelke på de to pinnene på hver motor. Skyv en lang blå pinne utenfra gjennom det ledige hullet inn i motoren. 1L stikker ut."
            "|На оба штифта каждого мотора наденьте красную балку 3L. Через её свободное отверстие вставьте снаружи длинный синий штифт в мотор. Торчит 1L."
            "|Drücke auf die zwei Stifte jedes Motors einen roten 3L-Balken. Stecke von außen einen langen blauen Stift durch sein freies Loch in den Motor. 1L schaut heraus.")


def double_motor():
    """Both large motors on one common axle, built on the table."""
    first, second, text = motor_pins()
    return [
        step([motor(d) for d in SIDES] + first,
             "|".join(f"{a} {b}" for a, b in zip((
                 "Lay both motors side by side on the table.", "Legg begge motorene ved siden av hverandre på bordet.",
                 "Положите оба мотора рядом на стол.", "Lege beide Motoren nebeneinander auf den Tisch."),
                 MOTOR_PINS, strict=True)),
             unit="motors", pull=[(1, (0, 0, 0)), (2, (0, 0, 0))]),
        step(second, text, unit="motors"),
        step([p(3707, 0, -70, 0, 0), p(59443, 4, 8, 0, 0, "Zyx")],
             "Push an 8L axle through the red hub of the right motor until 3L sticks out on the outer side. Push a red axle joiner halfway onto its inner end."
             "|Skyv en 8L-aksel gjennom det røde navet på høyre motor til 3L stikker ut på yttersiden. Skyv en rød akselkobling halvveis på den indre enden."
             "|Вставьте ось 8L в красную ступицу правого мотора так, чтобы снаружи торчало 3L. На внутренний конец наденьте до половины красную муфту для осей."
             "|Schiebe eine 8L-Achse durch die rote Nabe des rechten Motors, bis außen 3L herausschauen. Stecke einen roten Achsverbinder zur Hälfte auf das innere Ende.",
             unit="motors", pull=[(1, (-230, 0, 0)), (2, (90, 0, 0))], away="left", eye=(-.3, -.5, -1)),
        step([p(44294, 71, 80, 0, 0)],
             "Push a 7L axle from outside through the hub of the left motor and into the joiner. 3L sticks out on the left as well."
             "|Skyv en 7L-aksel utenfra gjennom navet på venstre motor og inn i koblingen. 3L stikker ut på venstre side også."
             "|Снаружи вставьте ось 7L через ступицу левого мотора в муфту. Слева тоже торчит 3L."
             "|Schiebe eine 7L-Achse von außen durch die Nabe des linken Motors in den Verbinder. Links schauen auch 3L heraus.",
             unit="motors", pull=[(1, (190, 0, 0))]),
    ]


def sensor_cable(sensor, ev3, port):
    side = 1 if port in "34" else -1
    x, y, z = side*125, sensor[3], sensor[4]
    return step([], fill(
        "Plug a 25 cm cable into the sensor and into port {n}."
        "|Sett en kabel på 25 cm i sensoren og i port {n}."
        "|Вставьте кабель 25 см в датчик и в порт {n}."
        "|Stecke ein 25-cm-Kabel in den Sensor und in Anschluss {n}.", n="|".join([port]*4)),
        arrows=[cable(sensor, ev3, port, (x, y + 20, z + 50), (side*130, ev3[3] - 10, ev3[4] - 135), out=25, lift=40)], eye=(side, -.35, -.55))


def low_pins(front, white=False):
    """Pins from outside for the side frames, in the lower ends of the hanging beams."""
    if white:
        return step([p(2780, 0, d*110, y, z) for d in SIDES for z in (front, front + 160) for y in (0, 80)],
            "Push black pins from outside into holes 11 and 15 of each white beam, counted from the top. Half of every pin sticks out."
            "|Skyv svarte pinner utenfra inn i hull 11 og 15 i hver hvite bjelke, talt ovenfra. Halve pinnen stikker ut."
            "|Снаружи вставьте чёрные штифты в отверстия 11 и 15 каждой белой балки, считая сверху. Половина каждого штифта торчит наружу."
            "|Stecke von außen schwarze Stifte in Loch 11 und 15 jedes weißen Balkens, von oben gezählt. Jeder Stift schaut zur Hälfte heraus.")
    return step([p(2780, 0, d*110, 0, z) for d in SIDES for z in (front, front + 160)],
        "Push a black pin from outside into the lowest hole of each grey 11L beam. Half of every pin sticks out."
        "|Skyv en svart pinne utenfra inn i det nederste hullet i hver grå 11L-bjelke. Halve pinnen stikker ut."
        "|Снаружи вставьте чёрный штифт в самое нижнее отверстие каждой серой балки 11L. Половина каждого штифта торчит наружу."
        "|Stecke von außen einen schwarzen Stift in das unterste Loch jedes grauen 11L-Balkens. Jeder Stift schaut zur Hälfte heraus.")


def motor_cables(ev3, **drawing):
    return step([],
        "Turn the robot the right way up. Plug a 25 cm cable into each motor. The left motor goes to port B, the right one to port C."
        "|Snu roboten riktig vei. Sett en kabel på 25 cm i hver motor. Den venstre motoren går til port B, den høyre til port C."
        "|Поставьте робота правильно. Вставьте в каждый мотор кабель 25 см. Левый мотор ведёт в порт B, правый в порт C."
        "|Stelle den Roboter richtig herum hin. Stecke in jeden Motor ein 25-cm-Kabel. Der linke Motor kommt an Anschluss B, der rechte an Anschluss C.",
        **(dict(arrows=[cable(motor(d), ev3, port, (d*20, -60, 290), (-d*100, ev3[3] + 20, ev3[4] + 175), out=30, lift=50) for d, port in zip(SIDES, "BC")], eye=(.2, -.45, 1)) | drawing))


def geared_sides():
    """The two white side beams with short axles for a row of 24- and 8-tooth gears, built on the table."""
    def axle(d, z):  # The 8-tooth gears stand half a tooth (22.5 degrees) turned, so they mesh with the 24-tooth gears.
        return p(4519, 71, d*120, 0, z, tilt("xyz", 22.5*(abs(z) == 40)))
    return [
        step(both(lambda d: [p(32278, 15, d*120, 0, 0, XZ), axle(d, -80), axle(d, 80)]),
             "Build two side beams on the table, mirrored. Push 3L axles from outside through holes 4 and 12 of each white 15L beam. 1L sticks out on the outside for a gear."
             "|Bygg to sidebjelker på bordet, speilvendt. Skyv 3L-aksler utenfra gjennom hull 4 og 12 i hver hvite 15L-bjelke. 1L stikker ut på utsiden til et tannhjul."
             "|Соберите на столе две боковые балки, зеркально. Снаружи вставьте оси 3L в отверстия 4 и 12 каждой белой балки 15L. Снаружи торчит 1L для шестерни."
             "|Baue auf dem Tisch zwei Seitenbalken, spiegelbildlich. Schiebe von außen 3L-Achsen durch Loch 4 und 12 jedes weißen 15L-Balkens. Außen schaut 1L für ein Zahnrad heraus.",
             unit="frames", apart=70, pull=[((1, 4), (0, 0, 0)), ((2, 3), (100, 0, 0)), ((5, 6), (-100, 0, 0))]),
        step(both(lambda d: [axle(d, -40), axle(d, 40)]),
             "Push 3L axles from outside through holes 6 and 10 as well. Again 1L sticks out on the outside."
             "|Skyv 3L-aksler utenfra gjennom hull 6 og 10 også. Igjen stikker 1L ut på utsiden."
             "|Так же снаружи вставьте оси 3L в отверстия 6 и 10. Снаружи снова торчит 1L."
             "|Schiebe von außen auch durch Loch 6 und 10 je eine 3L-Achse. Außen schaut wieder 1L heraus.",
             unit="frames", apart=70, pull=[((1, 2), (100, 0, 0)), ((3, 4), (-100, 0, 0))]),
        step([p(3713, 71, d*100, 0, z, tilt("Zyx", 22.5*(abs(z) == 40))) for d in SIDES for z in (-80, -40, 40, 80)],
             "Push a grey bush onto each of the eight inner axle ends, up to the white beam."
             "|Skyv en grå bøssing på hver av de åtte indre akselendene, helt inn til den hvite bjelken."
             "|На каждый из восьми внутренних концов осей наденьте серую втулку вплотную к белой балке."
             "|Stecke auf jedes der acht inneren Achsenden eine graue Buchse, bis an den weißen Balken.",
             unit="frames", apart=70, pull=[(range(1, 5), (-80, 0, 0)), (range(5, 9), (80, 0, 0))]),
    ]


def double_motor_in(colour):
    return step([], fill(
        "Turn the robot upside down. Lay the double motor between the {beams}. The red hubs are at the front, the cable sockets at the rear."
        "|Snu roboten opp ned. Legg dobbeltmotoren mellom de {beams}. De røde navene er foran, kabelkontaktene bak."
        "|Переверните робота вверх дном. Положите двойной мотор между {beams}. Красные ступицы находятся спереди, разъёмы сзади."
        "|Drehe den Roboter auf den Kopf. Lege den Doppelmotor zwischen die {beams}. Die roten Naben sind vorn, die Kabelanschlüsse hinten.",
        beams={"white": "white beams|hvite bjelkene|белыми балками|weißen Balken",
               "grey": "grey beams|grå bjelkene|серыми балками|grauen Balken"}[colour]),
        join=["motors"], slide=[("motors", (0, 170, 0), [(d*60, 0, 0) for d in SIDES])], flip=True)


def sides_on(first, second, **drawing):
    holes = "|".join([f"{first}"]*4), "|".join([f"{second}"]*4)
    return step([], fill(
        "Press the side beams on from outside. The motor axle goes through hole 8 and the long blue pin into hole 15, counted from the front. The black pins go into holes {a} and {b}. Lift the motors slightly until the axle meets hole 8."
        "|Trykk på sidebjelkene utenfra. Motorakselen går gjennom hull 8 og den lange blå pinnen i hull 15, talt forfra. De svarte pinnene går i hull {a} og {b}. Løft motorene litt til akselen treffer hull 8."
        "|Наденьте снаружи боковые балки. Ось мотора проходит через отверстие 8, длинный синий штифт входит в отверстие 15, считая спереди. Чёрные штифты входят в отверстия {a} и {b}. Приподнимите моторы, чтобы ось попала в отверстие 8."
        "|Drücke die Seitenbalken von außen auf. Die Motorachse geht durch Loch 8 und der lange blaue Stift in Loch 15, von vorn gezählt. Die schwarzen Stifte kommen in Loch {a} und {b}. Hebe die Motoren etwas an, bis die Achse Loch 8 trifft.",
        a=holes[0], b=holes[1]), join=["frames"], flip=True, **drawing)


def gears():
    return [
        step([p("3648b", 72, d*140, 0, z, "yzx") for d in SIDES for z in (-80, 0, 80)],
             "Push a 24-tooth gear onto the front axle, the motor axle and the rear axle of each side. Turn all six so that the four round holes form an upright square."
             "|Skyv et tannhjul med 24 tenner på den fremre akselen, motorakselen og den bakre akselen på hver side. Drei alle seks så de fire runde hullene danner et loddrett kvadrat."
             "|С каждой стороны наденьте шестерни с 24 зубьями на переднюю ось, ось мотора и заднюю ось. Поверните все шесть так, чтобы четыре круглых отверстия стояли ровным квадратом."
             "|Schiebe auf jeder Seite ein Zahnrad mit 24 Zähnen auf die vordere Achse, die Motorachse und die hintere Achse. Drehe alle sechs so, dass die vier runden Löcher ein gerades Quadrat bilden."),
        step([p(10928, 72, d*140, 0, z, tilt("yzx", 22.5)) for d in SIDES for z in (-40, 40)],
             "Push an 8-tooth gear onto the two axles between them. Turn it until the teeth mesh. The big gears stay as they are. If one has turned, pull the small gear off and set both again."
             "|Skyv et tannhjul med 8 tenner på de to akslene mellom dem. Drei det til tennene griper inn. De store tannhjulene blir stående. Har ett dreid seg, tar du av det lille tannhjulet og stiller begge på nytt."
             "|На две оси между ними наденьте шестерни с 8 зубьями. Поворачивайте их, пока зубья не войдут в зацепление. Большие шестерни остаются на месте. Если одна повернулась, снимите малую шестерню и поставьте обе заново."
             "|Schiebe auf die zwei Achsen dazwischen je ein Zahnrad mit 8 Zähnen. Drehe es, bis die Zähne greifen. Die großen Zahnräder bleiben stehen. Hat sich eines gedreht, nimm das kleine Zahnrad ab und stelle beide neu ein."),
    ]
