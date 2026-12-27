"""Open Differential, a teaching chassis of our own. 20 LDU per hole, +Z to the nose and +Y down."""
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
8 3713 71 -60 0 0 zyX
9 3713 71 60 0 0 Zyx
10 32269 0 0 0 40 0.987688341 -0.156434465 0 0.156434465 0.987688341 0 0 0 1
11 4519 71 0 0 60 0 -0.156434465 -0.987688341 0 0.987688341 -0.156434465 1 0 0
12 2780 0 -20 0 70 zyX
13 2780 0 20 0 70 zyX
14 99455 15 0 0 70 xyz
15 6558 1 -60 0 -40 XyZ
16 6558 1 -60 0 40 XyZ
17 6558 1 60 0 -40 xyz
18 6558 1 60 0 40 xyz
19 64179 71 0 -200 0 xyz
20 2780 0 -50 -200 -40 xyz
21 2780 0 -50 -200 40 xyz
22 2780 0 50 -200 -40 xyz
23 2780 0 50 -200 40 xyz
24 32525 71 -60 -100 -40 zxy
25 32525 71 -60 -100 40 zxy
26 32525 71 60 -100 -40 zxy
27 32525 71 60 -100 40 zxy
28 32316 71 -80 0 0 Yxz
29 32316 71 80 0 0 Yxz
30 3713 71 -100 0 0 zyX
31 3713 71 -120 0 0 zyX
32 3713 71 100 0 0 Zyx
33 3713 71 120 0 0 Zyx
34 2780 0 -70 -100 -40 xyz
35 2780 0 -70 -160 40 xyz
36 2780 0 70 -100 -40 xyz
37 2780 0 70 -160 40 xyz
38 32524 71 -80 -136 8 0 1 0 -0.8 0 -0.6 -0.6 0 0.8
39 32524 71 80 -136 8 0 1 0 -0.8 0 -0.6 -0.6 0 0.8
40 56908 71 -150 0 0 zyX
41 41897 0 -150 0 0 zyX
42 56908 71 150 0 0 Zyx
43 41897 0 150 0 0 Zyx
44 3713 71 -180 0 0 zyX
45 3713 71 180 0 0 Zyx
46 2780 0 -40 -210 -60 yXz
47 2780 0 -40 -210 60 yXz
48 2780 0 40 -210 -60 yXz
49 2780 0 40 -210 60 yXz
50 32278 15 -40 -220 80 xyz
51 32278 15 40 -220 80 xyz
52 2780 0 -40 -210 160 yXz
53 2780 0 -40 -210 220 yXz
54 2780 0 40 -210 160 yXz
55 2780 0 40 -210 220 yXz
56 40490 71 -40 -200 240 xyz
57 40490 71 40 -200 240 xyz
58 2780 0 -40 -210 320 yXz
59 2780 0 40 -210 320 yXz
60 32316 71 0 -220 320 Zyx
61 32316 71 0 -220 280 Zyx
62 6558 1 -40 -220 280 yXz
63 6558 1 40 -220 280 yXz
64 95658 15 0 -140 460 Yxz
65 3707 0 0 -170 280 yXz
66 3713 71 0 -100 280 xzY
67 3713 71 0 -140 280 xzY
68 3707 0 0 -170 320 yXz
69 3713 71 0 -100 320 xzY
70 3713 71 0 -140 320 xzY
71 3713 71 0 -180 280 xzY
72 3713 71 0 -200 280 xzY
73 3713 71 0 -180 320 xzY
74 3713 71 0 -200 320 xzY
75 3713 71 0 -240 280 xzY
76 3713 71 0 -240 320 xzY
77 2780 0 -40 -230 40 yXz
78 2780 0 40 -230 40 yXz
79 32524 71 0 -240 40 Zyx
80 32523 4 -40 -240 280 Zyx
81 32523 4 40 -240 280 Zyx
82 2780 0 -20 -250 40 yXz
83 2780 0 20 -250 40 yXz
84 2780 0 -20 -250 280 yXz
85 2780 0 20 -250 280 yXz
86 32316 71 0 20 420 Zyx
87 32316 71 0 20 460 Zyx
88 43093 1 -40 10 420 Yxz
89 43093 1 0 10 420 Yxz
90 43093 1 40 10 420 Yxz
91 43093 1 -40 10 460 Yxz
92 43093 1 40 10 460 Yxz
93 32184 0 -40 0 440 yzx
94 32184 0 0 0 440 yzx
95 32184 0 40 0 440 yzx
96 3708 0 0 -70 460 yXz
97 3713 71 0 40 460 xzY
98 3713 71 0 -20 460 xzY
99 3713 71 0 -40 460 xzY
100 3713 71 0 -60 460 xzY
101 3713 71 0 -80 460 xzY
102 3713 71 0 -100 460 xzY
103 3708 0 0 0 440 xyz
104 3713 71 -60 0 440 zyX
105 3713 71 60 0 440 Zyx
106 56908 71 -90 0 440 zyX
107 41897 0 -90 0 440 zyX
108 56908 71 90 0 440 Zyx
109 41897 0 90 0 440 Zyx
110 32123b 14 -115 0 440 zyX
111 32123b 14 115 0 440 Zyx
112 3713 71 0 -180 460 xzY
113 95646 15 0 -340 160 xyz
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
    step(PARTS, 6, 9, (0.95, -0.85, -0.95),  # 4
         "Hold the frame up while you push a 9L axle from each side through the middle hole into its side gear. Slide a grey bush onto each axle, close to the frame.",
         "Hold rammen oppe mens du skyver en 9L-aksel inn fra hver side, gjennom midthullet og inn i sidehjulet. Skyv en grå bøssing på hver aksel, helt inntil rammen.",
         "Держите рамку на весу и вставьте с каждой стороны ось 9L через среднее отверстие в боковую шестерню. Наденьте на каждую ось серую втулку вплотную к рамке.",
         "Halte den Rahmen hoch und schiebe von jeder Seite eine 9L-Achse durch das mittlere Loch in ihr seitliches Zahnrad. Stecke auf jede Achse eine graue Buchse bis an den Rahmen.",
         move=[([6], (-83.3, 0, 0)), ([7], (83.3, 0, 0)), ([8], (-250.8, 0, 0)), ([9], (250.8, 0, 0))]),
    step(PARTS, 10, 10, (0.65, -0.75, 1),  # 5
         "Put the 20-tooth gear into the front of the frame. Its teeth must mesh with the ring.",
         "Sett tannhjulet med 20 tenner foran i rammen. Tennene skal gripe i tannkransen.",
         "Поставьте шестерню на 20 зубьев в переднюю часть рамки. Её зубья должны войти в зацепление с венцом.",
         "Setze das Zahnrad mit 20 Zähnen vorn in den Rahmen. Seine Zähne müssen in den Zahnkranz greifen.",
         move=[([10], (0, -85, 0))],
         arrows=[[[-0.0, -59.2, 37.2], [-0.0, -9.9, 37.2]]]),
    step(PARTS, 11, 13, (0.65, -0.75, 1),  # 6
         "Push a grey 3L axle from the front through the frame into the gear. Put a black pin on each side of it. Turn the gear one full turn: it must run without catching.",
         "Skyv en grå 3L-aksel forfra gjennom rammen og inn i tannhjulet. Sett en svart pinne på hver side av den. Drei tannhjulet en hel runde: det skal gå uten å hake seg opp.",
         "Вставьте серую ось 3L спереди через рамку в шестерню. Вставьте по чёрному штифту с каждой стороны от неё. Поверните шестерню на полный оборот: она должна вращаться без заеданий.",
         "Schiebe eine graue 3L-Achse von vorn durch den Rahmen in das Zahnrad. Stecke auf jede Seite daneben einen schwarzen Stift. Drehe das Zahnrad eine ganze Umdrehung: Es darf nicht haken.",
         move=[([11], (0, 0, 71.4)), ([12], (0, 0, 50)), ([13], (0, 0, 50))]),
    step(PARTS, 14, 14, (0.87, -0.55, 0.5),  # 7
         "Turn the red output of the medium motor until the axle fits. Push the motor onto the axle and both pins. The cable socket points to the front, the two tabs with three holes point down.",
         "Drei den røde utgangen på den mellomstore motoren til akselen passer. Skyv motoren på akselen og begge pinnene. Kabelkontakten peker fremover, de to flikene med tre hull peker ned.",
         "Поворачивайте красный выход среднего мотора, пока ось не подойдёт. Наденьте мотор на ось и оба штифта. Гнездо кабеля смотрит вперёд, два выступа с тремя отверстиями смотрят вниз.",
         "Drehe den roten Abtrieb des mittleren Motors, bis die Achse passt. Schiebe den Motor auf die Achse und beide Stifte. Die Kabelbuchse zeigt nach vorn, die beiden Laschen mit drei Löchern zeigen nach unten.",
         move=[([14], (0, 0, 64.1))]),
    step(PARTS, 15, 18, (0.71, -0.85, 0.71),  # 8
         "Push the short ends of four long blue pins into the long sides of the frame. Use the first and the last side hole.",
         "Trykk de korte endene av fire lange blå pinner inn i langsidene på rammen. Bruk det første og det siste sidehullet.",
         "Вставьте короткие концы четырёх длинных синих штифтов в длинные стороны рамки. Используйте первое и последнее боковое отверстие.",
         "Stecke die kurzen Enden von vier langen blauen Stiften in die langen Seiten des Rahmens. Nimm das erste und das letzte Seitenloch.",
         move=[([15], (-52, 0, 0)), ([16], (-52, 0, 0)), ([17], (52, 0, 0)), ([18], (52, 0, 0))]),
    step(PARTS, 19, 23, (-0.87, -0.55, -0.5),  # 9
         "On the table, take a second 5 × 7 frame. Push four black pins into its long sides, in the first and the last side hole.",
         "Ta en ny 5 × 7-ramme på bordet. Trykk fire svarte pinner inn i langsidene, i det første og det siste sidehullet.",
         "Возьмите на столе вторую рамку 5 × 7. Вставьте четыре чёрных штифта в её длинные стороны, в первое и последнее боковое отверстие.",
         "Nimm auf dem Tisch einen zweiten 5 × 7-Rahmen. Stecke vier schwarze Stifte in seine langen Seiten, in das erste und das letzte Seitenloch.",
         show=range(19, 24),
         move=[([20], (-50, 0, 0)), ([21], (-50, 0, 0)), ([22], (50, 0, 0)), ([23], (50, 0, 0))],
         drop=[2, 4]),
    step(PARTS, 24, 25, (-0.5, -0.35, -0.87),  # 10
         "Press the end holes of two grey 11L beams onto the two pins on the left. The beams hang straight down.",
         "Trykk endehullet på to grå 11L-bjelker på de to pinnene til venstre. Bjelkene henger rett ned.",
         "Наденьте две серые балки 11L крайними отверстиями на два левых штифта. Балки направлены прямо вниз.",
         "Drücke zwei graue 11L-Balken mit dem Endloch auf die beiden Stifte links. Die Balken hängen gerade nach unten.",
         show=range(19, 24),
         move=[([24], (-66, 0, 0)), ([25], (-66, 0, 0))]),
    step(PARTS, 26, 25, (-0.71, -0.85, -0.71),  # 11
         "Bring this unit in from the left. Press the lowest holes of the two beams onto the blue pins. The upper frame stands above the differential.",
         "Før denne enheten inn fra venstre. Trykk de nederste hullene i de to bjelkene på de blå pinnene. Den øvre rammen står over differensialen.",
         "Подведите этот узел слева. Наденьте нижние отверстия двух балок на синие штифты. Верхняя рамка стоит над дифференциалом.",
         "Führe diese Einheit von links heran. Drücke die untersten Löcher der beiden Balken auf die blauen Stifte. Der obere Rahmen steht über dem Differenzial.",
         move=[(range(19, 26), (-86, 0, 0))]),
    step(PARTS, 26, 27, (0.71, -0.55, -0.71),  # 12
         "Press two more grey 11L beams on from the right. The lowest holes go onto the blue pins, the top holes onto the black pins.",
         "Trykk på to grå 11L-bjelker til fra høyre. De nederste hullene går på de blå pinnene, de øverste på de svarte.",
         "Наденьте справа ещё две серые балки 11L. Нижние отверстия садятся на синие штифты, верхние на чёрные.",
         "Drücke von rechts zwei weitere graue 11L-Balken auf. Die untersten Löcher kommen auf die blauen Stifte, die obersten auf die schwarzen.",
         move=[([26], (86, 0, 0)), ([27], (86, 0, 0))]),
    step(PARTS, 28, 33, (0.71, -0.55, -0.71),  # 13
         "Slide a grey 5L beam onto each rear axle with its middle hole. Press its end holes onto the blue pins. Slide two more grey bushes onto each axle.",
         "Skyv midthullet i en grå 5L-bjelke på hver bakaksel. Trykk endehullene på de blå pinnene. Skyv to grå bøssinger til på hver aksel.",
         "Наденьте на каждую заднюю ось серую балку 5L средним отверстием. Крайние отверстия наденьте на синие штифты. Наденьте на каждую ось ещё две серые втулки.",
         "Schiebe auf jede Hinterachse einen grauen 5L-Balken mit dem mittleren Loch. Drücke die Endlöcher auf die blauen Stifte. Stecke auf jede Achse zwei weitere graue Buchsen.",
         move=[([28], (-155.3, 0, 0)), ([29], (155.3, 0, 0)), ([30, 31], (-185.3, 0, 0)), ([32, 33], (185.3, 0, 0))]),
    step(PARTS, 34, 37, (0.5, -0.85, -0.87),  # 14
         "Count the holes of the posts from the top. Push black pins from the outside into hole 6 of each rear post and hole 3 of each front post.",
         "Tell hullene i stolpene ovenfra. Trykk svarte pinner utenfra inn i hull 6 på hver bakre stolpe og hull 3 på hver fremre stolpe.",
         "Считайте отверстия стоек сверху. Вставьте снаружи чёрные штифты в отверстие 6 каждой задней стойки и в отверстие 3 каждой передней.",
         "Zähle die Löcher der Pfosten von oben. Stecke von außen schwarze Stifte in Loch 6 jedes hinteren Pfostens und in Loch 3 jedes vorderen.",
         move=[([34], (-50, 0, 0)), ([35], (-50, 0, 0)), ([36], (50, 0, 0)), ([37], (50, 0, 0))]),
    step(PARTS, 38, 39, (0.5, -0.85, -0.87),  # 15
         "Press a grey 7L beam onto the two pins on each side. Its end hole goes onto the rear pin and its hole 6 onto the front pin. The beam leans forward.",
         "Trykk en grå 7L-bjelke på de to pinnene på hver side. Endehullet går på den bakre pinnen og hull 6 på den fremre. Bjelken heller fremover.",
         "Наденьте с каждой стороны серую балку 7L на два штифта. Крайнее отверстие садится на задний штифт, отверстие 6 на передний. Балка наклонена вперёд.",
         "Drücke auf jeder Seite einen grauen 7L-Balken auf die beiden Stifte. Das Endloch kommt auf den hinteren Stift, Loch 6 auf den vorderen. Der Balken neigt sich nach vorn.",
         move=[([38], (-90, 0, 0)), ([39], (90, 0, 0))]),
    step(PARTS, 40, 45, (0.71, -0.55, 0.71),  # 16
         "Put the tyres on the rims and slide on both rear wheels, deep side out. Lock each one with a grey bush. Turn one wheel by hand: the other turns the opposite way.",
         "Sett dekkene på felgene og skyv på begge bakhjulene med den dype siden ut. Lås hvert hjul med en grå bøssing. Drei ett hjul for hånd: det andre går motsatt vei.",
         "Наденьте шины на диски, а оба задних колеса на оси глубокой стороной наружу. Закрепите каждое серой втулкой. Поверните одно колесо рукой: другое вращается в обратную сторону.",
         "Ziehe die Reifen auf die Felgen und schiebe beide Hinterräder mit der tiefen Seite nach außen auf. Sichere jedes mit einer grauen Buchse. Drehe ein Rad von Hand: Das andere dreht sich in die Gegenrichtung.",
         move=[([40, 41], (-115.5, 0, 0)), ([42, 43], (115.5, 0, 0)), ([44], (-243.5, 0, 0)), ([45], (243.5, 0, 0))],
         drop=[1, 3],
         arrows=[[[-411.5, 0, 0], [-345, 0, 0]], [[411.5, 0, 0], [305, 0, 0]]]),
    step(PARTS, 46, 51, (0.71, -0.55, 0.71),  # 17
         "Stand four black pins in the corners of the upper frame. Press a white 15L beam onto each side with holes 1 and 7, counted from the rear. The long ends point forward.",
         "Sett fire svarte pinner i hjørnene på den øvre rammen. Trykk en hvit 15L-bjelke på hver side med hull 1 og 7, talt bakfra. De lange endene peker fremover.",
         "Вставьте четыре чёрных штифта в углы верхней рамки. Наденьте с каждой стороны белую балку 15L отверстиями 1 и 7, считая сзади. Длинные концы смотрят вперёд.",
         "Stecke vier schwarze Stifte in die Ecken des oberen Rahmens. Drücke auf jede Seite einen weißen 15L-Balken mit Loch 1 und 7, von hinten gezählt. Die langen Enden zeigen nach vorn.",
         move=[([46], (0, -50, 0)), ([47], (0, -50, 0)), ([48], (0, -50, 0)), ([49], (0, -50, 0)), ([50], (0, -116, 0)), ([51], (0, -116, 0))]),
    step(PARTS, 52, 57, (0.26, 0.35, 0.97),  # 18
         "Push black pins from below into holes 12 and 15 of each white beam, counted from the rear. Press a grey 9L beam onto them from below with holes 1 and 4.",
         "Trykk svarte pinner nedenfra inn i hull 12 og 15 på hver hvite bjelke, talt bakfra. Trykk en grå 9L-bjelke på dem nedenfra med hull 1 og 4.",
         "Вставьте снизу чёрные штифты в отверстия 12 и 15 каждой белой балки, считая сзади. Наденьте на них снизу серую балку 9L отверстиями 1 и 4.",
         "Stecke von unten schwarze Stifte in Loch 12 und 15 jedes weißen Balkens, von hinten gezählt. Drücke von unten einen grauen 9L-Balken mit Loch 1 und 4 darauf.",
         move=[([52], (0, 50, 0)), ([53], (0, 50, 0)), ([54], (0, 50, 0)), ([55], (0, 50, 0)), ([56], (0, 113.8, 0)), ([57], (0, 113.8, 0))]),
    step(PARTS, 58, 60, (0.5, -0.55, 0.87),  # 19
         "Stand a black pin in the front hole of each grey 9L beam. Press a grey 5L beam across them with its end holes.",
         "Sett en svart pinne i det fremste hullet på hver grå 9L-bjelke. Trykk en grå 5L-bjelke på tvers over dem med endehullene.",
         "Вставьте по чёрному штифту в переднее отверстие каждой серой балки 9L. Наденьте на них поперёк серую балку 5L крайними отверстиями.",
         "Stecke in das vorderste Loch jedes grauen 9L-Balkens einen schwarzen Stift. Drücke einen grauen 5L-Balken quer mit den Endlöchern darauf.",
         move=[([58], (0, -50, 0)), ([59], (0, -50, 0)), ([60], (0, -105.8, 0))]),
    step(PARTS, 61, 63, (0.5, -0.55, 0.87),  # 20
         "Lay another grey 5L beam across the two 9L beams. Leave one hole free between it and the front 5L beam. Push a long blue pin down through each end hole, long end first: one hole length sticks out on top.",
         "Legg en grå 5L-bjelke til på tvers over de to 9L-bjelkene. La ett hull stå fritt mellom den og den fremre 5L-bjelken. Trykk en lang blå pinne ned gjennom hvert endehull, lang ende først: én hullengde stikker opp.",
         "Положите ещё одну серую балку 5L поперёк двух балок 9L. Оставьте одно свободное отверстие между ней и передней балкой 5L. Вставьте сверху через каждое крайнее отверстие длинный синий штифт длинным концом: сверху выступает один модуль.",
         "Lege einen weiteren grauen 5L-Balken quer über die beiden 9L-Balken. Lass zwischen ihm und dem vorderen 5L-Balken ein Loch frei. Schiebe durch jedes Endloch von oben einen langen blauen Stift, langes Ende voran: Oben steht eine Lochlänge über.",
         move=[([61], (0, -80, 0)), ([62, 63], (0, -150, 0))],
         arrows=[[[-40, -287, 280], [-40, -214, 280]], [[40, -287, 280], [40, -214, 280]]]),
    step(PARTS, 64, 67, (0.71, -0.35, -0.71),  # 21
         "Lay the large motor on the table, red hub in front, wide part on the left. Put a grey bush on the lower end of an 8L axle. Push it up through the rear holes of both tabs, with a grey bush between them.",
         "Legg den store motoren på bordet med det røde navet foran og den brede delen til venstre. Sett en grå bøssing nederst på en 8L-aksel. Skyv den opp gjennom de bakerste hullene i begge flikene, med en grå bøssing mellom dem.",
         "Положите на стол большой мотор красной ступицей вперёд, широкой частью влево. Наденьте серую втулку на нижний конец оси 8L. Проведите ось вверх через задние отверстия обоих выступов, между ними поставьте серую втулку.",
         "Lege den großen Motor auf den Tisch, die rote Nabe vorn, den breiten Teil links. Stecke unten auf eine 8L-Achse eine graue Buchse. Schiebe sie nach oben durch die hinteren Löcher beider Laschen, dazwischen eine graue Buchse.",
         show=range(64, 68),
         move=[([64, 67], (0, 0, 0)), ([65, 66], (0, 181.4, 0))]),
    step(PARTS, 68, 70, (0.71, -0.35, -0.71),  # 22
         "Push a second 8L axle with a grey bush up through the front holes of both tabs. Again put a grey bush between the tabs.",
         "Skyv en 8L-aksel til med en grå bøssing opp gjennom de fremste hullene i begge flikene. Sett igjen en grå bøssing mellom flikene.",
         "Проведите вверх вторую ось 8L с серой втулкой через передние отверстия обоих выступов. Между выступами снова поставьте серую втулку.",
         "Schiebe eine zweite 8L-Achse mit einer grauen Buchse nach oben durch die vorderen Löcher beider Laschen. Setze wieder eine graue Buchse zwischen die Laschen.",
         show=range(64, 68),
         move=[([70], (0, 0, 0)), ([68, 69], (0, 181.4, 0))]),
    step(PARTS, 71, 74, (0.5, -0.55, -0.87),  # 23
         "Slide two grey bushes down onto each axle, up to the motor. Two hole lengths stay free at the top.",
         "Skyv to grå bøssinger ned på hver aksel, helt inntil motoren. To hullengder står fri øverst.",
         "Наденьте сверху на каждую ось по две серые втулки вплотную к мотору. Вверху остаются свободными два модуля.",
         "Schiebe von oben auf jede Achse zwei graue Buchsen bis an den Motor. Oben bleiben zwei Lochlängen frei.",
         show=range(64, 71),
         move=[([71, 72], (0, -109.5, 0)), ([73, 74], (0, -109.5, 0))]),
    step(PARTS, 75, 76, (0.95, -0.5, 0.6),  # 24
         "Bring the motor in from the front, red hub forward. Push both axles up through the middle holes of the two 5L beams. Lock each one on top with a grey bush.",
         "Før motoren inn forfra med det røde navet frem. Skyv begge akslene opp gjennom midthullene i de to 5L-bjelkene. Lås hver aksel øverst med en grå bøssing.",
         "Подведите мотор спереди, красной ступицей вперёд. Проведите обе оси вверх через средние отверстия двух балок 5L. Закрепите каждую сверху серой втулкой.",
         "Führe den Motor von vorn heran, die rote Nabe nach vorn. Schiebe beide Achsen nach oben durch die mittleren Löcher der zwei 5L-Balken. Sichere jede oben mit einer grauen Buchse.",
         move=[(range(64, 75), (0, 64, 0)), ([75], (0, -48, 0)), ([76], (0, -48, 0))]),
    step(PARTS, 77, 81, (0.5, -0.55, 0.87),  # 25
         "Stand a black pin in hole 6 of each white beam, counted from the rear. Press a grey 7L beam across them with holes 2 and 6. Press the middle hole of a red 3L beam onto each blue pin.",
         "Sett en svart pinne i hull 6 på hver hvite bjelke, talt bakfra. Trykk en grå 7L-bjelke på tvers over dem med hull 2 og 6. Trykk midthullet i en rød 3L-bjelke på hver blå pinne.",
         "Вставьте по чёрному штифту в отверстие 6 каждой белой балки, считая сзади. Наденьте на них поперёк серую балку 7L отверстиями 2 и 6. На каждый синий штифт наденьте красную балку 3L средним отверстием.",
         "Stecke in Loch 6 jedes weißen Balkens, von hinten gezählt, einen schwarzen Stift. Drücke einen grauen 7L-Balken quer mit Loch 2 und 6 darauf. Drücke auf jeden blauen Stift einen roten 3L-Balken mit dem mittleren Loch.",
         move=[([77], (0, -50, 0)), ([78], (0, -50, 0)), ([79], (0, -109.8, 0)), ([80], (0, -51.8, 0)), ([81], (0, -51.8, 0))]),
    step(PARTS, 82, 85, (0.5, -0.55, 0.87),  # 26
         "Stand four black pins for the EV3. At the rear use holes 3 and 5 of the grey beam. At the front use the inner hole of each red beam.",
         "Sett opp fire svarte pinner til EV3-klossen. Bruk hull 3 og 5 i den grå bjelken bak. Bruk det indre hullet i hver røde bjelke foran.",
         "Вставьте четыре чёрных штифта для блока EV3. Сзади используйте отверстия 3 и 5 серой балки. Спереди используйте внутреннее отверстие каждой красной балки.",
         "Stecke vier schwarze Stifte für den EV3-Stein ein. Nimm hinten Loch 3 und 5 des grauen Balkens. Nimm vorn das innere Loch jedes roten Balkens.",
         move=[([82], (0, -50, 0)), ([83], (0, -50, 0)), ([84], (0, -50, 0)), ([85], (0, -50, 0))]),
    step(PARTS, 86, 92, (0.5, -0.55, -0.87),  # 27
         "Lay two grey 5L beams on the table. Push the round ends of five blue axle pins into them from above. One beam gets three pins in holes 1, 3 and 5, the other gets two in its end holes.",
         "Legg to grå 5L-bjelker på bordet. Trykk de runde endene av fem blå akselpinner ned i dem. Den ene bjelken får tre pinner i hull 1, 3 og 5, den andre får to i endehullene.",
         "Положите на стол две серые балки 5L. Вставьте в них сверху круглыми концами пять синих осевых штифтов. В одну балку входят три штифта в отверстия 1, 3 и 5, в другую два в крайние отверстия.",
         "Lege zwei graue 5L-Balken auf den Tisch. Stecke von oben fünf blaue Achsstifte mit den runden Enden hinein. Ein Balken bekommt drei Stifte in Loch 1, 3 und 5, der andere zwei in die Endlöcher.",
         show=range(86, 93),
         move=[([88], (0, -50, 0)), ([89], (0, -50, 0)), ([90], (0, -50, 0)), ([91], (0, -50, 0)), ([92], (0, -50, 0))]),
    step(PARTS, 93, 95, (0.5, -0.55, -0.87),  # 28
         "Press three black blocks onto the cross ends. Their round holes point to the wheels.",
         "Trykk tre svarte klosser ned på kryssendene. De runde hullene peker mot hjulene.",
         "Наденьте на крестовые концы три чёрных блока. Их круглые отверстия смотрят к колёсам.",
         "Drücke drei schwarze Blöcke auf die Kreuzenden. Ihre runden Löcher zeigen zu den Rädern.",
         show=range(86, 93),
         move=[([93], (0, -51.3, 0)), ([94], (0, -51.3, 0)), ([95], (0, -51.3, 0))]),
    step(PARTS, 96, 97, (0.4, 1.8, 0.9),  # 29
         "Put a grey bush flush on one end of a 12L axle. Push the other end up from below, through the empty middle hole of the beam and through the block.",
         "Sett en grå bøssing helt ytterst på en 12L-aksel. Skyv den andre enden opp nedenfra, gjennom det tomme midthullet i bjelken og gjennom klossen.",
         "Наденьте серую втулку на самый конец оси 12L. Другой конец проведите снизу вверх через пустое среднее отверстие балки и через блок.",
         "Stecke eine graue Buchse bündig auf ein Ende einer 12L-Achse. Schiebe das andere Ende von unten durch das leere mittlere Loch des Balkens und durch den Block.",
         show=range(86, 96),
         move=[([96, 97], (0, 265.5, 0))]),
    step(PARTS, 98, 102, (0.5, -1.9, 0.8),  # 30
         "Slide five grey bushes down onto the axle. Four hole lengths of the axle stay free at the top.",
         "Skyv fem grå bøssinger ned på akselen. Fire hullengder av akselen står fri øverst.",
         "Наденьте на ось сверху пять серых втулок. Вверху остаются свободными четыре модуля оси.",
         "Schiebe von oben fünf graue Buchsen auf die Achse. Oben bleiben vier Lochlängen der Achse frei.",
         show=range(86, 98),
         move=[(range(98, 103), (0, -215.5, 0))]),
    step(PARTS, 103, 105, (0.71, -0.55, 0.71),  # 31
         "Slide a 12L axle through all three blocks, behind the upright axle. Put a grey bush on each side, close to the block. The axle must turn easily.",
         "Skyv en 12L-aksel gjennom alle tre klossene, bak den loddrette akselen. Sett en grå bøssing på hver side, nær klossen. Akselen skal gå lett rundt.",
         "Проведите ось 12L через все три блока, позади вертикальной оси. Наденьте с каждой стороны серую втулку рядом с блоком. Ось должна легко вращаться.",
         "Schiebe eine 12L-Achse durch alle drei Blöcke, hinter der senkrechten Achse. Setze auf jeder Seite eine graue Buchse nahe an den Block. Die Achse muss sich leicht drehen.",
         show=range(86, 103),
         move=[([103], (215.5, 0, 0)), ([104], (-48, 0, 0)), ([105], (313, 0, 0))],
         drop=[1]),
    step(PARTS, 106, 111, (0.3, -0.7, 0.95),  # 32
         "Slide on both front wheels, deep side out. Lock each one with a yellow half bush. Leave a little play.",
         "Skyv på begge forhjulene med den dype siden ut. Lås hvert hjul med en gul halvbøssing. La det være litt slakk.",
         "Наденьте оба передних колеса глубокой стороной наружу. Закрепите каждое жёлтой полувтулкой. Оставьте небольшой зазор.",
         "Schiebe beide Vorderräder mit der tiefen Seite nach außen auf. Sichere jedes mit einer gelben halben Buchse. Lass etwas Spiel.",
         show=range(86, 106),
         move=[([106, 107], (-104, 0, 0)), ([108, 109], (100, 0, 0)), ([110], (-203.3, 0, 0)), ([111], (203.3, 0, 0))],
         drop=[1, 4],
         arrows=[[[-306.3, 0, 440], [-232, 0, 440]], [[306.3, 0, 440], [238, 0, 440]]]),
    step(PARTS, 112, 112, (0.5, -0.55, 0.87),  # 33
         "Lift the car and push the upright axle from below through the whole red hub. The wheels sit behind the upright axle. Lock it on top with a grey bush.",
         "Løft bilen og skyv den loddrette akselen nedenfra gjennom hele det røde navet. Hjulene sitter bak den loddrette akselen. Lås den øverst med en grå bøssing.",
         "Поднимите машину и проведите вертикальную ось снизу через всю красную ступицу. Колёса находятся позади вертикальной оси. Закрепите ось сверху серой втулкой.",
         "Hebe das Auto an und schiebe die senkrechte Achse von unten durch die ganze rote Nabe. Die Räder sitzen hinter der senkrechten Achse. Sichere sie oben mit einer grauen Buchse.",
         move=[(range(86, 112), (0, 126.5, 0)), ([112], (0, -48, 0))]),
    step(PARTS, 113, 113, (1, -0.3, 0.75),  # 34
         "Hold the grey 9L beams from below. Press the EV3 onto the four black pins, ports A–D to the front. For a new battery, unplug both cables and pull it straight up again.",
         "Hold de grå 9L-bjelkene nedenfra. Trykk EV3-klossen på de fire svarte pinnene med port A–D fremover. Når du skal bytte batteri, trekker du ut begge kablene og drar den rett opp igjen.",
         "Придерживайте серые балки 9L снизу. Наденьте блок EV3 на четыре чёрных штифта портами A–D вперёд. Чтобы сменить батарею, отсоедините оба кабеля и снимите блок прямо вверх.",
         "Halte die grauen 9L-Balken von unten. Drücke den EV3-Stein mit den Anschlüssen A–D nach vorn auf die vier schwarzen Stifte. Zum Batteriewechsel ziehst du beide Kabel heraus und den Stein gerade nach oben ab.",
         move=[([113], (0, -111, 0))]),
    step(PARTS, 114, 113, (-0.8, -0.5, 0.75),  # 35
         "Plug a 35 cm cable into the large steering motor. Lead it up on the left side of the EV3 and into port A.",
         "Koble en kabel på 35 cm til den store styremotoren. Før den opp på venstre side av EV3-klossen og inn i port A.",
         "Подключите кабель 35 см к большому рулевому мотору. Проведите его вверх слева от блока EV3 и подключите к порту A.",
         "Stecke ein 35-cm-Kabel in den großen Lenkmotor. Führe es links am EV3-Stein nach oben und in Anschluss A.",
         move=[([64, 113], (0, 0, 0))],
         arrows=[[[-42, -140, 219], [-45, -140, 185], [-90, -165, 180], [-118, -240, 250], [-115, -325, 312], [-78, -368, 325], [-57, -314, 301]]]),
    step(PARTS, 114, 113, (0.8, -0.5, 0.75),  # 36
         "Plug the second 35 cm cable into the medium drive motor. Lead it up on the right side and into port B. Keep both cables away from the front wheels and the gears.",
         "Koble den andre kabelen på 35 cm til den mellomstore drivmotoren. Før den opp på høyre side og inn i port B. Hold begge kablene unna forhjulene og tannhjulene.",
         "Подключите второй кабель 35 см к среднему приводному мотору. Проведите его вверх справа и подключите к порту B. Держите оба кабеля подальше от передних колёс и шестерён.",
         "Stecke das zweite 35-cm-Kabel in den mittleren Antriebsmotor. Führe es rechts nach oben und in Anschluss B. Halte beide Kabel von den Vorderrädern und den Zahnrädern fern.",
         move=[([14, 113], (0, 0, 0))],
         arrows=[[[0, 15, 253], [10, 14, 300], [62, -40, 330], [100, -150, 335], [108, -290, 330], [75, -365, 330], [5, -372, 325], [-29, -316, 301]]]),
    step(PARTS, 114, 113, (-0.71, -0.55, 0.71),  # 37
         "Turn the front wheels 12° to each side by hand: nothing may touch them. Press the EV3 gently sideways: if it rocks, push all pins of the posts in. After the first drive check that the top bushes of the steering motor have not moved.",
         "Drei forhjulene 12° til hver side for hånd: ingenting skal ta borti dem. Trykk EV3-klossen forsiktig sidelengs: hvis den vipper, trykker du alle pinnene i stolpene helt inn. Sjekk etter den første turen at de to øverste bøssingene på styremotoren ikke har flyttet seg.",
         "Поверните передние колёса рукой на 12° в каждую сторону: ничто не должно их касаться. Слегка нажмите на блок EV3 сбоку: если он качается, вставьте все штифты стоек до упора. После первой поездки проверьте, что две верхние втулки рулевого мотора не сдвинулись.",
         "Drehe die Vorderräder von Hand 12° zu jeder Seite: Nichts darf sie berühren. Drücke leicht seitlich gegen den EV3-Stein: Wackelt er, drücke alle Stifte der Pfosten ganz ein. Prüfe nach der ersten Fahrt, dass die beiden oberen Buchsen des Lenkmotors nicht verrutscht sind.",
         move=[(range(86, 112), (0, 0, 0))],
         arrows=[[[-118, -78, 370], [-138, -78, 410], [-142, -78, 460], [-133, -78, 510]], [[118, -78, 540], [136, -78, 500], [142, -78, 460], [133, -78, 412]]]),
]

cables = "2 × 35 cm"
notes = [
    ("You need the sets 45544 and 45560, no extra parts.",
     "Du trenger settene 45544 og 45560, ingen ekstra deler.",
     "Нужны наборы 45544 и 45560, других деталей не требуется.",
     "Du brauchst die Sets 45544 und 45560, keine weiteren Teile."),
    ("Fit the battery in the EV3 first. The rechargeable pack and the plain cover both fit.",
     "Sett batteriet i EV3-klossen først. Både det oppladbare batteriet og det vanlige dekselet passer.",
     "Сначала вставьте батарею в блок EV3. Подходят и аккумулятор, и обычная крышка.",
     "Setze zuerst den Akku oder die Batterien in den EV3-Stein. Akku und normale Abdeckung passen beide."),
    ("Front, left and right are as seen by a driver. The front is where the large motor steers the wheels.",
     "Foran, venstre og høyre er slik en fører ser det. Foran er der den store motoren styrer hjulene.",
     "Перед, лево и право указаны, как их видит водитель. Перед там, где большой мотор поворачивает колёса.",
     "Vorn, links und rechts gelten aus Sicht des Fahrers. Vorn ist dort, wo der große Motor die Räder lenkt."),
    ("By calculation, positive speed drives forward on port B and steers to the right on port A. Run both motors slowly the first time. If one turns the wrong way, use the opposite sign for its speed.",
     "Beregnet gir positiv fart kjøring fremover på port B og styring mot høyre på port A. Kjør begge motorene sakte første gang. Hvis en går feil vei, bruker du motsatt fortegn på farten.",
     "По расчёту положительная скорость на порту B ведёт машину вперёд, а на порту A поворачивает её вправо. В первый раз запускайте оба мотора медленно. Если мотор вращается не в ту сторону, поменяйте знак скорости.",
     "Rechnerisch fährt positive Geschwindigkeit an Anschluss B vorwärts und lenkt an Anschluss A nach rechts. Lass beide Motoren beim ersten Mal langsam laufen. Dreht einer falsch herum, nimm für seine Geschwindigkeit das andere Vorzeichen."),
    ("The steering has no stops. Start with straight front wheels and steer at most 12° to each side.",
     "Styringen har ingen stoppere. Start med rette forhjul og styr høyst 12° til hver side.",
     "У руля нет упоров. Начинайте с прямых передних колёс и поворачивайте не больше чем на 12° в каждую сторону.",
     "Die Lenkung hat keine Anschläge. Starte mit geraden Vorderrädern und lenke höchstens 12° zu jeder Seite."),
    ("The EV3 sits high. By calculation the car tips over sideways at about 24°. Drive slowly in curves, on a flat floor. Lift the car by the white beams, not by the wheels.",
     "EV3-klossen sitter høyt. Beregnet velter bilen sidelengs ved omtrent 24°. Kjør sakte i svinger, på flatt gulv. Løft bilen i de hvite bjelkene, ikke i hjulene.",
     "Блок EV3 стоит высоко. По расчёту машина опрокидывается набок примерно при 24°. В поворотах двигайтесь медленно, только по ровному полу. Поднимайте машину за белые балки, а не за колёса.",
     "Der EV3-Stein sitzt hoch. Rechnerisch kippt das Auto bei etwa 24° zur Seite. Fahre in Kurven langsam und auf ebenem Boden. Hebe das Auto an den weißen Balken an, nicht an den Rädern."),
]

if __name__ == "__main__":
    build(__file__, "Open Differential", steps, cables, notes, cover=[1, -0.67, 0.85], front=[0.12, -0.2, 1], back=[-0.12, -0.2, -1], underside=[0.24, 1, 0.16])
