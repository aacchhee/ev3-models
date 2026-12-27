"""Geared Mantis, our own design. +Y down, -Z to the front (the end with ports 1 to 4), 20 LDU per stud."""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from assembly import basis
from ownguide import build, cable
from walkers import CABLES, KIT, SIDES, XY, XZ, fill, p, step


def out(d):
    """Long pin across the robot, short end towards the middle."""
    return "xyz" if d > 0 else "XyZ"


# The left arm axle stands half a tooth turned, so that the two 16-tooth gears mesh. The right one keys into the motor.
phase = radians(11.25)


def limb(d, pid, col, x, y, z, axis):
    a = 0 if d < 0 else -phase
    c, s = cos(a), sin(a)
    m = basis(axis)
    r = (*(c*i+s*j for i, j in zip(m[:3], m[6:])), *m[3:6],
         *(-s*i+c*j for i, j in zip(m[:3], m[6:])))
    return p(pid, col, 20*d+c*x+s*z, y, -120-s*x+c*z, r)


def large(d):
    return p(95658, 15, d*80, 0, 0, "XyZ")


support = (-120, -60, 0)
ev3 = p(95646, 15, 0, -220, 100)
sensor = p(95652, 15, -20, -380, -80)
medium = p(99455, 15, -20, -130, -120, "xzY")
steps = [
    step([large(d) for d in SIDES], fill(
         "You need sets 45544 and 45560 and {cables}. Put the battery into the EV3 now. Lay two large motors side by side, red hubs in front, grey ribs up. Left and right are seen from behind."
         "|Du trenger settene 45544 og 45560 og {cables}. Sett batteriet i EV3-klossen nå. Legg to store motorer ved siden av hverandre, de røde navene foran, de grå ribbene opp. Venstre og høyre er robotens egne sider, sett bakfra."
         "|Нужны наборы 45544 и 45560 и {cables}. Вставьте батарею в блок EV3 сейчас. Положите рядом два больших мотора красными ступицами вперёд, серыми рёбрами вверх. Левая и правая стороны указаны для самого робота, если смотреть сзади."
         "|Du brauchst die Sets 45544 und 45560 und {cables}. Setze die Batterien oder den Akku jetzt in den EV3 ein. Lege zwei große Motoren nebeneinander, rote Naben vorn, graue Rippen oben. Links und rechts sind die eigenen Seiten des Roboters, von hinten gesehen.",
         cables=CABLES["3x25+35"]), apart=60, eye=(.7, -.6, -1)),
    step([p(3707, 0, 110*d, 0, 0) for d in SIDES] + [p(3713, 71, 40*d, 0, 0, "Zyx") for d in SIDES],
         "Push an 8L axle from outside through the cross hole of each red hub until 1L sticks out on the inner side. Push a grey bush onto that short end, up to the hub."
         "|Skyv en 8L-aksel utenfra gjennom krysshullet i hvert røde nav til 1L stikker ut på innsiden. Skyv en grå bøssing på den korte enden, helt inn til navet."
         "|Снаружи проденьте ось 8L через крестовое отверстие каждой красной ступицы так, чтобы внутри торчало 1L. На этот короткий конец наденьте серую втулку вплотную к ступице."
         "|Schiebe von außen eine 8L-Achse durch das Kreuzloch jeder roten Nabe, bis innen 1L herausschaut. Stecke auf dieses kurze Ende eine graue Buchse, bis an die Nabe.",
         apart=60, pull=[(1, (190, 0, 0)), (2, (-190, 0, 0)), (3, (-60, 0, 0)), (4, (60, 0, 0))]),
    step([p(2780, 0, d*70, -60, 80) for d in SIDES] + [p(6558, 1, d*60, -60, 40, out(-d)) for d in SIDES],
         "Each grey rib has a round, a cross and a round hole. From the inner side push a black pin into the hole nearest the cable socket. Push a long blue pin into the hole nearest the hub, short end first."
         "|Hver grå ribbe har et rundt, et kryss- og et rundt hull. Skyv fra innsiden en svart pinne inn i hullet nærmest kabelkontakten. Skyv en lang blå pinne inn i hullet nærmest navet, med den korte enden først."
         "|В каждом сером ребре три отверстия: круглое, крестовое и круглое. С внутренней стороны вставьте чёрный штифт в отверстие ближе к разъёму. В отверстие ближе к ступице вставьте длинный синий штифт коротким концом."
         "|Jede graue Rippe hat ein rundes, ein Kreuz- und ein rundes Loch. Stecke von innen einen schwarzen Stift in das Loch am Kabelanschluss. Stecke in das Loch an der Nabe einen langen blauen Stift, das kurze Ende voran.",
         apart=60),
    step([p(32525, 71, d*60, -60, -20, XZ) for d in SIDES],
         "Press a grey 11L beam onto the inner side of each motor. Counted from the rear, hole 1 goes onto the black pin and hole 3 onto the blue pin. The beams stick out to the front."
         "|Trykk en grå 11L-bjelke på innsiden av hver motor. Talt bakfra går hull 1 på den svarte pinnen og hull 3 på den blå. Bjelkene stikker frem foran."
         "|На внутреннюю сторону каждого мотора наденьте серую балку 11L. Считая сзади, отверстие 1 идёт на чёрный штифт, отверстие 3 на синий. Балки выступают вперёд."
         "|Drücke an die Innenseite jedes Motors einen grauen 11L-Balken. Von hinten gezählt kommt Loch 1 auf den schwarzen Stift und Loch 3 auf den blauen. Die Balken stehen nach vorn über.",
         apart=120, pull=[(1, (-75, 0, 0)), (2, (75, 0, 0))]),
    step([p(2780, 0, d*50, -60, z) for d in SIDES for z in (-100, -80, -20, 20)],
         "Count the holes of both 11L beams from the front. Push black pins from the inner side into holes 2, 3, 6 and 8."
         "|Tell hullene i begge 11L-bjelkene forfra. Skyv svarte pinner fra innsiden inn i hull 2, 3, 6 og 8."
         "|Считайте отверстия обеих балок 11L спереди. С внутренней стороны вставьте чёрные штифты в отверстия 2, 3, 6 и 8."
         "|Zähle die Löcher beider 11L-Balken von vorn. Stecke von innen schwarze Stifte in Loch 2, 3, 6 und 8.",
         apart=60),
    step([p(6558, 1, d*60, -60, -40, out(d)) for d in SIDES] + [p(42003, 72, d*40, -60, z+20, "yzx") for d in SIDES for z in support],
         "From inside push a long blue pin, long end first, through hole 5 of each beam. Press three dark grey cross blocks onto each beam's pins, at holes 2 and 3, 5 and 6, 8 and 9. The cross holes point up in front."
         "|Skyv en lang blå pinne fra innsiden gjennom hull 5 i hver bjelke, med den lange enden først. Trykk tre mørkegrå kryssklosser på de indre pinneendene på hver bjelke, ved hull 2 og 3, 5 og 6, 8 og 9. Krysshullet i hver kloss er foran og peker opp."
         "|С внутренней стороны проденьте длинный синий штифт длинным концом вперёд через отверстие 5 каждой балки. На внутренние концы штифтов каждой балки наденьте три тёмно-серых крестовых блока, у отверстий 2 и 3, 5 и 6, 8 и 9. Крестовое отверстие каждого блока находится спереди и смотрит вверх."
         "|Schiebe von innen einen langen blauen Stift mit dem langen Ende voran durch Loch 5 jedes Balkens. Drücke auf die inneren Stiftenden jedes Balkens drei dunkelgraue Kreuzblöcke, bei Loch 2 und 3, 5 und 6, 8 und 9. Das Kreuzloch jedes Blocks ist vorn und zeigt nach oben.",
         apart=90, pull=[(1, (-70, 0, 0)), (2, (70, 0, 0)), ((3, 4, 5), (-115, 0, 0)), ((6, 7, 8), (115, 0, 0))]),
    step([p(43093, 1, d*40, -70, z, "yXz") for d in SIDES for z in support],
         "Push a blue axle pin from above into each of the six cross holes, axle end first."
         "|Skyv en blå akselpinne ovenfra inn i hvert av de seks krysshullene, med akselenden først."
         "|В каждое из шести крестовых отверстий вставьте сверху синий осевой штифт осевым концом."
         "|Stecke von oben in jedes der sechs Kreuzlöcher einen blauen Achsstift, das Achsende voran."),
    step([p(40490, 71, 0, -80, z, "Zyx") for z in support],
         "Join both sides with three grey 9L beams. Press each one from above onto two blue pins, with holes 3 and 7."
         "|Fest sidene sammen med tre grå 9L-bjelker. Trykk hver av dem ovenfra på to blå pinner, med hull 3 og 7."
         "|Соедините обе стороны тремя серыми балками 9L. Наденьте каждую сверху на два синих штифта отверстиями 3 и 7."
         "|Verbinde beide Seiten mit drei grauen 9L-Balken. Drücke jeden von oben mit Loch 3 und 7 auf zwei blaue Stifte."),
    step([p(6558, 1, x, -20, 220, "zxy") for x in (-100, -60, 60, 100)] + [p(32525, 71, 0, -20, 220, "yzx")],
         "Work at the rear, below the cable sockets. Each motor has a row of three holes there. Push a long blue pin into both outer holes of each row, short end first. Press a grey 11L beam across all four pins."
         "|Arbeid bak, under kabelkontaktene. Hver motor har en rad med tre hull der. Skyv en lang blå pinne inn i begge de ytterste hullene i hver rad, med den korte enden først. Trykk en grå 11L-bjelke på tvers over alle fire pinnene."
         "|Работайте сзади, под разъёмами. Там у каждого мотора ряд из трёх отверстий. В оба крайних отверстия каждого ряда вставьте длинный синий штифт коротким концом. На все четыре штифта наденьте поперёк серую балку 11L."
         "|Arbeite hinten, unter den Kabelanschlüssen. Dort hat jeder Motor eine Reihe mit drei Löchern. Stecke in beide äußeren Löcher jeder Reihe einen langen blauen Stift, das kurze Ende voran. Drücke quer über alle vier Stifte einen grauen 11L-Balken."),
    step([p(32526, 15, d*100, 60, 240, "XZY" if d > 0 else "xzY") for d in SIDES],
         "Press a white L beam onto each pair of pins, corner on the outer pin, end hole of the short arm on the inner pin. The long arms point down. These are the rear feet."
         "|Trykk en hvit L-bjelke på hvert par pinner, med hjørnehullet på den ytre pinnen og endehullet i kortarmen på den indre. Langarmene peker ned. Dette er bakføttene."
         "|На каждую пару штифтов наденьте белую угловую балку: угловое отверстие на наружный штифт, крайнее отверстие короткого плеча на внутренний. Длинные плечи смотрят вниз. Это задние ноги."
         "|Drücke auf jedes Stiftpaar einen weißen Winkelbalken, das Eckloch auf den äußeren Stift und das Endloch des kurzen Arms auf den inneren. Die langen Arme zeigen nach unten. Das sind die hinteren Füße."),
    step([p(32523, 71, d*80, -80, -40, XY) for d in SIDES] + [p(2780, 0, d*70, -100, -40) for d in SIDES] +
         [p(6536, 71, d*60, -100, -20, "yZX") for d in SIDES],
         "Front EV3 holders. Press an upright grey 3L beam with its bottom hole onto each long blue pin in front. From inside push a black pin into its top hole. Press a grey cross block on, cross hole up and to the rear."
         "|Så kommer de fremre festene til EV3-klossen. Trykk en loddrett grå 3L-bjelke med det nederste hullet på hver lange blå pinne som stikker ut foran. Skyv en svart pinne fra innsiden inn i det øverste hullet. Trykk en grå krysskloss på pinnen, med krysshullet opp og bakover."
         "|Теперь передние опоры для блока EV3. На каждый длинный синий штифт, который торчит спереди, наденьте вертикальную серую балку 3L нижним отверстием. В её верхнее отверстие вставьте с внутренней стороны чёрный штифт. Наденьте на штифт серый крестовой блок крестовым отверстием вверх и назад."
         "|Jetzt kommen die vorderen Halter für den EV3. Drücke auf jeden langen blauen Stift, der vorn herausschaut, einen aufrechten grauen 3L-Balken mit dem unteren Loch. Stecke von innen einen schwarzen Stift in sein oberes Loch. Drücke einen grauen Kreuzblock auf den Stift, das Kreuzloch nach oben und hinten.",
         pull=[(1, (90, 0, 0)), (2, (-90, 0, 0)), (3, (0, 0, 0)), (4, (0, 0, 0)), (5, (-42, 0, 0)), (6, (42, 0, 0))]),
    step([p(2780, 0, d*80, -100, 210, "zxy") for d in SIDES] + [p(6536, 71, d*60, -100, 220, "yxZ" if d > 0 else "yXz") for d in SIDES],
         "Now the rear holders. Push a black pin from behind into the middle hole above each cable socket. Press a grey cross block onto each pin, its cross hole up and to the inner side."
         "|Så kommer de bakre festene. Skyv en svart pinne bakfra inn i det midterste hullet over hver kabelkontakt. Trykk en grå krysskloss på hver pinne, med krysshullet opp og mot innsiden."
         "|Теперь задние опоры. Вставьте сзади чёрный штифт в среднее отверстие над каждым разъёмом. На каждый штифт наденьте серый крестовой блок крестовым отверстием вверх и внутрь."
         "|Jetzt kommen die hinteren Halter. Stecke von hinten in das mittlere Loch über jedem Kabelanschluss einen schwarzen Stift. Drücke auf jeden Stift einen grauen Kreuzblock, das Kreuzloch nach oben und innen."),
    step([p(43093, 1, d*60, -110, z, "yXz") for d in SIDES for z in (-20, 220)] + [p(32524, 71, 0, -120, z, "Zyx") for z in (-20, 220)],
         "Push a blue axle pin from above into each of the four cross holes, axle end first. Press a grey 7L beam across the front pair and one across the rear pair, with the end holes."
         "|Skyv en blå akselpinne ovenfra inn i hvert av de fire krysshullene, med akselenden først. Trykk en grå 7L-bjelke på tvers over det fremre paret og en over det bakre, med endehullene."
         "|В каждое из четырёх крестовых отверстий вставьте сверху синий осевой штифт осевым концом. На переднюю и на заднюю пару наденьте поперёк по серой балке 7L крайними отверстиями."
         "|Stecke von oben in jedes der vier Kreuzlöcher einen blauen Achsstift, das Achsende voran. Drücke quer auf das vordere und auf das hintere Paar je einen grauen 7L-Balken mit den Endlöchern."),
    step([p(2780, 0, d*40, -130, z, "yXz") for d in SIDES for z in (-20, 220)] + [p(3713, 71, 120*d, 0, 0, "Zyx") for d in SIDES],
         "Push a black pin from above into the second hole from each end of both 7L beams. They will carry the EV3. Push a grey bush onto each wheel axle, up to the red hub."
         "|Skyv en svart pinne ovenfra inn i det nest ytterste hullet i hver ende av begge 7L-bjelkene. De skal bære EV3-klossen. Skyv en grå bøssing på hver hjulaksel, helt inn til det røde navet."
         "|Вставьте сверху чёрный штифт во второе отверстие от каждого конца обеих балок 7L. Они будут держать блок EV3. На каждую колёсную ось наденьте серую втулку вплотную к красной ступице."
         "|Stecke von oben in das zweite Loch von jedem Ende beider 7L-Balken einen schwarzen Stift. Sie tragen später den EV3. Schiebe auf jede Radachse eine graue Buchse, bis an die rote Nabe.",
         pull=[(5, (190, 0, 0)), (6, (-190, 0, 0))]),
    step([p(56908, 71, 150*d, 0, 0, "Zyx" if d > 0 else "zyX") for d in SIDES] + [p(41897, 0, 150*d, 0, 0, "Zyx" if d > 0 else "zyX") for d in SIDES],
         "Press a tyre onto two rims on the table. It must sit in the groove all the way round."
         "|Trykk et dekk på to felger på bordet. Det skal ligge i sporet hele veien rundt."
         "|На столе наденьте шину на два диска. Она должна лежать в канавке по всему кругу."
         "|Drücke auf dem Tisch auf zwei Felgen je einen Reifen. Er muss ringsum in der Rille sitzen.",
         unit="wheels", eye=(.8, -.45, -.8), pull=[((1, 2), (0, 0, 0))], slide=[((3,), (120, 0, 0), [(150, -58, 0)]), ((4,), (-120, 0, 0), [(-150, -58, 0)])]),
    step([p(3713, 71, 180*d, 0, 0, "Zyx") for d in SIDES],
         "Push the wheels onto the axles, with the cross hole towards the robot. Push a grey bush onto each axle end."
         "|Skyv hjulene på akslene, med krysshullet mot roboten. Skyv en grå bøssing på hver akselende."
         "|Наденьте колёса на оси крестовым отверстием к роботу. На конец каждой оси наденьте серую втулку."
         "|Schiebe die Räder auf die Achsen, das Kreuzloch zum Roboter. Stecke auf jedes Achsende eine graue Buchse.",
         join=["wheels"], pull=[("wheels left", (130, 0, 0)), ("wheels right", (-130, 0, 0)), (1, (230, 0, 0)), (2, (-230, 0, 0))]),

    step([limb(d, 3706 if d < 0 else 32073, 0 if d < 0 else 71, 0, -90 if d < 0 else -80, 0, "yXz") for d in SIDES] +
         [limb(d, 94925, 71, 0, -100, 0, "xZy") for d in SIDES] + [limb(1, 3713, 71, 0, -120, 0, "xZy")],
         "Build two gear axles. Slide a grey 16-tooth gear onto a grey 5L axle and one onto a black 6L axle, so that 3L sticks out below each gear. Push a grey bush onto the top of the 5L axle, up to the gear."
         "|Bygg to tannhjulsaksler på bordet. Skyv et grått tannhjul med 16 tenner på en grå 5L-aksel og ett på en svart 6L-aksel, så 3L stikker ut under hvert tannhjul. Skyv en grå bøssing på toppen av 5L-akselen, helt inntil tannhjulet."
         "|Соберите на столе две оси с шестернями. Наденьте серую шестерню с 16 зубьями на серую ось 5L и ещё одну на чёрную ось 6L так, чтобы под каждой торчало 3L. Сверху на ось 5L наденьте серую втулку вплотную к шестерне."
         "|Baue auf dem Tisch zwei Achsen mit Zahnrad. Schiebe ein graues Zahnrad mit 16 Zähnen auf eine graue 5L-Achse und eins auf eine schwarze 6L-Achse, sodass unter jedem Zahnrad 3L herausschauen. Stecke oben auf die 5L-Achse eine graue Buchse, bis an das Zahnrad.",
         unit="gears", apart=30, eye=(.5, -.4, -1), pull=[((1, 2), (0, 0, 0)), ((3, 4), (0, -100, 0)), (5, (0, -140, 0))]),
    step([], "Put both axles from above into the front 9L beam. Counted from the robot's right side, the black 6L axle goes into hole 4 and the grey 5L axle into hole 6. The teeth must mesh."
         "|Sett begge akslene ovenfra ned i den fremste 9L-bjelken. Talt fra robotens høyre side går den svarte 6L-akselen i hull 4 og den grå 5L-akselen i hull 6. Tennene skal gripe inn i hverandre."
         "|Вставьте обе оси сверху в переднюю балку 9L. Считая от правой стороны робота, чёрная ось 6L идёт в отверстие 4, серая ось 5L в отверстие 6. Зубья должны войти в зацепление."
         "|Stecke beide Achsen von oben in den vordersten 9L-Balken. Von der rechten Seite des Roboters gezählt kommt die schwarze 6L-Achse in Loch 4 und die graue 5L-Achse in Loch 6. Die Zähne müssen ineinandergreifen.",
         join=["gears"], pull=[("gears", (0, -110, 0))], eye=(.35, -.7, -1)),
    step([limb(d, 32271, 71, 0, -60, 0, "xYZ" if d > 0 else "XyZ") for d in SIDES] + [limb(d, 2780, 0, 0, -50, z, "yXz") for d in SIDES for z in (-80, -100)] +
         [limb(d, 32525, 71, 0, -40, -180, "xyz") for d in SIDES],
         "Build two mirrored arms. Count the holes of a grey bent beam from the end of its long part. From below push black pins into holes 5 and 6. From below press on a grey 11L beam with its first two holes, pointing forward."
         "|Bygg to armer på bordet, speilvendt. Tell hullene i en grå bøyd bjelke fra enden av den lange delen. Skyv svarte pinner nedenfra inn i hull 5 og 6. Trykk en grå 11L-bjelke på dem nedenfra med de to første hullene, så den peker fremover."
         "|Соберите на столе две руки, зеркально. Считайте отверстия серой изогнутой балки от конца длинной части. Вставьте снизу чёрные штифты в отверстия 5 и 6. Наденьте на них снизу серую балку 11L двумя первыми отверстиями, чтобы она смотрела вперёд."
         "|Baue auf dem Tisch zwei Arme, spiegelbildlich. Zähle die Löcher eines grauen gebogenen Balkens vom Ende des langen Teils. Stecke von unten schwarze Stifte in Loch 5 und 6. Drücke von unten einen grauen 11L-Balken mit seinen ersten zwei Löchern darauf, sodass er nach vorn zeigt.",
         unit="arms", apart=40, eye=(.7, .55, -1)),
    step([limb(d, 32073, 71, 0, -20, z, "yXz") for d in SIDES for z in (-280, -240)] + [limb(d, 3713, 71, 0, -60, z, "xZy") for d in SIDES for z in (-280, -240)],
         "Push a grey 5L axle from below through holes 1 and 3 of each 11L beam, counted from the front. Push a grey bush onto the top of each axle, so that both ends are level."
         "|Skyv en grå 5L-aksel nedenfra gjennom hull 1 og 3 i hver 11L-bjelke, talt forfra. Skyv en grå bøssing på toppen av hver aksel, så begge endene er jevne."
         "|Проденьте снизу по серой оси 5L через отверстия 1 и 3 каждой балки 11L, считая спереди. Сверху на каждую ось наденьте серую втулку, чтобы торцы были вровень."
         "|Schiebe von unten je eine graue 5L-Achse durch Loch 1 und 3 jedes 11L-Balkens, von vorn gezählt. Stecke oben auf jede Achse eine graue Buchse, sodass beide Enden bündig sind.",
         unit="arms", apart=40, eye=(.7, -.45, -1)),
    step([limb(d, 3713, 71, 0, -20, z, "xZy") for d in SIDES for z in (-280, -240)],
         "Push a grey bush from below onto each of the four axles, up to the beam. 2L of each axle sticks out below. These are the claws."
         "|Skyv en grå bøssing nedenfra på hver av de fire akslene, helt inntil bjelken. 2L av hver aksel stikker ut under. Dette er klørne."
         "|Снизу на каждую из четырёх осей наденьте серую втулку вплотную к балке. Снизу от каждой оси торчит 2L. Это когти."
         "|Stecke von unten auf jede der vier Achsen eine graue Buchse, bis an den Balken. Unten schauen von jeder Achse 2L heraus. Das sind die Krallen.",
         unit="arms", apart=40, eye=(.7, .45, -1)),
    step([],
         "Hold the gears from above. Point the right arm straight ahead. From below press the cross hole of its long end onto the black axle, up to the 9L beam. Press the left arm onto the grey axle, it points out a little."
         "|Hold tannhjulene ovenfra. Rett den høyre armen rett frem. Trykk krysshullet i den lange enden nedenfra på den svarte akselen, helt inn til 9L-bjelken. Trykk den venstre armen på den grå akselen, den peker litt utover."
         "|Придерживайте шестерни сверху. Направьте правую руку прямо вперёд. Наденьте её снизу крестовым отверстием длинного конца на чёрную ось вплотную к балке 9L. Левую руку наденьте на серую ось, она смотрит немного наружу."
         "|Halte die Zahnräder von oben fest. Richte den rechten Arm gerade nach vorn. Drücke ihn von unten mit dem Kreuzloch am langen Ende auf die schwarze Achse, bis an den 9L-Balken. Drücke den linken Arm auf die graue Achse, er zeigt etwas nach außen.",
         join=["arms"], pull=[("arms", (0, 90, 0))], eye=(.35, -.35, -1)),
    step([limb(d, 3713, 71, 0, -40, 0, "xZy") for d in SIDES],
         "Does the left arm point out only a little, as drawn? If not, pull it off, lift its gear, turn it by one tooth and try again. Then push a grey bush from below onto both gear axles, up to the arms."
         "|Peker den venstre armen bare litt utover, som på tegningen? Hvis ikke, tar du den av, løfter tannhjulet dens, dreier det én tann og prøver igjen. Skyv så en grå bøssing nedenfra på begge tannhjulsakslene, helt inntil armene."
         "|Левая рука смотрит наружу только немного, как на рисунке? Если нет, снимите её, приподнимите её шестерню, поверните на один зуб и попробуйте снова. Затем снизу на обе оси с шестернями наденьте по серой втулке вплотную к рукам."
         "|Zeigt der linke Arm nur wenig nach außen, wie in der Zeichnung? Wenn nicht, zieh ihn ab, hebe sein Zahnrad an, drehe es um einen Zahn und versuche es noch einmal. Stecke dann von unten auf beide Zahnradachsen eine graue Buchse, bis an die Arme.",
         eye=(.75, .6, -1), second=dict(eye=(0, -1, -.3), show=[73, 74, 75, 76, *range(78, 99)], zoom=20,
                                      wrong=[((20, 0, -120), -22.5, (78, 80, 81, 84, 86, 87, 90, 91, 94, 95, 98))])),

    step([sensor, p(6558, 1, -20, -380, -100)] + [p(32140, 4, x, -320, -80, "ZxY") for x in (0, -40)],
         "Now the mast. Hold the ultrasonic sensor, eyes to the front. Push a long blue pin through the front hole of its foot. Press a red L beam onto each pin end with the end hole of its short arm, long arm down."
         "|Så kommer masten, på bordet. Hold ultralydsensoren med øynene fremover. Skyv en lang blå pinne gjennom det fremre hullet i foten. Trykk en rød L-bjelke på hver pinneende med endehullet i kortarmen, med langarmen ned."
         "|Теперь мачта, на столе. Держите ультразвуковой датчик глазами вперёд. Проденьте длинный синий штифт через переднее отверстие его основания. На каждый конец штифта наденьте красную угловую балку крайним отверстием короткого плеча, длинным плечом вниз."
         "|Jetzt kommt der Mast, auf dem Tisch. Halte den Ultraschallsensor mit den Augen nach vorn. Schiebe einen langen blauen Stift durch das vordere Loch seines Fußes. Drücke auf jedes Stiftende einen roten Winkelbalken mit dem Endloch des kurzen Arms, den langen Arm nach unten.",
         unit="eyes", pull=[(1, (0, 0, 0)), (2, (-85, 0, 0)), (3, (75, 0, 0)), (4, (-165, 0, 0))], eye=(-.45, .3, -1)),
    step([p(2780, 0, x, -340, -80) for x in (10, -50)],
         "Push a black pin from outside into each red beam, into the second hole from the bottom."
         "|Skyv en svart pinne utenfra inn i hver røde bjelke, i det nest nederste hullet."
         "|Снаружи вставьте в каждую красную балку по чёрному штифту, во второе отверстие снизу."
         "|Stecke von außen in jeden roten Balken einen schwarzen Stift, in das zweite Loch von unten.",
         unit="eyes", eye=(.35, -.3, 1)),
    step([medium] + [p(2780, 0, x, y, -80) for x in (10, -50) for y in (-160, -200)],
         "Hold the medium motor with the shaft down and the two ribs to the rear. From outside push black pins into both round holes of each rib. Plug the 35 cm cable into the socket now, the sensor will sit right above it."
         "|Hold den mellomstore motoren med akselen ned og de to ribbene bak. Skyv svarte pinner utenfra inn i begge de runde hullene i hver ribbe. Sett kabelen på 35 cm i kontakten nå, sensoren kommer rett over den."
         "|Держите средний мотор валом вниз, двумя рёбрами назад. Снаружи вставьте чёрные штифты в оба круглых отверстия каждого ребра. Вставьте кабель 35 см в разъём сейчас, датчик будет прямо над ним."
         "|Halte den mittleren Motor mit der Welle nach unten und den zwei Rippen nach hinten. Stecke von außen schwarze Stifte in beide runden Löcher jeder Rippe. Stecke das 35-cm-Kabel jetzt in den Anschluss, der Sensor sitzt später direkt darüber.",
         unit="mast", pull=[(1, (0, 0, 0))], arrows=[cable(medium, ev3, "A", out=90)[1::-1]]),
    step([p(32278, 15, -60, -240, -80, XY), p(2780, 0, -70, -100, -80), p(6558, 1, -80, -220, -80, "XyZ"), p(2780, 0, -70, -260, -80)],
         "Now the right post. Count the holes of a white 15L beam from the bottom. From outside push black pins into holes 1 and 9 and a long blue pin into hole 7, short end first."
         "|Så kommer den høyre stolpen. Tell hullene i en hvit 15L-bjelke nedenfra. Skyv utenfra svarte pinner inn i hull 1 og 9 og en lang blå pinne inn i hull 7, med den korte enden først."
         "|Теперь правая стойка. Считайте отверстия белой балки 15L снизу. Снаружи вставьте чёрные штифты в отверстия 1 и 9, а в отверстие 7 длинный синий штифт коротким концом."
         "|Jetzt kommt der rechte Pfosten. Zähle die Löcher eines weißen 15L-Balkens von unten. Stecke von außen schwarze Stifte in Loch 1 und 9 und einen langen blauen Stift in Loch 7, das kurze Ende voran.",
         unit="postR", eye=(-1, -.35, -.55)),
    step([p(6536, 71, -80, -100, -60, "yZX"), p(32523, 71, -80, -240, -80, XY)],
         "Press a grey cross block onto the bottom pin, its cross hole up and to the rear. Press a grey 3L beam onto the other two pins."
         "|Trykk en grå krysskloss på den nederste pinnen, med krysshullet opp og bakover. Trykk en grå 3L-bjelke på de to andre pinnene."
         "|На нижний штифт наденьте серый крестовой блок крестовым отверстием вверх и назад. На два других штифта наденьте серую балку 3L."
         "|Drücke auf den untersten Stift einen grauen Kreuzblock, das Kreuzloch nach oben und hinten. Drücke auf die zwei anderen Stifte einen grauen 3L-Balken.",
         unit="postR", eye=(-1, -.35, -.55)),
    step([p(32278, 15, 20, -240, -80, XY), p(2780, 0, 10, -100, -80), p(6536, 71, 0, -100, -60, "yZX")],
         "For the left post push a black pin into the bottom hole of a white 15L beam, this time from the inner side. Press a grey cross block onto it, its cross hole up and to the rear."
         "|Til den venstre stolpen skyver du en svart pinne inn i det nederste hullet i en hvit 15L-bjelke, denne gangen fra innsiden. Trykk en grå krysskloss på den, med krysshullet opp og bakover."
         "|Для левой стойки вставьте чёрный штифт в нижнее отверстие белой балки 15L, на этот раз с внутренней стороны. Наденьте на него серый крестовой блок крестовым отверстием вверх и назад."
         "|Stecke für den linken Pfosten einen schwarzen Stift in das unterste Loch eines weißen 15L-Balkens, diesmal von innen. Drücke darauf einen grauen Kreuzblock, das Kreuzloch nach oben und hinten.",
         unit="postL", eye=(-1, -.35, -.55)),
    step([], "Press the right post onto the two right pins of the motor, with holes 4 and 6 counted from the bottom."
         "|Trykk den høyre stolpen på de to høyre pinnene i motoren, med hull 4 og 6 talt nedenfra."
         "|Наденьте правую стойку на два правых штифта мотора отверстиями 4 и 6, считая снизу."
         "|Drücke den rechten Pfosten auf die zwei rechten Stifte des Motors, mit Loch 4 und 6 von unten gezählt.",
         unit="mast", join=["postR"], pull=[("postR", (-110, 0, 0))]),
    step([], "Hold the sensor above the motor, the eyes to the front. Push the pin of its right red beam into hole 13 of the right post, counted from the bottom. Lead the cable of the motor out to the front."
         "|Hold sensoren over motoren med øynene fremover. Skyv pinnen i den høyre røde bjelken inn i hull 13 i den høyre stolpen, talt nedenfra. Før kabelen til motoren ut foran."
         "|Держите датчик над мотором глазами вперёд. Вставьте штифт его правой красной балки в отверстие 13 правой стойки, считая снизу. Выведите кабель мотора вперёд."
         "|Halte den Sensor über den Motor, die Augen nach vorn. Stecke den Stift seines rechten roten Balkens in Loch 13 des rechten Pfostens, von unten gezählt. Führe das Kabel des Motors nach vorn heraus.",
         unit="mast", join=["eyes"], pull=[("eyes", (120, 0, 0))]),
    step([], "Press the left post onto the three left pins, with holes 4, 6 and 13 counted from the bottom."
         "|Trykk den venstre stolpen på de tre venstre pinnene, med hull 4, 6 og 13 talt nedenfra."
         "|Наденьте левую стойку на три левых штифта отверстиями 4, 6 и 13, считая снизу."
         "|Drücke den linken Pfosten auf die drei linken Stifte, mit Loch 4, 6 und 13 von unten gezählt.",
         unit="mast", join=["postL"], pull=[("postL", (110, 0, 0))]),
    step([p(3706, 0, -20, -380, -80)] + [p("32123a", 14, x, -380, -80, "Zyx") for x in (35, -75)],
         "Lock the mast. Push a black 6L axle through the top holes of both posts, the two red beams and the cross hole of the sensor. Push a yellow half bush onto each end."
         "|Lås masten. Skyv en svart 6L-aksel gjennom de øverste hullene i begge stolpene, de to røde bjelkene og krysshullet i sensoren. Skyv en gul halvbøssing på hver ende."
         "|Закрепите мачту. Проденьте чёрную ось 6L через верхние отверстия обеих стоек, две красные балки и крестовое отверстие датчика. На каждый конец наденьте жёлтую полувтулку."
         "|Sichere den Mast. Schiebe eine schwarze 6L-Achse durch die obersten Löcher beider Pfosten, die zwei roten Balken und das Kreuzloch des Sensors. Stecke auf jedes Ende eine gelbe Halbbuchse.",
         unit="mast", pull=[(1, (170, 0, 0)), (2, (250, 0, 0)), (3, (-70, 0, 0))], eye=(.75, -.4, 1)),
    step([p(43093, 1, x, -90, -60, "Yxz") for x in (0, -80)],
         "Back to the robot. Push two blue axle pins from above into the second 9L beam from the front, round end first. Use holes 1 and 5, counted from the robot's right side."
         "|Tilbake til roboten. Skyv to blå akselpinner ovenfra ned i den andre 9L-bjelken forfra, med den runde enden først. Bruk hull 1 og 5, talt fra robotens høyre side."
         "|Вернёмся к роботу. Во вторую спереди балку 9L вставьте сверху два синих осевых штифта круглым концом. Используйте отверстия 1 и 5, считая от правой стороны робота."
         "|Zurück zum Roboter. Stecke von oben zwei blaue Achsstifte mit dem runden Ende voran in den zweiten 9L-Balken von vorn. Nimm Loch 1 und 5, von der rechten Seite des Roboters gezählt.",
         eye=(-.5, -1.1, -.6), zoom=90),
    step([], "Lower the whole mast from above. The shaft of its motor goes onto the black axle, and both cross blocks go onto the two blue pins. Turn the arms a little until the black axle slides in."
         "|Senk hele masten ned ovenfra. Navet i motoren går på den svarte akselen, og begge kryssklossene går på de to blå pinnene. Drei litt på armene til den svarte akselen glir inn."
         "|Опустите сверху всю мачту. Вал её мотора идёт на чёрную ось, оба крестовых блока идут на два синих штифта. Немного поверните руки, пока чёрная ось не войдёт."
         "|Senke den ganzen Mast von oben ab. Die Welle seines Motors kommt auf die schwarze Achse, und beide Kreuzblöcke kommen auf die zwei blauen Stifte. Drehe die Arme ein wenig, bis die schwarze Achse hineingleitet.",
         join=["mast"], pull=[("mast", (0, -120, 0))], eye=(-.7, -.6, -1)),
    step([ev3],
         "Press the EV3 from above onto the four black pins, with ports 1–4 to the front."
         "|Trykk EV3-klossen ovenfra på de fire svarte pinnene, med portene 1–4 fremover."
         "|Наденьте сверху блок EV3 на четыре чёрных штифта портами 1–4 вперёд."
         "|Drücke den EV3 von oben auf die vier schwarzen Stifte, die Anschlüsse 1–4 nach vorn.",
         pull=[(1, (0, -110, 0))]),
    step([p(2780, 0, -90, -220, z) for z in (20, 60)] + [p(40490, 71, -100, -220, -20, XZ)],
         "On the EV3's right push black pins into holes 1 and 3 of the front top row. Press a grey 9L beam onto these and the long blue mast pin, holes 2, 7 and 9 from the front. The mast cannot tip now."
         "|På høyre side av EV3-klossen skyver du svarte pinner inn i hull 1 og 3 i den øverste raden foran. Trykk en grå 9L-bjelke på dem og på den lange blå pinnen i masten, med hull 2, 7 og 9 talt forfra. Nå kan ikke masten vippe."
         "|С правой стороны блока EV3 вставьте чёрные штифты в отверстия 1 и 3 верхнего переднего ряда. Наденьте на них и на длинный синий штифт мачты серую балку 9L отверстиями 2, 7 и 9, считая спереди. Теперь мачта не качается."
         "|Stecke an der rechten Seite des EV3 schwarze Stifte in Loch 1 und 3 der oberen Reihe vorn. Drücke einen grauen 9L-Balken darauf und auf den langen blauen Stift des Mastes, mit Loch 2, 7 und 9 von vorn gezählt. Jetzt kann der Mast nicht kippen."),
    step([], "Connect the large motors at the rear, each with a 25 cm cable. The left motor goes to port B, the right one to port C."
         "|Koble til de store motorene bak, hver med en kabel på 25 cm. Den venstre motoren går til port B, den høyre til port C."
         "|Подключите сзади большие моторы, каждый кабелем 25 см. Левый мотор ведёт в порт B, правый в порт C."
         "|Schließe hinten die großen Motoren an, jeden mit einem 25-cm-Kabel. Der linke Motor kommt an Anschluss B, der rechte an Anschluss C.",
         arrows=[cable(large(d), ev3, port, (d*20, -60, 300), (-d*100, -200, 275), out=30, lift=50) for d, port in zip(SIDES, "BC")], eye=(.2, -.45, 1)),
    step([], "Lead the cable of the medium motor along the right side to port A. Plug the sensor into port 4 with a 25 cm cable. Before each start point the right arm straight ahead by hand."
         "|Før kabelen fra den mellomstore motoren langs høyre side til port A. Sett sensoren i port 4 med en kabel på 25 cm. Rett den høyre armen rett frem for hånd før hver start."
         "|Проведите кабель среднего мотора вдоль правой стороны к порту A. Подключите датчик к порту 4 кабелем 25 см. Перед каждым запуском направьте рукой правую руку робота прямо вперёд."
         "|Führe das Kabel des mittleren Motors an der rechten Seite entlang zu Anschluss A. Stecke den Sensor mit einem 25-cm-Kabel in Anschluss 4. Richte vor jedem Start den rechten Arm von Hand gerade nach vorn.",
         arrows=[cable(medium, ev3, "A", (-40, -325, -185), (-135, -270, -120), (-135, -245, 120), (-120, -262, 240), out=28, lift=45), cable(sensor, ev3, "4", (55, -340, 0), (85, -285, -40), out=30, lift=40)],
         eye=(-.9, -.75, .75), second=dict(eye=(.75, -.5, -1))),
]

build(__file__, "Geared Mantis", steps, "3 × 25 cm, 1 × 35 cm", [
    ("The large motors on ports B (left) and C (right) drive the two wheels. A positive speed drives forward, arms first. The ultrasonic sensor is on port 4.",
     "De store motorene på port B (venstre) og C (høyre) driver de to hjulene. Positiv fart kjører fremover, med armene først. Ultralydsensoren sitter på port 4.",
     "Большие моторы в портах B (левый) и C (правый) вращают два колеса. При положительной скорости робот едет вперёд, руками вперёд. Ультразвуковой датчик подключён к порту 4.",
     "Die großen Motoren an den Anschlüssen B (links) und C (rechts) treiben die zwei Räder an. Eine positive Geschwindigkeit fährt vorwärts, die Arme voran. Der Ultraschallsensor ist an Anschluss 4."),
    ("The medium motor on port A opens and closes the arms. Point the right arm, the one on the black axle, straight ahead by hand before each start. From there open the arms by at most 10° and close them by at most 5°. A negative speed opens them, a positive speed closes them. Further on the arms jam and the program waits.",
     "Den mellomstore motoren på port A åpner og lukker armene. Rett den høyre armen, den på den svarte akselen, rett frem for hånd før hver start. Åpne armene derfra høyst 10° og lukk dem høyst 5°. Negativ fart åpner dem, positiv fart lukker dem. Går de lenger, setter de seg fast, og programmet blir stående og vente.",
     "Средний мотор в порту A раскрывает и смыкает руки. Перед каждым запуском направьте правую руку, ту, что на чёрной оси, прямо вперёд. От этого положения раскрывайте руки не больше чем на 10° и смыкайте не больше чем на 5°. Отрицательная скорость раскрывает их, положительная смыкает. Дальше руки упрутся, и программа будет ждать.",
     "Der mittlere Motor an Anschluss A öffnet und schließt die Arme. Richte vor jedem Start den rechten Arm, den auf der schwarzen Achse, von Hand gerade nach vorn. Öffne die Arme von dort höchstens 10° und schließe sie höchstens 5°. Eine negative Geschwindigkeit öffnet sie, eine positive schließt sie. Weiter klemmen die Arme, und das Programm wartet."),
    ("Drive at speed 50 or slower. A hard stop from a higher speed can make the robot nod forward onto its arms. This is calculated, not tested.",
     "Kjør med fart 50 eller mindre. En brå stopp fra høyere fart kan få roboten til å vippe fremover på armene. Dette er regnet ut, ikke prøvd.",
     "Задавайте для B и C скорость не больше 50. При резкой остановке с большей скорости робот может клюнуть вперёд и опереться на руки. Это расчёт, а не испытание.",
     "Fahre höchstens mit Geschwindigkeit 50. Bei einem harten Stopp aus höherer Geschwindigkeit kann der Roboter nach vorn auf die Arme nicken. Das ist gerechnet, nicht getestet."),
    KIT,
    ("To change the battery, take off the grey 9L beam on the right side and pull the EV3 straight up.",
     "For å bytte batteri tar du av den grå 9L-bjelken på høyre side og trekker EV3-klossen rett opp.",
     "Чтобы заменить батарею, снимите серую балку 9L с правой стороны и поднимите блок EV3 прямо вверх.",
     "Zum Batteriewechsel nimmst du den grauen 9L-Balken an der rechten Seite ab und ziehst den EV3 gerade nach oben.")],
      cover=(.87, -.46, -1), front=(.16, -.24, -1), back=(-.76, -.4, 1), underside=(.45, 1, -.37))
