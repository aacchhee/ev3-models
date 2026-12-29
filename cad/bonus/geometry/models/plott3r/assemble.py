"""BANNER PRINT3R, the 31313 PLOTT3R. One step for each numbered step of the LEGO booklet, two or three for a long one."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import *

SHA256 = "ff1936bbcb4c94532aa5067af1a5b2105202afba92131eb5abe5ac9dafc47177"
SITE = dict(title='BANNER PRINT3R', designer='Ralph Hempel',
            cables={'25 cm': 1, '35 cm': 1, '50 cm': 1}, ports={
    'A': ['medium motor, moves the pen carriage', 'mellomstor motor, flytter pennevognen',
          'средний мотор, двигает каретку с фломастером', 'mittlerer Motor, bewegt den Stiftschlitten'],
    'B': ['large motor next to the EV3, lifts the pen', 'stor motor ved siden av EV3, løfter pennen',
          'большой мотор рядом с EV3, поднимает фломастер', 'großer Motor neben dem EV3, hebt den Stift'],
    'C': ['large motor on the gear side, feeds the paper', 'stor motor på tannhjulssiden, mater papiret',
          'большой мотор со стороны шестерён, подаёт бумагу', 'großer Motor auf der Zahnradseite, zieht das Papier ein']})
CABLES = {}
STEPS, FOCUS, DETAILS = [], {}, {}
PULL, ARROWS, PARKED, ZOOM, CLOSE, SECTIONS, PROPS = {}, {}, {}, {}, {}, {}, {}  # Labels and vectors as in bonus.py.
MARKS = True  # A green ring or cross on every hole that takes a part.
sides = (-1, 1)
beam = {2: 60483, 3: 32523, 5: 32316, 7: 32524, 9: 40490, 11: 32525, 13: 41239, 15: 32278}
tan = 19

# The booklet draws the bed from two corners: with the gears in front (pp. 8-15,
# 18-19, 29-33, 40-43, 47) and with the motor sockets in front.
GEARS = [-.65, -.39, .65]
SOCKETS = [.65, -.39, -.65]
UNDER = [.65, .39, .65, 0, 1, 0]
STEEP = [.7, .8, .3, 0, 1, 0]  # Shows all four holes for the links under the bed.
BACK = [.65, -.39, .65]  # The other end of the EV3, as the second picture on page 59.
EYE = GEARS

bench = base = 0  # First step and last earlier part of the unit on the table.
moved = 0  # Parts of this step up to here have their way in.


def count():
    return sum(len(step[3]) for step in STEPS)


def stage(first, last, en, nb, ru, de, eye=EYE):
    global moved
    STEPS.append((first, last, [en, nb, ru, de], [], eye))
    moved = count()
    if bench:
        FOCUS[len(STEPS)] = bench


def table():
    """The next steps build a unit apart from the printer."""
    global bench, base
    bench, base = len(STEPS)+1, count()


def put(pid, col, x, y, z, code='xyz'):
    # The drawings measure X toward the geared edge. Reverse that convention
    # for LDraw and reverse one symmetry axis on each part to retain handedness.
    mirror = 1 if pid in (2780, 6558, 3673, 43093, 32054, 32009, 32271, 32140,
                           60484, 55013, 6587, 87083, 6628) else 0
    m = basis(code) if isinstance(code, str) else code
    turn = tuple(-v if ((j < 3) != (j%3 == mirror)) else v for j, v in enumerate(m))
    part(STEPS[-1][3], pid, col, -x, y, z, turn)


def pin(x, y, z, direction='xyz', pid=2780):
    put(pid, {2780:black, 6558:blue, 43093:blue, 32054:red,
              32556:tan, 3673:grey}[pid], x, y, z, direction)


def bar(length, x, y, z, code='Yxz', color=black):
    put(beam[length], color, x, y, z, code)


def pull(x, y, z, parts=None):
    """Draw the parts since the last pull, or the given #n, this far back along their way in."""
    global moved
    if parts is None:
        parts, moved = range(moved+1, count()+1), count()
    if x or y or z:
        PULL.setdefault(f"{len(STEPS):02}", []).append((parts, (-x, y, z)))


def show(*parts, label=None):
    """Give earlier parts their full colour in this step, in their place."""
    PULL.setdefault(label or f"{len(STEPS):02}", []).append((parts, (0, 0, 0)))


def arc(x, y, z, radius, start, end, turn):
    """An arrow round an axis through this point, from one angle to another. turn gives the point at an angle."""
    arrow(*(tuple(a+radius*b for a, b in zip((x, y, z), turn(radians(start+(end-start)*k/8)))) for k in range(9)))


def arrow(*points):
    ARROWS.setdefault(f"{len(STEPS):02}", []).append(tuple((-x, y, z) for x, y, z in points))


def park(x, y, z, step=None):
    """The part just placed waits off its seat up to and including this step."""
    PARKED[count()] = step or len(STEPS), (-x, y, z)


def mount(first, last, en, nb, ru, de, way, eye=EYE):
    """Move the finished unit from the table to the printer."""
    global bench
    bench = 0
    stage(first, last, en, nb, ru, de, eye)
    pull(*way, range(base+1, count()+1))


def across(side):
    return 'xyz' if side > 0 else 'XyZ'


def hub(side):
    return 'Zyx' if side > 0 else 'zyX'


# X is the pen traverse, Z the paper feed.
def rail(page, x, lead, gear):
    stage(page, page, *(a+b for a, b in zip(lead, (
          "Push a blue axle pin into each end of three red blocks, cross end first. The round ends point down.",
          "Skyv en blå akselpinne inn i hver ende av tre røde klosser, kryssenden først. De runde endene peker ned.",
          "Вставьте синий осевой штифт в каждый конец трёх красных блоков крестовым концом. Круглые концы смотрят вниз.",
          "Stecke einen blauen Achsstift in jedes Ende von drei roten Blöcken, das Kreuzende zuerst. Die runden Enden zeigen nach unten."))),
          SOCKETS)
    for z in (-60, 0, 60):
        put(32184, red, x, 0, z, 'yzx')
        pull(0, 0, 0)
        for d in (-20, 20):
            pin(x, 10, z+d, 'Yxz', 43093)
        pull(0, 60, 0)
    stage(page, page,
          "Press the blocks onto a 15-hole beam. Three holes stay free at each end.",
          "Trykk klossene på en bjelke med 15 hull. Tre hull står tomme i hver ende.",
          "Наденьте блоки на балку с 15 отверстиями. С каждого края остаются пустыми три отверстия.",
          "Drücke die Blöcke auf einen Träger mit 15 Löchern. An jedem Ende bleiben drei Löcher frei.", SOCKETS)
    bar(15, x, 20, 0, 'xyz')
    pull(0, 70, 0)
    if gear:
        stage(page, page,
              "Push the 4L axle with stop through the middle block until the stop touches it. Slide the 12-tooth gear up to the block on the other side.",
              "Skyv 4L-akselen med stopp gjennom den midterste klossen til stoppen ligger inntil. Skyv tannhjulet med 12 tenner inntil klossen på den andre siden.",
              "Проденьте ось 4L с упором через средний блок, пока упор не коснётся его. С другой стороны придвиньте к блоку шестерню на 12 зубьев.",
              "Schiebe die 4L-Achse mit Anschlag durch den mittleren Block, bis der Anschlag anliegt. Schiebe auf der anderen Seite das Zahnrad mit 12 Zähnen bis an den Block.", SOCKETS)
        put(87083, dark, 108, 0, 0, 'XyZ')
        pull(-120, 0, 0)
        put(32270, black, 100, 0, 0, 'Zyx')
        pull(80, 0, 0)
    stage(page, page,
          "Push a black pin into the last hole at each end, from below.",
          "Skyv en svart pinne inn i det siste hullet i hver ende, nedenfra.",
          "Вставьте снизу по чёрному штифту в крайние отверстия балки.",
          "Stecke von unten je einen schwarzen Stift in das letzte Loch an jedem Ende.", SOCKETS)
    for z in (-140, 140):
        pin(x, 30, z, 'yxZ')
    pull(0, 60, 0)


# Pages 2-10. Turn both complete rollers by half a 36-tooth pitch.
# A tooth of the centre pinion then faces a gap in each large gear.
def roller_phase(code):
    return tilt(code, 180 / 36)


def roller(page, z, lead):
    def axial(pid, col, x, way, code='Zyx'):
        put(pid, col, x, 0, z, roller_phase(code))
        pull(way, 0, 0)

    def wheel(s, way):
        # The off-centre hub occupies the outboard 20 LDU between the
        # inner bush or joiner and the retaining bush (pp. 3, 6-7).
        put(56145, black, 30*s, 0, z, roller_phase(hub(-s)))
        put(44309, black, 30*s, 0, z, roller_phase(hub(s)))
        pull(way, 0, 0)

    stage(page, page, *(a+b for a, b in zip(lead, (
          "Push the 7L axle halfway into a red axle joiner.",
          "Skyv 7L-akselen halvveis inn i en rød akselkobling.",
          "Вставьте ось 7L в красную муфту до середины.",
          "Schiebe die 7L-Achse bis zur Mitte in einen roten Achsverbinder."))), SOCKETS)
    axial(44294, grey, 60, 70, 'xyz')
    axial(59443, red, -10, 0)
    stage(page, page,
          "Push the 5L axle in from the other side until the axles meet. Slide a red bush along the 7L axle, all the way to the joiner.",
          "Skyv 5L-akselen inn fra den andre siden til akslene møtes. Skyv en rød bøssing langs 7L-akselen, helt inntil koblingen.",
          "С другой стороны вставьте ось 5L, пока оси не встретятся. По оси 7L придвиньте красную втулку вплотную к муфте.",
          "Schiebe die 5L-Achse von der anderen Seite ein, bis sich die Achsen berühren. Schiebe eine rote Buchse auf der 7L-Achse ganz an den Verbinder.", SOCKETS)
    axial(32073, grey, -60, -70, 'xyz')
    axial(3713, red, 20, 150)
    stage(page, page,
          "Pull a tyre onto a rim. Slide the wheel onto the 7L axle, right up to the bush. The deep side of the rim faces the joiner.",
          "Trekk et dekk på en felg. Skyv hjulet inn på 7L-akselen, helt inntil bøssingen. Den dype siden av felgen vender mot koblingen.",
          "Наденьте шину на обод. Наденьте колесо на ось 7L вплотную к втулке. Глубокая сторона обода обращена к муфте.",
          "Ziehe einen Reifen auf eine Felge. Schiebe das Rad auf der 7L-Achse bis an die Buchse. Die tiefe Seite der Felge zeigt zum Verbinder.", SOCKETS)
    wheel(1, 150)
    stage(page, page,
          "Fit the second wheel from the other side up to the joiner, deep side of the rim first. Hold it with a red bush.",
          "Sett på det andre hjulet fra den andre siden, helt inntil koblingen, med den dype siden av felgen først. Hold det på plass med en rød bøssing.",
          "Наденьте второе колесо с другой стороны вплотную к муфте, глубокой стороной обода вперёд. Закрепите его красной втулкой.",
          "Setze das zweite Rad von der anderen Seite bis an den Verbinder auf, die tiefe Seite der Felge voran. Sichere es mit einer roten Buchse.", SOCKETS)
    wheel(-1, -190)
    axial(3713, red, -60, -225)
    stage(page, page,
          "Slide the last red bush onto the long end, up to the wheel.",
          "Skyv den siste røde bøssingen inn på den lange enden, helt inntil hjulet.",
          "На длинный конец наденьте последнюю красную втулку вплотную к колесу.",
          "Schiebe die letzte rote Buchse auf das lange Ende bis an das Rad.", SOCKETS)
    axial(3713, red, 60, 110)


rail(2, 80, ("Start with the rail on the gear side. ", "Begynn med skinnen på tannhjulssiden. ",
             "Начните с балки, на которой будут шестерни. ", "Beginne mit der Schiene auf der Zahnradseite. "), True)
table()
roller(3, 60, ("Build the first roller on the table. ", "Bygg den første rullen på bordet. ",
               "Соберите на столе первый валик. ", "Baue die erste Walze auf dem Tisch. "))
mount(4, 4,
      "Push the long axle end through the round middle hole of an outer block. The small gear and the long axle end are on the same side of the rail. The roller stays loose until step 19.",
      "Skyv den lange akselenden gjennom det runde midthullet i en av de ytre klossene. Det lille tannhjulet og den lange akselenden er på samme side av skinnen. Rullen er løs fram til trinn 19.",
      "Проденьте длинный конец оси через круглое среднее отверстие крайнего блока. Малая шестерня и длинный конец оси находятся с одной стороны балки. До шага 19 валик держится свободно.",
      "Schiebe das lange Achsende durch das runde Mittelloch eines äußeren Blocks. Das kleine Zahnrad und das lange Achsende liegen auf derselben Seite der Schiene. Die Walze bleibt bis Schritt 19 lose.",
      (-130, 0, 0), SOCKETS)
table()
rail_b = count()
rail(5, -80, ("Build the second rail on the table. ", "Bygg den andre skinnen på bordet. ",
              "Соберите на столе вторую балку. ", "Baue die zweite Schiene auf dem Tisch. "), False)
roller_b = count()
table()
roller(6, -60, ("Build the second roller on the table. ", "Bygg den andre rullen på bordet. ",
                "Соберите на столе второй валик. ", "Baue die zweite Walze auf dem Tisch. "))
mount(7, 7,
      "Push the long end of the second roller through the other outer block. Slide the second rail onto both short axle ends. The rollers must turn freely.",
      "Skyv den lange enden av den andre rullen gjennom den andre ytre klossen. Skyv den andre skinnen inn på begge de korte akselendene. Rullene skal gå lett rundt.",
      "Проденьте длинный конец второго валика через другой крайний блок. Наденьте вторую балку на оба коротких конца осей. Валики должны свободно вращаться.",
      "Schiebe das lange Ende der zweiten Walze durch den anderen äußeren Block. Schiebe die zweite Schiene auf beide kurzen Achsenden. Die Walzen müssen sich leicht drehen.",
      (-120, 0, 0), SOCKETS)
pull(-230, 0, 0, range(rail_b+1, roller_b+1))

stage(8, 8,
      "Turn the model around, the small gear towards you. Slide a grey frame over the ends of both rails on each side, then lift it onto the black pins.",
      "Snu modellen så det lille tannhjulet vender mot deg. Skyv en grå ramme over endene av begge skinnene på hver side, og løft den opp på de svarte pinnene.",
      "Поверните модель малой шестернёй к себе. С каждой стороны наденьте серую раму на концы обеих балок и поднимите её на чёрные штифты.",
      "Drehe das Modell um, das kleine Zahnrad zu dir. Schiebe auf jeder Seite einen grauen Rahmen über die Enden beider Schienen und hebe ihn auf die schwarzen Stifte.")
for s in sides:
    put(64178, grey, 0, 0, 140*s, 'yzx')
    park(0, 25, 90*s)
    arrow((80, 65, 215*s), (80, 72, 170*s), (80, 72, 146*s), (80, 52, 140*s))
stage(9, 9,
      "Push the two 36-tooth gears onto the roller axles, up to the red blocks. Their teeth sit in the small gear. Turn it: both rollers go the same way.",
      "Skyv de to tannhjulene med 36 tenner inn på rulleakslene, helt inntil de røde klossene. Tennene griper i det lille tannhjulet. Drei på det: Begge rullene går samme vei.",
      "Наденьте две шестерни на 36 зубьев на оси валиков вплотную к красным блокам. Их зубья входят в малую шестерню. Поверните её: оба валика крутятся в одну сторону.",
      "Schiebe die zwei Zahnräder mit 36 Zähnen auf die Walzenachsen bis an die roten Blöcke. Ihre Zähne greifen in das kleine Zahnrad. Drehe es: Beide Walzen laufen gleich herum.")
for s in sides:
    put(32498, black, 100, 0, 60*s, roller_phase('Zyx'))
pull(90, 0, 0)

LOCK_UP, LOCK_SIDE = 90, 92  # The steps that push the red pins home, pp. 42 and 44.
MOTOR_ON = 53  # The step whose motor holds the 13-hole beam on its axles.
stage(9, 9,
      f"Pin a 5-hole beam onto the end hole of the lower frame bar, so that it continues the bar outwards. Push a red pin into the second hole from its outer end, from below and only halfway. You push it home in step {LOCK_UP}.",
      f"Fest en bjelke med 5 hull på endehullet i den nederste rammebjelken, slik at den forlenger den utover. Skyv en rød pinne halvveis inn i det andre hullet fra den ytre enden, nedenfra. Du skyver den helt inn i trinn {LOCK_UP}.",
      f"Закрепите балку с 5 отверстиями на крайнем отверстии нижней стороны рамы, чтобы она продолжала её наружу. Во второе отверстие от её свободного конца вставьте снизу красный штифт только до половины. До конца он входит на шаге {LOCK_UP}.",
      f"Stecke einen Träger mit 5 Löchern auf das Endloch der unteren Rahmenseite, sodass er sie nach außen verlängert. Stecke von unten einen roten Stift nur halb in das zweite Loch vom freien Ende. Ganz hinein kommt er in Schritt {LOCK_UP}.")
bar(5, 140, 20, -140, 'zyX')
park(0, -40, 0)  # The frame's upper bar is in the way further up.
pin(100, 30, -140, 'yxZ')
park(0, -40, 0)
arrow((100, 11, -140), (100, 29, -140))
pull(0, 0, 0)
pin(160, 20, -140, 'Yxz', 32054)
park(0, 20, 0, LOCK_UP)
arrow((160, 48, -140), (160, -8, -140))
pull(0, 40, 0)
stage(10, 10,
      f"Push two red pins halfway into the first and third holes of a 13-hole beam, from the side that will face the wheels (small picture 1). Slide the beam onto the three axle ends. It stays loose until step {MOTOR_ON}, and the pins go home in step {LOCK_SIDE}.",
      f"Skyv to røde pinner halvveis inn i første og tredje hull i en bjelke med 13 hull, fra den siden som skal vende mot hjulene (lite bilde 1). Skyv bjelken inn på de tre akselendene. Den er løs fram til trinn {MOTOR_ON}, og pinnene skyves helt inn i trinn {LOCK_SIDE}.",
      f"Вставьте два красных штифта до половины в первое и третье отверстия балки с 13 отверстиями с той стороны, которая будет обращена к колёсам (малый рисунок 1). Наденьте балку на три конца осей. До шага {MOTOR_ON} она держится свободно, а до конца штифты входят на шаге {LOCK_SIDE}.",
      f"Stecke zwei rote Stifte halb in das erste und dritte Loch eines Trägers mit 13 Löchern, von der Seite, die zu den Rädern zeigen wird (kleines Bild 1). Schiebe den Träger auf die drei Achsenden. Er bleibt bis Schritt {MOTOR_ON} lose, und ganz hinein kommen die Stifte in Schritt {LOCK_SIDE}.")
bar(13, 120, 0, -60)
pull(100, 0, 0)
for z in (-140, -180):
    pin(120, 0, z, 'xyz', 32054)
    park(-20, 0, 0, LOCK_SIDE)
pull(100, 0, 0)
DETAILS[len(STEPS)] = [([.74, -.39, -.53], range(count()-3, count()-3), count()-3, count())]
PULL[f"{len(STEPS)}a"] = [([count()-1, count()], (75, 0, 0))]  # From the side of the wheels, x is turned round here.
stage(11, 11,
      f"Join a 5-hole and a 9-hole beam with two long blue pins, short ends up. Press them into the frame from below. Push the red pin only halfway into the third hole from the free end, until step {LOCK_UP}.",
      f"Sett sammen en bjelke med 5 hull og en med 9 hull med to lange blå pinner, de korte endene opp. Trykk dem inn i rammen nedenfra. Skyv den røde pinnen bare halvveis inn i det tredje hullet fra den frie enden, fram til trinn {LOCK_UP}.",
      f"Соедините балки с 5 и 9 отверстиями двумя длинными синими штифтами, короткие концы вверх. Вставьте их снизу в раму. Красный штифт вставьте в третье отверстие от свободного конца только до половины, до шага {LOCK_UP}.",
      f"Verbinde einen Träger mit 5 Löchern und einen mit 9 Löchern durch zwei lange blaue Stifte, die kurzen Enden nach oben. Drücke sie von unten in den Rahmen. Stecke den roten Stift bis Schritt {LOCK_UP} nur halb in das dritte Loch vom freien Ende.")
bar(5, 60, 60, 140, 'zyX')
pull(0, 115, 0)
bar(9, 120, 80, 140, 'zyX')
pull(0, 115, 0)
for x in (40, 100):
    pin(x, 60, 140, 'yxZ', 6558)
pull(0, 55, 0)
pin(160, 80, 140, 'Yxz', 32054)
park(0, 20, 0, LOCK_UP)
pull(0, 160, 0)
stage(12, 12,
      "Push four black pins into the four holes at the front of the upper part of the frame.",
      "Skyv fire svarte pinner inn i de fire hullene foran på den øvre delen av rammen.",
      "Вставьте четыре чёрных штифта в четыре передних отверстия верхней части рамы.",
      "Stecke vier schwarze Stifte in die vier vorderen Löcher im oberen Teil des Rahmens.")
for s in sides:
    for x in (20, 60):
        pin(x*s, -40, 150, 'zyX')
pull(0, 0, 60)
stage(13, 13,
      "Press a 5-hole beam onto each pair of pins. The outer ends are level with the frame.",
      "Trykk en bjelke med 5 hull på hvert par pinner. De ytre endene er jevne med rammen.",
      "Наденьте на каждую пару штифтов балку с 5 отверстиями. Наружные концы вровень с рамой.",
      "Drücke auf jedes Stiftpaar einen Träger mit 5 Löchern. Die äußeren Enden schließen mit dem Rahmen ab.")
for s in sides:
    bar(5, 60*s, -40, 160, 'yzx')
pull(0, 0, 80)


def feet(page, s):
    for x in (20, 60):
        for side in sides:
            pin(side*x, 40, 150*s, 'zyX' if s > 0 else 'Zyx', 43093 if x == 20 else 2780)
    pull(0, 0, 60*s)


def legs(s):
    for side in sides:
        put(32271, black, side*132, 136, 160*s, (-.8*side, 0, -.6*side, .6, 0, -.8, 0, -side, 0))
    pull(0, 0, 90*s)


stage(14, 14,
      "Push two blue axle pins into the two middle holes at the front of the lower part, round end first. Push a black pin into the next hole on each side.",
      "Skyv to blå akselpinner inn i de to midterste hullene foran på den nedre delen, den runde enden først. Skyv en svart pinne inn i det neste hullet på hver side.",
      "В два средних передних отверстия нижней части рамы вставьте круглым концом два синих осевых штифта. С каждой стороны вставьте в соседнее отверстие по чёрному штифту.",
      "Stecke zwei blaue Achsstifte in die zwei mittleren vorderen Löcher im unteren Teil, das runde Ende zuerst. Stecke auf jeder Seite einen schwarzen Stift in das nächste Loch.")
feet(14, 1)
stage(15, 15,
      "Press on two bent legs. The cross hole at the short end of the leg goes onto the blue pin.",
      "Trykk på to bøyde bein. Krysshullet i den korte enden av beinet går på den blå pinnen.",
      "Наденьте две изогнутые ноги. Крестовое отверстие на коротком конце ноги надевается на синий штифт.",
      "Drücke zwei gebogene Beine auf. Das Kreuzloch am kurzen Ende des Beins kommt auf den blauen Stift.")
legs(1)
stage(16, 16,
      "Turn the model around. Push two blue axle pins and two black pins into the other frame in the same way.",
      "Snu modellen. Skyv to blå akselpinner og to svarte pinner inn i den andre rammen på samme måte.",
      "Поверните модель. Так же вставьте два синих осевых и два чёрных штифта в другую раму.",
      "Drehe das Modell um. Stecke genauso zwei blaue Achsstifte und zwei schwarze Stifte in den anderen Rahmen.", SOCKETS)
feet(16, -1)
stage(17, 17,
      "Press on the other two legs. The model now stands on four feet.",
      "Trykk på de to andre beina. Nå står modellen på fire føtter.",
      "Наденьте две другие ноги. Теперь модель стоит на четырёх ногах.",
      "Drücke die beiden anderen Beine auf. Jetzt steht das Modell auf vier Füßen.", SOCKETS)
legs(-1)
stage(18, 18,
      "Turn the model around, gears towards you. Push a black pin into the end hole at every upper corner.",
      "Snu modellen så tannhjulene vender mot deg. Skyv en svart pinne inn i endehullet i hvert øvre hjørne.",
      "Поверните модель шестернями к себе. Вставьте сверху по чёрному штифту в крайнее отверстие каждого угла.",
      "Drehe das Modell um, die Zahnräder zu dir. Stecke oben an jeder Ecke einen schwarzen Stift in das Endloch.")
for x in (-100, 100):
    for s in sides:
        pin(x, -50, s*140, 'yxZ')
pull(0, -50, 0)
stage(19, 19,
      "Press a 15-hole beam onto the pins on each side.",
      "Trykk en bjelke med 15 hull på pinnene på hver side.",
      "Наденьте на штифты с каждой стороны балку с 15 отверстиями.",
      "Drücke auf jeder Seite einen Träger mit 15 Löchern auf die Stifte.")
for s in sides:
    bar(15, 100*s, -60, 0, 'xyz')
pull(0, -80, 0)
table()
stage(20, 20,
      "Build two links on the table. Snap a ball pin into each end of both 9L links.",
      "Bygg to stag på bordet. Klikk en kulepinne inn i hver ende av begge 9L-stagene.",
      "Соберите на столе две тяги. Вставьте со щелчком шаровые штифты в оба конца каждой тяги 9L.",
      "Baue zwei Stangen auf dem Tisch. Drücke in jedes Ende der beiden 9L-Stangen einen Kugelstift, bis er einrastet.",
      UNDER)
links = count()
for s in sides:
    for x in (-80, 80):
        put(6628, black, x, 30, s*100, 'Yxz')
        park(0, -50, 0)
        arrow((x, -8, s*100), (x, 28, s*100))
    # Pp. 20-21 roll each link 45 degrees, its flat side to the tyre.
    # Beyond 35 degrees the LDraw ball neck cuts into the socket rim.
    put(32293, black, -80, 40, s*100, tilt('zYx', 35*s))
pull(0, 0, 0)
mount(20, 20,
      "Turn the model upside down. Lay the links across the two roller rails. Press their pins into the third hole from each end of both rails.",
      "Snu modellen opp ned. Legg stagene på tvers over de to rulleskinnene. Trykk pinnene inn i tredje hull fra hver ende av begge skinnene.",
      "Переверните модель вверх дном. Положите тяги поперёк обеих балок валиков. Вставьте их штифты в третье отверстие от каждого конца обеих балок.",
      "Drehe das Modell auf den Kopf. Lege die Stangen quer über die beiden Walzenschienen. Drücke ihre Stifte in das dritte Loch von jedem Ende beider Schienen.",
      (0, 90, 0), STEEP)
stage(21, 21,
      "Roll the flat side of both links towards the tyres. Turn the rollers by hand. If a link brakes a roller, move both its pins to the empty holes beside the frame.",
      "Vri den flate siden av begge stagene mot dekkene. Drei rullene for hånd. Hvis et stag bremser en rulle, flytter du begge pinnene til de tomme hullene ved rammen.",
      "Поверните обе тяги плоской стороной к шинам. Покрутите валики рукой. Если тяга тормозит валик, переставьте оба её штифта в пустые отверстия у рамы.",
      "Drehe die flache Seite beider Stangen zu den Reifen. Drehe die Walzen von Hand. Bremst eine Stange eine Walze, setze ihre beiden Stifte in die leeren Löcher am Rahmen.",
      STEEP)
show(*range(links+1, count()+1))
for s in sides:
    arc(-45, 40, 100*s, 30, 190, 55-15*s, lambda a, s=s: (0, sin(a), s*cos(a)))
    arc(10, 0, 60*s, 64, 20, 100, lambda a: (0, sin(a), cos(a)))


def guide(page, z, lead):
    """The red beam with a grey block at each end, pp. 22 and 26. Two 3L stops stand opposite the gears."""
    d = 1 if z > 0 else -1

    def block(s):
        put(48989, grey, 100*s, -80, z+20*d, 'xZy')

    def pins():
        for offset in (0, 40*d):
            pin(-110, -80, z+offset)
        pull(-60, 0, 0)

    if z > 0:
        stage(page, page, *(a+b for a, b in zip(lead, (
              "Push a black pin into the middle hole of a grey block with four pins, from above.",
              "Skyv en svart pinne ned i midthullet i en grå kloss med fire pinner.",
              "Вставьте сверху чёрный штифт в среднее отверстие серого блока с четырьмя штифтами.",
              "Stecke von oben einen schwarzen Stift in das mittlere Loch eines grauen Blocks mit vier Stiften."))), SOCKETS)
        block(1)
        pull(0, 0, 0)
        pin(100, -90, 60, 'Yxz')
        pull(0, -50, 0)
    else:
        stage(page, page, *(a+b for a, b in zip(lead, (
              "Push two blue axle pins into the side of a grey block, round end first. Press the cross hole of a 2-hole beam onto each, so that the beams hang down.",
              "Skyv to blå akselpinner inn i siden av en grå kloss, den runde enden først. Trykk krysshullet i en bjelke med 2 hull på hver av dem, slik at bjelkene henger ned.",
              "Вставьте сбоку в серый блок два синих осевых штифта круглым концом. На каждый наденьте крестовым отверстием балку с 2 отверстиями, чтобы балки свисали вниз.",
              "Stecke zwei blaue Achsstifte seitlich in einen grauen Block, das runde Ende zuerst. Drücke auf jeden das Kreuzloch eines Trägers mit 2 Löchern, sodass die Träger nach unten hängen."))), SOCKETS)
        block(1)
        pull(0, 0, 0)
        for offset in (0, -40):
            pin(110, -80, z+offset, 'xyz', 43093)
        pull(50, 0, 0)
        for offset in (0, -40):
            bar(2, 120, -80, z+offset, 'zxy')
        pull(100, 0, 0)
    words = ("Press the end holes of a red 11-hole beam onto one pin of this block and one pin of a second block. Both blocks point the same way.",
             "Trykk endehullene i en rød bjelke med 11 hull på én pinne i denne klossen og én pinne i en ny kloss. Begge klossene peker samme vei.",
             "Наденьте красную балку с 11 отверстиями крайними отверстиями на один штифт этого блока и один штифт второго блока. Оба блока смотрят в одну сторону.",
             "Drücke die Endlöcher eines roten Trägers mit 11 Löchern auf einen Stift dieses Blocks und einen Stift eines zweiten Blocks. Beide Blöcke zeigen in dieselbe Richtung.")
    more = (" Push two black pins into the outer side of the second block.", " Skyv to svarte pinner inn i yttersiden av den andre klossen.",
            " Снаружи вставьте во второй блок два чёрных штифта.", " Stecke zwei schwarze Stifte außen in den zweiten Block.")
    stage(page, page, *(words if z > 0 else (a+b for a, b in zip(words, more))), SOCKETS)
    bar(11, 0, -100, z, 'zyX', red)
    pull(0, -70, 0)
    block(-1)
    pull(0, 0, 0)
    if z > 0:
        stage(page, page,
              "Push two black pins into the outer side of the second block.",
              "Skyv to svarte pinner inn i yttersiden av den andre klossen.",
              "Снаружи вставьте во второй блок два чёрных штифта.",
              "Stecke zwei schwarze Stifte außen in den zweiten Block.", SOCKETS)
    pins()
    stage(page, page,
          "Press the middle hole of a 3-hole beam onto each black pin. Both beams stand upright.",
          "Trykk midthullet i en bjelke med 3 hull på hver svarte pinne. Begge bjelkene står på høykant.",
          "На каждый чёрный штифт наденьте средним отверстием балку с 3 отверстиями. Обе балки стоят вертикально.",
          "Drücke das mittlere Loch eines Trägers mit 3 Löchern auf jeden schwarzen Stift. Beide Träger stehen aufrecht.", SOCKETS)
    for offset in (0, 40*d):
        bar(3, -120, -80, z+offset, 'zxy')
    pull(-100, 0, 0)


table()
guide(22, 40, ("Put the model aside. Build the first pen guide on the table. ", "Sett modellen til side. Bygg den første penneføringen på bordet. ",
               "Отложите модель. Соберите на столе первую направляющую фломастера. ", "Stelle das Modell beiseite. Baue die erste Stiftführung auf dem Tisch. "))
mount(23, 23,
      "Stand the model on its feet, side without gears towards you. Press the pen guide onto both upper beams. The red beam lies over the second hole from the middle, the upright beams on the side without gears.",
      "Sett modellen på føttene med siden uten tannhjul mot deg. Trykk penneføringen på begge de øvre bjelkene. Den røde bjelken ligger over andre hull fra midten, de stående bjelkene er på siden uten tannhjul.",
      "Поставьте модель на ноги стороной без шестерён к себе. Наденьте направляющую на обе верхние балки. Красная балка лежит над вторым отверстием от середины, вертикальные балки находятся на стороне без шестерён.",
      "Stelle das Modell auf die Füße, die Seite ohne Zahnräder zu dir. Drücke die Stiftführung auf beide oberen Träger. Der rote Träger liegt über dem zweiten Loch von der Mitte, die stehenden Träger auf der Seite ohne Zahnräder.",
      (0, -100, 0), SOCKETS)


def corner(x, s):
    put(42003, red, 80*x, -80, 20*s, 'Yxz' if x<0 else 'yXz')
    pull(0, 0, 70*s)
    pin(100*x, -70, 20*s, 'Yxz', 43093)
    pull(0, 0, 70*s, [count()])
    pull(0, 50, 0)
    arrow((100*x, 0, 90*s), (100*x, -44, 90*s))


table()
stage(24, 24,
      "Build the cross brace on the table. Push a blue axle pin into the cross hole of a red block, cross end first. It points down.",
      "Bygg tverrstaget på bordet. Skyv en blå akselpinne inn i krysshullet i en rød kloss, kryssenden først. Den peker ned.",
      "Соберите на столе поперечину. Вставьте синий осевой штифт крестовым концом в крестовое отверстие красного блока. Он смотрит вниз.",
      "Baue die Querstrebe auf dem Tisch. Stecke einen blauen Achsstift in das Kreuzloch eines roten Blocks, das Kreuzende zuerst. Er zeigt nach unten.", SOCKETS)
put(42003, red, 80, -80, 20, 'yXz')
pull(0, 0, 0)
pin(100, -70, 20, 'Yxz', 43093)
pull(0, 50, 0)
stage(24, 24,
      "Push two long blue pins through the last two holes at each end of a 9-hole beam, long end first. Press the red block onto one pair.",
      "Skyv to lange blå pinner gjennom de to siste hullene i hver ende av en bjelke med 9 hull, den lange enden først. Trykk den røde klossen på det ene paret.",
      "Проденьте по два длинных синих штифта через два последних отверстия с каждого края балки с 9 отверстиями, длинным концом вперёд. На одну пару наденьте красный блок.",
      "Stecke je zwei lange blaue Stifte durch die letzten zwei Löcher an jedem Ende eines Trägers mit 9 Löchern, das lange Ende zuerst. Drücke den roten Block auf ein Paar.", SOCKETS)
bar(9, 0, -80, 0, 'yzx')
pull(0, 0, -55)
for s in sides:
    for x in (60, 80):
        pin(x*s, -80, 0, 'zyX', 6558)
pull(0, 0, -120)
stage(24, 24,
      "Put a blue axle pin into another red block and press the block onto the other side of the same pair.",
      "Sett en blå akselpinne i en ny rød kloss og trykk klossen på den andre siden av det samme paret.",
      "Вставьте синий осевой штифт в другой красный блок и наденьте блок на ту же пару с другой стороны.",
      "Stecke einen blauen Achsstift in einen weiteren roten Block und drücke den Block von der anderen Seite auf dasselbe Paar.", SOCKETS)
corner(1, -1)
stage(24, 24,
      "Do the same at the other end. All four blue axle pins point down.",
      "Gjør det samme i den andre enden. Alle fire blå akselpinner peker ned.",
      "Сделайте то же самое на другом конце. Все четыре синих осевых штифта смотрят вниз.",
      "Mache dasselbe am anderen Ende. Alle vier blauen Achsstifte zeigen nach unten.", SOCKETS)
for s in sides:
    corner(-1, s)
mount(25, 25,
      "Press the cross brace onto the upper beams, right next to the red beam. The blue pins go into the holes on each side of the middle hole.",
      "Trykk tverrstaget på de øvre bjelkene, rett ved siden av den røde bjelken. De blå pinnene går i hullene på hver side av midthullet.",
      "Наденьте поперечину на верхние балки рядом с красной балкой. Синие штифты входят в отверстия по обе стороны от среднего.",
      "Drücke die Querstrebe auf die oberen Träger, direkt neben den roten Träger. Die blauen Stifte kommen in die Löcher links und rechts vom Mittelloch.",
      (0, -90, 0), SOCKETS)
table()
guide(26, -40, ("Build the second pen guide on the table. ", "Bygg den andre penneføringen på bordet. ",
                "Соберите на столе вторую направляющую. ", "Baue die zweite Stiftführung auf dem Tisch. "))
mount(27, 27,
      "Press the second pen guide onto the upper beams, its red beam over the second hole on the other side of the middle. The 2-hole beams hang on the gear side.",
      "Trykk den andre penneføringen på de øvre bjelkene, med den røde bjelken over det andre hullet på den andre siden av midten. Bjelkene med 2 hull henger på tannhjulssiden.",
      "Наденьте вторую направляющую на верхние балки так, чтобы её красная балка легла над вторым отверстием по другую сторону от середины. Балки с 2 отверстиями висят со стороны шестерён.",
      "Drücke die zweite Stiftführung auf die oberen Träger, ihren roten Träger über das zweite Loch auf der anderen Seite der Mitte. Die Träger mit 2 Löchern hängen auf der Zahnradseite.",
      (0, -100, 0), SOCKETS)

# The 48989 block at x=140 reaches both the x=120 guide and the
# x=160 motor lug. The rear bridge uses the motor's two outer holes.
table()
LYING = [-.39, .65, .65, -1, 0, 0]  # Page 28 lays the motor on its side.
stage(28, 28,
      "Build the paper motor. Hold a red block between the two ears of a large motor, its round hole on the side of the red hub. Push the 3L axle with stop through all three.",
      "Bygg papirmotoren. Hold en rød kloss mellom de to ørene på en stor motor med det runde hullet mot det røde navet. Skyv 3L-akselen med stopp gjennom alle tre.",
      "Соберите мотор подачи бумаги. Поместите красный блок между двумя проушинами большого мотора круглым отверстием в сторону красной ступицы. Проденьте через всё ось 3L с упором.",
      "Baue den Papiermotor. Halte einen roten Block zwischen die zwei Laschen eines großen Motors, das runde Loch zur roten Nabe hin. Schiebe die 3L-Achse mit Anschlag durch alle drei.", LYING)
put(95658, white, 160, 0, 0)
pull(0, 0, 0)
put(6536, red, 160, 0, -160, 'xzY')
park(0, 60, 0)
arrow((160, 48, -160), (160, 14, -160))
pull(0, 0, 0)
put(6587, 28, 160, 0, -160)
pull(90, 0, 0)
stage(28, 28,
      "Hold the 20-tooth gear against the motor hub. Push the 4L axle with stop through both, until its stop is one hole (8 mm) from the gear. The feed axle needs the rest of the hub.",
      "Hold tannhjulet med 20 tenner inntil motornavet. Skyv 4L-akselen med stopp gjennom begge til stoppen er ett hull (8 mm) fra tannhjulet. Resten av navet trengs til mateakselen.",
      "Приложите шестерню на 20 зубьев к ступице мотора. Проденьте через них ось 4L с упором, пока упор не окажется на расстоянии одного отверстия (8 мм) от шестерни. Остальное место в ступице нужно для оси подачи.",
      "Halte das Zahnrad mit 20 Zähnen an die Motornabe. Schiebe die 4L-Achse mit Anschlag durch beide, bis der Anschlag noch ein Loch (8 mm) vom Zahnrad entfernt ist. Den Rest der Nabe braucht die Einzugsachse.", LYING)
put(32269, black, 200, 0, 0, hub(1))
pull(60, 0, 0)
arrow((248, 0, 0), (200, 0, 0))
put(87083, dark, 190, 0, 0)
pull(140, 0, 0)
stage(28, 28,
      "Turn the motor over. Press a grey block with four pins into the two outer holes on top of the motor, on the side without the gear.",
      "Snu motoren. Trykk en grå kloss med fire pinner inn i de to ytre hullene øverst på motoren, på siden uten tannhjul.",
      "Переверните мотор. Вставьте серый блок с четырьмя штифтами в два крайних отверстия сверху мотора, со стороны без шестерни.",
      "Drehe den Motor um. Drücke einen grauen Block mit vier Stiften in die zwei äußeren Löcher oben am Motor, auf der Seite ohne Zahnrad.")
put(48989, grey, 140, -60, -60, 'yzx')
pull(-80, 0, 0)
mount(29, 30,
      "Turn the model around, gears towards you. Slide the motor onto the axle of the small gear and the grey block into the 2-hole beams. The motor hangs on its pins. Put the model down gently; step 57 gives it a stand.",
      "Snu modellen så tannhjulene vender mot deg. Skyv motoren inn på akselen til det lille tannhjulet og den grå klossen inn i bjelkene med 2 hull. Motoren henger på pinnene. Sett modellen forsiktig ned, trinn 57 gir den et stativ.",
      "Поверните модель шестернями к себе. Наденьте мотор на ось малой шестерни, а серый блок вставьте в балки с 2 отверстиями. Мотор висит на штифтах. Осторожно поставьте модель: на шаге 57 у мотора появится стойка.",
      "Drehe das Modell um, die Zahnräder zu dir. Schiebe den Motor auf die Achse des kleinen Zahnrads und den grauen Block in die Träger mit 2 Löchern. Der Motor hängt an seinen Stiften. Stelle das Modell vorsichtig ab, in Schritt 57 bekommt er einen Ständer.",
      (140, 0, 0))


def stand(page, s, eye, lead, last):
    table()
    stage(page, page, *(a+b for a, b in zip(lead, (
          "Push black pins into a 5-hole beam: second and fourth holes on one side, both end holes on the other.",
          "Skyv svarte pinner inn i en bjelke med 5 hull: andre og fjerde hull på den ene siden, begge endehullene på den andre.",
          "Вставьте чёрные штифты в балку с 5 отверстиями: во второе и четвёртое с одной стороны, в оба крайних с другой.",
          "Stecke schwarze Stifte in einen Träger mit 5 Löchern: zweites und viertes Loch auf einer Seite, beide Endlöcher auf der anderen."))), eye)
    bar(5, s*200, 0, -160)
    pull(0, 0, 0)
    for d in sides:
        pin(190*s, 0, -160+d*20)
    pull(-60*s, 0, 0)
    for d in sides:
        pin(210*s, 0, -160+d*40)
    pull(60*s, 0, 0)
    stage(page, page,
          "Push four black pins into a red 11-hole beam, into the last two holes at each end.",
          "Skyv fire svarte pinner inn i en rød bjelke med 11 hull, i de to siste hullene i hver ende.",
          "Вставьте четыре чёрных штифта в красную балку с 11 отверстиями, в два последних отверстия с каждого края.",
          "Stecke vier schwarze Stifte in einen roten Träger mit 11 Löchern, in die letzten zwei Löcher an jedem Ende.", eye)
    bar(11, s*200, 140, -160, 'Yxz', red)
    pull(0, 0, 0)
    for d in sides:
        for dz in (80, 100):
            pin(210*s, 140, -160+d*dz)
    pull(60*s, 0, 0)
    stage(page, page,
          "Press two double-bent legs onto the pins. The 5-hole beam goes to the second hole from the top, the round one. The cross hole above stays empty and the feet point outwards.",
          "Trykk to dobbeltbøyde bein på pinnene. Bjelken med 5 hull sitter i andre hull ovenfra, det runde. Krysshullet over står tomt, og føttene peker utover.",
          "Наденьте на штифты две ноги с двойным изгибом. Балка с 5 отверстиями крепится ко второму сверху, круглому отверстию. Крестовое отверстие над ним остаётся пустым, ступни смотрят наружу.",
          "Drücke zwei doppelt gebogene Beine auf die Stifte. Der Träger mit 5 Löchern sitzt im zweiten, runden Loch von oben. Das Kreuzloch darüber bleibt leer, die Füße zeigen nach außen.", eye)
    for d in sides:
        put(32009, black, s*220, 140, -160+d*40, 'zxy' if d>0 else 'ZXy')
    pull(110*s, 0, 0)
    mount(page, page, *last, (110*s, 0, 0), eye)


stand(31, 1, GEARS, ("Build a stand for the motor on the table. ", "Bygg et stativ til motoren på bordet. ",
                     "Соберите на столе стойку для мотора. ", "Baue auf dem Tisch einen Ständer für den Motor. "),
      ("Press the stand into the two holes of the outer ear at the back of the motor. The motor now stands on it.",
       "Trykk stativet inn i de to hullene i det ytre øret bak på motoren. Nå står motoren på det.",
       "Вставьте стойку в два отверстия наружной проушины сзади на моторе. Теперь мотор стоит на ней.",
       "Drücke den Ständer in die zwei Löcher der äußeren Lasche hinten am Motor. Jetzt steht der Motor darauf."))

table()
stage(32, 32,
      "Build the pen lift motor on the table. Turn the red hub of the second large motor until one of its holes is straight below the middle. Push a light grey pin into this hole.",
      "Bygg motoren som løfter pennen, på bordet. Drei det røde navet på den andre store motoren til ett av hullene er rett under midten. Skyv en lysegrå pinne inn i dette hullet.",
      "Соберите на столе мотор, поднимающий фломастер. Поверните красную ступицу второго большого мотора, чтобы одно отверстие оказалось точно под центром. Вставьте в него светло-серый штифт.",
      "Baue den Motor für den Stifthub auf dem Tisch. Drehe die rote Nabe des zweiten großen Motors, bis ein Loch genau unter der Mitte liegt. Stecke einen hellgrauen Stift in dieses Loch.")
put(95658, white, -160, 0, 0)
pull(0, 0, 0)
rod = count()+1
pin(-130, 20, 0, 'xyz', 3673)
pull(60, 0, 0)
stage(32, 32,
      "Hang a grey double pin on it by its middle hole, one end up and one down. Push the grey tube onto the upper end.",
      "Heng en grå dobbeltpinne på den etter midthullet, med én ende opp og én ned. Skyv det grå røret på den øvre enden.",
      "Наденьте на него средним отверстием серый двойной штифт, один конец вверх, другой вниз. На верхний конец наденьте серую трубку.",
      "Hänge einen grauen Doppelstift mit seinem Mittelloch daran, ein Ende nach oben, eines nach unten. Stecke das graue Rohr auf das obere Ende.")
put(87082, grey, -120, 20, 0, 'yxZ')
pull(70, 0, 0)
put(62462, grey, -120, -10, 0, 'yxZ')
pull(70, -60, 0)
arrow((-50, -46, 0), (-50, -12, 0))
stage(32, 32,
      "Push a second grey double pin into the top of the tube. Press a red joiner with a round middle hole onto it, lying along the motor.",
      "Skyv en grå dobbeltpinne til ned i toppen av røret. Trykk et rødt koblingsstykke med rundt midthull på den, slik at det ligger langs motoren.",
      "Вставьте сверху в трубку второй серый двойной штифт. Наденьте на него вдоль мотора красный соединитель с круглым отверстием посередине.",
      "Stecke einen zweiten grauen Doppelstift oben in das Rohr. Drücke einen roten Verbinder mit rundem Mittelloch darauf, er liegt längs zum Motor.")
put(87082, grey, -120, -40, 0, 'yxZ')
pull(0, -50, 0)
put(32034, red, -120, -60, 0, 'yxZ')
pull(0, -105, 0)
stage(32, 32,
      "Push two black pins into the upper holes of a grey block. Press the block into the two outer holes on top of the motor.",
      "Skyv to svarte pinner inn i de øvre hullene i en grå kloss. Trykk klossen inn i de to ytre hullene øverst på motoren.",
      "Вставьте два чёрных штифта в верхние отверстия серого блока. Вставьте блок в два крайних отверстия сверху мотора.",
      "Stecke zwei schwarze Stifte in die oberen Löcher eines grauen Blocks. Drücke den Block in die zwei äußeren Löcher oben am Motor.")
put(48989, grey, -140, -60, -60, 'yzx')
pull(70, 0, 0)
for z in (-80, -40):
    pin(-140, -70, z, 'yxZ')
pull(70, -45, 0)
for z in (-80, -40):
    arrow((-70, -94, z), (-70, -72, z))
stage(33, 33,
      "Press a 9-hole beam onto the two black pins, first and third holes. It reaches out over the red hub.",
      "Trykk en bjelke med 9 hull på de to svarte pinnene, første og tredje hull. Den stikker ut over det røde navet.",
      "Наденьте балку с 9 отверстиями первым и третьим отверстиями на два чёрных штифта. Она выступает над красной ступицей.",
      "Drücke einen Träger mit 9 Löchern mit dem ersten und dritten Loch auf die zwei schwarzen Stifte. Er ragt über die rote Nabe hinaus.")
bar(9, -140, -80, 0, 'xyz')
pull(0, -70, 0)
stage(33, 33,
      "Turn the motor around. Push two black pins up into the free end of the beam, first and third holes.",
      "Snu motoren. Skyv to svarte pinner opp i den frie enden av bjelken, første og tredje hull.",
      "Поверните мотор. Вставьте снизу два чёрных штифта в свободный конец балки, в первое и третье отверстия.",
      "Drehe den Motor um. Stecke zwei schwarze Stifte von unten in das freie Ende des Trägers, erstes und drittes Loch.", SOCKETS)
for z in (40, 80):
    pin(-140, -70, z, 'yxZ')
pull(0, 50, 0)
stage(33, 33,
      "Press a second grey block onto these pins from below.",
      "Trykk en grå kloss til på disse pinnene nedenfra.",
      "Снизу наденьте на эти штифты второй серый блок.",
      "Drücke von unten einen zweiten grauen Block auf diese Stifte.", SOCKETS)
put(48989, grey, -140, -60, 60, 'yzx')
pull(0, 60, 0)
stage(33, 33,
      "Push a 3L axle into the red hub. One hole of its length sticks out.",
      "Skyv en 3L-aksel inn i det røde navet. Ett hull av lengden stikker ut.",
      "Вставьте ось 3L в красную ступицу. Ось выступает наружу на длину одного отверстия.",
      "Schiebe eine 3L-Achse in die rote Nabe. Sie ragt ein Loch weit heraus.", SOCKETS)
put(4519, grey, -180, 0, 0)
pull(-80, 0, 0)
stage(33, 33,
      "Slide a 20-tooth gear onto the axle. It is a handle for turning the motor.",
      "Skyv et tannhjul med 20 tenner inn på akselen. Det er et håndtak for å dreie motoren.",
      "Наденьте на ось шестерню на 20 зубьев. Это ручка, чтобы поворачивать мотор.",
      "Schiebe ein Zahnrad mit 20 Zähnen auf die Achse. Es ist ein Griff zum Drehen des Motors.", SOCKETS)
put(32269, black, -200, 0, 0, hub(-1))
pull(-60, 0, 0)
HANDLE, handle = len(STEPS), count()
mount(34, 35,
      "Turn the model around, side without gears towards you. Push both grey blocks into the lower holes of the four upright beams. The motor hangs on its pins. Put the model down gently; step 71 gives it a stand.",
      "Snu modellen med siden uten tannhjul mot deg. Skyv begge de grå klossene inn i de nederste hullene i de fire stående bjelkene. Motoren henger på pinnene. Sett modellen forsiktig ned, trinn 71 gir den et stativ.",
      "Поверните модель стороной без шестерён к себе. Вставьте оба серых блока в нижние отверстия четырёх вертикальных балок. Мотор висит на штифтах. Осторожно поставьте модель: на шаге 71 у мотора появится стойка.",
      "Drehe das Modell um, die Seite ohne Zahnräder zu dir. Drücke beide grauen Blöcke in die unteren Löcher der vier stehenden Träger. Der Motor hängt an seinen Stiften. Stelle das Modell vorsichtig ab, in Schritt 71 bekommt er einen Ständer.",
      (-140, 0, 0), SOCKETS)
stand(36, -1, SOCKETS, ("Build a second stand on the table. ", "Bygg et stativ til på bordet. ",
                        "Соберите на столе вторую стойку. ", "Baue auf dem Tisch einen zweiten Ständer. "),
      ("Press the stand onto the back of the second motor.",
       "Trykk stativet på baksiden av den andre motoren.",
       "Наденьте стойку сзади на второй мотор.",
       "Drücke den Ständer hinten an den zweiten Motor."))

table()
stage(37, 37,
      "Build a bridge on the table. Push two black pins into two 9-hole beams each: first and third holes from the outer end.",
      "Bygg en bro på bordet. Skyv to svarte pinner inn i hver av to bjelker med 9 hull: første og tredje hull fra den ytre enden.",
      "Соберите на столе перемычку. В каждую из двух балок с 9 отверстиями вставьте по два чёрных штифта: в первое и третье отверстия от наружного конца.",
      "Baue auf dem Tisch eine Brücke. Stecke in zwei Träger mit 9 Löchern je zwei schwarze Stifte: erstes und drittes Loch vom äußeren Ende.", SOCKETS)
for s in sides:
    bar(9, 100*s, -100, -220, 'yzx')
pull(0, 0, 0)
for s in sides:
    for x in (140, 180):
        pin(s*x, -100, -210, 'zyX')
pull(0, 0, 60)
stage(37, 37,
      "Push two more pins into the inner end of each beam, first and third holes.",
      "Skyv to pinner til inn i den indre enden av hver bjelke, første og tredje hull.",
      "Вставьте ещё по два штифта во внутренний конец каждой балки, в первое и третье отверстия.",
      "Stecke zwei weitere Stifte in das innere Ende jedes Trägers, erstes und drittes Loch.", SOCKETS)
for s in sides:
    for x in (20, 60):
        pin(s*x, -100, -210, 'zyX')
pull(0, 0, 60)
stage(37, 37,
      "Join both beams with a 7-hole beam. Its middle hole stays empty.",
      "Skjøt bjelkene med en bjelke med 7 hull. Midthullet står tomt.",
      "Соедините обе балки балкой с 7 отверстиями. Её среднее отверстие остаётся пустым.",
      "Verbinde beide Träger mit einem Träger mit 7 Löchern. Sein Mittelloch bleibt leer.", SOCKETS)
bar(7, 0, -100, -200, 'yzx')
pull(0, 0, 80)
mount(37, 37,
      "Press the bridge into both large motors, just above their sockets.",
      "Trykk broen inn i begge de store motorene, rett over kontaktene.",
      "Вставьте перемычку в оба больших мотора, прямо над разъёмами.",
      "Drücke die Brücke in beide großen Motoren, direkt über ihren Buchsen.", (0, 0, -90), SOCKETS)


# pp. 38-40. The 9L rails flank the motor and the 5L rails flank the grey block.
def bevel_phase(code):
    # Half a 12-tooth pitch about world Z, plus three times the turn of the
    # 36-tooth gear below, up to a whole tooth. put() reflects the X axis.
    angle = -radians((180/12 + 3*crank_deg) % (360/12))
    c, s = cos(angle), sin(angle)
    m = basis(code)
    return (*(c*x - s*y for x, y in zip(m[:3], m[3:6])),
            *(s*x + c*y for x, y in zip(m[:3], m[3:6])), *m[6:])


# Page 40 draws the long crank arm 36.87 degrees (3-4-5) off the motor's axis.
# The upright axle and both gears turn with it.
crank_deg = 36.8699


def crank_phase(code):
    m = basis(code)
    return (*(.8*x - .6*z for x, z in zip(m[:3], m[6:])), *m[3:6],
            *(.6*x + .8*z for x, z in zip(m[:3], m[6:])))


# The bevel's back is 3 LDU behind its origin. Seat it against the
# motor face at Z=70 with the teeth towards the vertical drive.
table()
stage(38, 38,
      "Build the carriage motor on the table. Push the red 2L axle halfway into the medium motor. Slide on the tan gear up to the motor, teeth outwards.",
      "Bygg vognmotoren på bordet. Skyv den røde 2L-akselen halvveis inn i den mellomstore motoren. Skyv på det lysebrune tannhjulet helt inntil motoren, med tennene utover.",
      "Соберите на столе мотор каретки. Вставьте красную ось 2L до половины в средний мотор. Наденьте бежевую шестерню вплотную к мотору, зубьями наружу.",
      "Baue den Schlittenmotor auf dem Tisch. Schiebe die rote 2L-Achse zur Hälfte in den mittleren Motor. Schiebe das beige Zahnrad bis an den Motor auf, Zähne nach außen.", SOCKETS)
put(99455, white, 200, -40, 70, 'XYz')
pull(0, 0, 0)
put(32062, red, 200, -40, 70, bevel_phase('zyX'))
pull(0, 0, -50)
put(6589, tan, 200, -40, 67, bevel_phase('XyZ'))
pull(0, 0, -100)
stage(38, 38,
      "Push three black pins into the round holes of the two ears, and two into the side of the motor. In the near ear, the round hole next to the tan gear stays empty.",
      "Skyv tre svarte pinner inn i de runde hullene i de to ørene, og to inn i siden av motoren. I det nærmeste øret står det runde hullet ved det lysebrune tannhjulet tomt.",
      "Вставьте три чёрных штифта в круглые отверстия двух проушин и ещё два сбоку в мотор. В ближней проушине круглое отверстие рядом с бежевой шестернёй остаётся пустым.",
      "Stecke drei schwarze Stifte in die runden Löcher der zwei Laschen und zwei seitlich in den Motor. In der vorderen Lasche bleibt das runde Loch neben dem beigen Zahnrad leer.", SOCKETS)
motor = count()-2
for y in (-60, -20):
    pin(170, y, 80)
pin(170, -80, 140)
pull(-60, 0, 0)
for z in (100, 140):
    pin(230, -80, z)
pull(60, 0, 0)
label = f"{len(STEPS)}a"  # The holes of the far ear.
DETAILS[len(STEPS)] = [([-.65, -.39, -.65], range(motor-1, motor+2), motor+2, count())]
PULL[label] = PULL[str(len(STEPS))]
stage(38, 38,
      "Press a 9-hole beam onto the two pins of the far ear, with its second and fourth holes from the socket end. Push black pins into its first and fifth holes from the other end.",
      "Trykk en bjelke med 9 hull på de to pinnene i det bakre øret, med andre og fjerde hull fra kontaktenden. Skyv svarte pinner inn i første og femte hull fra den andre enden.",
      "Наденьте балку с 9 отверстиями на два штифта дальней проушины вторым и четвёртым отверстиями со стороны разъёма. С другого конца вставьте чёрные штифты в первое и пятое отверстия.",
      "Drücke einen Träger mit 9 Löchern mit dem zweiten und vierten Loch von der Buchse her auf die zwei Stifte der hinteren Lasche. Stecke vom anderen Ende her schwarze Stifte in das erste und fünfte Loch.", SOCKETS)
bar(9, 240, -80, 80)
pull(80, 0, 0)
for z in (0, 80):
    pin(230, -80, z)
pull(20, 0, 0)
stage(38, 38,
      "Press a 5-hole beam onto these two pins.",
      "Trykk en bjelke med 5 hull på disse to pinnene.",
      "Наденьте на эти два штифта балку с 5 отверстиями.",
      "Drücke einen Träger mit 5 Löchern auf diese zwei Stifte.", SOCKETS)
bar(5, 220, -80, 40)
pull(-60, 0, 0)
stage(38, 38,
      "Push a black pin into the upper hole of a grey block that is nearer the motor. Press the block into the second and fourth holes of the 5-hole beam.",
      "Skyv en svart pinne inn i det øvre hullet i en grå kloss som er nærmest motoren. Trykk klossen inn i andre og fjerde hull i bjelken med 5 hull.",
      "Вставьте чёрный штифт в верхнее отверстие серого блока, ближнее к мотору. Вставьте блок во второе и четвёртое отверстия балки с 5 отверстиями.",
      "Stecke einen schwarzen Stift in das obere Loch eines grauen Blocks, das näher am Motor liegt. Drücke den Block in das zweite und vierte Loch des Trägers mit 5 Löchern.", SOCKETS)
put(48989, grey, 200, -80, 40, 'yzx')
pull(-70, 0, 0)
pin(200, -90, 60, 'yxZ')
pull(-70, -50, 0)
arrow((130, -119, 60), (130, -92, 60))
stage(38, 38,
      "Press a second 5-hole beam onto the grey block, level with the first. Push black pins into its two end holes.",
      "Trykk en bjelke med 5 hull til på den grå klossen, jevnt med den første. Skyv svarte pinner inn i de to endehullene.",
      "Наденьте на серый блок вторую балку с 5 отверстиями вровень с первой. Вставьте чёрные штифты в её крайние отверстия.",
      "Drücke einen zweiten Träger mit 5 Löchern auf den grauen Block, bündig mit dem ersten. Stecke schwarze Stifte in seine zwei Endlöcher.", SOCKETS)
bar(5, 180, -80, 40)
pull(-60, 0, 0)
for z in (0, 80):
    pin(170, -80, z)
pull(-120, 0, 0)
stage(38, 38,
      "Press the second 9-hole beam onto the three pins, level with the first.",
      "Trykk den andre bjelken med 9 hull på de tre pinnene, jevnt med den første.",
      "Наденьте на три штифта вторую балку с 9 отверстиями вровень с первой.",
      "Drücke den zweiten Träger mit 9 Löchern auf die drei Stifte, bündig mit dem ersten.", SOCKETS)
bar(9, 160, -80, 80)
pull(-70, 0, 0)
stage(39, 39,
      "Push a 4L axle with stop through the third hole from the socket end of the beam and the cross holes of both ears, up to its stop.",
      "Skyv en 4L-aksel med stopp gjennom tredje hull fra kontaktenden av bjelken og krysshullene i begge ørene, helt inn til stoppen.",
      "Проденьте ось 4L с упором через третье отверстие балки со стороны разъёма и крестовые отверстия обеих проушин до упора.",
      "Schiebe eine 4L-Achse mit Anschlag durch das dritte Loch des Trägers von der Buchse her und die Kreuzlöcher beider Laschen bis zum Anschlag.", SOCKETS)
put(87083, dark, 188, -80, 120, 'XyZ')
pull(-110, 0, 0)
stage(39, 39,
      "Push a black pin into the upper hole of a grey block that is further from the socket. Press the block into the fourth and sixth holes of the beam, counted from the gears.",
      "Skyv en svart pinne inn i det øvre hullet i en grå kloss som er lengst fra kontakten. Trykk klossen inn i fjerde og sjette hull i bjelken, talt fra tannhjulsenden.",
      "Вставьте чёрный штифт в верхнее отверстие серого блока, дальнее от разъёма. Вставьте блок в четвёртое и шестое отверстия балки, считая от конца с шестернёй.",
      "Stecke einen schwarzen Stift in das obere Loch eines grauen Blocks, das weiter von der Buchse weg ist. Drücke den Block in das vierte und sechste Loch des Trägers, vom Zahnradende gezählt.", SOCKETS)
put(48989, grey, 140, -80, 80, 'yzx')
pull(-70, 0, 0)
pin(140, -90, 60, 'yxZ')
pull(-70, -50, 0)
arrow((70, -119, 60), (70, -92, 60))
stage(39, 39,
      "Press the third and fifth holes of a 5-hole beam onto the grey block. Push black pins into its second and fourth holes.",
      "Trykk tredje og femte hull i en bjelke med 5 hull på den grå klossen. Skyv svarte pinner inn i andre og fjerde hull.",
      "Наденьте балку с 5 отверстиями третьим и пятым отверстиями на серый блок. Вставьте чёрные штифты во второе и четвёртое отверстия.",
      "Drücke das dritte und fünfte Loch eines Trägers mit 5 Löchern auf den grauen Block. Stecke schwarze Stifte in das zweite und vierte Loch.", SOCKETS)
bar(5, 120, -80, 60)
pull(-60, 0, 0)
for z in (40, 80):
    pin(110, -80, z)
pull(-120, 0, 0)
stage(39, 39,
      "Build the crank on the table. Push the ball pin into the short end of the elbow, ball up.",
      "Bygg sveiven på bordet. Skyv kulepinnen inn i den korte enden av vinkelen, med kulen opp.",
      "Соберите на столе кривошип. Вставьте шаровой штифт в короткий конец уголка, шариком вверх.",
      "Baue die Kurbel auf dem Tisch. Stecke den Kugelstift in das kurze Ende des Winkels, die Kugel nach oben.", SOCKETS)
FOCUS[len(STEPS)] = len(STEPS)
crank = count()+1, count()+2
put(32140, black, 200, -120, 20, crank_phase('zyX'))
pull(0, 0, 0)
put(6628, black, 140, -130, 0, 'yxZ')
pull(0, -50, 0)
stage(39, 39,
      "Slide the 36-tooth gear in under the grey block until it meshes with the tan gear. Push the 4L axle with stop down through crank, 20-tooth gear, grey block and large gear. The crank turns freely above the beams.",
      "Skyv tannhjulet med 36 tenner inn under den grå klossen til det griper i det lysebrune. Skyv 4L-akselen med stopp ned gjennom sveiven, tannhjulet med 20 tenner, den grå klossen og det store tannhjulet. Sveiven går fritt over bjelkene.",
      "Задвиньте шестерню на 36 зубьев под серый блок до зацепления с бежевой. Проденьте сверху ось 4L с упором через кривошип, шестерню на 20 зубьев, серый блок и большую шестерню. Кривошип свободно вращается над балками.",
      "Schiebe das Zahnrad mit 36 Zähnen unter den grauen Block, bis es in das beige greift. Schiebe die 4L-Achse mit Anschlag von oben durch Kurbel, Zahnrad mit 20 Zähnen, grauen Block und großes Zahnrad. Die Kurbel dreht frei über den Trägern.", SOCKETS)
pull(0, -130, 0, crank)
put(32498, black, 200, -60, 20, crank_phase('xZy'))
park(0, 0, -140)  # From below the tan gear is in the way.
arrow((200, -60, -72), (200, -60, -12))
pull(0, 0, 0)
put(32269, black, 200, -100, 20, crank_phase('xZy'))
pull(0, -70, 0)
arrow((200, -158, 20), (200, -94, 20))
arrow((200, -238, 20), (200, -184, 20))
put(87083, dark, 200, -92, 20, crank_phase('Yxz'))
pull(0, -235, 0)
stage(40, 40,
      "Hold the small grey frame upright and press it onto the two pins in the side of the motor: its corner hole goes on the upper pin. The frame reaches down below the motor.",
      "Hold den lille grå rammen på høykant og trykk den på de to pinnene i siden av motoren: Hjørnehullet skal på den øvre pinnen. Rammen stikker ned under motoren.",
      "Держите малую серую раму вертикально и наденьте её на два штифта сбоку в моторе: угловое отверстие на верхний штифт. Рама выступает вниз под мотором.",
      "Halte den kleinen grauen Rahmen hochkant und drücke ihn auf die zwei Stifte seitlich im Motor: Das Eckloch kommt auf den oberen Stift. Der Rahmen reicht unter den Motor.", SOCKETS)
put(64179, grey, 160, 0, 120, 'zxy')
pull(-80, 0, 0)
label = f"{len(STEPS)}a"  # From below, where the short beam does not hide the upper pin.
DETAILS[len(STEPS)] = [([.65, .3, -.65], range(motor-1, count()-1), count()-1, count())]
PULL[label] = PULL[str(len(STEPS))]
mount(41, 41,
      "Turn the model around, gears towards you. Push the two black pins into the grey block below the red beam. The small frame stands on the lower 9-hole beam.",
      "Snu modellen så tannhjulene vender mot deg. Skyv de to svarte pinnene inn i den grå klossen under den røde bjelken. Den lille rammen står på den nederste bjelken med 9 hull.",
      "Поверните модель шестернями к себе. Вставьте два чёрных штифта в серый блок под красной балкой. Малая рама стоит на нижней балке с 9 отверстиями.",
      "Drehe das Modell um, die Zahnräder zu dir. Drücke die zwei schwarzen Stifte in den grauen Block unter dem roten Träger. Der kleine Rahmen steht auf dem unteren Träger mit 9 Löchern.",
      (150, 0, 0))
stage(42, 42,
      "Push the two red pins at the bottom all the way up. One locks the small frame, the other the large motor.",
      "Skyv de to røde pinnene på undersiden helt opp. Den ene låser den lille rammen, den andre den store motoren.",
      "Вдвиньте два нижних красных штифта вверх до конца. Один фиксирует малую раму, другой большой мотор.",
      "Drücke die zwei roten Stifte unten ganz nach oben. Einer hält den kleinen Rahmen, der andere den großen Motor.")
for y, z in ((20, -140), (80, 140)):
    arrow((160, y+130, z), (160, y+56, z))
# The three upward pins are at x=100, 140 and 200. The opposite view adds no beam.
stage(43, 43,
      "Press a 9-hole beam onto the three upright black pins: first, fourth and sixth holes from the outer end.",
      "Trykk en bjelke med 9 hull på de tre stående svarte pinnene: første, fjerde og sjette hull fra den ytre enden.",
      "Наденьте балку с 9 отверстиями на три вертикальных чёрных штифта: первым, четвёртым и шестым отверстиями от наружного конца.",
      "Drücke einen Träger mit 9 Löchern auf die drei stehenden schwarzen Stifte: erstes, viertes und sechstes Loch vom äußeren Ende.")
bar(9, 120, -100, 60, 'zyX')
pull(0, -80, 0)
stage(44, 45,
      "Turn the model around. Push the two red pins sideways into the large motor on the gear side, until their collars touch the 13-hole beam.",
      "Snu modellen. Skyv de to røde pinnene sidelengs inn i den store motoren på tannhjulssiden, til kragene ligger mot bjelken med 13 hull.",
      "Поверните модель. Вдвиньте два красных штифта вбок в большой мотор со стороны шестерён, пока их буртики не коснутся балки с 13 отверстиями.",
      "Drehe das Modell um. Drücke die zwei roten Stifte seitlich in den großen Motor auf der Zahnradseite, bis ihre Kragen am Träger mit 13 Löchern anliegen.", SOCKETS)
for z in (-140, -180):
    arrow((-10, 0, z), (66, 0, z))
assert len(STEPS) == LOCK_SIDE

# The pin end of each 6536 seats on a 48989 peg at z=80.
# Its axle bore is one pitch farther forward (pp. 46-48).
# The arms turn on it in their second, round hole and hang 30 degrees (pp. 46, 48).
# 32009 has that hole at local Z -140 and the far cross hole at (-80, 0).
pivot = 100


def hang(y, z):
    c, s = cos(radians(30)), sin(radians(30))
    return -100 + c*y + s*z, pivot + c*z - s*y


def arm(s, way):
    put(32009, black, s*80, *hang(0, 140), tilt('Yxz', -30))
    pull(way, 0, 0)


def long_axle(y, z, tip, ways):
    for x, way in zip((-60, 0, 60), ways):
        if x:
            put(32073, grey, x, y, z, tilt('xyz', tip))
        else:
            put(32034, red, 0, y, z, tilt('zyX', tip))
        pull(way, 0, 0)


table()
stage(46, 46,
      "Build the paper guide on the table. Push two 5L axles into a red joiner with a round middle hole, as far as they go.",
      "Bygg papirføringen på bordet. Skyv to 5L-aksler inn i et rødt koblingsstykke med rundt midthull, så langt de går.",
      "Соберите на столе направляющую для бумаги. Вставьте до упора две оси 5L в красный соединитель с круглым отверстием посередине.",
      "Baue die Papierführung auf dem Tisch. Schiebe zwei 5L-Achsen bis zum Anschlag in einen roten Verbinder mit rundem Mittelloch.", SOCKETS)
long_axle(-100, pivot, 0, (-60, 0, 60))
stage(46, 46,
      "Slide a red bush onto each end, one hole (8 mm) away from the joiner. Slide a double-bent arm onto one end by its second hole, the round one, so that it swings freely.",
      "Skyv en rød bøssing inn på hver ende, ett hull (8 mm) fra koblingsstykket. Skyv en dobbeltbøyd arm inn på den ene enden gjennom det andre hullet, det runde, slik at den svinger fritt.",
      "Наденьте на каждый конец по красной втулке на расстоянии одного отверстия (8 мм) от соединителя. На один конец наденьте рычаг с двойным изгибом вторым, круглым отверстием, чтобы он свободно качался.",
      "Schiebe auf jedes Ende eine rote Buchse, ein Loch (8 mm) vom Verbinder entfernt. Schiebe einen doppelt gebogenen Arm mit seinem zweiten, runden Loch auf ein Ende, sodass er frei schwingt.", SOCKETS)
for s in sides:
    put(3713, red, 60*s, -100, pivot, hub(s))
    pull(80*s, 0, 0)
arm(-1, -115)
stage(46, 46,
      "Join two more 5L axles in the same way. Push them through the cross hole at the far end of the arm.",
      "Skjøt to 5L-aksler til på samme måte. Skyv dem gjennom krysshullet i den andre enden av armen.",
      "Так же соедините ещё две оси 5L. Проденьте их через крестовое отверстие на дальнем конце рычага.",
      "Verbinde zwei weitere 5L-Achsen genauso. Schiebe sie durch das Kreuzloch am anderen Ende des Arms.", SOCKETS)
long_axle(*hang(-80, 140), -30, (75, 125, 175))
stage(46, 46,
      "Slide the second arm onto both axles, parallel to the first. Push a red block onto each end of the lower axle, its round hole pointing up and down.",
      "Skyv den andre armen inn på begge akslene, parallelt med den første. Skyv en rød kloss inn på hver ende av den nedre akselen, med det runde hullet loddrett.",
      "Наденьте второй рычаг на обе оси параллельно первому. На концы нижней оси наденьте по красному блоку круглым отверстием вертикально.",
      "Schiebe den zweiten Arm auf beide Achsen, parallel zum ersten. Schiebe auf jedes Ende der unteren Achse einen roten Block, das runde Loch senkrecht.", SOCKETS)
arm(1, 65)
for s in sides:
    put(6536, red, 100*s, -100, pivot, 'xZy')
    pull(110 if s > 0 else -60, 0, 0)
mount(47, 48,
      "Turn the model around, gears towards you. Press the two red blocks onto the free grey pins beside the red beam nearer to you. Swing the arms by hand: they move up and down together.",
      "Snu modellen så tannhjulene vender mot deg. Trykk de to røde klossene på de ledige grå pinnene ved den røde bjelken nærmest deg. Sving armene for hånd: De går opp og ned sammen.",
      "Поверните модель шестернями к себе. Наденьте два красных блока на свободные серые штифты у ближней к вам красной балки. Покачайте рычаги рукой: они поднимаются и опускаются вместе.",
      "Drehe das Modell um, die Zahnräder zu dir. Drücke die zwei roten Blöcke auf die freien grauen Stifte am roten Träger, der dir näher ist. Schwenke die Arme von Hand: Sie gehen gemeinsam auf und ab.",
      (0, -90, 0))

# Pp. 49-52. The 32005 sockets span 100 LDU.
# Page 52: the link lies along X, from the crank ball at X=140 to the ball at 40.
slide = 40 - 90
table()
carriage = count()+1
stage(49, 49,
      "Build the pen carriage on the table. Push four long blue pins through the feet of two T pieces, long end first, and into a 13-hole beam: second, fourth, sixth and eighth holes.",
      "Bygg pennevognen på bordet. Skyv fire lange blå pinner gjennom føttene på to T-stykker, den lange enden først, og inn i en bjelke med 13 hull: andre, fjerde, sjette og åttende hull.",
      "Соберите на столе каретку. Проденьте четыре длинных синих штифта длинным концом через ножки двух Т-образных балок в балку с 13 отверстиями: во второе, четвёртое, шестое и восьмое отверстия.",
      "Baue den Stiftschlitten auf dem Tisch. Stecke vier lange blaue Stifte, langes Ende zuerst, durch die Füße von zwei T-Stücken in einen Träger mit 13 Löchern: zweites, viertes, sechstes und achtes Loch.", SOCKETS)
bar(13, slide-40, -100, 20, 'yzx')
pull(0, 0, 0)
for s in sides:
    put(60484, black, slide+40*s, -140, 0, 'Xzy')
pull(0, 0, -50)
for s in sides:
    for dx in (-20, 20):
        pin(slide+40*s+dx, -100, 0, 'zyX', 6558)
pull(0, 0, -115)
stage(49, 49,
      "Press the second 13-hole beam onto the pins, level with the first.",
      "Trykk den andre bjelken med 13 hull på pinnene, jevnt med den første.",
      "Наденьте на штифты вторую балку с 13 отверстиями вровень с первой.",
      "Drücke den zweiten Träger mit 13 Löchern auf die Stifte, bündig mit dem ersten.", SOCKETS)
bar(13, slide-40, -100, -20, 'yzx')
pull(0, 0, -70)
stage(49, 49,
      "Push a long blue pin, long end first, through the top hole of each T piece and into the middle hole of a red block. The cross hole of the block is at the bottom.",
      "Skyv en lang blå pinne, den lange enden først, gjennom det øverste hullet i hvert T-stykke og inn i midthullet i en rød kloss. Krysshullet i klossen er nederst.",
      "Проденьте длинный синий штифт длинным концом через верхнее отверстие каждой Т-образной балки в среднее отверстие красного блока. Крестовое отверстие блока внизу.",
      "Stecke einen langen blauen Stift, langes Ende zuerst, durch das obere Loch jedes T-Stücks in das Mittelloch eines roten Blocks. Das Kreuzloch des Blocks ist unten.", SOCKETS)
for s in sides:
    put(42003, red, slide+40*s, -140, 20, 'XYz')
pull(0, 0, 60)
for s in sides:
    pin(slide+40*s, -140, 0, 'zyX', 6558)
pull(0, 0, -60)
stage(49, 49,
      "Push a grey double pin into the upper hole of each red block. The hole in its middle points up.",
      "Skyv en grå dobbeltpinne inn i det øvre hullet i hver røde kloss. Hullet i midten peker opp.",
      "Вставьте серый двойной штифт в верхнее отверстие каждого красного блока. Отверстие в его середине смотрит вверх.",
      "Stecke einen grauen Doppelstift in das obere Loch jedes roten Blocks. Das Loch in seiner Mitte zeigt nach oben.", SOCKETS)
for s in sides:
    put(87082, grey, slide+40*s, -160, 0, 'zyX')
pull(0, 0, -60)
stage(49, 49,
      "Press the other two red blocks onto the pins, cross holes at the bottom. Push a black pin down into each grey hole.",
      "Trykk de to andre røde klossene på pinnene med krysshullene nederst. Skyv en svart pinne ned i hvert grå hull.",
      "Наденьте на штифты два других красных блока крестовыми отверстиями вниз. В каждое серое отверстие вставьте сверху чёрный штифт.",
      "Drücke die beiden anderen roten Blöcke auf die Stifte, Kreuzlöcher unten. Stecke von oben einen schwarzen Stift in jedes graue Loch.", SOCKETS)
for s in sides:
    put(42003, red, slide+40*s, -140, -20, 'XYz')
pull(0, 0, -60)
for s in sides:
    pin(slide+40*s, -170, 0, 'yxZ')
pull(0, -50, 0)


def forks(z, way):
    for x in (-40, 40):
        put(41678, red, slide+x, -120, z, 'xYZ' if z>0 else 'xyz')
        park(0, 0, way)
        arrow((slide+x, -120, z+way), (slide+x, -120, 1.7*z))
    pull(0, 0, 0)


stage(50, 50,
      "Set a red split block around the cross hole of each red block on one side. Push an 8L axle with stop through two flat red blocks, then through everything on this side. The flat blocks go on the end near the T piece.",
      "Sett en rød gaffelkloss rundt krysshullet i hver røde kloss på den ene siden. Skyv en 8L-aksel med stopp gjennom to flate røde klosser og så gjennom alt på denne siden. De flate klossene sitter i enden ved T-stykket.",
      "С одной стороны поставьте красные вилки вокруг крестовых отверстий красных блоков. Проденьте ось 8L с упором через два плоских красных блока, затем через всё на этой стороне. Плоские блоки стоят у того конца, где Т-образная балка.",
      "Setze auf einer Seite einen roten Gabelblock um das Kreuzloch jedes roten Blocks. Schiebe eine 8L-Achse mit Anschlag durch zwei flache rote Blöcke und dann durch alles auf dieser Seite. Die flachen Blöcke sitzen am Ende beim T-Stück.", SOCKETS)
forks(-20, -70)
for s in sides:
    put(32184, red, slide+80+10*s, -120, 0, 'xZy')
    pull(60+(1+s)*20, 0, 0)
arrow((slide+118, -120, -20), (slide+58, -120, -20))
put(55013, dark, slide+22, -120, -20)
pull(290, 0, 0)
stage(50, 50,
      "Do the same on the other side with two split blocks and the second 8L axle. The stops of both axles touch the outer flat block.",
      "Gjør det samme på den andre siden med to gaffelklosser og den andre 8L-akselen. Stoppene på begge akslene ligger mot den ytre flate klossen.",
      "Сделайте то же самое на другой стороне с двумя вилками и второй осью 8L. Упоры обеих осей прилегают к наружному плоскому блоку.",
      "Mache dasselbe auf der anderen Seite mit zwei Gabelblöcken und der zweiten 8L-Achse. Die Anschläge beider Achsen liegen am äußeren flachen Block an.", SOCKETS)
forks(20, 110)
put(55013, dark, slide+22, -120, 20)
pull(230, 0, 0)
stage(50, 50,
      "Press a grey clamp piece onto each black pin, open sides facing each other. Push a 5L axle through both cross holes of each piece.",
      "Trykk et grått klemmestykke på hver svarte pinne med åpningene mot hverandre. Skyv en 5L-aksel gjennom begge krysshullene i hvert stykke.",
      "Наденьте на каждый чёрный штифт серую половину зажима, открытыми сторонами друг к другу. Проденьте через оба крестовых отверстия каждой половины ось 5L.",
      "Drücke auf jeden schwarzen Stift ein graues Klemmstück, die offenen Seiten zueinander. Schiebe durch beide Kreuzlöcher jedes Stücks eine 5L-Achse.", SOCKETS)
for s in sides:
    put(92907, grey, slide+s*40, -180, 0, 'ZXy' if s>0 else 'zxy')
pull(0, -60, 0)
for s in sides:
    put(32073, grey, slide+20*s, -200, 0, 'zyX')
pull(0, -60, -110)
stage(50, 50,
      "Join both axles with a red block on each side, right up to the grey pieces. The axle ends stick out 4 mm.",
      "Koble sammen begge akslene med en rød kloss på hver side, helt inntil de grå stykkene. Akselendene stikker 4 mm ut.",
      "Соедините обе оси с каждой стороны красным блоком вплотную к серым половинам. Концы осей выступают на 4 мм.",
      "Verbinde beide Achsen auf jeder Seite mit einem roten Block, ganz an den grauen Stücken. Die Achsenden stehen 4 mm über.", SOCKETS)
for s in sides:
    # The jaws end at Z=20. The blocks sit on them and leave 10 LDU of axle bare.
    put(32184, red, slide, -200, 30*s, 'zxy')
    pull(0, 0, 60*s)
# Middle hole of the outer red 3L block, on the crank's side (p. 51).
stage(51, 51,
      "Push the last ball pin into the middle hole of the outer flat block, ball up. Snap the short link onto it.",
      "Skyv den siste kulepinnen inn i midthullet i den ytre flate klossen, med kulen opp. Klikk det korte staget på den.",
      "Вставьте последний шаровой штифт в среднее отверстие наружного плоского блока, шариком вверх. Защёлкните на нём короткую тягу.",
      "Stecke den letzten Kugelstift in das Mittelloch des äußeren flachen Blocks, Kugel nach oben. Raste die kurze Stange darauf ein.", SOCKETS)
put(6628, black, slide+90, -130, 0, 'yxZ')
pull(0, -50, 0)
put(32005, black, slide+90, -140, 0, 'Zyx')
pull(0, -110, 0)
arrow((slide+90, -238, 0), (slide+90, -208, 0))
# Page 51 lists a felt pen of 28 LDU or 11 mm and draws it from here on. The axles #251 and #252
# leave 28.2 LDU, the two 8L axles below as much and the long beams 22 LDU for the neck.
stage(51, 51,
      "Push a felt pen about 11 mm thick down between the grey pieces, until its tip is level with the underside of the long beams. The pen is not in the set. Wrap tape around a thinner pen.",
      "Skyv en tusj som er omtrent 11 mm tykk, ned mellom de grå stykkene til spissen er jevn med undersiden av de lange bjelkene. Tusjen følger ikke med settet. Surr teip rundt en tynnere tusj.",
      "Вставьте сверху между серыми половинами фломастер толщиной около 11 мм, чтобы наконечник был вровень с нижней стороной длинных балок. Фломастера в наборе нет. Более тонкий фломастер обмотайте клейкой лентой.",
      "Schiebe einen etwa 11 mm dicken Filzstift zwischen die grauen Stücke, bis die Spitze bündig mit der Unterseite der langen Träger ist. Der Stift ist nicht im Set. Umwickle einen dünneren Stift mit Klebeband.", SOCKETS)
PROPS["pen"] = len(STEPS), grey, (-slide, -90, 0), [
    (0, 0, orange), (0, 2, orange), (-12, 6, orange), (-26, 6.5, orange), (-44, 13, orange), (-98, 13, orange),
    (-98, 14, 16), (-280, 14, 16), (-300, 10, 16), (-300, 0, 16)]
pull(0, -150, 0, ["pen"])
arrow((slide, -236, 0), (slide, -134, 0))
mount(52, 52,
      "Turn the model, side without gears towards you. Set the carriage on the red beams, its 13-hole beams between them. Snap the free end of the link onto the ball of the crank.",
      "Snu modellen med siden uten tannhjul mot deg. Sett vognen på de røde bjelkene, med bjelkene med 13 hull mellom dem. Klikk den frie enden av staget på kulen på sveiven.",
      "Поверните модель стороной без шестерён к себе. Поставьте каретку на красные балки так, чтобы балки с 13 отверстиями были между ними. Защёлкните свободный конец тяги на шарике кривошипа.",
      "Drehe das Modell, die Seite ohne Zahnräder zu dir. Setze den Schlitten auf die roten Träger, seine Träger mit 13 Löchern dazwischen. Raste das freie Ende der Stange auf der Kugel der Kurbel ein.",
      (0, -110, 0), SOCKETS)
CARRIAGE_ON = len(STEPS)
pull(0, -110, 0, ["pen"])
for x in (-130, 10):
    arrow((x, -196, -20), (x, -112, -20))
arrow((140, -236, 0), (140, -156, 0))
CRANK = [-.4, -.5, -.75]
stage(52, 52,
      "Turn the model a little, the crank towards you. Turn the large gear below the crank one full turn by hand. The carriage must run back and forth without touching anything.",
      "Drei modellen litt, med sveiven mot deg. Drei det store tannhjulet under sveiven en hel runde for hånd. Vognen skal gå fram og tilbake uten å ta borti noe.",
      "Немного поверните модель кривошипом к себе. Поверните рукой большую шестерню под кривошипом на полный оборот. Каретка должна ходить туда и обратно, ничего не задевая.",
      "Drehe das Modell ein wenig, die Kurbel zu dir. Drehe das große Zahnrad unter der Kurbel von Hand einmal ganz herum. Der Schlitten muss hin- und herlaufen, ohne etwas zu berühren.", CRANK)
show(*range(crank[0], crank[0]+5), *range(carriage, count()+1), "pen")
arc(200, -55, 20, 74, 200, 335, lambda a: (cos(a), 0, sin(a)))

# Fit the six black and two long blue pins at the speaker side. The
# opposite toes at the middle height line up with different rows. Only
# the inner row meets the stand. The port letters face the motor sockets.
table()
stage(53, 53,
      "Put the rechargeable battery or six AA batteries into the EV3. On the loudspeaker side, push three black pins into the outer column at each end. Push a long blue pin into the top row, two holes further in, short end first.",
      "Sett det oppladbare batteriet eller seks AA-batterier i EV3. På høyttalersiden skyver du tre svarte pinner inn i den ytterste kolonnen i hver ende. Skyv en lang blå pinne inn i øverste rad, to hull lenger inn, den korte enden først.",
      "Вставьте в EV3 аккумулятор или шесть батареек AA. Со стороны динамика вставьте по три чёрных штифта в крайний столбец с каждого конца. В верхний ряд, на два отверстия ближе к середине, вставьте коротким концом длинный синий штифт.",
      "Setze den Akku oder sechs AA-Batterien in den EV3 ein. Stecke auf der Lautsprecherseite an jedem Ende drei schwarze Stifte in die äußere Spalte. Stecke in die obere Reihe, zwei Löcher weiter innen, je einen langen blauen Stift, kurzes Ende zuerst.")
block = count()+1
put(95646, white, -340, 40, -160, 'XyZ')
pull(0, 0, 0)
for s in sides:
    for y in (40, 60, 80):
        pin(-250, y, -160 + 80*s)
    pin(-240, 40, -160 + 40*s, 'xyz', 6558)
pull(80, 0, 0)
stage(53, 53,
      "Press on four elbows. At each end the upper one holds the blue pin and points down, the lower one points up. They fit into each other around the three black pins.",
      "Trykk på fire vinkler. I hver ende holder den øvre den blå pinnen og peker ned, den nedre peker opp. De griper inn i hverandre rundt de tre svarte pinnene.",
      "Наденьте четыре уголка. На каждом конце верхний уголок держит синий штифт и смотрит вниз, нижний смотрит вверх. Вместе они охватывают три чёрных штифта.",
      "Drücke vier Winkel auf. An jedem Ende hält der obere den blauen Stift und zeigt nach unten, der untere zeigt nach oben. Sie greifen um die drei schwarzen Stifte ineinander.")
for s in sides:
    put(32140, black, -240, 40, -160 + 80*s+20*s, 'yXz' if s < 0 else 'yxZ')
    put(32140, black, -240, 80, -160 + 40*s-20*s, 'YXZ' if s < 0 else 'Yxz')
pull(90, 0, 0)
stage(54, 54,
      "Push two black pins into the elbows below each blue pin.",
      "Skyv to svarte pinner inn i vinklene under hver blå pinne.",
      "Вставьте в уголки под каждым синим штифтом по два чёрных.",
      "Stecke unter jedem blauen Stift zwei schwarze Stifte in die Winkel.")
for s in sides:
    for y in (60, 80):
        pin(-230, y, -160 + 40*s)
pull(70, 0, 0)
mount(55, 55,
      "Turn the EV3 around with the screen up and ports A to D on the same side as the motor sockets. Press the pins into both legs of the stand on the side without gears, the blue pins on top. The lowest hole of the straight part of each leg stays empty.",
      "Snu EV3 med skjermen opp og portene A til D på samme side som motorkontaktene. Trykk pinnene inn i begge beina på stativet på siden uten tannhjul, med de blå pinnene øverst. Det nederste hullet i den rette delen av hvert bein står tomt.",
      "Поверните EV3 экраном вверх, чтобы порты A–D были с той же стороны, что и разъёмы моторов. Вставьте штифты в обе ноги стойки со стороны без шестерён, синие штифты сверху. Самое нижнее отверстие прямой части каждой ноги остаётся пустым.",
      "Drehe den EV3 um, das Display nach oben und die Anschlüsse A bis D auf der Seite der Motorbuchsen. Drücke die Stifte in beide Beine des Ständers auf der Seite ohne Zahnräder, die blauen Stifte oben. Das unterste Loch im geraden Teil jedes Beins bleibt leer.",
      (-130, 0, 0), SOCKETS)


def cable(page, length, en, nb, ru, de):
    stage(page, page, en, nb, ru, de, SOCKETS)
    CABLES[len(STEPS)] = {length: 1}


cable(56, '50 cm',
      "Plug a 50 cm cable into port A. Lead it under the printer to the gear side. Plug it into the medium motor.",
      "Sett en 50 cm kabel i port A. Før den under skriveren til tannhjulssiden. Sett den i den mellomstore motoren.",
      "Вставьте кабель 50 см в порт A. Проведите его под принтером на сторону с шестернями. Подключите его к среднему мотору.",
      "Stecke ein 50-cm-Kabel in Anschluss A. Führe es unter dem Drucker auf die Zahnradseite. Stecke es in den mittleren Motor.")
cable(57, '25 cm',
      "Plug a 25 cm cable into port B. Plug the other end into the large motor next to the EV3.",
      "Sett en 25 cm kabel i port B. Sett den andre enden i den store motoren ved siden av EV3.",
      "Вставьте кабель 25 см в порт B. Другой конец вставьте в большой мотор рядом с EV3.",
      "Stecke ein 25-cm-Kabel in Anschluss B. Stecke das andere Ende in den großen Motor neben dem EV3.")
cable(58, '35 cm',
      "Plug a 35 cm cable into port C, port D stays empty. Plug the other end into the large motor on the gear side. No cable may touch the wheels, the gears or the paper.",
      "Sett en 35 cm kabel i port C, port D står tom. Sett den andre enden i den store motoren på tannhjulssiden. Ingen kabel må ta borti hjulene, tannhjulene eller papiret.",
      "Вставьте кабель 35 см в порт C, порт D остаётся пустым. Другой конец вставьте в большой мотор со стороны шестерён. Кабели не должны касаться колёс, шестерён и бумаги.",
      "Stecke ein 35-cm-Kabel in Anschluss C, Anschluss D bleibt leer. Stecke das andere Ende in den großen Motor auf der Zahnradseite. Kein Kabel darf Räder, Zahnräder oder Papier berühren.")
stage(58, 58,
      f"Slide a strip of paper, at most 5.5 cm wide, under the bar of the paper guide, over both rollers and under the pen. Turn the handle from step {HANDLE} until the grey tube is at its lowest. Slide the pen up or down until its tip just touches the paper.",
      f"Skyv en papirstrimmel på høyst 5,5 cm bredde under stangen på papirføringen, over begge rullene og under tusjen. Drei håndtaket fra trinn {HANDLE} til det grå røret er helt nede. Skyv tusjen opp eller ned til spissen så vidt berører papiret.",
      f"Протяните полоску бумаги шириной не больше 5,5 см под осью направляющей для бумаги, над обоими валиками и под фломастером. Поверните ручку из шага {HANDLE}, пока серая трубка не окажется в самом низу. Сдвиньте фломастер вверх или вниз, чтобы наконечник едва касался бумаги.",
      f"Schiebe einen höchstens 5,5 cm breiten Papierstreifen unter der Stange der Papierführung durch, über beide Walzen und unter den Stift. Drehe den Griff aus Schritt {HANDLE}, bis das graue Rohr ganz unten ist. Schiebe den Filzstift hoch oder runter, bis die Spitze das Papier gerade berührt.", BACK)
ZOOM[str(len(STEPS))] = 90
show(*range(rod, rod+5), handle-1, handle, "pen")
PEN_SET = len(STEPS)
PROPS["paper"] = len(STEPS), 15, (0, 0, 0), [(-68, -56, -230), (68, -55, 230)]
arrow((0, -57, 330), (0, -57, 240))
arrow((slide-30, -330, 0), (slide-30, -270, 0))
arc(-222, 0, 0, 34, 20, 300, lambda a: (0, sin(a), cos(a)))

# Page 59 shows the finished printer from both ends of the EV3.
stage(59, 59,
      "Your PLOTT3R is ready. LEGO calls it BANNER PRINT3R in its booklet. Original building instructions by Ralph Hempel and Philippe “Philo” Hurbain.",
      "Din PLOTT3R er ferdig. LEGO kaller den BANNER PRINT3R i sitt hefte. Original byggeveiledning av Ralph Hempel og Philippe «Philo» Hurbain.",
      "Ваш PLOTT3R готов. В инструкции LEGO он называется BANNER PRINT3R. Оригинальная инструкция: Ralph Hempel и Philippe «Philo» Hurbain.",
      "Dein PLOTT3R ist fertig. In der Anleitung von LEGO heißt er BANNER PRINT3R. Originalbauanleitung von Ralph Hempel und Philippe „Philo“ Hurbain.", SOCKETS)
DETAILS[len(STEPS)] = [(BACK, range(count()), count(), count())]
for letter in ("", "a"):
    show(*range(1, count()+1), "pen", "paper", label=f"{len(STEPS)}{letter}")

# Change the batteries: our own steps, with the fewest parts to take off. The lid is underneath and nothing covers it.
# The carriage only lies on the red beams, so it comes off before the printer is tipped.
FINISHED, LAST = len(STEPS), len(STEPS)+6
EXTRA = [(FINISHED+1, ["Change the batteries", "Bytt batterier", "Замена батареек", "Batterien wechseln"])]
CARRIAGE, LINK = range(carriage, block), block-1  # The link hangs on the carriage.
GONE = [(FINISHED+2, LAST, ["pen", "paper"]), (FINISHED+4, FINISHED+5, CARRIAGE)]
stage(59, 59,
      "Follow these steps only to change AA batteries. The rechargeable battery is charged in the finished robot. Switch off the EV3, all cables stay plugged in. Pull the pen straight up and take out the paper.",
      "Følg disse trinnene bare når du skal bytte AA-batterier. Det oppladbare batteriet lades i den ferdige roboten. Slå av EV3, alle kablene blir sittende. Trekk tusjen rett opp og ta ut papiret.",
      "Эти шаги нужны только для замены батареек AA. Аккумулятор заряжается прямо в готовом роботе. Выключите EV3, все кабели остаются подключёнными. Вытяните фломастер прямо вверх и уберите бумагу.",
      "Folge diesen Schritten nur, um AA-Batterien zu wechseln. Der Akku wird im fertigen Roboter geladen. Schalte den EV3 aus, alle Kabel bleiben stecken. Ziehe den Stift gerade nach oben heraus und nimm das Papier heraus.", BACK)
pull(0, -150, 0, ["pen"])
pull(0, 0, 170, ["paper"])
arrow((slide, -134, 0), (slide, -236, 0))
arrow((0, -57, 240), (0, -57, 330))
stage(59, 59,
      "Turn the side without gears towards you. Unsnap the end of the short link from the ball of the crank, straight up.",
      "Snu siden uten tannhjul mot deg. Løft enden av det korte staget rett opp av kulen på sveiven.",
      "Поверните робота стороной без шестерён к себе. Снимите конец короткой тяги с шарика кривошипа, потянув прямо вверх.",
      "Drehe die Seite ohne Zahnräder zu dir. Ziehe das Ende der kurzen Stange gerade nach oben von der Kugel der Kurbel.", SOCKETS)
show(LINK, *range(crank[0], crank[0]+5))
arrow((140, -146, 0), (140, -226, 0))
stage(59, 59,
      "Lift the pen carriage with its link straight up off the red beams. Nothing else holds it.",
      "Løft pennevognen med staget rett opp fra de røde bjelkene. Ingenting annet holder den.",
      "Снимите каретку вместе с тягой с красных балок прямо вверх. Больше её ничего не держит.",
      "Hebe den Stiftschlitten mit seiner Stange gerade von den roten Trägern ab. Sonst hält ihn nichts.", SOCKETS)
pull(0, -150, 0, CARRIAGE)
for x in (-130, 10):
    arrow((x, -136, -20), (x, -220, -20))
stage(59, 59,
      f"Tip the robot onto its gear side, so that the EV3 is on top. It does not stand like this by itself. Hold it until step {LAST}.",
      f"Vipp roboten over på siden med tannhjulene, slik at EV3 er øverst. Den står ikke støtt slik. Hold den til trinn {LAST}.",
      f"Положите робота на сторону с шестернями, чтобы EV3 был сверху. Сам он так не стоит. Придерживайте его до шага {LAST}.",
      f"Kippe den Roboter auf die Seite mit den Zahnrädern, sodass der EV3 oben ist. So steht er nicht von allein. Halte ihn bis Schritt {LAST} fest.",
      [.3, -.35, -.9])
show(block)
arc(0, -40, -250, 330, 150, 40, lambda a: (cos(a), -sin(a), 0))
TIPPED = [.25, .85, -.45, 1, 0, 0]  # The gear side is down.
DETAILS[len(STEPS)] = [(TIPPED, range(count()), count(), count())]
show(block, label=f"{len(STEPS)}a")
stage(59, 59,
      "Press the two tabs beside the loudspeaker and take the battery lid off. Put in six new AA batteries, or the rechargeable battery. Put the lid back on. The rechargeable battery needs no lid.",
      "Klem på de to tappene ved høyttaleren, og ta batterilokket av. Sett i seks nye AA-batterier eller det oppladbare batteriet. Sett lokket på igjen. Det oppladbare batteriet trenger ikke lokk.",
      "Нажмите на два язычка у динамика и снимите крышку батарейного отсека. Вставьте шесть новых батареек AA или аккумулятор. Верните крышку на место. Аккумулятору крышка не нужна.",
      "Drücke auf die zwei Laschen am Lautsprecher und nimm den Batteriedeckel ab. Setze sechs neue AA-Batterien oder den Akku ein. Setze den Deckel wieder auf. Der Akku braucht keinen Deckel.", [.35, .62, -.7, 1, 0, 0])
show(block)
LID = {f"{len(STEPS)}": (block, 130)}
ZOOM[f"{len(STEPS)}"] = 70
# The closed EV3 on its own. The two tabs are on the side of the loudspeaker, which faces the robot.
DETAILS[len(STEPS)] = [([-.6, .75, -.35, 1, 0, 0], [block-1], count(), count())]
show(block, label=f"{len(STEPS)}a")
ARROWS[f"{len(STEPS)}a"] = [((170, 122, z), (251, 122, z)) for z in (-210, -110)]
stage(59, 59,
      f"Put everything back in reverse order. Stand the robot on its feet. Set the carriage on the red beams and snap the link onto the crank, as in step {CARRIAGE_ON}. Slide in the paper and set the pen as in step {PEN_SET}.",
      f"Sett alt på plass igjen i omvendt rekkefølge. Still roboten på beina. Sett vognen på de røde bjelkene og klikk staget på sveiven, som i trinn {CARRIAGE_ON}. Skyv inn papiret og still tusjen som i trinn {PEN_SET}.",
      f"Соберите всё в обратном порядке. Поставьте робота на ноги. Поставьте каретку на красные балки и защёлкните тягу на кривошипе, как в шаге {CARRIAGE_ON}. Вставьте бумагу и отрегулируйте фломастер, как в шаге {PEN_SET}.",
      f"Setze alles in umgekehrter Reihenfolge wieder zusammen. Stelle den Roboter auf die Füße. Setze den Schlitten auf die roten Träger und raste die Stange auf der Kurbel ein, wie in Schritt {CARRIAGE_ON}. Schiebe das Papier ein und stelle den Stift ein wie in Schritt {PEN_SET}.", SOCKETS)
pull(0, -110, 0, CARRIAGE)
for x in (-130, 10):
    arrow((x, -196, -20), (x, -112, -20))
arrow((140, -236, 0), (140, -156, 0))
assert len(STEPS) == LAST

# Cameras a little further round than the booklet's, so that the holes and pins show.
for step, eye in {
        10: (.39,-.37,-.84), 19: (.35,-.57,-.74), 40: (.76,-.37,-.53), 44: (.58,-.57,-.58), 49: (.76,-.37,-.53),
        56: (-.67,-.57,.47), 64: (.58,-.57,-.58), 70: (.67,-.57,-.47), 74: (.58,-.57,-.58), 75: (.58,-.57,-.58),
        89: (-.53,-.37,.76), 105: (.47,-.74,-.47)}.items():
    STEPS[step-1] = (*STEPS[step-1][:4], list(eye))
# Holes that the main picture hides show their rings from another side.
for step, *options in (
        (7, (.95,-.17,-.25)), (9, (-.07,-.57,-.82)), (16, (.95,-.17,-.25)), (18, (-.07,-.57,-.82)),
        (20, (.47,-.57,.67)), (45, (-.04,-.88,-.47), 0, 20), (53, (.35,-.57,.74), 0, 40), (57, (-.39,.37,.84), 0, 40),
        (59, (-.66,.37,.66)), (67, (.33,-.88,-.33), 0, 40), (71, (-.39,.37,-.84), 0, 40), (90, (-.66,.37,.66), 0, 60),
        (93, (-.35,-.57,-.74)), (95, (-.35,-.57,-.74)), (97, (-.47,-.74,.47), 0, 40), (114, (.07,-.57,-.82), 0, 40)):
    again(globals(), step, *options)
del ARROWS['20a']  # The main picture has the way in. The frames hide it here.
again(globals(), 104, (-.62, -.57, -.54))
# Cable A at the medium motor and its way under the printer.
again(globals(), 115, GEARS)
again(globals(), 115, (.35, .8, -.5))
# The same side as the main picture, closer, where the whole printer makes the rings small.
for step in (53, 57, 67, 71, 75, 89, 91, 92, 114):
    again(globals(), step, STEPS[step-1][4], close=40)
ZOOM |= {'20': 60, '26': 60, '28': 60, '30': 60}
# How far the axles go in. turn stands an upright axle on end, as in the step.
section(SECTIONS, 3, 11, 4, 12)
section(SECTIONS, 5, 15, 16, overhang=110, crop=True)
section(SECTIONS, 6, 15, 16, 17, 18, overhang=110, crop=True)
section(SECTIONS, 9, 15, 19, 21, 16, 17, 18, 23, 24, width=90, overhang=110, crop=True)
section(SECTIONS, 14, 37, 38, overhang=110, crop=True)
section(SECTIONS, 15, 37, 38, 39, 40, overhang=110, crop=True)
section(SECTIONS, 18, 37, 41, 43, 38, 39, 40, 45, 46, width=90, overhang=110, crop=True)
section(SECTIONS, 21, 15, 19, 7, 24, 50, width=90)
for step, red, held in ((22, 53, 51), (24, 61, 58)):  # The red pins sit only halfway in for now.
    section(SECTIONS, step, red, held, eye=(0, 0, -1), turn=1, parked=True)
section(SECTIONS, 23, 55, 54, parked=True)
section(SECTIONS, 51, 128, 124, 127, width=90)
section(SECTIONS, 53, 11, 54, 124, 4, 12, 127, 128, width=90, overhang=60, crop=True)
section(SECTIONS, 65, 155, 142, width=90)
section(SECTIONS, 66, 155, 142, 156, width=90)
section(SECTIONS, 76, 181, 180, 182)
section(SECTIONS, 87, 208, 206, 192, 207, 204, eye=(0,0,-1), width=90, turn=1)
section(SECTIONS, 94, 211, 216, 212, 214)
section(SECTIONS, 95, 217, 216, 218)
section(SECTIONS, 96, 213, 220, 212, 215, 222)
section(SECTIONS, 103, 245, 237, 238, 241, 242, 243, 244)
section(SECTIONS, 106, 251, 249, 253, 254)


# Ways of the flat cables from the device to the EV3 with their first step, see cables.py.
LEADS = {
    "A": dict(cm=50, device=180, brick=257, ways=[
        (115, dict(ends="device brick", points=[(-200, -38, 242), (-244.5, -57.6, 224.4), (-196.7, -6.3, 308.9),
            (-179.9, 89.7, 254.1), (-114.7, 101.7, 102.8), (10.8, 89.1, -27.2), (88.9, 78.4, -98.7),
            (224.4, 110.4, -283.5), (352.7, 105.4, -356.5), (376.7, 69.3, -309), (397, 58, -290)],
            flat={3: (0.98, 0.17, 0.14), 5: (0.34, -0.07, -0.94), 7: (0.9, -0.36, -0.24)})),
    ]),
    "B": dict(cm=25, device=142, brick=257, ways=[
        (116, dict(ends="device brick", points=[(160, -59, -230), (147.5, -279.1, -225), (160.8, -35.5, -302.6),
            (171.6, 2.1, -359.7), (261.1, 53.8, -452.8), (339.1, 62.8, -436.8), (403.5, -63.5, -300.2),
            (369, 58, -290)],
            flat={2: (0.82, 0.14, -0.56), 3: (0.86, -0.48, -0.14), 4: (0.23, -0.85, -0.47),
                  5: (-0.45, -0.84, -0.3)})),
    ]),
    "C": dict(cm=35, device=124, brick=257, ways=[
        (117, dict(ends="device brick", points=[(-160, -59, -230), (-211.6, -36, -221), (-149.5, 2.4, -340),
            (-96.6, 75.5, -356.6), (13.3, 100.3, -370.6), (170.9, 105.7, -398), (296.5, 92.1, -399.5),
            (374, 73.6, -295.6), (341, 58, -290)],
            flat={2: (0.25, -0.95, 0.19), 4: (-0.35, 0.93, -0.09), 6: (0.34, 0.7, 0.62)})),
    ]),
}
# End of the ways.
