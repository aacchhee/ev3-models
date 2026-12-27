"""Independent placement script. Stud coordinates. Positive Y is down."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from assembly import part, tilt
info = next(r for r in json.loads((root / '../../../../catalogue.json').read_text(encoding='utf8'))
            if r['id'] == root.name)
rows = ['0 ' + info['profiles'][0]['name'] + ' | static reconstruction',
        '0 Name: model.ldr', '0 Author: Brick Studio, after ' + info['author'],
        '0 // ' + info['url'], '0 // See CREDITS.md for proposed joints and limitations.']
notes = []
both = (-1, 1)
V, W, D = 'yXz', 'zxy', 'xZy'  # pin along Y, pin along Z, gear along Y
BX, BY, BZ = 'zyX', 'zxy', 'Yxz'  # beam along X, Y or Z
# Straight beams: second local axis through holes, third axis along beam.


def p(pid, colour, x, y, z, axis='xyz'):
    part(rows, pid, colour, 20*x, 20*y, 20*z, axis)


def pin(x, y, z, axis='xyz'):
    p(2780, 0, x, y, z, axis)


def step(src, en, nb, ru, de, eye=(.68, -.58, 1), first=1):
    if notes:
        rows.append('0 STEP')
    rows.append('0 // ' + en)
    notes.append(dict(en=en, nb=nb, ru=ru, de=de, source=src, eye=eye, first=first))


def save(front):
    notes[-1]['front'] = front
    (root/'stages.json').write_bytes((json.dumps(notes, ensure_ascii=False, indent=2)+'\n').encode())
    (root/'model.ldr').write_bytes(('\n'.join(rows)+'\n').encode())

front = (.38, -.48, -1)
left = (-.77, -.5, -1)
top = (.2, -1, -.4)
across = 'Zyx'
Ybeam, Xbeam = 'xZy', 'yzx'
from math import cos, sin, radians
cp, sp12 = cos(radians(15)), sin(radians(15))
index12 = (cp,-sp12,0,sp12,cp,0,0,0,1)


step("00:12–00:30",
     "Face the speaker toward you, with ports A–D on your right. On the right side pin the black T with its bar down. Add the double peg. Put two grey pin connectors behind the hanging grey 3×5 L. Leave its black pin projecting. Hidden seats inferred.",
     "Vend høyttaleren mot deg med portene A–D til høyre. Fest den svarte T-en på høyre side med tverrbjelken ned. Sett på dobbeltpinnen. Sett to grå pinnekoblinger bak den grå 3×5-vinkelen som peker ned. La den svarte pinnen stikke ut. Skjulte fester er antatt.",
     "Поверните динамик к себе, порты A–D должны быть справа. Справа закрепите чёрную Т-балку перекладиной вниз. Добавьте двойной штифт. За серым уголком 3×5 с длинным плечом вниз поставьте два серых соединителя. Чёрный штифт выступает наружу. Скрытые крепления предположительны.",
     "Lautsprecher nach vorn und Buchsen A–D nach rechts richten. Rechts das schwarze T mit dem Querbalken unten befestigen. Doppelstift ansetzen. Zwei graue Verbinder hinter dem nach unten zeigenden grauen 3×5-Winkel einsetzen. Schwarzen Stift vorstehen lassen. Verdeckte Sitze sind angenommen.",
     (.72,-.55,-1), 1)
p('95646c01',15,2,-2,19,across)
for y in (-2,-1):
    pin(6,y,14.5,W)
p(60484,0,6,-2,14,'xZy')
p(48989,71,6,0,13,'yXz')
for y in (-2,-1):
    p(87082,71,-2,y,14,W)
p(32526,71,-2,1,13,'xzY')
pin(-1,-3,12.5,W)

step("00:32–01:45",
     "Put one white bend on each side of the upper motor tab. Trap the white L between the short ends. Leave the end crosses free. Fit the two adjacent blue pins and the two black pins in holes 1 and 3 of the foot. Leave room between the bends for the grey bush in step 3. Offer the motor to the EV3 pegs.",
     "Legg en hvit knekt bjelke på hver side av det øvre motorfestet. Legg den hvite vinkelen mellom de korte endene. Hold krysshullene ytterst åpne. Sett inn to blå pinner ved siden av hverandre og to svarte i hull 1 og 3 på foten. Gi plass mellom bjelkene til den grå bøssingen i trinn 3. Før motoren mot pinnene på EV3.",
     "Поставьте по белой изогнутой балке с каждой стороны верхнего ушка мотора. Вставьте белый уголок между короткими концами. Оставьте крайние крестообразные отверстия свободными. Вставьте два синих штифта рядом и два чёрных в отверстия 1 и 3 лапки. Оставьте место между балками для серой втулки из шага 3. Совместите мотор со штифтами EV3.",
     "Je einen weißen Knickträger beidseits der oberen Motorlasche anlegen. Weißen Winkel zwischen die kurzen Enden setzen. Endkreuze frei lassen. Zwei blaue Stifte nebeneinander und zwei schwarze in Loch 1 und 3 des Fußes einsetzen. Platz zwischen den Trägern für die graue Buchse aus Schritt 3 lassen. Motor an die EV3-Stifte führen.",
     left, 2)
# One 95658. Split its two official subassemblies to key the rotor to the pinion.
p('99550c01',15,-2,0,11,'zyX')
p('99617c01',4,-2,0,11,(0,-sp12,-cp, 0,cp,-sp12, 1,0,0))
p(6558,1,0,-3,11,W)
p(32009,15,-7,-3,12,'yZX')
p(32526,15,-11,0,11,'YZx')
for y in (-1,0):
    p(6558,1,-7,y,11,W)
p(32009,15,-7,-3,10,'yZX')
for x in (-11,-9):
    pin(x,0,10.5,W)

step("01:45–03:06",
     "Keep the 36T wheel three holes above the motor axis. Place the two black cross blocks on opposite spoke holes. Between them fit the grey eye on the upper 5L key. Point the two lower blue pegs outward. The hidden shaft and spacer are inferred.",
     "Hold 36T-hjulet tre hull over motoraksen. Sett de to svarte kryssblokkene i motsatte eikehull. Legg det grå øyet mellom dem på den øvre 5L-akselen. La de to nedre blå pinnene peke utover. Skjult aksel og avstandsstykke er antatt.",
     "Разместите колесо 36T на три шага выше оси мотора. Поставьте два чёрных блока в противоположные отверстия колеса. Между ними на верхнюю ось 5L наденьте серую проушину. Нижние синие штифты направьте наружу. Скрытая ось и втулка подобраны по геометрии.",
     "36T-Rad drei Lochabstände über der Motorachse halten. Zwei schwarze Kreuzblöcke an gegenüberliegenden Speichenlöchern anbringen. Graues Auge dazwischen auf die obere 5L-Achse setzen. Untere blaue Stifte nach außen richten. Verdeckte Welle und Buchse sind abgeleitet.",
     front, 1)
p(32498,0,-2,-3,9)
for x in (-3,-1):
    pin(x,-3,8.5,W)
    p(32184,0,x,-3,8)
p(6536,71,-2,-4,8)
p(32073,71,-3,-4,8)
for s in both:
    p(43093,1,-2+1.5*s,-2,8,'xyz' if s<0 else 'XYz')
p(44294,71,-2,-3,10,W)
p(3713,71,-2,-3,11,'xyz')

step("03:06–03:36",
     "Hold the grey 5L vertically in front of the wheel. Pass the lower shaft through the link, bush and 12T into the rotor. Face a tooth gap toward the 36T. Load and backlash are untested.",
     "Hold den grå 5L-bjelken loddrett foran hjulet. Før den nedre akselen gjennom lenken, bøssingen og 12T-hjulet inn i rotoren. Vend en tannluke mot 36T. Belastning og slark er ikke testet.",
     "Держите серую балку 5L вертикально перед колесом. Пропустите нижнюю ось через балку, втулку и шестерню 12T в ротор. Направьте впадину между зубьями к колесу 36T. Нагрузка и люфт не проверены.",
     "Grauen 5L-Träger senkrecht vor das Rad halten. Untere Welle durch Lasche, Buchse und 12T-Ritzel in den Rotor führen. Eine Zahnlücke zum 36T-Rad drehen. Last und Spiel sind ungeprüft.",
     front, 1)
p(32316,71,-2,-1,7,Ybeam)
p(3713,71,-2,0,8,index12)
p(32270,0,-2,0,9,index12)
p(3706,0,-2,0,9.5,(0,cp,-sp12,0,sp12,cp,1,0,0))

step("04:25–05:16",
     "Fit both grey uprights onto the outward blue pegs. Pin the medium motor between the tops, with its output facing you. Fit the grey front crossbar over its two black pins. The upper attachment is inferred.",
     "Sett begge grå stolpene på de blå pinnene som peker ut. Fest den mellomstore motoren mellom toppene med utgangen mot deg. Sett den grå tverrbjelken på de to svarte pinnene. Det øvre festet er antatt.",
     "Наденьте обе серые стойки на выступающие синие штифты. Между верхними концами закрепите средний мотор валом к себе. Наденьте переднюю серую перекладину на два чёрных штифта. Верхнее крепление предположительно.",
     "Beide grauen Stützen auf die nach außen gerichteten blauen Stifte schieben. Mittleren Motor oben dazwischen befestigen, Abtrieb nach vorn. Grauen Querträger auf die beiden schwarzen Stifte stecken. Obere Befestigung abgeleitet.",
     left, 1)
p(99455,71,-2,-7,7.5,'XYz')
for s in both:
    x=-2+2*s
    p(32524,71,x,-5,8,BY)
    for y in (-8,-6):
        pin(x-.5*s,y,8)
for x in (-3,-1):
    pin(x,-7,7.5,W)
p(32316,71,-2,-7,7,Xbeam)

step("05:16–06:36",
     "Use a grey 7L axle across the lift. Hold the two inferred bearing rails level. Fit the tan bevel pair and the black pinion between them as shown. Trial fit only. The visible motor support differs from this bearing layout.",
     "Bruk en grå 7L-aksel på tvers av løftet. Hold de to antatte lagerbjelkene vannrett. Sett de to lysebrune tannhjulene og det svarte drevet mellom dem som vist. Kun prøveoppsett. Motorfestet i filmen er annerledes.",
     "Поперёк подъёмника поставьте серую ось 7L. Удерживайте две предполагаемые опоры горизонтально. Установите между ними пару бежевых конических шестерён и чёрную шестерню по рисунку. Это пробная сборка. В фильме опора мотора выглядит иначе.",
     "Graue 7L-Achse quer durch den Hub setzen. Beide angenommenen Lagerträger waagerecht halten. Die beiden beigefarbenen Kegelräder und das schwarze Ritzel wie gezeigt dazwischen setzen. Nur zur Probe. Die Motorhalterung im Video weicht ab.",
     (.75,-.55,-1), 1)
for x in (-5,1):
    p(32524,71,x,-7,6,BZ)
    pin(-4.5 if x<0 else .5,-7,8)
p(4519,71,-2,-7,7,W)
p(6589,19,-2,-7,5.85,'XyZ')
p(44294,71,-2,-7,5,tilt('xyz',15))
p(6589,19,-2.85,-7,5,tilt(across,15))
p(32270,0,0,-7,5,tilt(across,15))
p(3713,71,-4,-7,5,tilt('Zyx',15))

step("06:45–07:16",
     "On the second large motor fit the two red 2×4 angles side by side on the same lug face. Keep the long limbs parallel. Seat blue axle ends in the red tips, pegs toward the frame. The centre fastening is inferred.",
     "Sett to røde 2×4-vinkler ved siden av hverandre på samme side av festet på den andre store motoren. Hold de lange armene parallelle. Sett de blå akselendene i de røde spissene med tappene mot rammen. Midtfestet er antatt.",
     "На одной стороне ушка второго большого мотора поставьте рядом два красных уголка 2×4. Длинные плечи параллельны. Вставьте синие полуоси крестом в концы уголков, штифтами к раме. Среднее крепление предположительно.",
     "Beide roten 2×4-Winkel nebeneinander auf dieselbe Laschenseite des zweiten großen Motors setzen. Lange Schenkel parallel halten. Blaue Kreuzenden in die roten Spitzen stecken, Stifte zum Rahmen. Mittlere Befestigung abgeleitet.",
     (1,.65,-.35), 7)
p(95658,15,-10,-1,0,'xYZ')
for z in (2,4):
    pin(-9.5,2,z)
p(6558,1,-10,2,3)
for z in (1,3):
    p(32140,4,-9,5,z,'zXY')
    p(43093,1,-8.5,5,z,'XYz')

step("07:18–07:50",
     "Press the short edge of the 5×7 frame onto the two blue pegs. Pin the white 15L rails on top through holes 1 and 7 from the motor. Join the two black pins of the white foot to the motor’s end row.",
     "Trykk kortsiden av 5×7-rammen på de to blå tappene. Fest de hvite 15L-skinnene oppå i hull 1 og 7 fra motoren. Før de to svarte pinnene fra den hvite foten inn i enderaden på motoren.",
     "Надвиньте короткую сторону рамы 5×7 на два синих штифта. Закрепите сверху белые направляющие 15L в отверстиях 1 и 7 от мотора. Вставьте два чёрных штифта белой лапки в торцевой ряд мотора.",
     "Kurze Seite des 5×7-Rahmens auf beide blauen Stifte drücken. Weiße 15L-Schienen oben in Loch 1 und 7 vom Motor aus feststecken. Beide schwarzen Stifte des weißen Fußes in die Endreihe am Motor stecken.",
     (.55,-1,-.6), 7)
p(64179,71,-5,5,2,'zyX')
for z in (0,4):
    for x in (-8,-2):
        pin(x,4.5,z,V)
    p(32278,15,-1,4,z,'zyX')

step("08:05–08:24",
     "Stand the two 5×7 frames upright, three hole pitches apart. Put one grey four-pin elbow on each long side of the frame nearest the motor. Two pegs per elbow point down to the rails. Keep this unit separate.",
     "Reis to 5×7-rammer med tre hullavstander mellom dem. Sett en grå vinkel med fire tapper på hver langside av rammen nærmest motoren. To tapper på hver vinkel peker ned mot skinnene. Hold enheten løs.",
     "Поставьте две рамы 5×7 вертикально на расстоянии трёх шагов. По обе стороны ближней к мотору рамы поставьте серые уголки с четырьмя штифтами. Два штифта каждого направьте вниз к рельсам. Пока не крепите к основанию.",
     "Zwei 5×7-Rahmen mit drei Lochabständen aufrecht stellen. An beide Längsseiten des motornahen Rahmens je einen grauen Vierstiftwinkel setzen. Je zwei Stifte zeigen nach unten zu den Schienen. Einheit vorerst getrennt lassen.",
     (-1,-.4,-.65), 9)
p(64179,71,7,0,2,BY)
for z in (0,4):
    p(55615,71,6,3,z,'zyX')
p(64179,71,10,0,2,BY)

step("08:25–09:05",
     "Fit the short end of the bent white tie inside the far frame before closing the top. Bridge the frames with two red 2×4 angles. The blue ends lie diagonally opposite. Keep the two motor pins exposed. Their seats are inferred.",
     "Sett den korte enden av den hvite knekte bjelken på innsiden av den bortre rammen før toppen lukkes. Koble rammene sammen med to røde 2×4-vinkler. Blå ender står diagonalt mot hverandre. Hold begge motorpinnene fri. Festene er antatt.",
     "До закрытия верха установите короткое плечо белой изогнутой связи внутри дальней рамы. Соедините рамы двумя красными уголками 2×4. Синие концы стоят по диагонали. Оставьте два штифта для мотора открытыми. Посадка предположительна.",
     "Kurzen Schenkel der weißen Strebe innen am hinteren Rahmen anbringen, bevor die Oberseite geschlossen wird. Zwei rote 2×4-Winkel über beide Rahmen setzen. Blaue Enden diagonal gegenüber. Beide Motorstifte frei lassen. Sitze abgeleitet.",
     (.6,-1,.7), 9)
for x,z,d in [(7,1,1),(10,3,-1)]:
    p(32140,4,x,-4,z,'zYx' if d==1 else 'ZYX')
    p(43093,1,x,-3.5,z,'Yxz')
    for dz in (0,d):
        pin(x+3*d,-3.5,z+dz,V)
p(32009,15,9,-5,4,'yxZ')
p(43093,1,9.5,-1,4,'XYz')
pin(9.5,-3,4)
pin(8.5,-5,10)
p(43093,1,8.5,-5,12)

step("09:15–10:19",
     "Fit blue axle pins through the end crosses of both dark blocks. Trap the worm between two yellow half bushes in the outer round holes. Align the knob and 24T as drawn. The teeth touch the supports during the simulated turn. Do not drive.",
     "Sett blå akselpinner gjennom krysshullene ytterst i begge mørke blokker. Sett snekken mellom to gule halvbøssinger i de ytre runde hullene. Rett inn knotten og 24T som vist. Tennene treffer festene i simuleringen. Ikke kjør.",
     "Вставьте синие полуоси в крайние крестообразные отверстия тёмных блоков. Удерживайте червяк между двумя жёлтыми полувтулками на оси в крайних круглых отверстиях. Совместите ручку и колесо 24T по рисунку. При расчётном повороте зубья задевают опоры. Не запускайте.",
     "Blaue Achsstifte durch die Endkreuze beider dunklen Blöcke stecken. Schnecke zwischen zwei gelben Halbbuchsen in den äußeren Rundlöchern halten. Knopf und 24T wie gezeigt ausrichten. Die Zähne treffen in der Simulation auf die Träger. Nicht antreiben.",
     (.35,-.4,-1), 9)
for y in (-2,2):
    p(42003,72,9,y,-1,'ZXy')
    p(43093,1,10,y,-.5,'Zyx')
# Rotate all the keyed worm parts about Y by +45 degrees.
# On the pitch section the two flanks straddle the cardinal tooth.
h = 2**-.5
worm_axis = (h,-h,0, 0,0,1, -h,-h,0)
worm_key = (0,-h,h, 1,0,0, 0,h,h)
p(3707,0,8,-1.5,-1,worm_key)
p(4716,71,8,0,-1,worm_axis)
for y in (-1.25,1.25):
    p('32123b',14,8,y,-1,worm_axis)
p(3713,71,8,-3,-1,worm_axis)
p(32072,0,8,-4,-1,worm_axis)
p('3648b',72,10,0,-1)
p(3705,0,10,0,.5,W)

step("10:19–11:09",
     "Fit the keyed link behind the white lever. Pin the red contact bar to its free end. Keep the tower loose while engaging the white tie at the first motor. Seat the two grey elbows in rail holes 13 and 15. Check assembly order before pressing.",
     "Fest koblingen med krysshull bak den hvite armen. Fest den røde trykkbjelken i den frie enden. Hold tårnet løst mens den hvite bjelken kobles til første motor. Fest de grå vinklene i hull 13 og 15 på skinnene. Kontroller rekkefølgen før du trykker.",
     "Установите звено с крестообразным отверстием за белым рычагом. Закрепите на его конце красную планку. Сначала совместите белую связь с первым мотором, не фиксируя башню. Установите серые уголки в отверстия 13 и 15 направляющих. Перед нажатием проверьте порядок сборки.",
     "Kreuzlochlasche hinter den weißen Hebel setzen. Rote Druckleiste am freien Ende befestigen. Turm lose halten und weiße Strebe am ersten Motor ansetzen. Graue Winkel in Schienenloch 13 und 15 setzen. Vor dem Andrücken Reihenfolge prüfen.",
     (.6,-.7,-1), 1)
p(32526,15,12,-4,1,'Xzy')
p(60483,0,10,0,2,'yzx')
pin(11,0,1.5,W)
p(32523,4,12,-2,0,Ybeam)
for y in (-3,-1):
    pin(12,y,.5,W)

step("11:33",
     "Start the driven jaw separately. Press the round ends of eight blue axle pins into the 40-tooth wheel, in four adjacent pairs. All crosses face the egg. Pass a black 6L axle into the centre with its end flush on the pin side.",
     "Bygg drivskålen separat. Trykk runde ender på åtte blå akselpinner parvis inn i hjulet med 40 tenner. La alle kryss vende mot egget. Før svart 6L gjennom midten i flukt med hjulflaten mot pinnene.",
     "Отдельно соберите ведущую чашку. Вставьте круглые концы восьми синих штифтов четырьмя парами в колесо на 40 зубьев. Кресты направьте к яйцу. Вставьте чёрную ось 6L в центр заподлицо с лицевой стороной.",
     "Antriebsschale separat bauen. Runde Enden von acht blauen Achsstiften paarweise ins 40er-Rad drücken. Kreuze zum Ei richten. Schwarze 6L-Achse bündig zur Radfläche auf der Stiftseite einschieben.",
     (1,-.35,.3), 13)
p(3649, 71, -8, -1, 0, across)
p(3706, 0, -10.5, -1, 0)
ring = [(s*.5,t*1.5) for s in both for t in both]
ring += [(z,y) for y,z in ring]
for y,z in ring:
    p(43093, 1, -7.5, y-1,z)

step("12:02",
     "Slide a yellow half bush onto each blue cross. Bridge each pair with one black flexible connector. The four soft faces form a shallow cup. Check that every corner holds equally.",
     "Skyv en gul halvbøssing på hvert blått kryss. Forbind hvert par med ett svart fleksibelt ledd. De fire myke flatene danner en grunn skål. Sjekk likt feste i hvert hjørne.",
     "Наденьте на каждый крест жёлтую полувтулку. Каждую пару соедините чёрной гибкой муфтой. Получится неглубокая чашка. Проверьте, что все четыре опоры держатся одинаково.",
     "Über jedes blaue Kreuz eine gelbe Halbbuchse schieben. Paare mit je einem schwarzen flexiblen Verbinder überbrücken. Die vier weichen Flächen bilden eine flache Schale. Gleichmäßigen Halt prüfen.",
     (1,-.35,.3), 13)
for y,z in ring:
    p('32123b',14,-7.25,y-1,z,across)
for s in both:
    p(45590, 0, -6.5, -1.5, s*1.5, 'yzx')
    p(45590, 0, -6.5, s*1.5-1, -.5, 'zYx')

step("12:42–13:07",
     "On the second 40T wheel, space four tan pins a quarter turn apart. Connect the centre blue pin to a fifth tan pin with the grey sleeve. Fit the red axle joiner. Keep the axle opening clear.",
     "Sett fire lysebrune pinner med en kvart omdreining mellom hver på det andre 40T-hjulet. Koble den blå midtpinnen til en femte lysebrun pinne med den grå hylsen. Sett på den røde akselskjøten. Hold åpningen fri.",
     "Разместите четыре бежевых штифта через четверть оборота на втором колесе 40T. Серой втулкой соедините синий центральный штифт с пятым бежевым. Наденьте красную муфту. Оставьте отверстие под ось открытым.",
     "Vier beige Stifte im Viertelkreisabstand am zweiten 40T-Rad einsetzen. Blauen Mittelstift über die graue Hülse mit einem fünften beigen Stift verbinden. Roten Achsverbinder ansetzen. Öffnung für die Achse frei lassen.",
     (-.9,-.5,-.4), 15)
jaw = 1.05  # neutral pose. Loaded contact and spindle height are unresolved.
p(3649,71,jaw,-1,0,across)
for y,z in ((-.5,-1.5),(1.5,-.5),(.5,1.5),(-1.5,.5)):
    p(3749,19,jaw-.5,y-1,z,'XYz')
p(43093,1,jaw+.5,-1,0,'XYz')
p(62462,71,jaw+1.5,-1,0)
p(3749,19,jaw+2.5,-1,0)
p(59443,4,jaw+3.5,-1,0,across)

step("13:07–13:22",
     "Fit the driven cup on the large motor. Thread the remaining 7L spindle through the two tower bearings and into the red joiner. This inferred hole pair aligns the cup axes. The red lever only pushes. Its loaded contact is unverified.",
     "Sett drivskålen på den store motoren. Før den siste 7L-spindelen gjennom de to tårnlagrene og inn i den røde skjøten. Det antatte hullparet retter inn skålene. Den røde armen skyver bare. Kontakt under last er ikke verifisert.",
     "Поставьте ведущую чашку на большой мотор. Через две опоры башни введите оставшуюся ось 7L в красную муфту. Выбор отверстий предположителен и совмещает оси чашек. Красный рычаг только толкает. Контакт под нагрузкой не проверен.",
     "Antriebsschale am großen Motor anbringen. Übrige 7L-Spindel durch beide Turmlager in den roten Verbinder führen. Das angenommene Lochpaar richtet die Schalen aus. Der rote Hebel drückt nur. Kontakt unter Last ungeprüft.",
     (.44,-.47,-1), 1)
p(44294,71,jaw+7,-1,0)

step("13:32–14:02",
     "Make the marker fork separately. Stand the two grey 9L bars parallel. Separate them with yellow 3L bars at holes 2 and 7 from the top. Set the yellow bars upright. Use long pins through their middle and upper holes. Pin a white angle alongside the lower bar with the foot pointing forward.",
     "Lag pennegaffelen separat. Sett to grå 9L parallelt. Legg gule 3L mellom dem i hull 2 og 7 ovenfra. Reis de gule bjelkene. Bruk lange pinner i midtre og øvre hull. Sett en hvit vinkel på siden nederst med foten fremover.",
     "Отдельно соберите вилку для фломастера. Параллельно поставьте серые 9L. Между ними поставьте жёлтые 3L во второе и седьмое отверстия сверху. Поставьте жёлтые балки вертикально, длинные штифты в среднее и верхнее отверстия. Внизу сбоку закрепите белый уголок носком вперёд.",
     "Stifthalter separat bauen. Zwei graue 9L parallel stellen. Gelbe 3L bei Loch 2 und 7 von oben dazwischen legen. Gelbe Balken hochkant stellen. Lange Stifte in die mittleren und oberen Löcher stecken. Weißen Winkel unten seitlich befestigen, Fuß nach vorn.",
     left, 17)
for x in (-3,-1):
    p(40490,71,x,-7,3,BY)
for y in (-10,-5):
    p(32523,14,-2,y,3,BY)
    for dy in (-1,0):
        p(6558,1,-2,y+dy,3)
p(32526,15,-4,-6,3,'ZXy')
for y in (-4,-3):
    pin(-3.5,y,3)

step("14:02–14:17",
     "Before inserting the fork axle, pin the round end of the short black link to the left grey arm one hole above the pivot. Align its cross with the pivot. This key is inferred.",
     "Før gaffelakselen settes inn, fest den runde enden av den korte svarte lenken i venstre grå arm ett hull over leddet. Rett krysshullet inn mot leddet. Denne koblingen er antatt.",
     "До установки оси вилки закрепите круглый конец короткого чёрного звена на левой серой балке на одно отверстие выше шарнира. Совместите крестообразное отверстие с осью. Это предполагаемая связь.",
     "Vor dem Einsetzen der Gabelachse das runde Ende der kurzen schwarzen Lasche ein Loch über dem Drehpunkt am linken grauen Arm befestigen. Kreuzloch am Drehpunkt ausrichten. Kopplung abgeleitet.",
     left, 17)
p(60483,0,-4,-7,3,'ZxY')
pin(-3.5,-8,3)

step("14:17–14:57",
     "Set the 20T opposite the 12T on the two-stud centres. Slide the 8L through the fork, link and bearings. The supports and reduction are inferred. Sudanov adds a marker and elastic by hand. These and the egg are omitted. Keep this study unpowered.",
     "Plasser 20T mot 12T med to hullavstander mellom aksene. Før 8L-akselen gjennom gaffel, lenke og lagre. Festene og utvekslingen er antatt. Sudanov setter på tusj og strikk for hånd. Disse og egget er utelatt. Ikke koble til strøm.",
     "Поставьте колесо 20T напротив 12T с расстоянием между осями в два шага. Вставьте ось 8L через вилку, звено и опоры. Опоры и передача предположительны. Суданов вручную добавляет маркер и резинку. Они и яйцо не показаны. Не включайте моторы.",
     "20T dem 12T mit zwei Lochabständen zwischen den Achsen gegenüberstellen. 8L-Achse durch Gabel, Lasche und Lager führen. Lagerung und Übersetzung sind abgeleitet. Sudanov setzt Stift und Gummiband von Hand ein. Beide und das Ei fehlen hier. Nicht mit Strom betreiben.",
     front, 1)
p(18575,0,0,-7,3,across)
p(3707,0,-2,-7,3)

save([.38, -.54, -1])
