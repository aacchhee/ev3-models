"""Drive base of three of our collectors: EV3 on two long beams, two large motors, a steel ball at the back.

Pitch 20 LDU. +Z is the front with ports A to D, +Y points down. Seen from the front, +X is on the left.
"""
from assembly import basis
from ownguide import apart

FRONT, LEFT, BEHIND = (.55, -.6, 1), (1, -.45, .8), (.75, -.55, -1)
BATTERY = (
    "The rechargeable battery and the cover for six AA cells both fit. To change the battery, pull the whole rear bar straight back off the motors.",
    "Både det oppladbare batteriet og lokket for seks AA-batterier passer. Når du skal bytte batteri, trekker du hele den bakre bjelken rett bakover av motorene.",
    "Подходят и аккумулятор, и крышка для шести батареек AA. Чтобы сменить батарею, снимите всю заднюю балку с моторов прямо назад.",
    "Der Akku und der Deckel für sechs AA-Batterien passen beide. Zum Batteriewechsel ziehst du den ganzen hinteren Balken gerade nach hinten von den Motoren.")


def p(pid, colour, x, y, z, axis="xyz"):
    return pid, colour, x*20, y*20, z*20, basis(axis)


def both(pid, colour, x, y, z, axis="xyz", mirrored=None):
    return [p(pid, colour, s*x, y, z, axis if s > 0 else mirrored or axis) for s in (-1, 1)]


def brick(steps, z):
    """The EV3."""
    return steps.add(FRONT,
        "Put the battery into the EV3. Lay it flat, screen up. Turn ports A–D towards you. This side is the front."
        "|Sett batteriet i EV3-klossen. Legg den flatt med skjermen opp. Snu port A–D mot deg. Denne siden er fronten."
        "|Вставьте батарею в блок EV3. Положите его плашмя экраном вверх. Поверните порты A–D к себе. Эта сторона — перёд."
        "|Setze die Batterien oder den Akku in den EV3. Lege ihn flach hin, Display oben. Drehe die Anschlüsse A–D zu dir. Diese Seite ist vorn.",
        ((0, 0, 0), [p("95646c01", 15, 0, -7, z)]))


def long_front(steps):
    """EV3 and beams that reach out to the front, down to the pins for the motors."""
    brick(steps, -5)
    steps.add(LEFT,
        "The upper row on each side of the EV3 has three holes in front and three at the back. Push black pins into the first and third front hole and into the first back hole, counted from the front."
        "|Den øverste raden på hver side av EV3-klossen har tre hull foran og tre bak. Skyv svarte pinner inn i det første og tredje hullet foran og i det første hullet bak, talt forfra."
        "|В верхнем ряду на каждой стороне блока EV3 три отверстия спереди и три сзади. Вставьте чёрные штифты в первое и третье передние отверстия и в первое заднее, считая спереди."
        "|Die obere Reihe hat auf jeder Seite des EV3 vorn drei Löcher und hinten drei. Stecke schwarze Stifte in das erste und dritte Loch vorn und in das erste Loch hinten, von vorn gezählt.",
        *apart((60, 0, 0), [q for z in (-1, -3, -7) for q in both(2780, 0, 4.5, -7, z)]))
    steps.add(LEFT,
        "Press a white 15L beam onto the three pins on each side. It sticks out in front of the EV3. Count its holes from the front. The pins go into holes 9, 11 and 15."
        "|Trykk en hvit 15L-bjelke på de tre pinnene på hver side. Den stikker ut foran EV3-klossen. Tell hullene forfra. Pinnene går i hull 9, 11 og 15."
        "|С каждой стороны наденьте на три штифта белую балку 15L. Она выступает перед блоком EV3. Считайте отверстия спереди. Штифты входят в отверстия 9, 11 и 15."
        "|Drücke auf jeder Seite einen weißen 15L-Balken auf die drei Stifte. Er steht vorn über den EV3 hinaus. Zähle die Löcher von vorn. Die Stifte gehören in Loch 9, 11 und 15.",
        *apart((90, 0, 0), both(32278, 15, 5, -7, 0, "yxZ")))
    steps.add(LEFT,
        "Push black pins from outside into holes 10, 12 and 14 of both white beams. Count from the front."
        "|Skyv svarte pinner utenfra inn i hull 10, 12 og 14 i begge de hvite bjelkene. Tell forfra."
        "|Снаружи вставьте чёрные штифты в отверстия 10, 12 и 14 обеих белых балок. Считайте спереди."
        "|Stecke von außen schwarze Stifte in Loch 10, 12 und 14 beider weißer Balken. Zähle von vorn.",
        *apart((60, 0, 0), [q for z in (-2, -4, -6) for q in both(2780, 0, 5.5, -7, z)]))
    steps.add(LEFT,
        "Press the top hole of a grey 5L beam onto the front one of these pins on each side. The beam hangs down."
        "|Trykk det øverste hullet i en grå 5L-bjelke på den fremste av disse pinnene på hver side. Bjelken henger ned."
        "|С каждой стороны наденьте верхнее отверстие серой балки 5L на передний из этих штифтов. Балка висит вниз."
        "|Drücke auf jeder Seite das oberste Loch eines grauen 5L-Balkens auf den vordersten dieser Stifte. Der Balken hängt nach unten.",
        *apart((90, 0, 0), both(32316, 71, 6, -5, -2, "ZXy")))
    steps.add(LEFT,
        "Press a grey L beam onto the other two pins on each side. Its corner goes onto the front one, the long arm points down."
        "|Trykk en grå L-bjelke på de to andre pinnene på hver side. Hjørnet skal på den fremste av dem, den lange armen peker ned."
        "|На два других штифта с каждой стороны наденьте серую угловую балку. Угол идёт на передний из них, длинное плечо смотрит вниз."
        "|Drücke auf jeder Seite einen grauen Winkelbalken auf die anderen zwei Stifte. Die Ecke kommt auf den vorderen, der lange Arm zeigt nach unten.",
        *apart((90, 0, 0), both(32526, 71, 6, -3, -4, "ZxY")))
    steps.add(LEFT,
        "Push a black pin from outside into the lowest hole of all four grey beams."
        "|Skyv en svart pinne utenfra inn i det nederste hullet i alle fire grå bjelkene."
        "|Снаружи вставьте чёрный штифт в самое нижнее отверстие каждой из четырёх серых балок."
        "|Stecke von außen einen schwarzen Stift in das unterste Loch aller vier grauen Balken.",
        *apart((120, 0, 0), [q for z in (-2, -4) for q in both(2780, 0, 6.5, -3, z)]))


def motors(steps):
    """Two large motors on the two lowest pins of each side."""
    return steps.add(LEFT,
        "Press a large motor onto the two lowest pins on each side. The pins go into the two round holes on top of the motor. The red hub points to the front."
        "|Trykk en stor motor på de to nederste pinnene på hver side. Pinnene går i de to runde hullene øverst på motoren. Det røde navet peker framover."
        "|С каждой стороны наденьте большой мотор на два нижних штифта. Они входят в два круглых отверстия сверху на моторе. Красная ступица смотрит вперёд."
        "|Drücke auf jeder Seite einen großen Motor auf die zwei untersten Stifte. Sie gehören in die zwei runden Löcher oben am Motor. Die rote Nabe zeigt nach vorn.",
        *apart((110, 0, 0), both(95658, 15, 7, 0, 0)))


def cables(steps, pair, ways, lay):
    """The two 35 cm cables of the large motors. pair: numbers of the motors. ways: from the socket to the port, right side."""
    front, lay = [], lay.split("|")
    for side, port in ((-1, -29), (1, -1)):
        front.append([(side*x, y, z) for x, y, z in ways[:-2]] + [(port, y, z) for _, y, z in ways[-2:]])
    text = ("Look from behind. Connect the left motor to port B and the right motor to port C with the two 35 cm cables. ",
            "Se bakfra. Koble den venstre motoren til port B og den høyre til port C med de to kablene på 35 cm. ",
            "Смотрите сзади. Двумя кабелями 35 см подключите левый мотор к порту B, правый — к порту C. ",
            "Schau von hinten. Verbinde mit den zwei 35-cm-Kabeln den linken Motor mit Anschluss B und den rechten mit Anschluss C. ")
    steps.add((.12, -.7, -1), "|".join(a + b for a, b in zip(text, lay, strict=True)), carry=[((0, 0, 0), [0, *pair])],
              arrows=front, zoom=20, second=dict(eye=(.12, -.55, 1)))


def rear_bar(steps):
    """White cross beam with the steel ball. It comes off in one piece for a new battery."""
    bar = steps.add((.45, -.6, -1),
        "Build the rear bar on the table. Push a black pin from the front into both end holes of a white 15L beam."
        "|Bygg den bakre bjelken på bordet. Skyv en svart pinne forfra inn i begge endehullene på en hvit 15L-bjelke."
        "|Соберите заднюю балку на столе. Спереди вставьте чёрный штифт в оба крайних отверстия белой балки 15L."
        "|Baue den hinteren Balken auf dem Tisch. Stecke von vorn einen schwarzen Stift in beide Endlöcher eines weißen 15L-Balkens.",
        ((0, 0, 0), [p(32278, 15, 0, 0, -12, "yzx")]), ((0, 0, 60), both(2780, 0, 7, 0, -11.5, "zxy")), show=[])
    bar += steps.add((.45, -.6, -1),
        "Press a grey L beam onto each pin with the middle hole of its short arm. The corners are at the top. The long arms point to each other."
        "|Trykk en grå L-bjelke på hver pinne med det midterste hullet i den korte armen. Hjørnene er øverst. De lange armene peker mot hverandre."
        "|На каждый штифт наденьте серую угловую балку средним отверстием короткого плеча. Углы сверху. Длинные плечи смотрят друг на друга."
        "|Drücke auf jeden Stift einen grauen Winkelbalken mit dem mittleren Loch des kurzen Arms. Die Ecken sind oben. Die langen Arme zeigen zueinander.",
        ((0, 0, 90), [p(32526, 71, 3, -1, -11, "yzx"), p(32526, 71, -3, -1, -11, "yZX")]), show=bar)
    pins = steps.add(BEHIND,
        "Look at the back of both motors. Push black pins into the inner and the middle hole of the lower row. Press the rear bar onto these four pins, white beam at the back."
        "|Se på baksiden av begge motorene. Skyv svarte pinner inn i det innerste og det midterste hullet i den nederste raden. Trykk den bakre bjelken på disse fire pinnene, med den hvite bjelken bakerst."
        "|Посмотрите на моторы сзади. Вставьте чёрные штифты во внутреннее и среднее отверстия нижнего ряда. Наденьте на эти четыре штифта заднюю балку, белая балка сзади."
        "|Schau von hinten auf beide Motoren. Stecke schwarze Stifte in das innere und das mittlere Loch der unteren Reihe. Drücke den hinteren Balken auf diese vier Stifte, der weiße Balken ist hinten.",
        ((0, 0, -60), [q for x in (6, 7) for q in both(2780, 0, x, -1, -10.5, "zxy")]), carry=[((0, 0, -140), bar)])
    ball = steps.add((.75, -.25, -1),
        "Push black pins from behind into the holes left and right of the middle hole of the white beam. Press the ball holder onto them, opening down. Press the steel ball in from below."
        "|Skyv svarte pinner bakfra inn i hullene til venstre og høyre for midthullet i den hvite bjelken. Trykk kuleholderen på dem med åpningen ned. Trykk stålkulen inn nedenfra."
        "|Сзади вставьте чёрные штифты в отверстия слева и справа от среднего отверстия белой балки. Наденьте на них держатель шара отверстием вниз. Снизу вдавите стальной шар."
        "|Stecke von hinten schwarze Stifte in die Löcher links und rechts neben dem mittleren Loch des weißen Balkens. Drücke den Kugelhalter darauf, Öffnung nach unten. Drücke die Stahlkugel von unten hinein.",
        ((0, 0, -60), both(2780, 0, 1, 0, -12.5, "zxy")), ((0, 0, -120), [p(92911, 72, 0, 2, -13, "xzY")]),
        ((0, 70, -120), [p(99948, 80, 0, 2, -13)]), arrows=[[(0, 88, -380), (0, 62, -380)]], zoom=170)
    return bar + pins + ball


def wheels(steps):
    """Two wheels on 9L axles, held by a bush on each side of the hub."""
    def table(side, out):
        """The two wheels lie on the table one behind the other."""
        return side*(out - 170), 0, side*-75

    def rows(side, pid, colour, x):
        return [q for q in both(pid, colour, x, 0, 0, "Zyx", "zyX") if q[2]*side > 0]

    sides = (1, -1)
    rims = steps.add((.25, -.5, 1),
        "Take two rims and two tyres. Pull a tyre onto each rim."
        "|Ta to felger og to dekk. Trekk et dekk på hver felg."
        "|Возьмите два диска и две шины. Наденьте на каждый диск шину."
        "|Nimm zwei Felgen und zwei Reifen. Ziehe auf jede Felge einen Reifen.",
        *((table(s, 0), rows(s, 56908, 71, 10.55)) for s in sides), *((table(s, 125), rows(s, 41897, 0, 10.55)) for s in sides),
        show=[], arrows=[[(s*x, 0, s*-75) for x in (126, 86)] for s in sides])
    axles = steps.add((.6, -.35, 1),
        "Build two wheels on the table. Slide a grey bush, a wheel and another grey bush onto each grey 9L axle. The round tube in the middle of the rim points to the outer end. About 3 mm of axle shows there."
        "|Bygg to hjul på bordet. Tre en grå bøssing, et hjul og en grå bøssing til på hver grå 9L-aksel. Det runde røret midt i felgen peker mot den ytre enden. Der stikker omtrent 3 mm av akselen ut."
        "|Соберите на столе два колеса. На каждую серую ось 9L наденьте серую втулку, колесо и ещё одну серую втулку. Круглая трубка в середине диска смотрит на наружный конец. Там видно около 3 мм оси."
        "|Baue zwei Räder auf dem Tisch. Schiebe eine graue Buchse, ein Rad und noch eine graue Buchse auf jede graue 9L-Achse. Das runde Rohr in der Felgenmitte zeigt zum äußeren Ende. Dort schauen etwa 3 mm Achse heraus.",
        *((table(s, -40), [q for q in both(60485, 71, 8.5, 0, 0) if q[2]*s > 0]) for s in sides),
        *((table(s, out), [q for q in both(3713, 71, x, 0, 0, "zyX") if q[2]*s > 0]) for x, out in ((9.05, 70), (12.06, 190)) for s in sides),
        show=[], carry=[(table(s, 125), [rims[0 if s > 0 else 1], rims[2 if s > 0 else 3]]) for s in sides])
    units = {s: [rims[i], rims[i + 2], axles[i], axles[i + 2], axles[i + 4]] for i, s in enumerate(sides)}
    return rims + axles + steps.add(LEFT,
        "Push each axle from outside through the red hub of a motor. Press a grey bush onto the inner end, tight against the hub. The wheels must turn freely and not touch the motors."
        "|Skyv hver aksel utenfra gjennom det røde navet på en motor. Trykk en grå bøssing på den indre enden, helt inntil navet. Hjulene skal gå lett og ikke ta borti motorene."
        "|Вставьте каждую ось снаружи насквозь в красную ступицу мотора. На внутренний конец наденьте серую втулку вплотную к ступице. Колёса должны легко вращаться и не касаться моторов."
        "|Schiebe jede Achse von außen durch die rote Nabe eines Motors. Drücke eine graue Buchse auf das innere Ende, dicht an die Nabe. Die Räder müssen leicht laufen und dürfen die Motoren nicht berühren.",
        *(((-s*70, 0, 0), [q for q in both(3713, 71, 4.9, 0, 0, "zyX") if q[2]*s > 0]) for s in sides),
        carry=[((s*200, 0, 0), units[s]) for s in sides])
