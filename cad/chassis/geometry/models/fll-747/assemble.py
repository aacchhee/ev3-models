"""Paddle Skiff, a robot of our own that walks on two paddle wheels. 20 LDU per hole, +Z to the EV3 and +Y down."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ownguide import build, parts, step

# number part colour x y z rotation, in the order of the steps
PARTS = parts("""
1 95658 15 -60 0 0 XYz
2 6558 1 -60 60 -80 xyz
3 6558 1 -60 60 -40 xyz
4 40490 71 -80 60 0 Yxz
5 40490 71 -40 60 0 Yxz
6 95658 15 60 0 0 XYz
7 6558 1 60 60 -80 xyz
8 6558 1 60 60 -40 xyz
9 40490 71 40 60 0 Yxz
10 40490 71 80 60 0 Yxz
11 32278 15 -60 80 200 xyz
12 2780 0 -60 70 60 yXz
13 2780 0 -60 70 300 yXz
14 2780 0 -60 90 280 yXz
15 2780 0 -60 90 320 yXz
16 6536 71 -60 60 40 xzY
17 32523 4 -60 60 320 xyz
18 32523 0 -60 100 300 xyz
19 6536 71 -60 60 80 xzY
20 6558 1 -60 60 100 yXz
21 6558 1 -60 60 340 yXz
22 32278 15 60 80 200 xyz
23 2780 0 60 70 60 yXz
24 2780 0 60 70 300 yXz
25 2780 0 60 90 280 yXz
26 2780 0 60 90 320 yXz
27 6536 71 60 60 40 xzY
28 6536 71 60 60 80 xzY
29 32523 4 60 60 320 xyz
30 32523 0 60 100 300 xyz
31 6558 1 60 60 100 yXz
32 6558 1 60 60 340 yXz
33 3705 0 -60 60 40 xyz
34 32123b 14 -25 60 40 Zyx
35 32123b 14 -95 60 40 Zyx
36 3705 0 -60 60 80 xyz
37 32123b 14 -25 60 80 Zyx
38 32123b 14 -95 60 80 Zyx
39 3705 0 60 60 40 xyz
40 32123b 14 25 60 40 Zyx
41 32123b 14 95 60 40 Zyx
42 3705 0 60 60 80 xyz
43 32123b 14 25 60 80 Zyx
44 32123b 14 95 60 80 Zyx
45 3708 0 0 0 -140 xyz
46 3708 0 0 0 -180 xyz
47 32523 71 20 0 -160 Yxz
48 99380 15 0 0 -160 xyz
49 32523 71 -20 0 -160 Yxz
50 3713 71 -100 0 -140 Zyx
51 3713 71 -100 0 -180 Zyx
52 3713 71 100 0 -140 Zyx
53 3713 71 100 0 -180 Zyx
54 95646 15 0 -40 220 XyZ
55 6558 1 100 -40 300 xyz
56 6558 1 100 0 300 xyz
57 32523 71 120 -20 300 zxy
58 3649 71 -120 0 0 Zyx
59 32062 4 -130 -20 0 xyz
60 32062 4 -130 20 0 xyz
61 4519 71 -140 0 -20 xyz
62 4519 71 -140 0 20 xyz
63 41239 71 -140 0 0 zxy
64 41239 71 -160 0 0 Yxz
65 2780 0 -150 -80 0 xyz
66 2780 0 -150 -120 0 xyz
67 2780 0 -150 80 0 xyz
68 2780 0 -150 120 0 xyz
69 2780 0 -170 0 -80 xyz
70 2780 0 -170 0 -120 xyz
71 2780 0 -170 0 80 xyz
72 2780 0 -170 0 120 xyz
73 32523 4 -160 -100 0 zxy
74 32523 4 -160 100 0 zxy
75 32523 1 -180 0 -100 Yxz
76 32523 1 -180 0 100 Yxz
77 3707 0 -110 0 0 xyz
78 3713 71 -180 0 0 Zyx
79 3713 71 -100 0 0 Zyx
80 3649 71 120 0 0 Zyx
81 32062 4 130 -20 0 xyz
82 32062 4 130 20 0 xyz
83 4519 71 140 0 -20 xyz
84 4519 71 140 0 20 xyz
85 41239 71 140 0 0 zxy
86 41239 71 160 0 0 Yxz
87 2780 0 150 -80 0 xyz
88 2780 0 150 -120 0 xyz
89 2780 0 150 80 0 xyz
90 2780 0 150 120 0 xyz
91 2780 0 170 0 -80 xyz
92 2780 0 170 0 -120 xyz
93 2780 0 170 0 80 xyz
94 2780 0 170 0 120 xyz
95 32523 4 160 -100 0 zxy
96 32523 4 160 100 0 zxy
97 32523 1 180 0 -100 Yxz
98 32523 1 180 0 100 Yxz
99 3707 0 110 0 0 xyz
100 3713 71 180 0 0 Zyx
101 3713 71 100 0 0 Zyx
""")

steps = [
    step(PARTS, 1, 5, (0.3, 0.4, 1),  # 1
         "Hold a large motor upside down, red hub to the front. Push long blue pins halfway through both end holes of the narrow rib below. Press a grey 9L beam onto each side with holes 1 and 3, the long ends to the front.",
         "Hold en stor motor opp ned med det røde navet foran. Trykk en lang blå pinne halvveis gjennom det fremre og det bakre hullet i den smale ribben under. Trykk en grå 9L-bjelke på hver side med hull 1 og 3, de lange endene fremover.",
         "Держите большой мотор вверх дном, красной ступицей вперёд. Вставьте по длинному синему штифту до середины в переднее и заднее отверстие узкого ребра снизу. Наденьте с каждой стороны серую балку 9L отверстиями 1 и 3, длинными концами вперёд.",
         "Halte einen großen Motor kopfüber, die rote Nabe nach vorn. Schiebe je einen langen blauen Stift halb durch das vordere und das hintere Loch der schmalen Rippe unten. Drücke auf jede Seite einen grauen 9L-Balken mit Loch 1 und 3, die langen Enden nach vorn.",
         move=[([2], (-72, 0, 0)), ([3], (-72, 0, 0)), ([4], (-135.8, 0, 0)), ([5], (48, 0, 0))]),
    step(PARTS, 6, 10, (0.3, 0.4, 1),  # 2
         "Prepare the second large motor in the same way.",
         "Gjør den andre store motoren klar på samme måte.",
         "Так же подготовьте второй большой мотор.",
         "Bereite den zweiten großen Motor genauso vor.",
         show=range(6, 11),
         move=[([7], (-72, 0, 0)), ([8], (-72, 0, 0)), ([9], (-135.8, 0, 0)), ([10], (48, 0, 0))],
         apart=[(range(6, 11), (90, 0, 0))]),
    step(PARTS, 11, 15, (-0.5, -0.55, -0.87),  # 3
         "Build a runner on the table. Push black pins from above into holes 1 and 13 of a white 15L beam. Push black pins from below into holes 12 and 14.",
         "Bygg en mei på bordet. Trykk svarte pinner ovenfra inn i hull 1 og 13 på en hvit 15L-bjelke. Trykk svarte pinner nedenfra inn i hull 12 og 14.",
         "Соберите на столе полоз. Вставьте сверху чёрные штифты в отверстия 1 и 13 белой балки 15L. Вставьте снизу чёрные штифты в отверстия 12 и 14.",
         "Baue auf dem Tisch eine Kufe. Stecke von oben schwarze Stifte in Loch 1 und 13 eines weißen 15L-Balkens. Stecke von unten schwarze Stifte in Loch 12 und 14.",
         show=range(11, 16),
         move=[([11], (0, 0, 0)), ([12, 13], (0, -70, 0)), ([14, 15], (0, 90, 0))],
         arrows=[[[-60, 158, 280], [-60, 106, 280]], [[-60, 158, 320], [-60, 106, 320]]],
         drop=[3, 4]),
    step(PARTS, 16, 18, (-0.5, -0.55, -0.87),  # 4
         "Press the round hole of a grey block onto the rear pin, its cross hole to the rear. Press a red 3L beam onto pin 13 with its rear hole. Press a black 3L beam onto the two lower pins as a shoe.",
         "Trykk det runde hullet på en grå kloss på den bakerste pinnen, med krysshullet bakover. Trykk en rød 3L-bjelke på pinne 13 med det bakerste hullet. Trykk en svart 3L-bjelke på de to nederste pinnene som sko.",
         "Наденьте на задний штифт круглым отверстием серый блок, крестовое отверстие смотрит назад. Наденьте на штифт 13 задним отверстием красную балку 3L. Наденьте на два нижних штифта чёрную балку 3L как башмак.",
         "Drücke einen grauen Block mit dem runden Loch auf den hinteren Stift, das Kreuzloch nach hinten. Drücke einen roten 3L-Balken mit dem hinteren Loch auf Stift 13. Drücke einen schwarzen 3L-Balken als Schuh auf die beiden unteren Stifte.",
         show=range(11, 16),
         move=[([16], (0, -49.8, 0)), ([17], (0, -51.8, 0)), ([18], (0, 51.8, 0))]),
    step(PARTS, 19, 21, (-0.71, -0.55, -0.71),  # 5
         "Hold a second grey block over hole 3, turned the same way. Push a long blue pin from above through its round hole into hole 3, long end first. Push another through the red beam into hole 15.",
         "Hold en grå kloss til over hull 3, vendt samme vei. Trykk en lang blå pinne ovenfra gjennom det runde hullet og inn i hull 3, lang ende først. Trykk en til gjennom den røde bjelken og inn i hull 15.",
         "Держите второй серый блок над отверстием 3, повернув его так же. Вставьте сверху длинный синий штифт длинным концом через его круглое отверстие в отверстие 3. Ещё один вставьте через красную балку в отверстие 15.",
         "Halte einen zweiten grauen Block genauso gedreht über Loch 3. Schiebe einen langen blauen Stift mit dem langen Ende voran von oben durch sein rundes Loch in Loch 3. Schiebe einen weiteren durch den roten Balken in Loch 15.",
         show=range(11, 19),
         move=[([19], (0, -60, 0)), ([20, 21], (0, -135, 0))],
         arrows=[[[-60, 13, 100], [-60, 67, 100]]]),
    step(PARTS, 22, 26, (0.71, -0.55, -0.71),  # 6
         "Build a second runner in the same way. Start again with a white 15L beam and four black pins.",
         "Bygg en mei til på samme måte. Start igjen med en hvit 15L-bjelke og fire svarte pinner.",
         "Так же соберите второй полоз. Снова начните с белой балки 15L и четырёх чёрных штифтов.",
         "Baue eine zweite Kufe auf dieselbe Weise. Beginne wieder mit einem weißen 15L-Balken und vier schwarzen Stiften.",
         show=range(22, 27),
         move=[([22], (0, 0, 0)), ([23, 24], (0, -70, 0)), ([25, 26], (0, 90, 0))],
         apart=[(range(22, 27), (90, 0, 0))],
         arrows=[[[150, 158, 280], [150, 106, 280]], [[150, 158, 320], [150, 106, 320]]],
         drop=[3, 4]),
    step(PARTS, 27, 32, (0.71, -0.55, -0.71),  # 7
         "Add two grey blocks, a red 3L beam and the black shoe, as in steps 4 and 5. Push in the two long blue pins from above, long end first, into holes 3 and 15.",
         "Sett på to grå klosser, en rød 3L-bjelke og den svarte skoen, som i trinn 4 og 5. Trykk de to lange blå pinnene ovenfra, lang ende først, inn i hull 3 og 15.",
         "Добавьте два серых блока, красную балку 3L и чёрный башмак, как в шагах 4 и 5. Вставьте сверху два длинных синих штифта длинным концом в отверстия 3 и 15.",
         "Setze zwei graue Blöcke, einen roten 3L-Balken und den schwarzen Schuh auf, wie in Schritt 4 und 5. Schiebe die zwei langen blauen Stifte mit dem langen Ende voran von oben in Loch 3 und 15.",
         show=range(22, 27),
         move=[(range(27, 30), (0, -60, 0)), ([30], (0, 60, 0)), ([31, 32], (0, -135, 0))],
         apart=[(range(22, 33), (90, 0, 0))],
         arrows=[[[150, 13, 100], [150, 67, 100]]]),
    step(PARTS, 33, 32, (-0.5, -0.55, 0.87),  # 8
         "Set each motor on a runner from above. The grey blocks go up between the two grey beams, in front of the motor. Both motors now look the same.",
         "Sett hver motor ned på en mei. De grå klossene går opp mellom de to grå bjelkene, foran motoren. Begge motorene ser nå like ut.",
         "Поставьте каждый мотор сверху на полоз. Серые блоки входят между двумя серыми балками перед мотором. Теперь оба мотора одинаковы.",
         "Setze jeden Motor von oben auf eine Kufe. Die grauen Blöcke kommen zwischen die beiden grauen Balken vor dem Motor. Beide Motoren sehen jetzt gleich aus.",
         move=[(range(1, 6), (0, 0, 0)), (range(6, 11), (0, 0, 0)), (range(11, 22), (0, 110, 0)), (range(22, 33), (0, 110, 0))],
         apart=[([*range(6, 11), *range(22, 33)], (90, 0, 0))],
         arrows=[[[-60, 155, 60], [-60, 80, 60]], [[150, 155, 60], [150, 80, 60]]]),
    step(PARTS, 33, 38, (-0.5, -0.55, 0.87),  # 9
         "Left motor: push a 4L axle through hole 7 of both beams and the block. Push another through hole 9. Press a yellow half bush onto each axle end.",
         "Venstre motor: Skyv en 4L-aksel gjennom hull 7 på begge bjelkene og klossen. Skyv en til gjennom hull 9. Trykk en gul halvbøssing på hver akselende.",
         "Левый мотор: вставьте ось 4L через отверстие 7 обеих балок и блок. Вторую вставьте через отверстие 9. Наденьте на каждый конец осей жёлтую полувтулку.",
         "Linker Motor: Schiebe eine 4L-Achse durch Loch 7 beider Balken und den Block. Schiebe eine zweite durch Loch 9. Stecke auf jedes Achsende eine gelbe halbe Buchse.",
         move=[([33], (-103.4, 0, 0)), ([34], (48, 0, 0)), ([35], (-140.7, 0, 0)), ([36], (-103.4, 0, 0)), ([37], (48, 0, 0)), ([38], (-140.7, 0, 0))],
         apart=[([*range(6, 11), *range(22, 33)], (90, 0, 0))]),
    step(PARTS, 39, 44, (0.5, -0.55, 0.87),  # 10
         "Lock the blocks of the right motor in the same way.",
         "Lås klossene på høyre motor på samme måte.",
         "Так же закрепите блоки правого мотора.",
         "Sichere die Blöcke des rechten Motors genauso.",
         move=[([39], (103.4, 0, 0)), ([40], (-48, 0, 0)), ([41], (140.7, 0, 0)), ([42], (103.4, 0, 0)), ([43], (-48, 0, 0)), ([44], (140.7, 0, 0))],
         apart=[([*range(6, 11), *range(22, 33), *range(39, 45)], (90, 0, 0))]),
    step(PARTS, 45, 46, (0.5, -0.45, -0.87),  # 11
         "Take the right motor. Push two 12L axles from the right through the front and the rear hole of its fork at the back. On the right, one and a half hole lengths stick out.",
         "Ta den høyre motoren. Skyv to 12L-aksler fra høyre gjennom det fremre og det bakre hullet i gaffelen bak på motoren. Til høyre stikker halvannen hullengde ut.",
         "Возьмите правый мотор. Вставьте справа две оси 12L через переднее и заднее отверстие вилки в задней части мотора. Справа выступает полтора модуля.",
         "Nimm den rechten Motor. Schiebe von rechts zwei 12L-Achsen durch das vordere und das hintere Loch der Gabel hinten am Motor. Rechts stehen eineinhalb Lochlängen über.",
         show=[*range(6, 11), *range(22, 33), *range(39, 45)],
         move=[([45, 46], (255.5, 0, 0))]),
    step(PARTS, 47, 49, (-0.45, -0.75, -0.65),  # 12
         "From the left, slide a grey 3L beam onto both axles with its end holes. Slide on the gyro sensor, arrows up and socket to the front. Slide on a second grey 3L beam.",
         "Skyv en grå 3L-bjelke fra venstre på begge akslene med endehullene. Skyv på gyrosensoren med pilene opp og kontakten foran. Skyv på en grå 3L-bjelke til.",
         "Наденьте слева на обе оси серую балку 3L крайними отверстиями. Наденьте гироскоп стрелками вверх, гнездом вперёд. Наденьте вторую серую балку 3L.",
         "Schiebe von links einen grauen 3L-Balken mit den Endlöchern auf beide Achsen. Schiebe den Gyrosensor auf, Pfeile nach oben, Buchse nach vorn. Schiebe einen zweiten grauen 3L-Balken auf.",
         show=[*range(6, 11), *range(22, 33), *range(39, 47)],
         move=[([47], (-190, 0, 0)), ([48], (-275, 0, 0)), ([49], (-355, 0, 0))]),
    step(PARTS, 50, 49, (-0.6, -0.6, -0.7),  # 13
         "Slide the left motor onto both axles from the left. Push everything together until no gap is left. Both axles stick out equally far on the left and right.",
         "Skyv den venstre motoren på begge akslene fra venstre. Skyv alt sammen til det ikke er noe mellomrom igjen. Begge akslene stikker like langt ut til venstre og høyre.",
         "Наденьте слева на обе оси левый мотор. Сдвиньте всё вместе, чтобы не осталось зазоров. Обе оси выступают слева и справа одинаково.",
         "Schiebe von links den linken Motor auf beide Achsen. Schiebe alles zusammen, bis keine Lücke bleibt. Beide Achsen stehen links und rechts gleich weit über.",
         move=[([*range(1, 6), *range(11, 22), *range(33, 39)], (-170, 0, 0))]),
    step(PARTS, 50, 53, (0.5, -0.35, -0.87),  # 14
         "Push a grey bush onto all four axle ends, tight against the motors. Lift the model by the sensor: the motors must not move apart.",
         "Trykk en grå bøssing på alle fire akselendene, tett inntil motorene. Løft modellen etter sensoren: motorene skal ikke gli fra hverandre.",
         "Наденьте на все четыре конца осей по серой втулке вплотную к моторам. Поднимите модель за датчик: моторы не должны расходиться.",
         "Stecke auf alle vier Achsenden eine graue Buchse dicht an die Motoren. Hebe das Modell am Sensor an: Die Motoren dürfen nicht auseinandergehen.",
         move=[([50], (-57.5, 0, 0)), ([51], (-57.5, 0, 0)), ([52], (57.5, 0, 0)), ([53], (57.5, 0, 0))]),
    step(PARTS, 54, 54, (0.3, -0.45, -0.95),  # 15
         "Fit the battery in the EV3. Plug a 25 cm cable into port B and another into port C. Later there is no room for your fingers there.",
         "Sett batteriet i EV3-klossen. Koble en kabel på 25 cm til port B og en til port C. Senere er det ikke plass til fingrene der.",
         "Вставьте батарею в блок EV3. Подключите один кабель 25 см к порту B, второй к порту C. Позже пальцы туда не пролезут.",
         "Setze den Akku oder die Batterien in den EV3-Stein. Stecke ein 25-cm-Kabel in Anschluss B und eines in Anschluss C. Später ist dort kein Platz mehr für die Finger.",
         show=[54],
         move=[([54], (0, 0, 0))],
         arrows=[[[60, -120, 0], [36, -45, 40], [29, -10, 79]], [[32, -120, 0], [8, -45, 40], [1, -10, 79]]]),
    step(PARTS, 55, 54, (0.5, -0.55, -0.87),  # 16
         "Turn ports A–D towards the motors and press the EV3 onto the four blue pins until it sits flat. For a new battery, unplug the cables at the motors and at the sensor. Pull the EV3 straight up.",
         "Vend port A–D mot motorene og trykk EV3-klossen ned på de fire blå pinnene til den ligger flatt. Når du skal bytte batteri, trekker du kablene ut av motorene og sensoren. Dra EV3-klossen rett opp.",
         "Поверните порты A–D к моторам и наденьте блок EV3 на четыре синих штифта до упора. Чтобы сменить батарею, отсоедините кабели от моторов и датчика. Снимите блок EV3 прямо вверх.",
         "Drehe die Anschlüsse A–D zu den Motoren und drücke den EV3-Stein auf die vier blauen Stifte, bis er flach sitzt. Zum Batteriewechsel ziehst du die Kabel aus den Motoren und dem Sensor. Ziehe den EV3-Stein gerade nach oben ab.",
         move=[([54], (0, -66, 0))],
         drop=[2]),
    step(PARTS, 55, 54, (0.45, -0.9, -1),  # 17
         "Run the cable from port B to the rear over the left motor and plug it into the motor. Keep it above the motor, away from the red hub.",
         "Før kabelen fra port B bakover over venstre motor og koble den til motoren. Hold den over motoren, unna det røde navet.",
         "Проведите кабель от порта B назад над левым мотором и подключите его к мотору. Держите его над мотором, подальше от красной ступицы.",
         "Führe das Kabel von Anschluss B über den linken Motor nach hinten und stecke es in den Motor. Halte es über dem Motor, weg von der roten Nabe.",
         move=[([1, 54], (0, 0, 0))],
         arrows=[[[29, -10, 79], [27, -50, 58], [5, -105, 30], [-40, -110, -20], [-60, -85, -140], [-60, -30, -255], [-60, 22, -280], [-60, 42, -247]]]),
    step(PARTS, 55, 54, (0.25, -1.1, -0.65),  # 18
         "Run the cable from port C over the right motor in the same way.",
         "Før kabelen fra port C over høyre motor på samme måte.",
         "Так же проведите кабель от порта C над правым мотором.",
         "Führe das Kabel von Anschluss C genauso über den rechten Motor.",
         move=[([6, 54], (0, 0, 0))],
         arrows=[[[1, -10, 79], [3, -45, 50], [25, -95, 10], [55, -105, -40], [60, -85, -140], [60, -50, -245], [60, 15, -300], [60, 42, -249]]]),
    step(PARTS, 55, 56, (1, -0.6, 0.45),  # 19
         "On the right side of the EV3, find the upright row of three holes at the front. Push long blue pins, short end first, into its top and bottom hole.",
         "Finn den loddrette raden med tre hull foran på høyre side av EV3-klossen. Trykk lange blå pinner, kort ende først, inn i det øverste og det nederste hullet.",
         "Найдите спереди на правой стороне блока EV3 вертикальный ряд из трёх отверстий. Вставьте в верхнее и нижнее отверстие длинные синие штифты коротким концом.",
         "Suche vorn an der rechten Seite des EV3-Steins die senkrechte Reihe mit drei Löchern. Stecke lange blaue Stifte mit dem kurzen Ende voran ins oberste und unterste Loch.",
         move=[([55, 56], (65, 0, 0)), ([54], (0, 0, 0))]),
    step(PARTS, 57, 57, (1, -0.6, 0.45),  # 20
         "Run the 35 cm cable from the gyro sensor between the two pins and into port 2. Pull the spare cable through to the front of the EV3. Press a grey 3L beam onto the pins as a clip.",
         "Før kabelen på 35 cm fra gyrosensoren mellom de to pinnene og inn i port 2. Trekk den overflødige kabelen gjennom til forsiden av EV3-klossen. Trykk en grå 3L-bjelke på pinnene som klemme.",
         "Проведите кабель 35 см от гироскопа между двумя штифтами к порту 2. Вытяните лишний кабель вперёд, к передней стороне блока EV3. Наденьте на штифты серую балку 3L как зажим.",
         "Führe das 35-cm-Kabel vom Gyrosensor zwischen den beiden Stiften zu Anschluss 2. Ziehe das übrige Kabel nach vorn vor den EV3-Stein durch. Drücke einen grauen 3L-Balken als Klemme auf die Stifte.",
         move=[([57], (80, 0, 0)), ([48, 54], (0, 0, 0))],
         arrows=[[[0, -50, -125], [10, -60, -60], [60, -90, 30], [103, -60, 120], [108, -20, 220], [106, -20, 300], [100, -15, 370], [60, -45, 420], [25, -40, 400], [19, -10, 362]]]),
    step(PARTS, 58, 62, (-1, -0.4, 0.6),  # 21
         "Build a paddle wheel on the table. Push red 2L axles into two opposite cross holes next to the middle of a 40-tooth gear and grey 3L axles into the other two. On one side of the gear all four end flush.",
         "Bygg et skovlhjul på bordet. Trykk røde 2L-aksler inn i to motstående krysshull nær midten på et tannhjul med 40 tenner, og grå 3L-aksler inn i de to andre. Alle fire er i flukt på den ene siden av tannhjulet.",
         "Соберите на столе лопастное колесо. Вставьте красные оси 2L в два противоположных крестовых отверстия рядом с центром шестерни на 40 зубьев, а серые оси 3L в два других. С одной стороны шестерни все четыре оси заподлицо.",
         "Baue auf dem Tisch ein Schaufelrad. Schiebe rote 2L-Achsen in zwei gegenüberliegende Kreuzlöcher neben der Mitte eines 40er-Zahnrads und graue 3L-Achsen in die beiden anderen. Alle vier enden auf einer Seite des Zahnrads bündig.",
         show=range(58, 63),
         move=[([59], (-48, 0, 0)), ([60], (-48, 0, 0)), ([61], (-49.2, 0, 0)), ([62], (-49.2, 0, 0))]),
    step(PARTS, 63, 64, (-0.65, -0.45, 1),  # 22
         "Slide a grey 13L beam onto the red axles with the two holes next to its middle. Slide a second one onto the grey axles, crosswise over the first. The middle holes of both beams and the gear line up.",
         "Skyv en grå 13L-bjelke på de røde akslene med de to hullene ved siden av midten. Skyv en til på de grå akslene, på tvers over den første. Midthullene i begge bjelkene og tannhjulet ligger på linje.",
         "Наденьте серую балку 13L на красные оси двумя отверстиями рядом со средним. Вторую наденьте на серые оси поперёк первой. Средние отверстия обеих балок и шестерни совпадают.",
         "Schiebe einen grauen 13L-Balken mit den beiden Löchern neben seiner Mitte auf die roten Achsen. Schiebe einen zweiten quer darüber auf die grauen Achsen. Die mittleren Löcher beider Balken und des Zahnrads fluchten.",
         show=range(58, 63),
         move=[([63], (-70, 0, 0)), ([64], (-150, 0, 0))]),
    step(PARTS, 65, 72, (-1, -0.4, 0.6),  # 23
         "Push black pins from the outside into all four arms: into the last hole and the third hole from the end.",
         "Trykk svarte pinner utenfra inn i alle fire armene: i det siste hullet og det tredje hullet fra enden.",
         "Вставьте снаружи чёрные штифты во все четыре плеча: в крайнее отверстие и в третье от конца.",
         "Stecke von außen schwarze Stifte in alle vier Arme: in das letzte Loch und in das dritte Loch vom Ende.",
         show=range(58, 65),
         move=[([65], (-50, 0, 0)), ([66], (-50, 0, 0)), ([67], (-50, 0, 0)), ([68], (-50, 0, 0)), ([69], (-50, 0, 0)), ([70], (-50, 0, 0)), ([71], (-50, 0, 0)), ([72], (-50, 0, 0))]),
    step(PARTS, 73, 76, (-1, -0.4, 0.6),  # 24
         "Press red 3L beams onto the beam next to the gear. Press blue 3L beams onto the outer beam. These are the feet.",
         "Trykk røde 3L-bjelker på bjelken nærmest tannhjulet. Trykk blå 3L-bjelker på den ytre bjelken. Dette er føttene.",
         "Наденьте красные балки 3L на балку рядом с шестернёй. Наденьте синие балки 3L на наружную балку. Это ступни.",
         "Drücke rote 3L-Balken auf den Balken neben dem Zahnrad. Drücke blaue 3L-Balken auf den äußeren Balken. Das sind die Füße.",
         show=range(58, 73),
         move=[([73], (-51.8, 0, 0)), ([74], (-51.8, 0, 0)), ([75], (-51.8, 0, 0)), ([76], (-51.8, 0, 0))]),
    step(PARTS, 77, 79, (-0.65, -0.45, 1),  # 25
         "Push a grey bush onto an 8L axle until it is flush with one end. Push the axle from the outside through both beams and the gear. Slide a second grey bush on, tight against the gear: three hole lengths of the axle stick out.",
         "Trykk en grå bøssing på en 8L-aksel til den er i flukt med den ene enden. Skyv akselen utenfra gjennom begge bjelkene og tannhjulet. Skyv på en grå bøssing til, tett inntil tannhjulet: tre hullengder av akselen stikker ut.",
         "Наденьте серую втулку на ось 8L вровень с её концом. Вставьте ось снаружи через обе балки и шестерню. Наденьте вторую серую втулку вплотную к шестерне: ось выступает на три модуля.",
         "Stecke eine graue Buchse bündig auf das Ende einer 8L-Achse. Schiebe die Achse von außen durch beide Balken und das Zahnrad. Schiebe eine zweite graue Buchse dicht an das Zahnrad: Drei Lochlängen der Achse stehen über.",
         show=range(58, 77),
         move=[([77, 78], (-165, 0, 0)), ([79], (115, 0, 0))],
         arrows=[[[4, 0, 0], [-66, 0, 0]]],
         drop=[2]),
    step(PARTS, 80, 86, (0.65, -0.45, 1),  # 26
         "Build a second wheel in the same way. Start with the gear, the four short axles and the two crossed beams.",
         "Bygg et hjul til på samme måte. Start med tannhjulet, de fire korte akslene og de to kryssede bjelkene.",
         "Так же соберите второе колесо. Начните с шестерни, четырёх коротких осей и двух скрещённых балок.",
         "Baue ein zweites Rad auf dieselbe Weise. Beginne mit dem Zahnrad, den vier kurzen Achsen und den zwei gekreuzten Balken.",
         show=range(80, 87),
         move=[([81, 82], (70, 0, 0)), ([83, 84], (80, 0, 0)), ([85], (160, 0, 0)), ([86], (245, 0, 0)), ([80], (-48, 0, 0))]),
    step(PARTS, 87, 94, (1, -0.4, 0.6),  # 27
         "Push the eight black pins from the outside into the four arms.",
         "Trykk de åtte svarte pinnene utenfra inn i de fire armene.",
         "Вставьте снаружи восемь чёрных штифтов в четыре плеча.",
         "Stecke von außen die acht schwarzen Stifte in die vier Arme.",
         show=range(80, 87),
         move=[([87], (50, 0, 0)), ([88], (50, 0, 0)), ([89], (50, 0, 0)), ([90], (50, 0, 0)), ([91], (50, 0, 0)), ([92], (50, 0, 0)), ([93], (50, 0, 0)), ([94], (50, 0, 0))]),
    step(PARTS, 95, 101, (0.65, -0.45, 1),  # 28
         "Press on the two red and two blue feet. Push the 8L axle with its bush through the middle. Slide the second bush on, tight against the gear.",
         "Trykk på de to røde og de to blå føttene. Skyv 8L-akselen med bøssingen gjennom midten. Skyv på den andre bøssingen, tett inntil tannhjulet.",
         "Наденьте две красные и две синие ступни. Вставьте ось 8L с втулкой через середину. Наденьте вторую втулку вплотную к шестерне.",
         "Drücke die zwei roten und zwei blauen Füße auf. Schiebe die 8L-Achse mit ihrer Buchse durch die Mitte. Schiebe die zweite Buchse dicht an das Zahnrad.",
         show=range(80, 95),
         move=[(range(95, 99), (45, 0, 0)), ([99, 100], (165, 0, 0)), ([101], (-115, 0, 0))],
         arrows=[[[-4, 0, 0], [66, 0, 0]]],
         drop=[9]),
    step(PARTS, 102, 101, (0.71, -0.55, 0.71),  # 29
         "Lift the model. Push the long axle of each wheel into a red motor hub from the outside, up to the grey bush. Turn the wheels so that all red feet stand straight up and down.",
         "Løft modellen. Skyv den lange akselen på hvert hjul utenfra inn i et rødt motornav, helt til den grå bøssingen. Vri hjulene så alle de røde føttene står rett opp og ned.",
         "Поднимите модель. Вставьте снаружи длинную ось каждого колеса в красную ступицу мотора до серой втулки. Поверните колёса так, чтобы все красные ступни стояли вертикально.",
         "Hebe das Modell an. Schiebe die lange Achse jedes Rades von außen bis zur grauen Buchse in eine rote Motornabe. Drehe die Räder so, dass alle roten Füße senkrecht stehen.",
         move=[(range(58, 80), (-130, 0, 0)), (range(80, 102), (130, 0, 0))]),
    step(PARTS, 102, 101, (1, -0.55, -0.35),  # 30
         "Turn both wheels slowly by hand: no foot may touch a beam or a cable. Set all red feet upright before each start. After a few minutes of walking, check the four short axles in each gear and push them in again.",
         "Drei begge hjulene sakte for hånd: ingen fot skal berøre en bjelke eller en kabel. Sett alle de røde føttene loddrett før hver start. Etter noen minutter sjekker du de fire korte akslene i hvert tannhjul og trykker dem inn igjen.",
         "Медленно поверните оба колеса рукой: ни одна ступня не должна касаться балки или кабеля. Перед каждым запуском ставьте все красные ступни вертикально. Через несколько минут ходьбы проверьте четыре короткие оси в каждой шестерне и вдавите их обратно.",
         "Drehe beide Räder langsam von Hand: Kein Fuß darf einen Balken oder ein Kabel berühren. Stelle vor jedem Start alle roten Füße senkrecht. Prüfe nach einigen Minuten Laufen die vier kurzen Achsen in jedem Zahnrad und drücke sie wieder hinein.",
         move=[(range(58, 102), (0, 0, 0))],
         arrows=[[[160, -105, -110], [160, -158, 0], [160, -105, 110]]]),
]

cables = "2 × 25 cm, 1 × 35 cm"
notes = [
    ("You need the sets 45544 and 45560, no extra parts.",
     "Du trenger settene 45544 og 45560, ingen ekstra deler.",
     "Нужны наборы 45544 и 45560, других деталей не требуется.",
     "Du brauchst die Sets 45544 und 45560, keine weiteren Teile."),
    ("Fit the battery in the EV3 first. The rechargeable pack and the plain cover both fit.",
     "Sett batteriet i EV3-klossen først. Både det oppladbare batteriet og det vanlige dekselet passer.",
     "Сначала вставьте батарею в блок EV3. Подходят и аккумулятор, и обычная крышка.",
     "Setze zuerst den Akku oder die Batterien in den EV3-Stein. Akku und normale Abdeckung passen beide."),
    ("The EV3 is at the front, the gyro sensor at the rear. Left and right are as seen from the rear. Count all holes from the rear.",
     "EV3-klossen er foran, gyrosensoren bak. Venstre og høyre er sett bakfra. Tell alle hull bakfra.",
     "Блок EV3 спереди, гироскоп сзади. Лево и право указаны при взгляде сзади. Все отверстия считайте сзади.",
     "Der EV3-Stein ist vorn, der Gyrosensor hinten. Links und rechts gelten von hinten gesehen. Zähle alle Löcher von hinten."),
    ("Positive speed on B and C walks backwards. Use negative speed to walk forwards.",
     "Positiv fart på B og C går bakover. Bruk negativ fart for å gå fremover.",
     "Положительная скорость на B и C ведёт назад. Для движения вперёд задайте отрицательную скорость.",
     "Positive Geschwindigkeit an B und C läuft rückwärts. Nimm negative Geschwindigkeit, um vorwärts zu laufen."),
    ("The motors and the black shoes slide on the floor and can scratch it. Use a smooth surface that may get scratches.",
     "Motorene og de svarte skoene glir på gulvet og kan ripe det opp. Bruk et glatt underlag som tåler riper.",
     "Моторы и чёрные башмаки скользят по полу и могут его поцарапать. Возьмите гладкую поверхность, которую не жалко.",
     "Die Motoren und die schwarzen Schuhe rutschen über den Boden und können ihn zerkratzen. Nimm eine glatte Unterlage, die Kratzer haben darf."),
    ("The left motor blocks the USB port. Send programs by Bluetooth, or lift the EV3 off to plug in the USB cable.",
     "Venstre motor sperrer USB-porten. Send programmer med Bluetooth, eller løft EV3-klossen av for å sette i USB-kabelen.",
     "Левый мотор закрывает порт USB. Передавайте программы по Bluetooth или снимите блок EV3, чтобы подключить кабель USB.",
     "Der linke Motor versperrt den USB-Anschluss. Sende Programme über Bluetooth oder nimm den EV3-Stein ab, um das USB-Kabel anzuschließen."),
]

if __name__ == "__main__":
    build(__file__, "Paddle Skiff", steps, cables, notes, cover=[0.85, -0.64, 1], front=[0.12, -0.2, 1], back=[-0.12, -0.2, -1], underside=[0.24, 1, 0.16])
