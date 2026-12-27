"""Bevel-wing Bird, our own two-legged walker with a bevel gear for the wings. Static model, not built yet."""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from assembly import tilt
from ownguide import build, cable
from walkers import KIT, SIDES, XZ, brick, double_motor, double_motor_in, frame, gears, geared_sides, hang, low_pins, motor_cables, p, sides_on, step


def swing(pid, colour, x, y, z, axis="xyz"):
    """A part of the wing shaft, turned half a tooth (15 degrees) back so that the bevel gears mesh."""
    c, s = cos(radians(15)), -sin(radians(15))
    y, z = y + 40, z + 60
    return pid, colour, x, y*c - z*s - 40, y*s + z*c - 60, tilt(axis, -15)


def foot(pid, colour, d, x, y, z, axis="xyz"):
    return p(pid, colour, d*x, d*10 + y, d*(z + 10), axis)


start = brick(-200, 20, "2x25+35")
ev3 = start["parts"][0]
neck = p(99455, 15, 0, -40, -110, "xYZ")
steps = [
    start, *frame(-60),
    step([neck, p(4519, 71, 0, -40, -100, "zXY"), p(3713, 71, 0, -40, -100), p(32270, 0, 0, -40, -80)],
         "Build the head on the table. Push a 3L axle into the medium motor. Push a grey bush and a black 12-tooth bevel gear onto it."
         "|Bygg hodet på bordet. Skyv en 3L-aksel inn i den mellomstore motoren. Skyv en grå bøssing og et svart konisk tannhjul med 12 tenner på den."
         "|Соберите голову на столе. Вставьте ось 3L в средний мотор. Наденьте на неё серую втулку и чёрную коническую шестерню с 12 зубьями."
         "|Baue den Kopf auf dem Tisch. Schiebe eine 3L-Achse in den mittleren Motor. Schiebe eine graue Buchse und ein schwarzes Kegelrad mit 12 Zähnen darauf.",
         unit="head", eye=(.7, -.5, .7)),
    step([p(3707, 0, 0, -80, z) for z in (-180, -160)],
         "On top the motor has three holes: round, cross, round. Push an 8L axle through the cross hole and one through the round hole farther from the gear, equally far out on both sides."
         "|Oppå har motoren tre hull på rad: rundt, kryss, rundt. Skyv en 8L-aksel gjennom krysshullet og en gjennom det runde hullet lengst fra tannhjulet, like langt ut på begge sider."
         "|Сверху у мотора три отверстия в ряд: круглое, крестовое, круглое. Проденьте одну ось 8L через крестовое отверстие, другую через круглое, дальнее от шестерни, поровну с обеих сторон."
         "|Oben hat der Motor drei Löcher in einer Reihe: rund, Kreuz, rund. Schiebe eine 8L-Achse durch das Kreuzloch und eine durch das runde Loch, das weiter vom Zahnrad weg ist, auf beiden Seiten gleich weit.",
         unit="head", pull=[((1, 2), (200, 0, 0))]),
    step([p(3713, 71, d*40, -80, -160, "Zyx") for d in SIDES],
         "Push a grey bush onto each end of the axle in the cross hole, right up to the motor. The other axle stays free."
         "|Skyv en grå bøssing på hver ende av akselen i krysshullet, helt inn til motoren. Den andre akselen er fortsatt fri."
         "|На оба конца оси в крестовом отверстии наденьте по серой втулке вплотную к мотору. Другая ось пока остаётся свободной."
         "|Schiebe auf jedes Ende der Achse im Kreuzloch eine graue Buchse, bis an den Motor. Die andere Achse bleibt frei.",
         unit="head"),
    step([p(32524, 71, d*60, -80, -160, XZ) for d in SIDES] + [p("32123a", 14, d*75, -80, z, "Zyx") for d in SIDES for z in (-180, -160)],
         "Press a grey 7L beam onto the axle ends on each side with holes 4 and 5, counted from the end near the gear. Push a yellow half bush onto each of the four axle ends."
         "|Trykk en grå 7L-bjelke på akselendene på hver side med hull 4 og 5, talt fra enden ved tannhjulet. Skyv en gul halvbøssing på hver av de fire akselendene."
         "|С каждой стороны наденьте на концы осей серую балку 7L отверстиями 4 и 5, считая от конца у шестерни. На все четыре конца осей наденьте по жёлтой полувтулке."
         "|Drücke auf jeder Seite einen grauen 7L-Balken auf die Achsenden, mit Loch 4 und 5 vom Ende beim Zahnrad gezählt. Stecke auf jedes der vier Achsenden eine gelbe Halbbuchse.",
         unit="head", pull=[(1, (70, 0, 0)), (2, (-70, 0, 0)), ((3, 4), (120, 0, 0)), ((5, 6), (-120, 0, 0))]),
    step([p(2780, 0, d*70, -80, z) for d in SIDES for z in (-100, -120)],
         "Push black pins from outside into holes 1 and 2 of each 7L beam, at the end near the gear."
         "|Skyv svarte pinner utenfra inn i hull 1 og 2 i hver 7L-bjelke, i enden ved tannhjulet."
         "|Снаружи вставьте чёрные штифты в отверстия 1 и 2 каждой балки 7L, на конце у шестерни."
         "|Stecke von außen schwarze Stifte in Loch 1 und 2 jedes 7L-Balkens, am Ende beim Zahnrad.",
         unit="head", eye=(.71, -.55, .71)),
    step([p(32526, 71, -80, -80, -140, "yXz")],
         "Press a grey L beam onto the two right pins with holes 3 and 4 of its long arm. The corner is hole 1. The short arm hangs down behind the gear."
         "|Trykk en grå L-bjelke på de to høyre pinnene med hull 3 og 4 i langarmen. Hjørnet er hull 1. Kortarmen henger ned bak tannhjulet."
         "|Наденьте серую угловую балку на два правых штифта отверстиями 3 и 4 длинного плеча. Угол считается отверстием 1. Короткое плечо свисает вниз за шестернёй."
         "|Drücke einen grauen Winkelbalken mit Loch 3 und 4 des langen Arms auf die zwei rechten Stifte. Die Ecke ist Loch 1. Der kurze Arm hängt hinter dem Zahnrad nach unten.",
         unit="head", eye=(-.7, -.5, .75)),
    step([swing(60485, 71, 50, -40, -60), swing(59443, 4, -40, -40, -60, "Zyx"), swing(32270, 0, 20, -40, -60, "Zyx"),
          *(swing(3713, 71, x, -40, -60, "Zyx") for x in (40, 60))],
         "Now the wing shaft, also on the table. Push a red axle joiner halfway onto one end of a grey 9L axle. From the other end push on the second bevel gear and two grey bushes."
         "|Så kommer vingeakselen, også på bordet. Skyv en rød akselkobling halvveis på den ene enden av en grå 9L-aksel. Skyv det andre koniske tannhjulet og to grå bøssinger på fra den andre enden."
         "|Теперь ось крыльев, тоже на столе. На один конец серой оси 9L наденьте до половины красную муфту для осей. С другого конца наденьте вторую коническую шестерню и две серые втулки."
         "|Jetzt kommt die Flügelwelle, auch auf dem Tisch. Schiebe einen roten Achsverbinder zur Hälfte auf ein Ende einer grauen 9L-Achse. Schiebe vom anderen Ende das zweite Kegelrad und zwei graue Buchsen darauf.",
         unit="shaft", eye=(.4, -.5, 1), pull=[(1, (0, 0, 0)), (2, (-70, 0, 0)), (3, (150, 0, 0)), (4, (175, 0, 0)), (5, (200, 0, 0))]),
    step([swing(32073, 71, -90, -40, -60), swing("32123a", 14, -65, -40, -60, "Zyx")],
         "Push a yellow half bush onto a grey 5L axle, 1L from the end. Push that end into the joiner, up to the middle. The half bush touches the joiner."
         "|Skyv en gul halvbøssing på en grå 5L-aksel, 1L fra enden. Skyv den enden inn i koblingen, til midten. Halvbøssingen ligger inntil koblingen."
         "|Наденьте жёлтую полувтулку на серую ось 5L, в 1L от конца. Вставьте этот конец в муфту до середины. Полувтулка прилегает к муфте."
         "|Schiebe eine gelbe Halbbuchse auf eine graue 5L-Achse, 1L vom Ende. Schiebe dieses Ende bis zur Mitte in den Verbinder. Die Halbbuchse liegt am Verbinder an.",
         unit="shaft", eye=(.4, -.5, 1), pull=[(1, (-130, 0, 0)), (2, (-75, 0, 0))]),
    step([], "Push the end with the yellow half bush from the left through the last hole of the L beam's short arm. Turn the shaft until the teeth of both bevel gears mesh."
         "|Skyv enden med den gule halvbøssingen fra venstre gjennom det siste hullet i kortarmen på L-bjelken. Drei akselen til tennene på begge de koniske tannhjulene griper inn i hverandre."
         "|Проденьте конец с жёлтой полувтулкой слева через последнее отверстие короткого плеча угловой балки. Поворачивайте ось, пока зубья обеих конических шестерён не войдут в зацепление."
         "|Schiebe das Ende mit der gelben Halbbuchse von links durch das letzte Loch am kurzen Arm des Winkelbalkens. Drehe die Welle, bis die Zähne beider Kegelräder ineinandergreifen.",
         unit="head", join=["shaft"], pull=[("shaft", (190, 0, 0))], eye=(.6, -.5, .8)),
    step([p(32526, 71, 80, -80, -140, "yXz")] + [p(2780, 0, d*90, y, -60) for d in SIDES for y in (-80, -60)],
         "Press the second grey L beam onto the shaft and the two left pins, again with holes 3 and 4. On both sides push black pins from outside into the corner hole and the hole below it."
         "|Trykk den andre grå L-bjelken på akselen og de to venstre pinnene, igjen med hull 3 og 4. Skyv svarte pinner utenfra inn i hjørnehullet og hullet under på begge sider."
         "|Наденьте вторую серую угловую балку на ось и два левых штифта, снова отверстиями 3 и 4. С обеих сторон вставьте снаружи чёрные штифты в угловое отверстие и в отверстие под ним."
         "|Drücke den zweiten grauen Winkelbalken auf die Welle und die zwei linken Stifte, wieder mit Loch 3 und 4. Stecke auf beiden Seiten von außen schwarze Stifte in das Eckloch und das Loch darunter.",
         unit="head", eye=(.71, -.55, .71), pull=[(1, (120, 0, 0)), ((2, 3), (190, 0, 0)), ((4, 5), (-90, 0, 0))]),
    *hang(-60,
          "Hold the head below the ports, the cable socket to the front. Push its two left pins from the inner side into holes 7 and 8 of the left front beam, counted from the top. The wing shaft goes through hole 9."
          "|Hold hodet under portene med kabelkontakten fremover. Skyv de to venstre pinnene fra innsiden inn i hull 7 og 8 i den venstre fremre bjelken, talt ovenfra. Vingeakselen går gjennom hull 9."
          "|Держите голову под портами, разъёмом вперёд. Вставьте два её левых штифта с внутренней стороны в отверстия 7 и 8 левой передней балки, считая сверху. Ось крыльев проходит через отверстие 9."
          "|Halte den Kopf unter die Anschlüsse, den Kabelanschluss nach vorn. Stecke seine zwei linken Stifte von innen in Loch 7 und 8 des linken vorderen Balkens, von oben gezählt. Die Flügelwelle geht durch Loch 9.",
          "Press a {beam} onto the right front pins. The pins of the EV3 go into holes 1 and 3, the pins of the head into holes 7 and 8. The wing shaft goes through hole 9."
          "|Trykk en {beam} på de fremre pinnene på høyre side. Pinnene i EV3-klossen går i hull 1 og 3, pinnene i hodet i hull 7 og 8. Vingeakselen går gjennom hull 9."
          "|Наденьте {beam} на передние штифты с правой стороны. Штифты блока EV3 входят в отверстия 1 и 3, штифты головы в отверстия 7 и 8. Ось крыльев проходит через отверстие 9."
          "|Drücke einen {beam} auf die vorderen Stifte der rechten Seite. Die Stifte des EV3 kommen in Loch 1 und 3, die Stifte des Kopfs in Loch 7 und 8. Die Flügelwelle geht durch Loch 9.", far=190),
    low_pins(-60), *double_motor(), *geared_sides(), double_motor_in("grey"), sides_on(5, 13), motor_cables(ev3), *gears(),
]


def link(d, text):
    return step([p(3673, 71, d*150, d*10, d*10 + z) for z in (-80, 0, 80)] + [p(32278, 15, d*160, d*10, d*10, XZ)], text,
                eye=(d*.8, -.35, -.6), zoom=70)


def frames(d, text):
    return step([foot(2780, 0, d, 170, 0, z) for z in (-140, -100, 20, 60)] + [foot(64179, 71, d, 180, 40, z, "yxZ") for z in (-120, 40)],
                text, eye=(d*.8, -.35, -.6))


def toes(d, first, last):
    """The two mirrored toes of one foot."""
    ends = ((-200, 1), (120, -1))
    name = "left" if d > 0 else "right"
    return [
        step([part for z, s in ends for part in (foot(32526, 71, d, 180, 20, z, "Xzy" if d > 0 else "xZy"),
                                                 *(foot(2780, 0, d, 180, y, z + s*10, "zxy") for y in (20, 40, 60)))],
             first, unit=name, eye=(d*.8, -.5, -.7), pull=[((1, 5), (0, 0, 0)), ((2, 3, 4), (0, 0, d*80)), ((6, 7, 8), (0, 0, -d*80))]),
        step([part for z, s in ends for part in (*(foot(2780, 0, d, x, 100, z + s*10, "zxy") for x in (180, 160, 140)),
                                                 foot(32278, 15, d, 40, 100, z + s*20, "yzx"))],
             "Push black pins into all three holes of each short arm, from the same side as before. Press a white 15L beam onto them with its first three holes, its end at the corner."
             "|Skyv svarte pinner inn i alle tre hullene i hver kortarm, fra samme side som før. Trykk en hvit 15L-bjelke på dem med de tre første hullene, med enden ved hjørnet."
             "|Во все три отверстия каждого короткого плеча вставьте чёрные штифты с той же стороны, что и раньше. Наденьте на них белую балку 15L тремя первыми отверстиями, концом у угла."
             "|Stecke schwarze Stifte in alle drei Löcher jedes kurzen Arms, von derselben Seite wie vorher. Drücke einen weißen 15L-Balken mit seinen ersten drei Löchern darauf, das Ende an der Ecke.",
             unit=name, eye=(d*.8, -.5, -.7),
             pull=[((1, 2, 3), (0, 0, d*60)), (4, (0, 0, d*110)), ((5, 6, 7), (0, 0, -d*60)), (8, (0, 0, -d*110))]),
        step([], last, join=[name], eye=(d*.8, .25, -.8)),
    ]


steps += [
    link(1, "Left side: push a grey smooth pin into the lower rear hole of each of the three 24-tooth gears. Press a white 15L beam onto the pins with holes 4, 8 and 12."
         "|Venstre side: Skyv en grå glatt pinne inn i det nedre, bakre hullet i hvert av de tre tannhjulene med 24 tenner. Trykk en hvit 15L-bjelke på pinnene med hull 4, 8 og 12."
         "|Левая сторона: вставьте серый гладкий штифт в нижнее заднее отверстие каждой из трёх шестерён с 24 зубьями. Наденьте на штифты белую балку 15L отверстиями 4, 8 и 12."
         "|Linke Seite: Stecke einen grauen glatten Stift in das untere hintere Loch von jedem der drei Zahnräder mit 24 Zähnen. Drücke einen weißen 15L-Balken mit Loch 4, 8 und 12 auf die Stifte."),
    link(-1, "Right side: push the grey smooth pins into the upper front holes of the gears. Press the second white 15L beam on with holes 4, 8 and 12. The left outer beam is now low, the right one high, both parallel to the inner beams."
         "|Høyre side: Skyv de grå glatte pinnene inn i de øvre, fremre hullene på de tre tannhjulene. Trykk på den andre hvite 15L-bjelken med hull 4, 8 og 12. Den venstre ytre bjelken står nå lavt, den høyre høyt, begge parallelt med bjelkene bak."
         "|Правая сторона: вставьте серые гладкие штифты в верхние передние отверстия трёх шестерён. Наденьте вторую белую балку 15L отверстиями 4, 8 и 12. Левая наружная балка теперь внизу, правая вверху, обе параллельны балкам за ними."
         "|Rechte Seite: Stecke die grauen glatten Stifte in die oberen vorderen Löcher der drei Zahnräder. Drücke den zweiten weißen 15L-Balken mit Loch 4, 8 und 12 auf. Der linke äußere Balken steht jetzt tief, der rechte hoch, beide parallel zu den Balken dahinter."),
    frames(1, "Left side: push black pins from outside into holes 1, 3, 9 and 11 of the outer 15L beam, counted from the front. Hold two grey 5 × 7 frames, long side up. Press the two middle holes of that side onto each pair."
         "|Venstre side: Skyv svarte pinner utenfra inn i hull 1, 3, 9 og 11 i den ytre 15L-bjelken, talt forfra. Hold to grå 5 × 7-rammer med en langside øverst. Trykk de to midterste hullene på den siden på hvert par pinner."
         "|Левая сторона: снаружи вставьте чёрные штифты в отверстия 1, 3, 9 и 11 наружной балки 15L, считая спереди. Держите две серые рамы 5 × 7 длинной стороной вверх. Наденьте двумя средними отверстиями этой стороны на каждую пару штифтов."
         "|Linke Seite: Stecke von außen schwarze Stifte in Loch 1, 3, 9 und 11 des äußeren 15L-Balkens, von vorn gezählt. Halte zwei graue 5 × 7-Rahmen mit einer langen Seite nach oben. Drücke die zwei mittleren Löcher dieser Seite auf jedes Stiftpaar."),
    frames(-1, "Right side: here the black pins go into holes 5, 7, 13 and 15, counted from the front. Press the other two 5 × 7 frames on in the same way."
         "|Høyre side: Her går de svarte pinnene i hull 5, 7, 13 og 15, talt forfra. Trykk på de to andre 5 × 7-rammene på samme måte."
         "|Правая сторона: здесь чёрные штифты входят в отверстия 5, 7, 13 и 15, считая спереди. Так же наденьте две другие рамы 5 × 7."
         "|Rechte Seite: Hier kommen die schwarzen Stifte in Loch 5, 7, 13 und 15, von vorn gezählt. Drücke die anderen zwei 5 × 7-Rahmen genauso auf."),
    *toes(1, "Build two toes for the left foot on the table, mirrored. Push black pins into the three end holes of the long arm of two grey L beams. The pins of the two toes point towards each other."
          "|Bygg to tær til den venstre foten på bordet, speilvendt. Skyv svarte pinner inn i de tre ytterste hullene i langarmen på to grå L-bjelker. Pinnene på de to tærne peker mot hverandre."
          "|Соберите на столе два пальца для левой ступни, зеркально. Вставьте чёрные штифты в три крайних отверстия длинного плеча двух серых угловых балок. Штифты обоих пальцев смотрят навстречу друг другу."
          "|Baue auf dem Tisch zwei Zehen für den linken Fuß, spiegelbildlich. Stecke schwarze Stifte in die drei Endlöcher des langen Arms von zwei grauen Winkelbalken. Die Stifte der zwei Zehen zeigen zueinander.",
          "Press one toe from the front onto the front end of the left frames, the other from the rear onto their rear end. The long arms stand upright. The white beams lie under the frames and point inwards."
          "|Trykk den ene tåen forfra på den fremre enden av de venstre rammene, den andre bakfra på den bakre enden. Langarmene står loddrett. De hvite bjelkene ligger under rammene og peker innover."
          "|Наденьте один палец спереди на передний конец левых рам, другой сзади на задний конец. Длинные плечи стоят вертикально. Белые балки лежат под рамами и смотрят внутрь."
          "|Drücke eine Zehe von vorn auf das vordere Ende der linken Rahmen, die andere von hinten auf das hintere Ende. Die langen Arme stehen aufrecht. Die weißen Balken liegen unter den Rahmen und zeigen nach innen."),
    *toes(-1, "Build two toes for the right foot in the same way, again mirrored. Start with black pins in the three end holes of both long arms."
          "|Bygg to tær til den høyre foten på samme måte, igjen speilvendt. Begynn med svarte pinner i de tre ytterste hullene i begge langarmene."
          "|Так же соберите два пальца для правой ступни, снова зеркально. Начните с чёрных штифтов в трёх крайних отверстиях обоих длинных плеч."
          "|Baue genauso zwei Zehen für den rechten Fuß, wieder spiegelbildlich. Beginne mit schwarzen Stiften in den drei Endlöchern beider langen Arme.",
          "Press the toes onto the front and the rear end of the right frames. Then lift the robot and turn both middle gears slowly by hand through one full turn. The feet move in turn, and nothing may rub."
          "|Trykk tærne på den fremre og den bakre enden av de høyre rammene. Løft så roboten, og drei begge de midterste tannhjulene sakte en hel runde for hånd. Føttene beveger seg etter tur, og ingenting skal skrape."
          "|Наденьте пальцы на передний и задний концы правых рам. Затем поднимите робота и медленно поверните рукой обе средние шестерни на полный оборот. Ступни двигаются по очереди, и ничто не должно тереться."
          "|Drücke die Zehen auf das vordere und das hintere Ende der rechten Rahmen. Hebe dann den Roboter an und drehe beide mittleren Zahnräder langsam von Hand einmal ganz herum. Die Füße bewegen sich abwechselnd, und nichts darf schleifen."),
    step([swing(32009, 15, d*120, -200, -60, "zXY") for d in SIDES] + [swing("32123a", 14, d*135, -40, -60, "Zyx") for d in SIDES],
         "Push the cross hole at the long end of a white bent beam onto each end of the wing shaft. Both beams lean back a little, tips to the rear. Push a yellow half bush onto each axle end."
         "|Skyv krysshullet i den lange enden av en hvit bøyd bjelke på hver ende av vingeakselen. Begge bjelkene lener seg litt bakover, med tuppene bak. Skyv en gul halvbøssing på hver akselende."
         "|На каждый конец оси крыльев наденьте белую изогнутую балку крестовым отверстием на длинном конце. Обе балки немного наклонены назад, кончиками назад. На каждый конец оси наденьте жёлтую полувтулку."
         "|Schiebe auf jedes Ende der Flügelwelle einen weißen gebogenen Balken mit dem Kreuzloch am langen Ende. Beide Balken neigen sich etwas nach hinten, die Spitzen hinten. Stecke auf jedes Achsende eine gelbe Halbbuchse.",
         eye=(.7, -.4, -.8), pull=[(1, (70, 0, 0)), (2, (-70, 0, 0)), (3, (130, 0, 0)), (4, (-130, 0, 0))]),
    step([swing(2780, 0, d*130, y, -60) for d in SIDES for y in (-120, -100)] +
         [swing(87086 if d > 0 else 87080, 0, d*141, -60, -60, "zXY" if d > 0 else "ZxY") for d in SIDES],
         "Count the axle hole of each bent beam as hole 1. Push black pins from outside into holes 4 and 5. Press a black panel onto each pair, the two panels are mirror images."
         "|Tell akselhullet i hver bøyde bjelke som hull 1. Skyv svarte pinner utenfra inn i hull 4 og 5. Trykk et svart panel på hvert par, de to panelene er speilbilder."
         "|Считайте отверстие с осью в каждой изогнутой балке первым. Снаружи вставьте чёрные штифты в отверстия 4 и 5. На каждую пару наденьте чёрную панель, эти две панели зеркальны."
         "|Zähle das Achsloch jedes gebogenen Balkens als Loch 1. Stecke von außen schwarze Stifte in Loch 4 und 5. Drücke auf jedes Paar eine schwarze Verkleidung, die beiden sind Spiegelbilder.",
         eye=(.7, -.4, -.8)),
    step([], "Plug the 35 cm cable into the medium motor. Lead it up past ports 1–4 and over the right edge of the EV3 to port A. Keep it away from the wings."
         "|Sett kabelen på 35 cm i den mellomstore motoren. Før den opp forbi portene 1–4 og over høyre kant av EV3-klossen til port A. Hold den unna vingene."
         "|Вставьте кабель 35 см в средний мотор. Проведите его вверх мимо портов 1–4 и через правый край блока EV3 к порту A. Держите его подальше от крыльев."
         "|Stecke das 35-cm-Kabel in den mittleren Motor. Führe es an den Anschlüssen 1–4 vorbei nach oben und über die rechte Kante des EV3 zu Anschluss A. Halte es von den Flügeln fern.",
         arrows=[cable(neck, ev3, "A", (-30, -160, -260), (-90, -262, -90), (-95, -275, 90), out=30, lift=50)], eye=(-.6, -.9, .9)),
]

build(__file__, "Bevel-wing Bird", steps, "2 × 25 cm, 1 × 35 cm", [
    ("Both large motors turn one common axle. The two feet move in turn: one stands and pushes the robot forward, the other lifts and swings ahead. The long toes reach under the body, so the bird can stand on one foot. This is calculated, not tested.",
     "Begge de store motorene driver én felles aksel. De to føttene beveger seg etter tur: Den ene står og skyver roboten fremover, den andre løftes og svinger frem. De lange tærne når inn under kroppen, så fuglen kan stå på én fot. Dette er regnet ut, ikke prøvd.",
     "Оба больших мотора вращают одну общую ось. Ступни двигаются по очереди: одна стоит и толкает робота вперёд, другая поднимается и переносится. Длинные пальцы заходят под тело, поэтому птица может стоять на одной ступне. Это расчёт, а не испытание.",
     "Beide großen Motoren drehen eine gemeinsame Achse. Die zwei Füße bewegen sich abwechselnd: Einer steht und schiebt den Roboter vorwärts, der andere hebt sich und schwingt nach vorn. Die langen Zehen reichen unter den Körper, deshalb kann der Vogel auf einem Fuß stehen. Das ist gerechnet, nicht getestet."),
    ("Use the same positive speed on B and C to walk forward. Never run one motor alone or the two against each other, because the axle joins them. One turn moves the robot about 2.3 cm. This is calculated, not measured. The robot walks straight and does not steer.",
     "Bruk samme positive fart på B og C for å gå fremover. Kjør aldri bare én motor eller de to mot hverandre, for akselen kobler dem sammen. Én runde flytter roboten omtrent 2,3 cm. Dette er regnet ut, ikke målt. Roboten går rett frem og kan ikke svinge.",
     "Чтобы идти вперёд, задайте для B и C одинаковую положительную скорость. Никогда не включайте только один мотор и не вращайте их навстречу друг другу: они соединены осью. Один оборот перемещает робота примерно на 2,3 см. Это расчёт, а не измерение. Робот идёт прямо и не поворачивает.",
     "Nimm für B und C dieselbe positive Geschwindigkeit, um vorwärtszugehen. Lass nie nur einen Motor laufen und nie beide gegeneinander, denn die Achse verbindet sie. Eine Umdrehung bewegt den Roboter etwa 2,3 cm. Das ist gerechnet, nicht gemessen. Der Roboter geht geradeaus und lenkt nicht."),
    ("The medium motor on port A swings both wings. Set the wings as in the drawing before you start. Turn the motor at most 30° forward and 30° back from there.",
     "Den mellomstore motoren på port A svinger begge vingene. Still vingene som på tegningen før du starter. Drei motoren høyst 30° fremover og 30° bakover derfra.",
     "Средний мотор в порту A качает оба крыла. Перед запуском поставьте крылья, как на рисунке. От этого положения поворачивайте мотор не больше чем на 30° вперёд и 30° назад.",
     "Der mittlere Motor an Anschluss A schwenkt beide Flügel. Stelle die Flügel vor dem Start wie in der Zeichnung. Drehe den Motor von dort höchstens 30° nach vorn und 30° nach hinten."),
    ("The bird stands on one foot for half of every turn. Before the first run press all pins, gears and frames tight on both sides. Then turn the middle gears by hand until one foot is low, and set the bird on that foot. The other foot should hang about 1 cm above the floor. If it drags, press the joints of the lower foot tight again.",
     "Fuglen står på én fot halvparten av hver runde. Før første kjøring trykker du alle pinner, tannhjul og rammer godt på plass på begge sider. Drei så de midterste tannhjulene for hånd til den ene foten er nede, og sett fuglen på den foten. Den andre foten skal henge omtrent 1 cm over gulvet. Hvis den sleper, trykker du leddene i foten som står, sammen igjen.",
     "Половину каждого оборота птица стоит на одной ступне. Перед первым запуском плотно прижмите все штифты, шестерни и рамы с обеих сторон. Затем поверните рукой средние шестерни, пока одна ступня не опустится, и поставьте птицу на неё. Другая ступня должна висеть примерно в 1 см над полом. Если она задевает пол, снова плотно прижмите соединения опорной ступни.",
     "Der Vogel steht bei jeder Umdrehung zur Hälfte auf einem Fuß. Drücke vor dem ersten Start auf beiden Seiten alle Stifte, Zahnräder und Rahmen fest. Drehe dann die mittleren Zahnräder von Hand, bis ein Fuß unten ist, und stelle den Vogel auf diesen Fuß. Der andere Fuß soll etwa 1 cm über dem Boden hängen. Schleift er, drücke die Verbindungen des stehenden Fußes wieder fest."),
    KIT,
    ("Charge the rechargeable battery through the socket below ports 1–4. To change AA cells, take off the left wing and the two yellow half bushes on the left ends of the 8L axles. Then pull the whole left side off the EV3. When you put it back, set the pins as in steps 30 and 31: left in the lower rear holes, right in the upper front holes.",
     "Lad det oppladbare batteriet gjennom kontakten under portene 1–4. For å bytte AA-batterier tar du av venstre vinge og de to gule halvbøssingene på de venstre endene av 8L-akslene. Trekk så hele venstre side av EV3-klossen. Når du setter den på igjen, stiller du pinnene som i trinn 30 og 31: til venstre i de nedre, bakre hullene, til høyre i de øvre, fremre hullene.",
     "Аккумулятор заряжайте через разъём под портами 1–4. Чтобы сменить батарейки AA, снимите левое крыло и две жёлтые полувтулки с левых концов осей 8L. Затем снимите с блока EV3 всю левую сторону. Когда ставите её обратно, поставьте штифты, как на шагах 30 и 31: слева в нижних задних отверстиях, справа в верхних передних.",
     "Lade den Akku über die Buchse unter den Anschlüssen 1–4. Zum Wechseln der AA-Batterien nimmst du den linken Flügel und die zwei gelben Halbbuchsen an den linken Enden der 8L-Achsen ab. Ziehe dann die ganze linke Seite vom EV3 ab. Stelle beim Aufsetzen die Stifte wie in Schritt 30 und 31: links in den unteren hinteren Löchern, rechts in den oberen vorderen.")],
      cover=(1, -.5, -.8), front=(.05, -.15, -1), back=(-.05, -.16, 1), underside=(.2, 1, -.28))
