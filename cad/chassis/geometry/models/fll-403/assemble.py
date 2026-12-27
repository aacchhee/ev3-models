"""Twin Deck, a teaching chassis of our own. 20 LDU per hole, +Z to the nose and +Y down."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ownguide import build, parts, step

# number part colour x y z rotation, in the order of the steps
PARTS = parts("""
1 95658 15 -80 0 0 XyZ
2 95658 15 80 0 0 XyZ
3 3707 0 -110 0 0 xyz
4 3707 0 110 0 0 xyz
5 3713 71 -40 0 0 zyX
6 3713 71 40 0 0 Zyx
7 3713 71 -120 0 0 zyX
8 3713 71 120 0 0 Zyx
9 56908 71 -150 0 0 zyX
10 41897 0 -150 0 0 zyX
11 56908 71 150 0 0 Zyx
12 41897 0 150 0 0 Zyx
13 3713 71 -180 0 0 zyX
14 3713 71 180 0 0 Zyx
15 2780 0 -70 -60 40 xyz
16 2780 0 -70 -60 80 xyz
17 2780 0 70 -60 40 xyz
18 2780 0 70 -60 80 xyz
19 64179 71 -60 -100 20 yxZ
20 64179 71 60 -100 20 yxZ
21 2780 0 -50 -140 40 xyz
22 2780 0 -50 -140 80 xyz
23 2780 0 50 -140 40 xyz
24 2780 0 50 -140 80 xyz
25 32278 15 -40 -140 180 Yxz
26 2780 0 -50 -140 260 xyz
27 2780 0 -50 -140 320 xyz
28 2780 0 -30 -140 280 xyz
29 32278 15 40 -140 180 Yxz
30 2780 0 50 -140 260 xyz
31 2780 0 50 -140 320 xyz
32 2780 0 30 -140 280 xyz
33 6536 71 -20 -140 300 YZx
34 6536 71 20 -140 300 YZx
35 2780 0 -60 -150 60 yXz
36 2780 0 60 -150 60 yXz
37 43093 1 -20 -150 300 yXz
38 43093 1 20 -150 300 yXz
39 32524 71 0 -160 60 Zyx
40 32524 71 0 -160 300 Zyx
41 2780 0 -20 -170 60 yXz
42 2780 0 20 -170 60 yXz
43 2780 0 -60 -170 300 yXz
44 2780 0 60 -170 300 yXz
45 99455 15 0 -70 440 XZY
46 2780 0 -30 -100 400 xyz
47 2780 0 30 -100 400 xyz
48 60484 0 -40 -100 400 ZxY
49 60484 0 40 -100 400 ZxY
50 6558 1 -40 -140 400 xyz
51 6558 1 40 -140 400 XyZ
52 2780 0 -50 -140 380 xyz
53 2780 0 50 -140 380 xyz
54 40490 71 -60 -140 340 Yxz
55 40490 71 60 -140 340 Yxz
56 32316 71 0 20 400 Zyx
57 32316 71 0 20 440 Zyx
58 43093 1 -40 10 400 Yxz
59 43093 1 0 10 400 Yxz
60 43093 1 40 10 400 Yxz
61 43093 1 -40 10 440 Yxz
62 43093 1 40 10 440 Yxz
63 32184 0 -40 0 420 yzx
64 32184 0 0 0 420 yzx
65 32184 0 40 0 420 yzx
66 44294 71 0 -20 440 yXz
67 3713 71 0 40 440 xzY
68 3713 71 0 -20 440 xzY
69 3713 71 0 -40 440 xzY
70 3713 71 0 -60 440 xzY
71 3708 0 0 0 420 xyz
72 3713 71 -60 0 420 zyX
73 3713 71 60 0 420 Zyx
74 56908 71 -90 0 420 zyX
75 41897 0 -90 0 420 zyX
76 56908 71 90 0 420 Zyx
77 41897 0 90 0 420 Zyx
78 32123b 14 -115 0 420 zyX
79 32123b 14 115 0 420 Zyx
80 95646 15 0 -260 180 xyz
""")

steps = [
    step(PARTS, 1, 2, (0.87, -0.55, -0.5),  # 1
         "Lay two large motors side by side, the cable sockets to the front. Build both sides as mirror images. They stay loose until step 11.",
         "Legg to store motorer side om side med kabelkontaktene fremover. Bygg sidene speilvendt. De er løse frem til trinn 11.",
         "Положите рядом два больших мотора гнёздами кабелей вперёд. Собирайте стороны зеркально. До шага 11 они не соединены.",
         "Lege zwei große Motoren nebeneinander, die Kabelbuchsen nach vorn. Baue beide Seiten spiegelbildlich. Sie bleiben bis Schritt 11 lose.",
         apart=[([2], (170, 0, 0))]),
    step(PARTS, 3, 8, (0.71, -0.55, -0.71),  # 2
         "Push an 8L axle through each red hub. One hole length sticks out on the inside. Slide on a grey bush inside and one outside, both against the hub.",
         "Skyv en 8L-aksel gjennom hvert røde nav. Én hullengde stikker ut på innsiden. Skyv på en grå bøssing innenfor og en utenfor, begge helt inntil navet.",
         "Вставьте ось 8L в каждую красную ступицу. Внутрь выступает один модуль. Наденьте по серой втулке изнутри и снаружи, вплотную к ступице.",
         "Schiebe eine 8L-Achse durch jede rote Nabe. Innen steht eine Lochlänge über. Stecke innen und außen je eine graue Buchse auf, beide direkt an der Nabe.",
         move=[([3], (-122.2, 0, 0)), ([4], (122.2, 0, 0)), ([5], (48, 0, 0)), ([6], (-48, 0, 0)), ([7], (-229.7, 0, 0)), ([8], (229.7, 0, 0))],
         apart=[([2, 4, 6, 8], (170, 0, 0))]),
    step(PARTS, 9, 14, (0.71, -0.55, -0.71),  # 3
         "Put the tyres on the rims and slide on both rear wheels, deep side out. Lock each one with a grey bush. Pull each wheel: the axle must not move.",
         "Sett dekkene på felgene og skyv på begge bakhjulene med den dype siden ut. Lås hvert hjul med en grå bøssing. Dra i hvert hjul: akselen skal ikke flytte seg.",
         "Наденьте шины на диски, а оба задних колеса на оси глубокой стороной наружу. Закрепите каждое серой втулкой. Потяните за каждое колесо: ось не должна сдвигаться.",
         "Ziehe die Reifen auf die Felgen und schiebe beide Hinterräder mit der tiefen Seite nach außen auf. Sichere jedes mit einer grauen Buchse. Ziehe an jedem Rad: Die Achse darf sich nicht verschieben.",
         move=[([9, 10], (-120.5, 0, 0)), ([11, 12], (120.5, 0, 0)), ([13], (-253.5, 0, 0)), ([14], (253.5, 0, 0))],
         apart=[([2, 4, 6, 8, 11, 12, 14], (170, 0, 0))],
         drop=[1, 3],
         arrows=[[[-421.5, 0, 0], [-350, 0, 0]], [[421.5, 0, 0], [305, 0, 0]]]),
    step(PARTS, 15, 18, (0.71, -0.55, -0.71),  # 4
         "Push two black pins from the inside into the upper tab of each motor. Use the first and the last hole. The middle hole stays empty.",
         "Trykk to svarte pinner innenfra inn i den øvre fliken på hver motor. Bruk det første og det siste hullet. Hullet i midten står tomt.",
         "Вставьте изнутри по два чёрных штифта в верхний выступ каждого мотора. Используйте первое и последнее отверстие. Среднее остаётся пустым.",
         "Stecke von innen je zwei schwarze Stifte in die obere Lasche jedes Motors. Nimm das erste und das letzte Loch. Das mittlere bleibt leer.",
         move=[([15], (50, 0, 0)), ([16], (50, 0, 0)), ([17], (-50, 0, 0)), ([18], (-50, 0, 0))],
         apart=[([2, 4, 6, 8, 11, 12, 14, 17, 18], (170, 0, 0))]),
    step(PARTS, 19, 20, (0.71, -0.55, -0.71),  # 5
         "Stand a 5 × 7 frame on edge on the inner side of each motor. Press the last two side holes of its lower edge, nearest the front, onto the two pins.",
         "Sett en 5 × 7-ramme på høykant på innsiden av hver motor. Trykk de to siste sidehullene i underkanten, nærmest fronten, på de to pinnene.",
         "Поставьте рамку 5 × 7 на ребро с внутренней стороны каждого мотора. Наденьте её на два штифта последними двумя боковыми отверстиями нижнего края, ближайшими к переду.",
         "Stelle innen an jeden Motor einen 5 × 7-Rahmen hochkant. Drücke die letzten beiden Seitenlöcher der unteren Kante, ganz vorn, auf die beiden Stifte.",
         move=[([19], (60, 0, 0)), ([20], (-60, 0, 0))],
         apart=[([2, 4, 6, 8, 11, 12, 14, 17, 18, 20], (170, 0, 0))]),
    step(PARTS, 21, 24, (0.71, -0.55, -0.71),  # 6
         "Push two black pins from the inside into the top edge of each frame. Use the last two side holes again, nearest the front.",
         "Trykk to svarte pinner fra innsiden inn i overkanten på hver ramme. Bruk igjen de to siste sidehullene, nærmest fronten.",
         "Вставьте изнутри по два чёрных штифта в верхний край каждой рамки. Снова используйте последние два боковых отверстия, ближайшие к переду.",
         "Stecke von innen zwei schwarze Stifte in die obere Kante jedes Rahmens. Nimm wieder die letzten beiden Seitenlöcher, ganz vorn.",
         move=[([21], (50, 0, 0)), ([22], (50, 0, 0)), ([23], (-50, 0, 0)), ([24], (-50, 0, 0))],
         apart=[([2, 4, 6, 8, 11, 12, 14, 17, 18, 20, 23, 24], (170, 0, 0))]),
    step(PARTS, 25, 32, (0.71, -0.55, -0.71),  # 7
         "Lay two white 15L beams side by side on the table. Push black pins from the outside into holes 12 and 15, counted from the rear. Push one pin from the inside into hole 13.",
         "Legg to hvite 15L-bjelker side om side på bordet. Trykk svarte pinner fra utsiden inn i hull 12 og 15, talt bakfra. Trykk én pinne fra innsiden inn i hull 13.",
         "Положите на стол рядом две белые балки 15L. Вставьте снаружи чёрные штифты в отверстия 12 и 15, считая сзади. В отверстие 13 вставьте один штифт изнутри.",
         "Lege zwei weiße 15L-Balken nebeneinander auf den Tisch. Stecke von außen schwarze Stifte in Loch 12 und 15, von hinten gezählt. Stecke von innen einen Stift in Loch 13.",
         show=range(25, 33),
         move=[([26], (-50, 0, 0)), ([27], (-50, 0, 0)), ([28], (50, 0, 0))],
         apart=[(range(29, 33), (170, 0, 0))]),
    step(PARTS, 33, 34, (0.71, -0.55, -0.71),  # 8
         "Press a grey block onto each inner pin. Its cross hole stands upright and is one hole further forward.",
         "Trykk en grå kloss på hver indre pinne. Krysshullet står loddrett og er ett hull lenger frem.",
         "Наденьте на каждый внутренний штифт серый блок. Его крестовое отверстие стоит вертикально, на одно отверстие впереди.",
         "Drücke auf jeden inneren Stift einen grauen Block. Sein Kreuzloch steht senkrecht, ein Loch weiter vorn.",
         show=range(25, 33),
         move=[([33], (49.8, 0, 0)), ([34], (-49.8, 0, 0))],
         apart=[([*range(29, 33), 34], (170, 0, 0))]),
    step(PARTS, 35, 34, (0.71, -0.55, -0.71),  # 9
         "Press each white beam from the inside onto the frame pins with holes 1 and 3. The long ends point forward.",
         "Trykk hver hvite bjelke innenfra på rammepinnene med hull 1 og 3. De lange endene peker fremover.",
         "Наденьте каждую белую балку изнутри отверстиями 1 и 3 на штифты рамки. Длинные концы смотрят вперёд.",
         "Drücke jeden weißen Balken von innen mit Loch 1 und 3 auf die Rahmenstifte. Die langen Enden zeigen nach vorn.",
         move=[([*range(25, 29), 33], (70, 0, 0)), ([*range(29, 33), 34], (-70, 0, 0))],
         apart=[([2, 4, 6, 8, 11, 12, 14, 17, 18, 20, 23, 24, *range(29, 33), 34], (170, 0, 0))]),
    step(PARTS, 35, 38, (0.71, -0.55, -0.71),  # 10
         "Stand a black pin in the top of each frame, in the hole between the two side pins. Push a blue axle pin into each grey block, cross end down.",
         "Sett en svart pinne på toppen av hver ramme, i hullet mellom de to sidepinnene. Trykk en blå akselpinne ned i hver grå kloss med krysset ned.",
         "Вставьте по чёрному штифту сверху в каждую рамку, в отверстие между двумя боковыми штифтами. Вставьте синий осевой штифт крестовым концом вниз в каждый серый блок.",
         "Stecke oben in jeden Rahmen einen schwarzen Stift, in das Loch zwischen den beiden seitlichen Stiften. Drücke je einen blauen Achsstift mit dem Kreuzende nach unten in jeden grauen Block.",
         move=[([35], (0, -50, 0)), ([36], (0, -50, 0)), ([37], (0, -49.4, 0)), ([38], (0, -49.4, 0))]),
    step(PARTS, 39, 40, (0.71, -0.55, -0.71),  # 11
         "Join the two sides with two grey 7L beams. The rear beam goes onto the black pins with its end holes, the front one onto the blue pins with holes 3 and 5. If a rear wheel leans, push in the pins of step 4.",
         "Fest de to sidene sammen med to grå 7L-bjelker. Den bakre går på de svarte pinnene med endehullene, den fremre på de blå pinnene med hull 3 og 5. Hvis et bakhjul heller, trykker du pinnene fra trinn 4 helt inn.",
         "Соедините две стороны двумя серыми балками 7L. Задняя садится крайними отверстиями на чёрные штифты, передняя отверстиями 3 и 5 на синие. Если заднее колесо наклоняется, вставьте штифты из шага 4 до упора.",
         "Verbinde die beiden Seiten mit zwei grauen 7L-Balken. Der hintere kommt mit den Endlöchern auf die schwarzen Stifte, der vordere mit Loch 3 und 5 auf die blauen. Neigt sich ein Hinterrad, drücke die Stifte aus Schritt 4 ganz ein.",
         move=[([39], (0, -59.8, 0)), ([40], (0, -59.8, 0))]),
    step(PARTS, 41, 44, (0.71, -0.55, -0.71),  # 12
         "Stand four black pins in the grey beams for the EV3. At the rear use holes 3 and 5. At the front use the end holes.",
         "Sett fire svarte pinner opp i de grå bjelkene til EV3-klossen. Bruk hull 3 og 5 bak. Bruk endehullene foran.",
         "Вставьте сверху в серые балки четыре чёрных штифта для блока EV3. Сзади используйте отверстия 3 и 5. Спереди используйте крайние отверстия.",
         "Stecke oben in die grauen Balken vier schwarze Stifte für den EV3-Stein. Nimm hinten Loch 3 und 5. Nimm vorn die Endlöcher.",
         move=[([41], (0, -50, 0)), ([42], (0, -50, 0)), ([43], (0, -50, 0)), ([44], (0, -50, 0))]),
    step(PARTS, 45, 49, (-0.71, -0.55, -0.71),  # 13
         "Hold the medium motor: red output down, the tabs with three holes to the rear. Push a black pin from the outside into the lowest hole of each tab. Press a black T beam onto each pin with the end of its stem.",
         "Hold den mellomstore motoren med den røde utgangen ned og de to flikene med tre hull bakover. Trykk en svart pinne utenfra inn i det nederste hullet i hver flik. Trykk en svart T-bjelke på hver pinne med enden av stammen.",
         "Держите средний мотор красным выходом вниз, двумя выступами с тремя отверстиями назад. Вставьте снаружи по чёрному штифту в нижнее отверстие каждого выступа. Наденьте на каждый штифт чёрную Т-образную балку концом ножки.",
         "Halte den mittleren Motor mit dem roten Abtrieb nach unten und den beiden Laschen mit drei Löchern nach hinten. Stecke von außen einen schwarzen Stift in das unterste Loch jeder Lasche. Drücke auf jeden Stift einen schwarzen T-Balken mit dem Ende des Stegs.",
         show=range(45, 50),
         move=[([46], (-50, 0, 0)), ([47], (50, 0, 0)), ([48], (-101.8, 0, 0)), ([49], (101.8, 0, 0))]),
    step(PARTS, 50, 53, (-0.12, -1, -0.75),  # 14
         "The bar of each T is on top. Push a long blue pin from the outside, long end first, through its middle hole into the motor. Push a black pin from the outside into its rear hole.",
         "Tverrstykket på hver T er øverst. Trykk en lang blå pinne utenfra, den lange enden først, gjennom midthullet og inn i motoren. Trykk en svart pinne utenfra inn i det bakre hullet.",
         "Перекладина каждой Т-образной балки сверху. Вставьте снаружи длинный синий штифт длинным концом через её среднее отверстие в мотор. В заднее отверстие вставьте снаружи чёрный штифт.",
         "Der Querbalken jedes T liegt oben. Schiebe von außen einen langen blauen Stift mit dem langen Ende voran durch sein mittleres Loch in den Motor. Stecke von außen einen schwarzen Stift in das hintere Loch.",
         show=range(45, 50),
         move=[([50], (-72, 0, 0)), ([51], (72, 0, 0)), ([52], (-50, 0, 0)), ([53], (50, 0, 0))]),
    step(PARTS, 54, 54, (-0.71, -0.55, -0.71),  # 15
         "Press a grey 9L beam onto the two pins on the left. Hole 7 takes the black pin and hole 8 the blue pin, counted from the rear.",
         "Trykk en grå 9L-bjelke på de to pinnene til venstre. Hull 7 tar den svarte pinnen og hull 8 den blå, talt bakfra.",
         "Наденьте серую балку 9L на два штифта слева. Отверстие 7 садится на чёрный штифт, отверстие 8 на синий, считая сзади.",
         "Drücke einen grauen 9L-Balken auf die beiden Stifte links. Loch 7 nimmt den schwarzen Stift auf, Loch 8 den blauen, von hinten gezählt.",
         show=range(45, 54),
         move=[([54], (-63.8, 0, 0))]),
    step(PARTS, 55, 54, (-0.87, -0.55, -0.5),  # 16
         "Hold the motor in front of the white beams, red output down. Press the grey beam from the left onto the two free pins of the left white beam. They go into holes 1 and 4.",
         "Hold motoren foran de hvite bjelkene med den røde utgangen ned. Trykk den grå bjelken fra venstre på de to frie pinnene på den venstre hvite bjelken. De går inn i hull 1 og 4.",
         "Держите мотор перед белыми балками красным выходом вниз. Наденьте серую балку слева на два свободных штифта левой белой балки. Они входят в отверстия 1 и 4.",
         "Halte den Motor vor die weißen Balken, den roten Abtrieb nach unten. Drücke den grauen Balken von links auf die beiden freien Stifte des linken weißen Balkens. Sie kommen in Loch 1 und 4.",
         move=[(range(45, 55), (-66, 0, 0))]),
    step(PARTS, 55, 55, (0.5, -0.55, 0.87),  # 17
         "Press the other grey 9L beam onto the four pins on the right. Holes 1 and 4 go onto the white beam, holes 7 and 8 onto the T beam.",
         "Trykk den andre grå 9L-bjelken på de fire pinnene til høyre. Hull 1 og 4 går på den hvite bjelken, hull 7 og 8 på T-bjelken.",
         "Наденьте вторую серую балку 9L на четыре штифта справа. Отверстия 1 и 4 садятся на белую балку, 7 и 8 на Т-образную.",
         "Drücke den anderen grauen 9L-Balken auf die vier Stifte rechts. Loch 1 und 4 kommen auf den weißen Balken, Loch 7 und 8 auf den T-Balken.",
         move=[([55], (63.8, 0, 0))]),
    step(PARTS, 56, 62, (0.26, -0.55, 0.97),  # 18
         "Lay two grey 5L beams on the table. Push the round ends of five blue axle pins into them from above. One beam gets three pins in holes 1, 3 and 5, the other gets two in its end holes.",
         "Legg to grå 5L-bjelker på bordet. Trykk de runde endene av fem blå akselpinner ned i dem. Den ene bjelken får tre pinner i hull 1, 3 og 5, den andre får to i endehullene.",
         "Положите на стол две серые балки 5L. Вставьте в них сверху круглыми концами пять синих осевых штифтов. В одну балку входят три штифта в отверстия 1, 3 и 5, в другую два в крайние отверстия.",
         "Lege zwei graue 5L-Balken auf den Tisch. Stecke von oben fünf blaue Achsstifte mit den runden Enden hinein. Ein Balken bekommt drei Stifte in Loch 1, 3 und 5, der andere zwei in die Endlöcher.",
         show=range(56, 63),
         move=[([58], (0, -50, 0)), ([59], (0, -50, 0)), ([60], (0, -50, 0)), ([61], (0, -50, 0)), ([62], (0, -50, 0))]),
    step(PARTS, 63, 65, (0.26, -0.55, 0.97),  # 19
         "Press three black blocks onto the cross ends. Their round holes point to the wheels.",
         "Trykk tre svarte klosser ned på kryssendene. De runde hullene peker mot hjulene.",
         "Наденьте на крестовые концы три чёрных блока. Их круглые отверстия смотрят к колёсам.",
         "Drücke drei schwarze Blöcke auf die Kreuzenden. Ihre runden Löcher zeigen zu den Rädern.",
         show=range(56, 63),
         move=[([63], (0, -51.3, 0)), ([64], (0, -51.3, 0)), ([65], (0, -51.3, 0))]),
    step(PARTS, 66, 67, (0.45, 0.75, 0.9),  # 20
         "Put a grey bush flush on one end of a 7L axle. Push the other end up from below, through the empty middle hole of the beam and through the block.",
         "Sett en grå bøssing helt ytterst på en 7L-aksel. Skyv den andre enden opp nedenfra, gjennom det tomme midthullet i bjelken og gjennom klossen.",
         "Наденьте серую втулку на самый конец оси 7L. Другой конец проведите снизу вверх через пустое среднее отверстие балки и через блок.",
         "Stecke eine graue Buchse bündig auf ein Ende einer 7L-Achse. Schiebe das andere Ende von unten durch das leere mittlere Loch des Balkens und durch den Block.",
         show=range(56, 66),
         move=[([66, 67], (0, 159.4, 0))]),
    step(PARTS, 68, 70, (0.55, -1.15, 0.75),  # 21
         "Slide three grey bushes down onto the axle, one after the other. One hole length of the axle stays free at the top.",
         "Skyv tre grå bøssinger ned på akselen, én etter én. Én hullengde av akselen står fri øverst.",
         "Наденьте на ось сверху три серые втулки одну за другой. Вверху остаётся свободным один модуль оси.",
         "Schiebe drei graue Buchsen nacheinander von oben auf die Achse. Oben bleibt eine Lochlänge der Achse frei.",
         show=range(56, 68),
         move=[([68], (0, -99.5, 0)), ([69], (0, -119.5, 0)), ([70], (0, -139.5, 0))]),
    step(PARTS, 71, 73, (0.87, -0.55, 0.5),  # 22
         "Slide a 12L axle through all three blocks, behind the upright axle. Put a grey bush on each side, close to the block. The axle must turn easily.",
         "Skyv en 12L-aksel gjennom alle tre klossene, bak den loddrette akselen. Sett en grå bøssing på hver side, nær klossen. Akselen skal gå lett rundt.",
         "Проведите ось 12L через все три блока, позади вертикальной оси. Наденьте с каждой стороны серую втулку рядом с блоком. Ось должна легко вращаться.",
         "Schiebe eine 12L-Achse durch alle drei Blöcke, hinter der senkrechten Achse. Setze auf jeder Seite eine graue Buchse nahe an den Block. Die Achse muss sich leicht drehen.",
         show=range(56, 71),
         move=[([71], (215.5, 0, 0)), ([72], (-48, 0, 0)), ([73], (313, 0, 0))],
         drop=[1]),
    step(PARTS, 74, 79, (0.3, -0.7, 0.95),  # 23
         "Slide on both front wheels, deep side out. Lock each one with a yellow half bush. Leave a little play.",
         "Skyv på begge forhjulene med den dype siden ut. Lås hvert hjul med en gul halvbøssing. La det være litt slakk.",
         "Наденьте оба передних колеса глубокой стороной наружу. Закрепите каждое жёлтой полувтулкой. Оставьте небольшой зазор.",
         "Schiebe beide Vorderräder mit der tiefen Seite nach außen auf. Sichere jedes mit einer gelben halben Buchse. Lass etwas Spiel.",
         show=range(56, 74),
         move=[([74, 75], (-104, 0, 0)), ([76, 77], (100, 0, 0)), ([78], (-203.3, 0, 0)), ([79], (203.3, 0, 0))],
         drop=[1, 4],
         arrows=[[[-306.3, 0, 420], [-232, 0, 420]], [[306.3, 0, 420], [238, 0, 420]]]),
    step(PARTS, 80, 79, (0.5, -0.35, 0.87),  # 24
         "Lift the car and push the upright axle from below into the red motor output, up to the bush. The wheels sit behind the upright axle. Pull down gently: the axle must hold.",
         "Løft bilen og skyv den loddrette akselen nedenfra inn i den røde motorutgangen, helt til bøssingen. Hjulene sitter bak den loddrette akselen. Dra forsiktig ned: akselen skal sitte fast.",
         "Поднимите машину и вставьте вертикальную ось снизу в красный выход мотора до втулки. Колёса находятся позади вертикальной оси. Осторожно потяните вниз: ось должна держаться.",
         "Hebe das Auto an und schiebe die senkrechte Achse von unten bis zur Buchse in den roten Motorabtrieb. Die Räder sitzen hinter der senkrechten Achse. Ziehe vorsichtig nach unten: Die Achse muss halten.",
         move=[(range(56, 80), (0, 65.5, 0))]),
    step(PARTS, 80, 80, (1, -0.3, 0.75),  # 25
         "Lower the EV3 onto the four black pins, ports A–D to the front. For a new battery, unplug all three cables and pull it straight up again.",
         "Senk EV3-klossen ned på de fire svarte pinnene med port A–D fremover. Når du skal bytte batteri, trekker du ut alle tre kablene og drar den rett opp igjen.",
         "Опустите блок EV3 на четыре чёрных штифта портами A–D вперёд. Чтобы сменить батарею, отсоедините все три кабеля и снимите блок прямо вверх.",
         "Senke den EV3-Stein mit den Anschlüssen A–D nach vorn auf die vier schwarzen Stifte. Zum Batteriewechsel ziehst du alle drei Kabel heraus und den Stein gerade nach oben ab.",
         move=[([80], (0, -111, 0))]),
    step(PARTS, 81, 80, (-0.8, -0.5, 0.75),  # 26
         "Plug a 25 cm cable into the steering motor. Plug its other end into port A.",
         "Koble en kabel på 25 cm til styremotoren. Koble den andre enden til port A.",
         "Подключите кабель 25 см к рулевому мотору. Другой конец подключите к порту A.",
         "Stecke ein 25-cm-Kabel in den Lenkmotor. Stecke das andere Ende in Anschluss A.",
         move=[([45, 80], (0, 0, 0))],
         arrows=[[[0, -252, 425], [-5, -290, 425], [-50, -300, 390], [-58, -290, 360], [-57, -233, 320]]]),
    step(PARTS, 81, 80, (-0.8, -0.5, 0.75),  # 27
         "Plug the second 25 cm cable into the left motor. Lead it straight up behind the front wheel and into port B.",
         "Koble den andre kabelen på 25 cm til venstre motor. Før den rett opp bak forhjulet og inn i port B.",
         "Подключите второй кабель 25 см к левому мотору. Выведите его прямо вверх позади переднего колеса и подключите к порту B.",
         "Stecke das zweite 25-cm-Kabel in den linken Motor. Führe es hinter dem Vorderrad gerade nach oben und in Anschluss B.",
         move=[([1, 80], (0, 0, 0))],
         arrows=[[[-80, -42, 241], [-84, -46, 285], [-104, -120, 320], [-114, -215, 332], [-92, -280, 335], [-50, -285, 335], [-29, -235, 320]]]),
    step(PARTS, 81, 80, (0.8, -0.5, 0.75),  # 28
         "Do the same on the right with the third cable. It goes from the right motor to port C.",
         "Gjør det samme til høyre med den tredje kabelen. Den går fra høyre motor til port C.",
         "Сделайте то же самое справа с третьим кабелем. Он идёт от правого мотора к порту C.",
         "Mache dasselbe rechts mit dem dritten Kabel. Es geht vom rechten Motor zu Anschluss C.",
         move=[([2, 80], (0, 0, 0))],
         arrows=[[[80, -42, 241], [84, -46, 285], [104, -120, 320], [112, -215, 332], [85, -280, 335], [25, -285, 335], [-1, -235, 320]]]),
    step(PARTS, 81, 80, (-0.26, -0.55, 0.97),  # 29
         "Turn the front wheels 12° to each side by hand. Neither the cables nor the car may touch them. Lift the car by the white beams, not by the wheels.",
         "Drei forhjulene 12° til hver side for hånd. Verken kablene eller bilen skal ta borti dem. Løft bilen i de hvite bjelkene, ikke i hjulene.",
         "Поверните передние колёса рукой на 12° в каждую сторону. Ни кабели, ни машина не должны их касаться. Поднимайте машину за белые балки, а не за колёса.",
         "Drehe die Vorderräder von Hand 12° zu jeder Seite. Weder die Kabel noch das Auto dürfen sie berühren. Hebe das Auto an den weißen Balken an, nicht an den Rädern.",
         move=[(range(56, 80), (0, 0, 0))],
         arrows=[[[-118, -78, 350], [-138, -78, 390], [-142, -78, 440], [-133, -78, 490]], [[118, -78, 520], [136, -78, 480], [142, -78, 440], [133, -78, 392]]]),
]

cables = "3 × 25 cm"
notes = [
    ("You need the sets 45544 and 45560, no extra parts.",
     "Du trenger settene 45544 og 45560, ingen ekstra deler.",
     "Нужны наборы 45544 и 45560, других деталей не требуется.",
     "Du brauchst die Sets 45544 und 45560, keine weiteren Teile."),
    ("Fit the battery in the EV3 first. The rechargeable pack and the plain cover both fit.",
     "Sett batteriet i EV3-klossen først. Både det oppladbare batteriet og det vanlige dekselet passer.",
     "Сначала вставьте батарею в блок EV3. Подходят и аккумулятор, и обычная крышка.",
     "Setze zuerst den Akku oder die Batterien in den EV3-Stein. Akku und normale Abdeckung passen beide."),
    ("Front, left and right are as seen by a driver. The front is where the medium motor sits.",
     "Foran, venstre og høyre er slik en fører ser det. Foran er der den mellomstore motoren sitter.",
     "Перед, лево и право указаны, как их видит водитель. Перед там, где средний мотор.",
     "Vorn, links und rechts gelten aus Sicht des Fahrers. Vorn ist dort, wo der mittlere Motor sitzt."),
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
    build(__file__, "Twin Deck", steps, cables, notes, cover=[1, -0.67, 0.85], front=[0.12, -0.2, 1], back=[-0.12, -0.2, -1], underside=[0.24, 1, 0.16])
