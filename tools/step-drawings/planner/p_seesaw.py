import re
from planlib import *
p=Plan('seesaw'); s=p.s
R=lambda a,b:list(range(a,b+1))
p.c("First rider: the body","Første figur: kroppen","Первая фигурка: туловище","Erste Figur: der Körper")
s(R(3,9),
 ("Push four long blue pins into the long arm of a grey bent beam: holes 2, 4, 6 and 7 from the end.","Skyv fire lange blå pinner inn i den lange armen på en grå, bøyd bjelke: hull 2, 4, 6 og 7 fra enden.","В длинное плечо серой изогнутой балки вставьте четыре длинных синих штифта: в отверстия 2, 4, 6 и 7 от конца.","Stecke vier lange blaue Stifte in den langen Arm eines grauen geknickten Balkens: Löcher 2, 4, 6 und 7 vom Ende."),
 ("Push two more into the short arm, in the two holes nearest the bend.","Skyv to til inn i den korte armen, i de to hullene nærmest bøyen.","Ещё два вставьте в короткое плечо, в два отверстия у изгиба.","Stecke zwei weitere in den kurzen Arm, in die zwei Löcher an der Biegung."),unit='G',page=2)
s([1,2],
 ("Hold a large motor with the cable socket up.","Hold en stor motor med kabelkontakten opp.","Держите большой мотор разъёмом для кабеля вверх.","Halte einen großen Motor mit der Kabelbuchse nach oben."),
 ("Push the two upper pins through the two holes in the front edge of the motor neck.","Skyv de to øverste pinnene gjennom de to hullene i forkanten av motorhalsen.","Проденьте два верхних штифта в два отверстия на переднем крае узкой части мотора.","Schiebe die zwei oberen Stifte durch die zwei Löcher an der Vorderkante des Motorhalses."),
 ("The short arm of the beam points forwards.","Den korte armen på bjelken peker framover.","Короткое плечо балки смотрит вперёд.","Der kurze Arm des Balkens zeigt nach vorn."),join='G',page=2)
s([10,11],
 ("Push the white bent beam onto the two lower motor pins, short arm up. Its long arm points backwards.","Skyv den hvite, bøyde bjelken inn på de to nederste motorpinnene, med den korte armen opp. Den lange armen peker bakover.","Наденьте белую изогнутую балку коротким плечом вверх на два нижних штифта у мотора. Длинное плечо смотрит назад.","Schiebe den weißen geknickten Balken mit dem kurzen Arm nach oben auf die zwei unteren Stifte am Motor. Der lange Arm zeigt nach hinten."),
 ("Push the white 15-hole beam onto the other two pins with its third and fourth holes. The long end points forwards.","Skyv den hvite bjelken med 15 hull inn på de to andre pinnene med hull 3 og 4. Den lange enden peker framover.","Белую балку на 15 отверстий наденьте отверстиями 3 и 4 на два других штифта. Длинный конец смотрит вперёд.","Schiebe den weißen 15-Loch-Balken mit den Löchern 3 und 4 auf die anderen zwei Stifte. Das lange Ende zeigt nach vorn."),page=2)
s([12],
 ("Push the second grey bent beam onto all six pins.","Skyv den andre grå, bøyde bjelken inn på alle de seks pinnene.","Наденьте вторую серую изогнутую балку на все шесть штифтов.","Schiebe den zweiten grauen geknickten Balken auf alle sechs Stifte."),
 ("Press everything together until there are no gaps.","Trykk alt sammen til det ikke er noen mellomrom.","Прижмите всё друг к другу, чтобы не осталось щелей.","Drücke alles zusammen, bis keine Lücken mehr da sind."),page=3)
s([13,14,20,21],
 ("On each side of the motor, near the cable socket, there are three holes in a row.","På hver side av motoren, nær kabelkontakten, er det tre hull på rad.","С каждой стороны мотора, недалеко от разъёма, есть три отверстия в ряд.","Auf jeder Seite des Motors, nahe der Kabelbuchse, sind drei Löcher in einer Reihe."),
 ("Push a black pin into the top and the bottom one.","Skyv en svart pinne inn i det øverste og det nederste.","В верхнее и нижнее вставьте по чёрному штифту.","Stecke in das obere und das untere je einen schwarzen Stift."),page=3)
s([15,16,17,22,23,24],
 ("Press a grey 9-hole beam onto the two black pins on each side, with its first and third holes from the top.","Trykk en grå bjelke med 9 hull på de to svarte pinnene på hver side, med hull 1 og 3 ovenfra.","С каждой стороны наденьте на два чёрных штифта серую балку на 9 отверстий: отверстиями 1 и 3 сверху.","Drücke auf jeder Seite einen grauen 9-Loch-Balken auf die zwei schwarzen Stifte, mit den Löchern 1 und 3 von oben."),
 ("Push a grey pin into the fourth and the seventh hole of each beam, from the outside.","Skyv en grå pinne inn i hull 4 og hull 7 på hver bjelke, utenfra.","В отверстия 4 и 7 каждой балки вставьте снаружи по серому штифту.","Stecke in Loch 4 und Loch 7 jedes Balkens von außen je einen grauen Stift."),page=3)
p.c("First rider: the legs","Første figur: beina","Первая фигурка: ноги","Erste Figur: die Beine")
s([18,19,25,26],
 ("Push a blue axle pin into the centre of the red hub on each side, cross end first.","Skyv en blå akselpinne inn i midten av det røde navet på hver side, med kryssenden først.","С каждой стороны вставьте в центр красной ступицы синий штифт с осью, крестовым концом внутрь.","Stecke auf jeder Seite einen blauen Achsstift in die Mitte der roten Nabe, mit dem Kreuzende voran."),
 ("Turn the hubs until one round hole points forwards.","Vri navet til ett rundt hull peker framover.","Поверните ступицы так, чтобы одно круглое отверстие смотрело вперёд.","Drehe die Naben, bis ein rundes Loch nach vorn zeigt."),
 ("Push a long blue pin into that hole, on both sides.","Skyv en lang blå pinne inn i det hullet, på begge sider.","Вставьте в это отверстие длинный синий штифт, с обеих сторон.","Stecke in dieses Loch einen langen blauen Stift, auf beiden Seiten."),page=3)
s([27,29,31,37,39,41],
 ("Push a black pin into the fifth hole of a grey 7-hole beam.","Skyv en svart pinne inn i hull 5 på en grå bjelke med 7 hull.","В пятое отверстие серой балки на 7 отверстий вставьте чёрный штифт.","Stecke einen schwarzen Stift in Loch 5 eines grauen 7-Loch-Balkens."),
 ("Push a grey pin into the seventh hole, from the same side.","Skyv en grå pinne inn i hull 7, fra samme side.","В седьмое отверстие вставьте с той же стороны серый штифт.","Stecke von derselben Seite einen grauen Stift in Loch 7."),
 ("Make two of these.","Lag to slike.","Соберите две такие детали.","Baue das zweimal."),unit='L',draw=[27,29,31],page=4)
s([],
 ("Push a beam onto the two blue pins of the hub on each side, with its first two holes.","Skyv en bjelke inn på de to blå pinnene i navet på hver side, med de to første hullene.","С каждой стороны наденьте балку двумя первыми отверстиями на два синих штифта ступицы.","Schiebe auf jeder Seite einen Balken mit den ersten zwei Löchern auf die zwei blauen Stifte der Nabe."),
 ("The black and the grey pin point outwards.","Den svarte og den grå pinnen peker utover.","Чёрный и серый штифты смотрят наружу.","Der schwarze und der graue Stift zeigen nach außen."),join='L',pull=[[[27,29,31],[-70,0,0]],[[37,39,41],[70,0,0]]],page=4)
s([28,30,38,40],
 ("Put the first hole of a 7-hole beam on the lower grey pin of the back beam.","Sett det første hullet på en bjelke med 7 hull på den nederste grå pinnen på ryggbjelken.","Наденьте балку на 7 отверстий первым отверстием на нижний серый штифт задней балки.","Stecke einen 7-Loch-Balken mit dem ersten Loch auf den unteren grauen Stift des hinteren Balkens."),
 ("Push a grey pin into its last hole, from the outside.","Skyv en grå pinne inn i det siste hullet, utenfra.","В последнее отверстие вставьте снаружи серый штифт.","Stecke von außen einen grauen Stift in das letzte Loch."),
 ("Do the same on the other side.","Gjør det samme på den andre siden.","С другой стороны сделайте так же.","Mache es auf der anderen Seite genauso."),page=4)
s([32,33,34,35,36,42,43,44,45,46],
 ("Push black pins into holes 1, 2, 4 and 7 of a 7-hole beam, all from the same side.","Skyv svarte pinner inn i hull 1, 2, 4 og 7 på en bjelke med 7 hull, alle fra samme side.","В отверстия 1, 2, 4 и 7 балки на 7 отверстий вставьте чёрные штифты, все с одной стороны.","Stecke schwarze Stifte in die Löcher 1, 2, 4 und 7 eines 7-Loch-Balkens, alle von derselben Seite."),
 ("Make two of these.","Lag to slike.","Соберите две такие детали.","Baue das zweimal."),unit='U',draw=R(32,36),page=4)
s([],
 ("Hang one beam on each side: its third hole goes on the grey pin of the lower beam.","Heng en bjelke på hver side: det tredje hullet går på den grå pinnen på den nederste bjelken.","Повесьте с каждой стороны по балке: третье отверстие садится на серый штифт нижней балки.","Hänge auf jeder Seite einen Balken ein: Das dritte Loch kommt auf den grauen Stift des unteren Balkens."),
 ("The end with two pins side by side is at the top. All black pins point outwards.","Enden med to pinner ved siden av hverandre er øverst. Alle de svarte pinnene peker utover.","Конец с двумя штифтами рядом находится сверху. Все чёрные штифты смотрят наружу.","Das Ende mit zwei Stiften nebeneinander ist oben. Alle schwarzen Stifte zeigen nach außen."),join='U',page=4)
s([47,53],
 ("Press a 5-hole beam onto the lower beam on each side, onto the long blue pin and the black pin.","Trykk en bjelke med 5 hull på den nederste bjelken på hver side, på den lange blå pinnen og den svarte pinnen.","С каждой стороны наденьте на нижнюю балку балку на 5 отверстий: на длинный синий и чёрный штифты.","Drücke auf jeder Seite einen 5-Loch-Balken auf den unteren Balken, auf den langen blauen und den schwarzen Stift."),
 ("Holes 2 and 5 go on the pins. The back ends of the two beams are level.","Hull 2 og 5 går på pinnene. Bakendene på de to bjelkene ligger likt.","На штифты садятся отверстия 2 и 5. Задние концы обеих балок на одном уровне.","Auf die Stifte kommen die Löcher 2 und 5. Die hinteren Enden beider Balken liegen auf gleicher Höhe."),page=5)
s([48,54],
 ("Fit a 3-hole beam as a knee on each side.","Sett på en bjelke med 3 hull som kne på hver side.","С каждой стороны поставьте балку на 3 отверстия: это колено.","Setze auf jeder Seite einen 3-Loch-Balken als Knie an."),
 ("Its top hole goes on the grey pin of the upper beam, the other two on the two upper black pins.","Det øverste hullet går på den grå pinnen på den øverste bjelken, de to andre på de to øverste svarte pinnene.","Верхнее отверстие садится на серый штифт верхней балки, два других на два верхних чёрных штифта.","Das obere Loch kommt auf den grauen Stift des oberen Balkens, die anderen zwei auf die zwei oberen schwarzen Stifte."),page=5)
s([49,50,51,52,55,56,57,58],
 ("Push two black pins into the short arm of an L-beam: into the corner hole and the end hole.","Skyv to svarte pinner inn i den korte armen på en L-bjelke: i hjørnehullet og i endehullet.","В короткое плечо Г-образной балки вставьте два чёрных штифта: в угловое и крайнее отверстия.","Stecke zwei schwarze Stifte in den kurzen Arm eines L-Balkens: in das Eckloch und das Endloch."),
 ("Press a 3-hole beam onto the pins.","Trykk en bjelke med 3 hull på pinnene.","Наденьте на штифты балку на 3 отверстия.","Drücke einen 3-Loch-Balken auf die Stifte."),
 ("Build the second foot as a mirror image.","Bygg den andre foten speilvendt.","Вторую ступню соберите зеркально.","Baue den zweiten Fuß spiegelverkehrt."),unit='F',page=5)
s([],
 ("Press a foot onto the two free black pins of each leg.","Trykk en fot på de to ledige svarte pinnene på hvert bein.","Наденьте на два свободных чёрных штифта каждой ноги по ступне.","Drücke auf die zwei freien schwarzen Stifte jedes Beins einen Fuß."),
 ("The toes point forwards. The 3-hole beams are on the inside.","Tærne peker framover. Bjelkene med 3 hull er på innsiden.","Носки смотрят вперёд. Балки на 3 отверстия находятся с внутренней стороны.","Die Zehen zeigen nach vorn. Die 3-Loch-Balken sind innen."),join='F',page=5)
p.c("First rider: handle and arms","Første figur: håndtak og armer","Первая фигурка: ручка и руки","Erste Figur: Griff und Arme")
s([59,60],
 ("Push a long blue pin through holes 6 and 8 of the white beam, counted from the motor end.","Skyv en lang blå pinne gjennom hull 6 og hull 8 på den hvite bjelken, talt fra motorenden.","Проденьте по длинному синему штифту через отверстия 6 и 8 белой балки, считая от конца у мотора.","Stecke je einen langen blauen Stift durch die Löcher 6 und 8 des weißen Balkens, vom Ende am Motor gezählt."),
 ("Both ends stick out equally far.","Begge endene stikker like langt ut.","Концы выступают с обеих сторон одинаково.","Beide Enden stehen gleich weit heraus."),page=6)
s([61,62],
 ("Press an L-beam onto the two pins on each side.","Trykk en L-bjelke på de to pinnene på hver side.","С каждой стороны наденьте на два штифта Г-образную балку.","Drücke auf jeder Seite einen L-Balken auf die zwei Stifte."),
 ("The long arm stands up, on the side of the motor.","Den lange armen står opp, på siden mot motoren.","Длинное плечо стоит вертикально, со стороны мотора.","Der lange Arm steht nach oben, auf der Seite des Motors."),page=6)
s([63,64],
 ("Hold a grey bush between the two top holes.","Hold en grå bøssing mellom de to øverste hullene.","Держите серую втулку между двумя верхними отверстиями.","Halte eine graue Buchse zwischen die zwei obersten Löcher."),
 ("Push a 5L axle through both beams and the bush. Both ends stick out equally far.","Skyv en 5L-aksling gjennom begge bjelkene og bøssingen. Begge endene stikker like langt ut.","Проденьте ось 5L через обе балки и втулку. Концы выступают одинаково.","Schiebe eine 5L-Achse durch beide Balken und die Buchse. Beide Enden stehen gleich weit heraus."),page=6)
s([65,66,70,71],
 ("Push a red joiner onto each end of the axle.","Skyv et rødt mellomstykke på hver ende av akslingen.","На каждый конец оси наденьте красный соединитель.","Stecke auf jedes Ende der Achse einen roten Verbinder."),
 ("Push a blue axle pin into each joiner, cross end first.","Skyv en blå akselpinne inn i hvert mellomstykke, med kryssenden først.","В каждый соединитель вставьте синий штифт с осью, крестовым концом внутрь.","Stecke in jeden Verbinder einen blauen Achsstift, mit dem Kreuzende voran."),page=7)
s([67,68,69,72,73,74],
 ("Push the cross end of a tan axle pin into the cross hole of a small L-beam.","Skyv kryssenden av en beige akselpinne inn i krysshullet på en liten L-bjelke.","В крестовое отверстие маленькой Г-образной балки вставьте бежевый штифт с осью, крестовым концом внутрь.","Stecke das Kreuzende eines beigen Achsstifts in das Kreuzloch eines kleinen L-Balkens."),
 ("Push the end hole of a 7-hole beam onto the round end of the pin.","Skyv endehullet på en bjelke med 7 hull inn på den runde enden av pinnen.","На круглый конец штифта наденьте крайним отверстием балку на 7 отверстий.","Schiebe einen 7-Loch-Balken mit dem Endloch auf das runde Ende des Stifts."),
 ("Build the second arm as a mirror image.","Bygg den andre armen speilvendt.","Вторую руку соберите зеркально.","Baue den zweiten Arm spiegelverkehrt."),unit='A',page=7)
s([],
 ("Push both feet down about 1 cm, or the knees are in the way.","Skyv begge føttene omtrent 1 cm ned, ellers står knærne i veien.","Опустите обе ступни примерно на 1 см, иначе колени помешают.","Drücke beide Füße etwa 1 cm nach unten, sonst sind die Knie im Weg."),
 ("Put the free end of each long beam on the upper grey pin and the small L-beam on the blue pin of the handle.","Sett den frie enden av hver lange bjelke på den øverste grå pinnen og den lille L-bjelken på den blå pinnen på håndtaket.","Свободный конец каждой длинной балки наденьте на верхний серый штифт, а маленькую Г-образную балку на синий штифт ручки.","Stecke das freie Ende jedes langen Balkens auf den oberen grauen Stift und den kleinen L-Balken auf den blauen Stift am Griff."),
 ("Does an arm only fit when you bend it? Move the upper grey pin one hole down, on both sides.","Går en arm bare på når du bøyer den? Flytt den øverste grå pinnen ett hull ned, på begge sider.","Рука надевается, только если её согнуть? Переставьте верхний серый штифт на одно отверстие ниже, с обеих сторон.","Passt ein Arm nur, wenn du ihn biegst? Setze den oberen grauen Stift ein Loch tiefer, auf beiden Seiten."),join='A',page=7)
p.c("Second rider","Andre figur","Вторая фигурка","Zweite Figur")
s(R(75,148),
 ("Build a second rider in exactly the same way, steps 1 to 21.","Bygg en figur til på nøyaktig samme måte, trinn 1 til 21.","Соберите вторую фигурку точно так же, шаги 1–21.","Baue eine zweite Figur genau gleich, Schritte 1 bis 21."),
 ("Did you move the upper grey pins on the first rider? Move them here too.","Flyttet du de øverste grå pinnene på den første figuren? Gjør det her også.","Переставили верхние серые штифты на первой фигурке? Сделайте так и здесь.","Hast du bei der ersten Figur die oberen grauen Stifte versetzt? Mache es hier auch."),unit='R',pull=[[R(75,148),[0,0,0]]],page=8)
p.c("The long beam","Den lange bjelken","Длинная балка","Der lange Balken")
s([150,152,153,154,155,157,159,160,161,162],
 ("Push four long blue pins into a grey 5-hole beam: into holes 1, 2, 3 and 5.","Skyv fire lange blå pinner inn i en grå bjelke med 5 hull: i hull 1, 2, 3 og 5.","В серую балку на 5 отверстий вставьте четыре длинных синих штифта: в отверстия 1, 2, 3 и 5.","Stecke vier lange blaue Stifte in einen grauen 5-Loch-Balken: in die Löcher 1, 2, 3 und 5."),
 ("Make two of these.","Lag to slike.","Соберите две такие детали.","Baue das zweimal."),unit='C',draw=[150,152,153,154,155],page=9)
s([149],
 ("Push a white 15-hole beam onto two pins of each grey beam: hole 1 on the third pin, hole 3 on the last pin.","Skyv en hvit bjelke med 15 hull inn på to pinner på hver grå bjelke: hull 1 på den tredje pinnen, hull 3 på den siste.","Наденьте белую балку на 15 отверстий на два штифта каждой серой балки: отверстие 1 на третий штифт, отверстие 3 на последний.","Schiebe einen weißen 15-Loch-Balken auf zwei Stifte jedes grauen Balkens: Loch 1 auf den dritten Stift, Loch 3 auf den letzten."),
 ("Two pins stay free beyond each end.","To pinner står fri utenfor hver ende.","За каждым концом остаются два свободных штифта.","An jedem Ende bleiben zwei Stifte frei."),unit='C',page=9)
C,RR=list(p.units['C']),list(p.units['R'])
s([],
 ("Turn the two riders to face each other, white beams in one line.","Snu de to figurene mot hverandre, med de hvite bjelkene på én linje.","Поставьте фигурки лицом друг к другу, белые балки на одной линии.","Drehe die zwei Figuren zueinander, die weißen Balken in einer Linie."),
 ("Push the free pins into the last two holes of each rider's beam.","Skyv de ledige pinnene inn i de to siste hullene på bjelken til hver figur.","Вставьте свободные штифты в два последних отверстия балки каждой фигурки.","Stecke die freien Stifte in die letzten zwei Löcher am Balken jeder Figur."),join='C R',pull=[[C,[-90,0,0]],[RR,[0,0,0]]],page=9)
s([151,158],
 ("Press a grey 5-hole beam onto the pin ends of each joint.","Trykk en grå bjelke med 5 hull på pinneendene i hver skjøt.","На концы штифтов каждого стыка наденьте серую балку на 5 отверстий.","Drücke an jeder Verbindungsstelle einen grauen 5-Loch-Balken auf die Stiftenden."),page=9)
s([156,163],
 ("Push a 5L axle through the free hole of each joint.","Skyv en 5L-aksling gjennom det ledige hullet i hver skjøt.","Через свободное отверстие каждого стыка проденьте ось 5L.","Schiebe durch das freie Loch jeder Verbindungsstelle eine 5L-Achse."),
 ("Both ends stick out equally far.","Begge endene stikker like langt ut.","Концы выступают с обеих сторон одинаково.","Beide Enden stehen gleich weit heraus."),page=9)
p.c("The EV3","EV3-klossen","Блок EV3","Der EV3")
s([164,165,166,167,169,170,171,172],
 ("Push a long blue pin into the round hole of a black corner connector. Two thirds of it stick out.","Skyv en lang blå pinne inn i det runde hullet på en svart hjørnekobling. To tredeler av den stikker ut.","В круглое отверстие чёрного углового соединителя вставьте длинный синий штифт. Две трети штифта выступают.","Stecke einen langen blauen Stift in das runde Loch eines schwarzen Eckverbinders. Zwei Drittel stehen heraus."),
 ("Make four of these.","Lag fire slike.","Соберите четыре такие детали.","Baue das viermal."),unit='E',draw=[166,167],page=10)
s([],
 ("Push a connector onto each axle end.","Skyv en kobling på hver akselende.","На каждый конец осей наденьте по соединителю.","Stecke auf jedes Achsende einen Verbinder."),
 ("All four pins point straight up.","Alle fire pinnene peker rett opp.","Все четыре штифта смотрят прямо вверх.","Alle vier Stifte zeigen gerade nach oben."),join='E',page=10)
s([168,173],
 ("Press a 7-hole beam across each pair of pins, with its end holes.","Trykk en bjelke med 7 hull på tvers over hvert par pinner, med endehullene.","На каждую пару штифтов наденьте поперёк балку на 7 отверстий крайними отверстиями.","Drücke quer auf jedes Stiftpaar einen 7-Loch-Balken, mit den Endlöchern."),page=10)
s([174],
 ("Put charged batteries in the EV3 first. The lid is out of reach later.","Sett ladede batterier i EV3 først. Du kommer ikke til lokket senere.","Сначала вставьте в EV3 заряженные батареи. Потом до крышки не добраться.","Setze zuerst geladene Akkus in den EV3 ein. An den Deckel kommst du später nicht mehr."),
 ("Press the EV3 down onto the four blue pins, screen up.","Trykk EV3 ned på de fire blå pinnene, med skjermen opp.","Наденьте EV3 сверху на четыре синих штифта, экраном вверх.","Drücke den EV3 von oben auf die vier blauen Stifte, Bildschirm nach oben."),page=11)
p.c("Stand and pivot","Stativ og dreiepunkt","Подставка и ось","Ständer und Drehpunkt")
s([176,177,178,181,182,183],
 ("Push the cross end of a blue axle pin into the end hole of the short arm of a white bent beam.","Skyv kryssenden av en blå akselpinne inn i endehullet på den korte armen på en hvit, bøyd bjelke.","В крайнее отверстие короткого плеча белой изогнутой балки вставьте крестовым концом синий штифт с осью.","Stecke das Kreuzende eines blauen Achsstifts in das Endloch am kurzen Arm eines weißen geknickten Balkens."),
 ("Push a long blue pin through the hole nearest the bend, until it sticks out on both sides.","Skyv en lang blå pinne gjennom hullet nærmest bøyen, til den stikker ut på begge sider.","Через отверстие у изгиба проденьте длинный синий штифт, чтобы он выступал с обеих сторон.","Schiebe einen langen blauen Stift durch das Loch an der Biegung, bis er auf beiden Seiten heraussteht."),
 ("Make two of these.","Lag to slike.","Соберите две такие детали.","Baue das zweimal."),unit='S',draw=[176,177,178],page=12)
s([175],pull=[[[176,177,178],[-80,0,0]],[[181,182,183],[80,0,0]],[[175],[0,0,0]]],unit='T',join='S',page=12,*[
 ("Press the two bent beams onto the sides of a white 15-hole beam.","Trykk de to bøyde bjelkene inn på hver sin side av en hvit bjelke med 15 hull.","Прижмите две изогнутые балки к белой балке на 15 отверстий с двух сторон.","Drücke die zwei geknickten Balken von beiden Seiten an einen weißen 15-Loch-Balken."),
 ("Both posts stand at its middle hole, the short arms point in opposite directions.","Begge stolpene står ved det midterste hullet, de korte armene peker hver sin vei.","Обе стойки находятся у среднего отверстия, короткие плечи смотрят в разные стороны.","Beide Pfosten stehen am mittleren Loch, die kurzen Arme zeigen in entgegengesetzte Richtungen.")])
s([179,184],
 ("Press a grey connector with four pins into the beam on each side.","Trykk et grått koblingsstykke med fire pinner inn i bjelken på hver side.","С каждой стороны вставьте в балку серый соединитель с четырьмя штифтами.","Drücke auf jeder Seite einen grauen Verbinder mit vier Stiften in den Balken."),
 ("It goes into holes 1 and 3 at the end where the bent beam leaves the side free.","Det går inn i hull 1 og 3 i den enden der den bøyde bjelken lar siden være fri.","Он входит в отверстия 1 и 3 на том конце, где сторона не занята изогнутой балкой.","Er kommt in die Löcher 1 und 3 an dem Ende, wo der geknickte Balken die Seite frei lässt."),unit='T',slide=[[[179],[-90,0,0]],[[184],[90,0,0]]],page=12)
s([180,185],
 ("Press a white 15-hole beam onto each side, onto the long blue pin and the grey connector.","Trykk en hvit bjelke med 15 hull på hver side, på den lange blå pinnen og det grå koblingsstykket.","С каждой стороны наденьте белую балку на 15 отверстий: на длинный синий штифт и серый соединитель.","Drücke auf jede Seite einen weißen 15-Loch-Balken, auf den langen blauen Stift und den grauen Verbinder."),
 ("The ends of all three beams are level.","Endene på alle tre bjelkene ligger likt.","Концы всех трёх балок на одном уровне.","Die Enden aller drei Balken liegen auf gleicher Höhe."),unit='T',page=12)
s([186,187,189,190],
 ("Push two black pins into each outer beam: into holes 3 and 12.","Skyv to svarte pinner inn i hver ytre bjelke: i hull 3 og 12.","В каждую внешнюю балку вставьте два чёрных штифта: в отверстия 3 и 12.","Stecke in jeden äußeren Balken zwei schwarze Stifte: in die Löcher 3 und 12."),
 ("Count from the end that is nearer to the blue pin.","Tell fra enden som er nærmest den blå pinnen.","Считайте от конца, который ближе к синему штифту.","Zähle von dem Ende, das näher am blauen Stift liegt."),unit='T',page=13)
s([188,191],
 ("Press a grey 5 by 11 frame onto the two pins on each side.","Trykk en grå ramme på 5 x 11 hull på de to pinnene på hver side.","С каждой стороны наденьте на два штифта серую раму 5 на 11.","Drücke auf jeder Seite einen grauen Rahmen mit 5 x 11 Löchern auf die zwei Stifte."),
 ("The frames keep the stand from tipping over.","Rammene hindrer at stativet velter.","Рамы не дают подставке опрокинуться.","Die Rahmen verhindern, dass der Ständer umkippt."),unit='T',page=13)
S=list(p.units['T'])
s([],
 ("Lower the seesaw between the two posts of the stand.","Senk vippen ned mellom de to stolpene på stativet.","Опустите качели между двумя стойками подставки.","Senke die Wippe zwischen die zwei Pfosten des Ständers."),
 ("The middle hole of the long beam is level with the top holes of the posts.","Midthullet i den lange bjelken er på høyde med de øverste hullene i stolpene.","Среднее отверстие длинной балки находится напротив верхних отверстий стоек.","Das mittlere Loch des langen Balkens liegt auf Höhe der obersten Löcher der Pfosten."),join='T',slide=[[S,[0,170,0]]],page=14)
s([192,193,194],
 ("Push a grey bush onto one end of a 5L axle.","Skyv en grå bøssing på den ene enden av en 5L-aksling.","На один конец оси 5L наденьте серую втулку.","Stecke eine graue Buchse auf ein Ende einer 5L-Achse."),
 ("Push the axle through the first post, the middle hole and the second post.","Skyv akslingen gjennom den første stolpen, midthullet og den andre stolpen.","Проденьте ось через первую стойку, среднее отверстие и вторую стойку.","Schiebe die Achse durch den ersten Pfosten, das mittlere Loch und den zweiten Pfosten."),
 ("Push the second bush onto the other end.","Skyv den andre bøssingen på den andre enden.","На другой конец наденьте вторую втулку.","Stecke die zweite Buchse auf das andere Ende."),page=14)
p.c("Cables and first test","Kabler og første prøve","Кабели и первая проверка","Kabel und erster Versuch")
s([],
 ("Connect the motor of the rider by the screen to port B with a 25 cm cable.","Koble motoren til figuren ved skjermen til port B med en kabel på 25 cm.","Мотор фигурки у экрана подключите к порту B кабелем 25 см.","Verbinde den Motor der Figur am Bildschirm mit Anschluss B, mit einem 25-cm-Kabel."),
 ("Connect the other motor to port C with a 35 cm cable. Too tight? Take a 50 cm cable.","Koble den andre motoren til port C med en kabel på 35 cm. For stram? Bruk en på 50 cm.","Другой мотор подключите к порту C кабелем 35 см. Слишком натянут? Возьмите кабель 50 см.","Verbinde den anderen Motor mit Anschluss C, mit einem 35-cm-Kabel. Zu straff? Nimm eines mit 50 cm."),
 ("Lead the cables along the sides, away from the legs and the stand.","Legg kablene langs sidene, unna beina og stativet.","Проведите кабели по бокам, подальше от ног и подставки.","Führe die Kabel an den Seiten entlang, weg von den Beinen und dem Ständer."),plugs=['1','174:B','75','174:C'],cables={'11145':1,'11146':1},page=15)
s([],
 ("Turn both legs gently by hand and feel where they stop. They swing about 55 degrees.","Vri begge beina forsiktig for hånd og kjenn hvor de stopper. De svinger omtrent 55 grader.","Осторожно поверните обе ноги рукой и почувствуйте, где они останавливаются. Они качаются примерно на 55 градусов.","Drehe beide Beine vorsichtig von Hand und fühle, wo sie anstoßen. Sie schwingen etwa 55 Grad."),
 ("Leave both legs in the upper position before you start the program.","La begge beina stå i den øverste stillingen før du starter programmet.","Перед запуском программы оставьте обе ноги в верхнем положении.","Lass beide Beine in der oberen Stellung, bevor du das Programm startest."),page=15,arrows=[])
s([],
 ("The page shows the author's program. It moves motors B and C with 10 % power for 0.5 to 0.7 seconds, one way and back.","Siden viser forfatterens program. Det kjører motor B og C med 10 % effekt i 0,5 til 0,7 sekunder, fram og tilbake.","На странице показана программа автора. Моторы B и C работают на 10 % мощности по 0,5–0,7 секунды, туда и обратно.","Die Seite zeigt das Programm des Autors. Es bewegt die Motoren B und C mit 10 % Leistung 0,5 bis 0,7 Sekunden hin und zurück."),
 ("Never program a full turn. The knee would push against the arm.","Programmer aldri en hel runde. Kneet ville presse mot armen.","Не программируйте полный оборот: колено упрётся в руку.","Programmiere nie eine ganze Umdrehung. Das Knie würde gegen den Arm drücken."),
 ("Does a motor hum at the end of a stroke? Change 0.7 seconds to 0.5.","Brummer en motor på slutten av en bevegelse? Endre 0,7 sekunder til 0,5.","Мотор гудит в конце движения? Замените 0,7 секунды на 0,5.","Brummt ein Motor am Ende der Bewegung? Ändere 0,7 Sekunden in 0,5."),own=False,page=16)
p.set(7,pull=[[[18],[-45,0,0]],[[25],[45,0,0]],[[19],[-115,0,0]],[[26],[115,0,0]]],eye=[.45,-.5,-1])
p.set(15,pull=[[[49],[-120,0,0]],[[50,51],[-60,0,0]],[[52,58],[0,0,0]],[[55],[120,0,0]],[[56,57],[60,0,0]]])
p.set(19,slide=[[[64],[0,-55,0]]],eye=[.8,-.6,.8])
p.set(21,pull=[[[67,72],[0,0,0]],[[68],[-50,0,0]],[[69],[-130,0,0]],[[73],[50,0,0]],[[74],[130,0,0]]],arrows=[[[x*98,-63.9,-385.6],[x*72,-63.9,-385.6]] for x in (-1,1)])
p.set(23,eye=[-.75,-.5,-.75])
p.set(35,slide=[[[179],[-90,0,0],[[-10,220,-140],[-10,220,-100]]],[[184],[90,0,0],[[10,220,140],[10,220,100]]]],eye=[1,-.9,.35])
p.set(40,eye=[-.35,-.12,-1],away=R(1,148),pull=[[[194],[90,0,0]],[[192],[-150,0,0]],[[193],[-200,0,0]]])
p.done()
p.re(40,3,("Push the second bush onto the other end. The riders are left out of the drawing.","Skyv den andre bøssingen på den andre enden. Figurene er utelatt på tegningen.","На другой конец наденьте вторую втулку. Фигурки на рисунке не показаны.","Stecke die zweite Buchse auf das andere Ende. Die Figuren sind auf der Zeichnung weggelassen."))
p.before(42,1,("The seesaw is finished.","Vippen er ferdig.","Качели готовы.","Die Wippe ist fertig."))
p.re(27,1,("Now from the other side: press a grey 5-hole beam onto the pin ends of each joint.","Så fra den andre siden: Trykk en grå bjelke med 5 hull på pinneendene i hver skjøt.","Теперь с другой стороны: на концы штифтов каждого стыка наденьте серую балку на 5 отверстий.","Nun von der anderen Seite: Drücke an jeder Verbindungsstelle einen grauen 5-Loch-Balken auf die Stiftenden."))
# after the audit of 27 December (auditor "sea"): numbers are those that the auditor saw, texts from texts/seesaw.json.
# The upper grey pins are now one hole lower than on the author's page 3 (assemble.py), there the arms fit.
X=p.report(); part=lambda t,i:tuple(re.split(r'(?<=[.]) ',x)[i] for x in t)
p.re(6,2,part(X['T2'][0],0),("The author's page shows hole 4. By our calculation the arm would then be about 2 mm too short.","Siden til forfatteren viser hull 4. Etter våre beregninger ville armen da bli omtrent 2 mm for kort.","На странице автора показано отверстие 4. По нашим расчётам, тогда рука была бы примерно на 2 мм короче, чем нужно.","Die Seite des Autors zeigt Loch 4. Nach unserer Berechnung wäre der Arm dann etwa 2 mm zu kurz."))
for l,t in ((0,"Push one long blue pin through hole 6 and one through hole 8 of the white beam, counted from the motor end."),(1,"Skyv én lang blå pinne gjennom hull 6 og én gjennom hull 8 på den hvite bjelken, talt fra motorenden.")): p.st[16]['text'][l][0]=t
p.re(22,3,X['T3'][0]); p.re(23,1,X['T1'][0]); p.re(23,2)
p.re(38,1,part(X['T5'][0],0),part(X['T5'][0],1))
p.set(22,eye=(.04,-.45,1),pull=[[[67,68,69],[-70,0,0]],[[72,73,74],[70,0,0]]])
# after the third audit of 27 December (auditor "eva"): numbers are those that the auditor saw, texts from texts/seesaw-3.json
p.next(); X=p.report('-3')
tail=lambda n,i,l,sep:p.st[n-1]['text'][l][i-1].split(sep,1)[1]
p.re(39,1,X['S2'][0]); p.re(7,3,X['S4'][1])
p.re(1,1,tuple(X['S4'][0][l].rstrip(' …:')+' '+tail(1,1,l,'long arm ' if l==0 else 'lange armen ' if l==1 else 'штифта: ' if l==2 else 'langen Arm ') if l!=2 else X['S4'][0][l].rstrip(' …:')+': '+tail(1,1,l,'штифта: ') for l in range(4)))
p.set(23,alone=True)
p.re(24,1,tuple(X['S4'][2][l].rstrip(' …:')+': '+tail(24,1,l,': ') for l in range(4)))
p.save(front=[0,0,1],faces=22)
