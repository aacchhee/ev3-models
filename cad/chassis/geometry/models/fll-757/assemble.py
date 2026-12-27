"""Curve Gauge, a hand-held measuring wheel of our own. 20 LDU per hole, +Z to the wheel and +Y down."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ownguide import build, parts, step

# number part colour x y z rotation, in the order of the steps
PARTS = parts("""
1 41239 71 -40 0 -260 Yxz
2 6536 71 -60 0 -320 xZy
3 6536 71 -60 0 -360 xZy
4 4519 71 -50 0 -320 xyz
5 4519 71 -50 0 -360 xyz
6 41239 71 40 0 -260 Yxz
7 6536 71 60 0 -320 xZy
8 6536 71 60 0 -360 xZy
9 4519 71 50 0 -320 xyz
10 4519 71 50 0 -360 xyz
11 32123b 14 -25 0 -320 Zyx
12 32123b 14 -75 0 -320 Zyx
13 32123b 14 -25 0 -360 Zyx
14 32123b 14 -75 0 -360 Zyx
15 32123b 14 25 0 -320 Zyx
16 32123b 14 75 0 -320 Zyx
17 32123b 14 25 0 -360 Zyx
18 32123b 14 75 0 -360 Zyx
19 32278 15 -60 20 -480 xyz
20 2780 0 -60 10 -340 yXz
21 2780 0 -60 10 -580 yXz
22 32523 4 -60 0 -600 xyz
23 32278 15 60 20 -480 xyz
24 2780 0 60 10 -340 yXz
25 2780 0 60 10 -580 yXz
26 32523 4 60 0 -600 xyz
27 6558 1 -60 0 -380 yXz
28 6558 1 60 0 -380 yXz
29 6558 1 -60 0 -620 yXz
30 6558 1 60 0 -620 yXz
31 95658 15 0 0 0 xyz
32 4519 71 -40 0 -160 xyz
33 6558 1 -40 0 -180 XyZ
34 43093 1 30 0 -160 XyZ
35 2780 0 30 0 -180 xyz
36 32526 15 -60 -80 -160 ZXy
37 2780 0 -70 -60 -160 xyz
38 32062 4 -70 -40 -160 xyz
39 95648 15 -80 -40 -160 xZy
40 6558 1 0 -60 -80 xyz
41 6558 1 0 -60 -40 xyz
42 32523 71 20 -60 -60 Yxz
43 32525 71 -20 -60 20 Yxz
44 87083 72 -48 -60 80 xyz
45 87083 72 -48 -60 120 xyz
46 3713 71 -40 -60 80 Zyx
47 3713 71 -60 -60 80 Zyx
48 3713 71 -40 -60 120 Zyx
49 3713 71 -60 -60 120 Zyx
50 32184 0 -80 -60 100 xzY
51 44294 71 -80 -20 100 yXz
52 3713 71 -80 -80 100 xzY
53 3713 71 -80 -40 100 xzY
54 44294 71 -40 0 0 xyz
55 3713 71 -40 0 0 zyX
56 32123b 14 -55 0 0 zyX
57 41897 0 -80 0 0 zyX
58 56908 71 -80 0 0 zyX
59 32123b 14 -105 0 0 zyX
60 95646 15 0 -100 -500 xyz
61 2780 0 -90 -100 -540 xyz
62 2780 0 -90 -100 -420 xyz
63 2780 0 90 -100 -540 xyz
64 2780 0 90 -100 -420 xyz
65 64179 71 -100 -140 -480 yXz
66 64179 71 100 -140 -480 yXz
67 2780 0 -100 -190 -480 yXz
68 2780 0 -100 -190 -440 yXz
69 2780 0 100 -190 -480 yXz
70 2780 0 100 -190 -440 yXz
71 32525 71 0 -200 -480 Zyx
72 32525 71 0 -200 -440 Zyx
""")

steps = [
    step(PARTS, 1, 5, (-0.5, -0.55, -0.87),  # 1
         "For the left side, hold two grey blocks against the left of a grey 13L beam, cross holes at holes 10 and 12. Their round ends point to the rear, the round holes up. Push a grey 3L axle through each block and the beam.",
         "Til venstre side holder du to grå klosser mot venstre side av en grå 13L-bjelke, med krysshullene ved hull 10 og 12. De runde endene peker bakover, de runde hullene opp. Skyv en grå 3L-aksel gjennom hver kloss og bjelken.",
         "Для левой стороны приложите слева к серой балке 13L два серых блока, крестовыми отверстиями к отверстиям 10 и 12. Круглые концы смотрят назад, круглые отверстия вверх. Вставьте через каждый блок и балку серую ось 3L.",
         "Halte für die linke Seite zwei graue Blöcke links an einen grauen 13L-Balken, die Kreuzlöcher an Loch 10 und 12. Die runden Enden zeigen nach hinten, die runden Löcher nach oben. Schiebe eine graue 3L-Achse durch jeden Block und den Balken.",
         move=[([4], (-61.4, 0, 0)), ([2], (-120.7, 0, 0)), ([5], (-61.4, 0, 0)), ([3], (-120.7, 0, 0))]),
    step(PARTS, 6, 10, (0.71, -0.55, -0.71),  # 2
         "Build the right side as a mirror image. Here the blocks sit on the right of the beam. Their round ends point to the rear again.",
         "Bygg høyre side speilvendt. Her sitter klossene på høyre side av bjelken. De runde endene peker bakover her også.",
         "Соберите правую сторону зеркально. Здесь блоки находятся справа от балки. Круглые концы снова смотрят назад.",
         "Baue die rechte Seite spiegelbildlich. Hier sitzen die Blöcke rechts am Balken. Die runden Enden zeigen wieder nach hinten.",
         move=[([6], (0, 0, 0)), ([9, 10], (80, 0, 0)), ([7, 8], (150, 0, 0))],
         apart=[(range(6, 11), (150, 0, 0))],
         zoom=6),
    step(PARTS, 11, 18, (0.71, -0.55, -0.71),  # 3
         "Press a yellow half bush onto both ends of all four axles, tight against the beam and the block.",
         "Trykk en gul halvbøssing på begge ender av alle fire akslene, tett inntil bjelken og klossen.",
         "Наденьте на оба конца всех четырёх осей по жёлтой полувтулке вплотную к балке и блоку.",
         "Stecke auf beide Enden aller vier Achsen eine gelbe halbe Buchse, dicht an Balken und Block.",
         move=[([11, 13], (60, 0, 0)), ([12, 14], (-70, 0, 0)), ([15, 17], (-60, 0, 0)), ([16, 18], (70, 0, 0))],
         apart=[([*range(6, 11), *range(15, 19)], (150, 0, 0))],
         arrows=[[[-130, 0, -320], [-84, 0, -320]], [[280, 0, -320], [234, 0, -320]], [[-130, 0, -360], [-84, 0, -360]], [[280, 0, -360], [234, 0, -360]]],
         zoom=60),
    step(PARTS, 19, 26, (-1, -0.6, 0.5),  # 4
         "Build two runners. Push black pins from above into holes 1 and 13 of a white 15L beam. Press a red 3L beam onto pin 13 with its front hole.",
         "Bygg to meier. Trykk svarte pinner ovenfra inn i hull 1 og 13 på en hvit 15L-bjelke. Trykk en rød 3L-bjelke på pinne 13 med det fremste hullet.",
         "Соберите два полоза. Вставьте сверху чёрные штифты в отверстия 1 и 13 белой балки 15L. Наденьте на штифт 13 красную балку 3L передним отверстием.",
         "Baue zwei Kufen. Stecke von oben schwarze Stifte in Loch 1 und 13 eines weißen 15L-Balkens. Drücke einen roten 3L-Balken mit dem vorderen Loch auf Stift 13.",
         show=range(19, 27),
         move=[([19, 23], (0, 0, 0)), ([20, 21, 24, 25], (0, -60, 0)), ([22, 26], (0, -125, 0))],
         apart=[(range(23, 27), (150, 0, 0))]),
    step(PARTS, 27, 30, (0.26, -0.55, -0.97),  # 5
         "Press a runner from below into the front block of each side. Push long blue pins from above, long end first, through the rear block into hole 3 and through the red beam into hole 15. The short ends stick up.",
         "Trykk en mei nedenfra inn i den fremre klossen på hver side. Trykk lange blå pinner ovenfra, lang ende først, gjennom den bakre klossen i hull 3 og gjennom den røde bjelken i hull 15. De korte endene stikker opp.",
         "Вставьте полоз снизу в передний блок каждой стороны. Вставьте сверху длинные синие штифты длинным концом через задний блок в отверстие 3 и через красную балку в отверстие 15. Короткие концы торчат вверх.",
         "Drücke von unten eine Kufe in den vorderen Block jeder Seite. Schiebe von oben lange blaue Stifte, langes Ende voran, durch den hinteren Block in Loch 3 und durch den roten Balken in Loch 15. Die kurzen Enden stehen nach oben.",
         move=[(range(19, 27), (0, 110, 0)), ([27, 28], (0, -90, 0)), ([29, 30], (0, 10, 0))],
         apart=[([*range(6, 11), *range(15, 19), *range(23, 27), 28, 30], (150, 0, 0))],
         arrows=[[[-60, 92, -340], [-60, 28, -340]], [[210, 92, -340], [210, 28, -340]], [[-60, 44, -620], [-60, 97, -620]], [[210, 44, -620], [210, 97, -620]]],
         drop=[1, 2, 7, 8]),
    step(PARTS, 31, 33, (-1, -0.45, -0.7),  # 6
         "Lay the large motor down, red hub to the front. Find the three holes on the left of its rear fork. Push a grey 3L axle one hole length into the middle one, and a long blue pin, short end first, into the rear one.",
         "Legg den store motoren med det røde navet foran. Finn de tre hullene på venstre side av gaffelen bak. Skyv en grå 3L-aksel én hullengde inn i det midterste, og en lang blå pinne med kort ende først inn i det bakerste.",
         "Положите большой мотор красной ступицей вперёд. Найдите слева на его задней вилке три отверстия. Вставьте в среднее серую ось 3L на один модуль, а в заднее длинный синий штифт коротким концом.",
         "Lege den großen Motor mit der roten Nabe nach vorn. Suche links an seiner hinteren Gabel die drei Löcher. Schiebe eine graue 3L-Achse eine Lochlänge tief in das mittlere und einen langen blauen Stift mit dem kurzen Ende voran in das hintere.",
         show=range(31, 34),
         move=[([32], (-51.4, 0, 0)), ([33], (-52, 0, 0))]),
    step(PARTS, 34, 35, (1, -0.45, 0.3),  # 7
         "On the right, push a blue axle pin into the middle hole, cross end first. Push a black pin into the rear hole.",
         "På høyre side trykker du en blå akselpinne inn i det midterste hullet, kryssenden først. Trykk en svart pinne inn i det bakerste hullet.",
         "Справа вставьте в среднее отверстие синий штифт-ось крестовым концом. Вставьте в заднее отверстие чёрный штифт.",
         "Stecke rechts einen blauen Achsstift mit dem Kreuzende voran in das mittlere Loch. Stecke einen schwarzen Stift in das hintere Loch.",
         show=range(31, 34),
         move=[([34], (49.4, 0, 0)), ([35], (50, 0, 0))]),
    step(PARTS, 36, 35, (-0.6, -0.55, 0.9),  # 8
         "Press the left side from the left onto the fork. Hole 2 of the grey beam goes onto the grey axle, hole 3 onto the blue pin. The white beam points to the rear.",
         "Trykk venstre side fra venstre på gaffelen. Hull 2 i den grå bjelken går på den grå akselen, hull 3 på den blå pinnen. Den hvite bjelken peker bakover.",
         "Наденьте левую сторону слева на вилку. Отверстие 2 серой балки садится на серую ось, отверстие 3 на синий штифт. Белая балка смотрит назад.",
         "Drücke die linke Seite von links auf die Gabel. Loch 2 des grauen Balkens kommt auf die graue Achse, Loch 3 auf den blauen Stift. Der weiße Balken zeigt nach hinten.",
         show=[*range(1, 6), *range(11, 15), *range(19, 23), 27, 29, *range(31, 36)],
         move=[([*range(1, 6), *range(11, 15), *range(19, 23), 27, 29], (-90, 0, 0))]),
    step(PARTS, 36, 35, (0.7, -0.5, 0.8),  # 9
         "Press the right side from the right onto the fork in the same way. Hole 2 goes onto the blue pin, hole 3 onto the black pin.",
         "Trykk høyre side fra høyre på gaffelen på samme måte. Hull 2 går på den blå pinnen, hull 3 på den svarte pinnen.",
         "Так же наденьте правую сторону справа на вилку. Отверстие 2 садится на синий штифт, отверстие 3 на чёрный штифт.",
         "Drücke die rechte Seite genauso von rechts auf die Gabel. Loch 2 kommt auf den blauen Stift, Loch 3 auf den schwarzen Stift.",
         move=[([*range(6, 11), *range(15, 19), *range(23, 27), 28, 30], (90, 0, 0))]),
    step(PARTS, 36, 38, (-0.6, -0.45, 1),  # 10
         "Press a white L beam from the left onto the axle and the blue pin: corner on the axle, long arm up. Push a black pin into the second hole from the top. Push a red 2L axle into the third.",
         "Trykk en hvit L-bjelke fra venstre på den grå akselen og den blå pinnen: hjørnet på akselen, den lange armen opp. Trykk en svart pinne inn i det andre hullet ovenfra. Trykk en rød 2L-aksel inn i det tredje.",
         "Наденьте слева белую L-балку на серую ось и синий штифт: угол на оси, длинное плечо вверх. Вставьте чёрный штифт во второе отверстие сверху. Вставьте красную ось 2L в третье.",
         "Drücke einen weißen Winkel von links auf die graue Achse und den blauen Stift: die Ecke auf der Achse, den langen Arm nach oben. Stecke einen schwarzen Stift in das zweite Loch von oben. Stecke eine rote 2L-Achse in das dritte.",
         move=[([36], (-75, 0, 0)), ([37, 38], (-135, 0, 0))],
         zoom=110),
    step(PARTS, 39, 39, (-0.6, -0.25, 1),  # 11
         "Press the touch sensor onto the black pin and the red axle, red button up. Plug the 35 cm cable into it from below.",
         "Trykk trykksensoren på den svarte pinnen og den røde akselen med den røde knappen opp. Plugg 35 cm-kabelen i den nedenfra.",
         "Наденьте датчик касания на чёрный штифт и красную ось красной кнопкой вверх. Вставьте в него снизу кабель 35 см.",
         "Drücke den Berührungssensor auf den schwarzen Stift und die rote Achse, die rote Taste nach oben. Stecke von unten das 35-cm-Kabel ein.",
         move=[([39], (-95, 0, 0))],
         arrows=[[[-175, 95, -131], [-175, -6, -131]]],
         zoom=60),
    step(PARTS, 40, 42, (-0.5, -0.75, 1),  # 12
         "Find the row of three holes on top of the motor, behind the red hub. From the left, push a long blue pin, long end first, through the front hole and another through the rear hole. Press a grey 3L beam onto the right ends.",
         "Finn raden med tre hull oppå motoren, bak det røde navet. Trykk fra venstre en lang blå pinne, lang ende først, gjennom det fremre hullet og en til gjennom det bakre. Trykk en grå 3L-bjelke på endene til høyre.",
         "Найдите ряд из трёх отверстий сверху на моторе, позади красной ступицы. Вставьте слева длинный синий штифт длинным концом через переднее отверстие и второй через заднее. Наденьте на правые концы серую балку 3L.",
         "Suche oben auf dem Motor hinter der roten Nabe die Reihe mit drei Löchern. Schiebe von links einen langen blauen Stift mit dem langen Ende voran durch das vordere Loch und einen durch das hintere. Drücke auf die rechten Enden einen grauen 3L-Balken.",
         move=[([40], (-72, 0, 0)), ([41], (-72, 0, 0)), ([42], (48, 0, 0))]),
    step(PARTS, 43, 50, (-0.45, -0.55, 1),  # 13
         "Build the pointer arm on the table. Push two dark grey 4L axles with stop through holes 1 and 3 of a grey 11L beam. Slide two grey bushes onto each axle and press a black cross block onto both ends.",
         "Bygg pekerarmen på bordet. Skyv to mørkegrå 4L-aksler med stopp gjennom hull 1 og 3 på en grå 11L-bjelke. Skyv to grå bøssinger på hver aksel og trykk en svart krysskloss på begge endene.",
         "Соберите на столе держатель указателя. Вставьте две тёмно-серые оси 4L с упором через отверстия 1 и 3 серой балки 11L. Наденьте на каждую ось по две серые втулки, а на оба конца чёрный крестовой блок.",
         "Baue auf dem Tisch den Zeigerarm. Schiebe zwei dunkelgraue 4L-Achsen mit Anschlag durch Loch 1 und 3 eines grauen 11L-Balkens. Schiebe auf jede Achse zwei graue Buchsen und drücke einen schwarzen Kreuzblock auf beide Enden.",
         show=range(43, 51),
         move=[([44], (111.4, 0, 0)), ([45], (111.4, 0, 0)), ([46, 47], (-48, 0, 0)), ([48, 49], (-48, 0, 0)), ([50], (-79.8, 0, 0))]),
    step(PARTS, 51, 53, (-0.75, -0.5, 1),  # 14
         "For the pointer, push a grey bush onto a 7L axle until it is flush with one end. Push the axle from above through the round middle hole of the black block. Slide a second grey bush on from below, tight against the block.",
         "Til pekeren trykker du en grå bøssing på en 7L-aksel til den er i flukt med den ene enden. Skyv akselen ovenfra gjennom det runde midthullet i den svarte klossen. Skyv på en grå bøssing til nedenfra, tett inntil klossen.",
         "Для указателя наденьте серую втулку на ось 7L вровень с её концом. Вставьте ось сверху через круглое среднее отверстие чёрного блока. Наденьте снизу вторую серую втулку вплотную к блоку.",
         "Stecke für den Zeiger eine graue Buchse bündig auf ein Ende einer 7L-Achse. Schiebe die Achse von oben durch das runde mittlere Loch des schwarzen Blocks. Schiebe von unten eine zweite graue Buchse dicht an den Block.",
         show=range(43, 51),
         move=[([51, 52], (0, -159.4, 0)), ([53], (0, 48, 0))]),
    step(PARTS, 54, 53, (-0.75, -0.5, 1),  # 15
         "Press the pointer arm from the left onto the two blue pins on the motor. Holes 9 and 11 of the grey beam go onto the pins. The pointer hangs down in front.",
         "Trykk pekerarmen fra venstre på de to blå pinnene på motoren. Hull 9 og 11 i den grå bjelken går på pinnene. Pekeren henger ned foran.",
         "Наденьте держатель указателя слева на два синих штифта мотора. Отверстия 9 и 11 серой балки садятся на штифты. Указатель свисает спереди.",
         "Drücke den Zeigerarm von links auf die beiden blauen Stifte am Motor. Loch 9 und 11 des grauen Balkens kommen auf die Stifte. Der Zeiger hängt vorn nach unten.",
         move=[(range(43, 54), (-110, 0, 0))]),
    step(PARTS, 54, 56, (-0.7, -0.5, 1),  # 16
         "Push a 7L axle from the left through the red hub until it is flush on the right side. Slide a grey bush on, up to the hub. Slide a yellow half bush on behind it.",
         "Skyv en 7L-aksel fra venstre gjennom det røde navet til den er i flukt på høyre side. Skyv på en grå bøssing, helt inntil navet. Skyv på en gul halvbøssing utenfor den.",
         "Вставьте слева ось 7L через красную ступицу вровень с её правой стороной. Наденьте серую втулку вплотную к ступице. За ней наденьте жёлтую полувтулку.",
         "Schiebe von links eine 7L-Achse durch die rote Nabe, bis sie rechts bündig ist. Schiebe eine graue Buchse bis an die Nabe. Schiebe dahinter eine gelbe halbe Buchse auf.",
         move=[([54], (-120, 0, 0)), ([55], (-222, 0, 0)), ([56], (-280, 0, 0))],
         zoom=100),
    step(PARTS, 57, 59, (-0.4, -0.45, 1),  # 17
         "Pull the tyre onto the rim. Slide the wheel onto the axle, deep side out, then a yellow half bush until it is flush with the axle end. Turn the wheel by hand: the red hub must turn with it.",
         "Trekk dekket på felgen. Skyv hjulet på akselen med den dype siden ut, og så en gul halvbøssing til den er i flukt med akselenden. Drei hjulet for hånd: det røde navet skal følge med.",
         "Наденьте шину на диск. Наденьте на ось колесо глубокой стороной наружу, затем жёлтую полувтулку вровень с концом оси. Поверните колесо рукой: красная ступица должна вращаться вместе с ним.",
         "Ziehe den Reifen auf die Felge. Schiebe das Rad mit der tiefen Seite nach außen auf die Achse, dann eine gelbe halbe Buchse bündig auf das Achsende. Drehe das Rad von Hand: Die rote Nabe muss sich mitdrehen.",
         move=[([57], (-140, 0, 0)), ([58], (-230, 0, 0)), ([59], (-290, 0, 0))],
         arrows=[[[-378, 0, 0], [-345, 0, 0]]],
         drop=[1],
         zoom=60),
    step(PARTS, 60, 60, (-0.5, -0.35, 0.87),  # 18
         "Fit the battery. Turn ports A–D of the EV3 to the front, towards the wheel. Press the EV3 from above onto the four blue pins until it sits flat.",
         "Sett i batteriet. Vend portene A–D på EV3-klossen fremover, mot hjulet. Trykk EV3-klossen ovenfra på de fire blå pinnene til den ligger flatt.",
         "Вставьте батарею. Поверните порты A–D блока EV3 вперёд, к колесу. Наденьте блок EV3 сверху на четыре синих штифта до упора.",
         "Setze die Batterie ein. Drehe die Anschlüsse A–D des EV3-Steins nach vorn, zum Rad. Drücke den EV3-Stein von oben auf die vier blauen Stifte, bis er flach sitzt.",
         move=[([60], (0, -66, 0))],
         drop=[4]),
    step(PARTS, 61, 60, (0.15, -0.9, 1),  # 19
         "Plug the 25 cm cable into the rear of the motor and into port A. Lay the spare length on top of the motor.",
         "Koble kabelen på 25 cm til motoren bak og til port A. Legg den ekstra lengden oppå motoren.",
         "Подключите кабель 25 см к мотору сзади и к порту A. Лишнюю длину положите сверху на мотор.",
         "Stecke das 25-cm-Kabel hinten in den Motor und in Anschluss A. Lege die überschüssige Länge oben auf den Motor.",
         move=[([31, 60], (0, 0, 0))],
         arrows=[[[0, -42, -244], [5, -75, -278], [5, -114, -245], [-25, -118, -232], [-70, -95, -275], [-86, -96, -322], [-60, -80, -354]]]),
    step(PARTS, 61, 60, (-1, -1.15, -0.4),  # 20
         "Run the sensor cable to the rear along the left side of the EV3 and into port 1. Lay the spare length between motor and EV3 on top of the two grey beams. No cable may hang below the beams.",
         "Før sensorkabelen bakover langs venstre side av EV3-klossen og inn i port 1. Legg den ekstra lengden mellom motoren og EV3-klossen oppå de to grå bjelkene. Ingen kabel må henge under bjelkene.",
         "Проведите кабель датчика назад вдоль левой стороны блока EV3 к порту 1. Лишнюю длину положите между мотором и блоком EV3 на две серые балки. Ни один кабель не должен свисать ниже балок.",
         "Führe das Sensorkabel an der linken Seite des EV3-Steins nach hinten in Anschluss 1. Lege die überschüssige Länge zwischen Motor und EV3-Stein auf die zwei grauen Balken. Kein Kabel darf unter die Balken hängen.",
         move=[([1, 6, 39, 60], (0, 0, 0))],
         arrows=[[[-80, -8, -131], [-88, 8, -160], [-98, 5, -230], [-85, -20, -285], [-20, -22, -280], [22, -22, -300], [10, -22, -330], [-50, -22, -335], [-104, -25, -360], [-108, -40, -480], [-106, -60, -620], [-85, -65, -680], [-57, -65, -648]]]),
    step(PARTS, 61, 66, (-0.5, -0.35, -0.87),  # 21
         "Each long side of the EV3 has two groups of holes. Push a black pin into the top front hole of each group. Press a 5×7 frame upright onto each side with its two lower corner holes, long edge down.",
         "Hver langside av EV3-klossen har to grupper med hull. Trykk en svart pinne inn i det øverste fremre hullet i hver gruppe. Trykk en 5×7-ramme på hver side med de to nederste hjørnehullene, stående med langsiden ned.",
         "На каждой длинной стороне EV3 есть две группы отверстий. Вставьте чёрный штифт в верхнее переднее отверстие каждой группы. Наденьте с каждой стороны вертикально рамку 5×7 двумя нижними угловыми отверстиями, длинной стороной вниз.",
         "Jede lange Seite des EV3-Steins hat zwei Lochgruppen. Stecke einen schwarzen Stift in das oberste vordere Loch jeder Gruppe. Drücke auf jede Seite einen 5×7-Rahmen aufrecht mit den beiden unteren Eckenlöchern, die lange Kante unten.",
         move=[([61], (-50, 0, 0)), ([62], (-50, 0, 0)), ([63], (50, 0, 0)), ([64], (50, 0, 0)), ([65], (-110, 0, 0)), ([66], (110, 0, 0))]),
    step(PARTS, 67, 72, (-0.26, -0.35, -0.97),  # 22
         "The top edge of each frame has three holes that point up. Push black pins into the front and the middle one. Press two grey 11L beams across onto the pins as a grip.",
         "Den øverste kanten på hver ramme har tre hull som peker opp. Trykk svarte pinner inn i det fremste og det midterste. Trykk to grå 11L-bjelker på tvers med endehullene på pinnene som håndtak.",
         "На верхнем крае каждой рамки три отверстия смотрят вверх. Вставьте чёрные штифты в переднее и среднее. Наденьте поперёк на штифты две серые балки 11L крайними отверстиями, это ручка.",
         "Die obere Kante jedes Rahmens hat drei Löcher, die nach oben zeigen. Stecke schwarze Stifte in das vordere und das mittlere. Drücke zwei graue 11L-Balken quer mit den Endlöchern auf die Stifte, das ist der Griff.",
         move=[([67], (0, -50, 0)), ([68], (0, -50, 0)), ([69], (0, -50, 0)), ([70], (0, -50, 0)), ([71], (0, -116, 0)), ([72], (0, -116, 0))]),
    step(PARTS, 73, 72, (-0.26, -0.35, -0.97),  # 23
         "Lift the tool 2 cm above the table by the grip and hold it there. If a grey beam slides up, press the pins in again. If it still slides, carry the tool by the EV3.",
         "Løft verktøyet 2 cm over bordet i håndtaket og hold det der. Hvis en grå bjelke glir opp, trykker du pinnene inn igjen. Glir den fortsatt, bærer du verktøyet i EV3-klossen.",
         "Поднимите прибор за ручку на 2 см над столом и подержите. Если серая балка сползает вверх, снова вдавите штифты. Если она всё равно сползает, носите прибор за блок EV3.",
         "Hebe das Gerät am Griff 2 cm über den Tisch und halte es dort. Wenn ein grauer Balken nach oben rutscht, drücke die Stifte wieder ein. Rutscht er immer noch, trage das Gerät am EV3-Stein.",
         move=[(range(65, 73), (0, 0, 0))],
         arrows=[[[0, -215, -460], [0, -300, -460]]]),
    step(PARTS, 73, 72, (-0.6, -1.1, 0.5),  # 24
         "On the EV3, open Port View and choose port A. It shows the degrees that the wheel has turned: note the number before and after rolling. 1 degree is about 0.49 mm, 1 m is about 2046 degrees.",
         "Åpne Port View på EV3-klossen og velg port A. Der ser du hvor mange grader hjulet har dreid: noter tallet før og etter rullingen. 1 grad er omtrent 0,49 mm, 1 m er omtrent 2046 grader.",
         "Откройте на блоке EV3 Port View и выберите порт A. Там видно, на сколько градусов повернулось колесо: запишите число до и после прокатки. 1 градус равен примерно 0,49 мм, 1 м равен примерно 2046 градусам.",
         "Öffne auf dem EV3-Stein Port View und wähle Anschluss A. Dort steht, um wie viel Grad sich das Rad gedreht hat: Notiere die Zahl vor und nach dem Rollen. 1 Grad ist etwa 0,49 mm, 1 m sind etwa 2046 Grad.",
         move=[([31, 57, 58, 60], (0, 0, 0))],
         arrows=[[[-150, 70, -90], [-150, 70, 90]]]),
    step(PARTS, 73, 72, (-1, -0.5, 0.6),  # 25
         "Hold the tool by the grip with the middle of the tyre on the line: the pointer shows where the line goes. Roll along a 1 m ruler three times. If the readings differ, press the wheel down harder.",
         "Hold verktøyet i håndtaket med midten av dekket på linjen: pekeren viser hvor linjen går videre. Rull langs en 1 m linjal tre ganger. Hvis tallene er ulike, trykker du hjulet hardere ned.",
         "Держите прибор за ручку, середина шины на линии: указатель показывает, куда идёт линия. Трижды прокатите прибор вдоль линейки 1 м. Если показания разные, сильнее прижимайте колесо к бумаге.",
         "Halte das Gerät am Griff, die Mitte des Reifens auf der Linie: Der Zeiger zeigt, wohin die Linie geht. Rolle dreimal an einem 1-m-Lineal entlang. Wenn die Werte abweichen, drücke das Rad fester auf das Papier.",
         move=[([51, 57, 58, 71, 72], (0, 0, 0))],
         arrows=[[[-150, 68, -60], [-150, 68, 110]]]),
]

cables = "25 cm, 35 cm"
notes = [
    ("You need the sets 45544 and 45560, no extra parts.",
     "Du trenger settene 45544 og 45560, ingen ekstra deler.",
     "Нужны наборы 45544 и 45560, других деталей не требуется.",
     "Du brauchst die Sets 45544 und 45560, keine weiteren Teile."),
    ("Fit the battery in the EV3 first. The rechargeable pack and the plain cover both fit.",
     "Sett batteriet i EV3-klossen først. Både det oppladbare batteriet og det vanlige dekselet passer.",
     "Сначала вставьте батарею в блок EV3. Подходят и аккумулятор, и обычная крышка.",
     "Setze zuerst den Akku oder die Batterien in den EV3-Stein. Akku und normale Abdeckung passen beide."),
    ("The wheel is at the front, the EV3 at the rear. Left and right are as seen from the rear, so the wheel sits on the left. Count all holes from the front.",
     "Hjulet er foran, EV3-klossen bak. Venstre og høyre er sett bakfra, så hjulet sitter til venstre. Tell alle hull forfra.",
     "Колесо спереди, блок EV3 сзади. Лево и право указаны при взгляде сзади, поэтому колесо находится слева. Все отверстия считайте спереди.",
     "Das Rad ist vorn, der EV3-Stein hinten. Links und rechts gelten von hinten gesehen, das Rad sitzt also links. Zähle alle Löcher von vorn."),
    ("The motor does not drive, it only counts. Rolling forwards counts up, rolling back counts down. One turn of the wheel is about 176 mm.",
     "Motoren driver ikke, den bare teller. Rulling fremover teller opp, rulling bakover teller ned. Én omdreining av hjulet er omtrent 176 mm.",
     "Мотор не вращает колесо, он только считает. При движении вперёд счёт растёт, при движении назад убывает. Один оборот колеса равен примерно 176 мм.",
     "Der Motor treibt nicht an, er zählt nur. Vorwärts rollen zählt hoch, rückwärts rollen zählt herunter. Eine Umdrehung des Rades ist etwa 176 mm."),
    ("The touch sensor is for your own program, for example to start and stop a reading.",
     "Trykksensoren er til ditt eget program, for eksempel for å starte og stoppe en måling.",
     "Датчик касания нужен для вашей собственной программы, например чтобы начать и закончить измерение.",
     "Der Berührungssensor ist für dein eigenes Programm, zum Beispiel um eine Messung zu starten und zu beenden."),
    ("To change the battery later, unplug both cables and lift the EV3 off its four pins. The frames and the grip can stay on.",
     "Når du skal bytte batteri senere, trekker du ut begge kablene og løfter EV3-klossen av de fire pinnene. Rammene og håndtaket kan sitte på.",
     "Чтобы позже сменить батарею, отсоедините оба кабеля и снимите блок EV3 с четырёх штифтов. Рамки и ручку можно не снимать.",
     "Zum Batteriewechsel ziehst du beide Kabel ab und hebst den EV3-Stein von seinen vier Stiften. Rahmen und Griff können dranbleiben."),
]

if __name__ == "__main__":
    build(__file__, "Curve Gauge", steps, cables, notes, cover=[1, -0.4, 0.62], front=[0.12, -0.2, 1], back=[-0.12, -0.2, -1], underside=[0.24, 1, 0.16])
