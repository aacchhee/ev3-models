"""Three Arm, a long race car of our own. 20 LDU per hole, +Z to the nose and +Y down."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ownguide import build, parts, step

# number part colour x y z rotation, in the order of the steps
PARTS = parts("""
1 32523 4 0 0 160 Yxz
2 32523 4 -20 0 160 Yxz
3 32523 4 20 0 160 Yxz
4 6558 1 -20 0 140 xyz
5 6558 1 20 0 180 XyZ
6 2780 0 -30 0 180 xyz
7 2780 0 30 0 140 xyz
8 95658 15 -60 0 0 XyZ
9 95658 15 60 0 0 XyZ
10 32278 15 -100 0 80 Yxz
11 32278 15 100 0 80 Yxz
12 2780 0 -90 0 200 xyz
13 2780 0 -90 0 220 xyz
14 2780 0 90 0 200 xyz
15 2780 0 90 0 220 xyz
16 32278 15 -80 0 340 Yxz
17 32278 15 80 0 340 Yxz
18 2780 0 -70 0 440 xyz
19 2780 0 -70 0 480 xyz
20 2780 0 70 0 440 xyz
21 2780 0 70 0 480 xyz
22 40490 71 -60 0 520 Yxz
23 40490 71 60 0 520 Yxz
24 2780 0 -70 0 520 xyz
25 2780 0 -70 0 560 xyz
26 2780 0 70 0 520 xyz
27 2780 0 70 0 560 xyz
28 32524 71 -80 0 560 Yxz
29 32524 71 80 0 560 Yxz
30 2780 0 -90 0 140 xyz
31 2780 0 -90 0 180 xyz
32 2780 0 90 0 140 xyz
33 2780 0 90 0 180 xyz
34 44294 71 -120 0 0 xyz
35 44294 71 120 0 0 xyz
36 3713 71 -120 0 0 zyX
37 3713 71 120 0 0 Zyx
38 2780 0 -70 -60 40 xyz
39 2780 0 -70 -60 80 xyz
40 2780 0 70 -60 40 xyz
41 2780 0 70 -60 80 xyz
42 95654 15 0 -60 -80 xyz
43 6558 1 0 -60 -100 xyz
44 6558 1 0 -60 -60 xyz
45 32316 71 -20 -60 -80 Yxz
46 32316 71 20 -60 -80 Yxz
47 6558 1 -40 -60 -120 XyZ
48 6558 1 -40 -60 -40 XyZ
49 6558 1 40 -60 -120 xyz
50 6558 1 40 -60 -40 xyz
51 32316 71 -40 -60 -80 Yxz
52 32316 71 40 -60 -80 Yxz
53 32316 71 -60 -60 -80 Yxz
54 32316 71 60 -60 -80 Yxz
55 2780 0 -70 -60 -100 xyz
56 2780 0 -70 -60 -60 xyz
57 2780 0 70 -60 -100 xyz
58 2780 0 70 -60 -60 xyz
59 32525 71 -80 -60 -20 Yxz
60 32525 71 80 -60 -20 Yxz
61 99455 15 0 -50 660 xzY
62 2780 0 -30 -60 640 xyz
63 2780 0 -30 -60 680 xyz
64 2780 0 30 -60 640 xyz
65 2780 0 30 -60 680 xyz
66 32316 0 -40 -60 640 Yxz
67 32316 0 40 -60 640 Yxz
68 2780 0 -50 -60 600 xyz
69 2780 0 -50 -60 660 xyz
70 2780 0 50 -60 600 xyz
71 2780 0 50 -60 660 xyz
72 32278 15 -60 -60 560 Yxz
73 32278 15 60 -60 560 Yxz
74 2780 0 -70 -60 460 xyz
75 2780 0 -70 -60 500 xyz
76 2780 0 70 -60 460 xyz
77 2780 0 70 -60 500 xyz
78 40490 71 -80 -60 460 Yxz
79 40490 71 80 -60 460 Yxz
80 2780 0 -90 -60 380 xyz
81 2780 0 -90 -60 540 xyz
82 2780 0 90 -60 380 xyz
83 2780 0 90 -60 540 xyz
84 2780 0 -70 -60 640 xyz
85 2780 0 70 -60 640 xyz
86 32184 0 -80 -60 640 yzx
87 32184 0 80 -60 640 yzx
88 43093 1 -80 -50 620 Yxz
89 43093 1 -80 -50 660 Yxz
90 43093 1 80 -50 620 Yxz
91 43093 1 80 -50 660 Yxz
92 40490 71 0 -40 620 Zyx
93 32525 71 0 -40 660 Zyx
94 95646 15 0 -160 460 XyZ
95 2780 0 -90 -160 380 xyz
96 2780 0 -90 -120 380 xyz
97 2780 0 -90 -160 540 xyz
98 2780 0 -90 -120 540 xyz
99 2780 0 90 -160 380 xyz
100 2780 0 90 -120 380 xyz
101 2780 0 90 -160 540 xyz
102 2780 0 90 -120 540 xyz
103 40490 71 -100 -80 380 ZXy
104 40490 71 -100 -80 540 ZXy
105 2780 0 -90 0 380 xyz
106 2780 0 -90 0 540 xyz
107 2780 0 90 0 380 xyz
108 2780 0 90 0 540 xyz
109 40490 71 100 -80 380 ZXy
110 40490 71 100 -80 540 ZXy
111 32316 71 -100 -20 680 xyz
112 32316 71 100 -20 680 xyz
113 43093 1 -100 -10 640 yXz
114 43093 1 -100 -10 680 yXz
115 43093 1 100 -10 640 yXz
116 43093 1 100 -10 680 yXz
117 32184 0 -100 0 660 yzx
118 32184 0 100 0 660 yzx
119 32316 71 0 -20 680 xyz
120 2780 0 0 -10 680 yXz
121 60483 0 0 0 660 xyz
122 32073 71 0 -20 660 yXz
123 3713 71 0 20 660 xzY
124 3673 71 -100 -10 720 yXz
125 3673 71 0 -10 720 yXz
126 3673 71 100 -10 720 yXz
127 32525 71 0 0 720 Zyx
128 3713 71 -80 0 660 zyX
129 3713 71 80 0 660 Zyx
130 3706 0 -130 0 660 xyz
131 3706 0 130 0 660 xyz
132 3713 71 -120 0 660 zyX
133 3713 71 120 0 660 Zyx
134 56908 71 -150 0 660 zyX
135 41897 0 -150 0 660 zyX
136 56908 71 150 0 660 Zyx
137 41897 0 150 0 660 Zyx
138 32123b 14 -175 0 660 zyX
139 32123b 14 175 0 660 Zyx
140 3673 71 -100 -30 660 yXz
141 3673 71 100 -30 660 yXz
142 56908 71 -150 0 0 zyX
143 41897 0 -150 0 0 zyX
144 56908 71 150 0 0 Zyx
145 41897 0 150 0 0 Zyx
146 32123b 14 -175 0 0 zyX
147 32123b 14 175 0 0 Zyx
""")

steps = [
    step(PARTS, 1, 7, (0.12, -1, -0.7),  # 1
         "Lay three red 3L beams side by side. Push a long blue pin, long end first, through one end hole from the left and through the other end hole from the right. Push a black pin into the free end hole on each side.",
         "Legg tre røde 3L-bjelker side ved side. Trykk en lang blå pinne, lang ende først, gjennom det ene endehullet fra venstre og en gjennom det andre endehullet fra høyre. Trykk en svart pinne inn i det ledige endehullet på hver side.",
         "Положите рядом три красные балки 3L. Вставьте длинный синий штифт длинным концом слева через одно крайнее отверстие, другой справа через второе крайнее отверстие. Вставьте с каждой стороны в свободное крайнее отверстие чёрный штифт.",
         "Lege drei rote 3L-Balken nebeneinander. Schiebe einen langen blauen Stift mit dem langen Ende von links durch das eine Endloch und einen von rechts durch das andere. Stecke auf jeder Seite einen schwarzen Stift in das freie Endloch.",
         move=[([1], (0, 0, 0)), ([2], (-50, 0, 0)), ([3], (50, 0, 0)), ([4, 6], (-125, 0, 0)), ([5, 7], (125, 0, 0))]),
    step(PARTS, 8, 9, (-0.26, -0.35, -0.97),  # 2
         "Set a large motor on each side, red hubs at the rear. Press the first and last hole of each inner foot onto the pins of the red bridge.",
         "Sett en stor motor på hver side med de røde navene bak. Trykk det første og det siste hullet i hver indre fot på pinnene i den røde broen.",
         "Поставьте с каждой стороны по большому мотору красными ступицами назад. Наденьте каждый внутренним креплением, первым и последним отверстием, на штифты красного мостика.",
         "Setze auf jede Seite einen großen Motor, die roten Naben nach hinten. Drücke das erste und letzte Loch jedes inneren Fußes auf die Stifte der roten Brücke.",
         move=[([8], (-66, 0, 0)), ([9], (66, 0, 0))]),
    step(PARTS, 10, 17, (0.5, -0.55, 0.87),  # 3
         "Build a long rail for each side on the table. Push two black pins from the inside into the last two holes of a white 15L beam. Press a second white 15L beam onto them with its first two holes.",
         "Bygg en lang skinne til hver side på bordet. Trykk to svarte pinner fra innsiden inn i de to siste hullene på en hvit 15L-bjelke. Trykk en ny hvit 15L-bjelke på dem med de to første hullene.",
         "Соберите на столе длинную балку для каждой стороны. Вставьте изнутри два чёрных штифта в последние два отверстия белой балки 15L. Наденьте на них вторую белую балку 15L первыми двумя отверстиями.",
         "Baue auf dem Tisch für jede Seite eine lange Schiene. Stecke von innen zwei schwarze Stifte in die letzten beiden Löcher eines weißen 15L-Balkens. Drücke darauf einen zweiten weißen 15L-Balken mit den ersten beiden Löchern.",
         show=range(10, 18),
         move=[([10, 11], (0, 0, 0)), ([12, 13], (50, 0, 0)), ([16], (105, 0, 0)), ([14, 15], (-50, 0, 0)), ([17], (-105, 0, 0))],
         apart=[([11, 14, 15, 17], (230, 0, 0))]),
    step(PARTS, 18, 23, (0.5, -0.55, 0.87),  # 4
         "Push black pins from the inside into holes 1 and 3 of each front white beam, counted from the front. Press a grey 9L beam onto each pair with its rear holes 1 and 3.",
         "Trykk svarte pinner fra innsiden inn i hull 1 og 3 på hver fremre hvite bjelke, talt forfra. Trykk en grå 9L-bjelke på hvert par med hull 1 og 3 bakfra.",
         "Вставьте изнутри чёрные штифты в отверстия 1 и 3 каждой передней белой балки, считая спереди. Наденьте на каждую пару серую балку 9L отверстиями 1 и 3, считая сзади.",
         "Stecke von innen schwarze Stifte in Loch 1 und 3 jedes vorderen weißen Balkens, von vorn gezählt. Drücke auf jedes Paar einen grauen 9L-Balken mit Loch 1 und 3 von hinten.",
         show=range(10, 18),
         move=[([18], (50, 0, 0)), ([19], (50, 0, 0)), ([20], (-50, 0, 0)), ([21], (-50, 0, 0)), ([22], (113.8, 0, 0)), ([23], (-113.8, 0, 0))],
         apart=[([11, 14, 15, 17, 20, 21, 23], (230, 0, 0))]),
    step(PARTS, 24, 29, (0.26, -0.55, 0.97),  # 5
         "Push black pins from the outside into holes 3 and 5 of each grey 9L beam, counted from the front. Press a grey 7L beam onto each pair with its rear holes 2 and 4. It sits right in front of the white beam.",
         "Trykk svarte pinner utenfra inn i hull 3 og 5 på hver grå 9L-bjelke, talt forfra. Trykk en grå 7L-bjelke på hvert par med hull 2 og 4 bakfra. Den sitter rett foran den hvite bjelken.",
         "Вставьте снаружи чёрные штифты в отверстия 3 и 5 каждой серой балки 9L, считая спереди. Наденьте на каждую пару серую балку 7L отверстиями 2 и 4, считая сзади. Она стоит прямо перед белой балкой.",
         "Stecke von außen schwarze Stifte in Loch 3 und 5 jedes grauen 9L-Balkens, von vorn gezählt. Drücke auf jedes Paar einen grauen 7L-Balken mit Loch 2 und 4 von hinten. Er sitzt direkt vor dem weißen Balken.",
         show=range(10, 24),
         move=[([24], (-50, 0, 0)), ([25], (-50, 0, 0)), ([26], (50, 0, 0)), ([27], (50, 0, 0)), ([28], (-109.8, 0, 0)), ([29], (109.8, 0, 0))],
         apart=[([11, 14, 15, 17, 20, 21, 23, 26, 27, 29], (60, 0, 0))]),
    step(PARTS, 30, 33, (-0.26, -0.55, -0.97),  # 6
         "Push black pins from the outside into the first and last hole of each outer foot of the motors. Press one long rail onto each side with holes 11 and 13 of its rear white beam. The grey ends are at the front.",
         "Trykk svarte pinner utenfra inn i det første og det siste hullet i hver ytre fot på motorene. Trykk én lang skinne på hver side med hull 11 og 13 i den bakre hvite bjelken. De grå endene er foran.",
         "Вставьте снаружи чёрные штифты в первое и последнее отверстие каждого внешнего крепления моторов. Наденьте с каждой стороны по длинной балке отверстиями 11 и 13 её задней белой части. Серые концы находятся спереди.",
         "Stecke von außen schwarze Stifte in das erste und letzte Loch jedes äußeren Fußes der Motoren. Drücke auf jede Seite eine lange Schiene mit Loch 11 und 13 ihres hinteren weißen Balkens. Die grauen Enden sind vorn.",
         move=[([10, 12, 13, 16, 18, 19, 22, 24, 25, 28], (-110, 0, 0)), ([11, 14, 15, 17, 20, 21, 23, 26, 27, 29], (110, 0, 0)), ([30, 31], (-50, 0, 0)), ([32, 33], (50, 0, 0))],
         drop=[7]),
    step(PARTS, 34, 37, (-0.5, -0.55, -0.87),  # 7
         "Push a 7L axle from the outside through hole 4 of each rail into the motor, until four hole lengths stay outside. Slide a grey bush up to each rail. Turn both red hubs by hand: if one rubs, pull the rail out a little.",
         "Skyv en 7L-aksel utenfra gjennom hull 4 i hver skinne og inn i motoren, til fire hullengder står utenfor. Skyv en grå bøssing helt inntil hver skinne. Drei begge de røde navene for hånd: hvis et nav gnir, trekker du skinnen litt ut.",
         "Вставьте снаружи ось 7L через отверстие 4 каждой балки в мотор так, чтобы снаружи остались четыре модуля. Наденьте серую втулку вплотную к каждой балке. Поверните обе красные ступицы рукой: если ступица трётся, немного отодвиньте балку.",
         "Schiebe von außen eine 7L-Achse durch Loch 4 jeder Schiene in den Motor, bis vier Lochlängen außen bleiben. Schiebe eine graue Buchse bis an jede Schiene. Drehe beide roten Naben von Hand: Reibt eine, ziehe die Schiene etwas nach außen.",
         move=[([34], (-99.3, 0, 0)), ([35], (99.3, 0, 0)), ([36], (-206.8, 0, 0)), ([37], (206.8, 0, 0))]),
    step(PARTS, 38, 41, (-0.26, -0.55, -0.97),  # 8
         "On the outer side of each motor there is a raised row of three holes. Push a black pin into its first and last hole.",
         "På yttersiden av hver motor er det en hevet rad med tre hull. Trykk en svart pinne inn i det første og det siste hullet.",
         "На внешней стороне каждого мотора есть приподнятый ряд из трёх отверстий. Вставьте чёрный штифт в его первое и последнее отверстие.",
         "Außen an jedem Motor ist eine erhöhte Reihe mit drei Löchern. Stecke einen schwarzen Stift in ihr erstes und letztes Loch.",
         move=[([38], (-50, 0, 0)), ([39], (-50, 0, 0)), ([40], (50, 0, 0)), ([41], (50, 0, 0))]),
    step(PARTS, 42, 46, (-0.5, -0.55, 0.87),  # 9
         "Take the infrared sensor to the table, its dark window to the rear. Push two long blue pins halfway through the first and last hole of its foot. Press a grey 5L beam onto each side with holes 2 and 4.",
         "Ta den infrarøde sensoren til bordet med det mørke vinduet bakover. Trykk to lange blå pinner halvveis gjennom det første og det siste hullet i foten. Trykk en grå 5L-bjelke på hver side med hull 2 og 4.",
         "Возьмите инфракрасный датчик на стол тёмным окном назад. Вставьте два длинных синих штифта до середины через первое и последнее отверстие его крепления. Наденьте с каждой стороны серую балку 5L отверстиями 2 и 4.",
         "Nimm den Infrarotsensor auf den Tisch, sein dunkles Fenster nach hinten. Schiebe zwei lange blaue Stifte halb durch das erste und letzte Loch seines Fußes. Drücke auf jede Seite einen grauen 5L-Balken mit Loch 2 und 4.",
         show=range(42, 47),
         move=[([43], (-72, 0, 0)), ([44], (-72, 0, 0)), ([45], (-127.8, 0, 0)), ([46], (48, 0, 0))],
         drop=[3]),
    step(PARTS, 47, 54, (0.25, -1.2, 0.8),  # 10
         "Push long blue pins, short end first, into the end holes of each grey beam. Press two more grey 5L beams onto each pair of pins, one after the other.",
         "Trykk lange blå pinner, kort ende først, inn i endehullene på hver grå bjelke. Trykk to nye grå 5L-bjelker på hvert par pinner, én etter én.",
         "Вставьте длинные синие штифты коротким концом в крайние отверстия каждой серой балки. Наденьте на каждую пару штифтов ещё по две серые балки 5L, одну за другой.",
         "Stecke lange blaue Stifte mit dem kurzen Ende in die Endlöcher jedes grauen Balkens. Drücke auf jedes Stiftpaar zwei weitere graue 5L-Balken, einen nach dem anderen.",
         show=range(42, 47),
         move=[([47], (-52, 0, 0)), ([48], (-52, 0, 0)), ([49], (52, 0, 0)), ([50], (52, 0, 0)), ([51], (-127.8, 0, 0)), ([52], (127.8, 0, 0)), ([53], (-163.6, 0, 0)), ([54], (163.6, 0, 0))],
         drop=[3]),
    step(PARTS, 55, 59, (-0.71, -0.85, 0.71),  # 11
         "Push black pins from the outside into holes 2 and 4 of each outer beam. On the left, press a grey 11L beam onto them with its own holes 2 and 4. Its long end points forward.",
         "Trykk svarte pinner utenfra inn i hull 2 og 4 på hver ytre bjelke. På venstre side trykker du en grå 11L-bjelke på dem med sine egne hull 2 og 4. Den lange enden peker fremover.",
         "Вставьте снаружи чёрные штифты в отверстия 2 и 4 каждой внешней балки. Слева наденьте на них серую балку 11L её отверстиями 2 и 4. Длинный конец смотрит вперёд.",
         "Stecke von außen schwarze Stifte in Loch 2 und 4 jedes äußeren Balkens. Drücke links einen grauen 11L-Balken mit seinen Löchern 2 und 4 darauf. Das lange Ende zeigt nach vorn.",
         show=range(42, 55),
         move=[([55], (-50, 0, 0)), ([56], (-50, 0, 0)), ([57], (50, 0, 0)), ([58], (50, 0, 0)), ([59], (-116, 0, 0))]),
    step(PARTS, 60, 59, (-0.5, -0.55, -0.87),  # 12
         "Hold the sensor behind the motors, its window to the rear. Press the long grey beam from the left onto the two motor pins with holes 9 and 11.",
         "Hold sensoren bak motorene med vinduet bakover. Trykk den lange grå bjelken fra venstre på de to motorpinnene med hull 9 og 11.",
         "Держите датчик позади моторов окном назад. Наденьте длинную серую балку слева на два штифта мотора отверстиями 9 и 11.",
         "Halte den Sensor hinter die Motoren, das Fenster nach hinten. Drücke den langen grauen Balken von links mit Loch 9 und 11 auf die beiden Motorstifte.",
         move=[(range(42, 60), (-66, 0, 0))]),
    step(PARTS, 60, 60, (0.5, -0.55, -0.87),  # 13
         "On the right, press another grey 11L beam onto all four pins. Holes 2 and 4 go onto the sensor, holes 9 and 11 onto the motor.",
         "På høyre side trykker du en ny grå 11L-bjelke på alle fire pinnene. Hull 2 og 4 går på sensoren, hull 9 og 11 på motoren.",
         "Справа наденьте ещё одну серую балку 11L на все четыре штифта. Отверстия 2 и 4 садятся на датчик, 9 и 11 на мотор.",
         "Drücke rechts einen weiteren grauen 11L-Balken auf alle vier Stifte. Loch 2 und 4 kommen auf den Sensor, Loch 9 und 11 auf den Motor.",
         move=[([60], (66, 0, 0))]),
    step(PARTS, 61, 60, (0.5, -1.2, -0.6),  # 14
         "Plug the 50 cm cable into the sensor along the green line. Its socket faces the front. Run the cable forward between the two motors, above the axles.",
         "Koble kabelen på 50 cm til sensoren langs den grønne linjen. Kontakten vender fremover. Før kabelen fremover mellom de to motorene, over akslene.",
         "Подключите к датчику кабель 50 см вдоль зелёной линии. Его гнездо смотрит вперёд. Проведите кабель вперёд между двумя моторами, над осями.",
         "Stecke das 50-cm-Kabel entlang der grünen Linie in den Sensor. Seine Buchse zeigt nach vorn. Führe das Kabel zwischen den beiden Motoren nach vorn, über den Achsen.",
         move=[([42], (0, 0, 0))],
         arrows=[[[0, -75, 300], [0, -70, 200], [0, -75, 80], [0, -60, -18]]]),
    step(PARTS, 61, 65, (-0.5, -0.55, -0.87),  # 15
         "Build the steering unit on the table. Hold the medium motor upright, red output down, the tab with three holes to the front. Push two black pins into each side, next to the red output.",
         "Bygg styreenheten på bordet. Hold den mellomstore motoren loddrett med den røde utgangen ned og fliken med tre hull foran. Trykk to svarte pinner inn på hver side, ved den røde utgangen.",
         "Соберите на столе рулевой узел. Держите средний мотор вертикально, красным выходом вниз, выступом с тремя отверстиями вперёд. Вставьте с каждой стороны по два чёрных штифта рядом с красным выходом.",
         "Baue auf dem Tisch die Lenkeinheit. Halte den mittleren Motor senkrecht, den roten Abtrieb nach unten, die Lasche mit drei Löchern nach vorn. Stecke auf jeder Seite zwei schwarze Stifte neben dem roten Abtrieb ein.",
         show=range(61, 66),
         move=[([62], (-50, 0, 0)), ([63], (-50, 0, 0)), ([64], (50, 0, 0)), ([65], (50, 0, 0))],
         drop=[4]),
    step(PARTS, 66, 71, (-0.5, -0.55, -0.87),  # 16
         "Press a black 5L beam onto each side with holes 3 and 5. The free end points to the rear. Push black pins from the outside into holes 1 and 4.",
         "Trykk en svart 5L-bjelke på hver side med hull 3 og 5. Den frie enden peker bakover. Trykk svarte pinner utenfra inn i hull 1 og 4.",
         "Наденьте с каждой стороны чёрную балку 5L отверстиями 3 и 5. Свободный конец смотрит назад. Вставьте снаружи чёрные штифты в отверстия 1 и 4.",
         "Drücke auf jede Seite einen schwarzen 5L-Balken mit Loch 3 und 5. Das freie Ende zeigt nach hinten. Stecke von außen schwarze Stifte in Loch 1 und 4.",
         show=range(61, 66),
         move=[([66], (-55.8, 0, 0)), ([67], (55.8, 0, 0)), ([68], (-105.8, 0, 0)), ([69], (-105.8, 0, 0)), ([70], (105.8, 0, 0)), ([71], (105.8, 0, 0))]),
    step(PARTS, 72, 77, (-0.5, -0.55, -0.87),  # 17
         "Press a white 15L beam onto these pins on each side with holes 10 and 13. Push black pins from the outside into holes 3 and 5.",
         "Trykk en hvit 15L-bjelke på disse pinnene på hver side med hull 10 og 13. Trykk svarte pinner utenfra inn i hull 3 og 5.",
         "Наденьте на эти штифты с каждой стороны белую балку 15L отверстиями 10 и 13. Вставьте снаружи чёрные штифты в отверстия 3 и 5.",
         "Drücke auf jeder Seite einen weißen 15L-Balken mit Loch 10 und 13 auf diese Stifte. Stecke von außen schwarze Stifte in Loch 3 und 5.",
         show=range(61, 72),
         move=[([72], (-66, 0, 0)), ([73], (66, 0, 0)), ([74], (-116, 0, 0)), ([75], (-116, 0, 0)), ([76], (116, 0, 0)), ([77], (116, 0, 0))]),
    step(PARTS, 78, 83, (-0.71, -0.55, -0.71),  # 18
         "Press a grey 9L beam onto these pins on each side with holes 5 and 7. Push a black pin from the outside into both end holes.",
         "Trykk en grå 9L-bjelke på disse pinnene på hver side med hull 5 og 7. Trykk en svart pinne utenfra inn i begge endehullene.",
         "Наденьте на эти штифты с каждой стороны серую балку 9L отверстиями 5 и 7. Вставьте снаружи по чёрному штифту в оба крайних отверстия.",
         "Drücke auf jeder Seite einen grauen 9L-Balken mit Loch 5 und 7 auf diese Stifte. Stecke von außen einen schwarzen Stift in beide Endlöcher.",
         show=range(61, 78),
         move=[([78], (-63.8, 0, 0)), ([79], (63.8, 0, 0)), ([80], (-113.8, 0, 0)), ([81], (-113.8, 0, 0)), ([82], (113.8, 0, 0)), ([83], (113.8, 0, 0))]),
    step(PARTS, 84, 91, (-0.71, -0.55, -0.71),  # 19
         "Push a black pin from the outside into hole 4 of each white beam, counted from the front. Press a black block onto it with its middle hole. Push two blue axle pins, cross end first, from below into each block.",
         "Trykk en svart pinne utenfra inn i hull 4 på hver hvite bjelke, talt forfra. Trykk en svart kloss på den med midthullet. Trykk to blå akselpinner, kryssenden først, nedenfra inn i hver kloss.",
         "Вставьте снаружи чёрный штифт в отверстие 4 каждой белой балки, считая спереди. Наденьте на него чёрный блок средним отверстием. Вставьте снизу в каждый блок два синих осевых штифта крестовым концом.",
         "Stecke von außen einen schwarzen Stift in Loch 4 jedes weißen Balkens, von vorn gezählt. Drücke einen schwarzen Block mit dem mittleren Loch darauf. Stecke von unten zwei blaue Achsstifte mit dem Kreuzende in jeden Block.",
         show=range(61, 84),
         move=[([84], (-50, 0, 0)), ([85], (50, 0, 0)), ([86], (-101.8, 0, 0)), ([87], (101.8, 0, 0)), ([88], (-101.8, 49.4, 0)), ([89], (-101.8, 49.4, 0)), ([90], (101.8, 49.4, 0)), ([91], (101.8, 49.4, 0))]),
    step(PARTS, 92, 93, (-0.9, 0.7, 0.4),  # 20
         "Press a grey 9L beam from below onto the two rear blue pins with its end holes. Press a grey 11L beam onto the two front blue pins with holes 2 and 10.",
         "Trykk en grå 9L-bjelke nedenfra på de to bakre blå pinnene med endehullene. Trykk en grå 11L-bjelke på de to fremre blå pinnene med hull 2 og 10.",
         "Наденьте снизу серую балку 9L крайними отверстиями на два задних синих штифта. Наденьте серую балку 11L отверстиями 2 и 10 на два передних синих штифта.",
         "Drücke von unten einen grauen 9L-Balken mit den Endlöchern auf die beiden hinteren blauen Stifte. Drücke einen grauen 11L-Balken mit Loch 2 und 10 auf die beiden vorderen blauen Stifte.",
         show=range(61, 92),
         move=[([92], (0, 63.8, 0)), ([93], (0, 66, 0))]),
    step(PARTS, 94, 102, (-0.2, -1.2, -0.7),  # 21
         "Take the EV3 with the battery fitted. Each long side has two upright rows of three holes. Push black pins into the top and bottom hole of every row.",
         "Ta EV3-klossen med batteriet på plass. Hver langside har to loddrette rader med tre hull. Trykk svarte pinner inn i det øverste og det nederste hullet i hver rad.",
         "Возьмите блок EV3 с установленной батареей. На каждой длинной стороне два вертикальных ряда по три отверстия. Вставьте чёрные штифты в верхнее и нижнее отверстие каждого ряда.",
         "Nimm den EV3-Stein mit eingesetzter Batterie. Jede lange Seite hat zwei senkrechte Reihen mit drei Löchern. Stecke schwarze Stifte in das oberste und unterste Loch jeder Reihe.",
         show=range(94, 103),
         move=[([95], (-50, 0, 0)), ([96], (-50, 0, 0)), ([97], (-50, 0, 0)), ([98], (-50, 0, 0)), ([99], (50, 0, 0)), ([100], (50, 0, 0)), ([101], (50, 0, 0)), ([102], (50, 0, 0))]),
    step(PARTS, 103, 102, (-0.55, -0.35, 0.87),  # 22
         "Turn the EV3: screen up, ports A–D to the rear. Hold the steering unit with its motor to the front. Lower the EV3 onto its rails, right behind the motor.",
         "Snu EV3-klossen: skjermen opp, port A–D bakover. Hold styreenheten med motoren foran. Senk EV3-klossen ned på skinnene, rett bak motoren.",
         "Поверните блок EV3: экран вверх, порты A–D назад. Держите рулевой узел мотором вперёд. Опустите блок EV3 на его балки, прямо за мотором.",
         "Drehe den EV3-Stein: Display nach oben, Anschlüsse A–D nach hinten. Halte die Lenkeinheit mit dem Motor nach vorn. Senke den EV3-Stein auf ihre Schienen, direkt hinter dem Motor.",
         show=range(61, 103),
         move=[(range(94, 103), (0, -120, 0))],
         arrows=[[[-80, -178, 400], [-80, -72, 400]], [[-80, -178, 520], [-80, -72, 520]]]),
    step(PARTS, 103, 104, (-0.71, -0.35, 0.71),  # 23
         "Press two grey 9L beams upright onto the left side, the left uprights. Holes 1 and 3, counted from the top, go onto the EV3. Hole 6 goes onto the pin of the steering unit.",
         "Trykk to grå 9L-bjelker loddrett på venstre side, de venstre stolpene. Hull 1 og 3, talt ovenfra, går på EV3-klossen. Hull 6 går på pinnen i styreenheten.",
         "Наденьте слева вертикально две серые балки 9L, это левые стойки. Отверстия 1 и 3, считая сверху, садятся на блок EV3. Отверстие 6 садится на штифт рулевого узла.",
         "Drücke links zwei graue 9L-Balken senkrecht auf, die linken Pfosten. Loch 1 und 3, von oben gezählt, kommen auf den EV3-Stein. Loch 6 kommt auf den Stift der Lenkeinheit.",
         show=range(61, 105),
         move=[([103], (-66, 0, 0)), ([104], (-66, 0, 0))]),
    step(PARTS, 105, 108, (-0.26, -0.55, 0.97),  # 24
         "Count the holes from the front here. Push a black pin from the outside into hole 6 of each front white beam and into hole 5 of each grey 7L beam.",
         "Tell hullene forfra her. Trykk en svart pinne utenfra inn i hull 6 på hver fremre hvite bjelke og i hull 5 på hver grå 7L-bjelke.",
         "Здесь считайте отверстия спереди. Вставьте снаружи по чёрному штифту в отверстие 6 каждой передней белой балки и в отверстие 5 каждой серой балки 7L.",
         "Zähle die Löcher hier von vorn. Stecke von außen je einen schwarzen Stift in Loch 6 jedes vorderen weißen Balkens und in Loch 5 jedes grauen 7L-Balkens.",
         show=range(1, 61),
         move=[([105], (-50, 0, 0)), ([106], (-50, 0, 0)), ([107], (50, 0, 0)), ([108], (50, 0, 0))]),
    step(PARTS, 109, 108, (-0.75, -0.75, 0.75),  # 25
         "Hold EV3 and steering unit together and move them in from the left, the motor to the front. Press the lowest hole of each upright onto its pin. The sensor cable runs under the EV3 to the front.",
         "Hold EV3-klossen og styreenheten sammen og før dem inn fra venstre med motoren foran. Trykk det nederste hullet i hver stolpe på pinnen. Sensorkabelen går under EV3-klossen og fremover.",
         "Держите блок EV3 и рулевой узел вместе и подведите их слева, мотором вперёд. Наденьте каждую стойку самым нижним отверстием на её штифт. Кабель датчика проходит под блоком EV3 вперёд.",
         "Halte EV3-Stein und Lenkeinheit zusammen und führe sie von links ein, den Motor nach vorn. Drücke jeden Pfosten mit dem untersten Loch auf seinen Stift. Das Sensorkabel läuft unter dem EV3-Stein nach vorn.",
         move=[(range(61, 105), (-66, 0, 0))]),
    step(PARTS, 109, 110, (0.5, -0.35, 0.87),  # 26
         "Press two grey 9L beams upright onto the right side with holes 1, 3, 6 and 9, counted from the top. Lift the car at both ends. If the middle sags, press all pins of the rails in again.",
         "Trykk to grå 9L-bjelker loddrett på høyre side med hull 1, 3, 6 og 9, talt ovenfra. Løft bilen i begge ender. Hvis midten siger, trykker du alle pinnene i skinnene inn igjen.",
         "Наденьте справа вертикально две серые балки 9L отверстиями 1, 3, 6 и 9, считая сверху. Поднимите машину за оба конца. Если середина прогибается, снова прижмите все штифты длинных балок.",
         "Drücke rechts zwei graue 9L-Balken senkrecht mit Loch 1, 3, 6 und 9 auf, von oben gezählt. Hebe das Auto an beiden Enden an. Hängt die Mitte durch, drücke alle Stifte der Schienen noch einmal ein.",
         move=[([109], (63.8, 0, 0)), ([110], (63.8, 0, 0))]),
    step(PARTS, 111, 118, (-0.35, 1.05, -0.85),  # 27
         "Build the front axle on the table, seen here from below. Push blue axle pins, round end first, from below into holes 1 and 3 of two grey 5L beams. Press a black block onto each pair of cross ends.",
         "Bygg forakselen på bordet, her sett nedenfra. Trykk blå akselpinner, rund ende først, nedenfra inn i hull 1 og 3 på to grå 5L-bjelker. Trykk en svart kloss på hvert par kryssender.",
         "Соберите на столе передний мост, здесь вид снизу. Вставьте снизу синие осевые штифты круглым концом в отверстия 1 и 3 двух серых балок 5L. Наденьте на каждую пару крестовых концов чёрный блок.",
         "Baue die Vorderachse auf dem Tisch, hier von unten gesehen. Stecke von unten blaue Achsstifte mit dem runden Ende in Loch 1 und 3 von zwei grauen 5L-Balken. Drücke auf jedes Paar Kreuzenden einen schwarzen Block.",
         show=range(111, 119),
         move=[([111, 112], (0, 0, 0)), (range(113, 117), (0, 55, 0)), ([117, 118], (0, 115, 0))]),
    step(PARTS, 119, 123, (-0.35, 1.05, -0.85),  # 28
         "Push a black pin from below into hole 3 of a third grey 5L beam. Press a black 2L lever onto it with its round hole, the cross hole under hole 2. Push a 5L axle, grey bush at its lower end, up through both.",
         "Trykk en svart pinne nedenfra inn i hull 3 på en tredje grå 5L-bjelke. Trykk det runde hullet på en svart 2L-arm på den, med krysshullet under hull 2. Skyv en 5L-aksel med en grå bøssing nederst opp gjennom begge.",
         "Вставьте снизу чёрный штифт в отверстие 3 третьей серой балки 5L. Наденьте на него чёрный рычаг 2L круглым отверстием, крестовое отверстие под отверстием 2. Проведите через оба снизу вверх ось 5L с серой втулкой на нижнем конце.",
         "Stecke von unten einen schwarzen Stift in Loch 3 eines dritten grauen 5L-Balkens. Drücke einen schwarzen 2L-Hebel mit dem runden Loch darauf, das Kreuzloch unter Loch 2. Schiebe eine 5L-Achse mit einer grauen Buchse am unteren Ende von unten durch beide.",
         show=range(111, 119),
         move=[([119], (0, 0, 0)), ([120], (0, 50, 0)), ([121], (0, 118, 0)), ([122, 123], (0, 245, 0))]),
    step(PARTS, 124, 127, (-0.35, 1.05, -0.85),  # 29
         "Push a smooth grey pin from below into the front hole of all three beams. Press a grey 11L beam onto these pins with holes 1, 6 and 11. The three arms must swing easily together.",
         "Trykk en glatt grå pinne nedenfra inn i det fremste hullet på alle tre bjelkene. Trykk en grå 11L-bjelke på disse pinnene med hull 1, 6 og 11. De tre armene skal svinge lett sammen.",
         "Вставьте снизу гладкий серый штифт в самое переднее отверстие всех трёх балок. Наденьте на эти штифты серую балку 11L отверстиями 1, 6 и 11. Три рычага должны легко качаться вместе.",
         "Stecke von unten einen glatten grauen Stift in das vorderste Loch aller drei Balken. Drücke einen grauen 11L-Balken mit Loch 1, 6 und 11 auf diese Stifte. Die drei Arme müssen leicht zusammen schwenken.",
         show=range(111, 124),
         move=[(range(124, 127), (0, 55, 0)), ([127], (0, 110, 0))]),
    step(PARTS, 128, 133, (-0.35, 0.7, -0.9),  # 30
         "Hold a grey bush inside each black block and push a 6L axle through both from the outside. Its end is flush with the bush. Slide on another grey bush outside and check that both axles turn freely.",
         "Hold en grå bøssing på innsiden av hver svarte kloss og skyv en 6L-aksel utenfra gjennom begge. Enden er jevn med bøssingen. Skyv på en ny grå bøssing utenfor og sjekk at begge akslene går lett rundt.",
         "Держите серую втулку с внутренней стороны каждого чёрного блока и проведите снаружи через оба ось 6L. Её конец вровень с втулкой. Наденьте снаружи ещё одну серую втулку и проверьте, что обе оси свободно вращаются.",
         "Halte eine graue Buchse an die Innenseite jedes schwarzen Blocks und schiebe von außen eine 6L-Achse durch beide. Ihr Ende ist bündig mit der Buchse. Schiebe außen eine weitere graue Buchse auf und prüfe, ob sich beide Achsen frei drehen.",
         show=range(111, 128),
         move=[([128, 129], (0, 0, 0)), ([130], (-105, 0, 0)), ([131], (105, 0, 0)), ([132], (-215, 0, 0)), ([133], (215, 0, 0))]),
    step(PARTS, 134, 139, (-0.35, -0.7, -0.9),  # 31
         "Put the tyres on the rims. Slide on both front wheels, deep side out, up to the grey bush. Lock each one with a yellow half bush.",
         "Sett dekkene på felgene. Skyv på begge forhjulene med den dype siden ut, helt inntil den grå bøssingen. Lås hvert hjul med en gul halvbøssing.",
         "Наденьте шины на диски. Наденьте оба передних колеса глубокой стороной наружу до серой втулки. Закрепите каждое жёлтой полувтулкой.",
         "Ziehe die Reifen auf die Felgen. Schiebe beide Vorderräder mit der tiefen Seite nach außen bis an die graue Buchse. Sichere jedes mit einer gelben halben Buchse.",
         show=range(111, 134),
         move=[([134, 135], (-115.5, 0, 0)), ([136, 137], (115.5, 0, 0)), ([138], (-173.3, 0, 0)), ([139], (173.3, 0, 0))],
         drop=[1, 4]),
    step(PARTS, 140, 141, (0.26, -0.35, 0.97),  # 32
         "Stand a smooth grey pin in hole 2 of both outer arms. Lift the car and push the front axle up from below, the arms straight ahead. The pins go into the ends of the grey 11L beam, the axle into the red output.",
         "Sett en glatt grå pinne i hull 2 på begge de ytre armene. Løft bilen og skyv forakselen opp nedenfra med armene rett frem. Pinnene går inn i endene av den grå 11L-bjelken, akselen inn i den røde utgangen.",
         "Вставьте гладкий серый штифт в отверстие 2 обоих внешних рычагов. Поднимите машину и подведите передний мост снизу, рычаги смотрят прямо вперёд. Штифты входят в концы серой балки 11L, ось в красный выход.",
         "Stecke einen glatten grauen Stift in Loch 2 der beiden äußeren Arme. Hebe das Auto an und schiebe die Vorderachse von unten hoch, die Arme gerade nach vorn. Die Stifte kommen in die Enden des grauen 11L-Balkens, die Achse in den roten Abtrieb.",
         move=[(range(111, 140), (0, 130, 0)), ([140, 141], (0, 65, 0))]),
    step(PARTS, 142, 147, (0.3, -0.6, -0.95),  # 33
         "Slide on both rear wheels, deep side out, up to the grey bushes, and lock each with a yellow half bush. Turn all wheels by hand: no tyre may touch the frame. Pull both rear wheels gently outwards: the axles must hold in the motors.",
         "Skyv på begge bakhjulene med den dype siden ut, helt inntil de grå bøssingene, og lås hvert hjul med en gul halvbøssing. Drei alle hjulene for hånd: ingen dekk skal berøre rammen. Dra begge bakhjulene lett utover: akslene må sitte fast i motorene.",
         "Наденьте оба задних колеса глубокой стороной наружу вплотную к серым втулкам и закрепите каждое жёлтой полувтулкой. Поверните все колёса рукой: шины не должны касаться рамы. Слегка потяните оба задних колеса наружу: оси должны держаться в моторах.",
         "Schiebe beide Hinterräder mit der tiefen Seite nach außen bis an die grauen Buchsen und sichere jedes mit einer gelben halben Buchse. Drehe alle Räder von Hand: Kein Reifen darf den Rahmen berühren. Ziehe beide Hinterräder leicht nach außen: Die Achsen müssen in den Motoren halten.",
         move=[([142, 143], (-118.5, 0, 0)), ([144, 145], (118.5, 0, 0)), ([146], (-179.3, 0, 0)), ([147], (179.3, 0, 0))],
         drop=[1]),
    step(PARTS, 148, 147, (-0.75, -0.6, -0.5),  # 34
         "Plug a 25 cm cable into the left large motor and into port B, the second port from the right. Tuck the spare cable in above the motors, away from the wheels.",
         "Koble en kabel på 25 cm til den venstre store motoren og til port B, den andre porten fra høyre. Legg resten av kabelen oppå motorene, unna hjulene.",
         "Подключите кабель 25 см к левому большому мотору и к порту B, второму порту справа. Уложите лишний кабель сверху на моторы, подальше от колёс.",
         "Stecke ein 25-cm-Kabel in den linken großen Motor und in Anschluss B, den zweiten Anschluss von rechts. Lege das übrige Kabel oben auf die Motoren, weg von den Rädern.",
         move=[([8, 94], (0, 0, 0))], zoom=45,
         arrows=[[[-60, -42, 236], [-60, -48, 262], [-40, -105, 262], [5, -170, 245], [27, -178, 268], [29, -138, 322]]]),
    step(PARTS, 148, 147, (-0.75, -0.6, -0.5),  # 35
         "Plug another 25 cm cable into the right large motor and into port C, the third port from the right. Tuck its spare length in above the motors too.",
         "Koble en ny kabel på 25 cm til den høyre store motoren og til port C, den tredje porten fra høyre. Legg resten av den oppå motorene også.",
         "Подключите ещё один кабель 25 см к правому большому мотору и к порту C, третьему порту справа. Лишний кабель тоже уложите сверху на моторы.",
         "Stecke ein weiteres 25-cm-Kabel in den rechten großen Motor und in Anschluss C, den dritten Anschluss von rechts. Lege auch sein übriges Stück oben auf die Motoren.",
         move=[([9, 94], (0, 0, 0))], zoom=45,
         arrows=[[[60, -42, 236], [60, -48, 262], [48, -110, 258], [15, -170, 245], [2, -178, 268], [1, -138, 322]]]),
    step(PARTS, 148, 147, (0.85, -0.45, 0.75),  # 36
         "Lead the sensor cable up between the steering motor and the EV3. Plug it into port 1, the outer port on the right.",
         "Før sensorkabelen opp mellom styremotoren og EV3-klossen. Koble den til port 1, den ytterste porten til høyre.",
         "Проведите кабель датчика вверх между рулевым мотором и блоком EV3. Подключите его к порту 1, крайнему порту справа.",
         "Führe das Sensorkabel zwischen Lenkmotor und EV3-Stein nach oben. Stecke es in Anschluss 1, den äußeren Anschluss rechts.",
         move=[([94], (0, 0, 0))], zoom=60,
         arrows=[[[35, -45, 560], [50, -48, 625], [60, -90, 650], [58, -138, 640], [57, -140, 601]]]),
    step(PARTS, 148, 147, (0.95, -0.85, -0.45),  # 37
         "Plug the third 25 cm cable into the steering motor. Lead it along the right edge of the EV3, beside screen and buttons, to port A. Port A is the outer port on the right.",
         "Koble den tredje kabelen på 25 cm til styremotoren. Før den langs høyre kant av EV3-klossen, ved siden av skjermen og knappene, til port A. Port A er den ytterste porten til høyre.",
         "Подключите третий кабель 25 см к рулевому мотору. Проведите его вдоль правого края блока EV3, рядом с экраном и кнопками, к порту A. Порт A крайний справа.",
         "Stecke das dritte 25-cm-Kabel in den Lenkmotor. Führe es an der rechten Kante des EV3-Steins entlang, neben Display und Tasten, zu Anschluss A. Anschluss A ist der äußere Anschluss rechts.",
         move=[([61, 94], (0, 0, 0))], zoom=45,
         arrows=[[[0, -233, 675], [25, -262, 655], [78, -230, 600], [92, -190, 540], [92, -188, 420], [90, -188, 330], [72, -165, 290], [57, -138, 298], [57, -133, 319]]]),
    step(PARTS, 148, 147, (0.12, -0.9, 0.9),  # 38
         "Turn the front wheels 12° to each side by hand. No tyre and no cable may touch anything. Set the wheels straight again.",
         "Drei forhjulene 12° til hver side for hånd. Ingen dekk og ingen kabel skal ta borti noe. Sett hjulene rett igjen.",
         "Поверните передние колёса рукой на 12° в каждую сторону. Ни шины, ни кабели не должны ничего задевать. Снова поставьте колёса прямо.",
         "Drehe die Vorderräder von Hand 12° zu jeder Seite. Kein Reifen und kein Kabel darf irgendwo anstoßen. Stelle die Räder wieder gerade.",
         move=[([134, 135, 136, 137], (0, 0, 0))], zoom=45,
         arrows=[[[-105, -60, 735], [-150, -62, 746], [-195, -60, 735]], [[195, -60, 735], [150, -62, 746], [105, -60, 735]]]),
    step(PARTS, 148, 147, (-0.3, -1.1, 0.8),  # 39
         "For a new battery, put a box under the frame and unplug all cables from the EV3. Take off all four uprights. Lift the EV3 straight up: the steering unit is loose now.",
         "Når du skal bytte batteri, setter du en eske under rammen og tar alle kablene ut av EV3-klossen. Ta av alle fire stolpene. Løft EV3-klossen rett opp: styreenheten er løs nå.",
         "Чтобы сменить батарею, подставьте под раму коробку и отсоедините от блока EV3 все кабели. Снимите все четыре стойки. Поднимите блок EV3 прямо вверх: рулевой узел теперь не закреплён.",
         "Zum Batteriewechsel stellst du eine Schachtel unter den Rahmen und ziehst alle Kabel vom EV3-Stein ab. Nimm alle vier Pfosten ab. Hebe den EV3-Stein gerade nach oben: Die Lenkeinheit ist jetzt lose.",
         move=[([94], (0, 0, 0)), ([103, 104, 109, 110], (0, 0, 0))],
         zoom=60,
         arrows=[[[-110, -165, 380], [-190, -165, 380]], [[-110, -165, 540], [-190, -165, 540]], [[110, -165, 380], [190, -165, 380]], [[110, -165, 540], [190, -165, 540]], [[0, -190, 430], [0, -290, 430]]]),
]

cables = "3 × 25 cm, 1 × 50 cm"
notes = [
    ("You need the sets 45544 and 45560. The EV3 Infrared Sensor 45509 and the Infrared Beacon 45508 are extra. Both are in the Home set 31313. The car drives without them too: then leave out steps 8 to 14 and the sensor cable in step 36.",
     "Du trenger settene 45544 og 45560. EV3 infrarød sensor 45509 og infrarød fjernkontroll 45508 kommer i tillegg. Begge er med i Home-settet 31313. Bilen kjører også uten dem: hopp da over trinn 8 til 14 og sensorkabelen i trinn 36.",
     "Нужны наборы 45544 и 45560. Дополнительно нужны инфракрасный датчик EV3 45509 и инфракрасный маяк 45508. Оба есть в домашнем наборе 31313. Машина ездит и без них: тогда пропустите шаги 8–14 и кабель датчика в шаге 36.",
     "Du brauchst die Sets 45544 und 45560. Dazu kommen der EV3-Infrarotsensor 45509 und die Infrarot-Fernsteuerung 45508. Beide sind im Home-Set 31313. Das Auto fährt auch ohne sie: Lass dann die Schritte 8 bis 14 und das Sensorkabel in Schritt 36 weg."),
    ("Fit the battery in the EV3 first. Later you must take all four uprights off to reach it. The rechargeable pack and the plain cover both fit.",
     "Sett batteriet i EV3-klossen først. Senere må du ta av alle fire stolpene for å nå det. Både det oppladbare batteriet og det vanlige dekselet passer.",
     "Сначала вставьте батарею в блок EV3. Позже для доступа к ней придётся снять все четыре стойки. Подходят и аккумулятор, и обычная крышка.",
     "Setze zuerst den Akku oder die Batterien in den EV3-Stein. Später musst du dafür alle vier Pfosten abnehmen. Akku und normale Abdeckung passen beide."),
    ("Front, left and right are as seen by a driver. The steering motor is at the front, the red hubs are at the rear. Count holes from the rear, unless the step says otherwise.",
     "Foran, venstre og høyre er slik en fører ser det. Styremotoren er foran, de røde navene er bak. Tell hull bakfra, hvis ikke trinnet sier noe annet.",
     "Перед, лево и право указаны, как их видит водитель. Рулевой мотор спереди, красные ступицы сзади. Отверстия считайте сзади, если в шаге не сказано иначе.",
     "Vorn, links und rechts gelten aus Sicht des Fahrers. Der Lenkmotor ist vorn, die roten Naben sind hinten. Zähle Löcher von hinten, wenn der Schritt nichts anderes sagt."),
    ("Positive speed on B and C drives the car backwards. Use negative speed to drive forward.",
     "Positiv fart på B og C kjører bilen bakover. Bruk negativ fart for å kjøre fremover.",
     "Положительная скорость на B и C ведёт машину назад. Для движения вперёд задайте отрицательную скорость.",
     "Positive Geschwindigkeit an B und C fährt das Auto rückwärts. Nimm negative Geschwindigkeit, um vorwärts zu fahren."),
    ("The steering has no stops. Start with straight front wheels and steer at most 12° to each side.",
     "Styringen har ingen stoppere. Start med rette forhjul og styr høyst 12° til hver side.",
     "У руля нет упоров. Начинайте с прямых передних колёс и поворачивайте не больше чем на 12° в каждую сторону.",
     "Die Lenkung hat keine Anschläge. Starte mit geraden Vorderrädern und lenke höchstens 12° zu jeder Seite."),
]

if __name__ == "__main__":
    build(__file__, "Three Arm", steps, cables, notes, cover=[-1.04, -0.86, 1.15], front=[0.12, -0.2, 1], back=[-0.12, -0.2, -1], underside=[0.24, 1, 0.16])
