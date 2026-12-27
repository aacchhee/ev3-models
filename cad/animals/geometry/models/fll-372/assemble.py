"""Six-foot Crawler, our own walker with two fixed soles and four driven feet. Static model, not built yet."""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from assembly import tilt
from ownguide import build
from walkers import KIT, MOTOR_PINS, SIDES, XY, XZ, both, brick, frame, head, low_pins, motor, motor_cables, motor_pins, p, sensor_cable, step

# The 24-tooth gears stand half a tooth (7.5 degrees) turned, so they mesh with the 40-tooth gears.
turned = 7.5
c, s = cos(radians(turned)), sin(radians(turned))
crank = 10*(c - s), 10*(s + c)  # offset of the crank holes in Y and Z

start = brick(-200, -40, "3x25")
ev3 = start["parts"][0]
hung = head(95652, -120)
sensor = hung[0]["parts"][0]
pins, beams, beams_text = motor_pins()
steps = [
    start, *frame(-120), *hung,
    sensor_cable(sensor, ev3, "4"), low_pins(-120),
    step(both(lambda d: [motor(d), p(44294, 71, d*80, 0, 0), p(3713, 71, d*20, 0, 0, "Zyx")]),
         "Build two motor units on the table, mirrored, one for each side. Push a 7L axle from outside through each red hub until 1L sticks out on the inner side. Push a grey bush onto that short end."
         "|Bygg to motorenheter på bordet, speilvendt, én til hver side. Skyv en 7L-aksel utenfra gjennom hvert røde nav til 1L stikker ut på innsiden. Skyv en grå bøssing på den korte enden."
         "|Соберите на столе два узла с моторами, зеркально, по одному для каждой стороны. Вставьте снаружи ось 7L в каждую красную ступицу так, чтобы с внутренней стороны торчал 1L. На этот короткий конец наденьте серую втулку."
         "|Baue auf dem Tisch zwei Motoreinheiten, spiegelbildlich, eine für jede Seite. Schiebe eine 7L-Achse von außen durch jede rote Nabe, bis innen 1L herausschaut. Stecke eine graue Buchse auf dieses kurze Ende.",
         unit="motors", apart=60, pull=[(1, (0, 0, 0)), (4, (0, 0, 0)), (2, (170, 0, 0)), (5, (-170, 0, 0)), (3, (-45, 0, 0)), (6, (45, 0, 0))]),
    step(pins, "|".join(MOTOR_PINS), unit="motors", apart=60, eye=(1, -.35, .8)),
    step(beams, beams_text, unit="motors", apart=60, eye=(1, -.35, .8)),
    step(both(lambda d: [p(32278, 15, d*120, 0, 0, XZ), *(p(2780, 0, d*110, 0, z) for z in (-60, -40, 60))]),
         "Build two side frames on the table, mirrored. Push black pins into holes 5, 6 and 11 of each white 15L beam from the inner side. Count the holes from the front."
         "|Bygg to siderammer på bordet, speilvendt. Skyv svarte pinner inn i hull 5, 6 og 11 i hver hvite 15L-bjelke fra innsiden. Tell hullene forfra."
         "|Соберите на столе две боковые рамы, зеркально. В каждую белую балку 15L вставьте с внутренней стороны чёрные штифты в отверстия 5, 6 и 11. Считайте отверстия спереди."
         "|Baue auf dem Tisch zwei Seitenrahmen, spiegelbildlich. Stecke von innen schwarze Stifte in Loch 5, 6 und 11 jedes weißen 15L-Balkens. Zähle die Löcher von vorn.",
         unit="frames", apart=70),
    step(both(lambda d: [p(32526, 71, d*100, 80, -60, "zXY"), p(32316, 71, d*100, 40, 60, XY)]),
         "Press a grey L beam onto pins 5 and 6 of each frame. Its corner goes onto pin 5, and its long arm hangs down. Press a grey 5L beam onto pin 11 with its end hole, so that it hangs down too."
         "|Trykk en grå L-bjelke på pinne 5 og 6 i hver ramme. Hjørnet går på pinne 5, og langarmen henger ned. Trykk en grå 5L-bjelke på pinne 11 med endehullet, så den også henger ned."
         "|На штифты 5 и 6 каждой рамы наденьте серую угловую балку. Угол идёт на штифт 5, длинное плечо смотрит вниз. На штифт 11 наденьте крайним отверстием серую балку 5L, чтобы она тоже свисала вниз."
         "|Drücke auf Stift 5 und 6 jedes Rahmens einen grauen Winkelbalken. Die Ecke kommt auf Stift 5, der lange Arm hängt nach unten. Drücke einen grauen 5L-Balken mit dem Endloch auf Stift 11, sodass er auch nach unten hängt.",
         unit="frames", apart=70),
    step(both(lambda d: [*(p(2780, 0, d*110, 80, z) for z in (-60, 60)), p(32524, 71, d*120, 80, 0, XZ)]),
         "Push a black pin from outside into the lowest hole of both legs. Press the end holes of a grey 7L beam onto the pins. This is the sole that stands on the floor."
         "|Skyv en svart pinne utenfra inn i det nederste hullet i begge beina. Trykk endehullene i en grå 7L-bjelke på pinnene. Dette er sålen som står på gulvet."
         "|Снаружи вставьте чёрный штифт в нижнее отверстие обеих стоек. Наденьте на штифты крайними отверстиями серую балку 7L. Это подошва, она стоит на полу."
         "|Stecke von außen einen schwarzen Stift in das unterste Loch beider Beine. Drücke einen grauen 7L-Balken mit den Endlöchern auf die Stifte. Das ist die Sohle, sie steht auf dem Boden.",
         unit="frames", apart=70),
    step(both(lambda d: [part for z in (-80, 80) for part in (p(4519, 71, d*120, 0, z, tilt("xyz", turned)), p(3713, 71, d*100, 0, z, tilt("Zyx", turned)))]),
         "Push a 3L axle from outside through holes 4 and 12 of each white beam. Push a grey bush onto each inner end. On the outside 1L sticks out for a gear."
         "|Skyv en 3L-aksel utenfra gjennom hull 4 og 12 i hver hvite bjelke. Skyv en grå bøssing på hver indre ende. På utsiden stikker 1L ut til et tannhjul."
         "|Снаружи вставьте по оси 3L в отверстия 4 и 12 каждой белой балки. На каждый внутренний конец наденьте серую втулку. Снаружи торчит 1L для шестерни."
         "|Schiebe von außen je eine 3L-Achse durch Loch 4 und 12 jedes weißen Balkens. Stecke auf jedes innere Ende eine graue Buchse. Außen schaut 1L für ein Zahnrad heraus.",
         unit="frames", apart=70, pull=[((1, 3), (100, 0, 0)), ((2, 4), (-60, 0, 0)), ((5, 7), (-100, 0, 0)), ((6, 8), (60, 0, 0))]),
    step([], "Turn the robot upside down. Lay both motor units between the grey beams. The red hubs are at the front, and the red beams are on the outer sides."
         "|Snu roboten opp ned. Legg begge motorenhetene mellom de grå bjelkene. De røde navene er foran, og de røde bjelkene er på yttersidene."
         "|Переверните робота вверх дном. Положите оба узла с моторами между серыми балками. Красные ступицы находятся спереди, красные балки с наружных сторон."
         "|Drehe den Roboter auf den Kopf. Lege beide Motoreinheiten zwischen die grauen Balken. Die roten Naben sind vorn, die roten Balken an den Außenseiten.",
         join=["motors"], slide=[("motors", (0, 170, 0), [(d*60, 0, 0) for d in SIDES])], flip=True),
    step([], "Press the side frames on from outside. The motor axle goes through hole 8 and the long blue pin into hole 15, counted from the front. The black pins go into holes 2 and 10. Lift the motors slightly until the axles meet hole 8."
         "|Trykk på siderammene utenfra. Motorakselen går gjennom hull 8 og den lange blå pinnen i hull 15, talt forfra. De svarte pinnene i de grå bjelkene går i hull 2 og 10. Løft motorene litt til akslene treffer hull 8."
         "|Наденьте снаружи боковые рамы. Ось мотора проходит через отверстие 8, длинный синий штифт входит в отверстие 15, считая спереди. Чёрные штифты серых балок входят в отверстия 2 и 10. Приподнимите моторы, чтобы оси попали в отверстия 8."
         "|Drücke die Seitenrahmen von außen auf. Die Motorachse geht durch Loch 8 und der lange blaue Stift in Loch 15, von vorn gezählt. Die schwarzen Stifte der grauen Balken kommen in Loch 2 und 10. Hebe die Motoren etwas an, bis die Achsen Loch 8 treffen.",
         join=["frames"], flip=True),
    step([p(3649, 71, d*140, 0, 0, "yzx") for d in SIDES],
         "Push a grey 40-tooth gear onto each motor axle, up to the white beam."
         "|Skyv et grått tannhjul med 40 tenner på hver motoraksel, helt inn til den hvite bjelken."
         "|На каждую ось мотора наденьте серую шестерню с 40 зубьями вплотную к белой балке."
         "|Schiebe auf jede Motorachse ein graues Zahnrad mit 40 Zähnen, bis an den weißen Balken.", flip=True),
    motor_cables(ev3),
    step([p("3648b", 72, d*140, 0, z, tilt("yzx", turned)) for d in SIDES for z in (-80, 80)],
         "Push a dark 24-tooth gear onto each short axle, so that it meshes with the big gear. On each side the holes of both gears must stand alike. If not, pull one off, turn it and its axle a little and push it on again."
         "|Skyv et mørkt tannhjul med 24 tenner på hver korte aksel, så det griper inn i det store tannhjulet. På hver side må hullene i begge tannhjulene stå likt. Hvis ikke, tar du av det ene, dreier det og akselen litt og skyver det på igjen."
         "|На каждую короткую ось наденьте тёмную шестерню с 24 зубьями, чтобы она вошла в зацепление с большой. На каждой стороне отверстия обеих шестерён должны стоять одинаково. Если нет, снимите одну, немного поверните её вместе с осью и наденьте снова."
         "|Schiebe auf jede kurze Achse ein dunkles Zahnrad mit 24 Zähnen, sodass es in das große greift. Auf jeder Seite müssen die Löcher beider Zahnräder gleich stehen. Wenn nicht, zieh eines ab, drehe es mit seiner Achse ein wenig und schiebe es wieder auf.",
         second=dict(eye=(1, 0, 0), show=["3648b"], wrong=[((140, 0, -80), 30)], zoom=30)),
]


def link(d, text, **drawing):
    return step([p(3673, 71, d*150, d*crank[0], d*crank[1] + z) for z in (-80, 80)] +
                [p(41239, 71, d*160, d*crank[0], d*crank[1], XZ)], text, **drawing)


def feet(d, text, **drawing):
    return step([p(2780, 0, d*170, d*crank[0], d*crank[1] + e*z) for e in (-1, 1) for z in (100, 120)] +
                [p(32526, 15, d*180, d*crank[0] + 80, d*crank[1] + e*120, "ZxY" if e > 0 else "zXY") for e in (-1, 1)],
                text, **drawing)


steps += [
    link(1, "Left side: turn the small gears to match the drawing. Push a grey smooth pin into the lower rear hole of each. Press a grey 13L beam onto the pins with holes 3 and 11. If it jams, correct one gear as in step 24."
         "|Venstre side: Drei de små tannhjulene til hullene står som på tegningen. Skyv en grå glatt pinne inn i det nedre, bakre hullet i begge. Trykk en grå 13L-bjelke på pinnene med hull 3 og 11. Hvis den ikke passer, retter du det ene tannhjulet som i trinn 24."
         "|Левая сторона: поворачивайте малые шестерни, пока их отверстия не встанут, как на рисунке. Вставьте серый гладкий штифт в нижнее заднее отверстие каждой. Наденьте на штифты серую балку 13L отверстиями 3 и 11. Если она не подходит, поправьте одну шестерню, как на шаге 24."
         "|Linke Seite: Drehe die kleinen Zahnräder, bis ihre Löcher wie in der Zeichnung stehen. Stecke einen grauen glatten Stift in das untere hintere Loch von beiden. Drücke einen grauen 13L-Balken mit Loch 3 und 11 auf die Stifte. Passt er nicht, richte ein Zahnrad wie in Schritt 24.",
         eye=(.8, -.35, -.6), zoom=70),
    link(-1, "Right side: push a grey smooth pin into the upper front hole of both small gears. Press the second 13L beam on with holes 3 and 11. The left beam is now low, the right one high, both parallel to the white beams."
         "|Høyre side: Skyv en grå glatt pinne inn i det øvre, fremre hullet i begge de små tannhjulene. Trykk på den andre 13L-bjelken med hull 3 og 11. Den venstre bjelken står nå lavt, den høyre høyt, begge parallelt med de hvite bjelkene."
         "|Правая сторона: вставьте серый гладкий штифт в верхнее переднее отверстие обеих малых шестерён. Наденьте вторую балку 13L отверстиями 3 и 11. Теперь левая балка внизу, правая вверху, обе параллельны белым балкам."
         "|Rechte Seite: Stecke einen grauen glatten Stift in das obere vordere Loch beider kleinen Zahnräder. Drücke den zweiten 13L-Balken mit Loch 3 und 11 auf. Der linke Balken steht jetzt tief, der rechte hoch, beide parallel zu den weißen Balken.",
         eye=(-.8, -.35, -.6), zoom=70),
    feet(1, "Push black pins from outside into holes 1, 2, 12 and 13 of the left 13L beam. Press the corners of two white L beams onto pins 1 and 13. The short arms point to the middle, the long arms hang down."
         "|Skyv svarte pinner utenfra inn i hull 1, 2, 12 og 13 i den venstre 13L-bjelken. Trykk hjørnene på to hvite L-bjelker på pinne 1 og 13. Kortarmene peker mot midten, og langarmene henger ned."
         "|Снаружи вставьте чёрные штифты в отверстия 1, 2, 12 и 13 левой балки 13L. Наденьте две белые угловые балки углами на штифты 1 и 13. Короткие плечи смотрят к середине, длинные вниз."
         "|Stecke von außen schwarze Stifte in Loch 1, 2, 12 und 13 des linken 13L-Balkens. Drücke zwei weiße Winkelbalken mit den Ecken auf Stift 1 und 13. Die kurzen Arme zeigen zur Mitte, die langen hängen nach unten.",
         eye=(.8, -.35, -.6)),
    feet(-1, "Build the right feet in the same way. Then lift the robot and turn both big gears slowly by hand through one full turn. Nothing may rub, and the cables stay away from the gears."
         "|Bygg de høyre føttene på samme måte. Løft så roboten, og drei begge de store tannhjulene sakte en hel runde for hånd. Ingenting skal skrape, og kablene skal være unna tannhjulene."
         "|Так же соберите правые ноги. Затем поднимите робота и медленно поверните рукой обе большие шестерни на полный оборот. Ничто не должно тереться, а кабели не должны касаться шестерён."
         "|Baue die rechten Füße genauso. Hebe dann den Roboter an und drehe beide großen Zahnräder langsam von Hand einmal ganz herum. Nichts darf schleifen, und die Kabel bleiben von den Zahnrädern weg.",
         eye=(-.8, -.35, -.6)),
]

build(__file__, "Six-foot Crawler", steps, "3 × 25 cm", [
    ("Each large motor moves the two white feet on its side. The grey sole in the middle of each side stays still. The white feet come down lower than the sole, push the robot along and lift again. For the other half of the turn that side stands on its sole. The two sides take turns, so the nose swings a little to the left and right.",
     "Hver store motor beveger de to hvite føttene på sin side. Den grå sålen midt på hver side står stille. De hvite føttene går lavere enn sålen, skyver roboten fremover og løftes igjen. Den andre halvdelen av runden står den siden på sålen. De to sidene bytter på, så nesen svinger litt til venstre og høyre.",
     "Каждый большой мотор двигает две белые ноги на своей стороне. Серая подошва посередине каждой стороны неподвижна. Белые ноги опускаются ниже подошвы, толкают робота и снова поднимаются. Вторую половину оборота эта сторона стоит на подошве. Стороны работают по очереди, поэтому нос немного качается влево и вправо.",
     "Jeder große Motor bewegt die zwei weißen Füße seiner Seite. Die graue Sohle in der Mitte jeder Seite bleibt fest. Die weißen Füße gehen tiefer als die Sohle, schieben den Roboter weiter und heben sich wieder. Die andere Hälfte der Umdrehung steht diese Seite auf der Sohle. Die zwei Seiten wechseln sich ab, deshalb schwenkt die Nase ein wenig nach links und rechts."),
    ("The gears turn the feet the other way round. Use the same negative speed on B and C to walk forward. One turn of both motors moves the robot about 1.5 cm. This is calculated, not measured.",
     "Tannhjulene snur retningen. Bruk samme negative fart på B og C for å gå fremover. Én runde på begge motorene flytter roboten omtrent 1,5 cm. Dette er regnet ut, ikke målt.",
     "Шестерни меняют направление. Чтобы идти вперёд, задайте для B и C одинаковую отрицательную скорость. Один оборот обоих моторов перемещает робота примерно на 1,5 см. Это расчёт, а не измерение.",
     "Die Zahnräder kehren die Richtung um. Nimm für B und C die gleiche negative Geschwindigkeit, um vorwärtszugehen. Eine Umdrehung beider Motoren bewegt den Roboter etwa 1,5 cm. Das ist gerechnet, nicht gemessen."),
    KIT,
    ("Charge the rechargeable battery through the socket below ports 1–4. To change AA cells, pull the two yellow half bushes off the left ends of the 10L axles. Then pull the whole left side off the EV3.",
     "Lad det oppladbare batteriet gjennom kontakten under portene 1–4. For å bytte AA-batterier trekker du de to gule halvbøssingene av de venstre endene på 10L-akslene. Trekk så hele venstre side av EV3-klossen.",
     "Аккумулятор заряжайте через разъём под портами 1–4. Чтобы сменить батарейки AA, снимите две жёлтые полувтулки с левых концов осей 10L. Затем снимите с блока EV3 всю левую сторону.",
     "Lade den Akku über die Buchse unter den Anschlüssen 1–4. Zum Wechseln der AA-Batterien ziehst du die zwei gelben Halbbuchsen von den linken Enden der 10L-Achsen. Ziehe dann die ganze linke Seite vom EV3 ab.")],
      cover=(1, -.5, -.8), front=(.05, -.15, -1), back=(-.05, -.16, 1), underside=(.2, 1, -.28))
