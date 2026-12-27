"""Long Frame, a straight-line car of our own. 20 LDU per hole, +Z to the nose and +Y down."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ownguide import build, parts, step

# number part colour x y z rotation, in the order of the steps
PARTS = parts("""
1 95658 15 0 0 0 XyZ
2 44294 71 0 0 0 xyz
3 32269 0 40 0 0 Zyx
4 3713 71 -40 0 0 zyX
5 6558 1 -40 0 140 XyZ
6 6558 1 -40 0 180 XyZ
7 6558 1 40 0 140 xyz
8 6558 1 40 0 180 xyz
9 32523 0 -40 0 160 Yxz
10 32523 0 40 0 160 Yxz
11 32278 15 -60 0 80 Yxz
12 3708 0 0 0 -40 1 0 0 0 0.965925826 -0.258819045 0 0.258819045 0.965925826
13 32270 0 40 0 -40 0 0 1 0.258819045 0.965925826 0 -0.965925826 0.258819045 0
14 3713 71 -40 0 -40 0 0 -1 -0.258819045 0.965925826 0 0.965925826 0.258819045 0
15 32278 15 60 0 80 Yxz
16 32316 71 -80 0 220 Yxz
17 32316 71 80 0 220 Yxz
18 2780 0 -70 0 240 xyz
19 2780 0 -70 0 260 xyz
20 2780 0 70 0 240 xyz
21 2780 0 70 0 260 xyz
22 32316 71 -60 0 280 Yxz
23 32316 71 60 0 280 Yxz
24 2780 0 -70 0 300 xyz
25 2780 0 -70 0 320 xyz
26 2780 0 70 0 300 xyz
27 2780 0 70 0 320 xyz
28 2780 0 -70 0 200 xyz
29 2780 0 -70 0 220 xyz
30 2780 0 70 0 200 xyz
31 2780 0 70 0 220 xyz
32 64179 71 0 0 440 Zyx
33 2780 0 -70 0 420 xyz
34 2780 0 -70 0 460 xyz
35 2780 0 70 0 420 xyz
36 2780 0 70 0 460 xyz
37 32278 15 -80 0 420 Yxz
38 32278 15 80 0 420 Yxz
39 2780 0 -90 0 380 xyz
40 2780 0 90 0 380 xyz
41 6558 1 -100 0 540 XyZ
42 6558 1 -100 0 560 XyZ
43 6558 1 100 0 540 xyz
44 6558 1 100 0 560 xyz
45 95646 15 0 -120 460 XyZ
46 2780 0 -90 -120 380 xyz
47 2780 0 -90 -80 380 xyz
48 2780 0 -90 -120 540 xyz
49 2780 0 -90 -80 540 xyz
50 2780 0 90 -120 380 xyz
51 2780 0 90 -80 380 xyz
52 2780 0 90 -120 540 xyz
53 2780 0 90 -80 540 xyz
54 32524 71 -100 -60 380 ZXy
55 32524 71 -100 -60 540 ZXy
56 32524 71 100 -60 380 ZXy
57 32524 71 100 -60 540 ZXy
58 32526 15 -100 0 560 yXz
59 32526 15 100 0 560 yXz
60 2780 0 -110 0 600 xyz
61 2780 0 110 0 600 xyz
62 32316 71 -120 0 560 Yxz
63 32316 71 120 0 560 Yxz
64 3749 19 -110 40 640 XyZ
65 3749 19 110 40 640 xyz
66 4185b 72 -115 40 640 zyX
67 4185b 72 115 40 640 Zyx
68 32123b 14 -125 40 640 zyX
69 32123b 14 125 40 640 Zyx
70 3713 71 -80 0 -40 0 0 -1 -0.258819045 0.965925826 0 0.965925826 0.258819045 0
71 3713 71 80 0 -40 0 0 1 0.258819045 0.965925826 0 -0.965925826 0.258819045 0
72 56908 71 -110 0 -40 0 0 -1 -0.258819045 0.965925826 0 0.965925826 0.258819045 0
73 41897 0 -110 0 -40 0 0 -1 -0.258819045 0.965925826 0 0.965925826 0.258819045 0
74 56908 71 110 0 -40 0 0 1 0.258819045 0.965925826 0 -0.965925826 0.258819045 0
75 41897 0 110 0 -40 0 0 1 0.258819045 0.965925826 0 -0.965925826 0.258819045 0
""")

steps = [
    step(PARTS, 1, 2, (0.5, -0.35, -0.87),  # 1
         "Lay the large motor on the table. The red hub is at the rear and the cable socket points to the front. Push a 7L axle through the red hub until both ends stick out two hole lengths.",
         "Legg den store motoren på bordet. Det røde navet er bak, og kabelkontakten peker fremover. Skyv en 7L-aksel gjennom det røde navet til begge ender stikker to hullengder ut.",
         "Положите большой мотор на стол. Красная ступица сзади, гнездо кабеля смотрит вперёд. Вставьте ось 7L в красную ступицу так, чтобы оба конца выступали на два модуля.",
         "Lege den großen Motor auf den Tisch. Die rote Nabe ist hinten, die Kabelbuchse zeigt nach vorn. Schiebe eine 7L-Achse durch die rote Nabe, bis beide Enden zwei Lochlängen überstehen.",
         move=[([2], (140.3, 0, 0))]),
    step(PARTS, 3, 4, (-0.5, -0.55, -0.87),  # 2
         "Slide the 20-tooth gear onto the right end of the axle and a grey bush onto the left end. Push both up to the motor. One hole length stays free at each end.",
         "Skyv tannhjulet med 20 tenner på høyre ende av akselen og en grå bøssing på venstre ende. Skyv begge helt inntil motoren. I hver ende er én hullengde ledig.",
         "Наденьте шестерню на 20 зубьев на правый конец оси, а серую втулку на левый. Придвиньте обе вплотную к мотору. На каждом конце остаётся свободным один модуль.",
         "Schiebe das Zahnrad mit 20 Zähnen auf das rechte Ende der Achse und eine graue Buchse auf das linke. Schiebe beide bis an den Motor. An jedem Ende bleibt eine Lochlänge frei.",
         move=[([3], (70.9, 0, 0)), ([4], (-67.5, 0, 0))]),
    step(PARTS, 5, 10, (-0.5, -0.55, -0.87),  # 3
         "The foot of the motor has three holes on each side. Push long blue pins, short end first, into the first and last hole. Press a black 3L beam onto each pair of pins, up to the motor.",
         "Festet på motoren har tre hull på hver side. Trykk lange blå pinner, kort ende først, inn i det første og det siste hullet. Trykk en svart 3L-bjelke på hvert par pinner, helt inntil motoren.",
         "В креплении мотора с каждой стороны три отверстия. Вставьте длинные синие штифты коротким концом в первое и последнее. Наденьте на каждую пару штифтов чёрную балку 3L вплотную к мотору.",
         "Der Fuß des Motors hat auf jeder Seite drei Löcher. Stecke lange blaue Stifte mit dem kurzen Ende in das erste und letzte. Drücke auf jedes Stiftpaar einen schwarzen 3L-Balken bis an den Motor.",
         move=[([5], (-52, 0, 0)), ([6], (-52, 0, 0)), ([7], (52, 0, 0)), ([8], (52, 0, 0)), ([9], (-123.8, 0, 0)), ([10], (123.8, 0, 0))],
         drop=[3, 7]),
    step(PARTS, 11, 11, (-0.5, -0.55, -0.87),  # 4
         "Press a white 15L beam onto the left side. Counted from the rear, the motor axle runs through hole 4 and the blue pins go into holes 11 and 13.",
         "Trykk en hvit 15L-bjelke på venstre side. Talt bakfra går motorakselen gjennom hull 4, og de blå pinnene går i hull 11 og 13.",
         "Наденьте белую балку 15L с левой стороны. Если считать сзади, ось мотора проходит через отверстие 4, а синие штифты входят в отверстия 11 и 13.",
         "Drücke einen weißen 15L-Balken auf die linke Seite. Von hinten gezählt läuft die Motorachse durch Loch 4, und die blauen Stifte kommen in Loch 11 und 13.",
         move=[([11], (-66, 0, 0))]),
    step(PARTS, 12, 14, (-0.35, -0.6, -0.9),  # 5
         "Prepare the rear axle on the table. Slide the 12-tooth gear onto the right side of a 12L axle and a grey bush onto the left side. Three and a half hole lengths stay free outside each of them.",
         "Gjør klar bakakselen på bordet. Skyv tannhjulet med 12 tenner på høyre side av en 12L-aksel og en grå bøssing på venstre side. Tre og en halv hullengde er ledig utenfor hver av dem.",
         "Подготовьте на столе заднюю ось. Наденьте шестерню на 12 зубьев на правую сторону оси 12L, а серую втулку на левую. Снаружи от каждой остаётся свободно три с половиной модуля.",
         "Bereite auf dem Tisch die Hinterachse vor. Schiebe das Zahnrad mit 12 Zähnen auf die rechte Seite einer 12L-Achse und eine graue Buchse auf die linke. Außerhalb von beiden bleiben je dreieinhalb Lochlängen frei.",
         show=range(12, 15),
         move=[([13], (118.8, 0, 0)), ([14], (-117.5, 0, 0))]),
    step(PARTS, 15, 14, (0.5, -0.55, -0.87),  # 6
         "Slide the axle from the right, bush end first, through hole 2 of the white beam. The bush touches the beam. Turn the axle until the teeth of the two gears mesh.",
         "Skyv akselen inn fra høyre med bøssingen først, gjennom hull 2 i den hvite bjelken. Bøssingen berører bjelken. Drei akselen til tennene på de to tannhjulene griper inn i hverandre.",
         "Вставьте ось справа, втулкой вперёд, через отверстие 2 белой балки. Втулка касается балки. Поворачивайте ось, пока зубья двух шестерён не войдут в зацепление.",
         "Schiebe die Achse von rechts mit der Buchse voran durch Loch 2 des weißen Balkens. Die Buchse berührt den Balken. Drehe die Achse, bis die Zähne der beiden Zahnräder ineinandergreifen.",
         move=[(range(12, 15), (115.5, 0, 0))]),
    step(PARTS, 15, 15, (0.5, -0.55, 0.87),  # 7
         "Press the other white 15L beam onto the right side. Counted from the rear, holes 2 and 4 take the axles, holes 11 and 13 the blue pins. Turn the rear axle by hand: it turns stiffly with the motor, but must not catch.",
         "Trykk den andre hvite 15L-bjelken på høyre side. Talt bakfra er hull 2 og 4 til akslene, hull 11 og 13 til de blå pinnene. Drei bakakselen for hånd: den går tungt sammen med motoren, men skal ikke hekte seg.",
         "Наденьте вторую белую балку 15L с правой стороны. Если считать сзади, отверстия 2 и 4 для осей, отверстия 11 и 13 для синих штифтов. Поверните заднюю ось рукой: она вращается туго вместе с мотором, но не должна цепляться.",
         "Drücke den anderen weißen 15L-Balken auf die rechte Seite. Von hinten gezählt sind Loch 2 und 4 für die Achsen, Loch 11 und 13 für die blauen Stifte. Drehe die Hinterachse von Hand: Sie läuft schwer mit dem Motor, darf aber nicht haken.",
         move=[([15], (115.5, 0, 0))]),
    step(PARTS, 16, 23, (-0.26, -0.55, 0.97),  # 8
         "Build two joints on the table, both alike. Push two black pins into the last two holes of a grey 5L beam. Press a second grey 5L beam onto these pins with its first two holes.",
         "Lag to like skjøter på bordet. Trykk to svarte pinner inn i de to siste hullene på en grå 5L-bjelke. Trykk en ny grå 5L-bjelke på pinnene med de to første hullene.",
         "Соберите на столе два одинаковых соединения. Вставьте два чёрных штифта в последние два отверстия серой балки 5L. Наденьте на эти штифты вторую серую балку 5L первыми двумя отверстиями.",
         "Baue auf dem Tisch zwei gleiche Verbinder. Stecke zwei schwarze Stifte in die letzten beiden Löcher eines grauen 5L-Balkens. Drücke darauf einen zweiten grauen 5L-Balken mit seinen ersten beiden Löchern.",
         show=range(16, 24),
         move=[([18, 19], (50, 0, 0)), ([22], (110, 0, 0)), ([20, 21], (-50, 0, 0)), ([23], (-110, 0, 0)), ([16, 17], (0, 0, 0))],
         apart=[([17, 20, 21, 23], (0, 0, -170))]),
    step(PARTS, 24, 27, (-0.6, -0.8, 0.6),  # 9
         "Push two black pins into the last two holes of each second beam, on the same side as the first beam. Half of each pin sticks out.",
         "Trykk to svarte pinner inn i de to siste hullene på hver andre bjelke, på samme side som den første bjelken. Halve pinnen stikker ut.",
         "Вставьте по два чёрных штифта в последние два отверстия каждой второй балки, с той же стороны, где первая балка. Половина штифта выступает.",
         "Stecke in die letzten beiden Löcher jedes zweiten Balkens zwei schwarze Stifte, auf derselben Seite wie der erste Balken. Jeder Stift steht zur Hälfte vor.",
         show=range(16, 24),
         move=[([24], (-50, 0, 0)), ([25], (-50, 0, 0)), ([26], (50, 0, 0)), ([27], (50, 0, 0))],
         apart=[([17, 20, 21, 23, 26, 27], (0, 0, -170))]),
    step(PARTS, 28, 31, (0.5, -0.55, 0.87),  # 10
         "Push black pins from the outside into the two front holes of each white beam. Press one joint onto each side from the outside. The pins go into holes 2 and 3 of its outer beam, counted from the rear.",
         "Trykk svarte pinner utenfra inn i de to fremste hullene på hver hvite bjelke. Trykk én skjøt på hver side utenfra. Pinnene går i hull 2 og 3 på den ytre bjelken, talt bakfra.",
         "Вставьте снаружи чёрные штифты в два передних отверстия каждой белой балки. Наденьте снаружи с каждой стороны по одному соединению. Штифты входят в отверстия 2 и 3 его наружной балки, считая сзади.",
         "Stecke schwarze Stifte von außen in die beiden vorderen Löcher jedes weißen Balkens. Drücke von außen auf jede Seite einen Verbinder. Die Stifte kommen in Loch 2 und 3 seines äußeren Balkens, von hinten gezählt.",
         move=[([16, 18, 19, 22, 24, 25], (-110, 0, 0)), ([17, 20, 21, 23, 26, 27], (110, 0, 0)), ([28, 29], (-50, 0, 0)), ([30, 31], (50, 0, 0))]),
    step(PARTS, 32, 37, (-0.87, -0.85, -0.5),  # 11
         "Lay a 5 × 7 frame on the table. Push two black pins from the outside into each short side, next to the middle hole. Press a white 15L beam onto the two left pins with holes 8 and 10, counted from the rear.",
         "Legg en 5 × 7-ramme på bordet. Trykk to svarte pinner utenfra inn i hver kortside, ved siden av midthullet. Trykk en hvit 15L-bjelke på de to venstre pinnene med hull 8 og 10, talt bakfra.",
         "Положите на стол рамку 5 × 7. Вставьте снаружи в каждую короткую сторону по два чёрных штифта рядом со средним отверстием. Наденьте белую балку 15L на два левых штифта отверстиями 8 и 10, считая сзади.",
         "Lege einen 5 × 7-Rahmen auf den Tisch. Stecke von außen in jede kurze Seite zwei schwarze Stifte, neben das mittlere Loch. Drücke einen weißen 15L-Balken mit Loch 8 und 10 auf die beiden linken Stifte, von hinten gezählt.",
         show=range(32, 38),
         move=[([33], (-50, 0, 0)), ([34], (-50, 0, 0)), ([35], (50, 0, 0)), ([36], (50, 0, 0)), ([37], (-116, 0, 0))]),
    step(PARTS, 38, 37, (-0.26, -0.35, 0.97),  # 12
         "Hold the frame flat in front of the motor, the longer end of the beam towards the motor. Press the white beam from the left onto the two free pins. They go into holes 2 and 3, counted from the rear.",
         "Hold rammen flatt foran motoren med den lengste enden av bjelken mot motoren. Trykk den hvite bjelken fra venstre på de to frie pinnene. De går inn i hull 2 og 3, talt bakfra.",
         "Держите рамку горизонтально перед мотором, более длинным концом балки к мотору. Наденьте белую балку слева на два свободных штифта. Они входят в отверстия 2 и 3, считая сзади.",
         "Halte den Rahmen flach vor den Motor, das längere Ende des Balkens zum Motor. Drücke den weißen Balken von links auf die beiden freien Stifte. Sie kommen in Loch 2 und 3, von hinten gezählt.",
         move=[(range(32, 38), (-66, 0, 0))]),
    step(PARTS, 38, 38, (0.26, -0.55, 0.97),  # 13
         "Press the other white 15L beam onto the four pins on the right. Holes 2 and 3 go onto the grey beam, holes 8 and 10 onto the frame.",
         "Trykk den andre hvite 15L-bjelken på de fire pinnene til høyre. Hull 2 og 3 går på den grå bjelken, hull 8 og 10 på rammen.",
         "Наденьте вторую белую балку 15L на четыре штифта справа. Отверстия 2 и 3 садятся на серую балку, отверстия 8 и 10 на рамку.",
         "Drücke den anderen weißen 15L-Balken auf die vier Stifte rechts. Loch 2 und 3 kommen auf den grauen Balken, Loch 8 und 10 auf den Rahmen.",
         move=[([38], (66, 0, 0))]),
    step(PARTS, 39, 44, (0.26, -0.55, 0.97),  # 14
         "Push a black pin from the outside into hole 6 of each front white beam, counted from the rear. Push long blue pins from the outside, short end first, into holes 14 and 15.",
         "Trykk en svart pinne utenfra inn i hull 6 på hver fremre hvite bjelke, talt bakfra. Trykk lange blå pinner utenfra, kort ende først, inn i hull 14 og 15.",
         "Вставьте снаружи чёрный штифт в отверстие 6 каждой передней белой балки, считая сзади. Вставьте снаружи длинные синие штифты коротким концом в отверстия 14 и 15.",
         "Stecke von außen einen schwarzen Stift in Loch 6 jedes vorderen weißen Balkens, von hinten gezählt. Stecke lange blaue Stifte von außen mit dem kurzen Ende in Loch 14 und 15.",
         move=[([39], (-50, 0, 0)), ([40], (50, 0, 0)), ([41, 42], (-52, 0, 0)), ([43, 44], (52, 0, 0))]),
    step(PARTS, 45, 53, (-0.2, -1.2, -0.7),  # 15
         "Take the EV3 with the battery fitted. Each long side has two upright rows of three holes. Push black pins into the top and bottom hole of every row.",
         "Ta EV3-klossen med batteriet på plass. Hver langside har to loddrette rader med tre hull. Trykk svarte pinner inn i det øverste og det nederste hullet i hver rad.",
         "Возьмите блок EV3 с установленной батареей. На каждой длинной стороне два вертикальных ряда по три отверстия. Вставьте чёрные штифты в верхнее и нижнее отверстие каждого ряда.",
         "Nimm den EV3-Stein mit eingesetzter Batterie. Jede lange Seite hat zwei senkrechte Reihen mit drei Löchern. Stecke schwarze Stifte in das oberste und unterste Loch jeder Reihe.",
         show=range(45, 54),
         move=[([46], (-50, 0, 0)), ([47], (-50, 0, 0)), ([48], (-50, 0, 0)), ([49], (-50, 0, 0)), ([50], (50, 0, 0)), ([51], (50, 0, 0)), ([52], (50, 0, 0)), ([53], (50, 0, 0))]),
    step(PARTS, 54, 55, (-0.5, -0.35, -0.87),  # 16
         "Turn the EV3: screen up, ports A–D to the rear. Press two grey 7L beams upright onto the pins on the left side. Use holes 1 and 3, counted from the top.",
         "Snu EV3-klossen: skjermen opp, port A–D bakover. Trykk to grå 7L-bjelker loddrett på pinnene på venstre side. Bruk hull 1 og 3, talt ovenfra.",
         "Поверните блок EV3: экран вверх, порты A–D назад. Наденьте две серые балки 7L вертикально на штифты слева. Используйте отверстия 1 и 3, считая сверху.",
         "Drehe den EV3-Stein: Display nach oben, Anschlüsse A–D nach hinten. Drücke zwei graue 7L-Balken senkrecht auf die Stifte links. Nimm Loch 1 und 3, von oben gezählt.",
         show=range(45, 54),
         move=[([54], (-59.8, 0, 0)), ([55], (-59.8, 0, 0))]),
    step(PARTS, 56, 55, (-1, -0.45, 0.55),  # 17
         "Plug a 25 cm cable into the motor along the green line. There is little room later. Lay its free end up over the motor.",
         "Koble en kabel på 25 cm til motoren langs den grønne linjen. Senere er det trangt. Legg den frie enden opp over motoren.",
         "Подключите к мотору кабель 25 см вдоль зелёной линии. Позже там будет тесно. Свободный конец положите сверху на мотор.",
         "Stecke ein 25-cm-Kabel entlang der grünen Linie in den Motor. Später ist dort wenig Platz. Lege das freie Ende oben über den Motor.",
         show=range(1, 45),
         move=[([1], (0, 0, 0))],
         arrows=[[[0, -75, 150], [0, -105, 215], [0, -90, 280], [0, -55, 290], [0, -42, 241]]]),
    step(PARTS, 56, 55, (-0.5, -0.1, 0.85),  # 18
         "Move the EV3 in from the left, ports A–D to the motor. Press the rear grey beam with its lowest hole onto the black pin, the front one onto the rear one of the two blue pins. Hold the EV3 until step 19 is done.",
         "Før EV3-klossen inn fra venstre med port A–D mot motoren. Trykk den bakre grå bjelken med det nederste hullet på den svarte pinnen, den fremre på den bakerste av de to blå pinnene. Hold EV3-klossen til trinn 19 er ferdig.",
         "Вставьте блок EV3 слева портами A–D к мотору. Наденьте заднюю серую балку нижним отверстием на чёрный штифт, переднюю на задний из двух синих штифтов. Держите блок EV3, пока шаг 19 не будет готов.",
         "Setze den EV3-Stein von links ein, die Anschlüsse A–D zum Motor. Drücke den hinteren grauen Balken mit dem untersten Loch auf den schwarzen Stift, den vorderen auf den hinteren der beiden blauen Stifte. Halte den EV3-Stein fest, bis Schritt 19 fertig ist.",
         move=[(range(45, 56), (-215, 0, 0))]),
    step(PARTS, 56, 57, (0.5, -0.35, 0.87),  # 19
         "Press the other two grey 7L beams onto the right side. Holes 1 and 3 from the top go onto the EV3. Hole 7 goes onto the black pin at the rear, and onto the rear one of the two blue pins at the front.",
         "Trykk de to andre grå 7L-bjelkene på høyre side. Hull 1 og 3 ovenfra går på EV3-klossen. Hull 7 går bak på den svarte pinnen og foran på den bakerste av de to blå pinnene.",
         "Наденьте две другие серые балки 7L с правой стороны. Отверстия 1 и 3 сверху садятся на блок EV3. Отверстие 7 садится сзади на чёрный штифт, а спереди на задний из двух синих штифтов.",
         "Drücke die beiden anderen grauen 7L-Balken auf die rechte Seite. Loch 1 und 3 von oben kommen auf den EV3-Stein. Loch 7 kommt hinten auf den schwarzen Stift und vorn auf den hinteren der beiden blauen Stifte.",
         move=[([56], (59.8, 0, 0)), ([57], (79.8, 0, 0))]),
    step(PARTS, 58, 59, (0.26, -0.55, 0.97),  # 20
         "Press a white L beam onto each foremost blue pin with the end hole of its long arm. The long arm points forward. The short arm is in front and points down.",
         "Trykk en hvit L-bjelke på hver av de fremste blå pinnene med endehullet på den lange armen. Den lange armen peker fremover. Den korte armen er foran og peker ned.",
         "Наденьте на каждый самый передний синий штифт белую L-балку крайним отверстием длинного плеча. Длинное плечо смотрит вперёд. Короткое плечо впереди и смотрит вниз.",
         "Drücke auf jeden vordersten blauen Stift einen weißen Winkel mit dem Endloch des langen Arms. Der lange Arm zeigt nach vorn. Der kurze Arm ist vorn und zeigt nach unten.",
         move=[([58], (-75.8, 0, 0)), ([59], (75.8, 0, 0))]),
    step(PARTS, 60, 63, (0.26, -0.55, 0.97),  # 21
         "Push a black pin from the outside into the middle hole of each long arm. Press a grey 5L beam onto the two blue pins with holes 2 and 3, and onto the black pin with hole 5. The white arm must not swing.",
         "Trykk en svart pinne utenfra inn i midthullet på hver lange arm. Trykk en grå 5L-bjelke på de to blå pinnene med hull 2 og 3, og på den svarte pinnen med hull 5. Den hvite armen skal ikke kunne svinge.",
         "Вставьте снаружи чёрный штифт в среднее отверстие каждого длинного плеча. Наденьте серую балку 5L отверстиями 2 и 3 на два синих штифта, а отверстием 5 на чёрный. Белое плечо не должно качаться.",
         "Stecke von außen einen schwarzen Stift in das mittlere Loch jedes langen Arms. Drücke einen grauen 5L-Balken mit Loch 2 und 3 auf die beiden blauen Stifte und mit Loch 5 auf den schwarzen. Der weiße Arm darf nicht schwenken.",
         move=[([60], (-50, 0, 0)), ([61], (50, 0, 0)), ([62], (-105.8, 0, 0)), ([63], (105.8, 0, 0))]),
    step(PARTS, 64, 69, (0.26, -0.55, 0.97),  # 22
         "Push a tan axle pin, round end first, into the lowest hole of each white L. Slide on a narrow grey pulley and lock it with a yellow half bush. Both rollers must turn freely: if one rubs, pull it out a little.",
         "Trykk en beige akselpinne, rund ende først, inn i det nederste hullet på hver hvite L. Skyv på et smalt grått trinsehjul og lås det med en gul halvbøssing. Begge rullene skal gå lett rundt: hvis en gnisser, drar du den litt ut.",
         "Вставьте бежевый осевой штифт круглым концом в самое нижнее отверстие каждой белой L-балки. Наденьте узкий серый шкив и закрепите его жёлтой полувтулкой. Оба ролика должны свободно вращаться: если один трётся, немного отодвиньте его наружу.",
         "Stecke einen beigen Achsstift mit dem runden Ende in das unterste Loch jedes weißen Winkels. Schiebe eine schmale graue Riemenscheibe auf und sichere sie mit einer gelben halben Buchse. Beide Rollen müssen sich frei drehen: Reibt eine, ziehe sie etwas heraus.",
         move=[([64], (-50, 0, 0)), ([65], (50, 0, 0)), ([66], (-101.5, 0, 0)), ([67], (101.5, 0, 0)), ([68], (-129.3, 0, 0)), ([69], (129.3, 0, 0))]),
    step(PARTS, 70, 75, (0.26, -0.55, 0.97),  # 23
         "Slide a grey bush onto each end of the rear axle, up to the white beam. Slide on both large wheels, deep side out, up to the bush. Pull each wheel gently: it must sit firmly.",
         "Skyv en grå bøssing på hver ende av bakakselen, helt inntil den hvite bjelken. Skyv på begge de store hjulene med den dype siden ut, helt inntil bøssingen. Dra forsiktig i hvert hjul: det skal sitte fast.",
         "Наденьте на каждый конец задней оси серую втулку вплотную к белой балке. Наденьте оба больших колеса глубокой стороной наружу до втулки. Слегка потяните за каждое колесо: оно должно сидеть крепко.",
         "Schiebe auf jedes Ende der Hinterachse eine graue Buchse bis an den weißen Balken. Schiebe beide großen Räder mit der tiefen Seite nach außen bis an die Buchse. Ziehe leicht an jedem Rad: Es muss fest sitzen.",
         move=[([70], (-95.5, 0, 0)), ([71], (95.5, 0, 0)), ([72, 73], (-154.5, 0, 0)), ([74, 75], (154.5, 0, 0))]),
    step(PARTS, 76, 75, (0.45, -0.75, -0.9),  # 24
         "Plug the free end of the cable into port B. From behind it is the second port from the right. Lay the spare cable as one flat loop on top of the motor, without sharp bends and well away from the gears.",
         "Koble den ledige enden av kabelen til port B. Sett bakfra er det den andre porten fra høyre. Legg resten av kabelen som én flat sløyfe oppå motoren, uten skarpe knekker og godt unna tannhjulene.",
         "Подключите свободный конец кабеля к порту B. Если смотреть сзади, это второй порт справа. Лишний кабель положите одной плоской петлёй сверху на мотор, без резких изгибов и подальше от шестерён.",
         "Stecke das freie Ende des Kabels in Anschluss B. Von hinten gesehen ist es der zweite von rechts. Lege das übrige Kabel als eine flache Schleife oben auf den Motor, ohne scharfe Knicke und weit weg von den Zahnrädern.",
         move=[([1, 45], (0, 0, 0))],
         arrows=[[[-10, -70, 275], [-25, -110, 250], [-32, -108, 170], [0, -108, 135], [36, -108, 170], [52, -145, 262], [30, -101, 320]]]),
    step(PARTS, 76, 75, (-0.26, -0.55, 0.97),  # 25
         "Set the car on its wheels and press gently on the edge of the EV3, first down, then sideways. If the white beams sag, push all pins fully in. Turn a rear wheel by hand: the motor must turn with it.",
         "Sett bilen på hjulene og trykk forsiktig på kanten av EV3-klossen, først ned, så sidelengs. Hvis de hvite bjelkene siger, trykker du alle pinnene helt inn. Drei et bakhjul for hånd: motoren skal gå med.",
         "Поставьте машину на колёса и слегка нажмите на край блока EV3, сначала вниз, потом вбок. Если белые балки прогибаются, вставьте все штифты до упора. Поверните заднее колесо рукой: мотор должен вращаться вместе с ним.",
         "Stelle das Auto auf die Räder und drücke leicht auf den Rand des EV3-Steins, erst nach unten, dann seitlich. Hängen die weißen Balken durch, drücke alle Stifte ganz ein. Drehe ein Hinterrad von Hand: Der Motor muss sich mitdrehen.",
         move=[([45], (0, 0, 0))],
         arrows=[[[0, -235, 580], [0, -150, 580]], [[-175, -130, 460], [-85, -130, 460]]]),
    step(PARTS, 76, 75, (-1, -0.6, 0.45),  # 26
         "To change the battery, put a box under the frame and unplug the cable from port B. On the left, take off the front grey 5L beam first, then both grey 7L beams. Pull the EV3 out to the left.",
         "Når du skal bytte batteri, setter du en eske under rammen og trekker kabelen ut av port B. Til venstre tar du først av den fremste grå 5L-bjelken og så begge de grå 7L-bjelkene. Dra EV3-klossen ut mot venstre.",
         "Чтобы сменить батарею, подставьте под раму коробку и отсоедините кабель от порта B. Слева снимите сначала самую переднюю серую балку 5L, затем обе серые балки 7L. Выньте блок EV3 влево.",
         "Zum Batteriewechsel stellst du eine Schachtel unter den Rahmen und ziehst das Kabel aus Anschluss B. Nimm links zuerst den vordersten grauen 5L-Balken ab, dann beide grauen 7L-Balken. Ziehe den EV3-Stein nach links heraus.",
         move=[([54, 55, 62], (0, 0, 0))],
         arrows=[[[-130, 0, 560], [-230, 0, 560]], [[-112, -100, 380], [-210, -100, 380]], [[-112, -100, 540], [-210, -100, 540]]]),
]

cables = "25 cm"
notes = [
    ("You need the sets 45544 and 45560, no extra parts.",
     "Du trenger settene 45544 og 45560, ingen ekstra deler.",
     "Нужны наборы 45544 и 45560, других деталей не требуется.",
     "Du brauchst die Sets 45544 und 45560, keine weiteren Teile."),
    ("Fit the battery in the EV3 first. Later you must take off three beams to reach it. The rechargeable pack and the plain cover both fit.",
     "Sett batteriet i EV3-klossen først. Senere må du ta av tre bjelker for å nå det. Både det oppladbare batteriet og det vanlige dekselet passer.",
     "Сначала вставьте батарею в блок EV3. Позже для доступа к ней придётся снять три балки. Подходят и аккумулятор, и обычная крышка.",
     "Setze zuerst den Akku oder die Batterien in den EV3-Stein. Später musst du dafür drei Balken abnehmen. Akku und normale Abdeckung passen beide."),
    ("Front, left and right are as seen by a driver. The large wheels are at the rear.",
     "Foran, venstre og høyre er slik en fører ser det. De store hjulene er bak.",
     "Перед, лево и право указаны, как их видит водитель. Большие колёса сзади.",
     "Vorn, links und rechts gelten aus Sicht des Fahrers. Die großen Räder sind hinten."),
    ("The car has one motor, on port B, and no steering. It only drives straight. Positive speed drives it forward.",
     "Bilen har én motor, på port B, og ingen styring. Den kjører bare rett frem og tilbake. Positiv fart kjører den fremover.",
     "У машины один мотор на порту B и нет руля. Она ездит только прямо. Положительная скорость ведёт её вперёд.",
     "Das Auto hat einen Motor an Anschluss B und keine Lenkung. Es fährt nur geradeaus. Positive Geschwindigkeit fährt es vorwärts."),
    ("The rear wheels make five turns for three motor turns. Start slowly and leave plenty of free floor in front. After the first drive pull each rear wheel again: it must still sit firmly.",
     "Bakhjulene går fem runder på tre motorrunder. Start sakte og ha god plass på gulvet foran bilen. Dra i hvert bakhjul igjen etter den første turen: det skal fortsatt sitte fast.",
     "Задние колёса делают пять оборотов за три оборота мотора. Начинайте медленно и оставьте впереди много свободного места. После первой поездки снова потяните за каждое заднее колесо: оно по-прежнему должно сидеть крепко.",
     "Die Hinterräder drehen sich fünfmal bei drei Motorumdrehungen. Beginne langsam und lass vorn viel Platz auf dem Boden. Ziehe nach der ersten Fahrt noch einmal an jedem Hinterrad: Es muss weiter fest sitzen."),
]

if __name__ == "__main__":
    build(__file__, "Long Frame", steps, cables, notes, cover=[-1.2, -0.83, 0.82], front=[-0.12, -0.2, 1], back=[0.12, -0.2, -1], underside=[-0.24, 1, 0.16])
