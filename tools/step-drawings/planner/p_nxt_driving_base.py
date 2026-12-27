import re
from planlib import *
p=Plan('nxt-driving-base'); s=p.s
R=lambda a,b:list(range(a,b+1))
p.c("Right side","Høyre side","Правая сторона","Rechte Seite")
s([1,3,4],
 ("Hold an NXT motor so that the orange hub points forwards and the three holes in a row are above it. This is the right motor.","Hold en NXT-motor slik at det oransje navet peker framover og de tre hullene på rad er over det. Dette er høyre motor.","Держите мотор NXT оранжевой ступицей вперёд так, чтобы три отверстия в ряд были над ней. Это правый мотор.","Halte einen NXT-Motor so, dass die orange Nabe nach vorn zeigt und die drei Löcher in einer Reihe darüber sind. Das ist der rechte Motor."),
 ("From the right, push a black pin into the front hole and a long blue pin into the rear one.","Skyv fra høyre en svart pinne inn i det fremste hullet og en lang blå pinne inn i det bakerste.","Справа вставьте в переднее отверстие чёрный штифт, а в заднее длинный синий штифт.","Stecke von rechts einen schwarzen Stift in das vordere Loch und einen langen blauen Stift in das hintere."),page=1)
s([2,5,8],
 ("Put a yellow half bush on the end of a 4L axle. Push the axle from the left through the middle hole.","Sett en gul halvbøssing på enden av en 4L-aksling. Skyv akslingen fra venstre gjennom det midterste hullet.","Наденьте на конец оси 4L жёлтую полувтулку. Вставьте ось слева в среднее отверстие.","Stecke eine gelbe Halbbuchse auf das Ende einer 4L-Achse. Schiebe die Achse von links durch das mittlere Loch."),
 ("Push an 8L axle from the right through the orange hub, until its inner end is level with the hub.","Skyv en 8L-aksling fra høyre gjennom det oransje navet, til den indre enden er i flukt med navet.","Вставьте справа в оранжевую ступицу ось 8L так, чтобы её внутренний конец был вровень со ступицей.","Schiebe eine 8L-Achse von rechts durch die orange Nabe, bis ihr inneres Ende bündig mit der Nabe ist."),page=1)
s([6],
 ("Push a dark grey bent beam onto the 4L axle and the black pin.","Skyv en mørkegrå, bøyd bjelke inn på 4L-akslingen og den svarte pinnen.","Наденьте тёмно-серую изогнутую балку на ось 4L и чёрный штифт.","Schiebe einen dunkelgrauen geknickten Balken auf die 4L-Achse und den schwarzen Stift."),
 ("The cross hole at the end of its long side goes on the axle. The other end points down at the front.","Krysshullet ytterst på den lange siden skal på akslingen. Den andre enden peker ned foran.","Крестовое отверстие на конце длинной части садится на ось. Другой конец смотрит спереди вниз.","Das Kreuzloch am Ende der langen Seite kommt auf die Achse. Das andere Ende zeigt vorn nach unten."),page=2)
s([7,9],
 ("Push a tall beam with two bends onto the 4L axle and the long blue pin. Its long side stands upright: this is the post.","Skyv en høy bjelke med to bøyer inn på 4L-akslingen og den lange blå pinnen. Den lange siden står rett opp: Dette er stolpen.","Наденьте высокую балку с двумя изгибами на ось 4L и длинный синий штифт. Длинная часть стоит вертикально: это стойка.","Schiebe einen hohen Balken mit zwei Knicken auf die 4L-Achse und den langen blauen Stift. Die lange Seite steht senkrecht: Das ist die Stütze."),
 ("Push a yellow half bush onto the axle to lock both beams.","Skyv en gul halvbøssing inn på akslingen, så begge bjelkene er låst.","Закрепите обе балки: наденьте на ось жёлтую полувтулку.","Schiebe eine gelbe Halbbuchse auf die Achse, damit beide Balken fest sind."),page=2)
s([10,11,12,13,14,15,16],
 ("Push three black pins into the short arm of a dark grey L-beam.","Skyv tre svarte pinner inn i den korte armen på en mørkegrå L-bjelke.","В короткое плечо тёмно-серой Г-образной балки вставьте три чёрных штифта.","Stecke drei schwarze Stifte in den kurzen Arm eines dunkelgrauen L-Balkens."),
 ("From the other side, push two black pins into the second and fourth holes of the long arm.","Skyv to svarte pinner inn i hull 2 og hull 4 på den lange armen, fra den andre siden.","С обратной стороны вставьте два чёрных штифта в отверстия 2 и 4 длинного плеча.","Stecke von der anderen Seite zwei schwarze Stifte in die Löcher 2 und 4 des langen Arms."),
 ("Press a 3-hole beam onto these two pins.","Trykk en bjelke med 3 hull på disse to pinnene.","Наденьте на эти два штифта балку на 3 отверстия.","Drücke einen 3-Loch-Balken auf diese zwei Stifte."),unit='A',page=3)
s([],
 ("Slide the middle hole of the long arm over the 8L axle.","Skyv det midterste hullet i den lange armen inn på 8L-akslingen.","Наденьте длинное плечо средним отверстием на ось 8L.","Schiebe das mittlere Loch des langen Arms auf die 8L-Achse."),
 ("Press the three pins into the bent beam. The 3-hole beam is on the outside.","Trykk de tre pinnene inn i den bøyde bjelken. Bjelken med 3 hull er ytterst.","Вставьте три штифта в изогнутую балку. Балка на 3 отверстия находится снаружи.","Drücke die drei Stifte in den geknickten Balken. Der 3-Loch-Balken ist außen."),join='A',page=4)
s([17,18,19,20],
 ("Push the short end of an axle with a stop into the cross hole of a dark grey bent beam.","Skyv den korte enden av en aksling med stopper inn i krysshullet på en mørkegrå, bøyd bjelke.","Вставьте ось с упором коротким концом в крестовое отверстие тёмно-серой изогнутой балки.","Stecke das kurze Ende einer Achse mit Anschlag in das Kreuzloch eines dunkelgrauen geknickten Balkens."),
 ("From the same side, push two black pins into the two middle holes of the short side.","Skyv to svarte pinner inn i de to midterste hullene på den korte siden, fra samme side.","С той же стороны вставьте два чёрных штифта в два средних отверстия короткой части.","Stecke von derselben Seite zwei schwarze Stifte in die zwei mittleren Löcher der kurzen Seite."),unit='B',page=5)
s([],
 ("Press this front arm onto the inside of the bent beam with its two pins.","Trykk denne frontarmen på innsiden av den bøyde bjelken med de to pinnene.","Прикрепите этот передний рычаг двумя штифтами к внутренней стороне изогнутой балки.","Drücke diesen vorderen Arm mit den zwei Stiften innen an den geknickten Balken."),
 ("The axle at the front points to the right.","Akslingen foran peker mot høyre.","Ось спереди смотрит вправо.","Die Achse vorn zeigt nach rechts."),join='B',page=6)
s([],
 ("This is the finished right side, seen from the inside.","Dette er den ferdige høyresiden, sett fra innsiden.","Это готовая правая сторона, вид изнутри.","Das ist die fertige rechte Seite, von innen gesehen."),
 ("Compare your model with the drawing.","Sammenlign modellen din med tegningen.","Сравните свою модель с рисунком.","Vergleiche dein Modell mit der Zeichnung."),page=7,eye=(-1,-.5,.6))
p.c("Cross axle","Tverraksling","Поперечная ось","Querachse")
s([21,22,23,24,25,26,27],
 ("Push a grey 3L axle into each end of the straight black connector, one hole deep.","Skyv en grå 3L-aksling inn i hver ende av den rette, svarte koblingen, ett hull dypt.","С каждого конца прямого чёрного соединителя вставьте серую ось 3L на глубину одного отверстия.","Stecke in jedes Ende des geraden schwarzen Verbinders eine graue 3L-Achse, ein Loch tief."),
 ("Push a black sleeve onto each axle, one hole deep.","Skyv en svart hylse på hver aksling, ett hull dypt.","На каждую ось наденьте чёрную муфту на глубину одного отверстия.","Stecke auf jede Achse eine schwarze Hülse, ein Loch tief."),
 ("Push another 3L axle into each sleeve. A short grey piece stays visible at every joint.","Skyv en 3L-aksling til inn i hver hylse. Et lite grått stykke er synlig i hver skjøt.","В каждую муфту вставьте ещё одну ось 3L. На каждом стыке виден короткий серый участок.","Stecke in jede Hülse noch eine 3L-Achse. An jeder Verbindung bleibt ein kurzes graues Stück sichtbar."),unit='C',page=8)
s([],
 ("From the inside, push one end through the rear cross hole of the post, behind the long blue pin.","Skyv fra innsiden den ene enden gjennom det bakre krysshullet i stolpen, bak den lange blå pinnen.","Вставьте один конец изнутри в заднее крестовое отверстие стойки, позади длинного синего штифта.","Schiebe von innen ein Ende durch das hintere Kreuzloch der Stütze, hinter dem langen blauen Stift."),
 ("Stop when the black sleeve touches the post.","Stopp når den svarte hylsen ligger inntil stolpen.","Остановитесь, когда чёрная муфта упрётся в стойку.","Höre auf, wenn die schwarze Hülse an der Stütze anliegt."),join='C',page=9)
p.c("Left side","Venstre side","Левая сторона","Linke Seite")
s([28,30,31],
 ("The left side is a mirror image of the right side. Hold the second motor in the same way.","Venstre side er speilbildet av høyre side. Hold den andre motoren på samme måte.","Левая сторона зеркальна правой. Держите второй мотор так же.","Die linke Seite ist das Spiegelbild der rechten. Halte den zweiten Motor genauso."),
 ("From the left, push a black pin into the front hole and a long blue pin into the rear one.","Skyv fra venstre en svart pinne inn i det fremste hullet og en lang blå pinne inn i det bakerste.","Слева вставьте в переднее отверстие чёрный штифт, а в заднее длинный синий штифт.","Stecke von links einen schwarzen Stift in das vordere Loch und einen langen blauen Stift in das hintere."),unit='L',page=10)
s([29,32,35],
 ("Put a yellow half bush on the end of a 4L axle. Push the axle from the right through the middle hole.","Sett en gul halvbøssing på enden av en 4L-aksling. Skyv akslingen fra høyre gjennom det midterste hullet.","Наденьте на конец оси 4L жёлтую полувтулку. Вставьте ось справа в среднее отверстие.","Stecke eine gelbe Halbbuchse auf das Ende einer 4L-Achse. Schiebe die Achse von rechts durch das mittlere Loch."),
 ("Push an 8L axle from the left through the orange hub, until its inner end is level with the hub.","Skyv en 8L-aksling fra venstre gjennom det oransje navet, til den indre enden er i flukt med navet.","Вставьте слева в оранжевую ступицу ось 8L так, чтобы её внутренний конец был вровень со ступицей.","Schiebe eine 8L-Achse von links durch die orange Nabe, bis ihr inneres Ende bündig mit der Nabe ist."),unit='L',page=10)
s([33],
 ("Push a dark grey bent beam onto the 4L axle and the black pin, cross hole on the axle.","Skyv en mørkegrå, bøyd bjelke inn på 4L-akslingen og den svarte pinnen, med krysshullet på akslingen.","Наденьте тёмно-серую изогнутую балку на ось 4L и чёрный штифт, крестовым отверстием на ось.","Schiebe einen dunkelgrauen geknickten Balken auf die 4L-Achse und den schwarzen Stift, mit dem Kreuzloch auf die Achse."),
 ("The other end points down at the front.","Den andre enden peker ned foran.","Другой конец смотрит спереди вниз.","Das andere Ende zeigt vorn nach unten."),unit='L',page=10)
s([34,36],
 ("Push the second tall beam onto the 4L axle and the long blue pin, long side up.","Skyv den andre høye bjelken inn på 4L-akslingen og den lange blå pinnen, med den lange siden opp.","Наденьте вторую высокую балку на ось 4L и длинный синий штифт, длинной частью вверх.","Schiebe den zweiten hohen Balken auf die 4L-Achse und den langen blauen Stift, lange Seite nach oben."),
 ("Lock both beams with a yellow half bush on the axle.","Lås begge bjelkene med en gul halvbøssing på akslingen.","Закрепите обе балки: наденьте на ось жёлтую полувтулку.","Sichere beide Balken mit einer gelben Halbbuchse auf der Achse."),unit='L',page=11)
s([44,45,46,47],
 ("Build the left front arm as a mirror image of the right one.","Bygg den venstre frontarmen som speilbildet av den høyre.","Соберите левый передний рычаг зеркально правому.","Baue den linken vorderen Arm als Spiegelbild des rechten."),
 ("Push the short end of an axle with a stop into the cross hole of a bent beam.","Skyv den korte enden av en aksling med stopper inn i krysshullet på en bøyd bjelke.","Вставьте ось с упором коротким концом в крестовое отверстие изогнутой балки.","Stecke das kurze Ende einer Achse mit Anschlag in das Kreuzloch eines geknickten Balkens."),
 ("From the same side, push two black pins into the two middle holes of the short side.","Skyv to svarte pinner inn i de to midterste hullene på den korte siden, fra samme side.","С той же стороны вставьте два чёрных штифта в два средних отверстия короткой части.","Stecke von derselben Seite zwei schwarze Stifte in die zwei mittleren Löcher der kurzen Seite."),unit='D',page=12)
s([],
 ("Press the front arm onto the inside of the bent beam. Its axle points to the left.","Trykk frontarmen på innsiden av den bøyde bjelken. Akslingen peker mot venstre.","Прикрепите передний рычаг к внутренней стороне изогнутой балки. Его ось смотрит влево.","Drücke den vorderen Arm innen an den geknickten Balken. Seine Achse zeigt nach links."),unit='L',join='D',page=13)
s([37,38,39,40,41,42,43],
 ("Push three black pins into the short arm of the second dark grey L-beam.","Skyv tre svarte pinner inn i den korte armen på den andre mørkegrå L-bjelken.","В короткое плечо второй тёмно-серой Г-образной балки вставьте три чёрных штифта.","Stecke drei schwarze Stifte in den kurzen Arm des zweiten dunkelgrauen L-Balkens."),
 ("From the other side, push two black pins into the second and fourth holes of the long arm. Mind the mirror image.","Skyv to svarte pinner inn i hull 2 og hull 4 på den lange armen, fra den andre siden. Husk speilbildet.","С обратной стороны вставьте два чёрных штифта в отверстия 2 и 4 длинного плеча. Не забудьте: деталь зеркальная.","Stecke von der anderen Seite zwei schwarze Stifte in die Löcher 2 und 4 des langen Arms. Achte auf das Spiegelbild."),
 ("Press a 3-hole beam onto these two pins.","Trykk en bjelke med 3 hull på disse to pinnene.","Наденьте на эти два штифта балку на 3 отверстия.","Drücke einen 3-Loch-Balken auf diese zwei Stifte."),unit='E',page=14)
s([],
 ("Slide the middle hole of the long arm over the 8L axle.","Skyv det midterste hullet i den lange armen inn på 8L-akslingen.","Наденьте длинное плечо средним отверстием на ось 8L.","Schiebe das mittlere Loch des langen Arms auf die 8L-Achse."),
 ("Press the three pins into the bent beam. The 3-hole beam is on the outside.","Trykk de tre pinnene inn i den bøyde bjelken. Bjelken med 3 hull er ytterst.","Вставьте три штифта в изогнутую балку. Балка на 3 отверстия находится снаружи.","Drücke die drei Stifte in den geknickten Balken. Der 3-Loch-Balken ist außen."),unit='L',join='E',page=15)
s([],
 ("Push the rear cross hole of the left post onto the free end of the cross axle.","Skyv det bakre krysshullet i den venstre stolpen inn på den frie enden av tverrakslingen.","Наденьте левую стойку задним крестовым отверстием на свободный конец поперечной оси.","Schiebe die linke Stütze mit dem hinteren Kreuzloch auf das freie Ende der Querachse."),
 ("Stop when the sleeve touches the post. Both front arms point forwards.","Stopp når hylsen ligger inntil stolpen. Begge frontarmene peker framover.","Остановитесь, когда муфта упрётся в стойку. Оба передних рычага смотрят вперёд.","Höre auf, wenn die Hülse an der Stütze anliegt. Beide vorderen Arme zeigen nach vorn."),join='L',page=16)
p.c("Rear beam and wheels","Bakre bjelke og hjul","Задняя балка и колёса","Hinterer Balken und Räder")
s([48,49,50,53,54],
 ("Push four black pins into holes 2, 3, 7 and 8 of a dark grey 9-hole beam, all from the same side.","Skyv fire svarte pinner inn i hull 2, 3, 7 og 8 på en mørkegrå bjelke med 9 hull, alle fra samme side.","В отверстия 2, 3, 7 и 8 тёмно-серой балки на 9 отверстий вставьте четыре чёрных штифта, все с одной стороны.","Stecke vier schwarze Stifte in die Löcher 2, 3, 7 und 8 eines dunkelgrauen 9-Loch-Balkens, alle von derselben Seite."),unit='F',page=17)
s([],
 ("Press the beam onto the backs of both motors, below the cable sockets.","Trykk bjelken bak på begge motorene, under kabelkontaktene.","Прикрепите балку сзади к обоим моторам, под разъёмами для кабеля.","Drücke den Balken hinten an beide Motoren, unter den Kabelbuchsen."),join='F',page=18)
s([51,52,55,56],
 ("Push a blue axle pin into the top hole of each post from the inside, cross end first.","Skyv en blå akselpinne inn i det øverste hullet i hver stolpe fra innsiden, med kryssenden først.","В верхнее отверстие каждой стойки вставьте изнутри синий штифт с осью, крестовым концом вперёд.","Stecke von innen in das oberste Loch jeder Stütze einen blauen Achsstift, mit dem Kreuzende voran."),
 ("Push a black pin into the third hole from the top, also from the inside.","Skyv en svart pinne inn i det tredje hullet ovenfra, også fra innsiden.","В третье отверстие сверху вставьте, тоже изнутри, чёрный штифт.","Stecke, auch von innen, einen schwarzen Stift in das dritte Loch von oben."),page=18)
s([57,58,60,61],
 ("Pull a large block tyre, about 56 mm across, onto a grey rim.","Sett et stort knastdekk, omtrent 56 mm i diameter, på en grå felg.","Наденьте на серый обод большую шину с крупным протектором, диаметром около 56 мм.","Ziehe einen großen Stollenreifen mit etwa 56 mm Durchmesser auf eine graue Felge."),
 ("Make two wheels. With smaller tyres the robot would lean forwards.","Lag to hjul. Med mindre dekk ville roboten helle framover.","Соберите два колеса. С шинами поменьше робот наклонился бы вперёд.","Baue zwei Räder. Mit kleineren Reifen würde sich der Roboter nach vorn neigen."),unit='W',draw=[57,58],page=19)
s([59,62],
 ("Slide each wheel onto its 8L axle, deep side of the rim outwards. Then pull it 1 to 2 mm back.","Skyv hvert hjul helt inn på 8L-akslingen, med den dype siden av felgen ut. Trekk det så 1 til 2 mm tilbake.","Наденьте каждое колесо на ось 8L до упора, глубокой стороной обода наружу. Затем сдвиньте его на 1–2 мм назад.","Schiebe jedes Rad bis zum Anschlag auf seine 8L-Achse, die tiefe Seite der Felge nach außen. Ziehe es dann 1 bis 2 mm zurück."),
 ("Push the end hole of a grey lever onto each axle, peg outwards.","Skyv endehullet på en grå arm inn på hver aksling, med tappen utover.","На каждую ось наденьте крайним отверстием серый рычаг, штырём наружу.","Stecke einen grauen Hebel mit dem Endloch auf jede Achse, den Zapfen nach außen."),
 ("Turn both wheels. The tyres must not rub on the yellow half bushes.","Drei på begge hjulene. Dekkene må ikke gnisse mot de gule halvbøssingene.","Поверните оба колеса. Шины не должны тереться о жёлтые полувтулки.","Drehe beide Räder. Die Reifen dürfen nicht an den gelben Halbbuchsen schleifen."),join='W',page=19)
p.c("Brick and cables","Kloss og kabler","Блок и кабели","Stein und Kabel")
s([63],
 ("Put batteries in the NXT brick first. Later the lid sits just above the motors.","Sett batterier i NXT-klossen først. Lokket blir sittende rett over motorene.","Сначала вставьте в блок NXT батареи. Потом его крышка окажется прямо над моторами.","Setze zuerst Batterien in den NXT-Stein ein. Der Deckel liegt später dicht über den Motoren."),
 ("Turn ports A, B and C to the front.","Vend port A, B og C framover.","Поверните порты A, B и C вперёд.","Drehe die Anschlüsse A, B und C nach vorn."),
 ("Pull the posts about 1 cm apart at the top and let the brick click onto the four pins.","Dra stolpene omtrent 1 cm fra hverandre øverst, og la klossen klikke på de fire pinnene.","Разведите стойки вверху примерно на 1 см, чтобы блок защёлкнулся на четырёх штифтах.","Ziehe die Stützen oben etwa 1 cm auseinander und lass den Stein auf den vier Stiften einrasten."),page=20)
s([],
 ("Only if the posts are too stiff: take off the rear beam and pull the left side off the cross axle.","Bare hvis stolpene er for stive: Ta av den bakre bjelken og trekk venstre side av tverrakslingen.","Только если стойки слишком жёсткие: снимите заднюю балку и стяните левую сторону с поперечной оси.","Nur wenn die Stützen zu steif sind: Nimm den hinteren Balken ab und ziehe die linke Seite von der Querachse."),
 ("Push the brick onto the pins of the right post.","Skyv klossen inn på pinnene i den høyre stolpen.","Наденьте блок на штифты правой стойки.","Schiebe den Stein auf die Stifte der rechten Stütze."),
 ("Then push the left side and the rear beam back on.","Skyv så venstre side og den bakre bjelken på igjen.","Затем верните на место левую сторону и заднюю балку.","Schiebe dann die linke Seite und den hinteren Balken wieder an."),page=20)
s([],
 ("Connect the left motor to port B and the right motor to port C, each with a 35 cm cable.","Koble venstre motor til port B og høyre motor til port C, hver med en kabel på 35 cm.","Подключите левый мотор к порту B, а правый к порту C, каждый кабелем 35 см.","Verbinde den linken Motor mit Anschluss B und den rechten mit Anschluss C, jeweils mit einem 35-cm-Kabel."),
 ("Keep the cables clear of the wheels.","Hold kablene unna hjulene.","Кабели не должны задевать колёса.","Halte die Kabel von den Rädern fern."),plugs=['28','63:B','1','63:C'],cables={'11146':2},page=20)
p.c("Rollers","Trinser","Ролики","Rollen")
s([64,65,66,67,68],
 ("Push two black pins into the two middle holes of the long arm of a small L-beam.","Skyv to svarte pinner inn i de to midterste hullene på den lange armen på en liten L-bjelke.","В два средних отверстия длинного плеча маленькой Г-образной балки вставьте два чёрных штифта.","Stecke zwei schwarze Stifte in die zwei mittleren Löcher am langen Arm eines kleinen L-Balkens."),
 ("From the other side, push the round end of a tan axle pin into the end hole of the short arm.","Skyv fra den andre siden den runde enden av en beige akselpinne inn i endehullet på den korte armen.","С обратной стороны вставьте в крайнее отверстие короткого плеча бежевый штифт с осью, круглым концом.","Stecke von der anderen Seite das runde Ende eines beigen Achsstifts in das Endloch des kurzen Arms."),
 ("Push a grey roller onto its cross end.","Skyv en grå trinse inn på kryssenden.","Наденьте на его крестовый конец серый ролик.","Stecke eine graue Rolle auf sein Kreuzende."),unit='G',page=21)
s([],
 ("Press this roller holder onto the left motor: its pins go in the second and third low side holes, counted from the front.","Trykk dette trinsefestet på venstre motor: Pinnene skal i det andre og tredje nedre sidehullet, talt forfra.","Закрепите этот держатель ролика на левом моторе: штифты входят во второе и третье нижние боковые отверстия, считая спереди.","Drücke diesen Rollenhalter an den linken Motor: Die Stifte kommen in das zweite und dritte untere Seitenloch, von vorn gezählt."),
 ("The roller is on the outside, at the back.","Trinsen er på utsiden, bak.","Ролик находится снаружи, сзади.","Die Rolle ist außen, hinten."),join='G',page=22)
s([69,70,71,72,73],
 ("Build the right roller holder as a mirror image of the left one.","Bygg det høyre trinsefestet som speilbildet av det venstre.","Соберите правый держатель ролика зеркально левому.","Baue den rechten Rollenhalter als Spiegelbild des linken."),unit='H',page=23)
s([],
 ("Press it onto the right motor, in the same two holes.","Trykk det på høyre motor, i de samme to hullene.","Закрепите его на правом моторе, в тех же двух отверстиях.","Drücke ihn an den rechten Motor, in dieselben zwei Löcher."),
 ("Check that both rollers turn freely.","Sjekk at begge trinsene roterer fritt.","Проверьте, что оба ролика свободно вращаются.","Prüfe, ob sich beide Rollen frei drehen."),join='H',page=24)
L=R(28,47)+[51,52,57,58,59]; F=[48,49,50,53,54]
p.set(27,back=[[L,[-150,0,0]],[F,[0,0,-90]]])
p.set(4,pull=[[[7],[55,0,0]],[[9],[120,0,0]]])
p.set(15,pull=[[[34],[-55,0,0]],[[36],[-120,0,0]]])
p.set(24,slide=[[[58],[-120,0,0],[[-165,0,0]]]],eye=[-.8,-.3,1])
p.set(25,pull=[[[57,58],[-80,0,0]],[[60,61],[80,0,0]],[[59],[-170,0,0]],[[62],[170,0,0]]],turned=[57,58],eye=[-.8,-.5,-.75])
p.set(28,eye=[.35,-1.5,.6])
p.set(26,slide=[[[63],[0,-150,0]]])
p.c("EV3 brick instead","EV3-kloss i stedet","Блок EV3 вместо NXT","EV3-Stein stattdessen")
s([74],
 ("Our programs need an EV3 brick. Use it instead of the NXT brick, with ports A to D at the front.","Programmene våre trenger en EV3-kloss. Bruk den i stedet for NXT-klossen, med port A til D foran.","Нашим программам нужен блок EV3. Поставьте его вместо блока NXT, портами A–D вперёд.","Unsere Programme brauchen einen EV3-Stein. Nimm ihn statt des NXT-Steins, mit den Anschlüssen A bis D vorn."),
 ("On each side, use the upright row of three holes nearest ports A to D. The pins go in the top and the bottom hole.","Bruk den loddrette raden med tre hull nærmest port A til D på hver side. Pinnene skal i det øverste og det nederste hullet.","С каждой стороны возьмите вертикальный ряд из трёх отверстий у портов A–D. Штифты входят в верхнее и нижнее отверстия.","Nimm auf jeder Seite die senkrechte Reihe aus drei Löchern bei den Anschlüssen A bis D. Die Stifte kommen in das oberste und das unterste Loch."),
 ("By our calculation it fits and sits 16 mm further back. Nobody has tried it yet.","Etter våre beregninger passer den og sitter 16 mm lenger bak. Ingen har prøvd det ennå.","По нашим расчётам, он подходит и стоит на 16 мм дальше назад. Этого ещё никто не пробовал.","Nach unserer Berechnung passt er und sitzt 16 mm weiter hinten. Noch hat das niemand ausprobiert."),away=[63],slide=[[[74],[0,-150,0]]])
p.done()
# after the audit of 27 December (auditor "sea"): numbers are those that the auditor saw, texts from texts/nxt-driving-base.json
X=p.report()
def every(n,lines):
    for l in range(4): p.st[n-1]['text'][l][:]=[t[l] for t in lines]
every(2,X['T1'])
SWAP=(("right","left"),("høyre","venstre"),("справа","слева"),("rechts","links"))
every(13,[tuple(t[l].replace(*SWAP[l]) for l in range(4)) for t in X['T1']])
for n in (12,13,14,15,17,31): p.set(n,side=True)
HOLE=("the cross hole at the end of the long side","krysshullet ytterst på den lange siden","крестовое отверстие на конце длинной части","das Kreuzloch am Ende der langen Seite")
p.sub(0,"Push the short end of an axle with a stop into the cross hole of","Push the short end of an axle with a stop into "+HOLE[0]+" of",7,16)
p.sub(1,"inn i krysshullet på en","inn i "+HOLE[1]+" av en",7,16)
p.sub(2,"в крестовое отверстие","в "+HOLE[2],7,16)
p.sub(3,"in das Kreuzloch","in "+HOLE[3],7,16)
every(14,[tuple(p.st[2]['text'][l][i] for l in range(4)) for i in (0,1)])
p.re(25,1,("Slide each wheel all the way onto its 8L axle, deep side of the rim outwards. Then pull it 1 to 2 mm back.",)+tuple(p.st[24]['text'][l][0] for l in (1,2,3)))
p.sub(1,"en grå arm","en grå spak",25)
p.sub(2,"передний рычаг","передний кронштейн",8,16,17); p.sub(2,"Оба передних рычага","Оба передних кронштейна",20); p.sub(2,"крестовым концом вперёд","сначала крестовым концом",23)
EV=tuple(a+b for a,b in zip([re.split(r'(?<=[?]) ',t)[0]+' ' for t in X['T4'][0]],('Look at steps 34 and 35 first.','Se på trinn 34 og 35 først.','Сначала посмотрите шаги 34 и 35.','Sieh dir zuerst die Schritte 34 und 35 an.')))
DOWN={'alone':True,'eye':[1,-.12,.1],'arrows':[[[115,-262,0],[115,-213,0]]]}  # straight from the side, so that the right holes stand above the post
p.cut(26,({'refs':[63],'page':20,'stay':[[[63],[0,-150,0]]],'arrows':[]},EV,1,2),
 ({'refs':[],'page':20,'back':[[[63],[0,-110,0],[]]],**DOWN},X['T2'][0],X['T3'][0]))
p.cut(33,({**{k:v for k,v in p.st[32].items() if k not in ('text','chapter')},'slide':[[[74],[0,-110,0],[]]],**DOWN},1,2,3),
 ({'refs':[],'plugs':['28','74:B','1','74:C'],'away':[63],'eye':[.35,-1.5,.6]},X['T5'][0]))
# after the third audit of 27 December (auditor "eva"): numbers are those that the auditor saw, texts from texts/nxt-driving-base-3.json
p.next(); X=p.report('-3')
parts=lambda t:[tuple(x) for x in zip(*(re.split(r'\s*\d\) ',y)[1:] for y in t))]
p.re(1,2,X['N4'][0]); p.re(12,2,tuple(t.replace(*SWAP[l]).replace(*[w.capitalize() for w in SWAP[l]]) for l,t in enumerate(X['N4'][0])))
p.set(19,side=True)
for n,a in ((27,('A, B и C','A, B und C')),(34,('A–D','A bis D'))):
    p.sub(2,'вертикальный ряд из трёх отверстий у портов '+a[0],'вертикальный ряд из трёх отверстий, ближайший к портам '+a[0],n)
    p.sub(3,'die senkrechte Reihe aus drei Löchern bei den Anschlüssen '+a[1],'die senkrechte Reihe aus drei Löchern, die den Anschlüssen '+a[1]+' am nächsten ist',n)
E1,E3=parts(X['N2'][0]); p.re(34,1,E1); p.re(34,3,tuple(t.replace('27','28',1).replace(b,c) for t,b,c in zip(E3,('and 28','og 28','и 28','und 28'),('and 29','og 29','и 29','und 29'))))
C1,C2=parts(X['N3'][0]); every(35,[C1,C2]); p.set(35,cables={'11146':2})
p.re(26,1,tuple(t.replace('35','36').replace('34','35') for t in (p.st[25]['text'][l][0] for l in range(4))))
first=tuple(re.split(r'(?<=[.]) ',p.st[24]['text'][l][0])[0] for l in range(4))
p.cut(25,({'refs':[],'join':[57,58,60,61],'page':19,'pull':[[[57,58],[-80,0,0]],[[60,61],[80,0,0]]],'turned':[57,58],'eye':[-.8,-.5,-.75]},first,X['N5'][0]),
 ({'refs':[59,62],'page':19,'eye':[-.8,-.5,-.75]},2,3))
p.save(front=[0,0,1],finished=34,add=[["an EV3 brick on the same four pins, for our programs","1 15 0 -200 -80 1 0 0 0 1 0 0 0 1 95646.dat"]])
