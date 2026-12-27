"""Volume Meter, our own robot with a tilting ultrasonic sensor. Static model, not built yet. +Y down, the robot drives to +Z."""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import basis
from ownguide import Steps, apart, build

steps = Steps()
add = steps.add
# Left and right are seen from behind: +X is on the right.
FRONT, REAR, LEFT = (.6, -.45, 1), (.5, -.5, -1), (-1, -.4, .6)
STAY = 0, 0, 0
# Full beams have local holes along Y and length along Z.
along_x, along_y = "yzx", "zxy"
ABOVE, BEHIND = (-.45, -1.1, -1), (-1, -.4, -.6)
tilt = -240                                     # height of the sensor axle
# Ways of the cables from the socket to the port, and the swing of the eyes.
PORT_A = [(119, -242, -40), (165, -242, -36), (180, -225, 10), (150, -190, 60), (60, -145, 70), (-25, -125, 50), (-54, -95, 44), (-57, -50, 36)]
PORT_B = [(-140, -62, -249), (-140, -78, -270), (-136, -112, -272), (-124, -138, -235), (-105, -140, -160), (-80, -135, -40), (-58, -125, 20), (-32, -95, 42), (-29, -50, 36)]
PORT_C = [(140, -62, -249), (140, -78, -270), (136, -112, -272), (124, -138, -235), (105, -140, -160), (80, -135, -40), (45, -125, 20), (4, -95, 42), (-1, -50, 36)]
PORT_4 = [(-230, -286, -77), (-230, -284, -130), (-215, -250, -200), (-150, -190, -255), (-30, -155, -280), (45, -130, -285), (57, -95, -284), (57, -50, -276)]
TILT = [(-230, tilt - 150*sin(radians(a)), -40 + 150*cos(radians(a))) for a in range(18, 87, 7)]


def p(pid, colour, x, y, z, axis="xyz"):
    return pid, colour, x, y, z, basis(axis)


def pair(pid, colour, x, y, z, axis="xyz"):
    return [p(pid, colour, s*x, y, z, axis) for s in (-1, 1)]


def half(x):
    return pair("32123a", 14, x, 0, 0, "Zyx")


add((-.7, .75, 1),
    "Push black pins from below into holes 2 and 4 of two white 15L beams, counted from one end. Press a red 3L beam onto each pair with its end holes. The red beams slide on the floor."
    "|Skyv svarte pinner nedenfra inn i hull 2 og 4 i to hvite 15L-bjelker, talt fra den ene enden. Trykk en rød 3L-bjelke på hvert par med endehullene. De røde bjelkene glir på gulvet."
    "|Снизу вставьте чёрные штифты в отверстия 2 и 4 двух белых балок 15L, считая от одного конца. На каждую пару наденьте крайними отверстиями красную балку 3L. Красные балки скользят по полу."
    "|Stecke von unten schwarze Stifte in Loch 2 und 4 von zwei weißen 15L-Balken, von einem Ende gezählt. Drücke auf jedes Paar einen roten 3L-Balken mit den Endlöchern. Die roten Balken gleiten auf dem Boden.",
    (STAY, pair(32278, 15, 60, 40, -140)), ((0, 60, 0), [q for z in (-260, -220) for q in pair(2780, 0, 60, 50, z, "yXz")]),
    ((0, 110, 0), pair(32523, 4, 60, 60, -240)))
add((-.7, -.75, 1),
    "Turn both white beams over, so that the red beams are at the bottom. Lay them next to each other, the red beams at the rear. Push black pins from above into the front hole and into hole 3 from the rear of both beams."
    "|Snu begge de hvite bjelkene, så de røde bjelkene er nederst. Legg dem ved siden av hverandre med de røde bjelkene bak. Skyv svarte pinner ovenfra inn i det fremste hullet og i hull 3 bakfra i begge bjelkene."
    "|Переверните обе белые балки, чтобы красные балки были внизу. Положите их рядом, красными балками назад. Сверху вставьте чёрные штифты в переднее отверстие и в отверстие 3 сзади обеих балок."
    "|Drehe beide weißen Balken um, sodass die roten Balken unten sind. Lege sie nebeneinander, die roten Balken hinten. Stecke von oben schwarze Stifte in das vordere Loch und in Loch 3 von hinten in beiden Balken.",
    ((0, -70, 0), [q for z in (-240, 0) for q in pair(2780, 0, 60, 30, z, "yXz")]))
brick = add(FRONT,
    "Put the battery into the EV3. Hold the EV3 with the screen up and ports A–D to the front. Press it onto the four pins with the outermost hole at each corner. From now on, left and right are seen from behind."
    "|Sett batteriet i EV3-klossen. Hold EV3-klossen med skjermen opp og port A–D fremover. Trykk den på de fire pinnene med det ytterste hullet i hvert hjørne. Fra nå av er venstre og høyre sett bakfra."
    "|Вставьте батарею в блок EV3. Держите блок экраном вверх, портами A–D вперёд. Наденьте его на четыре штифта крайним отверстием у каждого угла. Дальше лево и право — если смотреть сзади."
    "|Setze die Batterien oder den Akku in den EV3. Halte den EV3 mit dem Display oben und den Anschlüssen A–D vorn. Drücke ihn mit dem äußersten Loch an jeder Ecke auf die vier Stifte. Ab jetzt gelten links und rechts von hinten gesehen.",
    ((0, -110, 0), [p("95646c01", 15, 0, -60, -120)]))
add(REAR,
    "At the front of each EV3 side are three holes above each other. Push black pins into the two lower ones."
    "|Foran på hver side av EV3-klossen er det tre hull over hverandre. Skyv svarte pinner inn i de to nederste."
    "|Спереди на каждом боку блока EV3 есть три отверстия одно над другим. Вставьте чёрные штифты в два нижних."
    "|Vorn an jeder Seite des EV3 sind drei Löcher übereinander. Stecke schwarze Stifte in die zwei unteren.",
    *apart((60, 0, 0), [q for y in (-40, -20) for q in pair(2780, 0, 90, y, -40)]))
add(REAR,
    "Press an upright white 15L beam onto the two pins on the left. Press an upright grey 11L beam onto the two pins on the right. Use holes 3 and 4 from the bottom. The white beam is the tall post."
    "|Trykk en stående hvit 15L-bjelke på de to pinnene til venstre. Trykk en stående grå 11L-bjelke på de to pinnene til høyre. Bruk hull 3 og 4 nedenfra. Den hvite bjelken er den høye stolpen."
    "|Слева наденьте на два штифта вертикально белую балку 15L. Справа наденьте на два штифта вертикально серую балку 11L. Используйте отверстия 3 и 4 снизу. Белая балка — это высокая стойка."
    "|Drücke links einen stehenden weißen 15L-Balken auf die zwei Stifte. Drücke rechts einen stehenden grauen 11L-Balken auf die zwei Stifte. Nimm Loch 3 und 4 von unten. Der weiße Balken ist der hohe Pfosten.",
    *apart((120, 0, 0), [p(32278, 15, -100, -120, -40, along_y), p(32525, 71, 100, -80, -40, along_y)]))
add(FRONT,
    "Count the holes of both posts from the bottom. Push black pins from outside into holes 7 and 8."
    "|Tell hullene i begge stolpene nedenfra. Skyv svarte pinner utenfra inn i hull 7 og 8."
    "|Считайте отверстия обеих стоек снизу. Снаружи вставьте чёрные штифты в отверстия 7 и 8."
    "|Zähle die Löcher beider Pfosten von unten. Stecke von außen schwarze Stifte in Loch 7 und 8.",
    *apart((60, 0, 0), [q for y in (-120, -100) for q in pair(2780, 0, 110, y, -40)]), zoom=130)
add(FRONT,
    "Hold two white L beams with the long arm upright. The short arm is at the bottom and points back. Press each one onto a pair of pins with holes 2 and 3 of the long arm, counted from the top."
    "|Hold to hvite L-bjelker med den lange armen loddrett. Den korte armen er nederst og peker bakover. Trykk hver av dem på et par pinner med hull 2 og 3 i den lange armen, talt ovenfra."
    "|Возьмите две белые угловые балки, длинное плечо вертикально. Короткое плечо внизу и смотрит назад. Наденьте каждую на пару штифтов отверстиями 2 и 3 длинного плеча, считая сверху."
    "|Halte zwei weiße Winkelbalken mit dem langen Arm senkrecht. Der kurze Arm ist unten und zeigt nach hinten. Drücke jeden auf ein Paar Stifte, mit Loch 2 und 3 des langen Arms von oben gezählt.",
    *apart((120, 0, 0), pair(32526, 15, 120, -140, -40, "ZXy")), zoom=130)
add(FRONT,
    "Push a long blue pin, long end first, through the corner hole of each L beam into the post. It sticks out 1L. Push a black pin from outside into the last hole of each short arm. The motors will sit on these pins."
    "|Skyv en lang blå pinne, den lange enden først, gjennom hjørnehullet i hver L-bjelke og inn i stolpen. Den stikker ut 1L. Skyv en svart pinne utenfra inn i det siste hullet i hver kort arm. På disse pinnene skal motorene sitte."
    "|Вставьте длинный синий штифт длинным концом вперёд через угловое отверстие каждой угловой балки в стойку. Он выступает на 1L. В последнее отверстие каждого короткого плеча вставьте снаружи чёрный штифт. На этих штифтах будут сидеть моторы."
    "|Schiebe einen langen blauen Stift mit dem langen Ende voran durch das Eckloch jedes Winkelbalkens in den Pfosten. Er steht 1L heraus. Stecke von außen einen schwarzen Stift in das letzte Loch jedes kurzen Arms. Auf diesen Stiften sitzen später die Motoren.",
    *apart((90, 0, 0), [p(6558, 1, d*120, -60, -40, "XyZ" if d == 1 else "xyz") for d in (-1, 1)]), *apart((70, 0, 0), pair(2780, 0, 130, -60, -80)), zoom=130)
drives = add(FRONT,
    "Lay two large motors side by side, the red hubs at the front. Push a yellow half bush onto the end of two black 8L axles. Push the axles from the middle outwards through the red hubs. The half bushes stop them there."
    "|Legg to store motorer ved siden av hverandre med de røde navene foran. Skyv en gul halvbøssing på enden av to svarte 8L-aksler. Skyv akslene fra midten og utover gjennom de røde navene. Halvbøssingene stopper dem der."
    "|Положите два больших мотора рядом, красными ступицами вперёд. На конец двух чёрных осей 8L наденьте по жёлтой полувтулке. Вставьте оси от середины наружу через отверстия красных ступиц. Полувтулки их там останавливают."
    "|Lege zwei große Motoren nebeneinander, die roten Naben vorn. Schiebe auf das Ende von zwei schwarzen 8L-Achsen je eine gelbe Halbbuchse. Schiebe die Achsen von der Mitte nach außen durch die roten Naben. Dort halten die Halbbuchsen sie an.",
    *apart((145, 0, 0), pair(95658, 15, 140, 0, 0)), *apart((-25, 0, 0), pair(3707, 0, 170, 0, 0)), *apart((-75, 0, 0), half(105)), show=[])
add(FRONT,
    "Hold a motor on each side with the red hub at the front and the narrow fork on top. Press the two round holes of the fork onto the blue pin and the black pin."
    "|Hold en motor på hver side med det røde navet foran og den smale gaffelen øverst. Trykk de to runde hullene i gaffelen på den blå og den svarte pinnen."
    "|Держите с каждой стороны мотор красной ступицей вперёд, узкой вилкой вверх. Наденьте два круглых отверстия вилки на синий и чёрный штифты."
    "|Halte auf jeder Seite einen Motor, die rote Nabe vorn, die schmale Gabel oben. Drücke die zwei runden Löcher der Gabel auf den blauen und den schwarzen Stift.",
    carry=steps.aside((100, 0, 0), drives))
add(FRONT,
    "Slide two yellow half bushes onto each axle, tight against the red hub."
    "|Skyv to gule halvbøssinger på hver aksel, helt inn mot det røde navet."
    "|На каждую ось наденьте две жёлтые полувтулки вплотную к красной ступице."
    "|Schiebe auf jede Achse zwei gelbe Halbbuchsen, dicht an die rote Nabe.",
    *apart((95, 0, 0), half(175)), *apart((125, 0, 0), half(185)), zoom=90)
add(REAR,
    "At the rear, each large motor has a row of three holes above the socket. Push black pins into the two holes nearest to the EV3. Press a white 15L beam across with the two outer holes at each end."
    "|Bak har hver stor motor en rad med tre hull over kontakten. Skyv svarte pinner inn i de to hullene nærmest EV3-klossen. Trykk en hvit 15L-bjelke på tvers med de to ytterste hullene i hver ende."
    "|Сзади у каждого большого мотора над разъёмом ряд из трёх отверстий. Вставьте чёрные штифты в два отверстия, ближайшие к блоку EV3. Наденьте поперёк белую балку 15L двумя крайними отверстиями с каждого конца."
    "|Hinten hat jeder große Motor über der Buchse eine Reihe mit drei Löchern. Stecke schwarze Stifte in die zwei Löcher, die dem EV3 am nächsten sind. Drücke einen weißen 15L-Balken mit den zwei äußeren Löchern an jedem Ende quer darauf.",
    ((0, 0, -60), [q for x in (120, 140) for q in pair(2780, 0, x, -100, -210, "zxy")]), ((0, 0, -120), [p(32278, 15, 0, -100, -220, along_x)]))
wheels = add((.2, -.35, 1),
    "Take two rims and two tyres. Pull a tyre onto each rim."
    "|Ta to felger og to dekk. Trekk et dekk på hver felg."
    "|Возьмите два диска и две шины. Наденьте на каждый диск шину."
    "|Nimm zwei Felgen und zwei Reifen. Ziehe auf jede Felge einen Reifen.",
    *apart((-110, 0, 0), [p(56908, 71, d*210, 0, 0, "Zyx" if d > 0 else "zyX") for d in (-1, 1)]),
    *apart((0, 0, 0), [p(41897, 0, d*210, 0, 0, "Zyx" if d > 0 else "zyX") for d in (-1, 1)]), show=[],
    arrows=[[(s*176, 0, 0), (s*136, 0, 0)] for s in (-1, 1)])
add(LEFT,
    "Slide a wheel onto each axle, the deep side outwards. Slide a yellow half bush on after it. Turn both wheels by hand. They must run freely."
    "|Skyv et hjul på hver aksel med den dype siden ut. Skyv en gul halvbøssing på utenfor. Drei begge hjulene for hånd. De skal gå lett."
    "|Наденьте на каждую ось колесо глубокой стороной наружу. Снаружи наденьте жёлтую полувтулку. Поверните оба колеса рукой. Они должны вращаться свободно."
    "|Schiebe auf jede Achse ein Rad, die tiefe Seite nach außen. Schiebe danach eine gelbe Halbbuchse auf. Drehe beide Räder von Hand. Sie müssen frei laufen.",
    *apart((290, 0, 0), half(235)), carry=steps.aside((110, 0, 0), wheels))
add(FRONT,
    "Count the holes of both posts from the bottom. Push black pins from outside into holes 10 and 11. Press a dark grey block onto each pair with its two round holes. The cross hole is at the top."
    "|Tell hullene i begge stolpene nedenfra. Skyv svarte pinner utenfra inn i hull 10 og 11. Trykk en mørkegrå kloss på hvert par med de to runde hullene. Krysshullet er øverst."
    "|Считайте отверстия обеих стоек снизу. Снаружи вставьте чёрные штифты в отверстия 10 и 11. На каждую пару наденьте тёмно-серый блок двумя круглыми отверстиями. Крестовое отверстие сверху."
    "|Zähle die Löcher beider Pfosten von unten. Stecke von außen schwarze Stifte in Loch 10 und 11. Drücke auf jedes Paar einen dunkelgrauen Block mit den zwei runden Löchern. Das Kreuzloch ist oben.",
    *apart((60, 0, 0), [q for y in (-180, -160) for q in pair(2780, 0, 110, y, -40)]), *apart((115, 0, 0), pair(42003, 72, 120, -180, -40, "zyX")), zoom=130)
add(FRONT,
    "Push a grey 5L axle from the front through the cross hole of each block. Slide a grey bush onto both ends of each axle, tight against the block. The axle sticks out 1L at each end."
    "|Skyv en grå 5L-aksel forfra gjennom krysshullet i hver kloss. Skyv en grå bøssing på begge endene av hver aksel, helt inn mot klossen. Akselen stikker ut 1L i hver ende."
    "|Спереди вставьте серую ось 5L в крестовое отверстие каждого блока. На оба конца каждой оси наденьте по серой втулке вплотную к блоку. Ось выступает на 1L с каждого конца."
    "|Schiebe von vorn eine graue 5L-Achse durch das Kreuzloch jedes Blocks. Schiebe auf beide Enden jeder Achse eine graue Buchse, dicht an den Block. Die Achse steht an jedem Ende 1L heraus.",
    ((0, 0, 85), pair(32073, 71, 120, -200, -40, "zxy")), ((0, 0, 165), pair(3713, 71, 120, -200, -20)), ((0, 0, -60), pair(3713, 71, 120, -200, -60)), zoom=130)
motor = add((.5, .8, .9),
    "Take the medium motor. Its lower block has a cross in the middle and a round hole on each side of it. Push black pins into the round holes, two at the front and two at the rear."
    "|Ta den mellomstore motoren. Blokken under den har et kryss i midten og et rundt hull på hver side av det. Skyv svarte pinner inn i de runde hullene, to foran og to bak."
    "|Возьмите средний мотор. У его нижнего выступа посередине крест, а с каждой стороны от него круглое отверстие. Вставьте в круглые отверстия чёрные штифты: два спереди и два сзади."
    "|Nimm den mittleren Motor. Sein unterer Block hat in der Mitte ein Kreuz und auf jeder Seite davon ein rundes Loch. Stecke schwarze Stifte in die runden Löcher, zwei vorn und zwei hinten.",
    (STAY, [p(99455, 15, -70, tilt, -40, "Zyx")]), ((0, 0, -60), [p(2780, 0, x, -200, -70, "zxy") for x in (-40, 0)]),
    ((0, 0, 60), [p(2780, 0, x, -200, -10, "zxy") for x in (-40, 0)]), show=[])
add(ABOVE,
    "Look from behind. Hold the motor between the posts, its red output to the left. Press on white 15L beams from the rear and the front. Holes 2 and 14 go onto the grey axles, holes 6 and 8 onto the black pins."
    "|Se bakfra. Hold motoren mellom stolpene med den røde utgangen mot venstre. Trykk på en hvit 15L-bjelke bakfra og en forfra. Hull 2 og 14 går på de grå akslene, hull 6 og 8 på de svarte pinnene."
    "|Смотрите сзади. Держите мотор между стойками красным выходом влево. Наденьте белую балку 15L сзади и ещё одну спереди. Отверстия 2 и 14 идут на серые оси, отверстия 6 и 8 — на чёрные штифты."
    "|Schau von hinten. Halte den Motor zwischen die Pfosten, der rote Ausgang zeigt nach links. Drücke einen weißen 15L-Balken von hinten und einen von vorn auf. Loch 2 und 14 kommen auf die grauen Achsen, Loch 6 und 8 auf die schwarzen Stifte.",
    ((0, 0, -100), [p(32278, 15, 0, -200, -80, along_x)]), ((0, 0, 100), [p(32278, 15, 0, -200, 0, along_x)]), carry=[(STAY, motor)], zoom=150)
add(BEHIND,
    "Hold a grey bush between the tall post and the motor's red output. Push a black 10L axle from the left through the second hole from the top of the post. Push it on through the bush and fully into the motor."
    "|Hold en grå bøssing mellom den høye stolpen og den røde utgangen på motoren. Skyv en svart 10L-aksel fra venstre gjennom det andre hullet ovenfra i stolpen. Skyv den videre gjennom bøssingen og helt inn i motoren."
    "|Держите серую втулку между высокой стойкой и красным выходом мотора. Вставьте чёрную ось 10L слева через второе сверху отверстие стойки. Проведите её через втулку и до упора в мотор."
    "|Halte eine graue Buchse zwischen den hohen Pfosten und den roten Ausgang des Motors. Schiebe eine schwarze 10L-Achse von links durch das zweite Loch von oben im Pfosten. Schiebe sie weiter durch die Buchse und bis zum Anschlag in den Motor.",
    ((-180, 0, 0), [p(3737, 0, -150, tilt, -40)]), (STAY, [p(3713, 71, -80, tilt, -40, "Zyx")]), zoom=130)
add(BEHIND,
    "Slide five grey bushes onto the axle. Slide a yellow half bush on after them. Push everything tight against the post."
    "|Skyv fem grå bøssinger på akselen. Skyv en gul halvbøssing på utenfor. Skyv alt helt inn mot stolpen."
    "|Наденьте на ось пять серых втулок. Затем наденьте жёлтую полувтулку. Сдвиньте всё вплотную к стойке."
    "|Schiebe fünf graue Buchsen auf die Achse. Schiebe danach eine gelbe Halbbuchse auf. Schiebe alles dicht an den Pfosten.",
    ((-160, 0, 0), [p(3713, 71, x, tilt, -40, "Zyx") for x in (-120, -140, -160, -180, -200)]), ((-200, 0, 0), [p("32123a", 14, -215, tilt, -40, "Zyx")]), zoom=130)
eyes = add(BEHIND,
    "Slide the ultrasonic sensor onto the axle with the cross hole in its rib, eyes to the front. Slide a yellow half bush on after it."
    "|Skyv ultralydsensoren på akselen med krysshullet i ribben og øynene fremover. Skyv en gul halvbøssing på utenfor."
    "|Наденьте ультразвуковой датчик на ось крестовым отверстием в его ребре, глазами вперёд. Снаружи наденьте жёлтую полувтулку."
    "|Schiebe den Ultraschallsensor mit dem Kreuzloch in seinem Steg auf die Achse, die Augen nach vorn. Schiebe danach eine gelbe Halbbuchse auf.",
    ((-100, 0, 0), [p(95652, 15, -230, tilt, -40, "XyZ")]), ((-150, 0, 0), [p("32123a", 14, -245, tilt, -40, "Zyx")]), zoom=150)
add((.35, -.75, 1),
    "Plug the 25 cm cable into the end of the medium motor. Lead it down in front of the EV3 and plug it into port A."
    "|Sett kabelen på 25 cm i enden av den mellomstore motoren. Før den ned foran EV3-klossen og sett den i port A."
    "|Вставьте кабель 25 см в торец среднего мотора. Проведите его вниз перед блоком EV3 и вставьте в порт A."
    "|Stecke das 25-cm-Kabel in das Ende des mittleren Motors. Führe es vor dem EV3 nach unten und stecke es in Anschluss A.",
    carry=[(STAY, [motor[0], *brick])], arrows=[PORT_A], zoom=20)
add((0, -.5, 1),
    "Plug the two 35 cm cables into the large motors at the rear. Lead them forwards over the EV3 and under the white beams, away from the wheels. The left motor goes to port B, the right motor to port C."
    "|Sett de to kablene på 35 cm i de store motorene bak. Før dem fremover over EV3-klossen og under de hvite bjelkene, unna hjulene. Venstre motor går til port B, høyre motor til port C."
    "|Вставьте два кабеля 35 см сзади в большие моторы. Проведите их вперёд над блоком EV3 и под белыми балками, подальше от колёс. Левый мотор подключите к порту B, правый — к порту C."
    "|Stecke die zwei 35-cm-Kabel hinten in die großen Motoren. Führe sie nach vorn über den EV3 und unter den weißen Balken entlang, weg von den Rädern. Der linke Motor kommt an Anschluss B, der rechte an Anschluss C.",
    carry=[(STAY, [drives[0], drives[1], *brick])], arrows=[PORT_B, PORT_C], zoom=20, second=dict(eye=(.1, -.6, -1)))
add((-.2, -.35, -1),
    "Look from behind. Plug the 50 cm cable into the back of the ultrasonic sensor. Plug the other end into port 4. Leave a loose loop behind the sensor."
    "|Se bakfra. Sett kabelen på 50 cm bak i ultralydsensoren. Sett den andre enden i port 4. La det være en løs sløyfe bak sensoren."
    "|Смотрите сзади. Вставьте кабель 50 см сзади в ультразвуковой датчик. Другой конец вставьте в порт 4. За датчиком оставьте свободную петлю."
    "|Schau von hinten. Stecke das 50-cm-Kabel hinten in den Ultraschallsensor. Stecke das andere Ende in Anschluss 4. Lass hinter dem Sensor eine lose Schlaufe.",
    carry=[(STAY, [eyes[0], *brick])], arrows=[PORT_4], zoom=20)
add((-1, -.3, .45),
    "Tilt the ultrasonic sensor by hand until the eyes point up. Tilt it back until they point forward. The cable must not touch anything or pull."
    "|Vipp ultralydsensoren for hånd til øynene peker opp. Vipp den tilbake til de peker fremover. Kabelen må ikke komme borti noe eller stramme."
    "|Наклоните ультразвуковой датчик рукой, чтобы глаза смотрели вверх. Верните его, чтобы они смотрели вперёд. Кабель не должен ничего задевать или натягиваться."
    "|Kippe den Ultraschallsensor von Hand, bis die Augen nach oben zeigen. Kippe ihn zurück, bis sie nach vorn zeigen. Das Kabel darf nichts berühren und nicht ziehen.",
    carry=[(STAY, eyes)], arrows=[TILT], zoom=120)

build(__file__, "Volume Meter", steps, "25 cm × 1, 35 cm × 2, 50 cm × 1",
      [("This robot finds out how big a room is. Its ultrasonic sensor looks forward to measure length and width and tilts up to measure the height. Volume = length × width × height.",
        "Denne roboten finner ut hvor stort et rom er. Ultralydsensoren ser fremover for å måle lengde og bredde og vipper opp for å måle høyden. Volum = lengde × bredde × høyde.",
        "Этот робот узнаёт, какого размера комната. Ультразвуковой датчик смотрит вперёд, чтобы измерить длину и ширину, и наклоняется вверх, чтобы измерить высоту. Объём = длина × ширина × высота.",
        "Dieser Roboter findet heraus, wie groß ein Raum ist. Der Ultraschallsensor schaut nach vorn und misst Länge und Breite, dann kippt er nach oben und misst die Höhe. Volumen = Länge × Breite × Höhe."),
       ("You need only set 45544. Cables: 1 × 25 cm, medium motor to port A. 2 × 35 cm, left large motor to port B and right large motor to port C. 1 × 50 cm, ultrasonic sensor to port 4.",
        "Du trenger bare settet 45544. Kabler: 1 × 25 cm, mellomstor motor til port A. 2 × 35 cm, venstre store motor til port B og høyre store motor til port C. 1 × 50 cm, ultralydsensor til port 4.",
        "Нужен только набор 45544. Кабели: 1 × 25 см, средний мотор в порт A. 2 × 35 см, левый большой мотор в порт B и правый большой мотор в порт C. 1 × 50 см, ультразвуковой датчик в порт 4.",
        "Du brauchst nur das Set 45544. Kabel: 1 × 25 cm, mittlerer Motor an Anschluss A. 2 × 35 cm, linker großer Motor an Anschluss B und rechter großer Motor an Anschluss C. 1 × 50 cm, Ultraschallsensor an Anschluss 4."),
       ("Point the eyes forward by hand before you start the program. A positive speed on B and C drives forward. Turn motor A by 90° with speed 10, and the eyes look up. Turn it back by 90° with speed −10. If they look down instead, swap the signs.",
        "Pek øynene fremover for hånd før du starter programmet. Positiv fart på B og C kjører fremover. Drei motor A 90° med fart 10, så ser øynene opp. Drei den 90° tilbake med fart −10. Ser de ned i stedet, bytter du fortegn.",
        "Перед запуском программы направьте глаза рукой вперёд. Положительная скорость моторов B и C — движение вперёд. Поверните мотор A на 90° со скоростью 10, и глаза смотрят вверх. Поверните его обратно на 90° со скоростью −10. Если они смотрят вниз, поменяйте знаки.",
        "Richte die Augen von Hand nach vorn, bevor du das Programm startest. Eine positive Geschwindigkeit an B und C fährt vorwärts. Drehe Motor A um 90° mit Geschwindigkeit 10, dann schauen die Augen nach oben. Drehe ihn mit Geschwindigkeit −10 um 90° zurück. Schauen sie stattdessen nach unten, tausche die Vorzeichen."),
       ("Length: measure the distance, turn the robot 180° on the spot and measure again. Add both numbers and 4 cm. Do the same for the width. Height: measure upwards and add 16 cm. Check with a ruler first how exact your sensor is.",
        "Lengde: Mål avstanden, snu roboten 180° på stedet og mål igjen. Legg sammen begge tallene og 4 cm. Gjør det samme for bredden. Høyde: Mål oppover og legg til 16 cm. Sjekk først med linjal hvor nøyaktig sensoren din er.",
        "Длина: измерьте расстояние, поверните робота на месте на 180° и измерьте снова. Сложите оба числа и прибавьте 4 см. Так же измерьте ширину. Высота: измерьте вверх и прибавьте 16 см. Сначала проверьте линейкой, насколько точен ваш датчик.",
        "Länge: Miss den Abstand, drehe den Roboter auf der Stelle um 180° und miss noch einmal. Addiere beide Zahlen und 4 cm. Miss die Breite genauso. Höhe: Miss nach oben und addiere 16 cm. Prüfe zuerst mit einem Lineal, wie genau dein Sensor misst."),
       ("The sensor sees up to 2.5 m. That is enough for rooms up to 5 m long and 5 m wide, measured from the middle, and 2.6 m high.",
        "Sensoren ser opptil 2,5 m. Det er nok for rom som er opptil 5 m lange og 5 m brede, målt fra midten, og 2,6 m høye.",
        "Датчик видит на расстояние до 2,5 м. Этого хватает для комнат до 5 м в длину и 5 м в ширину, если измерять из середины, и до 2,6 м в высоту.",
        "Der Sensor sieht bis zu 2,5 m weit. Das reicht für Räume bis 5 m Länge und 5 m Breite, von der Mitte aus gemessen, und bis 2,6 m Höhe."),
       ("The rechargeable battery and the cover for six AA cells both fit. You can charge the battery in the robot. To change a battery, turn the robot over and pull off the two white beams under the EV3 together with the red ones.",
        "Både det oppladbare batteriet og lokket for seks AA-batterier passer. Du kan lade batteriet i roboten. Når du skal bytte batteri, snur du roboten og drar av de to hvite bjelkene under EV3-klossen sammen med de røde.",
        "Подходят и аккумулятор, и крышка для шести батареек AA. Аккумулятор можно заряжать прямо в роботе. Чтобы сменить батарею, переверните робота и снимите две белые балки под блоком EV3 вместе с красными.",
        "Der Akku und der Deckel für sechs AA-Batterien passen beide. Du kannst den Akku im Roboter laden. Um die Batterien zu wechseln, drehe den Roboter um und ziehe die zwei weißen Balken unter dem EV3 zusammen mit den roten ab.")],
      sets="45544", cover=(-.87, -.5, 1), front=(.15, -.15, 1), back=(.18, -.2, -1), underside=(.54, 1, .32))
