"""Desert Walker, our own walker: four feet on joined motors lift the robot over its two soles. Static model, not built yet."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ownguide import build
from walkers import KIT, SIDES, XZ, brick, double_motor, double_motor_in, frame, gears, geared_sides, head, low_pins, motor_cables, p, sensor_cable, sides_on, step

start = brick(-200, -20, "3x25")
ev3 = start["parts"][0]
hung = head(95648, -100, white=True)
steps = [
    start, *frame(-100, white=True), *hung, sensor_cable(hung[0]["parts"][0], ev3, "1"), low_pins(-100, white=True),
    *double_motor(), *geared_sides(), double_motor_in("white"), sides_on(3, 11),
    step([p(41239, 71, d*120, 80, 0, XZ) for d in SIDES],
         "Press a grey 13L beam onto the last two pins of each side with holes 2 and 10, counted from the front. These are the soles that stand on the floor."
         "|Trykk en grå 13L-bjelke på de to siste pinnene på hver side med hull 2 og 10, talt forfra. Dette er sålene som står på gulvet."
         "|С каждой стороны наденьте на два последних штифта серую балку 13L отверстиями 2 и 10, считая спереди. Это подошвы, они стоят на полу."
         "|Drücke auf jeder Seite einen grauen 13L-Balken auf die letzten zwei Stifte, mit Loch 2 und 10 von vorn gezählt. Das sind die Sohlen, sie stehen auf dem Boden.",
         flip=True),
    motor_cables(ev3), *gears(),
]


def link(d, text):
    return step([p(3673, 71, d*150, -10, z - 10) for z in (-80, 80)] + [p(32278, 15, d*160, -10, -10, XZ)], text,
                eye=(d*.8, -.35, -.6), zoom=70)


def legs(d, text):
    return step([p(2780, 0, d*170, -10, e*z - 10) for e in (-1, 1) for z in (100, 140)] +
                [p(64179, 71, d*180, 30, e*120 - 10, "yxZ") for e in (-1, 1)], text, eye=(d*.8, -.35, -.6))


steps += [
    link(1, "Left side: push a grey smooth pin into the upper front hole of the front and the rear 24-tooth gear. The middle gear stays free. Press a white 15L beam onto the pins with holes 4 and 12."
         "|Venstre side: Skyv en grå glatt pinne inn i det øvre, fremre hullet i det fremre og det bakre tannhjulet med 24 tenner. Det midterste tannhjulet er ledig. Trykk en hvit 15L-bjelke på pinnene med hull 4 og 12."
         "|Левая сторона: вставьте серый гладкий штифт в верхнее переднее отверстие передней и задней шестерни с 24 зубьями. Средняя шестерня остаётся свободной. Наденьте на штифты белую балку 15L отверстиями 4 и 12."
         "|Linke Seite: Stecke einen grauen glatten Stift in das obere vordere Loch des vorderen und des hinteren Zahnrads mit 24 Zähnen. Das mittlere Zahnrad bleibt frei. Drücke einen weißen 15L-Balken mit Loch 4 und 12 auf die Stifte."),
    link(-1, "Right side: use the upper front holes here too. Press the second white 15L beam on with holes 4 and 12. Both outer beams are now equally high and parallel to the beams behind them."
         "|Høyre side: Bruk de øvre, fremre hullene her også. Trykk på den andre hvite 15L-bjelken med hull 4 og 12. Begge de ytre bjelkene står nå like høyt og parallelt med bjelkene bak."
         "|Правая сторона: здесь тоже используйте верхние передние отверстия. Наденьте вторую белую балку 15L отверстиями 4 и 12. Обе наружные балки теперь на одной высоте и параллельны балкам за ними."
         "|Rechte Seite: Nimm auch hier die oberen vorderen Löcher. Drücke den zweiten weißen 15L-Balken mit Loch 4 und 12 auf. Beide äußeren Balken stehen jetzt gleich hoch und parallel zu den Balken dahinter."),
    legs(1, "Push black pins from outside into holes 1, 3, 13 and 15 of the left outer beam. Hold two grey 5 × 7 frames with a long side on top. Press the two middle holes of that side onto each pair of pins."
         "|Skyv svarte pinner utenfra inn i hull 1, 3, 13 og 15 i den venstre ytre bjelken. Hold to grå 5 × 7-rammer med en langside øverst. Trykk de to midterste hullene på den siden på hvert par pinner."
         "|Снаружи вставьте чёрные штифты в отверстия 1, 3, 13 и 15 левой наружной балки. Держите две серые рамы 5 × 7 длинной стороной вверх. Наденьте двумя средними отверстиями этой стороны на каждую пару штифтов."
         "|Stecke von außen schwarze Stifte in Loch 1, 3, 13 und 15 des linken äußeren Balkens. Halte zwei graue 5 × 7-Rahmen mit einer langen Seite nach oben. Drücke die zwei mittleren Löcher dieser Seite auf jedes Stiftpaar."),
    legs(-1, "Build the right legs in the same way. Then lift the robot and turn both middle gears slowly by hand through one full turn. All four legs move together, nothing rubs, and the cables stay away from the gears."
         "|Bygg de høyre beina på samme måte. Løft så roboten, og drei begge de midterste tannhjulene sakte en hel runde for hånd. Alle fire beina beveger seg samtidig, ingenting skraper, og kablene er unna tannhjulene."
         "|Так же соберите правые ноги. Затем поднимите робота и медленно поверните рукой обе средние шестерни на полный оборот. Все четыре ноги движутся вместе, ничто не трётся, а кабели не касаются шестерён."
         "|Baue die rechten Beine genauso. Hebe dann den Roboter an und drehe beide mittleren Zahnräder langsam von Hand einmal ganz herum. Alle vier Beine bewegen sich zusammen, nichts schleift, und die Kabel bleiben von den Zahnrädern weg."),
]

build(__file__, "Desert Walker", steps, "3 × 25 cm", [
    ("Both motors turn one common axle and move all four legs together. The legs go down, lift the robot and carry it one step forward. Then the robot stands on its two long soles while the legs swing forward again.",
     "Begge motorene driver én felles aksel og beveger alle fire beina samtidig. Beina går ned, løfter roboten og bærer den ett skritt fremover. Så står roboten på de to lange sålene mens beina svinger fremover igjen.",
     "Оба мотора вращают одну общую ось и двигают все четыре ноги вместе. Ноги опускаются, поднимают робота и переносят его на шаг вперёд. Затем робот стоит на двух длинных подошвах, а ноги снова идут вперёд.",
     "Beide Motoren drehen eine gemeinsame Achse und bewegen alle vier Beine zusammen. Die Beine gehen nach unten, heben den Roboter an und tragen ihn einen Schritt vorwärts. Dann steht der Roboter auf den zwei langen Sohlen, und die Beine schwingen wieder nach vorn."),
    ("Use the same positive speed on B and C to walk forward. Never run one motor alone or the two against each other, because the axle joins them. One turn moves the robot about 1.1 cm. This is calculated, not measured. The robot walks straight and does not steer.",
     "Bruk samme positive fart på B og C for å gå fremover. Kjør aldri bare én motor eller de to mot hverandre, for akselen kobler dem sammen. Én runde flytter roboten omtrent 1,1 cm. Dette er regnet ut, ikke målt. Roboten går rett frem og kan ikke svinge.",
     "Чтобы идти вперёд, задайте для B и C одинаковую положительную скорость. Никогда не включайте только один мотор и не вращайте их навстречу друг другу: они соединены осью. Один оборот перемещает робота примерно на 1,1 см. Это расчёт, а не измерение. Робот идёт прямо и не поворачивает.",
     "Nimm für B und C dieselbe positive Geschwindigkeit, um vorwärtszugehen. Lass nie nur einen Motor laufen und nie beide gegeneinander, denn die Achse verbindet sie. Eine Umdrehung bewegt den Roboter etwa 1,1 cm. Das ist gerechnet, nicht gemessen. Der Roboter geht geradeaus und lenkt nicht."),
    KIT,
    ("Charge the rechargeable battery through the socket below ports 1–4. To change AA cells, pull the two yellow half bushes off the left ends of the 10L axles. Then pull the whole left side off the EV3. When you put it back, set the pins as in steps 26 and 27: in the upper front holes on both sides. The legs of both sides are then equally high and equally far forward.",
     "Lad det oppladbare batteriet gjennom kontakten under portene 1–4. For å bytte AA-batterier trekker du de to gule halvbøssingene av de venstre endene på 10L-akslene. Trekk så hele venstre side av EV3-klossen. Når du setter den på igjen, stiller du pinnene som i trinn 26 og 27: i de øvre, fremre hullene på begge sider. Da står beina på begge sider like høyt og like langt fremme.",
     "Аккумулятор заряжайте через разъём под портами 1–4. Чтобы сменить батарейки AA, снимите две жёлтые полувтулки с левых концов осей 10L. Затем снимите с блока EV3 всю левую сторону. Когда ставите её обратно, поставьте штифты, как на шагах 26 и 27: в верхних передних отверстиях с обеих сторон. Тогда ноги обеих сторон стоят на одной высоте и одинаково далеко впереди.",
     "Lade den Akku über die Buchse unter den Anschlüssen 1–4. Zum Wechseln der AA-Batterien ziehst du die zwei gelben Halbbuchsen von den linken Enden der 10L-Achsen. Ziehe dann die ganze linke Seite vom EV3 ab. Stelle beim Aufsetzen die Stifte wie in Schritt 26 und 27: auf beiden Seiten in den oberen vorderen Löchern. Dann stehen die Beine beider Seiten gleich hoch und gleich weit vorn.")],
      cover=(1, -.5, -.8), front=(.05, -.15, -1), back=(-.05, -.16, 1), underside=(.2, 1, -.28))
