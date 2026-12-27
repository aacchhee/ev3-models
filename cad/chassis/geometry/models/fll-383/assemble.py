"""Open Axle, a teaching chassis of our own. 20 LDU per hole, +Z to the nose and +Y down."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ownguide import build, parts, step

# number part colour x y z rotation, in the order of the steps
PARTS = parts("""
1 62821 72 0 0 0 Zyx
2 6589 19 0 -17 0 0.965925826 -0.258819045 0 0 0 1 -0.258819045 -0.965925826 0
3 6589 19 -17 0 0 Zyx
4 6589 19 17 0 0 zyX
5 64179 71 0 0 0 xyz
6 60485 71 -100 0 0 xyz
7 60485 71 100 0 0 xyz
8 32269 0 0 0 40 0.987688341 -0.156434465 0 0.156434465 0.987688341 0 0 0 1
9 3705 0 0 0 70 0 0.987688341 -0.156434465 0 0.156434465 0.987688341 1 0 0
10 3713 71 0 0 80 0.987688341 -0.156434465 0 0.156434465 0.987688341 0 0 0 1
11 99455 15 0 0 90 xyz
12 2780 0 -30 -20 100 xyz
13 2780 0 -30 20 100 xyz
14 2780 0 30 -20 100 xyz
15 2780 0 30 20 100 xyz
16 32523 4 -40 0 100 zxy
17 32523 4 40 0 100 zxy
18 2780 0 -50 0 -40 xyz
19 2780 0 -50 0 40 xyz
20 2780 0 -50 0 100 xyz
21 2780 0 50 0 -40 xyz
22 2780 0 50 0 40 xyz
23 2780 0 50 0 100 xyz
24 41239 71 -60 0 80 Yxz
25 41239 71 60 0 80 Yxz
26 2780 0 -50 0 80 xyz
27 2780 0 -50 0 180 xyz
28 2780 0 50 0 80 xyz
29 2780 0 50 0 180 xyz
30 32523 1 -40 -20 80 zxy
31 32523 1 40 -20 80 zxy
32 32526 15 -40 -40 100 yXz
33 32526 15 40 -40 100 yXz
34 6558 1 -60 -40 80 XyZ
35 6558 1 -60 -40 120 XyZ
36 6558 1 -60 -40 160 XyZ
37 6558 1 60 -40 80 xyz
38 6558 1 60 -40 120 xyz
39 6558 1 60 -40 160 xyz
40 32523 1 -60 -40 140 Yxz
41 32523 1 60 -40 140 Yxz
42 4519 71 -60 -40 180 xyz
43 4519 71 60 -40 180 xyz
44 6536 71 -60 -40 180 xzY
45 6536 71 60 -40 180 xzY
46 32278 15 -80 -40 100 Yxz
47 32278 15 80 -40 100 Yxz
48 2780 0 -70 -40 220 xyz
49 2780 0 -70 -40 240 xyz
50 2780 0 70 -40 220 xyz
51 2780 0 70 -40 240 xyz
52 40490 71 -60 -40 300 Yxz
53 40490 71 60 -40 300 Yxz
54 2780 0 -50 -40 280 xyz
55 2780 0 -50 -40 320 xyz
56 2780 0 50 -40 280 xyz
57 2780 0 50 -40 320 xyz
58 32526 71 -40 -40 280 Yxz
59 32526 71 40 -40 280 Yxz
60 32062 4 -70 -40 360 xyz
61 32062 4 70 -40 360 xyz
62 6536 71 -80 -40 360 xzY
63 6536 71 80 -40 360 xzY
64 2780 0 -80 -50 380 yXz
65 2780 0 80 -50 380 yXz
66 3713 71 -80 0 0 Zyx
67 3713 71 80 0 0 Zyx
68 6558 1 -80 0 -20 XyZ
69 6558 1 -80 0 20 XyZ
70 6558 1 80 0 -20 xyz
71 6558 1 80 0 20 xyz
72 32523 4 -100 0 0 Yxz
73 32523 4 100 0 0 Yxz
74 3713 71 -120 0 0 Zyx
75 3713 71 120 0 0 Zyx
76 40490 71 0 -60 380 Zyx
77 2780 0 -20 -70 380 yXz
78 2780 0 20 -70 380 yXz
79 99455 15 0 -70 380 xzY
80 32054 4 -40 -80 360 xyz
81 32054 4 40 -80 360 XyZ
82 6536 71 0 0 380 yzx
83 6536 71 0 -20 380 yzx
84 6558 1 0 -20 400 xyz
85 6558 1 0 0 400 xyz
86 32526 15 -20 0 320 Yxz
87 32526 15 20 0 320 Yxz
88 3706 0 0 -30 380 yXz
89 3713 71 0 20 380 zxy
90 3713 71 0 -40 380 zxy
91 2780 0 -30 0 320 xyz
92 2780 0 -30 0 380 xyz
93 2780 0 30 0 320 xyz
94 2780 0 30 0 380 xyz
95 32316 71 -40 0 360 Yxz
96 32316 71 40 0 360 Yxz
97 32123b 14 -5 0 340 Zyx
98 32123b 14 5 0 340 Zyx
99 60485 71 -90 0 340 xyz
100 60485 71 90 0 340 xyz
101 3713 71 -60 0 340 Zyx
102 3713 71 -80 0 340 Zyx
103 3713 71 -100 0 340 Zyx
104 3713 71 -120 0 340 Zyx
105 3713 71 60 0 340 Zyx
106 3713 71 80 0 340 Zyx
107 3713 71 100 0 340 Zyx
108 3713 71 120 0 340 Zyx
109 56908 71 -150 0 340 zyX
110 41897 0 -150 0 340 zyX
111 56908 71 150 0 340 Zyx
112 41897 0 150 0 340 Zyx
113 32123b 14 -175 0 340 Zyx
114 32123b 14 175 0 340 Zyx
115 56908 71 -150 0 0 zyX
116 41897 0 -150 0 0 zyX
117 56908 71 150 0 0 Zyx
118 41897 0 150 0 0 Zyx
119 3713 71 -180 0 0 Zyx
120 3713 71 180 0 0 Zyx
121 32062 4 -70 -40 -20 xyz
122 6536 71 -60 -40 -20 xZy
123 32062 4 70 -40 -20 xyz
124 6536 71 60 -40 -20 xZy
125 32524 71 0 -60 -40 Zyx
126 32524 71 0 -60 200 Zyx
127 6558 1 -60 -60 -40 yXz
128 6558 1 -60 -60 200 yXz
129 6558 1 60 -60 -40 yXz
130 6558 1 60 -60 200 yXz
131 95646 15 0 -160 80 xyz
""")

steps = [
    step(PARTS, 1, 2, (0.6, 0.14, -1),  # 1
         "Hold the differential case with the toothed ring on the right. Push a 12-tooth bevel gear in through the window. Press it onto the stud inside.",
         "Hold differensialhuset med tannkransen til høyre. Skyv et konisk tannhjul med 12 tenner inn gjennom vinduet. Trykk det på tappen inni.",
         "Держите корпус дифференциала зубчатым венцом вправо. Вставьте через окно коническую шестерню на 12 зубьев. Наденьте её на шип внутри.",
         "Halte das Differenzialgehäuse mit dem Zahnkranz nach rechts. Schiebe ein Kegelrad mit 12 Zähnen durch das Fenster hinein. Drücke es auf den Zapfen im Inneren.",
         move=[([2], (0, 10, -85))],
         arrows=[[[0, -1, -64], [0, 1, -36], [0, 1, -12], [0, -9, -5]]]),
    step(PARTS, 3, 4, (0.6, 0.14, -1),  # 2
         "Put two more bevel gears in through the window, one to each side, teeth towards the middle. Turn the first gear until all teeth mesh. The cross holes at the sides must line up.",
         "Legg to koniske tannhjul til inn gjennom vinduet, ett på hver side, med tennene mot midten. Drei det første hjulet til alle tennene griper. Krysshullene på sidene skal stå på linje.",
         "Вставьте через окно ещё две конические шестерни, по одной с каждой стороны, зубьями к середине. Поворачивайте первую шестерню, пока все зубья не войдут в зацепление. Крестовые отверстия по бокам должны быть на одной линии.",
         "Setze zwei weitere Kegelräder durch das Fenster ein, eines auf jede Seite, die Zähne zur Mitte. Drehe das erste Rad, bis alle Zähne greifen. Die Kreuzlöcher an den Seiten müssen auf einer Linie liegen.",
         move=[([3], (0, 4, -85)), ([4], (0, 4, -85))],
         arrows=[[[-17, 4, -64], [-17, 4, -38], [-14, 2, -14]], [[17, 4, -64], [15, 4, -38], [9, 2, -14]]]),
    step(PARTS, 5, 5, (0.5, -0.75, -1),  # 3
         "Hold a 5 × 7 frame flat, a little above the table. Lower the case into it until its cross holes are behind the middle side holes. The toothed ring is still on the right.",
         "Hold en 5 × 7-ramme flatt, litt over bordet. Senk huset ned i den til krysshullene er bak midthullene på langsidene. Tannkransen er fortsatt til høyre.",
         "Держите рамку 5 × 7 горизонтально, чуть выше стола. Опустите в неё корпус, чтобы его крестовые отверстия оказались за средними боковыми отверстиями рамки. Зубчатый венец по-прежнему справа.",
         "Halte einen 5 × 7-Rahmen flach ein wenig über den Tisch. Senke das Gehäuse hinein, bis seine Kreuzlöcher hinter den mittleren Seitenlöchern liegen. Der Zahnkranz ist weiterhin rechts.",
         move=[(range(1, 5), (0, -110, 0))],
         arrows=[[[25.8, -74.9, 1.3], [25.8, -15.5, 1.3]]]),
    step(PARTS, 6, 7, (0.95, -0.85, -0.95),  # 4
         "Hold the frame up while you push a 9L axle from each side through the middle hole into its side gear. The axles hold the three small gears in place. They do not touch each other in the middle.",
         "Hold rammen oppe mens du skyver en 9L-aksel inn fra hver side, gjennom midthullet og inn i sidehjulet. Akslene holder de tre små tannhjulene på plass. De berører ikke hverandre i midten.",
         "Держите рамку на весу и вставьте с каждой стороны ось 9L через среднее отверстие в боковую шестерню. Оси удерживают три маленькие шестерни. Посередине они не соприкасаются.",
         "Halte den Rahmen hoch und schiebe von jeder Seite eine 9L-Achse durch das mittlere Loch in ihr seitliches Zahnrad. Die Achsen halten die drei kleinen Zahnräder fest. In der Mitte berühren sie sich nicht.",
         move=[([6], (-83.3, 0, 0)), ([7], (83.3, 0, 0))]),
    step(PARTS, 8, 8, (0.65, -0.75, 1),  # 5
         "Place the 20-tooth gear in the front of the frame. Turn it until its teeth fit between the teeth of the ring.",
         "Sett tannhjulet med 20 tenner foran i rammen. Drei det til tennene passer mellom tennene på tannkransen.",
         "Вставьте шестерню на 20 зубьев в переднюю часть рамки. Поворачивайте её, пока её зубья не войдут между зубьями венца.",
         "Setze das Zahnrad mit 20 Zähnen vorn in den Rahmen. Drehe es, bis seine Zähne zwischen die Zähne des Kranzes passen.",
         move=[([8], (0, -85, 0))],
         arrows=[[[-0.0, -59.2, 37.2], [-0.0, -9.9, 37.2]]]),
    step(PARTS, 9, 10, (-0.87, -0.55, 0.5),  # 6
         "Push a 4L axle from the front through the frame into the 20-tooth gear. Put a grey bush on it, close to the frame. Turn the axle one full turn by hand: it must run without catching.",
         "Skyv en 4L-aksel forfra gjennom rammen og inn i tannhjulet med 20 tenner. Sett en grå bøssing på den, nær rammen. Drei akselen én hel runde for hånd: den skal gå uten å hekte seg.",
         "Вставьте спереди ось 4L через отверстие рамки в шестерню на 20 зубьев. Наденьте на неё серую втулку рядом с рамкой. Проверните ось рукой на один полный оборот: она должна вращаться без заеданий.",
         "Schiebe von vorn eine 4L-Achse durch den Rahmen in das Zahnrad mit 20 Zähnen. Setze eine graue Buchse nahe am Rahmen darauf. Drehe die Achse von Hand eine volle Umdrehung: Sie muss laufen, ohne zu haken.",
         move=[([9], (0, 0, 73.4)), ([10], (0, 0, 140.9))]),
    step(PARTS, 11, 15, (0.5, -0.55, -0.87),  # 7
         "Take a medium motor for the drive. Push two black pins into each side near the red output, one above the other.",
         "Ta en mellomstor motor til driften. Trykk to svarte pinner inn i hver side nær den røde utgangen, den ene over den andre.",
         "Возьмите средний мотор для привода. Вставьте с каждой стороны рядом с красным выходом два чёрных штифта, один над другим.",
         "Nimm einen mittleren Motor für den Antrieb. Stecke auf jeder Seite nahe am roten Abtrieb zwei schwarze Stifte übereinander ein.",
         show=range(11, 16),
         move=[([12], (-50, 0, 0)), ([13], (-50, 0, 0)), ([14], (50, 0, 0)), ([15], (50, 0, 0))]),
    step(PARTS, 16, 17, (0.5, -0.35, -0.87),  # 8
         "Press an upright red 3L beam onto each pair of pins with its end holes. The middle hole stays empty.",
         "Trykk en loddrett rød 3L-bjelke på hvert par pinner med endehullene. Hullet i midten er tomt.",
         "Наденьте на каждую пару штифтов вертикальную красную балку 3L крайними отверстиями. Среднее отверстие остаётся пустым.",
         "Drücke auf jedes Stiftpaar einen aufrechten roten 3L-Balken mit den Endlöchern. Das mittlere Loch bleibt leer.",
         show=range(11, 16),
         move=[([16], (-51.8, 0, 0)), ([17], (51.8, 0, 0))]),
    step(PARTS, 18, 17, (-0.87, -0.55, 0.5),  # 9
         "Turn the red output by hand until the axle fits. Push the motor on from the front, up to the bush. The cable socket points to the front, the two tabs with three holes point down.",
         "Drei den røde utgangen for hånd til akselen passer. Skyv motoren på forfra, helt inntil bøssingen. Kabelkontakten peker fremover, de to flikene med tre hull peker ned.",
         "Поворачивайте красный выход рукой, пока ось не подойдёт. Наденьте мотор спереди вплотную к втулке. Гнездо кабеля смотрит вперёд, два выступа с тремя отверстиями смотрят вниз.",
         "Drehe den roten Abtrieb von Hand, bis die Achse passt. Schiebe den Motor von vorn bis an die Buchse auf. Die Kabelbuchse zeigt nach vorn, die beiden Laschen mit drei Löchern zeigen nach unten.",
         move=[(range(11, 18), (0, 0, 63.6))]),
    step(PARTS, 18, 17, (-1, -0.45, 0.55),  # 10
         "Plug a 25 cm cable into the motor along the green line and lead it upwards. Later the front axle is in the way.",
         "Koble en kabel på 25 cm til motoren langs den grønne linjen og før den oppover. Senere er forakselen i veien.",
         "Подключите к мотору кабель 25 см вдоль зелёной линии и направьте его вверх. Позже там будет мешать передняя ось.",
         "Stecke ein 25-cm-Kabel entlang der grünen Linie in den Motor und führe es nach oben. Später ist die Vorderachse im Weg.",
         move=[([11], (0, 0, 0))],
         arrows=[[[0, -110, 240], [0, -95, 290], [0, -40, 315], [0, 8, 305], [0, 15, 273]]]),
    step(PARTS, 18, 23, (0.5, -0.55, -0.87),  # 11
         "Push black pins into both long sides of the frame, in the first and last side hole. Push one into the middle hole of each red beam.",
         "Trykk svarte pinner inn i begge langsidene på rammen, i det første og det siste sidehullet. Trykk én inn i midthullet på hver røde bjelke.",
         "Вставьте чёрные штифты в обе длинные стороны рамки, в первое и последнее боковое отверстие. Вставьте по одному в среднее отверстие каждой красной балки.",
         "Stecke schwarze Stifte in beide langen Seiten des Rahmens, in das erste und letzte seitliche Loch. Stecke einen in das mittlere Loch jedes roten Balkens.",
         move=[([18], (-50, 0, 0)), ([19], (-50, 0, 0)), ([20], (-50, 0, 0)), ([21], (50, 0, 0)), ([22], (50, 0, 0)), ([23], (50, 0, 0))]),
    step(PARTS, 24, 29, (-0.5, -0.55, -0.87),  # 12
         "Build a left and a right side panel on the table, one a mirror image of the other. Take a grey 13L beam for each. Push black pins from the inside into holes 7 and 12, counted from the rear.",
         "Bygg et venstre og et høyre sidepanel på bordet, det ene et speilbilde av det andre. Ta en grå 13L-bjelke til hvert. Trykk svarte pinner fra innsiden inn i hull 7 og 12, talt bakfra.",
         "Соберите на столе левую и правую боковины, одна зеркально другой. Возьмите для каждой серую балку 13L. Вставьте изнутри чёрные штифты в отверстия 7 и 12, считая сзади.",
         "Baue auf dem Tisch ein linkes und ein rechtes Seitenteil, eines spiegelbildlich zum anderen. Nimm für jedes einen grauen 13L-Balken. Stecke von innen schwarze Stifte in Loch 7 und 12, von hinten gezählt.",
         show=range(24, 30),
         move=[([26, 27], (55, 0, 0)), ([28, 29], (-55, 0, 0)), ([24, 25], (0, 0, 0))],
         apart=[([25, 28, 29], (120, 0, 0))]),
    step(PARTS, 30, 33, (-0.26, -0.85, -0.97),  # 13
         "Press a blue 3L beam upright onto each pin in hole 7 with its lowest hole. Press a white L beam onto each pin in hole 12 with the end of its short arm. The long arm is on top and points to the rear.",
         "Trykk en blå 3L-bjelke loddrett på hver pinne i hull 7 med det nederste hullet. Trykk en hvit L-bjelke på hver pinne i hull 12 med enden av den korte armen. Den lange armen er øverst og peker bakover.",
         "Наденьте вертикально синюю балку 3L нижним отверстием на каждый штифт в отверстии 7. Наденьте белую L-балку концом короткого плеча на каждый штифт в отверстии 12. Длинное плечо сверху и смотрит назад.",
         "Drücke auf jeden Stift in Loch 7 einen blauen 3L-Balken aufrecht mit dem untersten Loch. Drücke auf jeden Stift in Loch 12 einen weißen Winkel mit dem Ende des kurzen Arms. Der lange Arm ist oben und zeigt nach hinten.",
         show=range(24, 30),
         move=[([30], (51.8, 0, 0)), ([31], (-51.8, 0, 0)), ([32], (55.8, 0, 0)), ([33], (-55.8, 0, 0))],
         apart=[([25, 28, 29, 31, 33], (120, 0, 0))]),
    step(PARTS, 34, 39, (-0.5, -0.55, -0.87),  # 14
         "Push long blue pins in from the outside, short end first. One goes into the top hole of each blue beam. Two go into holes 2 and 4 of each long arm, counted from the rear.",
         "Trykk lange blå pinner inn utenfra, kort ende først. Det øverste hullet på hver blå bjelke får én. Hull 2 og 4 på hver lange arm får også én hver, talt bakfra.",
         "Вставьте снаружи длинные синие штифты коротким концом. Один входит в верхнее отверстие каждой синей балки. Два входят в отверстия 2 и 4 каждого длинного плеча, считая сзади.",
         "Stecke lange blaue Stifte von außen mit dem kurzen Ende ein. Einer kommt in das oberste Loch jedes blauen Balkens. Zwei kommen in Loch 2 und 4 jedes langen Arms, von hinten gezählt.",
         show=range(24, 34),
         move=[([34], (-52, 0, 0)), ([35], (-52, 0, 0)), ([36], (-52, 0, 0)), ([37], (52, 0, 0)), ([38], (52, 0, 0)), ([39], (52, 0, 0))],
         apart=[([25, 28, 29, 31, 33, *range(37, 40)], (120, 0, 0))]),
    step(PARTS, 40, 45, (-0.71, -0.55, -0.71),  # 15
         "Press a blue 3L beam onto these two pins with its end holes. Push a grey 3L axle through the corner of the white L. Slide a grey block onto it, round hole upright and to the front.",
         "Trykk en blå 3L-bjelke på disse to pinnene med endehullene. Skyv en grå 3L-aksel gjennom hjørnet på den hvite L-en. Skyv en grå kloss på den, med det runde hullet loddrett og fremover.",
         "Наденьте на эти два штифта синюю балку 3L крайними отверстиями. Вставьте серую ось 3L через угол белой L-балки. Наденьте на неё серый блок круглым отверстием вперёд, отверстие стоит вертикально.",
         "Drücke auf diese beiden Stifte einen blauen 3L-Balken mit den Endlöchern. Schiebe eine graue 3L-Achse durch die Ecke des weißen Winkels. Schiebe einen grauen Block darauf, das runde Loch senkrecht und vorn.",
         show=range(24, 40),
         move=[([40], (-71.8, 0, 0)), ([41], (71.8, 0, 0)), ([42], (-51.4, 0, 0)), ([43], (51.4, 0, 0)), ([44], (-120.7, 0, 0)), ([45], (120.7, 0, 0))],
         apart=[([25, 28, 29, 31, 33, *range(37, 40), 41, 43, 45], (120, 0, 0))]),
    step(PARTS, 46, 47, (-0.71, -0.55, -0.71),  # 16
         "Press a white 15L beam onto each panel from the outside. Count from the rear. Holes 7, 9 and 11 take the blue pins, hole 12 takes the grey axle.",
         "Trykk en hvit 15L-bjelke på hvert panel utenfra. Tell bakfra. Hull 7, 9 og 11 tar de blå pinnene, hull 12 tar den grå akselen.",
         "Наденьте снаружи на каждую боковину белую балку 15L. Считайте сзади. Отверстия 7, 9 и 11 садятся на синие штифты, отверстие 12 на серую ось.",
         "Drücke auf jedes Seitenteil von außen einen weißen 15L-Balken. Zähle von hinten. Loch 7, 9 und 11 nehmen die blauen Stifte auf, Loch 12 die graue Achse.",
         show=range(24, 46),
         move=[([46], (-66, 0, 0)), ([47], (66, 0, 0))],
         apart=[([25, 28, 29, 31, 33, *range(37, 40), 41, 43, 45, 47], (120, 0, 0))]),
    step(PARTS, 48, 53, (-0.71, -0.55, -0.71),  # 17
         "Push two black pins from the inside into the last two holes of each white beam. Press a grey 9L beam onto them from the inside with holes 1 and 2, counted from the rear.",
         "Trykk to svarte pinner fra innsiden inn i de to siste hullene på hver hvite bjelke. Trykk en grå 9L-bjelke på dem fra innsiden med hull 1 og 2, talt bakfra.",
         "Вставьте изнутри по два чёрных штифта в последние два отверстия каждой белой балки. Наденьте на них с той же стороны серую балку 9L отверстиями 1 и 2, считая сзади.",
         "Stecke von innen zwei schwarze Stifte in die letzten beiden Löcher jedes weißen Balkens. Drücke von derselben Seite einen grauen 9L-Balken mit Loch 1 und 2 darauf, von hinten gezählt.",
         show=range(24, 48),
         move=[([48], (50, 0, 0)), ([49], (50, 0, 0)), ([50], (-50, 0, 0)), ([51], (-50, 0, 0)), ([52], (113.8, 0, 0)), ([53], (-113.8, 0, 0))],
         apart=[([25, 28, 29, 31, 33, *range(37, 40), 41, 43, 45, 47, 50, 51, 53], (250, 0, 0))]),
    step(PARTS, 54, 59, (-0.5, -0.55, -0.87),  # 18
         "Push black pins from the inside into holes 4 and 6 of each 9L beam. Press a grey L beam onto each pair with its long arm. The short arm is in front and points up.",
         "Trykk svarte pinner fra innsiden inn i hull 4 og 6 på hver 9L-bjelke. Trykk en grå L-bjelke på hvert par med den lange armen. Den korte armen er foran og peker opp.",
         "Вставьте изнутри чёрные штифты в отверстия 4 и 6 каждой балки 9L. Наденьте на каждую пару серую L-балку длинным плечом. Короткое плечо впереди и смотрит вверх.",
         "Stecke von innen schwarze Stifte in Loch 4 und 6 jedes 9L-Balkens. Drücke auf jedes Paar einen grauen Winkel mit dem langen Arm. Der kurze Arm ist vorn und zeigt nach oben.",
         show=range(24, 54),
         move=[([54], (50, 0, 0)), ([55], (50, 0, 0)), ([56], (-50, 0, 0)), ([57], (-50, 0, 0)), ([58], (105.8, 0, 0)), ([59], (-105.8, 0, 0))],
         apart=[([25, 28, 29, 31, 33, *range(37, 40), 41, 43, 45, 47, 50, 51, 53, 56, 57, 59], (250, 0, 0))]),
    step(PARTS, 60, 65, (-0.5, -0.55, -0.87),  # 19
         "Push a red 2L axle from the outside into the last hole but one of each 9L beam. Slide a grey block onto it, round hole upright and to the front. Stand a black pin in the round hole.",
         "Trykk en rød 2L-aksel utenfra inn i det nest siste hullet på hver 9L-bjelke. Skyv en grå kloss på den, med det runde hullet loddrett og fremover. Sett en svart pinne i det runde hullet.",
         "Вставьте снаружи красную ось 2L в предпоследнее отверстие каждой балки 9L. Наденьте на неё серый блок круглым отверстием вперёд, отверстие стоит вертикально. Вставьте в круглое отверстие чёрный штифт.",
         "Stecke von außen eine rote 2L-Achse in das vorletzte Loch jedes 9L-Balkens. Schiebe einen grauen Block darauf, das runde Loch senkrecht und vorn. Stecke einen schwarzen Stift in das runde Loch.",
         show=range(24, 60),
         move=[([60], (-49.4, 0, 0)), ([61], (49.4, 0, 0)), ([62], (-98.7, 0, 0)), ([63], (98.7, 0, 0)), ([64], (-98.7, -50, 0)), ([65], (98.7, -50, 0))],
         apart=[([25, 28, 29, 31, 33, *range(37, 40), 41, 43, 45, 47, 50, 51, 53, 56, 57, 59, 61, 63, 65], (250, 0, 0))]),
    step(PARTS, 66, 65, (0.26, -0.55, -0.97),  # 20
         "Slide each panel from the outside onto the rear axle with hole 3 of the grey beam. Press holes 1, 5 and 8 onto the pins. Press the motor's cable end lightly up and down: a little play is fine, but it must not swing.",
         "Skyv hvert panel utenfra inn på bakakselen med hull 3 i den grå bjelken. Trykk hull 1, 5 og 8 på de tre frie pinnene. Trykk kabelenden av motoren forsiktig opp og ned: litt slark er greit, men motoren skal ikke svinge.",
         "Наденьте каждую боковину снаружи на заднюю ось отверстием 3 серой балки. Наденьте отверстия 1, 5 и 8 на три свободных штифта. Слегка нажмите на конец мотора с гнездом вверх и вниз: небольшой люфт допустим, но мотор не должен качаться.",
         "Schiebe jedes Seitenteil von außen mit Loch 3 des grauen Balkens auf die Hinterachse. Drücke Loch 1, 5 und 8 auf die drei freien Stifte. Drücke das Kabelende des Motors leicht auf und ab: Etwas Spiel ist in Ordnung, aber der Motor darf nicht schwenken.",
         move=[([24, 26, 27, 30, 32, *range(34, 37), 40, 42, 44, 46, 48, 49, 52, 54, 55, 58, 60, 62, 64], (-156, 0, 0)), ([25, 28, 29, 31, 33, *range(37, 40), 41, 43, 45, 47, 50, 51, 53, 56, 57, 59, 61, 63, 65], (156, 0, 0))]),
    step(PARTS, 66, 71, (0.5, -0.35, -0.87),  # 21
         "Slide a grey bush onto each rear axle, up to the grey beam. Push long blue pins, short end first, into holes 2 and 4 of the beam.",
         "Skyv en grå bøssing på hver bakaksel, helt inntil den grå bjelken. Trykk lange blå pinner, kort ende først, inn i hull 2 og 4 på bjelken.",
         "Наденьте на каждую заднюю ось серую втулку вплотную к серой балке. Вставьте длинные синие штифты коротким концом в отверстия 2 и 4 балки.",
         "Schiebe auf jede Hinterachse eine graue Buchse bis an den grauen Balken. Stecke lange blaue Stifte mit dem kurzen Ende in Loch 2 und 4 des Balkens.",
         move=[([66], (-147.5, 0, 0)), ([67], (147.5, 0, 0)), ([68], (-52, 0, 0)), ([69], (-52, 0, 0)), ([70], (52, 0, 0)), ([71], (52, 0, 0))]),
    step(PARTS, 72, 75, (0.5, -0.55, -0.87),  # 22
         "Press a red 3L beam onto each pair of blue pins, the axle through its middle hole. The bush now sits between the two beams and holds the axle. Slide another grey bush on outside.",
         "Trykk en rød 3L-bjelke på hvert par blå pinner med akselen gjennom midthullet. Bøssingen sitter nå mellom de to bjelkene og holder akselen. Skyv en ny grå bøssing på utenfor.",
         "Наденьте на каждую пару синих штифтов красную балку 3L, ось проходит через её среднее отверстие. Теперь втулка стоит между двумя балками и удерживает ось. Наденьте снаружи ещё одну серую втулку.",
         "Drücke auf jedes Paar blauer Stifte einen roten 3L-Balken, die Achse durch sein mittleres Loch. Die Buchse sitzt jetzt zwischen den beiden Balken und hält die Achse. Schiebe außen eine weitere graue Buchse auf.",
         move=[([72], (-159.3, 0, 0)), ([73], (159.3, 0, 0)), ([74], (-215.3, 0, 0)), ([75], (215.3, 0, 0))]),
    step(PARTS, 76, 79, (0.6, -1.15, 0.8),  # 23
         "Stand two black pins in holes 4 and 6 of a grey 9L beam. Press the second medium motor onto them with the cable socket up and the red output above the middle hole. The two tabs with three holes point to the front.",
         "Sett to svarte pinner i hull 4 og 6 på en grå 9L-bjelke. Trykk den andre mellomstore motoren på dem med kabelkontakten opp og den røde utgangen over midthullet. De to flikene med tre hull peker fremover.",
         "Вставьте два чёрных штифта в отверстия 4 и 6 серой балки 9L. Наденьте на них второй средний мотор гнездом кабеля вверх, красным выходом над средним отверстием. Два выступа с тремя отверстиями смотрят вперёд.",
         "Stecke zwei schwarze Stifte in Loch 4 und 6 eines grauen 9L-Balkens. Drücke den zweiten mittleren Motor darauf, die Kabelbuchse nach oben, den roten Abtrieb über dem mittleren Loch. Die beiden Laschen mit drei Löchern zeigen nach vorn.",
         show=range(76, 80),
         move=[([77], (0, -50, 0)), ([78], (0, -50, 0)), ([79], (0, -114.1, 0))],
         drop=[1]),
    step(PARTS, 80, 79, (0.26, -0.55, -0.97),  # 24
         "Lower the motor between the two grey L beams. Press the ends of the grey 9L beam onto the two upright black pins.",
         "Senk motoren ned mellom de to grå L-bjelkene. Trykk endene av den grå 9L-bjelken på de to loddrette svarte pinnene.",
         "Опустите мотор между двумя серыми L-балками. Наденьте концы серой балки 9L на два вертикальных чёрных штифта.",
         "Senke den Motor zwischen die beiden grauen Winkel. Drücke die Enden des grauen 9L-Balkens auf die beiden aufrechten schwarzen Stifte.",
         move=[(range(76, 80), (0, -66, 0))]),
    step(PARTS, 80, 81, (0.26, -0.55, -0.97),  # 25
         "Push a red stop pin from the outside through the top hole of each grey L into the motor. The collar stays outside.",
         "Trykk en rød stoppinne utenfra gjennom det øverste hullet på hver grå L og inn i motoren. Kragen er utenfor.",
         "Вставьте снаружи красный штифт с упором через верхнее отверстие каждой серой L-балки в мотор. Буртик остаётся снаружи.",
         "Stecke von außen einen roten Stoppstift durch das oberste Loch jedes grauen Winkels in den Motor. Der Bund bleibt außen.",
         move=[([80], (-72, 0, 0)), ([81], (72, 0, 0))]),
    step(PARTS, 82, 85, (0.5, -0.75, 0.85),  # 26
         "Push a long blue pin sideways through the round hole of a grey block. One hole length sticks out on each side. Make a second one and put it on top: the cross holes stand upright behind the pins.",
         "Trykk en lang blå pinne sidelengs gjennom det runde hullet i en grå kloss. På hver side stikker én hullengde ut. Lag en til og sett den oppå: krysshullene står loddrett bak pinnene.",
         "Вставьте длинный синий штифт сбоку через круглое отверстие серого блока. С каждой стороны выступает один модуль. Сделайте второй такой же и поставьте сверху: крестовые отверстия стоят вертикально позади штифтов.",
         "Schiebe einen langen blauen Stift seitlich durch das runde Loch eines grauen Blocks. Auf jeder Seite steht eine Lochlänge über. Mache einen zweiten und setze ihn darauf: Die Kreuzlöcher stehen senkrecht hinter den Stiften.",
         show=range(82, 86),
         move=[([84], (-72, 0, 0)), ([85], (-72, 0, 0))]),
    step(PARTS, 86, 87, (0.35, -0.85, 0.95),  # 27
         "Press a white L beam onto the two blue pins on each side with its short arm. The short arm stands upright. The long arm is at the bottom and points to the rear.",
         "Trykk en hvit L-bjelke på de to blå pinnene på hver side med den korte armen. Den korte armen står loddrett. Den lange armen er nederst og peker bakover.",
         "Наденьте с каждой стороны белую L-балку коротким плечом на два синих штифта. Короткое плечо стоит вертикально. Длинное плечо внизу и смотрит назад.",
         "Drücke auf jeder Seite einen weißen Winkel mit dem kurzen Arm auf die beiden blauen Stifte. Der kurze Arm steht senkrecht. Der lange Arm ist unten und zeigt nach hinten.",
         show=range(82, 86),
         move=[([86], (-55.8, 0, 0)), ([87], (55.8, 0, 0))]),
    step(PARTS, 88, 90, (1, -0.3, -0.45),  # 28
         "Push a 6L axle from above through both cross holes. Slide one grey bush on from below, flush with the end of the axle, and one from above, down to the blocks. Two hole lengths of the axle stay free at the top.",
         "Skyv en 6L-aksel ovenfra gjennom begge krysshullene. Skyv en grå bøssing på nedenfra, helt ytterst på akselen, og en ovenfra, helt ned til klossene. Øverst står to hullengder av akselen fri.",
         "Вставьте сверху ось 6L через оба крестовых отверстия. Наденьте снизу серую втулку вровень с концом оси, а сверху ещё одну до блоков. Вверху остаются свободными два модуля оси.",
         "Schiebe von oben eine 6L-Achse durch beide Kreuzlöcher. Schiebe von unten eine graue Buchse bündig auf das Achsende und eine von oben bis zu den Blöcken. Oben bleiben zwei Lochlängen der Achse frei.",
         show=range(82, 88),
         move=[([88], (0, -80, 0)), ([89], (0, 40, 0)), ([90], (0, -165, 0))]),
    step(PARTS, 91, 96, (0.35, -1.1, 0.95),  # 29
         "Push black pins from the outside into holes 1 and 4 of each long arm, counted from the rear. Press a grey 5L beam onto each pair with the same holes.",
         "Trykk svarte pinner utenfra inn i hull 1 og 4 på hver lange arm, talt bakfra. Trykk en grå 5L-bjelke på hvert par med de samme hullene.",
         "Вставьте снаружи чёрные штифты в отверстия 1 и 4 каждого длинного плеча, считая сзади. Наденьте на каждую пару серую балку 5L теми же отверстиями.",
         "Stecke von außen schwarze Stifte in Loch 1 und 4 jedes langen Arms, von hinten gezählt. Drücke auf jedes Paar einen grauen 5L-Balken mit denselben Löchern.",
         show=range(82, 91),
         move=[([91], (-50, 0, 0)), ([92], (-50, 0, 0)), ([93], (50, 0, 0)), ([94], (50, 0, 0)), ([95], (-105.8, 0, 0)), ([96], (105.8, 0, 0))]),
    step(PARTS, 97, 100, (0.3, -1.3, 0.8),  # 30
         "Hold two yellow half bushes side by side between the two arms. Push a 9L axle from each side through hole 2, counted from the rear, into its own half bush. The two axles must turn separately.",
         "Hold to gule halvbøssinger side ved side mellom de to armene. Skyv en 9L-aksel inn fra hver side gjennom hull 2, talt bakfra, og inn i hver sin halvbøssing. De to akslene skal gå rundt hver for seg.",
         "Держите две жёлтые полувтулки рядом между двумя плечами. Вставьте с каждой стороны ось 9L через отверстие 2, считая сзади, в свою полувтулку. Две оси должны вращаться отдельно.",
         "Halte zwei gelbe halbe Buchsen nebeneinander zwischen die beiden Arme. Schiebe von jeder Seite eine 9L-Achse durch Loch 2, von hinten gezählt, in ihre eigene halbe Buchse. Die beiden Achsen müssen sich getrennt drehen.",
         show=range(82, 97),
         move=[([97, 98], (0, 0, 0)), ([99], (-115, 0, 0)), ([100], (115, 0, 0))]),
    step(PARTS, 101, 108, (0.3, -0.8, 0.95),  # 31
         "Slide four grey bushes onto each axle, up to the grey beam. Leave a little play.",
         "Skyv fire grå bøssinger på hver aksel, helt inntil den grå bjelken. La det være litt slakk.",
         "Наденьте на каждую ось четыре серые втулки вплотную к серой балке. Оставьте небольшой зазор.",
         "Schiebe auf jede Achse vier graue Buchsen bis an den grauen Balken. Lass etwas Spiel.",
         show=range(82, 101),
         move=[(range(101, 105), (-163.5, 0, 0)), (range(105, 109), (163.5, 0, 0))]),
    step(PARTS, 109, 114, (0.3, -0.7, 0.95),  # 32
         "Put the tyres on the rims and slide on both front wheels, deep side out. Lock each one with a yellow half bush. Each front wheel must turn freely by itself.",
         "Sett dekkene på felgene og skyv på begge forhjulene med den dype siden ut. Lås hvert hjul med en gul halvbøssing. Hvert forhjul skal gå lett rundt for seg selv.",
         "Наденьте шины на диски, а оба передних колеса на оси глубокой стороной наружу. Закрепите каждое жёлтой полувтулкой. Каждое переднее колесо должно свободно вращаться само по себе.",
         "Ziehe die Reifen auf die Felgen und schiebe beide Vorderräder mit der tiefen Seite nach außen auf. Sichere jedes mit einer gelben halben Buchse. Jedes Vorderrad muss sich für sich allein frei drehen.",
         show=range(82, 109),
         move=[([109, 110], (-105.5, 0, 0)), ([111, 112], (105.5, 0, 0)), ([113], (-205, 0, 0)), ([114], (205, 0, 0))],
         arrows=[[[-367, 0, 340], [-290, 0, 340]], [[367, 0, 340], [300, 0, 340]]],
         drop=[1, 4]),
    step(PARTS, 115, 114, (0.26, -0.55, -0.97),  # 33
         "Lift the car and push the upright axle from below through the middle hole of the crossbar into the red motor output. The bush touches the crossbar, and the wheels sit behind the axle. Pull down gently: the axle must hold.",
         "Løft bilen og skyv den loddrette akselen nedenfra gjennom midthullet i tverrbjelken og inn i den røde motorutgangen. Bøssingen berører tverrbjelken, og hjulene sitter bak akselen. Dra forsiktig ned: akselen skal sitte fast.",
         "Поднимите машину и вставьте вертикальную ось снизу через среднее отверстие поперечной балки в красный выход мотора. Втулка касается поперечной балки, а колёса находятся позади оси. Осторожно потяните вниз: ось должна держаться.",
         "Hebe das Auto an und schiebe die senkrechte Achse von unten durch das mittlere Loch des Querbalkens in den roten Motorabtrieb. Die Buchse berührt den Querbalken, und die Räder sitzen hinter der Achse. Ziehe vorsichtig nach unten: Die Achse muss halten.",
         move=[(range(82, 115), (0, 85.5, 0))]),
    step(PARTS, 115, 120, (0.3, -0.6, -0.95),  # 34
         "Slide on both rear wheels, deep side out, and lock each one with a grey bush. Pull each wheel gently: the axle must stay in its side gear. Turn one wheel by hand: the other one turns the opposite way.",
         "Skyv på begge bakhjulene med den dype siden ut, og lås hvert hjul med en grå bøssing. Dra forsiktig i hvert hjul: akselen skal bli i sidehjulet. Drei det ene hjulet for hånd: det andre går motsatt vei.",
         "Наденьте оба задних колеса глубокой стороной наружу и закрепите каждое серой втулкой. Слегка потяните за каждое колесо: ось должна остаться в боковой шестерне. Поверните одно колесо рукой: другое вращается в обратную сторону.",
         "Schiebe beide Hinterräder mit der tiefen Seite nach außen auf und sichere jedes mit einer grauen Buchse. Ziehe leicht an jedem Rad: Die Achse muss in ihrem seitlichen Zahnrad bleiben. Drehe ein Rad von Hand: Das andere dreht sich entgegengesetzt.",
         move=[([115, 116], (-118.5, 0, 0)), ([117, 118], (118.5, 0, 0)), ([119], (-225, 0, 0)), ([120], (179.5, 0, 0))],
         arrows=[[[-392, 0, 0], [-304, 0, 0]]],
         drop=[1]),
    step(PARTS, 121, 122, (0.55, -0.95, -0.75),  # 35
         "Push a red 2L axle into a grey block. Push it from the inside into hole 2 of the left white beam, counted from the rear. The round hole stands upright at the rear, and the block stays loose for now.",
         "Trykk en rød 2L-aksel inn i en grå kloss. Trykk den fra innsiden inn i hull 2 på den venstre hvite bjelken, talt bakfra. Det runde hullet står loddrett bak, og klossen er løs foreløpig.",
         "Вставьте красную ось 2L в серый блок. Вставьте её изнутри в отверстие 2 левой белой балки, считая сзади. Круглое отверстие стоит вертикально сзади, и блок пока не закреплён.",
         "Stecke eine rote 2L-Achse in einen grauen Block. Stecke sie von innen in Loch 2 des linken weißen Balkens, von hinten gezählt. Das runde Loch steht senkrecht hinten, und der Block bleibt vorerst lose.",
         move=[([121], (45, 0, 0)), ([122], (90, 0, 0))]),
    step(PARTS, 123, 124, (-0.55, -0.95, -0.75),  # 36
         "Do the same on the right with another red axle and grey block. The two blocks face each other.",
         "Gjør det samme til høyre med en ny rød aksel og en ny grå kloss. De to klossene vender mot hverandre.",
         "Сделайте то же самое справа с ещё одной красной осью и серым блоком. Два блока обращены друг к другу.",
         "Mache dasselbe rechts mit einer weiteren roten Achse und einem grauen Block. Die beiden Blöcke zeigen zueinander.",
         move=[([123], (-45, 0, 0)), ([124], (-90, 0, 0))]),
    step(PARTS, 125, 130, (-0.5, -0.55, -0.87),  # 37
         "Lay a grey 7L beam across the two rear blocks and another across the two front blocks. Hold each block from below. Push a long blue pin, long end first, from above through each end hole into the block.",
         "Legg en grå 7L-bjelke på tvers over de to bakre klossene og en til over de to fremre. Hold hver kloss nedenfra. Trykk en lang blå pinne, lang ende først, ovenfra gjennom hvert endehull og inn i klossen.",
         "Положите серую балку 7L поперёк двух задних блоков, вторую поперёк двух передних. Придерживайте каждый блок снизу. Вставьте сверху длинный синий штифт длинным концом через каждое крайнее отверстие в блок.",
         "Lege einen grauen 7L-Balken quer über die beiden hinteren Blöcke und einen zweiten über die beiden vorderen. Halte jeden Block von unten. Stecke von oben einen langen blauen Stift mit dem langen Ende durch jedes Endloch in den Block.",
         move=[([125, 126], (0, -70, 0)), (range(127, 131), (0, -140, 0))]),
    step(PARTS, 131, 131, (-0.97, -0.55, 0.26),  # 38
         "Lead the drive cable up in front of the front crossbar. Hold both crossbars level from below: they can still tilt. Press the EV3 onto the four blue pins, ports A–D to the front.",
         "Før drivkabelen opp foran den fremre tverrbjelken. Hold begge tverrbjelkene vannrett nedenfra: de kan fortsatt vippe. Trykk EV3-klossen på de fire blå pinnene med port A–D fremover.",
         "Проведите кабель привода вверх перед передней поперечной балкой. Держите обе поперечные балки снизу горизонтально: они ещё могут наклоняться. Наденьте блок EV3 на четыре синих штифта портами A–D вперёд.",
         "Führe das Antriebskabel vor dem vorderen Querbalken nach oben. Halte beide Querbalken von unten waagerecht: Sie können noch kippen. Drücke den EV3-Stein mit den Anschlüssen A–D nach vorn auf die vier blauen Stifte.",
         move=[([131], (0, -66, 0))],
         drop=[3]),
    step(PARTS, 132, 131, (-0.8, -0.5, 0.75),  # 39
         "Plug the drive cable into port B.",
         "Koble drivkabelen til port B.",
         "Подключите кабель привода к порту B.",
         "Stecke das Antriebskabel in Anschluss B.",
         move=[([11, 131], (0, 0, 0))],
         arrows=[[[0, 15, 273], [-12, -10, 300], [-45, -110, 285], [-52, -185, 277], [-44, -185, 245], [-29, -133, 219]]]),
    step(PARTS, 132, 131, (-0.8, -0.5, 0.75),  # 40
         "Connect the steering motor to port A with the second 25 cm cable. Lead it down on the left, beside the drive cable.",
         "Koble styremotoren til port A med den andre kabelen på 25 cm. Før den ned til venstre, ved siden av drivkabelen.",
         "Соедините рулевой мотор с портом A вторым кабелем 25 см. Проведите его вниз слева, рядом с кабелем привода.",
         "Verbinde den Lenkmotor mit dem zweiten 25-cm-Kabel mit Anschluss A. Führe es links nach unten, neben dem Antriebskabel.",
         move=[([79, 131], (0, 0, 0))],
         arrows=[[[0, -252, 395], [-5, -290, 390], [-45, -280, 320], [-57, -190, 270], [-57, -131, 220]]]),
    step(PARTS, 132, 131, (-0.71, -0.55, 0.71),  # 41
         "Turn the front axle 10° to each side by hand. If a white arm presses on the plug of the drive motor, bend the cable straight up. Lift the car by the white beams, not by the wheels.",
         "Drei forakselen 10° til hver side for hånd. Hvis en hvit arm trykker på pluggen til drivmotoren, bøyer du kabelen rett opp. Løft bilen i de hvite bjelkene, ikke i hjulene.",
         "Поверните переднюю ось рукой на 10° в каждую сторону. Если белое плечо давит на штекер приводного мотора, отогните кабель прямо вверх. Поднимайте машину за белые балки, а не за колёса.",
         "Drehe die Vorderachse von Hand 10° zu jeder Seite. Drückt ein weißer Arm auf den Stecker des Antriebsmotors, biege das Kabel gerade nach oben. Hebe das Auto an den weißen Balken an, nicht an den Rädern.",
         move=[(range(82, 115), (0, 0, 0))],
         arrows=[[[-165, -78, 290], [-188, -78, 330], [-192, -78, 380], [-180, -78, 425]], [[165, -78, 425], [186, -78, 385], [192, -78, 340], [182, -78, 292]]]),
]

cables = "2 × 25 cm"
notes = [
    ("You need the sets 45544 and 45560 and one extra EV3 medium motor. The two sets contain only one.",
     "Du trenger settene 45544 og 45560 og én ekstra mellomstor EV3-motor. De to settene inneholder bare én.",
     "Нужны наборы 45544 и 45560 и ещё один средний мотор EV3. В двух наборах есть только один.",
     "Du brauchst die Sets 45544 und 45560 und einen zusätzlichen mittleren EV3-Motor. Die beiden Sets enthalten nur einen."),
    ("Fit the battery in the EV3 first. The rechargeable pack and the plain cover both fit. To change it, unplug both cables and pull the EV3 straight up. When you press it back on, hold both crossbars level.",
     "Sett batteriet i EV3-klossen først. Både det oppladbare batteriet og det vanlige dekselet passer. Når du skal bytte, trekker du begge kablene ut og drar EV3-klossen rett opp. Når du trykker den på igjen, holder du begge tverrbjelkene vannrett.",
     "Сначала вставьте батарею в блок EV3. Подходят и аккумулятор, и обычная крышка. Чтобы сменить батарею, отсоедините оба кабеля и снимите блок EV3 прямо вверх. Когда ставите его обратно, держите обе поперечные балки горизонтально.",
     "Setze zuerst den Akku oder die Batterien in den EV3-Stein. Akku und normale Abdeckung passen beide. Zum Wechseln ziehst du beide Kabel heraus und den EV3-Stein gerade nach oben ab. Beim Aufdrücken hältst du beide Querbalken waagerecht."),
    ("Front, left and right are as seen by a driver. The front is where the steering motor stands upright.",
     "Foran, venstre og høyre er slik en fører ser det. Foran er der styremotoren står loddrett.",
     "Перед, лево и право указаны, как их видит водитель. Перед там, где вертикально стоит рулевой мотор.",
     "Vorn, links und rechts gelten aus Sicht des Fahrers. Vorn ist dort, wo der Lenkmotor aufrecht steht."),
    ("By calculation, positive speed drives forward on port B and steers to the left on port A. Run both motors slowly the first time. If one turns the wrong way, use the opposite sign for its speed.",
     "Beregnet gir positiv fart kjøring fremover på port B og styring mot venstre på port A. Kjør begge motorene sakte første gang. Hvis en går feil vei, bruker du motsatt fortegn på farten.",
     "По расчёту положительная скорость на порту B ведёт машину вперёд, а на порту A поворачивает её влево. В первый раз запускайте оба мотора медленно. Если мотор вращается не в ту сторону, поменяйте знак скорости.",
     "Rechnerisch fährt positive Geschwindigkeit an Anschluss B vorwärts und lenkt an Anschluss A nach links. Lass beide Motoren beim ersten Mal langsam laufen. Dreht einer falsch herum, nimm für seine Geschwindigkeit das andere Vorzeichen."),
    ("The steering has no stops. Start with straight front wheels and steer at most 10° to each side.",
     "Styringen har ingen stoppere. Start med rette forhjul og styr høyst 10° til hver side.",
     "У руля нет упоров. Начинайте с прямых передних колёс и поворачивайте не больше чем на 10° в каждую сторону.",
     "Die Lenkung hat keine Anschläge. Starte mit geraden Vorderrädern und lenke höchstens 10° zu jeder Seite."),
    ("The EV3 sits high. By calculation the car tips over sideways at about 44°. Drive slowly in curves, on a flat floor.",
     "EV3-klossen sitter høyt. Beregnet velter bilen sidelengs ved omtrent 44°. Kjør sakte i svinger, på flatt gulv.",
     "Блок EV3 стоит высоко. По расчёту машина опрокидывается набок примерно при 44°. В поворотах двигайтесь медленно, только по ровному полу.",
     "Der EV3-Stein sitzt hoch. Rechnerisch kippt das Auto bei etwa 44° zur Seite. Fahre in Kurven langsam und auf ebenem Boden."),
]

if __name__ == "__main__":
    build(__file__, "Open Axle", steps, cables, notes, cover=[1, -0.67, 0.85], front=[0.12, -0.2, 1], back=[-0.12, -0.2, -1], underside=[0.24, 1, 0.16])
