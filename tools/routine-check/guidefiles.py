"""Checks 4 to 7: counts, texts, pictures and step size. Standard library only (Pillow is used if present).

Every check returns (summary, findings); a finding is (level, step, text) with level FAULT or LOOK.
"""
import collections, hashlib, re, struct, zipfile
from pathlib import Path

import count_guide

LANGUAGES = ('en', 'nb', 'ru', 'de')
MAX_ACTIONS, MAX_WORDS, MAX_SENTENCE, MAX_PARTS, MIN_PIXELS, MAX_EMPTY = 3, 45, 25, 8, 700, .25
TRACK = re.compile(r'Chain Tread|Link Tread|Caterpillar Track|Track Link', re.I)
PIN = re.compile(r'Technic (Axle )?Pin\b(?!.*(Joiner|Connector))')
IMAGES = ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg')


class Titles:
    """Part names from the LDraw library ZIP; '' without a library."""
    def __init__(self, archive):
        self.zip = zipfile.ZipFile(archive) if archive else None
        self.names = {n.casefold(): n for n in self.zip.namelist()} if self.zip else {}
        self.known = {}

    def __call__(self, part):
        if part not in self.known:
            member = self.names.get(f'ldraw/parts/{part}.dat')
            lines = self.zip.read(member).decode('utf-8', 'replace').splitlines() if member else ['0 ']
            title = lines[0][2:].strip()
            if 'Moved to' in title or title.startswith('='):
                refs = [l.split()[14] for l in lines if l.startswith('1 ')]
                if len(refs) == 1:
                    title = self(refs[0].lower().removesuffix('.dat'))
            self.known[part] = ' '.join(title.lstrip('=~_ ').split())
        return self.known[part]


def joined(entry):
    return '\n'.join(entry) if isinstance(entry, list) else (entry or '')


def texts(step):
    t = step.get('text') or []
    return [t] if isinstance(t, str) else list(t)


def numbered(numbers, limit=12):
    """1, 2, 3, 7 -> 1-3, 7"""
    out = []
    for n in sorted(set(numbers)):
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    more = f' and {len(out) - limit} more' if len(out) > limit else ''
    return ', '.join(str(a) if a == b else f'{a}-{b}' for a, b in out[:limit]) + more


def several(n, word):
    return f'{n} {word}' + ('' if n == 1 else 's')


# ---------- 4 counts ----------

def parse_sets(text):
    """'45544,45560', '45544x2' or '45544+31313' -> [(set, how many)]"""
    out = []
    for x in re.split(r'[,+ ]+', str(text).strip()):
        name, _, n = x.partition('x')
        if name not in count_guide.D['sets']:
            raise ValueError(f'unknown set {name} (known: {", ".join(count_guide.D["sets"])})')
        out.append((name, int(n or 1)))
    return out


def check_counts(rows, reader, titles, sets):
    """rows: [(n, step, part, colour, numbers)]."""
    out = []
    seen = {}
    for n, step, part, colour, v in rows:
        key = part, tuple(round(x, 1) for x in v)
        if key in seen:
            out.append(('FAULT', step, f'#{n} {part}: same part in the same place as #{seen[key]}, counted twice'))
        seen[key] = n

    rows = list(count_guide.manufactured(rows))
    if reader:
        steps = reader['steps']
        last = max(r[1] for r in rows)
        if len(steps) < last:
            out.append(('FAULT', None, f'the reader has {len(steps)} steps, the model has parts up to step {last}'))
        for k in range(1, max(len(steps), last) + 1):
            model = collections.Counter((p, c) for _, s, p, c, _ in rows if s == k)
            box = collections.Counter()
            for key, n in ((steps[k - 1].get('parts') or {}) if k <= len(steps) else {}).items():
                part, _, colour = str(key).rpartition('-') if '-' in str(key) else (str(key), '', '')
                box[part.lower(), int(colour) if colour.isdigit() else None] += int(n)
            if box == model:
                continue
            shape = lambda c: sum((collections.Counter({count_guide.norm(p): n}) for (p, _), n in c.items() if count_guide.norm(p)), collections.Counter())
            more, less = box - model, model - box
            ids = collections.defaultdict(list)
            for n, s, p, c, _ in rows:
                if s == k:
                    ids[p, c].append(n)
            say = []
            if more:
                say.append('box has too many of ' + ', '.join(f'{n} x {p} (colour {c})' for (p, c), n in sorted(more.items(), key=str)))
            if less:
                say.append('box lacks ' + ', '.join(f'{n} x {p} (colour {c}; model ' + ' '.join(f'#{i}' for i in ids[p, c][:4]) + ')'
                                                    for (p, c), n in sorted(less.items(), key=str)))
            same = shape(box) == shape(model)
            out.append(('LOOK' if same else 'FAULT', k, 'parts box against model: ' + '; '.join(say)
                        + (' (only colour or mould differs)' if same else '')))

    shapes = collections.Counter()
    for _, _, part, _, _ in rows:
        if shape := count_guide.norm(part):  # None: not counted, such as a cable
            shapes[shape] += 1
    used = 'no sets named (--sets), totals not compared'
    if sets:
        combo = parse_sets(sets)
        used = f'against {"+".join(s if n == 1 else f"{s}x{n}" for s, n in combo)}'
        short = count_guide.short(shapes, combo)
        if short:
            pins = sum(short.values()) <= 2 and all(PIN.search(titles(p)) or p in ('2780', '43093', '6558', '3673') for p in short)
            # a set list that is known to be incomplete cannot prove that a part is missing
            partial = [s for s, _ in combo if 'Not every part' in count_guide.D['notes'].get(s, '')]
            for part, n in sorted(short.items()):
                doubt = [s for s in partial if part not in count_guide.D['sets'][s]]
                where = [(r[1], r[0]) for r in rows if count_guide.norm(r[2]) == part]
                out.append(('LOOK' if pins or doubt else 'FAULT', where[-1][0],
                            f'{part} {titles(part)}: {n} more than {used[8:]} holds ({len(where)} used, last #{where[-1][1]})'
                            + (f'; our list of {doubt[0]} is incomplete' if doubt else '')))
            out.sort(key=lambda f: f[0] != 'FAULT')
    return f'{len(rows)} parts, {used}', out


# ---------- 5 texts ----------

ABBREVIATIONS = r'\b(z\. ?B|d\. ?h|bl\. ?a|f\. ?eks|e\. ?g|i\. ?e|т\. ?е|ca|approx|Nr|nr|No)\.'


def sentences(text):
    text = re.sub(ABBREVIATIONS, lambda m: m[1].replace('.', ''), text)
    return [s for s in (s.strip() for s in re.split(r'\n|(?<=[.!?…])["”»)]?\s+(?=["“«(]?[A-ZÆØÅÄÖÜА-ЯЁ0-9])', text)) if s]


def words(text):
    return len([w for w in text.split() if re.search(r'\w', w)])


# Words for the public text to avoid, in the four languages.
BANNED = [
    ('says "optional"', r'\boptional\w*|\bvalgfri\w*|необязательн\w*|по желанию|\bwahlweise'),
    ('names an original or source', r'\boriginal\w*|\bpreview\w*|\bsource\b|\bpictured\b|\bstudy\b|\bvariant of\b|оригинал\w*|источник(?! света)\w*|\bvorlage\b|forhåndsvisning\w*'),
    ('has a work note', r'\binferred\b|\bproposed\b|\bunknown\b|remains open|\bcorrection\b|\bTODO\b|\bTBD\b|\?\?'),
    ('names a colour of old outlines', r'\bviolet\w*|\bviolett\w*|\bfiolett\w*|фиолетов\w*'),
    ('names a robot by number', r'\bfll(casts)?\s*[-_#·]?\s*\d+|(robot(er|en)?|робот\w*)\s*(no\.?\s*|nr\.?\s*|#\s*|№\s*)?\d+(?![\d°]| ?(cm|mm|см|мм))'),
]
SIDES = {'en': (r'(?<!\bis )(?<!\bare )(?<!\bgap )\bleft\b(?! (over|free|open|out|in place|unused)\b)',
                r'\bright\b(?! (angle|way|size|side up|length|amount|next|beside|under|on|in|before|after|up|at|against|through|into|to the)\b)'),
         'nb': (r'\bvenstre\w*', r'\bhøyre\b'),
         'ru': (r'\b(лев(ый|ая|ое|ые|ого|ой|ом|ому|ым|ых|ую|ыми)|слева|влево|налево)\b', r'\b(прав(ый|ая|ое|ые|ого|ой|ом|ому|ым|ых|ую|ыми)|справа|вправо|направо)\b'),
         'de': (r'\blink(s|e|en|er|es)\b', r'\brecht(s|e|en|er|es)\b(?! Winkel)')}
COLOURS = {'black': (0,), 'blue': (1,), 'red': (4, 36, 320), 'tan': (19, 28), 'yellow': (14,), 'white': (15,), 'grey': (7, 8, 71, 72), 'gray': (7, 8, 71, 72)}


def unknown_names(text, parts, titles):
    """Parts named in an English text of which the model holds none up to this step. parts: {(part, colour)}."""
    have = [(titles(p), c) for p, c in parts]
    for m in re.finditer(r'\b(\d+(?:\.5)?)L (beam|axle)s?\b', text):
        pattern = rf'Technic Beam (1 x )?{m[1]}(?![\d.]| x [2-9])' if m[2] == 'beam' else rf'Technic Axle {m[1]}(?![\d.])'
        if not any(re.match(pattern, t) for t, _ in have):
            yield m[0]
    for m in re.finditer(r'\b(black|blue|red|tan|yellow|white|gr[ae]y) (axle pin|pin|axle|beam)s?\b', text, re.I):
        kind = {'pin': r'\bPins?\b', 'axle pin': r'\bPins?\b', 'axle': r'Technic Axle(?! Pin)',
                'beam': r'Technic (Beam|Liftarm)'}[m[2].lower()]  # pins also as pegs moulded onto a connector
        if not any(c in COLOURS[m[1].lower()] and re.search(kind, t) for t, c in have):
            yield m[0]
    for m in re.finditer(r'\b(\d+)[- ]tooth\b', text):
        if not any(re.search(rf'(Gear|Wheel|Sprocket|Turntable|Rack|Differential).*\b{m[1]} Tooth|\b{m[1]} Tooth', t) for t, _ in have):
            yield m[0] + ' gear'


# A credit line is wanted, not a slip.
CREDIT = re.compile(r'(original building instructions|original byggeveiledning|оригинальная инструкция|originalbauanleitung)[^.]*', re.I)
# Words for 1, 2, 3 ... so that "the second hole" counts as the digit 2.
NUMBER_WORDS = {
    'en': r'one|first|two|second|three|third|four\w*|five|fifth|six\w*|seven\w*|eight\w*|nine|ninth|ten|tenth|eleven\w*|twel\w+',
    'nb': r'en|ett|første|to|andre|tre|tredje|fire|fjerde|fem\w*|seks|sjette|sju|syv\w*|åtte\w*|ni|niende|ti|tiende|elleve\w*|tolv\w*',
    'ru': r'од[ин]\w*|перв\w+|дв[ауе]\w*|втор\w+|тр[иеё]\w*|четыр\w*|четв[её]рт\w+|пят\w+|шест\w+|сем[ьи]\w*|седьм\w+|восем\w*|восьм\w+|девят\w+|десят\w+|одиннадцат\w+|двенадцат\w+',
    'de': r'ein\w*|erst\w*|zwei\w*|drei|dritt\w+|vier\w*|fünf\w*|sechs\w*|sieb\w+|acht\w*|neun\w*|zehn\w*|elf\w*|zwölf\w*'}
NUMBER_STARTS = [r'од|перв|one|first|en|ett|første|ein|erst', r'two|second|to|andre|дв|втор|zwei', r'three|third|tre|тр|drei|dritt', r'four|fire|fjerde|четыр|четв|vier',
                 r'five|fifth|fem|пят|fünf', r'six|seks|sjette|шест|sechs', r'seven|sju|syv|сем|седьм|sieb', r'eight|åtte|восем|восьм|acht',
                 r'nine|ninth|ni|девят|neun', r'ten|ti|десят|zehn', r'eleven|elleve|одиннадцат|elf', r'twel|tolv|двенадцат|zwölf']


def numbers(text, lang):
    """(numbers written as digits, numbers written as words)"""
    digits = {x.replace(',', '.') for x in re.findall(r'\d+(?:[.,]\d+)?', text)}
    worded = set()
    for word in re.findall(rf'\b(?:{NUMBER_WORDS[lang]})\b', text, re.I):
        worded |= {str(n) for n, start in enumerate(NUMBER_STARTS, 1) if re.match(rf'(?:{start})', word, re.I)}
    return digits, worded


def check_texts(rows, reader, titles):
    if not reader:
        return 'no reader file', None
    out = []
    long, wordy = collections.defaultdict(dict), collections.defaultdict(dict)
    for k, step in enumerate(reader['steps'], 1):
        t = texts(step)
        missing = [l for i, l in enumerate(LANGUAGES) if i >= len(t) or not joined(t[i]).strip()]
        if missing:
            out.append(('FAULT', k, f'no text in {", ".join(missing)}'))
        t = dict(zip(LANGUAGES, map(joined, t)))
        for lang, text in t.items():
            points = [p for p in text.split('\n') if p.strip()]
            actions = len(points) if len(points) > 1 else len(sentences(text))
            if actions > MAX_ACTIONS or words(text) > MAX_WORDS:
                long[k][lang] = actions, words(text)
            if (longest := max((words(s) for s in sentences(text)), default=0)) > MAX_SENTENCE:
                wordy[k][lang] = longest
        full = {l: ' '.join(x.split()).casefold() for l, x in t.items() if x.strip()}
        for a, b in ((a, b) for i, a in enumerate(full) for b in list(full)[i + 1:]):
            if full[a] == full[b]:
                out.append(('LOOK', k, f'same text in {a} and {b}'))
        if full.get('ru') and not re.search('[а-я]', full['ru']):
            out.append(('LOOK', k, 'the ru text has no Cyrillic letters'))
        found = {l: numbers(x, l) for l, x in t.items() if x.strip()}
        every = set().union(*(d for d, _ in found.values())) if found else set()
        if any(every - digits - worded for digits, worded in found.values()):
            out.append(('LOOK', k, 'numbers differ: ' + ', '.join(f'{l} {" ".join(sorted(d, key=float)) or "none"}' for l, (d, _) in found.items())))
        count = {l: len(sentences(x)) for l, x in t.items() if x.strip()}
        if len(set(count.values())) > 1:  # The website numbers the sentences.
            out.append(('LOOK', k, 'number of sentences differs: ' + ', '.join(f'{l} {n}' for l, n in count.items())))
        sides = {l: ''.join(s for s, p in zip('LR', SIDES[l]) if re.search(p, x, re.I)) for l, x in t.items() if x.strip()}
        if len({s for s in sides.values() if s}) > 1:
            out.append(('LOOK', k, 'left and right differ: ' + ', '.join(f'{l} {s or "-"}' for l, s in sides.items())))
        for label, pattern in BANNED:
            hits = [m[0] for x in t.values() for m in re.finditer(pattern, CREDIT.sub('', x), re.I)]
            if hits:
                out.append(('LOOK', k, f'{label}: "{hits[0]}"'))
        parts = {(p, c) for _, s, p, c, _ in rows if s <= k}
        if titles.zip:
            for name in dict.fromkeys(unknown_names(t.get('en', ''), parts, titles)):
                out.append(('LOOK', k, f'names a "{name}", but the model has none up to this step'))
    for found, what in ((long, f'more than {MAX_ACTIONS} sentences or {MAX_WORDS} words'), (wordy, f'a sentence over {MAX_SENTENCE} words')):
        if found:
            worst = max(found, key=lambda k: max(v if isinstance(v, int) else v[1] for v in found[k].values()))
            lang, v = max(found[worst].items(), key=lambda x: x[1] if isinstance(x[1], int) else x[1][1])
            size = f'{v} words' if isinstance(v, int) else f'{v[0]} sentences, {v[1]} words'
            out.append(('LOOK', None, f'steps {numbered(found)}: {what} (most: step {worst}, {lang}, {size})'))
    out.sort(key=lambda f: f[0] != 'FAULT')
    return f'{len(reader["steps"])} steps', out


# ---------- 6 pictures ----------

def look_at(file):
    """((width, height), share of empty margin, one colour only). Without Pillow only PNG sizes."""
    try:
        from PIL import Image, ImageChops
    except ImportError:
        head = file.read_bytes()[:24]
        return (struct.unpack('>II', head[16:24]) if head.startswith(b'\x89PNG') else None), 0, False
    with Image.open(file) as image:
        image.load()
        size = image.size
        a = image.convert('RGBA')
    if a.getextrema()[3][1] < 9:
        return size, 1, True
    clear = a.getpixel((0, 0))[3] < 9 and a.getpixel((size[0] - 1, size[1] - 1))[3] < 9
    if clear:
        box = a.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    else:
        rgb = a.convert('RGB')
        diff = ImageChops.difference(rgb, Image.new('RGB', size, rgb.getpixel((0, 0))))
        box = diff.convert('L').point(lambda v: 255 if v > 6 else 0).getbbox()
    if not box:
        return size, 1, True
    return size, 1 - (box[2] - box[0]) * (box[3] - box[1]) / (size[0] * size[1]), False


def check_pictures(reader, folder):
    if not reader:
        return 'no reader file', None
    out, used, content = [], {}, {}
    for k, step in enumerate(reader['steps'], 1):
        names = step.get('pictures') or []
        if not names:
            out.append(('FAULT', k, 'no picture'))
        for name in names:
            file = (folder / name).resolve()
            if file in used:
                continue
            used[file] = k
            if not file.is_file():
                out.append(('FAULT', k, f'{name} is missing'))
                continue
            if not file.stat().st_size:
                out.append(('FAULT', k, f'{name} is an empty file'))
                continue
            digest = hashlib.sha1(file.read_bytes()).digest()
            if digest in content:
                out.append(('LOOK', k, f'{name} is the same picture as {content[digest]}'))
            content[digest] = name
            if file.suffix.lower() == '.svg':
                continue
            try:
                size, empty, blank = look_at(file)
            except Exception as error:
                out.append(('FAULT', k, f'{name} cannot be read ({type(error).__name__})'))
                continue
            if blank:
                out.append(('FAULT', k, f'{name} is blank'))
                continue
            if size and (max(size) < MIN_PIXELS or max(size) > 6000):
                out.append(('LOOK', k, f'{name} is {size[0]} x {size[1]} px'))
            if empty > MAX_EMPTY:
                out.append(('LOOK', k, f'{name} is {empty:.0%} empty margin'))
    folders = {f.parent for f in used if f.parent != folder.resolve() and f.parent.is_dir()}
    unused = sorted(f.name for d in folders for f in d.iterdir() if f.suffix.lower() in IMAGES and f.resolve() not in used)
    if unused:
        out.append(('LOOK', None, f'{several(len(unused), "picture")} no step uses: {", ".join(unused[:5])}{" ..." if len(unused) > 5 else ""}'))
    out.sort(key=lambda f: f[0] != 'FAULT')
    return several(len(used), 'picture'), out


# ---------- 7 step size ----------

def check_size(rows, titles):
    """New parts per step; the same pin again and track links are not counted."""
    steps = collections.defaultdict(list)
    for row in rows:
        steps[row[1]].append(row)
    out, most = [], 0
    for k, mine in sorted(steps.items()):
        count, pins = [], {}
        for n, _, part, colour, _ in mine:
            title = titles(part)
            if TRACK.search(title) or count_guide.norm(part) is None:
                continue
            if PIN.search(title) or part in ('2780', '43093', '6558', '3673'):
                pins.setdefault((part, colour), n)
            else:
                count.append((n, part))
        count += [(n, part) for (part, _), n in pins.items()]
        most = max(most, len(count))
        if len(count) > MAX_PARTS:
            out.append(('LOOK', k, f'{len(count)} new parts: ' + ', '.join(f'#{n} {p}' for n, p in sorted(count)[:6]) + ' ...'))
    return f'at most {MAX_PARTS} new parts; the most here is {most}', out
