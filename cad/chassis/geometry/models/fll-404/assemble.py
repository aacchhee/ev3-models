"""Through Shaft, a teaching chassis of our own. 20 LDU per hole, +Z to the nose and +Y down."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ownguide import build, parts, step

# number part colour x y z rotation, in the order of the steps
PARTS = parts("""
1 95658 15 0 0 0 XyZ
2 3708 0 0 0 0 xyz
3 3713 71 40 0 0 Zyx
4 3713 71 60 0 0 Zyx
5 3713 71 -40 0 0 zyX
6 3713 71 -60 0 0 zyX
7 6558 1 0 -60 40 xyz
8 6558 1 0 -60 80 xyz
9 64179 71 -20 -100 20 yxZ
10 64179 71 20 -100 20 yxZ
11 56908 71 -90 0 0 zyX
12 41897 0 -90 0 0 zyX
13 56908 71 90 0 0 Zyx
14 41897 0 90 0 0 Zyx
15 32123b 14 -115 0 0 zyX
16 32123b 14 115 0 0 Zyx
17 2780 0 -30 -140 40 xyz
18 2780 0 -30 -140 80 xyz
19 2780 0 30 -140 40 xyz
20 2780 0 30 -140 80 xyz
21 32278 15 -40 -140 180 Yxz
22 2780 0 -50 -140 260 xyz
23 2780 0 -50 -140 320 xyz
24 2780 0 -30 -140 280 xyz
25 32278 15 40 -140 180 Yxz
26 2780 0 50 -140 260 xyz
27 2780 0 50 -140 320 xyz
28 2780 0 30 -140 280 xyz
29 6536 71 -20 -140 300 YZx
30 6536 71 20 -140 300 YZx
31 2780 0 -20 -150 60 yXz
32 2780 0 20 -150 60 yXz
33 43093 1 -20 -150 300 yXz
34 43093 1 20 -150 300 yXz
35 32524 71 0 -160 60 Zyx
36 32524 71 0 -160 300 Zyx
37 2780 0 -60 -170 60 yXz
38 2780 0 -60 -170 300 yXz
39 2780 0 60 -170 60 yXz
40 2780 0 60 -170 300 yXz
41 99455 15 0 -70 440 XZY
42 2780 0 -30 -100 400 xyz
43 2780 0 30 -100 400 xyz
44 60484 0 -40 -100 400 ZxY
45 60484 0 40 -100 400 ZxY
46 6558 1 -40 -140 400 xyz
47 6558 1 40 -140 400 XyZ
48 2780 0 -50 -140 380 xyz
49 2780 0 50 -140 380 xyz
50 40490 71 -60 -140 340 Yxz
51 40490 71 60 -140 340 Yxz
52 32316 71 0 20 400 Zyx
53 32316 71 0 20 440 Zyx
54 43093 1 -40 10 400 Yxz
55 43093 1 0 10 400 Yxz
56 43093 1 40 10 400 Yxz
57 43093 1 -40 10 440 Yxz
58 43093 1 40 10 440 Yxz
59 32184 0 -40 0 420 yzx
60 32184 0 0 0 420 yzx
61 32184 0 40 0 420 yzx
62 44294 71 0 -20 440 yXz
63 3713 71 0 40 440 xzY
64 3713 71 0 -20 440 xzY
65 3713 71 0 -40 440 xzY
66 3713 71 0 -60 440 xzY
67 3708 0 0 0 420 xyz
68 3713 71 -60 0 420 zyX
69 3713 71 60 0 420 Zyx
70 56908 71 -90 0 420 zyX
71 41897 0 -90 0 420 zyX
72 56908 71 90 0 420 Zyx
73 41897 0 90 0 420 Zyx
74 32123b 14 -115 0 420 zyX
75 32123b 14 115 0 420 Zyx
76 95646 15 0 -260 180 xyz
""")

steps = [
    step(PARTS, 1, 1, (0.71, -0.55, -0.71),  # 1
         "Lay the large motor on the table. The red hub is at the rear and the cable socket points to the front. The tab with three holes stands upright above the hub.",
         "Legg den store motoren på bordet. Det røde navet er bak, og kabelkontakten peker fremover. Fliken med tre hull står opp over navet.",
         "Положите большой мотор на стол. Красная ступица сзади, гнездо кабеля смотрит вперёд. Выступ с тремя отверстиями стоит над ступицей.",
         "Lege den großen Motor auf den Tisch. Die rote Nabe ist hinten, die Kabelbuchse zeigt nach vorn. Die Lasche mit drei Löchern steht über der Nabe.",
         ),
    step(PARTS, 2, 6, (0.4, -0.75, -0.92),  # 2
         "Push a 12L axle through the red hub until both sides stick out equally far. Slide two grey bushes onto each side, up to the motor.",
         "Skyv en 12L-aksel gjennom det røde navet til den stikker like langt ut på begge sider. Skyv to grå bøssinger på hver side, helt inntil motoren.",
         "Вставьте ось 12L в красную ступицу так, чтобы она выступала с обеих сторон одинаково. Наденьте с каждой стороны по две серые втулки вплотную к мотору.",
         "Schiebe eine 12L-Achse durch die rote Nabe, bis sie auf beiden Seiten gleich weit übersteht. Stecke auf jede Seite zwei graue Buchsen bis an den Motor.",
         move=[([2], (196.5, 0, 0)), ([3, 4], (316, 0, 0)), ([5, 6], (-48, 0, 0))]),
    step(PARTS, 7, 10, (0.26, -0.55, -0.97),  # 3
         "Push two long blue pins halfway through the first and last hole of the upper tab. Stand a 5 × 7 frame on edge on each side. The last two side holes of its lower edge, nearest the front, go onto the pins.",
         "Trykk to lange blå pinner halvveis gjennom det første og siste hullet i den øvre fliken. Sett en 5 × 7-ramme på høykant på hver side. De to siste sidehullene i underkanten, nærmest fronten, går på pinnene.",
         "Вставьте два длинных синих штифта до середины в первое и последнее отверстие верхнего выступа. Поставьте с каждой стороны на ребро рамку 5 × 7. Последние два боковых отверстия её нижнего края, ближайшие к переду, садятся на штифты.",
         "Schiebe zwei lange blaue Stifte halb durch das erste und letzte Loch der oberen Lasche. Stelle auf jede Seite einen 5 × 7-Rahmen hochkant. Die letzten beiden Seitenlöcher der unteren Kante, ganz vorn, kommen auf die Stifte.",
         move=[([7], (-72, 0, 0)), ([8], (-72, 0, 0)), ([9], (-132, 0, 0)), ([10], (48, 0, 0))]),
    step(PARTS, 11, 16, (0.71, -0.55, -0.71),  # 4
         "Put the tyres on the rims. Slide on both rear wheels, deep side out, up to the grey bushes. Lock each one with a yellow half bush.",
         "Sett dekkene på felgene. Skyv på begge bakhjulene med den dype siden ut, helt inntil de grå bøssingene. Lås hvert hjul med en gul halvbøssing.",
         "Наденьте шины на диски. Наденьте оба задних колеса глубокой стороной наружу, вплотную к серым втулкам. Закрепите каждое жёлтой полувтулкой.",
         "Ziehe die Reifen auf die Felgen. Schiebe beide Hinterräder mit der tiefen Seite nach außen bis an die grauen Buchsen. Sichere jedes mit einer gelben halben Buchse.",
         move=[([11, 12], (-105.5, 0, 0)), ([13, 14], (105.5, 0, 0)), ([15], (-233.3, 0, 0)), ([16], (233.3, 0, 0))],
         drop=[1, 3],
         arrows=[[[-336.3, 0, 0], [-275, 0, 0]], [[336.3, 0, 0], [232, 0, 0]]]),
    step(PARTS, 17, 20, (0.5, -0.55, 0.87),  # 5
         "Push two black pins from the outside into the top edge of each frame. Use the last two side holes again, nearest the front.",
         "Trykk to svarte pinner utenfra inn i overkanten på hver ramme. Bruk igjen de to siste sidehullene, nærmest fronten.",
         "Вставьте снаружи по два чёрных штифта в верхний край каждой рамки. Снова используйте последние два боковых отверстия, ближайшие к переду.",
         "Stecke von außen zwei schwarze Stifte in die obere Kante jedes Rahmens. Nimm wieder die letzten beiden Seitenlöcher, ganz vorn.",
         move=[([17], (-50, 0, 0)), ([18], (-50, 0, 0)), ([19], (50, 0, 0)), ([20], (50, 0, 0))]),
    step(PARTS, 21, 28, (-0.5, -0.55, 0.87),  # 6
         "Lay two white 15L beams side by side on the table. Push black pins from the outside into holes 12 and 15, counted from the rear. Push one pin from the inside into hole 13.",
         "Legg to hvite 15L-bjelker side om side på bordet. Trykk svarte pinner fra utsiden inn i hull 12 og 15, talt bakfra. Trykk én pinne fra innsiden inn i hull 13.",
         "Положите на стол рядом две белые балки 15L. Вставьте снаружи чёрные штифты в отверстия 12 и 15, считая сзади. В отверстие 13 вставьте один штифт изнутри.",
         "Lege zwei weiße 15L-Balken nebeneinander auf den Tisch. Stecke von außen schwarze Stifte in Loch 12 und 15, von hinten gezählt. Stecke von innen einen Stift in Loch 13.",
         show=range(21, 29),
         move=[([22], (-50, 0, 0)), ([23], (-50, 0, 0)), ([24], (50, 0, 0))],
         apart=[(range(25, 29), (110, 0, 0))]),
    step(PARTS, 29, 30, (-0.26, -0.55, 0.97),  # 7
         "Press a grey block onto each inner pin. Its cross hole stands upright and is one hole further forward.",
         "Trykk en grå kloss på hver indre pinne. Krysshullet står loddrett og er ett hull lenger frem.",
         "Наденьте на каждый внутренний штифт серый блок. Его крестовое отверстие стоит вертикально, на одно отверстие впереди.",
         "Drücke auf jeden inneren Stift einen grauen Block. Sein Kreuzloch steht senkrecht, ein Loch weiter vorn.",
         show=range(21, 29),
         move=[([29], (49.8, 0, 0)), ([30], (-49.8, 0, 0))],
         apart=[([*range(25, 29), 30], (110, 0, 0))]),
    step(PARTS, 31, 30, (0.26, -0.55, 0.97),  # 8
         "Press each white beam from the outside onto the frame pins with holes 1 and 3. The long ends point forward, the grey blocks face each other.",
         "Trykk hver hvite bjelke utenfra på rammepinnene med hull 1 og 3. De lange endene peker fremover, de grå klossene vender mot hverandre.",
         "Наденьте каждую белую балку снаружи отверстиями 1 и 3 на штифты рамки. Длинные концы смотрят вперёд, серые блоки обращены друг к другу.",
         "Drücke jeden weißen Balken von außen mit Loch 1 und 3 auf die Rahmenstifte. Die langen Enden zeigen nach vorn, die grauen Blöcke zueinander.",
         move=[([*range(21, 25), 29], (-75, 0, 0)), ([*range(25, 29), 30], (75, 0, 0))]),
    step(PARTS, 31, 34, (0.26, -0.55, 0.97),  # 9
         "Stand a black pin in the top of each frame, in the hole between the two side pins. Push a blue axle pin into each grey block, cross end down.",
         "Sett en svart pinne på toppen av hver ramme, i hullet mellom de to sidepinnene. Trykk en blå akselpinne ned i hver grå kloss med krysset ned.",
         "Вставьте по чёрному штифту сверху в каждую рамку, в отверстие между двумя боковыми штифтами. Вставьте синий осевой штифт крестовым концом вниз в каждый серый блок.",
         "Stecke oben in jeden Rahmen einen schwarzen Stift, in das Loch zwischen den beiden seitlichen Stiften. Drücke je einen blauen Achsstift mit dem Kreuzende nach unten in jeden grauen Block.",
         move=[([31], (0, -50, 0)), ([32], (0, -50, 0)), ([33], (0, -49.4, 0)), ([34], (0, -49.4, 0))]),
    step(PARTS, 35, 36, (0.26, -0.55, 0.97),  # 10
         "Press a grey 7L beam across the two black pins at the rear. Press another across the two blue pins at the front. Use holes 3 and 5 of each beam.",
         "Trykk en grå 7L-bjelke på tvers over de to svarte pinnene bak. Trykk en til over de to blå pinnene foran. Bruk hull 3 og 5 i begge bjelkene.",
         "Наденьте серую балку 7L поперёк на два чёрных штифта сзади. Вторую наденьте на два синих штифта спереди. Используйте отверстия 3 и 5 каждой балки.",
         "Drücke einen grauen 7L-Balken quer auf die beiden schwarzen Stifte hinten. Drücke einen zweiten auf die beiden blauen Stifte vorn. Nimm bei beiden Balken Loch 3 und 5.",
         move=[([35], (0, -59.8, 0)), ([36], (0, -59.8, 0))]),
    step(PARTS, 37, 40, (0.26, -0.55, 0.97),  # 11
         "Stand a black pin in every end hole of the two grey beams. They will carry the EV3.",
         "Sett en svart pinne i hvert endehull på de to grå bjelkene. De skal bære EV3-klossen.",
         "Вставьте по чёрному штифту в каждое крайнее отверстие двух серых балок. На них встанет блок EV3.",
         "Stecke in jedes Endloch der beiden grauen Balken einen schwarzen Stift. Sie tragen später den EV3-Stein.",
         move=[([37], (0, -50, 0)), ([38], (0, -50, 0)), ([39], (0, -50, 0)), ([40], (0, -50, 0))]),
    step(PARTS, 41, 45, (-0.71, -0.55, -0.71),  # 12
         "Hold the medium motor: red output down, the tabs with three holes to the rear. Push a black pin from the outside into the lowest hole of each tab. Press a black T beam onto each pin with the end of its stem.",
         "Hold den mellomstore motoren med den røde utgangen ned og de to flikene med tre hull bakover. Trykk en svart pinne utenfra inn i det nederste hullet i hver flik. Trykk en svart T-bjelke på hver pinne med enden av stammen.",
         "Держите средний мотор красным выходом вниз, двумя выступами с тремя отверстиями назад. Вставьте снаружи по чёрному штифту в нижнее отверстие каждого выступа. Наденьте на каждый штифт чёрную Т-образную балку концом ножки.",
         "Halte den mittleren Motor mit dem roten Abtrieb nach unten und den beiden Laschen mit drei Löchern nach hinten. Stecke von außen einen schwarzen Stift in das unterste Loch jeder Lasche. Drücke auf jeden Stift einen schwarzen T-Balken mit dem Ende des Stegs.",
         show=range(41, 46),
         move=[([42], (-50, 0, 0)), ([43], (50, 0, 0)), ([44], (-101.8, 0, 0)), ([45], (101.8, 0, 0))]),
    step(PARTS, 46, 49, (-0.12, -1, -0.75),  # 13
         "The bar of each T is on top. Push a long blue pin from the outside, long end first, through its middle hole into the motor. Push a black pin from the outside into its rear hole.",
         "Tverrstykket på hver T er øverst. Trykk en lang blå pinne utenfra, den lange enden først, gjennom midthullet og inn i motoren. Trykk en svart pinne utenfra inn i det bakre hullet.",
         "Перекладина каждой Т-образной балки сверху. Вставьте снаружи длинный синий штифт длинным концом через её среднее отверстие в мотор. В заднее отверстие вставьте снаружи чёрный штифт.",
         "Der Querbalken jedes T liegt oben. Schiebe von außen einen langen blauen Stift mit dem langen Ende voran durch sein mittleres Loch in den Motor. Stecke von außen einen schwarzen Stift in das hintere Loch.",
         show=range(41, 46),
         move=[([46], (-72, 0, 0)), ([47], (72, 0, 0)), ([48], (-50, 0, 0)), ([49], (50, 0, 0))]),
    step(PARTS, 50, 50, (-0.71, -0.55, -0.71),  # 14
         "Press a grey 9L beam onto the two pins on the left. Hole 7 takes the black pin and hole 8 the blue pin, counted from the rear.",
         "Trykk en grå 9L-bjelke på de to pinnene til venstre. Hull 7 tar den svarte pinnen og hull 8 den blå, talt bakfra.",
         "Наденьте серую балку 9L на два штифта слева. Отверстие 7 садится на чёрный штифт, отверстие 8 на синий, считая сзади.",
         "Drücke einen grauen 9L-Balken auf die beiden Stifte links. Loch 7 nimmt den schwarzen Stift auf, Loch 8 den blauen, von hinten gezählt.",
         show=range(41, 50),
         move=[([50], (-63.8, 0, 0))]),
    step(PARTS, 51, 50, (-0.87, -0.55, -0.5),  # 15
         "Hold the motor in front of the white beams, red output down. Press the grey beam from the left onto the two free pins of the left white beam. They go into holes 1 and 4.",
         "Hold motoren foran de hvite bjelkene med den røde utgangen ned. Trykk den grå bjelken fra venstre på de to frie pinnene på den venstre hvite bjelken. De går inn i hull 1 og 4.",
         "Держите мотор перед белыми балками красным выходом вниз. Наденьте серую балку слева на два свободных штифта левой белой балки. Они входят в отверстия 1 и 4.",
         "Halte den Motor vor die weißen Balken, den roten Abtrieb nach unten. Drücke den grauen Balken von links auf die beiden freien Stifte des linken weißen Balkens. Sie kommen in Loch 1 und 4.",
         move=[(range(41, 51), (-66, 0, 0))]),
    step(PARTS, 51, 51, (0.5, -0.55, 0.87),  # 16
         "Press the other grey 9L beam onto the four pins on the right. Holes 1 and 4 go onto the white beam, holes 7 and 8 onto the T beam.",
         "Trykk den andre grå 9L-bjelken på de fire pinnene til høyre. Hull 1 og 4 går på den hvite bjelken, hull 7 og 8 på T-bjelken.",
         "Наденьте вторую серую балку 9L на четыре штифта справа. Отверстия 1 и 4 садятся на белую балку, 7 и 8 на Т-образную.",
         "Drücke den anderen grauen 9L-Balken auf die vier Stifte rechts. Loch 1 und 4 kommen auf den weißen Balken, Loch 7 und 8 auf den T-Balken.",
         move=[([51], (63.8, 0, 0))]),
    step(PARTS, 52, 58, (0.26, -0.55, 0.97),  # 17
         "Lay two grey 5L beams on the table. Push the round ends of five blue axle pins into them from above. One beam gets three pins in holes 1, 3 and 5, the other gets two in its end holes.",
         "Legg to grå 5L-bjelker på bordet. Trykk de runde endene av fem blå akselpinner ned i dem. Den ene bjelken får tre pinner i hull 1, 3 og 5, den andre får to i endehullene.",
         "Положите на стол две серые балки 5L. Вставьте в них сверху круглыми концами пять синих осевых штифтов. В одну балку входят три штифта в отверстия 1, 3 и 5, в другую два в крайние отверстия.",
         "Lege zwei graue 5L-Balken auf den Tisch. Stecke von oben fünf blaue Achsstifte mit den runden Enden hinein. Ein Balken bekommt drei Stifte in Loch 1, 3 und 5, der andere zwei in die Endlöcher.",
         show=range(52, 59),
         move=[([54], (0, -50, 0)), ([55], (0, -50, 0)), ([56], (0, -50, 0)), ([57], (0, -50, 0)), ([58], (0, -50, 0))]),
    step(PARTS, 59, 61, (0.26, -0.55, 0.97),  # 18
         "Press three black blocks onto the cross ends. Their round holes point to the wheels.",
         "Trykk tre svarte klosser ned på kryssendene. De runde hullene peker mot hjulene.",
         "Наденьте на крестовые концы три чёрных блока. Их круглые отверстия смотрят к колёсам.",
         "Drücke drei schwarze Blöcke auf die Kreuzenden. Ihre runden Löcher zeigen zu den Rädern.",
         show=range(52, 59),
         move=[([59], (0, -51.3, 0)), ([60], (0, -51.3, 0)), ([61], (0, -51.3, 0))]),
    step(PARTS, 62, 63, (0.45, 0.75, 0.9),  # 19
         "Put a grey bush flush on one end of a 7L axle. Push the other end up from below, through the empty middle hole of the beam and through the block.",
         "Sett en grå bøssing helt ytterst på en 7L-aksel. Skyv den andre enden opp nedenfra, gjennom det tomme midthullet i bjelken og gjennom klossen.",
         "Наденьте серую втулку на самый конец оси 7L. Другой конец проведите снизу вверх через пустое среднее отверстие балки и через блок.",
         "Stecke eine graue Buchse bündig auf ein Ende einer 7L-Achse. Schiebe das andere Ende von unten durch das leere mittlere Loch des Balkens und durch den Block.",
         show=range(52, 62),
         move=[([62, 63], (0, 159.4, 0))]),
    step(PARTS, 64, 66, (0.55, -1.15, 0.75),  # 20
         "Slide three grey bushes down onto the axle, one after the other. One hole length of the axle stays free at the top.",
         "Skyv tre grå bøssinger ned på akselen, én etter én. Én hullengde av akselen står fri øverst.",
         "Наденьте на ось сверху три серые втулки одну за другой. Вверху остаётся свободным один модуль оси.",
         "Schiebe drei graue Buchsen nacheinander von oben auf die Achse. Oben bleibt eine Lochlänge der Achse frei.",
         show=range(52, 64),
         move=[([64], (0, -99.5, 0)), ([65], (0, -119.5, 0)), ([66], (0, -139.5, 0))]),
    step(PARTS, 67, 69, (0.87, -0.55, 0.5),  # 21
         "Slide a 12L axle through all three blocks, behind the upright axle. Put a grey bush on each side, close to the block. The axle must turn easily.",
         "Skyv en 12L-aksel gjennom alle tre klossene, bak den loddrette akselen. Sett en grå bøssing på hver side, nær klossen. Akselen skal gå lett rundt.",
         "Проведите ось 12L через все три блока, позади вертикальной оси. Наденьте с каждой стороны серую втулку рядом с блоком. Ось должна легко вращаться.",
         "Schiebe eine 12L-Achse durch alle drei Blöcke, hinter der senkrechten Achse. Setze auf jeder Seite eine graue Buchse nahe an den Block. Die Achse muss sich leicht drehen.",
         show=range(52, 67),
         move=[([67], (215.5, 0, 0)), ([68], (-48, 0, 0)), ([69], (313, 0, 0))],
         drop=[1]),
    step(PARTS, 70, 75, (0.3, -0.7, 0.95),  # 22
         "Slide on both front wheels, deep side out. Lock each one with a yellow half bush. Leave a little play.",
         "Skyv på begge forhjulene med den dype siden ut. Lås hvert hjul med en gul halvbøssing. La det være litt slakk.",
         "Наденьте оба передних колеса глубокой стороной наружу. Закрепите каждое жёлтой полувтулкой. Оставьте небольшой зазор.",
         "Schiebe beide Vorderräder mit der tiefen Seite nach außen auf. Sichere jedes mit einer gelben halben Buchse. Lass etwas Spiel.",
         show=range(52, 70),
         move=[([70, 71], (-104, 0, 0)), ([72, 73], (100, 0, 0)), ([74], (-203.3, 0, 0)), ([75], (203.3, 0, 0))],
         drop=[1, 4],
         arrows=[[[-306.3, 0, 420], [-232, 0, 420]], [[306.3, 0, 420], [238, 0, 420]]]),
    step(PARTS, 76, 75, (0.5, -0.35, 0.87),  # 23
         "Lift the car and push the upright axle from below into the red motor output, up to the bush. The wheels sit behind the upright axle. Pull down gently: the axle must hold.",
         "Løft bilen og skyv den loddrette akselen nedenfra inn i den røde motorutgangen, helt til bøssingen. Hjulene sitter bak den loddrette akselen. Dra forsiktig ned: akselen skal sitte fast.",
         "Поднимите машину и вставьте вертикальную ось снизу в красный выход мотора до втулки. Колёса находятся позади вертикальной оси. Осторожно потяните вниз: ось должна держаться.",
         "Hebe das Auto an und schiebe die senkrechte Achse von unten bis zur Buchse in den roten Motorabtrieb. Die Räder sitzen hinter der senkrechten Achse. Ziehe vorsichtig nach unten: Die Achse muss halten.",
         move=[(range(52, 76), (0, 65.5, 0))]),
    step(PARTS, 76, 76, (1, -0.3, 0.75),  # 24
         "Lower the EV3 onto the four black pins, ports A–D to the front. For a new battery, unplug both cables and pull it straight up again.",
         "Senk EV3-klossen ned på de fire svarte pinnene med port A–D fremover. Når du skal bytte batteri, trekker du ut begge kablene og drar den rett opp igjen.",
         "Опустите блок EV3 на четыре чёрных штифта портами A–D вперёд. Чтобы сменить батарею, отсоедините оба кабеля и снимите блок прямо вверх.",
         "Senke den EV3-Stein mit den Anschlüssen A–D nach vorn auf die vier schwarzen Stifte. Zum Batteriewechsel ziehst du beide Kabel heraus und den Stein gerade nach oben ab.",
         move=[([76], (0, -111, 0))]),
    step(PARTS, 77, 76, (-0.8, -0.5, 0.75),  # 25
         "Plug a 25 cm cable into the steering motor. Plug its other end into port A.",
         "Koble en kabel på 25 cm til styremotoren. Koble den andre enden til port A.",
         "Подключите кабель 25 см к рулевому мотору. Другой конец подключите к порту A.",
         "Stecke ein 25-cm-Kabel in den Lenkmotor. Stecke das andere Ende in Anschluss A.",
         move=[([41, 76], (0, 0, 0))],
         arrows=[[[0, -252, 425], [-5, -290, 425], [-50, -300, 390], [-58, -290, 360], [-57, -233, 320]]]),
    step(PARTS, 77, 76, (-0.8, -0.5, 0.75),  # 26
         "Plug the second 25 cm cable into the drive motor. Lead it up between the EV3 and the steering motor and into port B.",
         "Koble den andre kabelen på 25 cm til drivmotoren. Før den opp mellom EV3-klossen og styremotoren og inn i port B.",
         "Подключите второй кабель 25 см к приводному мотору. Проведите его вверх между блоком EV3 и рулевым мотором и подключите к порту B.",
         "Stecke das zweite 25-cm-Kabel in den Antriebsmotor. Führe es zwischen EV3-Stein und Lenkmotor nach oben und in Anschluss B.",
         move=[([1, 76], (0, 0, 0))],
         arrows=[[[0, -42, 241], [-4, -50, 300], [-30, -130, 360], [-47, -210, 385], [-54, -285, 377], [-44, -285, 345], [-29, -235, 320]]]),
    step(PARTS, 77, 76, (-0.71, -0.55, 0.71),  # 27
         "Turn the front wheels 12° to each side by hand: nothing may touch them. Press the EV3 gently sideways: if the frames rock, push in the blue pins of step 3.",
         "Drei forhjulene 12° til hver side for hånd: ingenting skal ta borti dem. Trykk EV3-klossen forsiktig sidelengs: hvis rammene vipper, trykker du inn de blå pinnene fra trinn 3.",
         "Поверните передние колёса рукой на 12° в каждую сторону: ничто не должно их касаться. Слегка нажмите на блок EV3 сбоку: если рамки качаются, вставьте до упора синие штифты из шага 3.",
         "Drehe die Vorderräder von Hand 12° zu jeder Seite: Nichts darf sie berühren. Drücke leicht seitlich gegen den EV3-Stein: Wackeln die Rahmen, drücke die blauen Stifte aus Schritt 3 ganz ein.",
         move=[(range(52, 76), (0, 0, 0))],
         arrows=[[[-118, -78, 350], [-138, -78, 390], [-142, -78, 440], [-133, -78, 490]], [[118, -78, 520], [136, -78, 480], [142, -78, 440], [133, -78, 392]]]),
]

cables = "2 × 25 cm"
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
    ("Positive speed on B drives the car backwards. Use negative speed to drive forward.",
     "Positiv fart på B kjører bilen bakover. Bruk negativ fart for å kjøre fremover.",
     "Положительная скорость на B ведёт машину назад. Для движения вперёд задайте отрицательную скорость.",
     "Positive Geschwindigkeit an B fährt das Auto rückwärts. Nimm negative Geschwindigkeit, um vorwärts zu fahren."),
    ("Both rear wheels turn together. In curves they slip a little.",
     "Begge bakhjulene går rundt sammen. I svinger sklir de litt.",
     "Оба задних колеса вращаются вместе. В поворотах они немного проскальзывают.",
     "Beide Hinterräder drehen sich zusammen. In Kurven rutschen sie ein wenig."),
    ("The steering has no stops. Start with straight front wheels and steer at most 12° to each side.",
     "Styringen har ingen stoppere. Start med rette forhjul og styr høyst 12° til hver side.",
     "У руля нет упоров. Начинайте с прямых передних колёс и поворачивайте не больше чем на 12° в каждую сторону.",
     "Die Lenkung hat keine Anschläge. Starte mit geraden Vorderrädern und lenke höchstens 12° zu jeder Seite."),
    ("The EV3 sits high. By calculation the car tips over sideways at about 22°. Drive slowly in curves, on a flat floor. Lift the car by the white beams, not by the wheels.",
     "EV3-klossen sitter høyt. Beregnet velter bilen sidelengs ved omtrent 22°. Kjør sakte i svinger, på flatt gulv. Løft bilen i de hvite bjelkene, ikke i hjulene.",
     "Блок EV3 стоит высоко. По расчёту машина опрокидывается набок примерно при 22°. В поворотах двигайтесь медленно, только по ровному полу. Поднимайте машину за белые балки, а не за колёса.",
     "Der EV3-Stein sitzt hoch. Rechnerisch kippt das Auto bei etwa 22° zur Seite. Fahre in Kurven langsam und auf ebenem Boden. Hebe das Auto an den weißen Balken an, nicht an den Rädern."),
]

if __name__ == "__main__":
    build(__file__, "Through Shaft", steps, cables, notes, cover=[1, -0.67, 0.85], front=[0.12, -0.2, 1], back=[-0.12, -0.2, -1], underside=[0.24, 1, 0.16])
