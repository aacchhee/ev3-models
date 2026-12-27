"""Three-light Door, our own hand-moved door with a touch sensor. Static model, not built yet."""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from assembly import basis
from ownguide import Steps, build

steps = Steps()
add = steps.add
# +Z is the front of the door, +Y points down. Seen from the front, +X is on the left.
FRONT, FRONT_RIGHT = (.35, -.4, 1), (-.7, -.45, 1)
BACK, BACK_RIGHT = (.3, -.35, -1), (.75, -.4, -1)
STAY = 0, 0, 0
# The leaf turns about the two smooth pins at x=200, z=0. The drawings show it open.
HINGE, OPEN = 200, 35
FLAT, UPRIGHT, ALONG_X, SIDE = "zYx", "Xzy", "yzx", "yXz"
Z, Y = "zxy", "yxZ"


def p(pid, colour, x, y, z, axis="xyz"):
    return pid, colour, x, y, z, basis(axis)


def turned(x, z):
    c, s = cos(radians(OPEN)), sin(radians(OPEN))
    return c*x + s*z, c*z - s*x


def leaf(*row):
    pid, colour, x, y, z, m = p(*row)
    x, z = turned(x - HINGE, z)
    top, low = zip(*(turned(a, b) for a, b in zip(m[:3], m[6:])))
    return pid, colour, x + HINGE, y, z, (*top, *m[3:6], *low)


def out(way):
    """A shift square to the leaf, positive to the front."""
    x, z = turned(0, way)
    return x, 0, z


def deck(y):
    return [p(64179, 71, x, y, -40, FLAT) for x in (40, 180)]


def rail(y):
    return ((0, 0, -60), [p(2780, 0, x, y, -90, Z) for x in (80, 140)]), ((0, 0, -120), [p(41239, 71, 100, y, -100, ALONG_X)])


def through(y):
    return [p(6558, 1, x, y, -100, Z) for x in (0, 40, 180, 220)]


sill = add(FRONT,
    "You need sets 45544 and 45560 and one 35 cm cable. Lay two grey 5 × 7 frames flat on the table, short sides together. This is the bottom of the door frame. The long side nearest you is the front."
    "|Du trenger settene 45544 og 45560 og én kabel på 35 cm. Legg to grå 5 × 7-rammer flatt på bordet med kortsidene mot hverandre. Dette er bunnen av dørkarmen. Langsiden nærmest deg er forsiden."
    "|Нужны наборы 45544 и 45560 и один кабель 35 см. Положите на стол две серые рамки 5 × 7 короткими сторонами друг к другу. Это низ дверной коробки. Ближняя к вам длинная сторона — передняя."
    "|Du brauchst die Sets 45544 und 45560 und ein Kabel mit 35 cm. Lege zwei graue 5 × 7-Rahmen flach auf den Tisch, die kurzen Seiten aneinander. Das ist die Unterseite des Türrahmens. Die lange Seite vor dir ist vorn.",
    (STAY, deck(-30)))
base = add(BACK,
    "Turn the back towards you. Push a black pin into each frame, in the hole nearest the joint. Press a grey 13L beam onto both pins with holes 6 and 9, counted from the left. Its left end is level with the frames."
    "|Snu baksiden mot deg. Skyv en svart pinne inn i hver ramme, i hullet nærmest skjøten. Trykk en grå 13L-bjelke på begge pinnene med hull 6 og 9, talt fra venstre. Venstre ende er jevn med rammene."
    "|Поверните рамки задней стороной к себе. В каждую рамку вставьте чёрный штифт в отверстие, ближайшее к стыку. Наденьте на оба штифта серую балку 13L отверстиями 6 и 9, считая слева. Её левый конец вровень с рамками."
    "|Drehe die Rückseite zu dir. Stecke in jeden Rahmen einen schwarzen Stift, in das Loch neben der Fuge. Drücke einen grauen 13L-Balken mit Loch 6 und 9 auf beide Stifte, von links gezählt. Sein linkes Ende ist bündig mit den Rahmen.",
    *rail(-30))
corners = add((.3, -.65, -1),
    "Count from the left. Push four long blue pins, long end first, through holes 2, 4, 11 and 13 of the beam into the frames. Press a white L beam onto each pair. The short arms point to the middle, the long arms point up."
    "|Tell fra venstre. Skyv fire lange blå pinner, den lange enden først, gjennom hull 2, 4, 11 og 13 i bjelken og inn i rammene. Trykk en hvit L-bjelke på hvert par. De korte armene peker mot midten, de lange armene peker opp."
    "|Считайте слева. Вставьте четыре длинных синих штифта длинным концом вперёд через отверстия 2, 4, 11 и 13 балки в рамки. На каждую пару наденьте белую угловую балку. Короткие плечи смотрят к середине, длинные — вверх."
    "|Zähle von links. Schiebe vier lange blaue Stifte mit dem langen Ende voran durch Loch 2, 4, 11 und 13 des Balkens in die Rahmen. Drücke auf jedes Paar einen weißen Winkelbalken. Die kurzen Arme zeigen zur Mitte, die langen nach oben.",
    ((0, 0, -80), through(-30)), ((0, 0, -160), [p(32526, 15, 0, -110, -120, "xZy"), p(32526, 15, 220, -110, -120, UPRIGHT)]))
posts = add(FRONT_RIGHT,
    "Turn the front towards you. Count up from the corner hole on both L beams. Push a black pin into the second and the fourth hole above it. Press a white 15L beam onto each pair. It stands on the grey beam."
    "|Snu forsiden mot deg. Tell oppover fra hjørnehullet på begge L-bjelkene. Skyv en svart pinne inn i det andre og det fjerde hullet over det. Trykk en hvit 15L-bjelke på hvert par. Den står på den grå bjelken."
    "|Поверните коробку передней стороной к себе. На обеих угловых балках считайте вверх от углового отверстия. Вставьте чёрный штифт во второе и в четвёртое отверстие над ним. Наденьте на каждую пару белую балку 15L. Она стоит на серой балке."
    "|Drehe die Vorderseite zu dir. Zähle an beiden Winkelbalken vom Eckloch nach oben. Stecke je einen schwarzen Stift in das zweite und das vierte Loch darüber. Drücke auf jedes Paar einen weißen 15L-Balken. Er steht auf dem grauen Balken.",
    ((0, 0, 60), [p(2780, 0, x, y, -110, Z) for x in (0, 220) for y in (-70, -110)]),
    ((0, 0, 120), [p(32278, 15, x, -190, -100, UPRIGHT) for x in (0, 220)]))
add((.7, .75, 1),
    "Tip the frame onto its back. Push two black pins from below into the corner holes at the left end. Press a grey 13L beam onto them with holes 5 and 9, counted from the back. It is the first foot."
    "|Legg karmen på ryggen. Skyv to svarte pinner nedenfra inn i hjørnehullene i venstre ende. Trykk en grå 13L-bjelke på dem med hull 5 og 9, talt bakfra. Den er den første foten."
    "|Положите коробку на заднюю сторону. На левом конце вставьте снизу два чёрных штифта в угловые отверстия. Наденьте на них серую балку 13L отверстиями 5 и 9, считая сзади. Это первая опора."
    "|Lege den Rahmen auf die Rückseite. Stecke am linken Ende von unten zwei schwarze Stifte in die Ecklöcher. Drücke einen grauen 13L-Balken mit Loch 5 und 9 darauf, von hinten gezählt. Das ist der erste Fuß.",
    ((0, 60, 0), [p(2780, 0, 240, -20, z, Y) for z in (-80, 0)]), ((0, 110, 0), [p(41239, 71, 240, -10, -40)]))
arm = add(BACK,
    "Build this part on the table. Push black pins into holes 3 and 5 of a grey 13L beam, counted from the left. Press the long arm of a red L beam onto them. Its cross hole is over hole 6, the short arm up."
    "|Bygg denne delen på bordet. Skyv svarte pinner inn i hull 3 og 5 i en grå 13L-bjelke, talt fra venstre. Trykk den lange armen på en rød L-bjelke på dem. Krysshullet er over hull 6, den korte armen peker opp."
    "|Соберите этот узел на столе. Вставьте чёрные штифты в отверстия 3 и 5 серой балки 13L, считая слева. Наденьте на них длинное плечо красной угловой балки. Её крестовое отверстие напротив отверстия 6, короткое плечо смотрит вверх."
    "|Baue dieses Teil auf dem Tisch. Stecke schwarze Stifte in Loch 3 und 5 eines grauen 13L-Balkens, von links gezählt. Drücke den langen Arm eines roten Winkelbalkens darauf. Sein Kreuzloch ist über Loch 6, der kurze Arm zeigt nach oben.",
    (STAY, [p(41239, 71, 100, -170, -120, ALONG_X)]), ((0, 0, -60), [p(2780, 0, x, -170, -130, Z) for x in (20, 60)]),
    ((0, 0, -120), [p(32140, 4, 80, -170, -140, "YzX")]), show=[])
add(BACK,
    "Stand the frame up, its back towards you. Push a black pin into hole 7 of each white post, counted from below. Press the finished grey beam onto both pins with holes 2 and 13, counted from the left. The red beam faces you."
    "|Reis karmen opp med baksiden mot deg. Skyv en svart pinne inn i hull 7 i hver hvite stolpe, talt nedenfra. Trykk den ferdige grå bjelken på begge pinnene med hull 2 og 13, talt fra venstre. Den røde bjelken vender mot deg."
    "|Поставьте коробку задней стороной к себе. В каждую белую стойку вставьте чёрный штифт в отверстие 7, считая снизу. Наденьте готовую серую балку на оба штифта отверстиями 2 и 13, считая слева. Красная балка обращена к вам."
    "|Stelle den Rahmen auf, die Rückseite zu dir. Stecke in jeden weißen Pfosten einen schwarzen Stift in Loch 7, von unten gezählt. Drücke den fertigen grauen Balken mit Loch 2 und 13 auf beide Stifte, von links gezählt. Der rote Balken zeigt zu dir.",
    ((0, 0, -60), [p(2780, 0, x, -170, -110, Z) for x in (0, 220)]), carry=[((0, 0, -120), arm)])
bar = add((.9, -.5, .7),
    "Turn the front towards you. Push a grey 5L axle from behind through the red cross hole. Slide two grey blocks onto it from the front, round holes up. Push a grey bush on after them."
    "|Snu forsiden mot deg. Skyv en grå 5L-aksel bakfra gjennom det røde krysshullet. Skyv to grå klosser på den forfra med de runde hullene opp. Skyv en grå bøssing på etterpå."
    "|Поверните коробку передней стороной к себе. Сзади вставьте серую ось 5L в красное крестовое отверстие. Спереди наденьте на неё два серых блока круглыми отверстиями вверх. Затем наденьте серую втулку."
    "|Drehe die Vorderseite zu dir. Schiebe von hinten eine graue 5L-Achse durch das rote Kreuzloch. Schiebe von vorn zwei graue Blöcke darauf, die runden Löcher nach oben. Schiebe danach eine graue Buchse auf.",
    ((0, 0, -130), [p(32073, 71, 80, -170, -100, Z)]), ((0, 0, 60), [p(6536, 71, 80, -170, -100, "zYx")]),
    ((0, 0, 85), [p(6536, 71, 80, -170, -80, "zYx")]), ((0, 0, 115), [p(3713, 71, 80, -170, -60)]), zoom=130)
sensor = add((.25, -.5, 1),
    "Push a blue axle pin, round end first, into the rear block from the left. Push a black pin into the front block. Press the touch sensor onto both. The red button points to the front."
    "|Skyv en blå akselpinne, den runde enden først, inn i den bakre klossen fra venstre. Skyv en svart pinne inn i den fremre klossen. Trykk trykksensoren på begge. Den røde knappen peker fremover."
    "|Слева вставьте в задний блок синий осевой штифт круглым концом вперёд. В передний блок вставьте чёрный штифт. Наденьте на оба датчик касания. Красная кнопка смотрит вперёд."
    "|Stecke von links einen blauen Achsstift mit dem runden Ende voran in den hinteren Block. Stecke einen schwarzen Stift in den vorderen Block. Drücke den Berührungssensor auf beide. Der rote Taster zeigt nach vorn.",
    ((70, 0, 0), [p(43093, 1, 90, -190, -100), p(2780, 0, 90, -190, -80)]), ((150, 0, 0), [p(95648, 15, 100, -190, -100, "XyZ")]), show=arm + bar, zoom=110)
stand = add((-.55, -.5, 1),
    "Go to the right end of the door frame. Push black pins into its first and third side hole, counted from the front. Press a grey 5 × 7 frame upright onto them with the two inner holes of its long side."
    "|Gå til høyre ende av dørkarmen. Skyv svarte pinner inn i det første og det tredje sidehullet, talt forfra. Trykk en grå 5 × 7-ramme på høykant på dem med de to indre hullene i langsiden."
    "|Перейдите к правому концу дверной коробки. Вставьте чёрные штифты в её первое и третье боковые отверстия, считая спереди. Наденьте на них вертикально серую рамку 5 × 7 двумя внутренними отверстиями длинной стороны."
    "|Geh zum rechten Ende des Türrahmens. Stecke schwarze Stifte in sein erstes und drittes seitliches Loch, von vorn gezählt. Drücke einen grauen 5 × 7-Rahmen hochkant mit den zwei inneren Löchern der langen Seite darauf.",
    ((-60, 0, 0), [p(2780, 0, -30, -30, z) for z in (-60, -20)]), ((-120, 0, 0), [p(64179, 71, -40, -70, -40, SIDE)]), zoom=150)
add((-1, .6, .9),
    "Tip the door frame back a little. Under the upright frame are three holes in a row. Push black pins into the two outer ones. Press a grey 13L beam onto them as a foot, with holes 5 and 9, counted from the back."
    "|Vipp karmen litt bakover. Under den stående rammen er det tre hull på rad. Skyv svarte pinner inn i de to ytterste. Trykk en grå 13L-bjelke på dem som fot med hull 5 og 9, talt bakfra."
    "|Немного наклоните коробку назад. Снизу у стоящей рамки три отверстия в ряд. В два крайних вставьте чёрные штифты. Наденьте на них как опору серую балку 13L отверстиями 5 и 9, считая сзади."
    "|Kippe den Türrahmen etwas nach hinten. Unter dem stehenden Rahmen sind drei Löcher in einer Reihe. Stecke schwarze Stifte in die zwei äußeren. Drücke als Fuß einen grauen 13L-Balken mit Loch 5 und 9 darauf, von hinten gezählt.",
    ((0, 60, 0), [p(2780, 0, -40, -20, z, Y) for z in (-80, 0)]), ((0, 110, 0), [p(41239, 71, -40, -10, -40)]), zoom=150)
body = list(range(sum(len(step["parts"]) for step in steps)))
second = add((-1, .45, .9),
    "Build the second stand on the table. Hold a grey 5 × 7 frame with a long side down. Push black pins from below into the two outer holes of this side. Press a grey 13L beam onto them with holes 5 and 9."
    "|Bygg det andre stativet på bordet. Hold en grå 5 × 7-ramme med en langside ned. Skyv svarte pinner nedenfra inn i de to ytterste hullene i denne siden. Trykk en grå 13L-bjelke på dem med hull 5 og 9."
    "|Соберите на столе вторую опору. Держите серую рамку 5 × 7 длинной стороной вниз. Снизу вставьте чёрные штифты в два крайних отверстия этой стороны. Наденьте на них серую балку 13L отверстиями 5 и 9."
    "|Baue den zweiten Ständer auf dem Tisch. Halte einen grauen 5 × 7-Rahmen mit einer langen Seite nach unten. Stecke von unten schwarze Stifte in die zwei äußeren Löcher dieser Seite. Drücke einen grauen 13L-Balken mit Loch 5 und 9 darauf.",
    (STAY, [p(64179, 71, -240, -70, -40, SIDE)]), ((0, 60, 0), [p(2780, 0, -240, -20, z, Y) for z in (-80, 0)]),
    ((0, 110, 0), [p(41239, 71, -240, -10, -40)]), show=[])
add(FRONT_RIGHT,
    "Push black pins from the right into the two top corner holes of the upright frame."
    "|Skyv svarte pinner fra høyre inn i de to øverste hjørnehullene i den stående rammen."
    "|Справа вставьте чёрные штифты в два верхних угловых отверстия стоящей рамки."
    "|Stecke von rechts schwarze Stifte in die zwei oberen Ecklöcher des stehenden Rahmens.",
    ((-60, 0, 0), [p(2780, 0, -50, -110, z) for z in (-100, 20)]), show=body, zoom=150)
brick = add(FRONT_RIGHT,
    "Put the battery into the EV3. Turn the screen up and ports 1–4 to the front. Press the EV3 onto both pins from the right, with the middle hole of each three-hole row. Hold it until the next step."
    "|Sett batteriet i EV3-klossen. Snu skjermen opp og port 1–4 fremover. Trykk EV3-klossen på begge pinnene fra høyre, med midthullet i hver rad med tre hull. Hold den til neste trinn."
    "|Вставьте батарею в блок EV3. Поверните его экраном вверх, портами 1–4 вперёд. Справа наденьте блок EV3 на оба штифта средним отверстием каждого ряда по три отверстия. Держите его до следующего шага."
    "|Setze die Batterien oder den Akku in den EV3. Drehe das Display nach oben und die Anschlüsse 1–4 nach vorn. Drücke den EV3 von rechts auf beide Stifte, mit dem mittleren Loch jeder Dreierreihe. Halte ihn bis zum nächsten Schritt.",
    ((-90, 0, 0), [p("95646c01", 15, -140, -110, -40, "XyZ")]), show=[*body, second[-1] + 1, second[-1] + 2])
add((-1, -.5, .7),
    "On the right side of the EV3, push a black pin into the middle hole of each three-hole row. Press the second stand onto both pins with its top corner holes."
    "|Skyv en svart pinne inn i midthullet i begge radene med tre hull på høyre side av EV3-klossen. Trykk det andre stativet på begge pinnene med de øverste hjørnehullene."
    "|Справа на блоке EV3 вставьте по чёрному штифту в среднее отверстие обоих рядов по три отверстия. Наденьте на оба штифта вторую опору верхними угловыми отверстиями."
    "|Stecke an der rechten Seite des EV3 in das mittlere Loch jeder Dreierreihe einen schwarzen Stift. Drücke den zweiten Ständer mit den oberen Ecklöchern auf beide Stifte.",
    ((-60, 0, 0), [p(2780, 0, -230, -110, z) for z in (-100, 20)]), carry=[((-120, 0, 0), second)])
CABLE = [(100, -236, -138), (92, -240, -175), (30, -230, -190), (-40, -190, -165), (-62, -160, -90), (-70, -158, 20), (-76, -150, 105), (-83, -112, 138), (-83, -92, 110)]
add((-.8, -.75, 1),
    "Plug the 35 cm cable into the back of the touch sensor. Lead it behind the white post next to the EV3 and over the edge of the EV3. Plug it into port 1. Keep it away from the door opening."
    "|Sett kabelen på 35 cm inn bak i trykksensoren. Før den bak den hvite stolpen ved siden av EV3-klossen og over kanten av klossen. Sett den i port 1. Hold den unna døråpningen."
    "|Вставьте кабель 35 см сзади в датчик касания. Проведите его за белой стойкой рядом с блоком EV3 и через край блока. Вставьте его в порт 1. Не заводите его в дверной проём."
    "|Stecke das 35-cm-Kabel hinten in den Berührungssensor. Führe es hinter dem weißen Pfosten neben dem EV3 und über die Kante des EV3. Stecke es in Anschluss 1. Halte es von der Türöffnung fern.",
    carry=[(STAY, sensor[-1:] + brick)], arrows=[CABLE], second=dict(eye=(-.45, -.55, -1)))
left = add((.1, -.3, -1),
    "Build the door on the table. Push black pins into holes 1, 5, 6, 10, 11 and 15 of a white 15L beam."
    "|Bygg døren på bordet. Skyv svarte pinner inn i hull 1, 5, 6, 10, 11 og 15 i en hvit 15L-bjelke."
    "|Соберите дверь на столе. Вставьте чёрные штифты в отверстия 1, 5, 6, 10, 11 и 15 белой балки 15L."
    "|Baue die Tür auf dem Tisch. Stecke schwarze Stifte in Loch 1, 5, 6, 10, 11 und 15 eines weißen 15L-Balkens.",
    (STAY, [leaf(32278, 15, 220, -190, 20, UPRIGHT)]), (out(-60), [leaf(2780, 0, 220, y, 10, Z) for y in (-50, -130, -150, -230, -250, -330)]), show=[], up=(1, 0, 0))
door = left + add((.1, -.3, -1),
    "Take a second white 15L beam and count from the top. Push black pins into holes 1, 5, 10, 11 and 15. Hole 6 stays empty. Lay this beam to the left of the first one."
    "|Ta en hvit 15L-bjelke til og tell ovenfra. Skyv svarte pinner inn i hull 1, 5, 10, 11 og 15. Hull 6 skal være tomt. Legg denne bjelken til venstre for den første."
    "|Возьмите вторую белую балку 15L и считайте сверху. Вставьте чёрные штифты в отверстия 1, 5, 10, 11 и 15. Отверстие 6 остаётся пустым. Положите эту балку слева от первой."
    "|Nimm einen zweiten weißen 15L-Balken und zähle von oben. Stecke schwarze Stifte in Loch 1, 5, 10, 11 und 15. Loch 6 bleibt leer. Lege diesen Balken links neben den ersten.",
    (STAY, [leaf(32278, 15, 100, -190, 20, UPRIGHT)]), (out(-60), [leaf(2780, 0, 100, y, 10, Z) for y in (-50, -130, -150, -250, -330)]), show=left)
door += add((.35, -.35, -1),
    "Press three grey 5 × 7 frames onto the pins with their corner holes. Their long sides touch each other. The three windows stay open."
    "|Trykk tre grå 5 × 7-rammer på pinnene med hjørnehullene. Langsidene ligger mot hverandre. De tre vinduene er åpne."
    "|Наденьте на штифты три серые рамки 5 × 7 угловыми отверстиями. Их длинные стороны касаются друг друга. Три окна остаются открытыми."
    "|Drücke drei graue 5 × 7-Rahmen mit den Ecklöchern auf die Stifte. Ihre langen Seiten berühren sich. Die drei Fenster bleiben offen.",
    (out(-90), [leaf(64179, 71, 160, y, 0, ALONG_X) for y in (-90, -190, -290)]), show=door)
door += add((-.35, -.35, 1),
    "Turn the white beams towards you. Push a grey 5L axle through the empty hole and the frame. Slide a yellow half bush onto its rear end, level with the axle end. Push two grey bushes onto its front end. They are the handle."
    "|Snu de hvite bjelkene mot deg. Skyv en grå 5L-aksel gjennom det tomme hullet og rammen. Skyv en gul halvbøssing på den bakre enden, jevn med akselenden. Skyv to grå bøssinger på den fremre enden. De er håndtaket."
    "|Поверните дверь белыми балками к себе. Вставьте серую ось 5L через пустое отверстие и рамку. На её задний конец наденьте жёлтую полувтулку вровень с концом оси. На передний конец наденьте две серые втулки. Это ручка."
    "|Drehe die weißen Balken zu dir. Schiebe eine graue 5L-Achse durch das leere Loch und den Rahmen. Schiebe auf ihr hinteres Ende eine gelbe Halbbuchse, bündig mit dem Achsende. Schiebe auf das vordere Ende zwei graue Buchsen. Sie sind der Griff.",
    (out(130), [leaf(32073, 71, 100, -230, 30, Z)]), (out(-60), [leaf("32123a", 14, 100, -230, -15)]),
    (out(200), [leaf(3713, 71, 100, -230, 40)]), (out(235), [leaf(3713, 71, 100, -230, 60)]), show=door, zoom=130)
door += add((.5, -.8, 1),
    "Push a smooth grey pin from above into the top of the door. Use the first hole from the left."
    "|Skyv en glatt grå pinne ovenfra inn i toppen av døren. Bruk det første hullet fra venstre."
    "|Вставьте гладкий серый штифт сверху в верхний край двери. Возьмите первое отверстие слева."
    "|Stecke einen glatten grauen Stift von oben in die Oberseite der Tür. Nimm das erste Loch von links.",
    ((0, -60, 0), [p(3673, 71, HINGE, -340, 0, Y)]), show=door)
add((.5, -.55, 1),
    "Look from the front. On top of the left grey frame, find the second hole from the left in the front row. Push a smooth grey pin into it. Lower the door onto it with its first hole from the left. It must turn freely."
    "|Se forfra. Finn det andre hullet fra venstre i fremste rad oppå den venstre grå rammen. Skyv en glatt grå pinne inn i det. Senk døren ned på denne pinnen med det første hullet fra venstre. Den skal gå lett rundt."
    "|Смотрите спереди. Сверху на левой серой рамке найдите в переднем ряду второе отверстие слева. Вставьте в него гладкий серый штифт. Опустите дверь на этот штифт первым отверстием слева. Она должна свободно поворачиваться."
    "|Schau von vorn. Suche oben auf dem linken grauen Rahmen in der vorderen Reihe das zweite Loch von links. Stecke einen glatten grauen Stift hinein. Senke die Tür mit dem ersten Loch von links auf diesen Stift. Sie muss sich leicht drehen.",
    ((0, -60, 0), [p(3673, 71, HINGE, -40, 0, Y)]), carry=[((0, -130, 0), door)])
top = add(BACK,
    "Build the top on the table. Lay two grey 5 × 7 frames with the short sides together. Push black pins into both holes next to the joint. Press a grey 13L beam onto them with holes 6 and 9, counted from the left."
    "|Bygg toppen på bordet. Legg to grå 5 × 7-rammer med kortsidene mot hverandre. Skyv svarte pinner inn i begge hullene ved siden av skjøten. Trykk en grå 13L-bjelke på dem med hull 6 og 9, talt fra venstre."
    "|Соберите верх на столе. Положите две серые рамки 5 × 7 короткими сторонами друг к другу. Вставьте чёрные штифты в оба отверстия рядом со стыком. Наденьте на них серую балку 13L отверстиями 6 и 9, считая слева."
    "|Baue das Oberteil auf dem Tisch. Lege zwei graue 5 × 7-Rahmen mit den kurzen Seiten aneinander. Stecke schwarze Stifte in beide Löcher neben der Fuge. Drücke einen grauen 13L-Balken mit Loch 6 und 9 darauf, von links gezählt.",
    (STAY, deck(-350)), *rail(-350), show=[])
top += add(BACK,
    "Push four long blue pins, long end first, through holes 2, 4, 11 and 13 of the beam into the frames. Count from the left."
    "|Skyv fire lange blå pinner, den lange enden først, gjennom hull 2, 4, 11 og 13 i bjelken og inn i rammene. Tell fra venstre."
    "|Вставьте четыре длинных синих штифта длинным концом вперёд через отверстия 2, 4, 11 и 13 балки в рамки. Считайте слева."
    "|Schiebe vier lange blaue Stifte mit dem langen Ende voran durch Loch 2, 4, 11 und 13 des Balkens in die Rahmen. Zähle von links.",
    ((0, 0, -90), through(-350)), show=top)
add(BACK_RIGHT,
    "Turn the back of the door towards you. Lower the top onto the upper smooth pin and the two white posts. Push black pins into holes 12 and 14 of both posts, counted from below."
    "|Snu baksiden av døren mot deg. Senk toppen ned på den øverste glatte pinnen og de to hvite stolpene. Skyv svarte pinner inn i hull 12 og 14 i begge stolpene, talt nedenfra."
    "|Поверните дверь задней стороной к себе. Опустите верх на верхний гладкий штифт и две белые стойки. Вставьте чёрные штифты в отверстия 12 и 14 обеих стоек, считая снизу."
    "|Drehe die Rückseite der Tür zu dir. Senke das Oberteil auf den oberen glatten Stift und die zwei weißen Pfosten. Stecke schwarze Stifte in Loch 12 und 14 beider Pfosten, von unten gezählt.",
    ((0, 0, -60), [p(2780, 0, x, y, -110, Z) for x in (0, 220) for y in (-270, -310)]), carry=[((0, -100, 0), top)])
add(BACK_RIGHT,
    "Press the last two white L beams onto the black and blue pins. The short arms are at the top and point to the middle."
    "|Trykk de to siste hvite L-bjelkene på de svarte og blå pinnene. De korte armene er øverst og peker mot midten."
    "|Наденьте последние две белые угловые балки на чёрные и синие штифты. Короткие плечи вверху и смотрят к середине."
    "|Drücke die letzten zwei weißen Winkelbalken auf die schwarzen und blauen Stifte. Die kurzen Arme sind oben und zeigen zur Mitte.",
    ((0, 0, -90), [p(32526, 15, 0, -270, -120, "xzY"), p(32526, 15, 220, -270, -120, "XZY")]))
# The closing door: the handle on its circle about the hinge.
SWING = [(HINGE + 100*sin(radians(a)) - 100*cos(radians(a)), -230, 100*cos(radians(a)) + 100*sin(radians(a))) for a in (35, 27, 19, 11, 3)]
add((.45, -1.1, 1),
    "Close the door by hand until the button clicks. The sensor is also the stop, so do not slam the door. The closed door leaves a gap of about 3 cm on the right. That is correct."
    "|Lukk døren for hånd til knappen klikker. Sensoren er også dørstopperen, så ikke smell døren igjen. Den lukkede døren lar en åpning på omtrent 3 cm stå til høyre. Slik skal det være."
    "|Закройте дверь рукой до щелчка кнопки. Датчик служит и упором, поэтому не хлопайте дверью. Справа от закрытой двери остаётся зазор около 3 см. Так и должно быть."
    "|Schließe die Tür von Hand, bis der Taster klickt. Der Sensor ist auch der Anschlag, also schlage die Tür nicht zu. Rechts neben der geschlossenen Tür bleibt ein Spalt von etwa 3 cm. Das ist richtig so.",
    carry=[(STAY, door)], arrows=[SWING])

build(__file__, "Three-light Door", steps, "1 × 35 cm", [
    ("A door with three windows. You move it by hand. When it closes, it presses a touch sensor. The program can tell if the door is open or closed. There is no motor.",
     "En dør med tre vinduer. Du beveger den for hånd. Når den lukkes, trykker den på en trykksensor. Programmet kan se om døren er åpen eller lukket. Det er ingen motor.",
     "Дверь с тремя окнами. Вы двигаете её рукой. Закрываясь, она нажимает на датчик касания. Программа может узнать, открыта дверь или закрыта. Мотора нет.",
     "Eine Tür mit drei Fenstern. Du bewegst sie von Hand. Beim Schließen drückt sie auf einen Berührungssensor. Das Programm erkennt, ob die Tür offen oder zu ist. Es gibt keinen Motor."),
    ("Cable: 1 × 35 cm, touch sensor to port 1.",
     "Kabel: 1 × 35 cm, trykksensor til port 1.",
     "Кабель: 1 × 35 см, датчик касания в порт 1.",
     "Kabel: 1 × 35 cm, Berührungssensor an Anschluss 1."),
    ("Seen from the front, the hinge is on the left and the EV3 on the right. The drawings show the door 35° open. The closed door leaves a gap of about 3 cm on the right, where the sensor sits.",
     "Sett forfra er hengselen til venstre og EV3-klossen til høyre. Tegningene viser døren 35° åpen. Den lukkede døren lar en åpning på omtrent 3 cm stå til høyre, der sensoren sitter.",
     "Если смотреть спереди, петля слева, а блок EV3 справа. На рисунках дверь открыта на 35°. Справа от закрытой двери остаётся зазор около 3 см, там находится датчик.",
     "Von vorn gesehen ist das Scharnier links und der EV3 rechts. Die Zeichnungen zeigen die Tür 35° offen. Neben der geschlossenen Tür bleibt rechts ein Spalt von etwa 3 cm, dort sitzt der Sensor."),
    ("The rechargeable battery and the cover for six AA cells both fit. To change the battery, lay the door on its back. The EV3 is open from below.",
     "Både det oppladbare batteriet og lokket for seks AA-batterier passer. Legg døren på ryggen når du skal bytte batteri. EV3-klossen er åpen nedenfra.",
     "Подходят и аккумулятор, и крышка для шести батареек AA. Чтобы сменить батарею, положите дверь на заднюю сторону. Снизу блок EV3 открыт.",
     "Der Akku und der Deckel für sechs AA-Batterien passen beide. Lege die Tür zum Batteriewechsel auf die Rückseite. Der EV3 ist von unten offen.")],
      cover=(-.45, -.45, 1), front=(-.1, -.2, 1), back=(.12, -.2, -1), underside=(-.3, 1, .4))
