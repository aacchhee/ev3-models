"""Short Reach, our own small cup lift with parallel arms. Static model, not built yet. +Y down, the arms point to -Z."""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import basis
from ownguide import Steps, apart, build

steps = Steps()
add = steps.add
# Front is -Z, the EV3 is at x=0 and the motor beside it at x=160.
FRONT, EV3_SIDE, OUTSIDE = (.7, -.45, -1), (-1, -.4, -.6), (1, -.4, -.6)
UNDER, OVER = (.75, 1, -.6), (0, 1, 0)
STAY = 0, 0, 0
MID = 160
# Full beams have local holes along Y and length along Z.
along_z = "yxZ"
# Parallel links. The hub sits two holes in front of the lower fixed bearing.
plates = (140, 180)
# Way of the cable from the motor to port A, and the swing of the front end of the arms.
PORT_A = [(160, 57, 149), (157, 30, 172), (130, -15, 185), (60, -42, 185), (-20, -42, 178), (-56, -28, 166), (-57, 10, 157)]
SWING = [(215, -285*sin(radians(a)), -100 - 285*cos(radians(a))) for a in range(-8, 42, 7)]


def p(pid, colour, x, y, z, axis="xyz"):
    return pid, colour, x, y, z, basis(axis)


add(FRONT,
    "Lay the large motor down with the red hub high and at the front. The thick end lies on the table at the rear. The arms will point to the front."
    "|Legg den store motoren med det røde navet høyt og foran. Den tykke enden ligger på bordet bak. Armene skal peke fremover."
    "|Положите большой мотор так, чтобы красная ступица была сверху и спереди. Толстый конец лежит на столе сзади. Рычаги будут смотреть вперёд."
    "|Lege den großen Motor so hin, dass die rote Nabe oben und vorn ist. Das dicke Ende liegt hinten auf dem Tisch. Die Arme zeigen später nach vorn.",
    (STAY, [p(95658, 15, 160, 0, -100, "xYZ")]))
add(EV3_SIDE,
    "The EV3 will sit on the side you see here. Behind the hub are three upper holes. Push a black pin into the front and the rear one. Press a grey 5L beam onto both pins with holes 2 and 4."
    "|EV3-klossen skal sitte på siden du ser her. Bak navet er det tre øvre hull. Skyv en svart pinne inn i det fremre og det bakre. Trykk en grå 5L-bjelke på begge pinnene med hull 2 og 4."
    "|Блок EV3 будет стоять с той стороны, которую вы видите. За ступицей сверху три отверстия. Вставьте чёрные штифты в переднее и заднее. Наденьте на оба штифта серую балку 5L отверстиями 2 и 4."
    "|Der EV3 kommt auf die Seite, die du hier siehst. Hinter der Nabe sind drei obere Löcher. Stecke in das vordere und das hintere je einen schwarzen Stift. Drücke einen grauen 5L-Balken mit Loch 2 und 4 auf beide Stifte.",
    ((-60, 0, 0), [p(2780, 0, 130, 0, z) for z in (40, 80)]), ((-110, 0, 0), [p(32316, 71, 120, 0, 60, along_z)]), zoom=170)
add(EV3_SIDE,
    "Push black pins into holes 1, 3 and 5 of the 5L beam. Press a second grey 5L beam onto them. Push two more black pins into holes 2 and 4 of this beam. They will hold the EV3."
    "|Skyv svarte pinner inn i hull 1, 3 og 5 i 5L-bjelken. Trykk en grå 5L-bjelke til på dem. Skyv to svarte pinner til inn i hull 2 og 4 i denne bjelken. De skal holde EV3-klossen."
    "|Вставьте чёрные штифты в отверстия 1, 3 и 5 балки 5L. Наденьте на них вторую серую балку 5L. В отверстия 2 и 4 этой балки вставьте ещё два чёрных штифта. Они будут держать блок EV3."
    "|Stecke schwarze Stifte in Loch 1, 3 und 5 des 5L-Balkens. Drücke einen zweiten grauen 5L-Balken darauf. Stecke zwei weitere schwarze Stifte in Loch 2 und 4 dieses Balkens. Sie halten später den EV3.",
    ((-50, 0, 0), [p(2780, 0, 110, 0, z) for z in (20, 60, 100)]), ((-100, 0, 0), [p(32316, 71, 100, 0, 60, along_z)]),
    ((-150, 0, 0), [p(2780, 0, 90, 0, z) for z in (40, 80)]), zoom=170)
add(EV3_SIDE,
    "Turn the red hub until two of its round holes are level with the cross in the middle. Push black pins into these two holes on both sides."
    "|Drei det røde navet til to av de runde hullene er i høyde med krysset i midten. Skyv svarte pinner inn i disse to hullene på begge sider."
    "|Поверните красную ступицу так, чтобы два круглых отверстия были на одной высоте с крестом в середине. С обеих сторон вставьте в них чёрные штифты."
    "|Drehe die rote Nabe, bis zwei ihrer runden Löcher auf der Höhe des Kreuzes in der Mitte sind. Stecke auf beiden Seiten schwarze Stifte in diese zwei Löcher.",
    *apart((55, 0, 0), [p(2780, 0, x, 0, z) for x in (130, 190) for z in (-120, -80)], MID), zoom=130)
add(EV3_SIDE,
    "Press a grey 13L beam onto the two pins on the EV3 side. Use holes 1 and 3, counted from the rear. The beam points forward and is the first upper arm. The other side stays free for now."
    "|Trykk en grå 13L-bjelke på de to pinnene på EV3-siden. Bruk hull 1 og 3, talt bakfra. Bjelken peker fremover og er den første øvre armen. Den andre siden skal være fri så lenge."
    "|Наденьте серую балку 13L на два штифта со стороны EV3. Используйте отверстия 1 и 3, считая сзади. Балка смотрит вперёд, это первый верхний рычаг. Другая сторона пока остаётся свободной."
    "|Drücke auf der EV3-Seite einen grauen 13L-Balken auf die zwei Stifte. Nimm Loch 1 und 3, von hinten gezählt. Der Balken zeigt nach vorn und ist der erste obere Arm. Die andere Seite bleibt vorerst frei.",
    ((-70, 0, 0), [p(41239, 71, 120, 0, -200, along_z)]))
add((.74, .6, -1),
    "Look at the motor from below. Under the hub is a narrow rib with three holes. Push a grey 7L axle halfway through the front hole. Slide a grey bush onto each side, tight against the rib."
    "|Se på motoren nedenfra. Under navet er det en smal ribbe med tre hull. Skyv en grå 7L-aksel halvveis gjennom det fremre hullet. Skyv en grå bøssing på fra hver side, helt inn mot ribben."
    "|Посмотрите на мотор снизу. Под ступицей есть узкое ребро с тремя отверстиями. Вставьте серую ось 7L до середины в переднее отверстие. Наденьте с каждой стороны серую втулку вплотную к ребру."
    "|Schau von unten auf den Motor. Unter der Nabe ist ein schmaler Steg mit drei Löchern. Schiebe eine graue 7L-Achse zur Hälfte durch das vordere Loch. Schiebe auf jede Seite eine graue Buchse, dicht an den Steg.",
    ((130, 0, 0), [p(44294, 71, 160, 60, -60)]), ((208, 0, 0), [p(3713, 71, 180, 60, -60, "zyX")]), ((-60, 0, 0), [p(3713, 71, 140, 60, -60, "zyX")]), zoom=130)
add(EV3_SIDE,
    "Slide a grey 13L beam onto the EV3 side of the axle with hole 2 from the rear. This is the first lower arm. Push a grey bush onto the end of the axle. The arm must turn easily."
    "|Skyv en grå 13L-bjelke på EV3-siden av akselen med hull 2 bakfra. Dette er den første nedre armen. Skyv en grå bøssing på enden av akselen. Armen skal gå lett rundt."
    "|Со стороны EV3 наденьте на ось серую балку 13L отверстием 2, считая сзади. Это первый нижний рычаг. На конец оси наденьте серую втулку. Рычаг должен легко поворачиваться."
    "|Schiebe auf der EV3-Seite einen grauen 13L-Balken mit Loch 2 von hinten auf die Achse. Das ist der erste untere Arm. Schiebe auf das Ende der Achse eine graue Buchse. Der Arm muss sich leicht drehen.",
    ((-80, 0, 0), [p(41239, 71, 120, 60, -160, along_z)]), ((-130, 0, 0), [p(3713, 71, 100, 60, -60, "zyX")]))
brick = add(UNDER,
    "Put the battery into the EV3. Turn the EV3 over, so that the screen is at the bottom. Push a black pin into the outermost hole at both corners near ports 1–4."
    "|Sett batteriet i EV3-klossen. Snu klossen så skjermen er nederst. Skyv en svart pinne inn i det ytterste hullet i begge hjørnene ved port 1–4."
    "|Вставьте батарею в блок EV3. Переверните блок экраном вниз. Вставьте чёрный штифт в крайнее отверстие у обоих углов возле портов 1–4."
    "|Setze die Batterien oder den Akku in den EV3. Drehe den EV3 um, sodass das Display unten ist. Stecke in das äußerste Loch an beiden Ecken bei den Anschlüssen 1–4 einen schwarzen Stift.",
    (STAY, [p("95646c01", 15, 0, 0, 0)]), ((0, 70, 0), [p(2780, 0, x, 90, -120, "yXz") for x in (-60, 60)]), up=OVER, show=[])
brick += add(UNDER,
    "Press a white 15L beam across the two pins with holes 1 and 7. Its long end sticks out on the side with the speaker, the small slots in the EV3."
    "|Trykk en hvit 15L-bjelke på tvers over de to pinnene med hull 1 og 7. Den lange enden stikker ut på siden med høyttaleren, de små spaltene i EV3-klossen."
    "|Наденьте поперёк на два штифта белую балку 15L отверстиями 1 и 7. Её длинный конец выступает со стороны динамика, где в блоке EV3 маленькие прорези."
    "|Drücke einen weißen 15L-Balken mit Loch 1 und 7 quer auf die zwei Stifte. Sein langes Ende steht auf der Seite mit dem Lautsprecher heraus, das sind die kleinen Schlitze im EV3.",
    ((0, 90, 0), [p(32278, 15, 80, 100, -120, "Zyx")]), up=OVER, show=brick)
brick += add(UNDER,
    "Push a black pin into the outermost hole at both corners near ports A–D. Press a grey 7L beam across them with its end holes. The two beams are the feet of the EV3."
    "|Skyv en svart pinne inn i det ytterste hullet i begge hjørnene ved port A–D. Trykk en grå 7L-bjelke på tvers over dem med endehullene. De to bjelkene er føttene til EV3-klossen."
    "|Вставьте чёрный штифт в крайнее отверстие у обоих углов возле портов A–D. Наденьте на них поперёк серую балку 7L крайними отверстиями. Эти две балки — опоры блока EV3."
    "|Stecke in das äußerste Loch an beiden Ecken bei den Anschlüssen A–D einen schwarzen Stift. Drücke einen grauen 7L-Balken mit den Endlöchern quer darauf. Die zwei Balken sind die Füße des EV3.",
    ((0, 60, 0), [p(2780, 0, x, 90, 120, "yXz") for x in (-60, 60)]), ((0, 120, 0), [p(32524, 71, 0, 100, 120, "Zyx")]), up=OVER, show=brick)
add((-.25, -.75, .8),
    "Turn the EV3 back, screen up, and stand it beside the motor. Ports 1–4 are at the front. Press it onto the two free pins with the two outer holes of the row of three near ports A–D."
    "|Snu EV3-klossen tilbake med skjermen opp, og sett den ved siden av motoren. Port 1–4 er foran. Trykk den på de to ledige pinnene med de to ytterste hullene i raden på tre nær port A–D."
    "|Переверните блок EV3 обратно экраном вверх и поставьте рядом с мотором. Порты 1–4 спереди. Наденьте его на два свободных штифта двумя крайними отверстиями ряда из трёх возле портов A–D."
    "|Drehe den EV3 zurück, das Display oben, und stelle ihn neben den Motor. Die Anschlüsse 1–4 sind vorn. Drücke ihn auf die zwei freien Stifte, mit den zwei äußeren Löchern der Dreierreihe bei den Anschlüssen A–D.",
    carry=[((-140, 0, 0), brick)])
cup = add((-.8, -.5, -1),
    "Build the cup on the table. Count the holes of two grey 7L beams from the front. Push a long blue pin, long end first, into holes 1, 5 and 6 of each beam. Every pin now sticks out 1L on both sides."
    "|Bygg koppen på bordet. Tell hullene i to grå 7L-bjelker forfra. Skyv en lang blå pinne, den lange enden først, inn i hull 1, 5 og 6 i hver bjelke. Nå stikker hver pinne ut 1L på begge sider."
    "|Соберите чашку на столе. Считайте отверстия двух серых балок 7L спереди. В отверстия 1, 5 и 6 каждой балки вставьте длинные синие штифты длинным концом вперёд. Теперь каждый штифт выступает на 1L с обеих сторон."
    "|Baue den Becher auf dem Tisch. Zähle die Löcher von zwei grauen 7L-Balken von vorn. Stecke in Loch 1, 5 und 6 jedes Balkens einen langen blauen Stift mit dem langen Ende voran. Jetzt steht jeder Stift auf beiden Seiten 1L heraus.",
    (STAY, [p(32524, 71, 160, y, -360, along_z) for y in (-20, 60)]), ((-70, 0, 0), [p(6558, 1, 160, y, z) for y in (-20, 60) for z in (-420, -340, -320)]), show=[])
cup += add((-.8, -.5, -1),
    "Hold one beam above the other. Press an upright grey 5 × 7 frame onto each side. The lower beam goes to the lowest holes, the upper beam to the second round holes from the top. The pins in hole 6 stay free."
    "|Hold den ene bjelken over den andre. Trykk en stående grå 5 × 7-ramme på hver side. Den nedre bjelken går til de nederste hullene, den øvre til de runde hullene nummer to ovenfra. Pinnene i hull 6 skal være ledige."
    "|Держите одну балку над другой. С каждой стороны наденьте вертикально серую рамку 5 × 7. Нижняя балка идёт к самым нижним отверстиям, верхняя — ко вторым сверху круглым отверстиям. Штифты в отверстии 6 остаются свободными."
    "|Halte einen Balken über den anderen. Drücke auf jede Seite einen stehenden grauen 5 × 7-Rahmen. Der untere Balken kommt an die untersten Löcher, der obere an die zweiten runden Löcher von oben. Die Stifte in Loch 6 bleiben frei.",
    *apart((90, 0, 0), [p(64179, 71, x, 0, -380, "zxy") for x in plates], MID), show=cup)
cup += add((.4, -.45, 1),
    "Press a grey L beam onto the two free pins on each side. Use the top hole of its long arm and its corner hole. The short arm is at the bottom and points to the rear."
    "|Trykk en grå L-bjelke på de to ledige pinnene på hver side. Bruk det øverste hullet i den lange armen og hjørnehullet. Den korte armen er nederst og peker bakover."
    "|С каждой стороны наденьте на два свободных штифта серую угловую балку. Используйте верхнее отверстие длинного плеча и угловое отверстие. Короткое плечо внизу и смотрит назад."
    "|Drücke auf jeder Seite einen grauen Winkelbalken auf die zwei freien Stifte. Nimm das oberste Loch des langen Arms und das Eckloch. Der kurze Arm ist unten und zeigt nach hinten.",
    *apart((70, 0, 0), [p(32526, 71, x, -20, -320, "zxy") for x in plates], MID), show=cup)
cup += add((.4, -.45, 1),
    "Push smooth light grey pins from outside into both L beams. They go into the second hole from the top and into the last hole of the short arm. The arms will turn on these pins."
    "|Skyv glatte lysegrå pinner utenfra inn i begge L-bjelkene. De går i det andre hullet ovenfra og i det siste hullet i den korte armen. Armene skal dreie på disse pinnene."
    "|Снаружи вставьте гладкие светло-серые штифты в обе угловые балки. Они идут во второе отверстие сверху и в последнее отверстие короткого плеча. На этих штифтах будут поворачиваться рычаги."
    "|Stecke von außen glatte hellgraue Stifte in beide Winkelbalken. Sie kommen in das zweite Loch von oben und in das letzte Loch des kurzen Arms. Auf diesen Stiften drehen sich später die Arme.",
    *apart((70, 0, 0), [p(3673, 71, x, y, z) for x in (130, 190) for y, z in ((0, -320), (60, -280))], MID), show=cup)
add((.75, -.95, -.9),
    "Hold the cup in front of the motor, the smooth pins to the rear. Press its two smooth pins on the EV3 side into the front holes of the upper and the lower arm."
    "|Hold koppen foran motoren med de glatte pinnene bak. Trykk de to glatte pinnene på EV3-siden inn i de fremste hullene i den øvre og den nedre armen."
    "|Держите чашку перед мотором гладкими штифтами назад. Вставьте два гладких штифта со стороны EV3 в передние отверстия верхнего и нижнего рычагов."
    "|Halte den Becher vor den Motor, die glatten Stifte hinten. Drücke seine zwei glatten Stifte auf der EV3-Seite in die vordersten Löcher des oberen und des unteren Arms.",
    carry=[((105, 0, 0), cup)])
add((.75, -.95, -.9),
    "Press a grey 13L beam onto the outside of the red hub. Holes 1 and 3 from the rear go onto the black pins. Its front hole goes onto the upper smooth pin."
    "|Trykk en grå 13L-bjelke på yttersiden av det røde navet. Hull 1 og 3 bakfra går på de svarte pinnene. Det fremste hullet går på den øvre glatte pinnen."
    "|Наденьте серую балку 13L на наружную сторону красной ступицы. Отверстия 1 и 3, считая сзади, идут на чёрные штифты. Переднее отверстие идёт на верхний гладкий штифт."
    "|Drücke einen grauen 13L-Balken auf die Außenseite der roten Nabe. Loch 1 und 3 von hinten kommen auf die schwarzen Stifte. Das vorderste Loch kommt auf den oberen glatten Stift.",
    ((90, 0, 0), [p(41239, 71, 200, 0, -200, along_z)]))
add(OUTSIDE,
    "Slide the last grey 13L beam onto the axle with hole 2 from the rear. Its front hole goes onto the lower smooth pin. Push a grey bush onto the end of the axle."
    "|Skyv den siste grå 13L-bjelken på akselen med hull 2 bakfra. Det fremste hullet går på den nedre glatte pinnen. Skyv en grå bøssing på enden av akselen."
    "|Наденьте последнюю серую балку 13L на ось отверстием 2, считая сзади. Переднее отверстие идёт на нижний гладкий штифт. На конец оси наденьте серую втулку."
    "|Schiebe den letzten grauen 13L-Balken mit Loch 2 von hinten auf die Achse. Das vorderste Loch kommt auf den unteren glatten Stift. Schiebe auf das Ende der Achse eine graue Buchse.",
    ((100, 0, 0), [p(41239, 71, 200, 60, -160, along_z)]), ((150, 0, 0), [p(3713, 71, 220, 60, -60, "zyX")]))
add((-.35, -.45, 1),
    "Look from the rear. Connect the motor to port A with the 25 cm cable."
    "|Se bakfra. Koble motoren til port A med kabelen på 25 cm."
    "|Смотрите сзади. Соедините мотор с портом A кабелем 25 см."
    "|Schau von hinten. Verbinde den Motor mit dem 25-cm-Kabel mit Anschluss A.",
    carry=[(STAY, [0, *brick])], arrows=[PORT_A], zoom=20)
add(OUTSIDE,
    "Lift and lower the arms by hand. The cup must stay upright and nothing may rub."
    "|Løft og senk armene for hånd. Koppen skal holde seg loddrett, og ingenting skal skrape."
    "|Поднимите и опустите рычаги рукой. Чашка должна оставаться вертикальной, ничто не должно тереться."
    "|Hebe und senke die Arme von Hand. Der Becher muss senkrecht bleiben und nichts darf schleifen.",
    carry=[(STAY, cup)], arrows=[SWING], zoom=170)
add((1, -.45, -.8),
    "Push a small light thing, such as an eraser, from the side through the window of the cup. It lies on the lower beam. It may be 2 cm high and 2 cm wide and weigh 50 g at most."
    "|Skyv en liten, lett ting, for eksempel et viskelær, fra siden gjennom vinduet i koppen. Den ligger på den nederste bjelken. Den kan være 2 cm høy og 2 cm bred og veie høyst 50 g."
    "|Вставьте маленький лёгкий предмет, например ластик, сбоку через окно чашки. Он лежит на нижней балке. Он может быть высотой 2 см, шириной 2 см и весить не больше 50 г."
    "|Schiebe etwas Kleines und Leichtes, zum Beispiel einen Radiergummi, von der Seite durch das Fenster des Bechers. Es liegt auf dem unteren Balken. Es darf 2 cm hoch und 2 cm breit sein und höchstens 50 g wiegen.",
    carry=[(STAY, cup)], arrows=[[(290, 25, -380), (196, 25, -380)]], zoom=110)

build(__file__, "Short Reach", steps, "25 cm × 1",
      [("A large motor lifts a cup made of beams. Four arms move side by side, so the cup stays upright.",
        "En stor motor løfter en kopp av bjelker. Fire armer beveger seg side om side, så koppen holder seg loddrett.",
        "Большой мотор поднимает чашку из балок. Четыре рычага движутся параллельно, поэтому чашка остаётся вертикальной.",
        "Ein großer Motor hebt einen Becher aus Balken. Vier Arme bewegen sich parallel, deshalb bleibt der Becher aufrecht."),
       ("You need only set 45544. Cable: 1 × 25 cm, large motor to port A.",
        "Du trenger bare settet 45544. Kabel: 1 × 25 cm, stor motor til port A.",
        "Нужен только набор 45544. Кабель: 1 × 25 см, большой мотор в порт A.",
        "Du brauchst nur das Set 45544. Kabel: 1 × 25 cm, großer Motor an Anschluss A."),
       ("The load goes into the cup from the side, through the window between the beams. It may be up to 2 cm high and 2 cm wide and weigh at most 50 g. A small eraser is a good load. Never lift glass or hot drinks.",
        "Lasten går inn i koppen fra siden, gjennom vinduet mellom bjelkene. Den kan være opptil 2 cm høy og 2 cm bred og veie høyst 50 g. Et lite viskelær er en god last. Løft aldri glass eller varm drikke.",
        "Груз вставляют в чашку сбоку, через окно между балками. Он может быть до 2 см в высоту и 2 см в ширину и весить не больше 50 г. Хорошо подходит маленький ластик. Никогда не поднимайте стекло и горячие напитки.",
        "Die Last kommt von der Seite in den Becher, durch das Fenster zwischen den Balken. Sie darf bis 2 cm hoch und 2 cm breit sein und höchstens 50 g wiegen. Ein kleiner Radiergummi ist eine gute Last. Hebe nie Glas oder heiße Getränke."),
       ("Start with the cup on the table. A positive speed on motor A lifts the cup, a negative speed lowers it. The cup can rise by about 50° until the upper and lower arms touch. Limit the program to 45°.",
        "Start med koppen på bordet. Positiv fart på motor A løfter koppen, negativ fart senker den. Koppen kan løftes cirka 50° før de øvre og nedre armene berører hverandre. Begrens programmet til 45°.",
        "Начинайте, когда чашка стоит на столе. Положительная скорость мотора A поднимает чашку, отрицательная опускает. Её можно поднять примерно на 50°, потом верхние и нижние рычаги коснутся друг друга. Ограничьте подъём в программе до 45°.",
        "Starte mit dem Becher auf dem Tisch. Eine positive Geschwindigkeit an Motor A hebt den Becher, eine negative senkt ihn. Er kann um etwa 50° steigen, dann berühren sich die oberen und unteren Arme. Begrenze das Programm auf 45°."),
       ("The rechargeable battery and the cover for six AA cells both fit. To change a battery, unplug the cable and pull the EV3 off the two black pins beside the motor. Turn it over and pull off the grey foot. Now the cover opens.",
        "Både det oppladbare batteriet og lokket for seks AA-batterier passer. Når du skal bytte batteri, tar du ut kabelen og drar EV3-klossen av de to svarte pinnene ved siden av motoren. Snu den opp ned og ta av den grå foten. Nå går lokket opp.",
        "Подходят и аккумулятор, и крышка для шести батареек AA. Чтобы сменить батарею, отключите кабель и снимите блок EV3 с двух чёрных штифтов рядом с мотором. Переверните его и снимите серую опору. Теперь крышка открывается.",
        "Der Akku und der Deckel für sechs AA-Batterien passen beide. Zum Batteriewechsel ziehe das Kabel ab und den EV3 von den zwei schwarzen Stiften neben dem Motor. Drehe ihn um und ziehe den grauen Fuß ab. Jetzt geht der Deckel auf.")],
      sets="45544", cover=(.75, -.48, -1), front=(.12, -.18, -1), back=(-.18, -.28, 1), underside=(.02, 1, -.3))
