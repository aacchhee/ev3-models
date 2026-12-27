"""Snow Scout, our own four-wheeled rover with ultrasonic eyes. Static model, not built yet."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ownguide import build
from walkers import KIT, SIDES, XZ, both, brick, frame, head, low_pins, motor, motor_cables, p, sensor_cable, step

start = brick(-200, 20, "3x25")
ev3 = start["parts"][0]
hung = head(95652, -60)


def axles(d, text):
    return step([part for z in (0, 180) for part in (p(60485, 71, d*110, 0, z), p("32123a", 14, d*25, 0, z, "Zyx"))], text, unit="motors",
                away="right" if d > 0 else "left", eye=(-d*.75, -.4, .7),
                pull=[((1, 3), (-d*230, 0, 0)), ((2, 4), (-d*290, 0, 0))])


steps = [
    start, *frame(-60), *hung, sensor_cable(hung[0]["parts"][0], ev3, "4"), low_pins(-60),
    step(both(lambda d: [motor(d), p(43093, 1, d*90, 0, 160, "XyZ" if d > 0 else "xyz"), p(32523, 4, d*100, 0, 160, XZ)]),
         "Build two motor units on the table, mirrored. Push a blue axle pin into the cross hole on the outer side, near the cable socket. Press the middle hole of a red 3L beam onto it."
         "|Bygg to motorenheter på bordet, speilvendt. Skyv en blå akselpinne inn i krysshullet på yttersiden, nær kabelkontakten. Trykk det midterste hullet i en rød 3L-bjelke på den."
         "|Соберите на столе два узла с моторами, зеркально. С наружной стороны у разъёма вставьте синий осевой штифт в крестовое отверстие. Наденьте на него средним отверстием красную балку 3L."
         "|Baue auf dem Tisch zwei Motoreinheiten, spiegelbildlich. Stecke außen nahe am Kabelanschluss einen blauen Achsstift in das Kreuzloch. Drücke einen roten 3L-Balken mit dem mittleren Loch darauf.",
         unit="motors", apart=30, eye=(1, -.35, .8)),
    step(both(lambda d: [p(6558, 1, d*100, 0, 140, "XyZ" if d > 0 else "xyz")]),
         "Push a long blue pin from outside through the front hole of each red beam into the motor. The front is the end with the red hub. 1L sticks out."
         "|Skyv en lang blå pinne utenfra gjennom det fremre hullet i hver røde bjelke og inn i motoren. Foran er enden med det røde navet. 1L stikker ut."
         "|Снаружи вставьте длинный синий штифт через переднее отверстие каждой красной балки в мотор. Перед там, где красная ступица. Торчит 1L."
         "|Stecke von außen einen langen blauen Stift durch das vordere Loch jedes roten Balkens in den Motor. Vorn ist das Ende mit der roten Nabe. 1L schaut heraus.",
         unit="motors", apart=30, eye=(1, -.35, .8)),
    axles(1, "Left motor: put a yellow half bush on one end of two grey 9L axles. Push one from the inner side through the red hub, the other through the round hole next to the socket and the red beam. Both half bushes touch the motor."
             "|Venstre motor: Sett en gul halvbøssing på den ene enden av to grå 9L-aksler. Skyv den ene fra innsiden gjennom det røde navet, den andre gjennom det runde hullet nærmest kontakten og den røde bjelken. Begge halvbøssingene ligger inntil motoren."
             "|Левый мотор: наденьте по жёлтой полувтулке на один конец двух серых осей 9L. Одну вставьте с внутренней стороны через красную ступицу, другую через круглое отверстие у разъёма и красную балку. Обе полувтулки прилегают к мотору."
             "|Linker Motor: Stecke auf ein Ende von zwei grauen 9L-Achsen je eine gelbe Halbbuchse. Schiebe eine von innen durch die rote Nabe, die andere durch das runde Loch am Kabelanschluss und den roten Balken. Beide Halbbuchsen liegen am Motor an."),
    axles(-1, "Right motor: do the same with the other two 9L axles and half bushes. The long axle ends stick out on the outer side, next to the red beam."
              "|Høyre motor: Gjør det samme med de to andre 9L-akslene og halvbøssingene. De lange akselendene stikker ut på yttersiden, ved den røde bjelken."
              "|Правый мотор: сделайте то же самое с двумя другими осями 9L и полувтулками. Длинные концы осей торчат с наружной стороны, у красной балки."
              "|Rechter Motor: Mache dasselbe mit den anderen zwei 9L-Achsen und Halbbuchsen. Die langen Achsenden schauen außen heraus, beim roten Balken."),
    step([], "Turn the robot upside down. Lay both motor units between the grey beams. The red hubs are at the front, and the long axle ends point outwards."
         "|Snu roboten opp ned. Legg begge motorenhetene mellom de grå bjelkene. De røde navene er foran, og de lange akselendene peker utover."
         "|Переверните робота вверх дном. Положите оба узла с моторами между серыми балками. Красные ступицы находятся спереди, длинные концы осей смотрят наружу."
         "|Drehe den Roboter auf den Kopf. Lege beide Motoreinheiten zwischen die grauen Balken. Die roten Naben sind vorn, und die langen Achsenden zeigen nach außen.",
         join=["motors"], slide=[("motors", (0, 170, 0), [(d*60, 0, 0) for d in SIDES])], flip=True),
    step([p(32278, 15, d*120, 0, 40, XZ) for d in SIDES],
         "Press a white 15L beam onto each side. Count its holes from the front: the axles go through holes 6 and 15. The black pins go into holes 3 and 11, the long blue pin into 13. Lift the motors slightly until the axles fit."
         "|Trykk en hvit 15L-bjelke på hver side utenfra. Tell hullene forfra: Akslene går gjennom hull 6 og 15. De svarte pinnene går i hull 3 og 11, den lange blå pinnen i hull 13. Løft motorene litt til akslene treffer hullene."
         "|С каждой стороны наденьте снаружи белую балку 15L. Считайте отверстия спереди: оси проходят через отверстия 6 и 15. Чёрные штифты входят в отверстия 3 и 11, длинный синий штифт в отверстие 13. Приподнимите моторы, чтобы оси попали в отверстия."
         "|Drücke auf jede Seite von außen einen weißen 15L-Balken. Zähle die Löcher von vorn: Die Achsen gehen durch Loch 6 und 15. Die schwarzen Stifte kommen in Loch 3 und 11, der lange blaue Stift in Loch 13. Hebe die Motoren etwas an, bis die Achsen die Löcher treffen.",
         flip=True),
    step([p(3713, 71, d*140, 0, z, "yzx") for d in SIDES for z in (0, 180)],
         "Push a grey bush onto each of the four axles, up to the white beam. The bushes keep the tyres off the beams."
         "|Skyv en grå bøssing på hver av de fire akslene, helt inn til den hvite bjelken. Bøssingene holder dekkene unna bjelkene."
         "|На каждую из четырёх осей наденьте серую втулку вплотную к белой балке. Втулки не дают шинам касаться балок."
         "|Schiebe auf jede der vier Achsen eine graue Buchse, bis an den weißen Balken. Die Buchsen halten die Reifen von den Balken fern.",
         flip=True),
    motor_cables(ev3),
    step([p(56908, 71, d*170, 0, z, "yzx" if d > 0 else "yZX") for d in SIDES for z in (0, 180)] +
         [p(41897, 0, d*170, 0, z, "yzx") for d in SIDES for z in (0, 180)],
         "Press a tyre onto each of the four rims on the table. It must sit in the groove all the way round."
         "|Trykk et dekk på hver av de fire felgene på bordet. Det skal ligge i sporet hele veien rundt."
         "|На столе наденьте шину на каждый из четырёх дисков. Она должна лежать в канавке по всему кругу."
         "|Drücke auf dem Tisch auf jede der vier Felgen einen Reifen. Er muss ringsum in der Rille sitzen.",
         unit="wheels", eye=(.8, -.45, -.8), pull=[(range(1, 5), (0, 0, 0))],
         slide=[((n,), (d*120, 0, 0), [(d*170, -58, z)]) for n, d, z in ((5, 1, 0), (6, 1, 180), (7, -1, 0), (8, -1, 180))]),
    step([p("32123a", 14, d*195, 0, z, "yzx") for d in SIDES for z in (0, 180)],
         "Push the wheels onto the axles, cross hole towards the robot, up to the grey bushes. Push a yellow half bush onto each axle end. No tyre may touch a white beam, and the two rear wheels must turn freely."
         "|Skyv hjulene på akslene med krysshullet mot roboten, helt inn til de grå bøssingene. Skyv en gul halvbøssing på hver akselende. Ingen dekk skal berøre en hvit bjelke, og de to bakhjulene skal rulle fritt."
         "|Наденьте колёса на оси крестовым отверстием к роботу, вплотную к серым втулкам. На конец каждой оси наденьте жёлтую полувтулку. Шины не должны касаться белых балок, а два задних колеса должны свободно вращаться."
         "|Schiebe die Räder mit dem Kreuzloch zum Roboter auf die Achsen, bis an die grauen Buchsen. Stecke auf jedes Achsende eine gelbe Halbbuchse. Kein Reifen darf einen weißen Balken berühren, und die zwei Hinterräder müssen sich frei drehen.",
         join=["wheels"], pull=[("wheels left", (110, 0, 0)), ("wheels right", (-110, 0, 0)), ((1, 2), (170, 0, 0)), ((3, 4), (-170, 0, 0))]),
]

build(__file__, "Snow Scout", steps, "3 × 25 cm", [
    ("The two front wheels are driven, the two rear wheels roll along. Use a positive speed on B and C to drive forward. One turn of both motors moves the robot about 17.6 cm. This is calculated, not measured.",
     "De to forhjulene er drevet, de to bakhjulene ruller med. Bruk positiv fart på B og C for å kjøre fremover. Én runde på begge motorene flytter roboten omtrent 17,6 cm. Dette er regnet ut, ikke målt.",
     "Два передних колеса ведущие, два задних свободно катятся. Чтобы ехать вперёд, задайте для B и C положительную скорость. Один оборот обоих моторов перемещает робота примерно на 17,6 см. Это расчёт, а не измерение.",
     "Die zwei Vorderräder werden angetrieben, die zwei Hinterräder rollen mit. Nimm für B und C eine positive Geschwindigkeit, um vorwärtszufahren. Eine Umdrehung beider Motoren bewegt den Roboter etwa 17,6 cm. Das ist gerechnet, nicht gemessen."),
    ("Drive at speed 50 or slower. A hard stop from a higher speed can tip the robot onto its nose. This is calculated, not tested.",
     "Kjør med fart 50 eller mindre. En brå stopp fra høyere fart kan få roboten til å tippe over på nesen. Dette er regnet ut, ikke prøvd.",
     "Задавайте скорость не больше 50. При резкой остановке с большей скорости робот может опрокинуться на нос. Это расчёт, а не испытание.",
     "Fahre höchstens mit Geschwindigkeit 50. Bei einem harten Stopp aus höherer Geschwindigkeit kann der Roboter auf die Nase kippen. Das ist gerechnet, nicht getestet."),
    ("To turn, run one motor slower than the other or both against each other. The rear wheels slide sideways then, so a smooth floor is best for tight turns.",
     "For å svinge kjører du den ene motoren saktere enn den andre, eller begge mot hverandre. Da glir bakhjulene sidelengs, så et glatt gulv er best for krappe svinger.",
     "Чтобы повернуть, вращайте один мотор медленнее другого или оба навстречу друг другу. Задние колёса при этом скользят вбок, поэтому крутые повороты лучше делать на гладком полу.",
     "Zum Lenken lässt du einen Motor langsamer laufen als den anderen oder beide gegeneinander. Die Hinterräder rutschen dabei seitlich, deshalb gehen enge Kurven am besten auf glattem Boden."),
    KIT,
    ("Charge the rechargeable battery through the socket below ports 1–4. To change AA cells, pull the two yellow half bushes off the left ends of the 10L axles. Then pull the whole left side with its motor off the EV3.",
     "Lad det oppladbare batteriet gjennom kontakten under portene 1–4. For å bytte AA-batterier trekker du de to gule halvbøssingene av de venstre endene på 10L-akslene. Trekk så hele venstre side med motoren av EV3-klossen.",
     "Аккумулятор заряжайте через разъём под портами 1–4. Чтобы сменить батарейки AA, снимите две жёлтые полувтулки с левых концов осей 10L. Затем снимите с блока EV3 всю левую сторону вместе с мотором.",
     "Lade den Akku über die Buchse unter den Anschlüssen 1–4. Zum Wechseln der AA-Batterien ziehst du die zwei gelben Halbbuchsen von den linken Enden der 10L-Achsen. Ziehe dann die ganze linke Seite mit dem Motor vom EV3 ab.")],
      cover=(1, -.5, -.8), front=(.05, -.15, -1), back=(-.05, -.16, 1), underside=(.2, 1, -.28))
