"""Trunk Lifter, our own design. +Y down, -Z to the head (the end with ports 1 to 4), 20 LDU per stud."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ownguide import build, cable
from walkers import CABLES, KIT, SIDES, XZ, both, fill, p, step


def out(d):
    """Long pin across the robot, short end towards the middle."""
    return "xyz" if d > 0 else "XyZ"


def cheek(d, text, **drawing):
    """A 9L beam with two cross blocks. The long pins go through the blocks into the beam."""
    return step([p(40490, 71, d*60, -60, -200, XZ)] + [p(6536, 71, d*40, -60, z, "yZX") for z in (-140, -100)] +
                [p(6558, 1, d*40, -60, z, out(d)) for z in (-160, -120)], text, unit="cheek" + "LR"[d < 0],
                pull=[(1, (0, 0, 0)), ((2, 3), (-d*60, 0, 0)), ((4, 5), (-d*150, 0, 0))],
                arrows=[[(-d*8, -60, z), (d*47, -60, z)] for z in (-160, -120)], **drawing)


cross = (-140, -100, -60, 60, 140)
corners = [(80*d, z, 20 if z < 0 else -20) for d in SIDES for z in (-140, -60, 60, 140)]
feet = [(d*100, z) for d in SIDES for z in (-80, 80)]
ev3 = p(95646, 15, 0, -200, 0)
sensor = p(95652, 15, 0, -60, -240)
motor = p(95658, 15, 0, 80, -200, "XyZ")
steps = [
    step([p(32278, 15, d*60, -100, 0) for d in SIDES], fill(
         "You need sets 45544 and 45560 and {cables}. Put the battery into the EV3 now and lay it aside. The body is built upside down. Lay two white 15L beams side by side on the table."
         "|Du trenger settene 45544 og 45560 og {cables}. Sett batteriet i EV3-klossen nå, og legg den til side. Kroppen bygges opp ned. Legg to hvite 15L-bjelker ved siden av hverandre på bordet."
         "|Нужны наборы 45544 и 45560 и {cables}. Вставьте батарею в блок EV3 сейчас и отложите его. Корпус собирают вверх дном. Положите на стол рядом две белые балки 15L."
         "|Du brauchst die Sets 45544 und 45560 und {cables}. Setze die Batterien oder den Akku jetzt in den EV3 ein und lege ihn zur Seite. Der Körper wird kopfüber gebaut. Lege zwei weiße 15L-Balken nebeneinander auf den Tisch.",
         cables=CABLES["2x25"]), flip=True),
    step([p(2780, 0, d*60, -90, z, "yXz") for d in SIDES for z in cross[:3]],
         "One end of the beams is the head end. Count from there and push black pins from above into holes 1, 3 and 5 of both beams."
         "|Den ene enden av bjelkene er hodeenden. Tell derfra og skyv svarte pinner ovenfra inn i hull 1, 3 og 5 i begge bjelkene."
         "|Один конец балок будет со стороны головы. Считайте от него и вставьте сверху чёрные штифты в отверстия 1, 3 и 5 обеих балок."
         "|Ein Ende der Balken ist das Kopfende. Zähle von dort und stecke von oben schwarze Stifte in Loch 1, 3 und 5 beider Balken.",
         flip=True),
    step([p(2780, 0, d*60, -90, z, "yXz") for d in SIDES for z in cross[3:]],
         "Push black pins into holes 11 and 15 as well, counted from the head end."
         "|Skyv svarte pinner inn i hull 11 og 15 også, talt fra hodeenden."
         "|Вставьте чёрные штифты и в отверстия 11 и 15, считая от головы."
         "|Stecke auch in Loch 11 und 15 schwarze Stifte, vom Kopfende gezählt.",
         flip=True),
    step([p(32525, 71, 0, -80, z, "Zyx") for z in cross],
         "Join the two white beams with five grey 11L beams. Press each one onto a pair of pins with hole 3 from both ends. The three beams close together are at the head end."
         "|Fest de to hvite bjelkene sammen med fem grå 11L-bjelker. Trykk hver av dem på et par pinner med hull 3 fra begge ender. De tre bjelkene som ligger tett, er ved hodeenden."
         "|Соедините две белые балки пятью серыми балками 11L. Наденьте каждую на пару штифтов третьими отверстиями от обоих концов. Три балки рядом друг с другом находятся со стороны головы."
         "|Verbinde die zwei weißen Balken mit fünf grauen 11L-Balken. Drücke jeden mit Loch 3 von beiden Enden auf ein Stiftpaar. Die drei Balken dicht beieinander liegen am Kopfende.",
         flip=True),
    step([p(43093, 1, x, -70, z, "yXz") for x, z, _ in corners],
         "Count the grey beams from the head end. Push the round end of a blue axle pin into the second hole from each end of beams 1, 3, 4 and 5. The axle ends point up."
         "|Tell de grå bjelkene fra hodeenden. Skyv den runde enden av en blå akselpinne inn i det nest ytterste hullet i hver ende av bjelke 1, 3, 4 og 5. Akselendene peker opp."
         "|Считайте серые балки от головы. Вставьте круглый конец синего осевого штифта во второе отверстие от каждого конца балок 1, 3, 4 и 5. Осевые концы смотрят вверх."
         "|Zähle die grauen Balken vom Kopfende. Stecke das runde Ende eines blauen Achsstifts in das zweite Loch von jedem Ende der Balken 1, 3, 4 und 5. Die Achsenden zeigen nach oben.",
         flip=True),
    step([p(43093, 1, d*40, -70, z, "yXz") for d in SIDES for z in (-140, -100)],
         "Push four more blue axle pins into holes 4 and 8 of grey beams 1 and 2, round end first. They stay free until the head comes."
         "|Skyv fire blå akselpinner til inn i hull 4 og 8 i de grå bjelkene 1 og 2, med den runde enden først. De er ledige til hodet kommer."
         "|Вставьте ещё четыре синих осевых штифта круглым концом в отверстия 4 и 8 серых балок 1 и 2. Они остаются свободными, пока не придёт черёд головы."
         "|Stecke vier weitere blaue Achsstifte mit dem runden Ende voran in Loch 4 und 8 der grauen Balken 1 und 2. Sie bleiben frei, bis der Kopf kommt.",
         flip=True),
    step([p(6536, 71, x, -60, z, "yzx" if dz > 0 else "yZX") for x, z, dz in corners],
         "Press the cross hole of a grey cross block onto each of the eight outer axle ends. The round hole of every block lies on the side nearest the middle of the body and points to the left and right."
         "|Trykk krysshullet i en grå krysskloss på hver av de åtte ytre akselendene. Det runde hullet i hver kloss ligger på siden nærmest midten av kroppen og peker mot venstre og høyre."
         "|На каждый из восьми наружных осевых концов наденьте серый крестовый блок крестовым отверстием. Круглое отверстие каждого блока находится со стороны середины корпуса и смотрит влево и вправо."
         "|Drücke auf jedes der acht äußeren Achsenden einen grauen Kreuzblock mit dem Kreuzloch. Das runde Loch jedes Blocks liegt auf der Seite zur Körpermitte und zeigt nach links und rechts.",
         flip=True),
    step([p(2780, 0, 90*d, -60, z) for d in SIDES for z in (40, 120)] + [p(6558, 1, 100*d, -60, z, out(d)) for d in SIDES for z in (-40, -120)],
         "Push pins from outside into the round holes of the blocks. The four blocks at the tail get black pins. The four at the head get long blue pins, short end first."
         "|Skyv pinner utenfra inn i de runde hullene i klossene. De fire klossene ved halen får svarte pinner. De fire ved hodet får lange blå pinner, med den korte enden først."
         "|Вставьте снаружи штифты в круглые отверстия блоков. В четыре блока у хвоста вставьте чёрные штифты. В четыре блока у головы вставьте длинные синие штифты коротким концом."
         "|Stecke von außen Stifte in die runden Löcher der Blöcke. Die vier Blöcke am Schwanz bekommen schwarze Stifte. Die vier am Kopf bekommen lange blaue Stifte, das kurze Ende voran.",
         flip=True),
    step([p(64179, 71, d*100, 0, z, "zxy") for d in SIDES for z in (-80, 80)],
         "These frames are the legs. Press the two corner holes of a short side of a grey 5 × 7 frame onto each pair of pins. All four frames stand upright."
         "|Disse rammene er beina. Trykk de to hjørnehullene i en kortside av en grå 5 × 7-ramme på hvert par pinner. Alle fire rammene står loddrett."
         "|Эти рамы станут ногами. На каждую пару штифтов наденьте серую раму 5 × 7 двумя угловыми отверстиями короткой стороны. Все четыре рамы стоят вертикально."
         "|Diese Rahmen sind die Beine. Drücke auf jedes Stiftpaar die zwei Ecklöcher einer kurzen Seite eines grauen 5 × 7-Rahmens. Alle vier Rahmen stehen aufrecht.",
         flip=True),
    step([p(3706, 0, x, 80, z, "yXz") for x, z in feet] + [p(3713, 71, x, 40, z, "xZy") for x, z in feet],
         "Push a 6L axle from above through the middle hole of the top bar of each frame. Push a grey bush onto its lower end inside the frame, up to the bar. The axle ends half a stud below the bush."
         "|Skyv en 6L-aksel ovenfra gjennom det midterste hullet i den øverste stangen i hver ramme. Skyv en grå bøssing på den nedre enden inne i rammen, helt inntil stangen. Akselen slutter en halv knott under bøssingen."
         "|Проденьте сверху ось 6L через среднее отверстие верхней перекладины каждой рамы. На её нижний конец внутри рамы наденьте серую втулку вплотную к перекладине. Ось выступает под втулкой на полмодуля."
         "|Schiebe von oben eine 6L-Achse durch das mittlere Loch des oberen Stegs jedes Rahmens. Stecke innen im Rahmen eine graue Buchse auf ihr unteres Ende, bis an den Steg. Die Achse endet eine halbe Noppe unter der Buchse.",
         flip=True, pull=[(range(1, 5), (0, 150, 0)), (range(5, 9), (0, -45, 0))]),
    step([p(3713, 71, x, y, z, "xZy") for x, z in feet for y in (80, 100)],
         "Push two more grey bushes onto each axle from above. Press them tight against the bar and against each other."
         "|Skyv to grå bøssinger til på hver aksel ovenfra. Trykk dem helt inntil stangen og hverandre."
         "|Наденьте сверху на каждую ось ещё две серые втулки. Прижмите их вплотную к перекладине и друг к другу."
         "|Schiebe von oben noch zwei graue Buchsen auf jede Achse. Drücke sie fest an den Steg und aneinander.",
         flip=True),
    step([p(56908, 71, x, 130, z, "xZy") for x, z in feet],
         "Press a grey wheel rim without tyre onto each axle until it touches the bush. The cross hole goes on first, the side with the round middle hole faces up. These are the feet."
         "|Trykk en grå felg uten dekk på hver aksel til den berører bøssingen. Krysshullet går på først, siden med det runde midthullet vender opp. Dette er føttene."
         "|Наденьте на каждую ось серый обод без шины до касания с втулкой. Первым идёт крестовое отверстие, сторона с круглым средним отверстием смотрит вверх. Это ступни."
         "|Drücke auf jede Achse eine graue Felge ohne Reifen, bis sie die Buchse berührt. Das Kreuzloch kommt zuerst auf, die Seite mit dem runden Mittelloch zeigt nach oben. Das sind die Füße.",
         flip=True),

    step([motor] + [p(6558, 1, 0, 20, z) for z in (-160, -120)],
         "Build the head on the table. Lay a large motor down, red hub to the front, grey rib on top. Push one long blue pin through each round hole of the rib, long end first. 1L sticks out on each side."
         "|Bygg hodet på bordet. Legg en stor motor ned med det røde navet fremover og den grå ribben opp. Skyv én lang blå pinne gjennom hvert av de to runde hullene i ribben, med den lange enden først. 1L stikker ut på hver side."
         "|Соберите голову на столе. Положите большой мотор красной ступицей вперёд, серым ребром вверх. В оба круглых отверстия ребра проденьте по длинному синему штифту длинным концом вперёд. С каждой стороны торчит 1L."
         "|Baue den Kopf auf dem Tisch. Lege einen großen Motor hin, die rote Nabe nach vorn und die graue Rippe nach oben. Schiebe je einen langen blauen Stift durch die zwei runden Löcher der Rippe, das lange Ende voran. Auf jeder Seite schaut 1L heraus.",
         unit="head"),
    step([p(32526, 71, 20, -60, -120, "ZXy"), p(32526, 71, -20, -60, -160, "zxy")],
         "From each side press a grey L beam onto the two pins, with the end and corner hole of its short arm. The left long arm stands above the rear pin, the right one above the front pin. Left and right are seen from behind."
         "|Trykk en grå L-bjelke på de to pinnene fra hver side, med endehullet og hjørnehullet i kortarmen. Den venstre langarmen står over den bakre pinnen, den høyre over den fremre. Venstre og høyre er robotens egne sider, sett bakfra."
         "|С каждой стороны наденьте на два штифта серую угловую балку крайним и угловым отверстиями короткого плеча. Левое длинное плечо стоит над задним штифтом, правое над передним. Левая и правая стороны указаны для самого робота, если смотреть сзади."
         "|Drücke von jeder Seite einen grauen Winkelbalken auf die zwei Stifte, mit dem Endloch und dem Eckloch des kurzen Arms. Der linke lange Arm steht über dem hinteren Stift, der rechte über dem vorderen. Links und rechts sind die eigenen Seiten des Roboters, von hinten gesehen.",
         unit="head"),
    step([p(6558, 1, d*40, 80, z, out(d)) for d in SIDES for z in (-180, -220)],
         "Turn the red hub until its round holes are at the front, at the rear, on top and at the bottom. On both sides push long blue pins into the front and the rear hole, short end first."
         "|Drei det røde navet til de runde hullene er foran, bak, oppe og nede. Skyv lange blå pinner inn i det fremre og det bakre hullet på begge sider, med den korte enden først."
         "|Поверните красную ступицу так, чтобы её круглые отверстия были спереди, сзади, сверху и снизу. С обеих сторон вставьте в переднее и заднее отверстия длинные синие штифты коротким концом."
         "|Drehe die rote Nabe, bis ihre runden Löcher vorn, hinten, oben und unten liegen. Stecke auf beiden Seiten lange blaue Stifte in das vordere und das hintere Loch, das kurze Ende voran.",
         unit="head"),
    cheek(1, "Now the left cheek. Hold two grey cross blocks against the inside of a grey 9L beam. Push long blue pins, long end first, through their round holes into holes 1 and 3, from the rear. The cross holes point up, behind the pins."
          "|Så kommer det venstre kinnet, også på bordet. Hold to grå kryssklosser mot innsiden av en grå 9L-bjelke. Skyv lange blå pinner, med den lange enden først, gjennom de runde hullene inn i hull 1 og 3 i bjelken, talt bakfra. Krysshullene peker opp, bak pinnene."
          "|Теперь левая щека, тоже на столе. Приложите два серых крестовых блока к внутренней стороне серой балки 9L. Проденьте длинные синие штифты длинным концом через их круглые отверстия в отверстия 1 и 3 балки, считая сзади. Крестовые отверстия смотрят вверх, позади штифтов."
          "|Jetzt kommt die linke Wange, auch auf dem Tisch. Halte zwei graue Kreuzblöcke an die Innenseite eines grauen 9L-Balkens. Stecke lange blaue Stifte, das lange Ende voran, durch ihre runden Löcher in Loch 1 und 3 des Balkens, von hinten gezählt. Die Kreuzlöcher zeigen nach oben, hinter den Stiften."),
    cheek(-1, "Build the right cheek in the same way, as a mirror image."
          "|Bygg det høyre kinnet på samme måte, som et speilbilde."
          "|Так же соберите правую щеку, зеркально."
          "|Baue die rechte Wange genauso, als Spiegelbild."),
    step([sensor] + [p(44294, 71, 0, -60, z) for z in (-240, -260)],
         "Now the eyes. Hold the ultrasonic sensor with the eyes to the front. Push a 7L axle through its cross hole and one through the round hole in front of it, equally far out on both sides."
         "|Så kommer øynene. Hold ultralydsensoren med øynene fremover. Skyv en 7L-aksel gjennom krysshullet og en gjennom det runde hullet foran, like langt ut på begge sider."
         "|Теперь глаза. Держите ультразвуковой датчик глазами вперёд. Проденьте одну ось 7L через крестовое отверстие, другую через круглое перед ним, чтобы с обеих сторон торчало поровну."
         "|Jetzt kommen die Augen. Halte den Ultraschallsensor mit den Augen nach vorn. Schiebe eine 7L-Achse durch das Kreuzloch und eine durch das runde Loch davor, auf beiden Seiten gleich weit.",
         unit="eyes", pull=[(1, (0, 0, 0)), ((2, 3), (-170, 0, 0))]),
    step([p(3713, 71, d*x, -60, z, "Zyx") for d in SIDES for z in (-240, -260) for x in (20, 40)],
         "Push two grey bushes onto each of the four axle ends, up to the sensor. 1L of each axle still sticks out."
         "|Skyv to grå bøssinger på hver av de fire akselendene, helt inn til sensoren. 1L av hver aksel stikker fortsatt ut."
         "|На каждый из четырёх концов осей наденьте по две серые втулки вплотную к датчику. От каждой оси ещё торчит 1L."
         "|Stecke auf jedes der vier Achsenden zwei graue Buchsen, bis an den Sensor. Von jeder Achse schaut noch 1L heraus.",
         unit="eyes"),
    step([], "Press the left cheek onto the head. The short end of its rear pin goes into the top hole of the left L beam. The front pin stays free."
         "|Trykk det venstre kinnet på hodet. Den korte enden av den bakre pinnen går inn i det øverste hullet i den venstre L-bjelken. Den fremre pinnen er ledig."
         "|Наденьте левую щеку на голову. Короткий конец её заднего штифта входит в верхнее отверстие левой угловой балки. Передний штифт остаётся свободным."
         "|Drücke die linke Wange an den Kopf. Das kurze Ende ihres hinteren Stifts kommt in das oberste Loch des linken Winkelbalkens. Der vordere Stift bleibt frei.",
         unit="head", join=["cheekL"], pull=[("cheekL", (110, 0, 0))]),
    step([], "Push the two axles of the eyes from the right into holes 7 and 8 of the left 9L beam, counted from the rear. The eyes look to the front."
         "|Skyv de to akslene med øynene fra høyre inn i hull 7 og 8 i den venstre 9L-bjelken, talt bakfra. Øynene ser fremover."
         "|Вставьте обе оси с глазами справа в отверстия 7 и 8 левой балки 9L, считая сзади. Глаза смотрят вперёд."
         "|Schiebe die zwei Achsen der Augen von rechts in Loch 7 und 8 des linken 9L-Balkens, von hinten gezählt. Die Augen schauen nach vorn.",
         unit="head", join=["eyes"], pull=[("eyes", (-130, 0, 0))]),
    step([], "Press the right cheek on. The two axles go into holes 7 and 8. The short end of its front pin goes into the top hole of the right L beam. The rear pin stays free."
         "|Trykk på det høyre kinnet. De to akslene går i hull 7 og 8. Den korte enden av den fremre pinnen går inn i det øverste hullet i den høyre L-bjelken. Den bakre pinnen er ledig."
         "|Наденьте правую щеку. Обе оси входят в отверстия 7 и 8. Короткий конец её переднего штифта входит в верхнее отверстие правой угловой балки. Задний штифт остаётся свободным."
         "|Drücke die rechte Wange an. Die zwei Achsen kommen in Loch 7 und 8. Das kurze Ende ihres vorderen Stifts kommt in das oberste Loch des rechten Winkelbalkens. Der hintere Stift bleibt frei.",
         unit="head", join=["cheekR"], pull=[("cheekR", (-110, 0, 0))]),
    step([], "The body still lies upside down. Turn the head upside down too, and bring it in from the front, between the front feet and just above the four free axle ends. Then press all four blocks down onto the axle ends together."
         "|Kroppen ligger fortsatt opp ned. Snu hodet opp ned også, og før det inn forfra, mellom de fremre føttene og like over de fire ledige akselendene. Trykk så alle fire klossene ned på akselendene samtidig."
         "|Корпус всё ещё лежит вверх дном. Переверните и голову, подведите её спереди между передними ступнями чуть выше четырёх свободных осевых концов. Затем наденьте все четыре блока сразу на осевые концы."
         "|Der Körper liegt noch auf dem Kopf. Drehe auch den Kopf um und führe ihn von vorn zwischen die vorderen Füße, knapp über die vier freien Achsenden. Drücke dann alle vier Blöcke zusammen auf die Achsenden.",
         flip=True, join=["head"], slide=[("head", (0, 40, -330), [])], eye=(.75, .75, -.8),
         arrows=[[(d*40, -22, -470), (d*40, -22, -290), (d*40, -24, -150), (d*40, -56, -140)] for d in SIDES]),

    step([p(32523, 71, 0, 20, -380, "zxy")] + [p(6558, 1, 0, y, -380) for y in (0, 40)] + [p(32526, 71, d*20, 0, -380, "zxy") for d in SIDES],
         "Build the trunk tip. Push long blue pins, long end first, into both ends of an upright grey 3L beam. From each side press on a grey L beam with holes 1 and 3 of its long arm. The short arms below point back."
         "|Bygg tuppen av snabelen på bordet. Skyv lange blå pinner, med den lange enden først, inn i begge endehullene i en loddrett grå 3L-bjelke. Trykk en grå L-bjelke på fra hver side, med hull 1 og 3 i langarmen. Kortarmene er nederst og peker bakover."
         "|Соберите кончик хобота на столе. Вставьте длинные синие штифты длинным концом вперёд в оба крайних отверстия серой балки 3L, стоящей вертикально. С каждой стороны наденьте серую угловую балку отверстиями 1 и 3 длинного плеча. Короткие плечи внизу и смотрят назад."
         "|Baue die Spitze des Rüssels auf dem Tisch. Stecke lange blaue Stifte mit dem langen Ende voran in beide Endlöcher eines aufrechten grauen 3L-Balkens. Drücke von jeder Seite einen grauen Winkelbalken auf, mit Loch 1 und 3 des langen Arms. Die kurzen Arme sind unten und zeigen nach hinten.",
         unit="trunk", pull=[(1, (0, 0, 0)), ((2, 3), (-80, 0, 0)), (4, (80, 0, 0)), (5, (-160, 0, 0))]),
    step([p(2780, 0, d*30, 80, z) for d in SIDES for z in (-380, -340)] + [p(32525, 71, 40, 80, -280, XZ)],
         "Push black pins from outside into the corner hole and the end hole of both short arms. Press a grey 11L beam onto the two left pins with holes 1 and 3, counted from the front."
         "|Skyv svarte pinner utenfra inn i hjørnehullet og endehullet i begge kortarmene. Trykk en grå 11L-bjelke på de to venstre pinnene med hull 1 og 3, talt forfra."
         "|Снаружи вставьте чёрные штифты в угловое и крайнее отверстия обоих коротких плеч. На два левых штифта наденьте серую балку 11L отверстиями 1 и 3, считая спереди."
         "|Stecke von außen schwarze Stifte in das Eckloch und das Endloch beider kurzen Arme. Drücke auf die zwei linken Stifte einen grauen 11L-Balken mit Loch 1 und 3, von vorn gezählt.",
         unit="trunk"),
    step([], "Turn the robot the right way up. Hold the trunk in front of the red hub. Press its 11L beam from the left onto the two blue pins of the hub, with holes 9 and 11."
         "|Snu roboten riktig vei. Hold snabelen foran det røde navet. Trykk 11L-bjelken fra venstre på de to blå pinnene i navet, med hull 9 og 11."
         "|Поставьте робота правильно. Держите хобот перед красной ступицей. Наденьте слева его балку 11L на два синих штифта ступицы отверстиями 9 и 11."
         "|Stelle den Roboter richtig herum hin. Halte den Rüssel vor die rote Nabe. Drücke seinen 11L-Balken von links auf die zwei blauen Stifte der Nabe, mit Loch 9 und 11.",
         join=["trunk"], pull=[("trunk", (110, 0, 0))]),
    step([p(32525, 71, -40, 80, -280, XZ)],
         "Press the second grey 11L beam on from the right. Holes 1 and 3 go onto the black pins of the trunk, holes 9 and 11 onto the blue pins of the hub."
         "|Trykk på den andre grå 11L-bjelken fra høyre. Hull 1 og 3 går på de svarte pinnene i snabelen, hull 9 og 11 på de blå pinnene i navet."
         "|Наденьте справа вторую серую балку 11L. Отверстия 1 и 3 идут на чёрные штифты хобота, отверстия 9 и 11 на синие штифты ступицы."
         "|Drücke den zweiten grauen 11L-Balken von rechts auf. Loch 1 und 3 kommen auf die schwarzen Stifte des Rüssels, Loch 9 und 11 auf die blauen Stifte der Nabe."),
    step([p(32526, 15, d*60, 80, -180, "YXZ") for d in SIDES],
         "Add the two tusks. On each side press a white L beam onto the blue pins, with holes 1 and 3 of its long arm. Hole 1, the free end, sits on the rear pin. The short arm is in front and points up."
         "|Sett på de to støttennene. Trykk en hvit L-bjelke på de blå pinnene på hver side, med hull 1 og 3 i langarmen. Hull 1 er den frie enden og sitter på den bakre pinnen. Kortarmen er foran og peker opp."
         "|Добавьте два бивня. С каждой стороны наденьте на синие штифты белую угловую балку отверстиями 1 и 3 длинного плеча. Отверстие 1 на свободном конце, оно идёт на задний штифт. Короткое плечо впереди и смотрит вверх."
         "|Setze die zwei Stoßzähne an. Drücke auf jeder Seite einen weißen Winkelbalken auf die blauen Stifte, mit Loch 1 und 3 des langen Arms. Loch 1 ist das freie Ende und sitzt auf dem hinteren Stift. Der kurze Arm ist vorn und zeigt nach oben."),
    step([p(64178, 71, d*120, -120, -80, "zxy") for d in SIDES],
         "Now the ears. Press a grey 5 × 11 frame upright onto the two long blue pins of each front leg. Use the lowest holes on both long sides that go straight through."
         "|Så kommer ørene. Trykk en grå 5 × 11-ramme loddrett på de to lange blå pinnene på hvert forbein. Bruk de nederste gjennomgående hullene på begge langsidene."
         "|Теперь уши. Наденьте серую раму 5 × 11 вертикально на два длинных синих штифта каждой передней ноги. Используйте самые нижние сквозные отверстия на обеих длинных сторонах."
         "|Jetzt kommen die Ohren. Drücke auf jedes Vorderbein einen grauen 5 × 11-Rahmen aufrecht auf die zwei langen blauen Stifte. Nimm die untersten Löcher auf beiden langen Seiten, die gerade hindurchgehen."),
    step([], "Plug a 25 cm cable into the motor from behind. Lead it back under the last grey beam and up behind the tail. Plug the other 25 cm cable into the sensor. It stays above the grey beams."
         "|Sett en kabel på 25 cm i motoren bakfra. Før den bakover under den siste grå bjelken og opp bak halen. Sett den andre kabelen på 25 cm i sensoren. Den ligger over de grå bjelkene."
         "|Вставьте кабель 25 см в мотор сзади. Проведите его назад под последней серой балкой и вверх за хвостом. Второй кабель 25 см вставьте в датчик. Он лежит над серыми балками."
         "|Stecke ein 25-cm-Kabel von hinten in den Motor. Führe es unter dem letzten grauen Balken nach hinten und hinter dem Schwanz nach oben. Stecke das andere 25-cm-Kabel in den Sensor. Es bleibt über den grauen Balken.",
         arrows=[cable(motor, ev3, "B", out=120)[1::-1], cable(sensor, ev3, "4", out=120)[1::-1]], eye=(.12, -1, .8), second=dict(eye=(.35, .12, 1))),
    step([p(2780, 0, d*60, -110, z, "yXz") for d in SIDES for z in (-120, 120)],
         "Push four black pins from above into the second hole from each end of the white beams."
         "|Skyv fire svarte pinner ovenfra inn i det nest ytterste hullet i hver ende av de hvite bjelkene."
         "|Вставьте сверху четыре чёрных штифта во вторые отверстия от концов белых балок."
         "|Stecke von oben vier schwarze Stifte in das zweite Loch von jedem Ende der weißen Balken."),
    step([ev3], "Press the EV3 from above onto the four black pins, with ports 1–4 at the head end. The cable of the sensor comes out in front, the cable of the motor behind."
         "|Trykk EV3-klossen ovenfra på de fire svarte pinnene, med portene 1–4 ved hodeenden. Kabelen til sensoren kommer ut foran, kabelen til motoren bak."
         "|Наденьте сверху блок EV3 на четыре чёрных штифта портами 1–4 к голове. Кабель датчика выходит спереди, кабель мотора сзади."
         "|Drücke den EV3 von oben auf die vier schwarzen Stifte, die Anschlüsse 1–4 am Kopfende. Das Kabel des Sensors kommt vorn heraus, das Kabel des Motors hinten.",
         pull=[(1, (0, -130, 0))]),
    step([], "Plug the sensor into port 4 and the motor into port B. Set the trunk level by hand before you start a program. The motor may turn it at most 20° up or down from there."
         "|Sett sensoren i port 4 og motoren i port B. Sett snabelen vannrett for hånd før du starter et program. Motoren kan dreie den høyst 20° opp eller ned derfra."
         "|Подключите датчик к порту 4, а мотор к порту B. Перед запуском программы поставьте хобот рукой горизонтально. От этого положения мотор может поворачивать его не больше чем на 20° вверх или вниз."
         "|Stecke den Sensor in Anschluss 4 und den Motor in Anschluss B. Stelle den Rüssel vor dem Programmstart von Hand waagerecht. Von dort darf der Motor ihn höchstens 20° nach oben oder unten drehen.",
         arrows=[cable(motor, ev3, "B", (0, 20, 185), (-95, -60, 225), (-85, -205, 205), out=30, lift=45), cable(sensor, ev3, "4", (30, -110, -190), (82, -150, -195), out=28, lift=42)], eye=(.8, -.5, .9), second=dict(eye=(.75, -.6, -1))),
]

build(__file__, "Trunk Lifter", steps, "2 × 25 cm", [
    ("The large motor on port B lifts and lowers the trunk. The ultrasonic sensor is on port 4. The four feet do not move, so the robot does not walk.",
     "Den store motoren på port B løfter og senker snabelen. Ultralydsensoren sitter på port 4. De fire føttene beveger seg ikke, så roboten går ikke.",
     "Большой мотор в порту B поднимает и опускает хобот. Ультразвуковой датчик подключён к порту 4. Четыре ноги неподвижны, робот не ходит.",
     "Der große Motor an Anschluss B hebt und senkt den Rüssel. Der Ultraschallsensor ist an Anschluss 4. Die vier Füße bewegen sich nicht, der Roboter läuft also nicht."),
    ("Set the trunk level by hand before you start a program. Turn the motor at most 20° up or down from there. Further up the trunk hits the sensor, further down it hits the table. A positive speed lowers the trunk, a negative speed lifts it. This is calculated, not tested.",
     "Sett snabelen vannrett for hånd før du starter et program. Drei motoren høyst 20° opp eller ned derfra. Lenger opp treffer snabelen sensoren, lenger ned treffer den bordet. Positiv fart senker snabelen, negativ fart løfter den. Dette er regnet ut, ikke prøvd.",
     "Перед запуском программы поставьте хобот рукой горизонтально. От этого положения поворачивайте мотор не больше чем на 20° вверх или вниз. Выше хобот заденет датчик, ниже ударится о стол. Положительная скорость опускает хобот, отрицательная поднимает. Это расчёт, а не испытание.",
     "Stelle den Rüssel vor dem Programmstart von Hand waagerecht. Drehe den Motor von dort höchstens 20° nach oben oder unten. Weiter oben stößt der Rüssel an den Sensor, weiter unten an den Tisch. Eine positive Geschwindigkeit senkt den Rüssel, eine negative hebt ihn. Das ist gerechnet, nicht getestet."),
    KIT,
    ("To change the battery, pull the EV3 straight up off its four pins.",
     "For å bytte batteri trekker du EV3-klossen rett opp av de fire pinnene.",
     "Чтобы заменить батарею, снимите блок EV3 прямо вверх с четырёх штифтов.",
     "Zum Batteriewechsel ziehst du den EV3 gerade nach oben von seinen vier Stiften.")],
      cover=(.94, -.42, -1), front=(.04, -.22, -1), back=(-.76, -.4, 1), underside=(.45, 1, -.37))
