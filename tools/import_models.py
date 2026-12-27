"""Turn private model candidates into website guides. Usage: import_models.py EVIDENCE DEST PARTS

EVIDENCE holds r5/ (reconstruction-05 folder) and r6/ (geometry/models folder).
Only captions, part counts and pictures are copied. Sources and audits stay private.
"""
import json, re, sys
from collections import Counter
from pathlib import Path
from PIL import Image
import csv, yaml
ev, repo, extra = map(Path, sys.argv[1:4])
dest = repo/'studio/guides/own'
NAMES = {360:'Raised-load Cart',363:'Passive Scoop',377:'Upright Rover',393:'Compact Maze Rover',394:'Open-frame Drive',
 429:'Three-finger Collector',433:'Twin-track Sled',626:'Relay Rover',741:'Perimeter Chassis',975:'Locking Frame Carrier',
 383:'Open Axle',403:'Twin Deck',404:'Through Shaft',405:'Open Differential',406:'Long Frame',430:'Open Bed',
 625:'Three Arm',642:'Twin Trail',747:'Paddle Skiff',757:'Curve Gauge'}
NAMES.update({372:'Six-foot Crawler',373:'Rocking Ice Bird',416:'Desert Walker',431:'Snow Scout',646:'Bevel-wing Bird',
 647:'Rocking Gorilla',680:'Geared Mantis',715:'Three-axis Grabber',746:'Tidepool Crab',159:'Twin Ball Collector',
 185:'Twin-belt Collector',576:'Low Tower Crane',641:'Three-light Door',662:'Open Rocker',748:'Sample Lab',761:'Volume Meter',
 976:'Short Reach',978:'Frame Clock',338:'Twin Roller Rover',370:'Ball Caster Rover',412:'Geared Rim Rover',
 17:'Ball Ramp Carrier',674:'Trunk Lifter'})
SUMMARY = {642:["Two tracks drive this vehicle and skis steer it. Turn the tracks by hand first.",
 "To belter driver dette kjøretøyet, og ski styrer det. Drei beltene for hånd først.",
 "Две гусеницы ведут эту машину, а лыжи задают направление. Сначала проверните гусеницы рукой.",
 "Zwei Ketten treiben dieses Fahrzeug an, Skier lenken es. Drehe die Ketten zuerst von Hand."]}
SUMMARY.update({
 372:["Gears move four feet while two soles stand still. So the robot shuffles forward.","Tannhjul beveger fire føtter mens to såler står stille. Slik skyver roboten seg framover.","Шестерни двигают четыре ноги, а две подошвы стоят на месте. Так робот семенит вперёд.","Zahnräder bewegen vier Füße, während zwei Sohlen stillstehen. So schiebt sich der Roboter vorwärts."],
 416:["Two geared motors move long legs. Keep both motors in step.","To motorer med tannhjul beveger lange bein. La motorene gå i takt.","Два мотора с шестернями двигают длинные ноги. Моторы должны работать в такт.","Zwei Motoren mit Zahnrädern bewegen lange Beine. Beide Motoren müssen im Takt laufen."],
 431:["A rover on four wheels that looks ahead for obstacles.","Et kjøretøy på fire hjul som ser etter hindringer foran seg.","Четырёхколёсный вездеход, который замечает препятствия впереди.","Ein Fahrzeug auf vier Rädern, das nach Hindernissen vor sich schaut."],
 680:["A robot on wheels opens and closes its geared pincers.","En robot på hjul åpner og lukker klørne sine med tannhjul.","Робот на колёсах раскрывает и сжимает клешни с помощью шестерён.","Ein Roboter auf Rädern öffnet und schließt seine Zangen mit Zahnrädern."],
 715:["Fingers grip in front while an arm lifts at the back.","Fingrer griper foran mens en arm løfter bak.","Спереди захват сжимает пальцы, а сзади поднимается рычаг.","Vorn greifen Finger, hinten hebt sich ein Arm."],
 746:["Six legs move from one motor. Turn it by hand first.","Én motor beveger seks bein. Drei den for hånd først.","Один мотор двигает шесть ног. Сначала проверните его рукой.","Ein Motor bewegt sechs Beine. Drehe ihn zuerst von Hand."],
 647:["This gorilla rocks back and forth on the spot.","Gorillaen vugger fram og tilbake på stedet.","Эта горилла раскачивается на месте.","Dieser Gorilla wiegt sich auf der Stelle vor und zurück."],
 373:["This bird stands still and rocks its body on two motors.","Fuglen står stille og vugger kroppen på to motorer.","Птица стоит на месте и раскачивает тело двумя моторами.","Dieser Vogel bleibt stehen und wiegt seinen Körper mit zwei Motoren."],
 646:["This bird walks on two feet and swings its wings.","Fuglen går på to føtter og svinger vingene.","Птица ходит на двух ногах и машет крыльями.","Dieser Vogel läuft auf zwei Füßen und schwingt die Flügel."],
 674:["A motor lifts and lowers the trunk of this elephant. The elephant stands still.","En motor løfter og senker snabelen til elefanten. Elefanten står stille.","Мотор поднимает и опускает хобот слона. Сам слон стоит на месте.","Ein Motor hebt und senkt den Rüssel dieses Elefanten. Der Elefant bleibt stehen."],
 17:["This robot carries eight table tennis balls on a ramp and lets them out through a gate.","Roboten frakter åtte bordtennisballer på en rampe og slipper dem ut gjennom en port.","Робот везёт на наклонном лотке восемь мячей для настольного тенниса и выпускает их через ворота.","Dieser Roboter trägt acht Tischtennisbälle auf einer Rampe und lässt sie durch ein Tor hinaus."],
 159:["Turning paddles roll two table tennis balls into the robot.","Skovler som går rundt, ruller to bordtennisballer inn i roboten.","Вращающиеся лопасти закатывают в робота два мяча для настольного тенниса.","Drehende Schaufeln rollen zwei Tischtennisbälle in den Roboter."],
 748:["A motor arm presses a soft sample and the sensors show how thick it is.","En motorarm trykker på en myk prøve, og sensorene viser hvor tykk den er.","Рычаг с мотором нажимает на мягкий образец, а датчики показывают его толщину.","Ein Motorarm drückt auf eine weiche Probe, und die Sensoren zeigen, wie dick sie ist."],
 761:["This robot measures the length, width and height of a room.","Roboten måler lengden, bredden og høyden på et rom.","Робот измеряет длину, ширину и высоту комнаты.","Dieser Roboter misst Länge, Breite und Höhe eines Raums."],
 185:["Two upright belts pull a light box in from the floor.","To stående belter trekker en lett eske inn fra gulvet.","Две вертикальные ленты затягивают с пола лёгкую коробку.","Zwei aufrechte Bänder ziehen eine leichte Schachtel vom Boden herein."],
 412:["A small robot that drives on bare rims through gears.","En liten robot som kjører på felger uten dekk, drevet gjennom tannhjul.","Маленький робот едет на ободах без шин, колёса вращаются через шестерни.","Ein kleiner Roboter, der über Zahnräder auf Felgen ohne Reifen fährt."],
 641:["A touch sensor turns a small movement of the door into a signal.","En trykksensor gjør en liten bevegelse i døra om til et signal.","Датчик касания превращает небольшое движение двери в сигнал.","Ein Berührungssensor macht aus einer kleinen Türbewegung ein Signal."]})
MORE = {377:["Use negative speeds on motors B and C to drive nose first.","Bruk negativ fart på motorene B og C for å kjøre med nesen først.","Чтобы ехать носом вперёд, задайте моторам B и C отрицательную скорость.","Gib den Motoren B und C negative Geschwindigkeiten, damit er mit der Nase voran fährt."],
 383:["You need one more medium motor than the two sets hold.","Du trenger én mellomstor motor mer enn de to settene har.","Нужен ещё один средний мотор сверх двух наборов.","Du brauchst einen mittleren Motor mehr, als die beiden Sets enthalten."],
 625:["You also need the infrared sensor and the beacon.","Du trenger også den infrarøde sensoren og fjernkontrollen.","Ещё нужны инфракрасный датчик и маяк.","Du brauchst außerdem den Infrarotsensor und die Fernsteuerung."],
 393:["You need two extra small wheels with tyres (56904 and 56898).","Du trenger to små ekstra hjul med dekk (56904 og 56898).","Нужны ещё два маленьких колеса с шинами (56904 и 56898).","Du brauchst zwei kleine Räder mit Reifen zusätzlich (56904 und 56898)."],
 741:["You need a second steel ball for the ball casters.","Du trenger en stålkule til for kulehjulene.","Нужен второй стальной шарик для шаровых опор.","Du brauchst eine zweite Stahlkugel für die Kugelrollen."]}
MORE[433] = ["Use negative speeds on motors B and C to drive with the black panel first.","Bruk negativ fart på motorene B og C for å kjøre med det svarte panelet først.","Чтобы ехать чёрной панелью вперёд, задайте моторам B и C отрицательную скорость.","Gib den Motoren B und C negative Geschwindigkeiten, damit er mit der schwarzen Platte voran fährt."]
# Tasks for models that move or measure in another way than the robot that inspired them.
PROJECTS = {17:['dock','return','speed'],674:['lift','near','visitor','freeze'],646:['stride','tracks','cycle','story'],
 647:['cycle','near','story'],373:['cycle','dance','story'],748:['measure','repeat','bins'],431:['park','patrol','grip'],
 576:['lift','shadow','reverse'],976:['lift','cycle','shadow'],715:['shadow','mock','pose'],642:['centre','circle','grip']}
# The steering lesson of this robot turns the wheels further than our version allows.
NO_LESSON = {403}
# Counted against the set lists: these need only one core set. Notes about missing parts are in lessons/needs.yml.
ONE_SET = {363} | {num for num, name in NAMES.items() if name.lower().replace('-', ' ') in ('ball caster rover', 'curve gauge', 'geared rim rover', 'open rocker', 'paddle skiff', 'raised load cart', 'rocking ice bird', 'short reach', 'three finger collector', 'tidepool crab', 'twin roller rover', 'volume meter')}
def notes(folder):
    """How to run the model: motor directions and limits from the overview of its private guide."""
    page = (folder/'guide.qmd').read_text('utf8')
    overview = re.search(r'<article id="s0".*?</article>', page, re.S)[0]
    rows = [re.findall(r'<span lang="(\w+)">(.*?)</span>', p, re.S) for p in re.findall(r'<p[^>]*>(.*?)</p>', overview, re.S)]
    rows = [[text.strip() for _, text in row] for row in rows if [lang for lang, _ in row] == LANG]
    # The summary names the missing parts, and the steps name every cable.
    rows = [row for row in rows if not re.search('EV3 cables needed|99455|45508', row[0])]
    assert not re.search('[<&]|fllcasts|private', str(rows), re.I), folder
    return rows
RIGHTS = 'Drawn by Brick Studio. Model inspired by Fllcasts. Parts from LDraw.org, CC BY 2.0 and CC BY 4.0.'
LANG = ['en','nb','ru','de']
parts = {}
def save(src, dst):
    if not src.is_file(): return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    exif = Image.Exif(); exif[0x8298] = RIGHTS
    Image.open(src).convert('RGB').save(dst, 'WEBP', quality=84, method=6, exif=exif)
    return True
def tray(counts):
    for key in counts: assert re.fullmatch(r'[0-9a-z]+-\d+', key), key
    return ' '.join(f'{k}:{n}' for k, n in counts.items())
shape = lambda part: re.match(r'\d+', part)[0]
def extras(folder):
    """Parts beyond the two sets, from the model's own inventory. "?" means that the sets are not listed in full."""
    rows = [[c.strip() for c in line.split('|')[1:-1]] for line in (folder/'kit.md').read_text('utf8').splitlines() if line.startswith('| ')]
    return [row[0] for row in rows if row[-1].isdigit() and int(row[-1])]
for num, name in NAMES.items():
    slug = name.lower().replace(' ', '-'); out = repo/'robots'/slug/'guide'
    robot = json.loads((out/'model.json').read_text('utf8'))
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('*'): old.unlink()
    five = ev/'r5'/f'fll-{num}'; six = ev/'r6'/f'fll-{num}'
    if five.is_dir():
        captions = [[c[l] for l in LANG] for c in json.loads((five/'captions.json').read_text('utf8'))]
        table = five/'wheel/parts.csv'
        if not table.is_file(): table = five/'parts.csv'
        steps = [Counter() for _ in captions]
        for row in csv.DictReader(table.open(encoding='utf-8-sig')):
            for ref in row['step:placement'].split():
                steps[int(ref.split(':')[0])-1][row['part'].removesuffix('.dat')+'-'+row['colour']] += 1
        views = [(five/f'plates/step-{i:02}.png', five/f'plates/group-{i:02}.png') for i in range(1, len(captions)+1)]
        cover = five/'plates/assembly.png'
    elif not six.is_dir():
        source = next(ev.glob(f'r[178]/fll-{num}'))
        captions = [s['text'] for s in json.loads((source/'steps.json').read_text('utf8'))]
        steps = [Counter()]
        for line in (source/'model.ldr').read_text('utf8').splitlines():
            row = line.split()
            if row[:2] == ['0', 'STEP']: steps.append(Counter())
            elif row[:1] == ['1']: steps[-1][row[14].lower().removesuffix('.dat')+'-'+row[1]] += 1
        steps = [s for s in steps if s]
        views = [(source/f'steps/{i:02}.png', source/f'steps/{i:02}-detail.png') for i in range(1, len(captions)+1)]
        cover = source/'cover.png'
    else:
        captions = [s['text'] for s in json.loads((six/'steps.json').read_text('utf8'))]
        page = (six/'guide.qmd').read_text('utf8')
        steps = []
        for i in range(1, len(captions)+1):
            art = re.search(rf'<article id="s{i}".*?</article>', page, re.S)[0]
            steps.append(Counter({f'{k}-{c}': int(q) for k, c, q in re.findall(r'data-key="([^"]+)" data-col="(\d+)" data-qty="(\d+)"', art)}))
        views = [(six/f'steps/{i:02}.png', six/f'steps/{i:02}-detail.png') for i in range(1, len(captions)+1)]
        cover = six/'cover.png'
    kit = next((k for k in ev.glob(f'r[678]/fll-{num}/kit.md')), None)
    assert not kit or not extras(kit.parent) or num in MORE, (num, extras(kit.parent))
    assert len(steps) == len(captions), num
    assert all(steps), (num, [i+1 for i, s in enumerate(steps) if not s])
    rows = []
    for i, (text, count, (main, detail)) in enumerate(zip(captions, steps, views), 1):
        assert len(text) == 4 and all(t.strip() for t in text)
        assert not re.search('fllcasts|private|частн', ' '.join(text), re.I), (num, i, text)
        assert save(main, out/f'{i}.webp'), main
        rows.append(dict(text=text, parts=tray(count), **({'detail': True} if save(detail, out/f'{i}-d.webp') else {})))
        for key in count: parts.setdefault(key, num)
    assert save(cover, out/'cover.webp')
    base = dict(robot)
    # Our variant can use other sensors than the model that inspired it. Then it gets no port table.
    kinds = {'95658':'large','99455':'medium','95650':'color','95648':'touch','95654':'infrared','95652':'ultrasonic','99380':'gyro'}
    found = Counter()
    for count in steps:
        for key, n in count.items():
            if shape(key) in kinds: found[kinds[shape(key)]] += n
    if found != Counter(base['ports'].values()): base.update(ports={}, optional='', lesson='')
    if num in NO_LESSON: base['lesson'] = ''
    summary = robot['summary']
    data = dict(name=name, kit='45544' if num in ONE_SET else '45544 + 45560', lesson=base['lesson'], ports=base['ports'], optional=base['optional'],
                summary=summary, projects=PROJECTS.get(num, robot['projects']), use=notes(kit.parent) if kit else [], credit='Model inspired by Fllcasts', steps=rows)
    text = json.dumps(data, ensure_ascii=False, indent=1)+'\n'
    if num in ONE_SET:
        for both, one in [('sets 45544 and 45560','one Core set 45544'),('settene 45544 og 45560','ett Core-sett 45544'),
                          ('наборы 45544 и 45560','базовый набор 45544'),('die Sets 45544 und 45560','ein Basis-Set 45544')]:
            text = text.replace(both, one)
        assert '45560' not in text, name
    (out/'model.json').write_text(text, 'utf8')
    print(num, slug, '|', MORE.get(num,[''])[0], len(rows), sum(f.stat().st_size for f in out.glob('*'))//1024, 'KB', base['ports'])
for key in parts:
    found = [*ev.glob(f'r5/fll-*/plates/part-{key}.png'), *extra.glob(f'part-{key}.png')]
    assert found, key
    save(found[0], dest/'parts'/f'{key}.webp')
print(len(parts), 'parts')
