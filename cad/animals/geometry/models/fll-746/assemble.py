"""Tidepool Crab, our own design. +Y down, -Z to the front (the speaker side of the EV3), 20 LDU per stud. The crab walks along X."""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ownguide import build, cable
from walkers import KIT, SIDES, p, step

# Beams along X and pins along Z.
BEAM, PIN = "yzx", "zxy"
ENDS = (-1, 1)  # front, rear


def turned(angle):
    """A gear or bush on an axle along Z, turned about its own axis."""
    c, s = cos(radians(angle)), sin(radians(angle))
    return c, -s, 0, s, c, 0, 0, 0, 1


def rod(angle):
    """An axle along Z, turned about its own axis."""
    c, s = cos(radians(angle)), sin(radians(angle))
    return 0, c, -s, 0, s, c, 1, 0, 0


def red(x, y, e):
    return p(32054, 4, x*80, y, e*100, "ZxY" if e > 0 else "zxy")


def middle_leg(d, e):
    return p(32009, 71, d*180, 160, e*60, BEAM if d > 0 else "yZX")


ev3 = p(95646, 15, 0, 0, 0, "Zyx")
motor = p(99455, 15, 80, 200, -90, "yXz")
steps = [
    step([ev3],
         "You need sets 45544 and 45560 and one 25 cm cable. Put the battery into the EV3 now. The front of the crab is the side of the EV3 with the speaker."
         "|Du trenger settene 45544 og 45560 og én kabel på 25 cm. Sett batteriet i EV3-klossen nå. Forsiden av krabben er siden av EV3-klossen med høyttaleren."
         "|Нужны наборы 45544 и 45560 и один кабель 25 см. Вставьте батарею в блок EV3 сейчас. Передняя сторона краба та сторона блока EV3, где динамик."
         "|Du brauchst die Sets 45544 und 45560 und ein 25-cm-Kabel. Setze die Batterien oder den Akku jetzt in den EV3 ein. Vorn ist bei der Krabbe die Seite des EV3 mit dem Lautsprecher.",
         eye=(.6, -.5, -1)),
    step([p(41239, 71, 80, 100, -100, "Xzy")] + [red(1, y, -1) for y in (0, 20)],
         "Turn the EV3 upside down. Stand a grey 13L beam on the speaker side, near ports A–D. Push red pins through its holes 2 and 3, counted from below. They go into the lowest corner hole of the EV3 and the hole above it."
         "|Snu EV3-klossen opp ned. Sett en grå 13L-bjelke på høyttalersiden, nær portene A–D. Skyv røde pinner gjennom hull 2 og 3 i den, talt nedenfra. De går inn i det nederste hjørnehullet på EV3-klossen og hullet over."
         "|Переверните блок EV3 вверх дном. Поставьте на стороне динамика серую балку 13L, у портов A–D. Вставьте красные штифты через её отверстия 2 и 3, считая снизу. Они входят в нижнее угловое отверстие блока EV3 и в отверстие над ним."
         "|Drehe den EV3 auf den Kopf. Stelle an die Seite mit dem Lautsprecher einen grauen 13L-Balken, nahe den Anschlüssen A–D. Stecke rote Stifte durch seine Löcher 2 und 3, von unten gezählt. Sie kommen in das unterste Eckloch des EV3 und das Loch darüber.",
         flip=True, pull=[(1, (0, 0, -70)), ((2, 3), (0, 0, -150))]),
    step([p(40490, 71, -80, 80, -100, "Xzy")] + [red(-1, y, -1) for y in (0, 20)],
         "Stand a grey 9L beam next to it, near ports 1–4. Push red pins through its holes 1 and 2, counted from below."
         "|Sett en grå 9L-bjelke ved siden av, nær portene 1–4. Skyv røde pinner gjennom hull 1 og 2 i den, talt nedenfra."
         "|Рядом, у портов 1–4, поставьте серую балку 9L. Вставьте красные штифты через её отверстия 1 и 2, считая снизу."
         "|Stelle daneben einen grauen 9L-Balken auf, nahe den Anschlüssen 1–4. Stecke rote Stifte durch seine Löcher 1 und 2, von unten gezählt.",
         flip=True, pull=[(1, (0, 0, -70)), ((2, 3), (0, 0, -150))]),

    step([p(40490, 71, 0, 140, -80, BEAM), p(3705, 0, 0, 140, -90, rod(7.5))] + [p(3713, 71, 0, 140, z, turned(7.5)) for z in (-60, -100)] +
         [p("3648b", 72, 0, 140, -120, turned(7.5))],
         "Build the middle gear. Push a black 4L axle through the middle hole of a grey 9L beam, 1L out at the rear, 2L at the front. Push a grey bush onto the rear end, another and a 24-tooth gear onto the front end."
         "|Bygg det midterste tannhjulet på bordet. Skyv en svart 4L-aksel gjennom det midterste hullet i en grå 9L-bjelke til 1L stikker ut bak og 2L foran. Skyv en grå bøssing på den bakre enden, og en grå bøssing og et tannhjul med 24 tenner på den fremre enden."
         "|Соберите на столе среднюю шестерню. Проденьте чёрную ось 4L через среднее отверстие серой балки 9L так, чтобы сзади торчало 1L, а спереди 2L. На задний конец наденьте серую втулку, на передний серую втулку и шестерню с 24 зубьями."
         "|Baue auf dem Tisch das mittlere Zahnrad. Schiebe eine schwarze 4L-Achse durch das mittlere Loch eines grauen 9L-Balkens, bis hinten 1L und vorn 2L herausschauen. Stecke auf das hintere Ende eine graue Buchse, auf das vordere eine graue Buchse und ein Zahnrad mit 24 Zähnen.",
         unit="idler", flip=True, pull=[((1, 2), (0, 0, 0)), (3, (0, 0, 70)), (4, (0, 0, -60)), (5, (0, 0, -110))]),
    step([p(44294, 71, d*80, 140, -60, "zXY") for d in SIDES] + [p(3649, 71, d*80, 140, -120) for d in SIDES],
         "Push one grey 40-tooth gear onto one end of each of two grey 7L axles, level with the axle."
         "|Skyv ett grått tannhjul med 40 tenner på den ene enden av hver av to grå 7L-aksler, jevnt med akselen."
         "|На один конец двух серых осей 7L наденьте по серой шестерне с 40 зубьями вровень с торцом."
         "|Stecke auf ein Ende von zwei grauen 7L-Achsen je ein graues Zahnrad mit 40 Zähnen, bündig mit der Achse.",
         unit="shafts", flip=True),
    step([], "Hold the middle gear between the front beams, beam inside. From the front push both axles through the front beams and the inner beam's end holes. Counted from below: hole 9 of the 13L, hole 8 of the 9L beam. Stop before the teeth meet."
         "|Hold det midterste tannhjulet mellom de fremre bjelkene, med 9L-bjelken på innsiden. Skyv begge tannhjulsakslene forfra gjennom de fremre bjelkene og endehullene i denne 9L-bjelken. Talt nedenfra bruker du hull 9 i 13L-bjelken og hull 8 i 9L-bjelken. Stopp før tennene møtes."
         "|Держите среднюю шестерню между передними балками, её балка 9L с внутренней стороны. Спереди проденьте обе оси с шестернями через передние балки и крайние отверстия этой балки 9L. Считая снизу, это отверстие 9 балки 13L и отверстие 8 балки 9L. Остановитесь, пока зубья не сошлись."
         "|Halte das mittlere Zahnrad zwischen die vorderen Balken, seinen 9L-Balken innen. Schiebe beide Zahnradachsen von vorn durch die vorderen Balken und die Endlöcher dieses 9L-Balkens. Von unten gezählt nimmst du Loch 9 des 13L-Balkens und Loch 8 des 9L-Balkens. Halte an, bevor sich die Zähne treffen.",
         join=["idler", "shafts"], slide=[("idler", (0, 90, 0), [(d*80, 140, -80) for d in SIDES])], pull=[("shafts", (0, 0, -170))], flip=True),
    step([], "Turn each big gear until one of its four cross holes is straight below the axle. Push them in, so that all teeth mesh. If a hole has moved aside, pull that gear forward, turn it by one tooth and push it in again."
         "|Drei hvert av de store tannhjulene til ett av de fire krysshullene er rett under akselen. Skyv dem nå helt inn, så alle tennene griper inn i hverandre. Hvis et hull har flyttet seg til siden, trekker du det tannhjulet frem, dreier det én tann og skyver det inn igjen."
         "|Поверните каждую большую шестерню так, чтобы одно из её четырёх крестовых отверстий было точно под осью. Теперь задвиньте обе до конца, чтобы все зубья вошли в зацепление. Если отверстие сместилось в сторону, выдвиньте эту шестерню, поверните её на один зуб и задвиньте снова."
         "|Drehe jedes große Zahnrad, bis eins seiner vier Kreuzlöcher genau unter der Achse liegt. Schiebe sie jetzt ganz hinein, sodass alle Zähne greifen. Ist ein Loch zur Seite gewandert, ziehe dieses Zahnrad nach vorn, drehe es um einen Zahn und schiebe es wieder hinein.",
         flip=True, eye=(.12, .12, -1), arrows=[[(d*80, 55, -160), (d*80, 114, -132)] for d in SIDES],
         second=dict(eye=(0, 0, -1), show=["3649"], wrong=[((80, 140, -120), 18)], arrows=[[(d*80, 55, -160), (d*80, 112, -132)] for d in SIDES], zoom=25)),
    step([p(3749, 19, d*80, 120, -130, PIN) for d in SIDES] + [p(32278, 15, 0, 120, -140, BEAM)],
         "Push the cross end of a tan axle pin into the cross hole below each big gear's axle. Press a white 15L beam onto both pins with holes 4 and 12. If it does not fit, set one gear again as in step 7."
         "|Skyv kryssenden av en beige akselpinne inn i krysshullet under akselen i hvert store tannhjul. Trykk en hvit 15L-bjelke på begge pinnene med hull 4 og 12. Hvis den ikke passer, stiller du det ene tannhjulet på nytt som i trinn 7."
         "|Вставьте бежевый осевой штифт крестовым концом в крестовое отверстие под осью каждой большой шестерни. Наденьте на оба штифта белую балку 15L отверстиями 4 и 12. Если она не подходит, установите одну шестерню заново, как на шаге 7."
         "|Stecke das Kreuzende eines beigen Achsstifts in das Kreuzloch unter der Achse jedes großen Zahnrads. Drücke einen weißen 15L-Balken mit Loch 4 und 12 auf beide Stifte. Passt er nicht, setze ein Zahnrad neu ein wie in Schritt 7.",
         flip=True, eye=(.6, .35, -1)),
    step([p(3713, 71, d*80, 140, -60) for d in SIDES] + [p(59443, 4, d*80, 140, 10) for d in SIDES],
         "Push a grey bush from behind onto each gear axle, up to the 9L beam. Then push a red axle joiner halfway onto each axle end."
         "|Skyv en grå bøssing bakfra på hver tannhjulsaksel, helt inn til 9L-bjelken. Skyv så en rød akselkobling halvveis på hver akselende."
         "|Сзади наденьте на каждую ось с шестернёй серую втулку вплотную к балке 9L. Затем на каждый конец осей наденьте до половины красную муфту."
         "|Schiebe von hinten auf jede Zahnradachse eine graue Buchse, bis an den 9L-Balken. Stecke dann auf jedes Achsende zur Hälfte einen roten Achsverbinder.",
         flip=True, pull=[((1, 2), (0, 0, 105)), ((3, 4), (0, 0, 115))]),
    step([p(40490, 71, d*80, 80, 100, "Xzy") for d in SIDES] + [red(d, y, 1) for d in SIDES for y in (0, 20)],
         "Stand two grey 9L beams on the rear side, like the front ones. Push red pins through holes 1 and 2 of each beam, counted from below."
         "|Sett to grå 9L-bjelker på baksiden på samme måte. Skyv røde pinner gjennom hull 1 og 2 i hver bjelke, talt nedenfra."
         "|Так же поставьте сзади две серые балки 9L. Вставьте красные штифты через отверстия 1 и 2 каждой балки, считая снизу."
         "|Stelle an die Rückseite genauso zwei graue 9L-Balken. Stecke rote Stifte durch Loch 1 und 2 jedes Balkens, von unten gezählt.",
         flip=True, pull=[((1, 2), (0, 0, 70)), (range(3, 7), (0, 0, 150))]),
    step([p(3706, 0, d*80, 140, 70, "zXY") for d in SIDES] + [p(60483, 0, d*80, 140, 120, "xzY") for d in SIDES],
         "Build two cranks on the table. Push the cross hole of a black 2L beam onto one end of a black 6L axle, level with the axle."
         "|Bygg to sveiver på bordet. Skyv krysshullet i en svart 2L-bjelke på den ene enden av en svart 6L-aksel, jevnt med akselen."
         "|Соберите на столе два кривошипа. Наденьте чёрную балку 2L крестовым отверстием на конец чёрной оси 6L вровень с торцом."
         "|Baue auf dem Tisch zwei Kurbeln. Stecke das Kreuzloch eines schwarzen 2L-Balkens auf ein Ende einer schwarzen 6L-Achse, bündig mit der Achse.",
         unit="cranks", flip=True),
    step([p(3713, 71, d*80, 140, 80) for d in SIDES],
         "Hold a grey bush inside at hole 8 of each rear beam, counted from below. Push each crank from behind through beam and bush into the red joiner. The round holes of both cranks are straight below the axles, like the tan pins in front."
         "|Hold en grå bøssing på innsiden av hver bakre bjelke, ved hull 8 talt nedenfra. Skyv hver sveiv bakfra gjennom bjelken og bøssingen inn i den røde koblingen. Det runde hullet i begge sveivene er rett under akselen, akkurat som de beige pinnene foran."
         "|Держите серую втулку с внутренней стороны каждой задней балки у отверстия 8, считая снизу. Сзади проденьте каждый кривошип через балку и втулку в красную муфту. Круглое отверстие обоих кривошипов точно под осью, как бежевые штифты спереди."
         "|Halte an die Innenseite jedes hinteren Balkens eine graue Buchse, an Loch 8 von unten gezählt. Schiebe jede Kurbel von hinten durch Balken und Buchse in den roten Verbinder. Das runde Loch beider Kurbeln liegt genau unter der Achse, wie die beigen Stifte vorn.",
         join=["cranks"], slide=[((d,), (0, 60, 0), [(80*x, 150, 80)]) for d, x in ((1, 1), (2, -1))], pull=[("cranks", (0, 0, 130))], flip=True, eye=(-1, .75, -.42)),

    step([p(32278, 15, 0, 160, e*80, BEAM) for e in ENDS] + [p(2780, 0, d*80, 160, e*90, PIN) for e in ENDS for d in SIDES],
         "Now two white 15L beams. Push black pins from outside into holes 4 and 12 of each one."
         "|Så to hvite 15L-bjelker. Skyv svarte pinner utenfra inn i hull 4 og 12 i hver av dem."
         "|Теперь две белые балки 15L. Снаружи вставьте в каждую чёрные штифты в отверстия 4 и 12."
         "|Jetzt zwei weiße 15L-Balken. Stecke von außen in jeden schwarze Stifte in Loch 4 und 12.",
         unit="rails", flip=True),
    step([], "Lower one white beam between the grey beams and press it from inside onto the two front beams. Press the other one onto the two rear beams. The pins go into the hole above the axle."
         "|Senk den ene hvite bjelken ned mellom de grå bjelkene, og trykk den innenfra på de to fremre bjelkene. Trykk den andre på de to bakre bjelkene. Pinnene går i hullet over akselen."
         "|Опустите одну белую балку между серыми и прижмите её изнутри к двум передним балкам. Другую прижмите к двум задним балкам. Штифты идут в отверстие над осью."
         "|Senke einen weißen Balken zwischen die grauen Balken und drücke ihn von innen an die zwei vorderen Balken. Drücke den anderen an die zwei hinteren Balken. Die Stifte kommen in das Loch über der Achse.",
         join=["rails"], slide=[(f"rails {side}", (0, 100, -40*e), [(d*80, 160, 90*e) for d in SIDES]) for side, e in (("front", -1), ("rear", 1))],
         flip=True),
    step([p(2780, 0, d*x, 160, -70, PIN) for d in SIDES for x in (120, 140)] + [middle_leg(d, -1) for d in SIDES],
         "From inside push black pins into the last two holes at both ends of the inner front beam. For the middle legs press on grey double bent beams, with the two round holes at the bend of the long part. Short parts outside, pointing up."
         "|Skyv svarte pinner innenfra inn i de to siste hullene i begge ender av den innerste hvite bjelken foran. Trykk en grå dobbeltbøyd bjelke på hvert par som et midtre bein, med de to runde hullene ved bøyen i den lange delen. De korte delene er ytterst og peker opp."
         "|Изнутри вставьте чёрные штифты в два последних отверстия на обоих концах внутренней белой балки спереди. На каждую пару наденьте как среднюю ногу серую балку с двойным изгибом двумя круглыми отверстиями длинной части у самого изгиба. Короткие части снаружи и смотрят вверх."
         "|Stecke von innen schwarze Stifte in die letzten zwei Löcher an beiden Enden des inneren weißen Balkens vorn. Drücke auf jedes Paar als mittleres Bein einen grauen, doppelt gebogenen Balken, mit den zwei runden Löchern direkt an der Biegung in seinem langen Teil. Die kurzen Teile sind außen und zeigen nach oben.",
         flip=True, pull=[(range(1, 5), (0, 0, 50)), ((5, 6), (0, 0, 100))]),
    step([p(2780, 0, d*x, 160, 70, PIN) for d in SIDES for x in (120, 140)] + [middle_leg(d, 1) for d in SIDES],
         "Do the same at the rear white beam."
         "|Gjør det samme ved den bakre hvite bjelken."
         "|Сделайте то же самое на задней белой балке."
         "|Mache das Gleiche am hinteren weißen Balken.",
         flip=True, pull=[(range(1, 5), (0, 0, -50)), ((5, 6), (0, 0, -100))]),
    step([p(60485, 71, d*180, 240, 0, "zXY") for d in SIDES] + [p(3713, 71, d*180, 240, e*80) for d in SIDES for e in ENDS],
         "Push a grey 9L axle through the cross holes at the tips of each pair of legs. Push a grey bush onto both axle ends, up to the leg. Each pair is now one wide foot."
         "|Skyv en grå 9L-aksel gjennom krysshullene i tuppen av hvert beinpar. Skyv en grå bøssing på begge akselendene, helt inn til beinet. Hvert par er nå én bred fot."
         "|Проденьте серую ось 9L через крестовые отверстия на концах каждой пары ног. На оба конца оси наденьте серые втулки вплотную к ногам. Каждая пара теперь одна широкая стопа."
         "|Schiebe eine graue 9L-Achse durch die Kreuzlöcher an den Spitzen jedes Beinpaars. Stecke auf beide Achsenden eine graue Buchse, bis an das Bein. Jedes Paar ist jetzt ein breiter Fuß.",
         flip=True),
    step([p(2780, 0, 80, y, -90, PIN) for y in (180, 220)] + [motor],
         "Push black pins from inside into holes 1 and 3 of the 13L beam, counted from the top. Hold the medium motor with its shaft forward, ridged side to the middle. Press its front onto both pins. Plug the 25 cm cable into it."
         "|Skyv svarte pinner innenfra inn i hull 1 og 3 i 13L-bjelken, talt ovenfra. Hold den mellomstore motoren med akselen fremover og siden med ribben mot midten av krabben. Trykk fronten på begge pinnene. Sett kabelen på 25 cm i den."
         "|Изнутри вставьте чёрные штифты в отверстия 1 и 3 балки 13L, считая сверху. Держите средний мотор валом вперёд, стороной с выступом к середине краба. Наденьте его передней стороной на оба штифта. Вставьте в него кабель 25 см."
         "|Stecke von innen schwarze Stifte in Loch 1 und 3 des 13L-Balkens, von oben gezählt. Halte den mittleren Motor mit der Welle nach vorn, die Seite mit dem Steg zur Mitte der Krabbe. Drücke seine Vorderseite auf beide Stifte. Stecke das 25-cm-Kabel hinein.",
         flip=True),
    step([p(3705, 0, 80, 200, -110, rod(22.5)), p(10928, 72, 80, 200, -120, turned(22.5)), p(3713, 71, 80, 200, -140, turned(22.5))],
         "Push a black 4L axle from the front through the hole between the two pins, into the motor as far as it goes. Push an 8-tooth gear onto it, its teeth mesh with the big gear. Push a grey bush onto the end."
         "|Skyv en svart 4L-aksel forfra gjennom hullet mellom de to pinnene, så langt inn i motoren som den går. Skyv et tannhjul med 8 tenner på den, tennene griper inn i det store tannhjulet. Skyv en grå bøssing på enden."
         "|Спереди вставьте чёрную ось 4L через отверстие между двумя штифтами в мотор до упора. Наденьте на неё шестерню с 8 зубьями, её зубья входят в зацепление с большой шестернёй. На конец наденьте серую втулку."
         "|Schiebe von vorn eine schwarze 4L-Achse durch das Loch zwischen den zwei Stiften, bis zum Anschlag in den Motor. Stecke ein Zahnrad mit 8 Zähnen darauf, seine Zähne greifen in das große Zahnrad. Stecke auf das Ende eine graue Buchse.",
         flip=True),
    step([p(3673, 71, d*80, 120, 130, PIN) for d in SIDES],
         "Push a smooth grey pin into the round hole of each crank. Both pins must be straight below their axles when the tan pins at the front are too. If not, pull the crank out, turn it and push it back."
         "|Skyv en glatt grå pinne inn i det runde hullet i hver sveiv. Begge pinnene må være rett under akslene sine når de beige pinnene foran er det. Hvis ikke, trekker du sveiven ut, dreier den og skyver den inn igjen."
         "|Вставьте гладкий серый штифт в круглое отверстие каждого кривошипа. Оба штифта должны быть точно под своими осями, когда так стоят и бежевые штифты спереди. Если нет, вытяните кривошип, поверните и вставьте обратно."
         "|Stecke einen glatten grauen Stift in das runde Loch jeder Kurbel. Beide Stifte müssen genau unter ihren Achsen sitzen, wenn auch die beigen Stifte vorn dort sitzen. Wenn nicht, ziehe die Kurbel heraus, drehe sie und schiebe sie wieder hinein.",
         flip=True, eye=(-.6, .35, 1)),
    step([p(32278, 15, 0, 120, 140, BEAM)],
         "Press a white 15L beam onto the two grey pins with holes 4 and 12, like the one at the front. Turn the 8-tooth gear by hand. Both beams must run in a circle without sticking."
         "|Trykk en hvit 15L-bjelke på de to grå pinnene med hull 4 og 12, som den foran. Drei tannhjulet med 8 tenner for hånd. Begge bjelkene skal gå i en sirkel uten å henge seg opp."
         "|Наденьте на два серых штифта белую балку 15L отверстиями 4 и 12, как спереди. Поверните рукой шестерню с 8 зубьями. Обе балки должны ходить по кругу без заеданий."
         "|Drücke einen weißen 15L-Balken mit Loch 4 und 12 auf die zwei grauen Stifte, wie vorn. Drehe das Zahnrad mit 8 Zähnen von Hand. Beide Balken müssen im Kreis laufen, ohne zu klemmen.",
         flip=True),
    step([p(2780, 0, d*x, 120, e*150, PIN) for e in ENDS for d in SIDES for x in (120, 140)],
         "Now the four walking legs. Push black pins from outside into the last two holes at both ends of each moving beam."
         "|Så de fire gående beina. Skyv svarte pinner utenfra inn i de to siste hullene i begge ender av hver bevegelige bjelke."
         "|Теперь четыре шагающие ноги. Снаружи вставьте чёрные штифты в два последних отверстия на обоих концах каждой подвижной балки."
         "|Jetzt die vier Laufbeine. Stecke von außen schwarze Stifte in die letzten zwei Löcher an beiden Enden jedes beweglichen Balkens.",
         flip=True),
    step([p(32271, 71, d*212, 216, e*160, (-.8*d, 0, -.6*d, .6, 0, -.8, 0, -d, 0)) for e in ENDS for d in SIDES],
         "Press a grey bent beam onto each pair, with the hole at the bend and the next one in the short part. The long parts point outwards and up, as drawn."
         "|Trykk en grå bøyd bjelke på hvert par pinner, med hullet i bøyen og hullet ved siden av i den korte delen. De lange delene peker utover og opp, som på bildet."
         "|На каждую пару штифтов наденьте серую изогнутую балку отверстием на изгибе и соседним отверстием короткой части. Длинные части смотрят наружу и вверх, как на рисунке."
         "|Drücke auf jedes Stiftpaar einen grauen gebogenen Balken, mit dem Loch an der Biegung und dem Loch daneben im kurzen Teil. Die langen Teile zeigen nach außen und oben, wie im Bild.",
         flip=True),

    step([p(32526, 71, d*60, -80, -100, "Xzy" if d > 0 else "xZy") for d in SIDES] + [p(6558, 1, d*60, y, -100, PIN) for d in SIDES for y in (-60, -80)],
         "Build two claws on the table, mirrored. From the front push long blue pins, long end first, into the two top long-arm holes of a grey 3 x 5 L beam."
         "|Bygg to klør på bordet, speilvendt. Skyv lange blå pinner forfra, med den lange enden først, inn i de to øverste hullene i langarmen på en grå 3 x 5 L-bjelke."
         "|Соберите на столе две клешни, зеркально. Спереди вставьте длинные синие штифты длинным концом в два верхних отверстия длинного плеча серой угловой балки 3 x 5."
         "|Baue auf dem Tisch zwei Scheren, spiegelbildlich. Stecke von vorn lange blaue Stifte, das lange Ende voran, in die zwei obersten Löcher des langen Arms eines grauen 3 x 5-Winkelbalkens.",
         unit="claws"),
    step([p(32526, 15, d*60, -60, -120, "xzY" if d > 0 else "XZY") for d in SIDES] + [p(32526, 15, d*60, -140, -80, "xZy" if d > 0 else "Xzy") for d in SIDES],
         "From the front press on a white 3 x 5 L beam with its long arm's last two holes, short arm on top. From behind press another on with the corner and the next hole, short arm below. All white short arms point outwards."
         "|Trykk en hvit 3 x 5 L-bjelke på pinnene forfra, med de to siste hullene i langarmen og kortarmen øverst. Trykk en til på bakfra, med hjørnehullet og hullet over, og kortarmen nederst. Alle de hvite kortarmene peker utover."
         "|Спереди наденьте на штифты белую угловую балку 3 x 5 двумя последними отверстиями длинного плеча, короткое плечо вверху. Сзади наденьте ещё одну угловым отверстием и отверстием над ним, короткое плечо внизу. Все белые короткие плечи смотрят наружу."
         "|Drücke von vorn einen weißen 3 x 5-Winkelbalken auf die Stifte, mit den letzten zwei Löchern seines langen Arms, der kurze Arm oben. Drücke von hinten noch einen auf, mit dem Eckloch und dem Loch darüber, der kurze Arm unten. Alle weißen kurzen Arme zeigen nach außen.",
         unit="claws"),
    step([p(2780, 0, d*x, 0, -90, PIN) for d in SIDES for x in (40, 60)],
         "Turn the crab onto its legs. On the front of the EV3 push black pins into both free top-row holes beside each red pin. Press a claw onto each pair with the corner and middle hole of its short arm. The corners are outside."
         "|Snu krabben opp på beina. På forsiden av EV3-klossen skyver du svarte pinner inn i de to ledige hullene ved siden av hver røde pinne i den øverste raden. Trykk en klo på hvert par, med hjørnehullet og det midterste hullet i den korte grå armen. Hjørnene er ytterst."
         "|Поставьте краба на ноги. На передней стороне блока EV3 вставьте чёрные штифты в два свободных отверстия верхнего ряда рядом с каждым красным штифтом. На каждую пару наденьте клешню угловым и средним отверстиями короткого серого плеча. Углы находятся снаружи."
         "|Stelle die Krabbe auf die Beine. Stecke an der Vorderseite des EV3 schwarze Stifte in die zwei freien Löcher der oberen Reihe neben jedem roten Stift. Drücke auf jedes Paar eine Schere, mit dem Eckloch und dem mittleren Loch ihres kurzen grauen Arms. Die Ecken sind außen.",
         join=["claws"], pull=[(range(1, 5), (0, 0, -65)), ("claws", (0, 0, -150))], eye=(.8, -.4, -1)),
    step([], "Lead the motor cable to the rear and up to port A, between the middle leg and the moving white beam. Turn the 8-tooth gear once more by hand and check that the cable stays clear of the legs."
         "|Før motorkabelen bakover og opp til port A, mellom det midtre beinet og den bevegelige hvite bjelken. Drei tannhjulet med 8 tenner for hånd en gang til, og sjekk at kabelen ikke kommer borti beina."
         "|Проведите кабель мотора назад и вверх к порту A между средней ногой и подвижной белой балкой. Ещё раз поверните рукой шестерню с 8 зубьями и проверьте, что кабель не задевает ноги."
         "|Führe das Motorkabel nach hinten und hinauf zu Anschluss A, zwischen dem mittleren Bein und dem beweglichen weißen Balken. Drehe das Zahnrad mit 8 Zähnen noch einmal von Hand und prüfe, dass das Kabel die Beine nicht berührt.",
         arrows=[cable(motor, ev3, "A", (110, 190, 112), (150, 120, 108), (175, 0, 125), out=30, lift=40)], eye=(1, -.25, .75)),
]

build(__file__, "Tidepool Crab", steps, "1 × 25 cm", [
    ("The medium motor on port A moves the four outer legs. They lift the crab, carry it one step and set it down on its middle legs. The claws do not move.",
     "Den mellomstore motoren på port A beveger de fire ytre beina. De løfter krabben, bærer den ett steg og setter den ned på de midterste beina. Klørne beveger seg ikke.",
     "Средний мотор в порту A двигает четыре наружные ноги. Они поднимают краба, переносят его на шаг и ставят на средние ноги. Клешни неподвижны.",
     "Der mittlere Motor an Anschluss A bewegt die vier äußeren Beine. Sie heben die Krabbe an, tragen sie einen Schritt weiter und setzen sie auf den mittleren Beinen ab. Die Scheren bewegen sich nicht."),
    ("A positive speed walks towards ports 1 to 4, a negative speed the other way. The motor may turn as far as you like. Five turns make one step of about 15 mm. This is calculated, not measured. Start slowly and check that the cable stays clear of the legs.",
     "Med positiv fart går krabben mot portene 1 til 4, med negativ fart den andre veien. Motoren kan dreie så langt du vil. Fem omdreininger gir ett steg på omtrent 15 mm. Dette er regnet ut, ikke målt. Start sakte og sjekk at kabelen ikke kommer borti beina.",
     "При положительной скорости краб идёт к портам 1–4, при отрицательной в другую сторону. Мотор может вращаться сколько угодно. Пять оборотов дают один шаг около 15 мм. Это расчёт, а не измерение. Начните медленно и проверьте, что кабель не задевает ноги.",
     "Bei positiver Geschwindigkeit läuft die Krabbe zu den Anschlüssen 1 bis 4, bei negativer in die andere Richtung. Der Motor darf beliebig weit drehen. Fünf Umdrehungen ergeben einen Schritt von etwa 15 mm. Das ist gerechnet, nicht gemessen. Starte langsam und prüfe, dass das Kabel die Beine nicht berührt."),
    ("Use a flat, smooth floor. The legs lift the crab only about 6 mm.",
     "Bruk et flatt og glatt gulv. Beina løfter krabben bare omtrent 6 mm.",
     "Нужен ровный гладкий пол. Ноги поднимают краба только примерно на 6 мм.",
     "Nimm einen ebenen, glatten Boden. Die Beine heben die Krabbe nur etwa 6 mm an."),
    KIT,
    ("To change the battery, pull out the eight red pins and lift the EV3 off with the claws.",
     "For å bytte batteri trekker du ut de åtte røde pinnene og løfter EV3-klossen av sammen med klørne.",
     "Чтобы заменить батарею, вытяните восемь красных штифтов и снимите блок EV3 вместе с клешнями.",
     "Zum Batteriewechsel ziehst du die acht roten Stifte heraus und hebst den EV3 mit den Scheren ab.")],
      cover=(.6, -.5, -1), front=(0, -.15, -1), back=(-.35, -.35, 1), underside=(.3, 1, -.5))
