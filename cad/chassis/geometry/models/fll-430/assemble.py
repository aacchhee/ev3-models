"""Open Bed, a truck of our own. 20 LDU per hole, +Z to the cab and +Y down."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ownguide import build, parts, step

# number part colour x y z rotation, in the order of the steps
PARTS = parts("""
1 95658 15 0 0 0 XyZ
2 6558 1 -40 0 140 XyZ
3 6558 1 -40 0 180 XyZ
4 6558 1 40 0 140 xyz
5 6558 1 40 0 180 xyz
6 32523 0 -40 0 160 Yxz
7 32523 0 40 0 160 Yxz
8 32278 15 -60 0 80 Yxz
9 32278 15 60 0 80 Yxz
10 2780 0 -70 0 -40 xyz
11 2780 0 -70 0 80 xyz
12 2780 0 70 0 -40 xyz
13 2780 0 70 0 80 xyz
14 41239 71 -80 0 0 Yxz
15 41239 71 80 0 0 Yxz
16 32123b 14 45 0 0 Zyx
17 3737 0 100 0 0 xyz
18 32123b 14 -45 0 0 zyX
19 3707 0 -120 0 0 xyz
20 32123b 14 -95 0 0 zyX
21 32123b 14 95 0 0 Zyx
22 3713 71 -110 0 0 zyX
23 3713 71 -130 0 0 zyX
24 3713 71 110 0 0 Zyx
25 3713 71 130 0 0 Zyx
26 64179 71 0 -120 -60 Zyx
27 64179 71 0 -120 60 Zyx
28 2780 0 -70 -120 -80 xyz
29 2780 0 -70 -120 -40 xyz
30 2780 0 -70 -120 40 xyz
31 2780 0 -70 -120 80 xyz
32 41239 71 -80 -120 0 Yxz
33 2780 0 70 -120 -80 xyz
34 2780 0 70 -120 -40 xyz
35 2780 0 70 -120 40 xyz
36 2780 0 70 -120 80 xyz
37 41239 71 80 -120 0 Yxz
38 2780 0 -90 -120 -60 xyz
39 2780 0 -90 -120 20 xyz
40 2780 0 -90 -120 100 xyz
41 32524 71 -100 -60 -60 ZXy
42 64179 71 -100 -60 60 zxy
43 2780 0 -90 0 -60 xyz
44 2780 0 -90 0 20 xyz
45 2780 0 -90 0 100 xyz
46 32524 71 100 -60 -60 ZXy
47 2780 0 90 0 -60 xyz
48 2780 0 90 -120 -60 xyz
49 64179 71 100 -60 60 zxy
50 2780 0 90 0 20 xyz
51 2780 0 90 -120 20 xyz
52 2780 0 90 0 100 xyz
53 2780 0 90 -120 100 xyz
54 99455 15 0 -30 480 xzY
55 2780 0 -30 -40 460 xyz
56 2780 0 -30 -40 500 xyz
57 2780 0 30 -40 460 xyz
58 2780 0 30 -40 500 xyz
59 32278 15 -40 -40 400 Yxz
60 32278 15 40 -40 400 Yxz
61 2780 0 -50 -40 260 xyz
62 2780 0 -50 -40 340 xyz
63 2780 0 50 -40 260 xyz
64 2780 0 50 -40 340 xyz
65 32316 71 -60 -40 260 ZXy
66 32316 71 -60 -40 340 ZXy
67 32316 71 60 -40 260 ZXy
68 32316 71 60 -40 340 ZXy
69 2780 0 -70 0 260 xyz
70 2780 0 -70 -80 260 xyz
71 2780 0 -70 0 340 xyz
72 2780 0 -70 -80 340 xyz
73 2780 0 70 0 260 xyz
74 2780 0 70 -80 260 xyz
75 2780 0 70 0 340 xyz
76 2780 0 70 -80 340 xyz
77 32525 71 -80 -80 300 Yxz
78 41239 71 -80 0 300 Yxz
79 6558 1 -80 0 200 XyZ
80 2780 0 -70 0 220 xyz
81 6558 1 80 0 200 xyz
82 2780 0 70 0 220 xyz
83 41239 71 80 0 300 Yxz
84 32525 71 80 -80 300 Yxz
85 32525 71 0 -20 480 Zyx
86 32525 71 0 -20 520 Zyx
87 43093 1 -100 -10 480 yXz
88 43093 1 -100 -10 520 yXz
89 43093 1 100 -10 480 yXz
90 43093 1 100 -10 520 yXz
91 32184 0 -100 0 500 yzx
92 32184 0 100 0 500 yzx
93 2780 0 -20 -10 480 yXz
94 2780 0 -60 -10 480 yXz
95 2780 0 -40 -10 520 yXz
96 60484 0 -40 0 520 XyZ
97 2780 0 20 -10 480 yXz
98 60483 0 0 0 480 Zyx
99 3705 0 0 -10 480 yXz
100 3713 71 0 20 480 xzY
101 3713 71 -80 0 500 zyX
102 3713 71 80 0 500 Zyx
103 3706 0 -130 0 500 xyz
104 3706 0 130 0 500 xyz
105 3713 71 -120 0 500 zyX
106 3713 71 120 0 500 Zyx
107 32123b 14 -135 0 500 zyX
108 32123b 14 135 0 500 Zyx
109 56908 71 -160 0 500 zyX
110 41897 0 -160 0 500 zyX
111 56908 71 160 0 500 Zyx
112 41897 0 160 0 500 Zyx
113 32123b 14 -185 0 500 zyX
114 32123b 14 185 0 500 Zyx
115 2780 0 -90 -80 200 xyz
116 2780 0 -90 -80 360 xyz
117 2780 0 90 -80 200 xyz
118 2780 0 90 -80 360 xyz
119 2780 0 -90 0 360 xyz
120 2780 0 90 0 360 xyz
121 95646 15 0 -240 280 XyZ
122 2780 0 -90 -240 200 xyz
123 2780 0 -90 -200 200 xyz
124 2780 0 -90 -240 360 xyz
125 2780 0 -90 -200 360 xyz
126 2780 0 90 -240 200 xyz
127 2780 0 90 -200 200 xyz
128 2780 0 90 -240 360 xyz
129 2780 0 90 -200 360 xyz
130 32278 15 -100 -140 200 ZXy
131 32278 15 -100 -140 360 ZXy
132 32278 15 100 -140 200 ZXy
133 32278 15 100 -140 360 ZXy
134 56908 71 -160 0 0 zyX
135 41897 0 -160 0 0 zyX
136 56908 71 160 0 0 Zyx
137 41897 0 160 0 0 Zyx
138 3713 71 -190 0 0 zyX
139 3713 71 190 0 0 Zyx
""")

steps = [
    step(PARTS, 1, 7, (0.5, -0.55, -0.87),  # 1
         "Lay the large motor on the table with the red hub at the rear. Push long blue pins, short end first, into the first and last hole on each side of its foot. Press a black 3L beam onto each pair.",
         "Legg den store motoren på bordet med det røde navet bak. Trykk lange blå pinner, kort ende først, inn i det første og det siste hullet på hver side av festet. Trykk en svart 3L-bjelke på hvert par.",
         "Положите большой мотор на стол красной ступицей назад. Вставьте длинные синие штифты коротким концом в первое и последнее отверстие крепления с каждой стороны. Наденьте на каждую пару чёрную балку 3L.",
         "Lege den großen Motor mit der roten Nabe nach hinten auf den Tisch. Stecke lange blaue Stifte mit dem kurzen Ende in das erste und letzte Loch auf jeder Seite des Fußes. Drücke auf jedes Paar einen schwarzen 3L-Balken.",
         move=[([2], (-52, 0, 0)), ([3], (-52, 0, 0)), ([4], (52, 0, 0)), ([5], (52, 0, 0)), ([6], (-123.8, 0, 0)), ([7], (123.8, 0, 0))],
         drop=[2, 6]),
    step(PARTS, 8, 9, (-0.35, -0.9, 0.87),  # 2
         "Press a white 15L beam onto the blue pins on each side. Use holes 11 and 13, counted from the rear.",
         "Trykk en hvit 15L-bjelke på de blå pinnene på hver side. Bruk hull 11 og 13, talt bakfra.",
         "Наденьте с каждой стороны на синие штифты белую балку 15L. Используйте отверстия 11 и 13, считая сзади.",
         "Drücke auf jeder Seite einen weißen 15L-Balken auf die blauen Stifte. Nimm Loch 11 und 13, von hinten gezählt.",
         move=[([8], (-66, 0, 0)), ([9], (66, 0, 0))]),
    step(PARTS, 10, 15, (0.71, -0.85, -0.71),  # 3
         "Push black pins from the outside into holes 2 and 8 of each white beam. Press a grey 13L beam onto each pair with holes 5 and 11. Its middle hole is in line with the red hub.",
         "Trykk svarte pinner utenfra inn i hull 2 og 8 på hver hvite bjelke. Trykk en grå 13L-bjelke på hvert par med hull 5 og 11. Midthullet ligger på linje med det røde navet.",
         "Вставьте снаружи чёрные штифты в отверстия 2 и 8 каждой белой балки. Наденьте на каждую пару серую балку 13L отверстиями 5 и 11. Её среднее отверстие лежит на одной линии с красной ступицей.",
         "Stecke von außen schwarze Stifte in Loch 2 und 8 jedes weißen Balkens. Drücke auf jedes Paar einen grauen 13L-Balken mit Loch 5 und 11. Sein mittleres Loch liegt auf einer Linie mit der roten Nabe.",
         move=[([10], (-50, 0, 0)), ([11], (-50, 0, 0)), ([12], (50, 0, 0)), ([13], (50, 0, 0)), ([14], (-116, 0, 0)), ([15], (116, 0, 0))]),
    step(PARTS, 16, 17, (0.75, -0.8, -0.75),  # 4
         "On the right, hold a yellow half bush between the motor and the white beam. Push a 10L axle from the outside through both beams and the half bush, to the middle of the red hub. Five and a half hole lengths stick out.",
         "Hold en gul halvbøssing mellom motoren og den hvite bjelken på høyre side. Skyv en 10L-aksel utenfra gjennom begge bjelkene og halvbøssingen, til midten av det røde navet. Fem og en halv hullengde stikker ut.",
         "Справа держите жёлтую полувтулку между мотором и белой балкой. Вставьте снаружи ось 10L через обе балки и полувтулку до середины красной ступицы. Снаружи выступает пять с половиной модулей.",
         "Halte rechts eine gelbe halbe Buchse zwischen den Motor und den weißen Balken. Schiebe von außen eine 10L-Achse durch beide Balken und die halbe Buchse bis zur Mitte der roten Nabe. Außen stehen fünfeinhalb Lochlängen über.",
         move=[([16], (0, 0, 0)), ([17], (125, 0, 0))]),
    step(PARTS, 18, 19, (-0.75, -0.8, -0.75),  # 5
         "On the left, do the same with an 8L axle. This axle also sticks out five and a half hole lengths, but it must not reach the red hub. Push both half bushes up to the white beams.",
         "Gjør det samme på venstre side med en 8L-aksel. Også denne akselen stikker ut fem og en halv hullengde, men den skal ikke nå inn til det røde navet. Skyv begge halvbøssingene helt inntil de hvite bjelkene.",
         "Слева сделайте то же самое с осью 8L. Эта ось тоже выступает на пять с половиной модулей, но не должна доходить до красной ступицы. Придвиньте обе полувтулки вплотную к белым балкам.",
         "Mache links dasselbe mit einer 8L-Achse. Auch diese Achse steht fünfeinhalb Lochlängen über, sie darf aber die rote Nabe nicht erreichen. Schiebe beide halben Buchsen bis an die weißen Balken.",
         move=[([18], (0, 0, 0)), ([19], (-125, 0, 0))]),
    step(PARTS, 20, 25, (-0.71, -0.85, -0.71),  # 6
         "Slide a yellow half bush and two grey bushes onto each axle, up to the grey beam. Three hole lengths stay free. Turn the left axle by hand: it must spin without turning the motor.",
         "Skyv en gul halvbøssing og to grå bøssinger på hver aksel, helt inntil den grå bjelken. Tre hullengder står fri. Drei den venstre akselen for hånd: den skal gå rundt uten å dra motoren med.",
         "Наденьте на каждую ось жёлтую полувтулку и две серые втулки вплотную к серой балке. Остаются свободными три модуля. Поверните левую ось рукой: она должна вращаться, не вращая мотор.",
         "Schiebe auf jede Achse eine gelbe halbe Buchse und zwei graue Buchsen bis an den grauen Balken. Drei Lochlängen bleiben frei. Drehe die linke Achse von Hand: Sie muss sich drehen, ohne den Motor mitzunehmen.",
         move=[([20], (-137.3, 0, 0)), ([21], (137.3, 0, 0)), ([22, 23], (-167.3, 0, 0)), ([24, 25], (167.3, 0, 0))]),
    step(PARTS, 26, 32, (-0.5, -0.55, 0.87),  # 7
         "For the bed, lay two 5 × 7 frames in line, long sides across. Push two black pins from the outside into each left short side, beside the middle hole. Press a grey 13L beam onto them with holes 3, 5, 9 and 11.",
         "Til lasteplanet legger du to 5 × 7-rammer bak hverandre med langsidene på tvers. Trykk to svarte pinner utenfra inn i hver venstre kortside, ved siden av midthullet. Trykk en grå 13L-bjelke på dem med hull 3, 5, 9 og 11.",
         "Для кузова положите две рамки 5 × 7 одну за другой длинными сторонами поперёк. Вставьте снаружи по два чёрных штифта в каждую левую короткую сторону рядом со средним отверстием. Наденьте на них серую балку 13L отверстиями 3, 5, 9 и 11.",
         "Lege für die Ladefläche zwei 5 × 7-Rahmen hintereinander, die langen Seiten quer. Stecke von außen in jede linke kurze Seite zwei schwarze Stifte, neben das mittlere Loch. Drücke einen grauen 13L-Balken mit Loch 3, 5, 9 und 11 darauf.",
         show=range(26, 33),
         move=[([26, 27], (0, 0, 0)), (range(28, 32), (-60, 0, 0)), ([32], (-125, 0, 0))]),
    step(PARTS, 33, 37, (0.5, -0.55, 0.87),  # 8
         "Do the same on the right side with four black pins and another grey 13L beam.",
         "Gjør det samme på høyre side med fire svarte pinner og en ny grå 13L-bjelke.",
         "Сделайте то же самое справа с четырьмя чёрными штифтами и ещё одной серой балкой 13L.",
         "Mache dasselbe rechts mit vier schwarzen Stiften und einem weiteren grauen 13L-Balken.",
         show=range(26, 33),
         move=[([33], (50, 0, 0)), ([34], (50, 0, 0)), ([35], (50, 0, 0)), ([36], (50, 0, 0)), ([37], (116, 0, 0))]),
    step(PARTS, 38, 45, (0.26, -0.55, 0.97),  # 9
         "Push black pins into holes 4, 8 and 12 of the left beam. Hang a grey 7L beam on the first pin and a 5 × 7 frame on the other two. Push three black pins from the inside into the lowest holes.",
         "Trykk svarte pinner inn i hull 4, 8 og 12 på den venstre bjelken. Heng en grå 7L-bjelke på den første pinnen og en 5 × 7-ramme på de to andre. Trykk tre svarte pinner fra innsiden inn i de nederste hullene.",
         "Вставьте чёрные штифты в отверстия 4, 8 и 12 левой балки. Наденьте на первый штифт серую балку 7L, на два других рамку 5 × 7 так, чтобы они свисали вниз. Вставьте изнутри три чёрных штифта в самые нижние отверстия.",
         "Stecke schwarze Stifte in Loch 4, 8 und 12 des linken Balkens. Hänge einen grauen 7L-Balken an den ersten Stift und einen 5 × 7-Rahmen an die beiden anderen. Stecke von innen drei schwarze Stifte in die untersten Löcher.",
         show=range(26, 38),
         move=[([38], (-50, 0, 0)), ([39], (-50, 0, 0)), ([40], (-50, 0, 0)), ([41], (-109.8, 0, 0)), ([42], (-110, 0, 0)), ([43], (48, 0, 0)), ([44], (48, 0, 0)), ([45], (48, 0, 0))]),
    step(PARTS, 46, 45, (-0.2, -0.6, -1),  # 10
         "Hold the bed above the motor. Press the three lower pins from the left into the grey 13L beam, in holes 4, 8 and 12. The bushes on the axle must not rub on the frame.",
         "Hold lasteplanet over motoren. Trykk de tre nederste pinnene fra venstre inn i den grå 13L-bjelken, i hull 4, 8 og 12. Bøssingene på akselen skal ikke gni mot rammen.",
         "Держите кузов над мотором. Вставьте три нижних штифта слева в серую балку 13L, в отверстия 4, 8 и 12. Втулки на оси не должны тереться о рамку.",
         "Halte die Ladefläche über den Motor. Drücke die drei unteren Stifte von links in den grauen 13L-Balken, in Loch 4, 8 und 12. Die Buchsen auf der Achse dürfen nicht am Rahmen reiben.",
         move=[(range(26, 46), (-170, 0, 0))],
         drop=[3]),
    step(PARTS, 46, 53, (0.71, -0.55, -0.71),  # 11
         "Put black pins into the end holes of a grey 7L beam and the corner holes of a 5 × 7 frame. Press both onto the right side, again at holes 4, 8 and 12. Push the bed forward and back: it must stay firm.",
         "Trykk svarte pinner inn i endehullene på en grå 7L-bjelke og hjørnehullene på en 5 × 7-ramme. Trykk begge på høyre side, igjen ved hull 4, 8 og 12. Skyv lasteplanet frem og tilbake: det skal stå støtt.",
         "Вставьте чёрные штифты в крайние отверстия серой балки 7L и в угловые отверстия рамки 5 × 7. Наденьте обе детали с правой стороны, снова у отверстий 4, 8 и 12. Подвигайте кузов вперёд и назад: он должен стоять крепко.",
         "Stecke schwarze Stifte in die Endlöcher eines grauen 7L-Balkens und in die Ecklöcher eines 5 × 7-Rahmens. Drücke beides rechts an, wieder bei Loch 4, 8 und 12. Schiebe die Ladefläche vor und zurück: Sie muss fest stehen.",
         move=[(range(46, 49), (59.8, 0, 0)), (range(49, 54), (60, 0, 0))]),
    step(PARTS, 54, 58, (-0.5, -0.55, -0.87),  # 12
         "On the table, hold the medium motor upright: red output down, the two tabs with three holes to the front. Push two black pins from the outside into each side near the red output.",
         "Hold den mellomstore motoren loddrett på bordet med den røde utgangen ned og de to flikene med tre hull fremover. Trykk to svarte pinner utenfra inn i hver side nær den røde utgangen.",
         "На столе держите средний мотор вертикально: красным выходом вниз, двумя выступами с тремя отверстиями вперёд. Вставьте снаружи с каждой стороны по два чёрных штифта рядом с красным выходом.",
         "Halte auf dem Tisch den mittleren Motor senkrecht: den roten Abtrieb nach unten, die beiden Laschen mit drei Löchern nach vorn. Stecke von außen auf jeder Seite nahe am roten Abtrieb zwei schwarze Stifte ein.",
         show=range(54, 59),
         move=[([55], (-50, 0, 0)), ([56], (-50, 0, 0)), ([57], (50, 0, 0)), ([58], (50, 0, 0))],
         drop=[4]),
    step(PARTS, 59, 64, (-0.5, -0.55, -0.87),  # 13
         "Press a white 15L beam onto each side with holes 11 and 13. The long ends point to the rear. Push black pins from the outside into holes 1 and 5.",
         "Trykk en hvit 15L-bjelke på hver side med hull 11 og 13. De lange endene peker bakover. Trykk svarte pinner utenfra inn i hull 1 og 5.",
         "Наденьте с каждой стороны белую балку 15L отверстиями 11 и 13. Длинные концы смотрят назад. Вставьте снаружи чёрные штифты в отверстия 1 и 5.",
         "Drücke auf jede Seite einen weißen 15L-Balken mit Loch 11 und 13. Die langen Enden zeigen nach hinten. Stecke von außen schwarze Stifte in Loch 1 und 5.",
         show=range(54, 59),
         move=[([59], (-66, 0, 0)), ([60], (66, 0, 0)), ([61], (-116, 0, 0)), ([62], (-116, 0, 0)), ([63], (116, 0, 0)), ([64], (116, 0, 0))]),
    step(PARTS, 65, 68, (-0.5, -0.55, -0.87),  # 14
         "Press a grey 5L beam upright onto each of these four pins with its middle hole.",
         "Trykk en grå 5L-bjelke loddrett på hver av disse fire pinnene med midthullet.",
         "Наденьте на каждый из этих четырёх штифтов вертикально серую балку 5L средним отверстием.",
         "Drücke auf jeden dieser vier Stifte einen grauen 5L-Balken senkrecht mit dem mittleren Loch.",
         show=range(54, 65),
         move=[([65], (-55.8, 0, 0)), ([66], (-55.8, 0, 0)), ([67], (55.8, 0, 0)), ([68], (55.8, 0, 0))]),
    step(PARTS, 69, 76, (0, -0.35, -1),  # 15
         "Push a black pin from the outside into the top and the bottom hole of each upright beam.",
         "Trykk en svart pinne utenfra inn i det øverste og det nederste hullet på hver loddrette bjelke.",
         "Вставьте снаружи по чёрному штифту в верхнее и нижнее отверстие каждой вертикальной балки.",
         "Stecke von außen in das oberste und das unterste Loch jedes senkrechten Balkens einen schwarzen Stift.",
         show=range(54, 69),
         move=[([69], (-50, 0, 0)), ([70], (-50, 0, 0)), ([71], (-50, 0, 0)), ([72], (-50, 0, 0)), ([73], (50, 0, 0)), ([74], (50, 0, 0)), ([75], (50, 0, 0)), ([76], (50, 0, 0))]),
    step(PARTS, 77, 78, (-0.5, -0.35, -0.87),  # 16
         "On the left, press a grey 11L beam onto the two upper pins with holes 4 and 8. Press a grey 13L beam onto the two lower pins with holes 5 and 9.",
         "På venstre side trykker du en grå 11L-bjelke på de to øverste pinnene med hull 4 og 8. Trykk en grå 13L-bjelke på de to nederste pinnene med hull 5 og 9.",
         "Слева наденьте серую балку 11L отверстиями 4 и 8 на два верхних штифта. Наденьте серую балку 13L отверстиями 5 и 9 на два нижних штифта.",
         "Drücke links einen grauen 11L-Balken mit Loch 4 und 8 auf die beiden oberen Stifte. Drücke einen grauen 13L-Balken mit Loch 5 und 9 auf die beiden unteren Stifte.",
         show=range(54, 77),
         move=[([77], (-66, 0, 0)), ([78], (-66, 0, 0))]),
    step(PARTS, 79, 82, (0.71, -0.85, 0.71),  # 17
         "On each white beam of the truck, push a long blue pin, short end first, into hole 14. Push a black pin into hole 15. Both go in from the outside.",
         "I hver av de hvite bjelkene på lastebilen trykker du en lang blå pinne, kort ende først, inn i hull 14. Trykk en svart pinne inn i hull 15. Begge settes inn utenfra.",
         "В каждую белую балку грузовика вставьте длинный синий штифт коротким концом в отверстие 14. Вставьте чёрный штифт в отверстие 15. Оба входят снаружи.",
         "Stecke in jeden weißen Balken des Lkw einen langen blauen Stift mit dem kurzen Ende in Loch 14. Stecke einen schwarzen Stift in Loch 15. Beide kommen von außen.",
         show=range(1, 54),
         move=[([79], (-52, 0, 0)), ([80], (-50, 0, 0)), ([81], (52, 0, 0)), ([82], (50, 0, 0))]),
    step(PARTS, 83, 82, (-0.3, -1.1, 0.8),  # 18
         "Hold the steering motor in front of the truck, red output down. Move it in from the left. Press the lower grey beam onto the blue and the black pin with holes 2 and 3.",
         "Hold styremotoren foran lastebilen med den røde utgangen ned. Før den inn fra venstre. Trykk den nederste grå bjelken på den blå og den svarte pinnen med hull 2 og 3.",
         "Держите рулевой мотор перед грузовиком красным выходом вниз. Подведите его слева. Наденьте нижнюю серую балку отверстиями 2 и 3 на синий и чёрный штифты.",
         "Halte den Lenkmotor vor den Lkw, den roten Abtrieb nach unten. Führe ihn von links ein. Drücke den unteren grauen Balken mit Loch 2 und 3 auf den blauen und den schwarzen Stift.",
         move=[(range(54, 79), (-190, 0, 0))]),
    step(PARTS, 83, 84, (0.5, -0.55, 0.87),  # 19
         "On the right, press a grey 13L beam onto the four lower pins with holes 2, 3, 5 and 9. Press a grey 11L beam onto the two upper pins with holes 4 and 8.",
         "På høyre side trykker du en grå 13L-bjelke på de fire nederste pinnene med hull 2, 3, 5 og 9. Trykk en grå 11L-bjelke på de to øverste pinnene med hull 4 og 8.",
         "Справа наденьте серую балку 13L отверстиями 2, 3, 5 и 9 на четыре нижних штифта. Наденьте серую балку 11L отверстиями 4 и 8 на два верхних штифта.",
         "Drücke rechts einen grauen 13L-Balken mit Loch 2, 3, 5 und 9 auf die vier unteren Stifte. Drücke einen grauen 11L-Balken mit Loch 4 und 8 auf die beiden oberen Stifte.",
         move=[([83], (86, 0, 0)), ([84], (66, 0, 0))]),
    step(PARTS, 85, 90, (-0.35, 1.05, -0.85),  # 20
         "Build the front axle on the table: lay two grey 11L beams side by side, one hole apart. Push a blue axle pin, round end first, from below into each end hole. The picture shows it from below.",
         "Bygg forakselen på bordet: legg to grå 11L-bjelker ved siden av hverandre med ett hull mellom. Trykk en blå akselpinne, rund ende først, nedenfra inn i hvert endehull. Bildet viser dem nedenfra.",
         "Соберите на столе переднюю ось: положите рядом две серые балки 11L на расстоянии одного отверстия. Вставьте снизу в каждое крайнее отверстие синий осевой штифт круглым концом. На рисунке вид снизу.",
         "Baue die Vorderachse auf dem Tisch: Lege zwei graue 11L-Balken nebeneinander, ein Loch Abstand dazwischen. Stecke von unten in jedes Endloch einen blauen Achsstift mit dem runden Ende. Das Bild zeigt die Ansicht von unten.",
         show=range(85, 91),
         move=[([85, 86], (0, 0, 0)), (range(87, 91), (0, 75, 0))]),
    step(PARTS, 91, 92, (-0.35, 1.05, -0.85),  # 21
         "Press a black block onto the two cross ends on each side. It joins both beams. The round hole points outwards.",
         "Trykk en svart kloss på de to kryssendene på hver side. Den binder begge bjelkene sammen. Det runde hullet peker utover.",
         "Наденьте с каждой стороны чёрный блок на два крестовых конца. Он соединяет обе балки. Круглое отверстие смотрит наружу.",
         "Drücke auf jeder Seite einen schwarzen Block auf die beiden Kreuzenden. Er verbindet beide Balken. Das runde Loch zeigt nach außen.",
         show=range(85, 91),
         move=[([91], (0, 65.3, 0)), ([92], (0, 65.3, 0))]),
    step(PARTS, 93, 96, (0.55, 1.35, -0.5),  # 22
         "Push black pins from below into holes 3 and 5 of the rear beam and hole 4 of the front beam, counted from the left. Press a black T beam onto all three pins. It keeps the front wheels in line with the motor.",
         "Trykk svarte pinner nedenfra inn i hull 3 og 5 på den bakre bjelken og hull 4 på den fremre, talt fra venstre. Trykk en svart T-bjelke på alle tre pinnene. Den holder forhjulene på linje med motoren.",
         "Вставьте снизу чёрные штифты в отверстия 3 и 5 задней балки и в отверстие 4 передней, считая слева. Наденьте на все три штифта чёрную Т-образную балку. Она заставляет передние колёса следовать за мотором.",
         "Stecke schwarze Stifte von unten in Loch 3 und 5 des hinteren Balkens und in Loch 4 des vorderen, von links gezählt. Drücke einen schwarzen T-Balken auf alle drei Stifte. Er hält die Vorderräder in einer Linie mit dem Motor.",
         show=range(85, 93),
         move=[([93], (0, 50, 0)), ([94], (0, 50, 0)), ([95], (0, 50, 0)), ([96], (0, 101.8, 0))]),
    step(PARTS, 97, 98, (-0.35, 1.05, -0.85),  # 23
         "Push a black pin from below into hole 7 of the rear beam. Press the round hole of a black 2L lever onto it. The cross hole of the lever sits under the middle hole of the beam.",
         "Trykk en svart pinne nedenfra inn i hull 7 på den bakre bjelken. Trykk det runde hullet på en svart 2L-arm på den. Krysshullet i armen ligger under midthullet i bjelken.",
         "Вставьте снизу чёрный штифт в отверстие 7 задней балки. Наденьте на него чёрный рычаг 2L круглым отверстием. Крестовое отверстие рычага находится под средним отверстием балки.",
         "Stecke von unten einen schwarzen Stift in Loch 7 des hinteren Balkens. Drücke einen schwarzen 2L-Hebel mit dem runden Loch darauf. Das Kreuzloch des Hebels liegt unter dem mittleren Loch des Balkens.",
         show=range(85, 97),
         move=[([97], (0, 50, 0)), ([98], (0, 99.8, 0))]),
    step(PARTS, 99, 100, (-0.35, 1.05, -0.85),  # 24
         "Put a grey bush flush on one end of a 4L axle. Push the other end from below through the lever and the beam. One hole length sticks out at the top.",
         "Sett en grå bøssing helt ytterst på en 4L-aksel. Skyv den andre enden nedenfra gjennom armen og bjelken. Én hullengde stikker ut øverst.",
         "Наденьте серую втулку на самый конец оси 4L. Другой конец проведите снизу через рычаг и балку. Сверху выступает один модуль.",
         "Stecke eine graue Buchse bündig auf ein Ende einer 4L-Achse. Schiebe das andere Ende von unten durch den Hebel und den Balken. Oben steht eine Lochlänge über.",
         show=range(85, 99),
         move=[([99, 100], (0, 93.4, 0))]),
    step(PARTS, 101, 104, (-0.35, 0.7, -0.9),  # 25
         "Hold a grey bush inside each black block. Push a 6L axle from the outside through the block, flush with the bush.",
         "Hold en grå bøssing på innsiden av hver svarte kloss. Skyv en 6L-aksel utenfra gjennom klossen til den er jevn med bøssingen.",
         "Держите серую втулку с внутренней стороны каждого чёрного блока. Вставьте снаружи ось 6L через блок вровень с втулкой.",
         "Halte eine graue Buchse an die Innenseite jedes schwarzen Blocks. Schiebe von außen eine 6L-Achse durch den Block, bündig mit der Buchse.",
         show=range(85, 101),
         move=[([101, 102], (0, 0, 0)), ([103], (-105, 0, 0)), ([104], (105, 0, 0))]),
    step(PARTS, 105, 108, (-0.35, -0.7, -0.9),  # 26
         "Slide a grey bush and a yellow half bush onto each axle, close to the block. Both axles must turn freely.",
         "Skyv en grå bøssing og en gul halvbøssing på hver aksel, nær klossen. Begge akslene skal gå lett rundt.",
         "Наденьте на каждую ось серую втулку и жёлтую полувтулку рядом с блоком. Обе оси должны свободно вращаться.",
         "Schiebe auf jede Achse eine graue Buchse und eine gelbe halbe Buchse nahe an den Block. Beide Achsen müssen sich frei drehen.",
         show=range(85, 105),
         move=[([105], (-107.5, 0, 0)), ([106], (107.5, 0, 0)), ([107], (-135.3, 0, 0)), ([108], (135.3, 0, 0))]),
    step(PARTS, 109, 114, (-0.26, -0.55, -0.97),  # 27
         "Put the tyres on the rims. Slide on both front wheels, deep side out, up to the half bush. Lock each one with a yellow half bush.",
         "Sett dekkene på felgene. Skyv på begge forhjulene med den dype siden ut, helt inntil halvbøssingen. Lås hvert hjul med en gul halvbøssing.",
         "Наденьте шины на диски. Наденьте оба передних колеса глубокой стороной наружу до полувтулки. Закрепите каждое жёлтой полувтулкой.",
         "Ziehe die Reifen auf die Felgen. Schiebe beide Vorderräder mit der tiefen Seite nach außen bis an die halbe Buchse. Sichere jedes mit einer gelben halben Buchse.",
         show=range(85, 109),
         move=[([109, 110], (-105.5, 0, 0)), ([111, 112], (105.5, 0, 0)), ([113], (-213.3, 0, 0)), ([114], (213.3, 0, 0))],
         drop=[1, 4],
         arrows=[[[-386.3, 0, 500], [-310, 0, 500]], [[386.3, 0, 500], [310, 0, 500]]]),
    step(PARTS, 115, 114, (0.26, -0.35, 0.97),  # 28
         "Lift the truck and push the upright axle from below into the red motor output, the lever at the rear. Turn the front axle 15° to each side by hand. If it feels stiff, move the grey bush down a little.",
         "Løft lastebilen og skyv den loddrette akselen nedenfra inn i den røde motorutgangen med armen bak. Drei forakselen 15° til hver side for hånd. Hvis den går tungt, flytter du den grå bøssingen litt ned.",
         "Поднимите грузовик и вставьте вертикальную ось снизу в красный выход мотора, рычагом назад. Поверните переднюю ось рукой на 15° в каждую сторону. Если она поворачивается туго, немного сдвиньте серую втулку вниз.",
         "Hebe den Lkw an und schiebe die senkrechte Achse von unten in den roten Motorabtrieb, den Hebel nach hinten. Drehe die Vorderachse von Hand 15° zu jeder Seite. Geht sie schwer, schiebe die graue Buchse ein wenig nach unten.",
         move=[(range(85, 115), (0, 65.5, 0))]),
    step(PARTS, 115, 120, (-0.26, -0.85, 0.97),  # 29
         "Push black pins from the outside into holes 1 and 9 of each upper grey beam. Push one into hole 10 of each lower grey beam. They will carry the posts.",
         "Trykk svarte pinner utenfra inn i hull 1 og 9 på hver øvre grå bjelke. Trykk én inn i hull 10 på hver nedre grå bjelke. De skal bære stolpene.",
         "Вставьте снаружи чёрные штифты в отверстия 1 и 9 каждой верхней серой балки. Вставьте по одному в отверстие 10 каждой нижней серой балки. Они будут держать стойки.",
         "Stecke von außen schwarze Stifte in Loch 1 und 9 jedes oberen grauen Balkens. Stecke einen in Loch 10 jedes unteren grauen Balkens. Sie tragen später die Pfosten.",
         move=[([115], (-50, 0, 0)), ([116], (-50, 0, 0)), ([117], (50, 0, 0)), ([118], (50, 0, 0)), ([119], (-50, 0, 0)), ([120], (50, 0, 0))]),
    step(PARTS, 121, 129, (-0.2, -1.2, -0.7),  # 30
         "Take the EV3 with the battery fitted. Each long side has two upright rows of three holes. Push black pins into the top and bottom hole of every row.",
         "Ta EV3-klossen med batteriet på plass. Hver langside har to loddrette rader med tre hull. Trykk svarte pinner inn i det øverste og det nederste hullet i hver rad.",
         "Возьмите блок EV3 с установленной батареей. На каждой длинной стороне два вертикальных ряда по три отверстия. Вставьте чёрные штифты в верхнее и нижнее отверстие каждого ряда.",
         "Nimm den EV3-Stein mit eingesetzter Batterie. Jede lange Seite hat zwei senkrechte Reihen mit drei Löchern. Stecke schwarze Stifte in das oberste und unterste Loch jeder Reihe.",
         show=range(121, 130),
         move=[([122], (-50, 0, 0)), ([123], (-50, 0, 0)), ([124], (-50, 0, 0)), ([125], (-50, 0, 0)), ([126], (50, 0, 0)), ([127], (50, 0, 0)), ([128], (50, 0, 0)), ([129], (50, 0, 0))]),
    step(PARTS, 130, 131, (-0.5, -0.35, -0.87),  # 31
         "Turn the EV3: screen up, ports A–D to the rear. Press two white 15L beams upright onto the left pins with holes 3 and 5, counted from the top. They are the left posts.",
         "Snu EV3-klossen: skjermen opp, port A–D bakover. Trykk to hvite 15L-bjelker loddrett på de venstre pinnene med hull 3 og 5, talt ovenfra. De er de venstre stolpene.",
         "Поверните блок EV3: экран вверх, порты A–D назад. Наденьте на левые штифты вертикально две белые балки 15L отверстиями 3 и 5, считая сверху. Это левые стойки.",
         "Drehe den EV3-Stein: Display nach oben, Anschlüsse A–D nach hinten. Drücke zwei weiße 15L-Balken senkrecht mit Loch 3 und 5, von oben gezählt, auf die linken Stifte. Das sind die linken Pfosten.",
         show=range(121, 130),
         move=[([130], (-66, 0, 0)), ([131], (-66, 0, 0))]),
    step(PARTS, 132, 131, (-0.9, -0.75, 0.75),  # 32
         "Plug a 25 cm cable into the large motor along the green line. There is little room later. Lead its free end up and back over the motor to the bed.",
         "Koble en kabel på 25 cm til den store motoren langs den grønne linjen. Senere er det trangt. Før den frie enden opp og bakover over motoren til lasteplanet.",
         "Подключите к большому мотору кабель 25 см вдоль зелёной линии. Позже там будет тесно. Проведите свободный конец вверх и назад над мотором к кузову.",
         "Stecke ein 25-cm-Kabel entlang der grünen Linie in den großen Motor. Später ist dort wenig Platz. Führe das freie Ende nach oben und hinten über den Motor zur Ladefläche.",
         show=range(1, 121),
         move=[([1], (0, 0, 0))],
         arrows=[[[0, -175, 120], [0, -150, 205], [0, -110, 280], [0, -60, 290], [0, -42, 241]]]),
    step(PARTS, 132, 131, (-0.5, -0.55, -0.87),  # 33
         "Move the EV3 in from the left, ports A–D to the bed. Press each post onto its pins with holes 11 and 15, counted from the top. The rear post takes the long blue pin at the bottom.",
         "Før EV3-klossen inn fra venstre med port A–D mot lasteplanet. Trykk hver stolpe på pinnene med hull 11 og 15, talt ovenfra. Den bakre stolpen tar den lange blå pinnen nederst.",
         "Подведите блок EV3 слева портами A–D к кузову. Наденьте каждую стойку на её штифты отверстиями 11 и 15, считая сверху. Задняя стойка внизу садится на длинный синий штифт.",
         "Führe den EV3-Stein von links ein, die Anschlüsse A–D zur Ladefläche. Drücke jeden Pfosten mit Loch 11 und 15, von oben gezählt, auf seine Stifte. Der hintere Pfosten nimmt unten den langen blauen Stift auf.",
         move=[(range(121, 132), (-66, 0, 0))]),
    step(PARTS, 132, 133, (0.5, -0.35, -0.87),  # 34
         "Press the two right posts on with the same holes: 3 and 5 onto the EV3, 11 and 15 onto the grey beams.",
         "Trykk de to høyre stolpene på med de samme hullene: 3 og 5 på EV3-klossen, 11 og 15 på de grå bjelkene.",
         "Наденьте две правые стойки теми же отверстиями: 3 и 5 на блок EV3, 11 и 15 на серые балки.",
         "Drücke die beiden rechten Pfosten mit denselben Löchern auf: 3 und 5 auf den EV3-Stein, 11 und 15 auf die grauen Balken.",
         move=[([132], (66, 0, 0)), ([133], (66, 0, 0))]),
    step(PARTS, 134, 139, (0.3, -0.6, -0.95),  # 35
         "Slide on both rear wheels, deep side out, up to the grey bushes. Lock each one with a grey bush in the deep side.",
         "Skyv på begge bakhjulene med den dype siden ut, helt inntil de grå bøssingene. Lås hvert hjul med en grå bøssing i den dype siden.",
         "Наденьте оба задних колеса глубокой стороной наружу вплотную к серым втулкам. Закрепите каждое серой втулкой в глубокой стороне.",
         "Schiebe beide Hinterräder mit der tiefen Seite nach außen bis an die grauen Buchsen. Sichere jedes mit einer grauen Buchse in der tiefen Seite.",
         move=[([134, 135], (-118.5, 0, 0)), ([136, 137], (118.5, 0, 0)), ([138], (-230, 0, 0)), ([139], (179.5, 0, 0))],
         drop=[1],
         arrows=[[[-408, 0, 0], [-318, 0, 0]]]),
    step(PARTS, 140, 139, (0.12, -0.45, -0.95),  # 36
         "Bring the drive cable up from the bed and plug it into port B.",
         "Før drivkabelen opp fra lasteplanet og koble den til port B.",
         "Проведите кабель привода от кузова вверх и подключите его к порту B.",
         "Führe das Antriebskabel von der Ladefläche nach oben und stecke es in Anschluss B.",
         move=[([1, 121], (0, 0, 0))],
         arrows=[[[0, -128, 160], [4, -140, 118], [14, -175, 92], [14, -245, 90], [23, -268, 98], [29, -250, 120], [29, -213, 140]]]),
    step(PARTS, 140, 139, (-0.3, -0.85, -0.85),  # 37
         "Run the second 25 cm cable from the steering motor along the right edge of the EV3, beside the screen, into port A. No cable may hang down to the front axle.",
         "Før den andre kabelen på 25 cm fra styremotoren langs høyre kant av EV3-klossen, ved siden av skjermen, og inn i port A. Ingen kabel skal henge ned til forakselen.",
         "Проведите второй кабель 25 см от рулевого мотора вдоль правого края блока EV3, рядом с экраном, к порту A. Ни один кабель не должен свисать к передней оси.",
         "Führe das zweite 25-cm-Kabel vom Lenkmotor am rechten Rand des EV3-Steins entlang, neben dem Display, in Anschluss A. Kein Kabel darf zur Vorderachse herunterhängen.",
         move=[([54, 121], (0, 0, 0))],
         arrows=[[[0, -213, 495], [6, -262, 490], [55, -285, 435], [80, -274, 380], [80, -274, 210], [77, -285, 130], [64, -272, 100], [57, -218, 140]]]),
    step(PARTS, 140, 139, (-1, -0.55, 0.6),  # 38
         "Lift the truck once by the lower grey beams: the front axle must stay on. Set the front wheels straight by hand.",
         "Løft lastebilen én gang i de nederste grå bjelkene: forakselen skal henge på. Sett forhjulene rett for hånd.",
         "Один раз поднимите грузовик за нижние серые балки: передняя ось должна удержаться. Поставьте передние колёса рукой прямо.",
         "Hebe den Lkw einmal an den unteren grauen Balken an: Die Vorderachse muss halten. Stelle die Vorderräder von Hand gerade.",
         move=[([78, 83, *range(85, 115)], (0, 0, 0))],
         arrows=[[[-80, 70, 250], [-80, 14, 250]]]),
    step(PARTS, 140, 139, (-1, -0.55, 0.6),  # 39
         "To change the battery, unplug both cables and hold the EV3. Take off both left posts. Pull the EV3 out to the left.",
         "Når du skal bytte batteri, trekker du ut begge kablene og holder EV3-klossen. Ta av begge venstre stolper. Dra EV3-klossen ut mot venstre.",
         "Чтобы сменить батарею, отсоедините оба кабеля и придерживайте блок EV3. Снимите обе левые стойки. Выньте блок EV3 влево.",
         "Zum Batteriewechsel ziehst du beide Kabel heraus und hältst den EV3-Stein fest. Nimm beide linken Pfosten ab. Ziehe den EV3-Stein nach links heraus.",
         move=[([130, 131], (0, 0, 0))],
         arrows=[[[-112, -210, 200], [-215, -210, 200]], [[-112, -210, 360], [-215, -210, 360]]]),
]

cables = "2 × 25 cm"
notes = [
    ("You need the sets 45544 and 45560, no extra parts.",
     "Du trenger settene 45544 og 45560, ingen ekstra deler.",
     "Нужны наборы 45544 и 45560, других деталей не требуется.",
     "Du brauchst die Sets 45544 und 45560, keine weiteren Teile."),
    ("Fit the battery in the EV3 first. Later you must take two white posts off to reach it. The rechargeable pack and the plain cover both fit.",
     "Sett batteriet i EV3-klossen først. Senere må du ta av to hvite stolper for å nå det. Både det oppladbare batteriet og det vanlige dekselet passer.",
     "Сначала вставьте батарею в блок EV3. Позже для доступа к ней придётся снять две белые стойки. Подходят и аккумулятор, и обычная крышка.",
     "Setze zuerst den Akku oder die Batterien in den EV3-Stein. Später musst du dafür zwei weiße Pfosten abnehmen. Akku und normale Abdeckung passen beide."),
    ("Front, left and right are as seen by a driver. The front is where the EV3 stands, the bed is at the rear. Count all holes from the rear.",
     "Foran, venstre og høyre er slik en fører ser det. Foran er der EV3-klossen står, lasteplanet er bak. Tell alle hull bakfra.",
     "Перед, лево и право указаны, как их видит водитель. Перед там, где стоит блок EV3, кузов сзади. Все отверстия считайте сзади.",
     "Vorn, links und rechts gelten aus Sicht des Fahrers. Vorn ist dort, wo der EV3-Stein steht, die Ladefläche ist hinten. Zähle alle Löcher von hinten."),
    ("Positive speed on B drives the truck backwards. Use negative speed to drive forward.",
     "Positiv fart på B kjører lastebilen bakover. Bruk negativ fart for å kjøre fremover.",
     "Положительная скорость на B ведёт грузовик назад. Для движения вперёд задайте отрицательную скорость.",
     "Positive Geschwindigkeit an B fährt den Lkw rückwärts. Nimm negative Geschwindigkeit, um vorwärts zu fahren."),
    ("The motor turns only the right rear wheel, so the truck may pull to one side. Correct that with the steering.",
     "Motoren driver bare høyre bakhjul, så lastebilen kan trekke til én side. Rett det opp med styringen.",
     "Мотор вращает только правое заднее колесо, поэтому грузовик может уводить в сторону. Исправляйте это рулём.",
     "Der Motor dreht nur das rechte Hinterrad, darum kann der Lkw zur Seite ziehen. Gleiche das mit der Lenkung aus."),
    ("The steering has no stops. Start with straight front wheels and steer at most 15° to each side. Let motor A hold (brake) while driving, or the front axle can swing aside.",
     "Styringen har ingen stoppere. Start med rette forhjul og styr høyst 15° til hver side. La motor A holde (bremse) mens du kjører, ellers kan forakselen svinge til siden.",
     "У руля нет упоров. Начинайте с прямых передних колёс и поворачивайте не больше чем на 15° в каждую сторону. Во время езды мотор A должен удерживать положение (тормозить), иначе передняя ось может уйти в сторону.",
     "Die Lenkung hat keine Anschläge. Starte mit geraden Vorderrädern und lenke höchstens 15° zu jeder Seite. Lass Motor A beim Fahren halten (bremsen), sonst kann die Vorderachse zur Seite schwenken."),
]

if __name__ == "__main__":
    build(__file__, "Open Bed", steps, cables, notes, cover=[-1.23, -0.74, -0.78], front=[0.12, -0.2, 1], back=[-0.12, -0.2, -1], underside=[0.24, 1, 0.16])
