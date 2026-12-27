"""Three-axis Grabber, our own design. +Y down, -Z to the front (the end with ports 1 to 4), 20 LDU per stud."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ownguide import build, cable
from walkers import CABLES, KIT, SIDES, fill, p, step

# Pins and axles along Y, and bushes on them.
PIN, BUSH = "yXz", "zxy"
ev3 = p(95646, 15, 0, 0, 0)
drive = p(95658, 15, 60, 160, -260, "yxZ")
medium = p(99455, 15, -160, 160, -130, "XYz")
swing = p(95658, 15, 0, -80, 200)
sensor = p(95652, 15, 0, -80, -180)


def bent(d, z):
    return p(32009, 15, d*260, 40, z, "yzx" if d > 0 else "yZX")


def foot(d, z):
    return p(40490, 71, d*260, 160, z, "Xzy")


steps = [
    step([ev3], fill(
         "You need sets 45544 and 45560 and {cables}. Put the battery into the EV3 now. The front is the end with ports 1–4. Left and right are the robot's own sides, seen from behind."
         "|Du trenger settene 45544 og 45560 og {cables}. Sett batteriet i EV3-klossen nå. Forsiden er enden med portene 1–4. Venstre og høyre er robotens egne sider, sett bakfra."
         "|Нужны наборы 45544 и 45560 и {cables}. Вставьте батарею в блок EV3 сейчас. Передняя сторона та, где порты 1–4. Левая и правая стороны указаны для самого робота, если смотреть сзади."
         "|Du brauchst die Sets 45544 und 45560 und {cables}. Setze die Batterien oder den Akku jetzt in den EV3 ein. Vorn ist das Ende mit den Anschlüssen 1–4. Links und rechts sind die eigenen Seiten des Roboters, von hinten gesehen.",
         cables=CABLES["3x25+35"]), eye=(.85, -.45, -1)),
    step([p(2780, 0, d*90, y, z) for d in SIDES for z in (-80, 80) for y in (0, 20)],
         "Each side of the EV3 has two groups of five holes. In each group push a black pin into the top corner hole and one into the hole below it."
         "|Hver side av EV3-klossen har to grupper med fem hull. Skyv i hver gruppe en svart pinne inn i det øverste hjørnehullet og en inn i hullet under."
         "|На каждой стороне блока EV3 есть две группы по пять отверстий. В каждой группе вставьте чёрный штифт в верхнее угловое отверстие и ещё один в отверстие под ним."
         "|Jede Seite des EV3 hat zwei Gruppen mit fünf Löchern. Stecke in jeder Gruppe einen schwarzen Stift in das obere Eckloch und einen in das Loch darunter.",
         pull=[(range(1, 5), (90, 0, 0)), (range(5, 9), (-90, 0, 0))]),
    step([p(42003, 72, d*100, 20, z, "zYx") for d in SIDES for z in (-80, 80)],
         "Press a dark grey cross block onto each pair of pins. The cross hole is at the bottom and runs from front to rear."
         "|Trykk en mørkegrå krysskloss på hvert par pinner. Krysshullet er nederst og går forfra og bakover."
         "|На каждую пару штифтов наденьте тёмно-серый крестовой блок. Крестовое отверстие внизу и идёт спереди назад."
         "|Drücke auf jedes Stiftpaar einen dunkelgrauen Kreuzblock. Das Kreuzloch ist unten und verläuft von vorn nach hinten."),

    step([bent(d, -100) for d in SIDES] + [p(2780, 0, d*260, y, -110, "zXY") for d in SIDES for y in (80, 100)] + [foot(d, -120) for d in SIDES],
         "Build two mirrored front legs. Count a white double bent beam from the end of its short part. Push black pins into holes 2 and 3. Press on a grey 9L beam with its first two holes. It makes the short part longer."
         "|Bygg to speilvendte forbein. Tell hullene i en hvit dobbeltbøyd bjelke fra enden av den korte delen. Skyv svarte pinner inn i hull 2 og 3. Trykk en grå 9L-bjelke på dem med de to første hullene. Den forlenger den korte delen."
         "|Соберите две передние ноги, зеркально. Считайте отверстия белой балки с двойным изгибом от конца короткой части. Вставьте чёрные штифты в отверстия 2 и 3. Наденьте на них серую балку 9L двумя первыми отверстиями. Она продолжает короткую часть."
         "|Baue zwei Vorderbeine, spiegelbildlich. Zähle die Löcher eines weißen, doppelt gebogenen Balkens vom Ende des kurzen Teils. Stecke schwarze Stifte in Loch 2 und 3. Drücke einen grauen 9L-Balken mit seinen ersten zwei Löchern darauf. Er verlängert den kurzen Teil.",
         unit="forelegs"),
    step([bent(d, 60) for d in SIDES] + [p(6558, 1, d*260, y, 80, "zXY") for d in SIDES for y in (80, 100)] + [foot(d, 80) for d in SIDES],
         "Now two rear legs. Push long blue pins, short end first, into holes 2 and 3 of a white double bent beam, counted as before. Press a grey 9L beam onto them with its first two holes."
         "|Så to bakbein. Skyv lange blå pinner, med den korte enden først, inn i hull 2 og 3 i en hvit dobbeltbøyd bjelke, talt som før. Trykk en grå 9L-bjelke på dem med de to første hullene."
         "|Теперь две задние ноги. Вставьте длинные синие штифты коротким концом в отверстия 2 и 3 белой балки с двойным изгибом, считая так же. Наденьте на них серую балку 9L двумя первыми отверстиями."
         "|Jetzt zwei Hinterbeine. Stecke lange blaue Stifte, das kurze Ende voran, in Loch 2 und 3 eines weißen, doppelt gebogenen Balkens, wie vorher gezählt. Drücke einen grauen 9L-Balken mit seinen ersten zwei Löchern darauf.",
         unit="hindlegs"),
    step([bent(d, 100) for d in SIDES],
         "Press a second white bent beam onto the long blue pins of each rear leg. Both white beams lie exactly side by side."
         "|Trykk en hvit bøyd bjelke til på de lange blå pinnene i hvert bakbein. De to hvite bjelkene ligger nøyaktig side om side."
         "|На длинные синие штифты каждой задней ноги наденьте вторую белую изогнутую балку. Обе белые балки лежат точно рядом."
         "|Drücke auf die langen blauen Stifte jedes Hinterbeins einen zweiten weißen gebogenen Balken. Beide weißen Balken liegen genau nebeneinander.",
         unit="hindlegs"),
    step([p(3705, 0, d*100, 40, -90, "zXY") for d in SIDES] + [p(3713, 71, d*100, 40, z) for d in SIDES for z in (-120, -60)],
         "Turn the EV3 upside down. Hold a front leg in front of each front block, the leg points up. Push a black 4L axle through leg and block. Push a grey bush onto both ends of the axle."
         "|Snu EV3-klossen opp ned. Hold et forbein foran hver fremre kloss, beinet peker opp. Skyv en svart 4L-aksel gjennom bein og kloss. Skyv en grå bøssing på begge ender av akselen."
         "|Переверните блок EV3 вверх дном. Приставьте переднюю ногу к каждому переднему крестовому блоку, нога смотрит вверх. Проденьте чёрную ось 4L через ногу и блок. На оба конца оси наденьте по серой втулке."
         "|Drehe den EV3 auf den Kopf. Halte vor jeden vorderen Kreuzblock ein Vorderbein, das Bein zeigt nach oben. Schiebe eine schwarze 4L-Achse durch Bein und Kreuzblock. Stecke auf beide Enden der Achse eine graue Buchse.",
         join=["forelegs"], flip=True),
    step([p(32073, 71, d*100, 40, 80, "zXY") for d in SIDES] + [p(3713, 71, d*100, 40, z) for d in SIDES for z in (120, 40)],
         "Push the two white beams of a rear leg over each rear block. Push a grey 5L axle through all three. Push a grey bush onto both ends of the axle. No leg can slide off now."
         "|Skyv de to hvite bjelkene i et bakbein over hver bakre kloss. Skyv en grå 5L-aksel gjennom alle tre. Skyv en grå bøssing på begge ender av akselen. Nå kan ikke noe bein gli av."
         "|Наденьте две белые балки задней ноги на каждый задний крестовой блок с двух сторон. Проденьте серую ось 5L через все три детали. На оба конца оси наденьте по серой втулке. Теперь ноги не соскользнут."
         "|Schiebe die zwei weißen Balken eines Hinterbeins über jeden hinteren Kreuzblock. Schiebe eine graue 5L-Achse durch alle drei. Stecke auf beide Enden der Achse eine graue Buchse. Jetzt kann kein Bein abrutschen.",
         join=["hindlegs"], flip=True,
         slide=[("hindlegs left", (110, 0, 0), [(110, 40, 80)]), ("hindlegs right", (-110, 0, 0), [(-110, 40, 80)])],
         pull=[((1, 2), (0, 0, 130)), ((3, 5), (0, 0, 170)), ((4, 6), (0, 0, -70))]),

    # The half of the gripper with the large motor. Both halves are built upside down.
    step([p(32526, 71, -20, 100, -120, "zYx")] + [p(6558, 1, 60, 120, z, PIN) for z in (-120, -80)] + [p(32523, 71, 60, 120, -100)],
         "Lay the robot aside. The gripper is built in two halves, upside down. Push long blue pins from above, short end first, into both end holes of the short arm of a grey 3 x 5 L beam. Press a grey 3L beam onto them."
         "|Legg roboten til side. Griperen bygges i to halvdeler, opp ned. Skyv lange blå pinner ovenfra, med den korte enden først, inn i begge endehullene i kortarmen på en grå 3 x 5 L-bjelke. Trykk en grå 3L-bjelke på dem."
         "|Отложите робота. Захват собирается из двух половин вверх дном. В оба крайних отверстия короткого плеча серой угловой балки 3 x 5 вставьте сверху длинные синие штифты коротким концом. Наденьте на них серую балку 3L."
         "|Lege den Roboter zur Seite. Der Greifer entsteht aus zwei Hälften, kopfüber. Stecke von oben lange blaue Stifte, das kurze Ende voran, in beide Endlöcher des kurzen Arms eines grauen 3 x 5-Winkelbalkens. Drücke einen grauen 3L-Balken darauf.",
         unit="drive", flip=True),
    step([p(2780, 0, x, 90, -120, PIN) for x in (-20, 20)],
         "Push black pins from below into holes 1 and 3 of the long arm, counted from its free end. These two pins will hold this half on the EV3."
         "|Skyv svarte pinner nedenfra inn i hull 1 og 3 i langarmen, talt fra den frie enden. Disse to pinnene skal holde denne halvdelen på EV3-klossen."
         "|Снизу вставьте чёрные штифты в отверстия 1 и 3 длинного плеча, считая от свободного конца. Эти два штифта будут держать эту половину на блоке EV3."
         "|Stecke von unten schwarze Stifte in Loch 1 und 3 des langen Arms, vom freien Ende gezählt. Diese zwei Stifte halten später diese Hälfte am EV3.",
         unit="drive", flip=True, eye=(-.6, -.45, -1)),
    step([drive],
         "Lay a large motor on its side, the red hub to the front, past the corner of the L beam. Press the two round holes of its fork onto the blue pins. Plug a 25 cm cable into it now."
         "|Legg en stor motor på siden, med det røde navet fremover, forbi hjørnet på L-bjelken. Trykk de to runde hullene i gaffelen på de blå pinnene. Sett en kabel på 25 cm i den nå."
         "|Положите большой мотор на бок красной ступицей вперёд, за угол угловой балки. Наденьте его вилку двумя круглыми отверстиями на синие штифты. Сразу вставьте в него кабель 25 см."
         "|Lege einen großen Motor auf die Seite, die rote Nabe nach vorn, über die Ecke des Winkelbalkens hinaus. Drücke die zwei runden Löcher seiner Gabel auf die blauen Stifte. Stecke jetzt ein 25-cm-Kabel hinein.",
         unit="drive", flip=True, pull=[(1, (0, 90, 0))]),
    step([p(2780, 0, 60, y, z, PIN) for y in (130, 190) for z in (-240, -280)],
         "Turn the red hub until its round holes are at the front, at the rear and on both sides. Push black pins from above and from below into its front hole and its rear hole."
         "|Drei det røde navet til de runde hullene er foran, bak og på begge sider. Skyv svarte pinner ovenfra og nedenfra inn i det fremre og det bakre hullet."
         "|Поверните красную ступицу так, чтобы её круглые отверстия были спереди, сзади и по бокам. Вставьте сверху и снизу чёрные штифты в её переднее и заднее отверстия."
         "|Drehe die rote Nabe, bis ihre runden Löcher vorn, hinten und an beiden Seiten liegen. Stecke von oben und von unten schwarze Stifte in ihr vorderes und ihr hinteres Loch.",
         unit="drive", flip=True, eye=(-.8, .2, -.8)),
    step([p(32526, 15, 60, y, -240, "XyZ") for y in (120, 200)],
         "Press a white 3 x 5 L beam onto each pair of pins, from above and from below. Use holes 1 and 3 of the long arm, counted from the rear. The short arms are in front and point like the long grey arm."
         "|Trykk en hvit 3 x 5 L-bjelke på hvert par pinner, en ovenfra og en nedenfra. Bruk hull 1 og 3 i langarmen, talt fra den frie enden bak. Begge kortarmene er foran og peker samme vei som den lange grå armen."
         "|Наденьте на каждую пару штифтов белую угловую балку 3 x 5, одну сверху и одну снизу. Используйте отверстия 1 и 3 длинного плеча, считая от свободного конца сзади. Оба коротких плеча впереди и смотрят туда же, куда длинное серое плечо."
         "|Drücke auf jedes Stiftpaar einen weißen 3 x 5-Winkelbalken, einen von oben und einen von unten. Nimm Loch 1 und 3 des langen Arms, vom freien Ende hinten gezählt. Beide kurzen Arme sind vorn und zeigen in dieselbe Richtung wie der lange graue Arm.",
         unit="drive", flip=True),
    step([p(3706, 0, 20, 160, -320, PIN)] + [p(3713, 71, 20, y, -320, BUSH) for y in (140, 160, 180)] + [p("32123a", 14, 20, y, -320, BUSH) for y in (105, 215)],
         "Hold three grey bushes in a row between the end holes of the two short arms. Push a black 6L axle through both arms and the bushes. Push a yellow half bush onto each end. This is the jaw that moves."
         "|Hold tre grå bøssinger på rad mellom endehullene i de to kortarmene. Skyv en svart 6L-aksel gjennom begge armene og bøssingene. Skyv en gul halvbøssing på hver ende. Dette er kjeven som beveger seg."
         "|Держите три серые втулки в ряд между крайними отверстиями двух коротких плеч. Проденьте чёрную ось 6L через оба плеча и втулки. На каждый конец наденьте жёлтую полувтулку. Это подвижная губка."
         "|Halte drei graue Buchsen in einer Reihe zwischen die Endlöcher der zwei kurzen Arme. Schiebe eine schwarze 6L-Achse durch beide Arme und die Buchsen. Stecke auf jedes Ende eine gelbe Halbbuchse. Das ist die Backe, die sich bewegt.",
         unit="drive", flip=True, slide=[((2, 3, 4), (-60, 0, -60), [(20, 160, -320)])], pull=[(1, (0, 140, 0)), (5, (0, -60, 0)), (6, (0, 170, 0))]),

    # The half with the fixed jaw and the finger.
    step([p(32526, 71, -40, 100, -120, "zyX"), p(2780, 0, -40, 90, -120, PIN)] + [p(6558, 1, x, 100, -120, PIN) for x in (-60, -100)],
         "Build the other half upside down as well. Count the long arm of a grey 3 x 5 L beam from its free end. From below push a black pin into hole 1 and long blue pins into holes 2 and 4, long end first."
         "|Bygg den andre halvdelen på bordet, også opp ned. Tell hullene i langarmen på en grå 3 x 5 L-bjelke fra den frie enden. Skyv nedenfra en svart pinne inn i hull 1 og lange blå pinner inn i hull 2 og 4, med den lange enden først."
         "|Соберите на столе вторую половину, тоже вверх дном. Считайте отверстия длинного плеча серой угловой балки 3 x 5 от свободного конца. Снизу вставьте чёрный штифт в отверстие 1 и длинные синие штифты длинным концом в отверстия 2 и 4."
         "|Baue auf dem Tisch die andere Hälfte, auch kopfüber. Zähle die Löcher des langen Arms eines grauen 3 x 5-Winkelbalkens vom freien Ende. Stecke von unten einen schwarzen Stift in Loch 1 und lange blaue Stifte, das lange Ende voran, in Loch 2 und 4.",
         unit="grip", flip=True),
    step([p(32523, 71, -100, 80, -140), p(2780, 0, -100, 90, -140, PIN), p(32525, 71, -180, 100, -140, "Zyx")],
         "From below press the end hole of a grey 3L beam onto the pin in hole 4, pointing forward. Push a black pin down into its middle. Press a grey 11L beam onto it with the second hole. It points sideways and stops the finger."
         "|Trykk en grå 3L-bjelke nedenfra med endehullet på den blå pinnen i hull 4, så den peker fremover. Skyv en svart pinne ovenfra inn i det midterste hullet. Trykk en grå 11L-bjelke på denne pinnen med det andre hullet. Den peker ut til siden og stopper fingeren."
         "|Снизу наденьте серую балку 3L крайним отверстием на синий штифт в отверстии 4, чтобы она смотрела вперёд. Сверху вставьте чёрный штифт в её среднее отверстие. Наденьте на этот штифт серую балку 11L вторым отверстием. Она смотрит в сторону и останавливает палец."
         "|Drücke einen grauen 3L-Balken von unten mit dem Endloch auf den blauen Stift in Loch 4, sodass er nach vorn zeigt. Stecke von oben einen schwarzen Stift in sein mittleres Loch. Drücke einen grauen 11L-Balken mit seinem zweiten Loch auf diesen Stift. Er zeigt zur Seite und stoppt den Finger.",
         unit="grip", flip=True),
    step([p(32140, 71, -80, 120, -180, "XYz")] + [p(2780, 0, -80, 110, z, PIN) for z in (-120, -140, -160)] + [p(32523, 71, -60, 100, -160, "Zyx")],
         "Build the lock. From below push black pins into the corner hole and the next two long-arm holes of a grey 2 x 4 L beam. Press a grey 3L beam onto the third pin by its end hole, pointing away from the short arm."
         "|Bygg låsen på bordet. Skyv svarte pinner nedenfra inn i hjørnehullet i en grå 2 x 4 L-bjelke og i de to neste hullene i langarmen. Trykk en grå 3L-bjelke nedenfra på den tredje pinnen med endehullet, så den peker bort fra kortarmen."
         "|Соберите на столе замок. Снизу вставьте чёрные штифты в угловое отверстие серой угловой балки 2 x 4 и в два следующих отверстия длинного плеча. На третий штифт наденьте снизу крайним отверстием серую балку 3L, направив её в сторону от короткого плеча."
         "|Baue auf dem Tisch den Riegel. Stecke von unten schwarze Stifte in das Eckloch eines grauen 2 x 4-Winkelbalkens und in die zwei nächsten Löcher seines langen Arms. Drücke von unten einen grauen 3L-Balken mit dem Endloch auf den dritten Stift, sodass er vom kurzen Arm weg zeigt.",
         unit="lock", flip=True),
    step([], "Press the lock on from above. Its short arm goes onto the blue pin in hole 4. The corner pin goes into hole 3 of the L beam, the next pin into the end hole of the 11L beam. Now the stop cannot turn."
         "|Trykk låsen på ovenfra. Kortarmen går på den blå pinnen i hull 4. Hjørnepinnen går i hull 3 i L-bjelken, den neste pinnen i endehullet i 11L-bjelken. Nå kan ikke anslaget dreie."
         "|Наденьте замок сверху. Его короткое плечо идёт на синий штифт в отверстии 4. Угловой штифт входит в отверстие 3 угловой балки, следующий штифт в крайнее отверстие балки 11L. Теперь упор не повернётся."
         "|Drücke den Riegel von oben auf. Sein kurzer Arm kommt auf den blauen Stift in Loch 4. Der Eckstift kommt in Loch 3 des Winkelbalkens, der nächste Stift in das Endloch des 11L-Balkens. Jetzt kann sich der Anschlag nicht drehen.",
         unit="grip", join=["lock"], pull=[("lock", (0, 90, 0))], flip=True),
    step([p(2780, 0, -60, 110, -160, PIN), p(32525, 71, -60, 120, -220)],
         "Push a black pin from above into the middle of the last 3L beam. Press a grey 11L beam onto it and the blue pin in hole 2. The end hole takes the blue pin, the third hole the black one. It points forward."
         "|Skyv en svart pinne ovenfra inn i det midterste hullet i den siste 3L-bjelken. Trykk en grå 11L-bjelke på den og på den blå pinnen i hull 2. Endehullet går på den blå pinnen, det tredje hullet på den svarte. Bjelken peker rett fremover."
         "|Сверху вставьте чёрный штифт в среднее отверстие последней балки 3L. Наденьте серую балку 11L на него и на синий штифт в отверстии 2. Её крайнее отверстие идёт на синий штифт, третье на чёрный. Балка смотрит прямо вперёд."
         "|Stecke von oben einen schwarzen Stift in das mittlere Loch des letzten 3L-Balkens. Drücke einen grauen 11L-Balken darauf und auf den blauen Stift in Loch 2. Sein Endloch kommt auf den blauen Stift, sein drittes Loch auf den schwarzen. Der Balken zeigt gerade nach vorn.",
         unit="grip", flip=True),
    step([p(32526, 71, -60, 100, -240, "xYZ")] + [p(3706, 0, -60, 140, z, PIN) for z in (-240, -280)] + [p("32123a", 14, -60, 85, z, BUSH) for z in (-240, -280)],
         "For the fixed jaw count the long arm of a grey 3 x 5 L beam from its free end. From above push black 6L axles through holes 1 and 3. Push a yellow half bush onto each axle from below, level with its end."
         "|Så den faste kjeven. Skyv svarte 6L-aksler ovenfra gjennom hull 1 og 3 i langarmen på en grå 3 x 5 L-bjelke, talt fra den frie enden. Skyv en gul halvbøssing på hver aksel nedenfra, jevnt med enden."
         "|Теперь неподвижная губка. Проденьте сверху чёрные оси 6L через отверстия 1 и 3 длинного плеча серой угловой балки 3 x 5, считая от свободного конца. Снизу наденьте на каждую ось жёлтую полувтулку вровень с торцом."
         "|Jetzt die feste Backe. Schiebe von oben schwarze 6L-Achsen durch Loch 1 und 3 des langen Arms eines grauen 3 x 5-Winkelbalkens, vom freien Ende gezählt. Stecke von unten auf jede Achse eine gelbe Halbbuchse, bündig mit dem Ende.",
         unit="jaw", flip=True, pull=[(1, (0, 0, 0)), ((2, 3), (0, 140, 0)), ((4, 5), (0, -60, 0))]),
    step([], "Push both axles from below through the 11L beam that points to the front. Counted from its front end they go through holes 3 and 5. The short arm of the L beam is at the front and points away from the stop."
         "|Skyv begge akslene nedenfra gjennom 11L-bjelken som peker fremover. Talt fra den fremre enden går de gjennom hull 3 og 5. Kortarmen på L-bjelken er foran og peker bort fra anslaget."
         "|Проденьте обе оси снизу через балку 11L, которая смотрит вперёд. Считая от её переднего конца, они идут в отверстия 3 и 5. Короткое плечо угловой балки впереди и смотрит в сторону от упора."
         "|Schiebe beide Achsen von unten durch den 11L-Balken, der nach vorn zeigt. Von seinem vorderen Ende gezählt gehen sie durch Loch 3 und 5. Der kurze Arm des Winkelbalkens ist vorn und zeigt vom Anschlag weg.",
         unit="grip", join=["jaw"], pull=[("jaw", (0, -130, 0))], flip=True),
    step([p(3713, 71, -60, y, z, BUSH) for y in (140, 160) for z in (-240, -280)] + [p(32526, 71, -60, 180, -240, "xYZ")] + [p("32123a", 14, -60, 195, z, BUSH) for z in (-240, -280)],
         "Push two grey bushes from above onto each axle. Push a second grey 3 x 5 L beam on in the same way as the first one. Push a yellow half bush onto each axle end."
         "|Skyv to grå bøssinger ovenfra på hver aksel. Skyv på en grå 3 x 5 L-bjelke til, vendt likt som den første. Skyv en gul halvbøssing på hver akselende."
         "|Сверху наденьте на каждую ось по две серые втулки. Наденьте вторую серую угловую балку 3 x 5 так же, как первую. На каждый конец осей наденьте жёлтую полувтулку."
         "|Schiebe von oben auf jede Achse zwei graue Buchsen. Schiebe einen zweiten grauen 3 x 5-Winkelbalken auf, genauso herum wie den ersten. Stecke auf jedes Achsende eine gelbe Halbbuchse.",
         unit="grip", flip=True),
    step([p(3706, 0, -20, 140, -320, PIN)] + [p(3713, 71, -20, y, -320, BUSH) for y in (120, 140, 160)] + [p("32123a", 14, -20, y, -320, BUSH) for y in (85, 195)],
         "Close this jaw like the first one. Hold three grey bushes between the end holes of the short arms. Push a black 6L axle through arms and bushes. Push a yellow half bush onto each end."
         "|Lukk denne kjeven som den første. Hold tre grå bøssinger mellom endehullene i kortarmene. Skyv en svart 6L-aksel gjennom armene og bøssingene. Skyv en gul halvbøssing på hver ende."
         "|Замкните эту губку так же, как первую. Держите три серые втулки между крайними отверстиями коротких плеч. Проденьте чёрную ось 6L через плечи и втулки. На каждый конец наденьте жёлтую полувтулку."
         "|Schließe diese Backe wie die erste. Halte drei graue Buchsen zwischen die Endlöcher der kurzen Arme. Schiebe eine schwarze 6L-Achse durch Arme und Buchsen. Stecke auf jedes Ende eine gelbe Halbbuchse.",
         unit="grip", flip=True, slide=[((2, 3, 4), (80, 0, 0), [(-20, 140, -320)])], pull=[(1, (0, 140, 0)), (5, (0, -60, 0)), (6, (0, 170, 0))], eye=(.8, .45, -.9)),
    step([p(43093, 1, -120, 110, z, PIN) for z in (-120, -80)] + [p(6536, 71, -120, 120, z, "yzx") for z in (-120, -80)] + [p(2780, 0, -130, 120, z) for z in (-100, -60)],
         "From above push blue axle pins, round end first, into the end holes of the first L beam's short arm. Press a grey cross block onto each axle end, round hole behind the axle. Push a black pin from outside into each round hole."
         "|Skyv blå akselpinner ovenfra, med den runde enden først, inn i begge endehullene i kortarmen på den første L-bjelken. Trykk en grå krysskloss på hver akselende, med det runde hullet bak akselen. Skyv en svart pinne utenfra inn i hvert runde hull."
         "|В оба крайних отверстия короткого плеча первой угловой балки вставьте сверху синие осевые штифты круглым концом. На каждый осевой конец наденьте серый крестовой блок, чтобы круглое отверстие было позади оси. В каждое круглое отверстие вставьте снаружи чёрный штифт."
         "|Stecke von oben blaue Achsstifte, das runde Ende voran, in beide Endlöcher des kurzen Arms am ersten Winkelbalken. Drücke auf jedes Achsende einen grauen Kreuzblock, das runde Loch hinter der Achse. Stecke von außen in jedes runde Loch einen schwarzen Stift.",
         unit="grip", flip=True),
    step([medium, p(4519, 71, -160, 160, -140, "zXY")],
         "Press the medium motor from outside onto the two black pins, its shaft to the front. Push a grey 3L axle into the shaft as far as it goes, 2L stick out. Plug a 25 cm cable into the motor."
         "|Trykk den mellomstore motoren utenfra på de to svarte pinnene, med akselen fremover. Skyv en grå 3L-aksel helt inn i motoren, 2L stikker ut. Sett en kabel på 25 cm i motoren."
         "|Наденьте средний мотор снаружи на два чёрных штифта, валом вперёд. Вставьте в вал до упора серую ось 3L, торчит 2L. Вставьте в мотор кабель 25 см."
         "|Drücke den mittleren Motor von außen auf die zwei schwarzen Stifte, die Welle nach vorn. Schiebe eine graue 3L-Achse bis zum Anschlag in die Welle, 2L schauen heraus. Stecke ein 25-cm-Kabel in den Motor.",
         unit="grip", flip=True),
    step([p(32009, 71, -320, 160, -140, "YzX"), p(3713, 71, -160, 160, -160)],
         "Push a grey double bent beam onto the axle with the cross hole at the end of its long part. This is the finger. It runs parallel to the stop, 2L away from it. Push a grey bush onto the axle."
         "|Skyv en grå dobbeltbøyd bjelke på akselen med krysshullet i enden av den lange delen. Dette er fingeren. Den går parallelt med anslaget, 2L unna det. Skyv en grå bøssing på akselen."
         "|Наденьте на ось серую балку с двойным изгибом крестовым отверстием на конце длинной части. Это палец. Он идёт параллельно упору, зазор между ними 2L. Наденьте на ось серую втулку."
         "|Stecke einen grauen, doppelt gebogenen Balken mit dem Kreuzloch am Ende seines langen Teils auf die Achse. Das ist der Finger. Er verläuft parallel zum Anschlag, 2L davon entfernt. Stecke eine graue Buchse auf die Achse.",
         unit="grip", flip=True),

    step([], "The robot still lies upside down. Below ports 1–4 six holes run along the front edge. Press the half with the finger on from above. The blue pin goes into the outer hole below port 1, the black pin into the next one."
         "|Tilbake til roboten, som fortsatt ligger opp ned. Under portene 1–4 er det en rad med seks hull langs forkanten. Trykk halvdelen med fingeren på ovenfra. Den blå pinnen går i det ytterste hullet under port 1, den svarte pinnen i hullet ved siden av."
         "|Вернёмся к роботу, он всё ещё лежит вверх дном. Под портами 1–4 вдоль передней кромки идёт ряд из шести отверстий. Наденьте сверху половину с пальцем. Её синий штифт идёт в крайнее отверстие под портом 1, чёрный штифт в соседнее."
         "|Zurück zum Roboter, der noch kopfüber liegt. Unter den Anschlüssen 1–4 ist an der Vorderkante eine Reihe mit sechs Löchern. Drücke die Hälfte mit dem Finger von oben an. Ihr blauer Stift kommt in das äußerste Loch unter Anschluss 1, ihr schwarzer Stift in das Loch daneben.",
         join=["grip"], pull=[("grip", (0, 110, 0))], flip=True),
    step([], "Press the half with the large motor on from above. Its two black pins go into the two middle holes of the same row."
         "|Trykk halvdelen med den store motoren på ovenfra. De to svarte pinnene går i de to midterste hullene i den samme raden."
         "|Наденьте сверху половину с большим мотором. Её два чёрных штифта идут в два средних отверстия того же ряда."
         "|Drücke die Hälfte mit dem großen Motor von oben an. Ihre zwei schwarzen Stifte kommen in die zwei mittleren Löcher derselben Reihe.",
         join=["drive"], pull=[("drive", (0, 110, 0))], flip=True),

    # The sensor arm and the tail motor, on the table.
    step([sensor] + [p(3707, 0, 0, -80, z) for z in (-180, -200)],
         "Lay the robot aside again. Hold the ultrasonic sensor with the eyes to the front. Push an 8L axle through its cross hole and one through the round hole in front, equally far out on both sides."
         "|Legg roboten til side igjen. Hold ultralydsensoren med øynene fremover. Skyv en 8L-aksel gjennom krysshullet og en gjennom det runde hullet foran, like langt ut på begge sider."
         "|Снова отложите робота. Держите ультразвуковой датчик глазами вперёд. Проденьте одну ось 8L через его крестовое отверстие, другую через круглое перед ним, чтобы с обеих сторон торчало поровну."
         "|Lege den Roboter wieder zur Seite. Halte den Ultraschallsensor mit den Augen nach vorn. Schiebe eine 8L-Achse durch sein Kreuzloch und eine durch das runde Loch davor, auf beiden Seiten gleich weit.",
         unit="eyes", pull=[(1, (0, 0, 0)), ((2, 3), (180, 0, 0))], eye=(.75, -.3, .85)),
    step([p(3713, 71, d*x, -80, -180, "Zyx") for d in SIDES for x in (20, 40)] + [p(32525, 71, d*60, -80, -100, "Yxz") for d in SIDES],
         "Push two grey bushes onto each end of the rear axle, up to the sensor. Push a grey 11L beam onto both axles on each side, with its first two holes. The beams point to the rear."
         "|Skyv to grå bøssinger på hver ende av den bakre akselen, helt inn til sensoren. Skyv en grå 11L-bjelke på begge akslene på hver side, med de to første hullene. Bjelkene peker bakover."
         "|На каждый конец задней оси наденьте по две серые втулки вплотную к датчику. С каждой стороны наденьте на обе оси серую балку 11L двумя первыми отверстиями. Балки смотрят назад."
         "|Schiebe auf jedes Ende der hinteren Achse zwei graue Buchsen, bis an den Sensor. Schiebe auf jeder Seite einen grauen 11L-Balken mit seinen ersten zwei Löchern auf beide Achsen. Die Balken zeigen nach hinten.",
         unit="eyes", pull=[((1, 2), (100, 0, 0)), ((3, 4), (-100, 0, 0)), (5, (170, 0, 0)), (6, (-170, 0, 0))]),
    step([p("32123a", 14, d*75, -80, z, "Zyx") for d in SIDES for z in (-180, -200)] + [p(2780, 0, d*70, -80, z) for d in SIDES for z in (-20, 0)],
         "Push a yellow half bush onto each of the four axle ends. Push black pins from outside into the last two holes of each beam."
         "|Skyv en gul halvbøssing på hver av de fire akselendene. Skyv svarte pinner utenfra inn i de to bakerste hullene i hver bjelke."
         "|На все четыре конца осей наденьте по жёлтой полувтулке. Снаружи вставьте чёрные штифты в два последних отверстия каждой балки."
         "|Stecke auf jedes der vier Achsenden eine gelbe Halbbuchse. Stecke von außen schwarze Stifte in die letzten zwei Löcher jedes Balkens.",
         unit="eyes"),
    step([swing] + [p(3708, 0, 0, -80, z) for z in (20, 60)],
         "Hold the second large motor with the red hub to the rear, the grey rib up. Push 12L axles through both round holes of its fork, equally far out on both sides. Plug the 35 cm cable into the motor."
         "|Hold den andre store motoren med det røde navet bakover og den grå ribben opp. Skyv 12L-aksler gjennom de to runde hullene i gaffelen, like langt ut på begge sider. Sett kabelen på 35 cm i motoren."
         "|Держите второй большой мотор красной ступицей назад, серым ребром вверх. Проденьте оси 12L через оба круглых отверстия его вилки, чтобы с обеих сторон торчало поровну. Вставьте в мотор кабель 35 см."
         "|Halte den zweiten großen Motor mit der roten Nabe nach hinten, die graue Rippe oben. Schiebe 12L-Achsen durch die beiden runden Löcher seiner Gabel, auf beiden Seiten gleich weit. Stecke das 35-cm-Kabel in den Motor.",
         unit="top", arrows=[cable(swing, ev3, "C", out=90)[1::-1]]),
    step([p(3713, 71, d*x, -80, z, "Zyx") for d in SIDES for z in (20, 60) for x in (40, 60)],
         "Push two grey bushes onto each of the four axle ends, all the way to the motor. 3L of each axle end stays free."
         "|Skyv to grå bøssinger på hver av de fire akselendene, helt inn til motoren. 3L av hver akselende er fortsatt fri."
         "|На все четыре конца осей наденьте по две серые втулки вплотную к мотору. На каждом конце остаётся свободным участок 3L."
         "|Schiebe auf jedes der vier Achsenden zwei graue Buchsen, ganz bis an den Motor. An jedem Achsende bleiben 3L frei.",
         unit="top"),
    step([p(32526, 71, d*80, -80, -20, "yXz") for d in SIDES] + [p(3713, 71, d*100, -80, 20, "Zyx") for d in SIDES],
         "Lay the sensor arm in front of the motor. Press a grey 3 x 5 L beam onto axles and black pins from each side. The corner is on the rear axle, the short arm points down. Push a grey bush onto both front ends."
         "|Legg sensorarmen foran motoren. Trykk en grå 3 x 5 L-bjelke fra hver side på begge akslene og de to svarte pinnene. Hjørnet er på den bakre akselen, og kortarmen peker ned. Skyv en grå bøssing på hver ende av den fremre akselen."
         "|Положите рычаг с датчиком перед мотором. С каждой стороны наденьте серую угловую балку 3 x 5 на обе оси и на два чёрных штифта. Угол находится на задней оси, короткое плечо смотрит вниз. На каждый конец передней оси наденьте серую втулку."
         "|Lege den Sensorarm vor den Motor. Drücke von jeder Seite einen grauen 3 x 5-Winkelbalken auf beide Achsen und die zwei schwarzen Stifte. Die Ecke sitzt auf der hinteren Achse, der kurze Arm zeigt nach unten. Stecke auf jedes Ende der vorderen Achse eine graue Buchse.",
         unit="top", join=["eyes"], pull=[("eyes", (0, 0, 0)), (1, (90, 0, 0)), (2, (-90, 0, 0)), (3, (150, 0, 0)), (4, (-150, 0, 0))]),

    step([p(2780, 0, d*90, 0, z) for d in SIDES for z in (40, 60)],
         "Turn the robot onto its legs. On each side of the EV3 push black pins into the two free holes of the rear top row."
         "|Snu roboten opp på beina. Skyv på hver side av EV3-klossen svarte pinner inn i de to ledige hullene i den bakre øverste raden."
         "|Поставьте робота на ноги. С каждой стороны блока EV3 вставьте чёрные штифты в два свободных отверстия заднего верхнего ряда."
         "|Stelle den Roboter auf die Beine. Stecke auf jeder Seite des EV3 schwarze Stifte in die zwei freien Löcher der hinteren oberen Reihe."),
    step([p(32526, 15, -100, -80, 60, "ZXy")] + [p(2780, 0, -90, y, 60) for y in (-60, -40)],
         "On the right press a white 3 x 5 L beam onto both pins, with the corner and the next hole of its short arm. The long arm stands up. From inside push black pins into its holes 2 and 3, counted from the top."
         "|Trykk en hvit 3 x 5 L-bjelke på de to pinnene på høyre side, med hjørnehullet og det neste hullet i kortarmen. Langarmen står opp. Skyv svarte pinner fra innsiden inn i hull 2 og 3, talt ovenfra."
         "|С правой стороны наденьте на два штифта белую угловую балку 3 x 5 угловым отверстием и соседним отверстием короткого плеча. Длинное плечо стоит вверх. С внутренней стороны вставьте чёрные штифты в его отверстия 2 и 3, считая сверху."
         "|Drücke auf der rechten Seite einen weißen 3 x 5-Winkelbalken auf die zwei Stifte, mit dem Eckloch und dem nächsten Loch seines kurzen Arms. Der lange Arm steht nach oben. Stecke von innen schwarze Stifte in seine Löcher 2 und 3, von oben gezählt.",
         eye=(.75, -.6, .7)),
    step([], "Set the sensor arm on top of the EV3, the eyes to the front. Slide it to the right. The rear axle goes into the top hole of the white beam, the two black pins into the short grey arm."
         "|Sett sensorarmen oppå EV3-klossen med øynene fremover. Skyv den mot høyre. Den bakre akselen går i det øverste hullet i den hvite bjelken, de to svarte pinnene i den korte grå armen."
         "|Поставьте рычаг с датчиком на блок EV3 глазами вперёд. Сдвиньте его вправо. Задняя ось входит в верхнее отверстие белой балки, два чёрных штифта входят в короткое серое плечо."
         "|Setze den Sensorarm oben auf den EV3, die Augen nach vorn. Schiebe ihn nach rechts. Die hintere Achse kommt in das oberste Loch des weißen Balkens, die zwei schwarzen Stifte in den kurzen grauen Arm.",
         join=["top"], pull=[("top", (110, 0, 0))]),
    step([p(2780, 0, 90, y, 60) for y in (-60, -40)] + [p(32526, 15, 100, -80, 60, "ZXy")] + [p("32123a", 14, d*115, -80, 60, "Zyx") for d in SIDES],
         "On the left push black pins into the two lower holes of the short grey arm. Press the second white 3 x 5 L beam onto these pins, the axle and both EV3 pins. Push a yellow half bush onto both ends of this axle."
         "|Skyv på venstre side svarte pinner inn i de to nederste hullene i den korte grå armen. Trykk den andre hvite 3 x 5 L-bjelken på disse pinnene, akselenden og de to pinnene i EV3-klossen. Skyv en gul halvbøssing på begge ender av denne akselen."
         "|Слева вставьте чёрные штифты в два нижних отверстия короткого серого плеча. Наденьте вторую белую угловую балку 3 x 5 на эти штифты, на конец оси и на два штифта блока EV3. На оба конца этой оси наденьте по жёлтой полувтулке."
         "|Stecke links schwarze Stifte in die zwei unteren Löcher des kurzen grauen Arms. Drücke den zweiten weißen 3 x 5-Winkelbalken auf diese Stifte, das Achsende und die zwei Stifte am EV3. Stecke auf beide Enden dieser Achse eine gelbe Halbbuchse.",
         pull=[((1, 2), (60, 0, 0)), (3, (120, 0, 0)), (4, (180, 0, 0)), (5, (-60, 0, 0))]),

    step([p(2780, 0, d*30, y, 200) for d in SIDES for y in (-60, -100)],
         "Turn the red hub until its round holes are at the top, at the bottom, at the front and at the rear. On both sides push black pins into the top hole and the bottom hole."
         "|Drei det røde navet til de runde hullene er øverst, nederst, foran og bak. Skyv på begge sider svarte pinner inn i det øverste og det nederste hullet."
         "|Поверните красную ступицу так, чтобы её круглые отверстия были сверху, снизу, спереди и сзади. С обеих сторон вставьте чёрные штифты в верхнее и нижнее отверстия."
         "|Drehe die rote Nabe, bis ihre runden Löcher oben, unten, vorn und hinten liegen. Stecke auf beiden Seiten schwarze Stifte in das obere und das untere Loch."),
    step([p(32140, 4, 0, -260, 180, "yxZ")] + [p(6558, 1, 0, -260, z) for z in (120, 160)] + [p(32526, 71, -20, -260, 120, "yXz")],
         "Build the tail tip. Push long blue pins, long end first, through the corner and the farthest round hole of a red 2 x 4 L beam. Press a grey 3 x 5 L beam on, its long arm's free end at the red corner."
         "|Bygg haletuppen på bordet. Skyv lange blå pinner, med den lange enden først, gjennom hjørnehullet og det siste runde hullet i langarmen på en rød 2 x 4 L-bjelke. Trykk langarmen på en grå 3 x 5 L-bjelke på de korte endene, med det frie endehullet på det røde hjørnet."
         "|Соберите на столе кончик хвоста. Проденьте длинные синие штифты длинным концом через угловое и последнее круглое отверстие длинного плеча красной угловой балки 2 x 4. На короткие концы наденьте длинное плечо серой угловой балки 3 x 5, свободным крайним отверстием на красный угол."
         "|Baue auf dem Tisch die Schwanzspitze. Schiebe lange blaue Stifte, das lange Ende voran, durch das Eckloch und das letzte runde Loch des langen Arms eines roten 2 x 4-Winkelbalkens. Drücke den langen Arm eines grauen 3 x 5-Winkelbalkens auf die kurzen Enden, mit dem freien Endloch an der roten Ecke.",
         unit="tip", pull=[(1, (0, 0, 0)), ((2, 3), (-90, 0, 0)), (4, (-160, 0, 0))]),
    step([p(32526, 71, 20, -260, 120, "yXz")] + [p(2780, 0, d*30, y, 200) for d in SIDES for y in (-260, -220)],
         "Press a second grey 3 x 5 L beam onto the long pin ends in the same way. All short arms point down. Push black pins from outside into the corner hole and the end hole of each short grey arm."
         "|Trykk en grå 3 x 5 L-bjelke til på de lange pinneendene på samme måte. Alle kortarmene peker ned. Skyv svarte pinner utenfra inn i hjørnehullet og endehullet i hver korte grå arm."
         "|Так же наденьте на длинные концы штифтов вторую серую угловую балку 3 x 5. Все короткие плечи смотрят вниз. Снаружи вставьте чёрные штифты в угловое и крайнее отверстия каждого короткого серого плеча."
         "|Drücke genauso einen zweiten grauen 3 x 5-Winkelbalken auf die langen Stiftenden. Alle kurzen Arme zeigen nach unten. Stecke von außen schwarze Stifte in das Eckloch und das Endloch jedes kurzen grauen Arms.",
         unit="tip", pull=[(1, (70, 0, 0)), ((2, 3), (130, 0, 0)), ((4, 5), (-70, 0, 0))], eye=(.45, -.4, 1)),
    step([p(32525, 71, d*40, -160, 200, "ZxY") for d in SIDES],
         "Hold the tip above the motor, the red arm to the front. Press a grey 11L beam on from each side. Counted from the top, holes 1 and 3 go onto the pins of the tip, holes 9 and 11 onto the hub pins."
         "|Hold tuppen over motoren, med den røde armen mot robotens forside. Trykk en grå 11L-bjelke på fra hver side. Talt ovenfra går hull 1 og 3 på pinnene i tuppen, hull 9 og 11 på pinnene i navet."
         "|Держите кончик над мотором красным плечом к передней стороне робота. С каждой стороны наденьте серую балку 11L. Считая сверху, отверстия 1 и 3 идут на штифты кончика, отверстия 9 и 11 на штифты ступицы."
         "|Halte die Spitze über den Motor, den roten Arm zur Vorderseite des Roboters. Drücke von jeder Seite einen grauen 11L-Balken auf. Von oben gezählt kommen Loch 1 und 3 auf die Stifte der Spitze, Loch 9 und 11 auf die Stifte der Nabe.",
         join=["tip"], pull=[("tip", (0, 0, 0)), (1, (90, 0, 0)), (2, (-90, 0, 0))]),

    step([], "Lead the cable of the medium motor below the EV3 to port A at the rear. Lead the cable of the large motor below the EV3 to port B."
         "|Før kabelen fra den mellomstore motoren under EV3-klossen til port A bak. Før kabelen fra den store motoren under EV3-klossen til port B."
         "|Проведите кабель среднего мотора под блоком EV3 к порту A сзади. Проведите кабель большого мотора под блоком EV3 к порту B."
         "|Führe das Kabel des mittleren Motors unter dem EV3 hindurch zu Anschluss A an der Rückseite. Führe das Kabel des großen Motors unter dem EV3 hindurch zu Anschluss B.",
         arrows=[cable(medium, ev3, "A", (-135, 130, 100), (-125, 30, 200), (-80, -40, 200), lift=45), cable(drive, ev3, "B", (40, 170, 90), (75, 80, 200), (25, -15, 235), lift=38)], eye=(-.25, -.3, 1)),
    step([], "Lead the cable of the tail motor down one side of the EV3 to port C, away from the tail. Plug the sensor into port 4 with a 25 cm cable."
         "|Før kabelen fra halemotoren ned langs den ene siden av EV3-klossen til port C, unna halen. Sett sensoren i port 4 med en kabel på 25 cm."
         "|Проведите кабель мотора хвоста вниз по одной стороне блока EV3 к порту C, подальше от хвоста. Подключите датчик к порту 4 кабелем 25 см."
         "|Führe das Kabel des Schwanzmotors an einer Seite des EV3 hinunter zu Anschluss C, weg vom Schwanz. Stecke den Sensor mit einem 25-cm-Kabel in Anschluss 4.",
         arrows=[cable(swing, ev3, "C", (60, -130, -40), (165, -70, 60), (120, -40, 190), out=25, lift=50), cable(sensor, ev3, "4", (100, -110, -130), (110, -50, -190), out=30, lift=45)],
         eye=(.8, -.55, .9), second=dict(eye=(.8, -.45, -1))),
]

build(__file__, "Three-axis Grabber", steps, "3 × 25 cm, 1 × 35 cm", [
    ("The robot stands on four fixed legs. It does not walk. The medium motor on port A moves the finger, the large motor of the gripper on port B the side jaw and the tail motor on port C the tail. The ultrasonic sensor is on port 4.",
     "Roboten står på fire faste bein. Den går ikke. Den mellomstore motoren på port A beveger fingeren, den store motoren i griperen på port B beveger sidekjeven, og halemotoren på port C beveger halen. Ultralydsensoren sitter på port 4.",
     "Робот стоит на четырёх неподвижных ногах. Он не ходит. Средний мотор в порту A двигает палец, большой мотор захвата в порту B двигает боковую губку, мотор хвоста в порту C двигает хвост. Ультразвуковой датчик подключён к порту 4.",
     "Der Roboter steht auf vier festen Beinen. Er läuft nicht. Der mittlere Motor an Anschluss A bewegt den Finger, der große Motor des Greifers an Anschluss B die Seitenbacke und der Schwanzmotor an Anschluss C den Schwanz. Der Ultraschallsensor ist an Anschluss 4."),
    ("Set all three motors by hand as in the drawing before each start. From there never go further than this. Finger: 8° up, 30° down. Side jaw: 15° closed, 60° open. Tail: 20° forward, 45° back.",
     "Still alle tre motorene for hånd som på tegningen før hver start. Gå aldri lenger enn dette derfra. Finger: 8° opp, 30° ned. Sidekjeve: 15° inn, 60° ut. Hale: 20° frem, 45° bakover.",
     "Перед каждым запуском поставьте все три мотора рукой, как на рисунке. От этого положения не заходите дальше. Палец: 8° вверх, 30° вниз. Боковая губка: 15° внутрь, 60° наружу. Хвост: 20° вперёд, 45° назад.",
     "Stelle vor jedem Start alle drei Motoren von Hand wie in der Zeichnung. Gehe von dort nie weiter als so. Finger: 8° nach oben, 30° nach unten. Seitenbacke: 15° zu, 60° auf. Schwanz: 20° nach vorn, 45° nach hinten."),
    ("A positive speed lifts the finger, opens the side jaw and swings the tail back. A negative speed does the opposite. The limits and directions are calculated, not tested, so try each motor slowly first.",
     "Positiv fart løfter fingeren, åpner sidekjeven og svinger halen bakover. Negativ fart gjør det motsatte. Grensene og retningene er regnet ut, ikke prøvd, så prøv hver motor sakte først.",
     "Положительная скорость поднимает палец, открывает боковую губку и отводит хвост назад. Отрицательная делает наоборот. Пределы и направления рассчитаны, но не проверены, поэтому сначала попробуйте каждый мотор медленно.",
     "Eine positive Geschwindigkeit hebt den Finger, öffnet die Seitenbacke und schwenkt den Schwanz nach hinten. Eine negative macht das Gegenteil. Die Grenzen und Richtungen sind gerechnet, nicht getestet. Probiere deshalb jeden Motor zuerst langsam."),
    ("The tail motor hangs above the screen. Look at the screen from low down at the side, or start the program from the computer.",
     "Halemotoren henger over skjermen. Se på skjermen lavt fra siden, eller start programmet fra datamaskinen.",
     "Мотор хвоста висит над экраном. Смотрите на экран сбоку с небольшой высоты или запускайте программу с компьютера.",
     "Der Schwanzmotor hängt über dem Display. Sieh flach von der Seite auf das Display oder starte das Programm vom Computer aus."),
    KIT,
    ("To change the battery, pull both halves of the gripper down off the four front pins of the EV3.",
     "For å bytte batteri trekker du begge halvdelene av griperen ned av de fire fremre pinnene på EV3-klossen.",
     "Чтобы заменить батарею, снимите обе половины захвата вниз с четырёх передних штифтов блока EV3.",
     "Zum Batteriewechsel ziehst du beide Hälften des Greifers nach unten von den vier vorderen Stiften des EV3.")],
      cover=(-.9, -.55, -1), front=(-.1, -.2, -1), back=(.18, -.22, 1), underside=(.25, 1, -.45))
