"""Guides for our own designs: booklet steps with arrows, and the reader page guide.qmd.

A step is a dict. parts: this step's parts, may be empty. text: four languages. The other keys are for the drawing:
unit    name of a unit that is built on the table. The drawing shows only that unit.
join    names of finished units that go in now. They move as one, in full colour.
pull    [(parts, vector)]: how far parts are pulled back. Parts count from 1 in the step, a unit goes by its name,
        its left (X > 0) and right half by "name left" and "name right", the others by "name front" (Z < 0) and "name rear".
        moves.py finds the way of the others along their pins and axles.
slide   [(parts, vector, seats)]: the same for parts that no pin or axle guides. One arrow goes to each seat.
arrows  [[(x, y, z), (x, y, z)]]: more arrows.
eye     camera direction. Without it the one in views.json is used.
flip    True while the robot lies upside down on the table.
up      the direction that points up while the robot lies on another side, (0, 0, -1) on its back. Needs an eye.
away    placements, from 1, that hide the joint and are left out, or "left" or "right" for the robot's left (X > 0) or right half.
apart   draw the left and the right half this many LDU further from the middle.
zoom    frame the new parts with this many LDU around them.
second  dict with its own eye, flip, away or zoom: a second drawing of the same step.
        With wrong=[((x, y, z), degrees)] it shows the finished step twice, right and wrong: the part at that place is turned
        about its own Z. ((x, y, z), degrees, numbers) turns these placements about the upright line through that point instead.
        show lists the part ids or placement numbers in full colour. Arrows and frame are the same in both halves.
"""
import argparse
from hashlib import sha256
from html import escape
import json
import math
from pathlib import Path
import re
import subprocess

import numpy as np
from PIL import Image, ImageDraw, PngImagePlugin

import fieldguide
from fieldguide import count, dump, save
from render import stages  # isort: skip - fieldguide sets the path of the next two
import moves
from pull import Library, pull

HERE = Path(__file__).resolve().parent
moves.CLEAR = 36  # A longer way than in the older guides, so that the arrows stand clear of pin and hole.
CREDIT = "Model inspired by Fllcasts"
LANG = ("en", "nb", "ru", "de")
OWN = ("Our own design, checked in CAD, not built yet.",
       "Vår egen konstruksjon, kontrollert i CAD, ikke bygget ennå.",
       "Наша собственная конструкция. Проверена в САПР, ещё не собрана.",
       "Unsere eigene Konstruktion, im CAD geprüft, noch nicht gebaut.")
START = ("Pale parts are already fitted. Green arrows show where the new parts go in.",
         "Lyse deler er montert fra før. Grønne piler viser hvor de nye delene skal inn.",
         "Бледные детали уже установлены. Зелёные стрелки показывают, куда вставить новые.",
         "Blasse Teile sind schon eingebaut. Grüne Pfeile zeigen, wohin die neuen Teile kommen.")
OTHER = ("The same step from another side", "Samme trinn sett fra en annen side", "Тот же шаг с другой стороны",
         "Derselbe Schritt von einer anderen Seite")
RIGHT_WRONG = ("Left: right. Right: wrong.", "Til venstre: riktig. Til høyre: feil.", "Слева правильно, справа неправильно.",
               "Links richtig, rechts falsch.")
# A new sentence starts a new numbered line.
SENTENCE = r"(?<=[.!?]) +(?=[A-ZÆØÅÉÄÖÜА-ЯЁ0-9])"
STYLE = """\
*{box-sizing:border-box}body{margin:0;background:#f2f5f5;color:#162c35;font:17px/1.45 system-ui,sans-serif}#manual{max-width:1060px;margin:auto;background:#fff;padding:22px clamp(14px,3vw,38px)}
header{border-left:5px solid #00786f;padding-left:16px}h1,h2,h3,figure,p{margin:.4em 0}h1{font-size:1.8rem;line-height:1.1}h2{font-size:1.45rem}h3,.eyebrow{color:#00695f;font-size:.85rem;letter-spacing:.1em;font-weight:700}
nav,.buttons{display:flex;align-items:center;gap:7px;flex-wrap:wrap}nav{position:sticky;top:0;z-index:2;background:#163644;padding:10px;justify-content:space-between;margin:18px 0 10px}
button,select{min-width:46px;min-height:46px;cursor:pointer;border-radius:6px;border:0;background:white;color:#163644;font:600 1rem system-ui;padding:0 9px}
button{background:#b2efde;font-size:1.5rem}button:disabled{opacity:.5}a{color:#00655a}img{display:block;width:100%;height:auto;object-fit:contain;max-height:62vh}figure img{max-height:45vh}
.grid{display:grid;grid-template-columns:minmax(0,3fr) minmax(200px,1fr);gap:18px;align-items:start}.views{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));text-align:center}
.note,figcaption,footer,small{font-size:.9rem;color:#475e65}footer{margin-top:20px;border-top:1px solid #cbd9da;padding:16px 0}ul{list-style:none;padding:0;margin:0}aside li{border-bottom:1px solid #c9d6d6;padding:9px 0;font-size:.9rem;overflow-wrap:anywhere}li b{font-size:1rem;display:block}aside{background:#f4f7f7;padding:12px}
.how ol{margin:.4em 0;padding-left:1.6em}.how li{padding:2px 0}
#manual [lang]{display:none}
#manual[data-lang=en] span[lang=en],#manual[data-lang=nb] span[lang=nb],#manual[data-lang=ru] span[lang=ru],#manual[data-lang=de] span[lang=de]{display:inline}
#manual[data-lang=en] ol[lang=en],#manual[data-lang=nb] ol[lang=nb],#manual[data-lang=ru] ol[lang=ru],#manual[data-lang=de] ol[lang=de]{display:block}
@media(max-width:660px){.grid{grid-template-columns:100%}h1{font-size:1.35rem}nav{padding:7px}}
@media print{nav{display:none}article[hidden]{display:block!important}article{break-before:page}}
"""
SCRIPT = """\
(()=>{
 const manual=document.getElementById('manual'), lang=document.getElementById('language'), jump=document.getElementById('jump'), prev=document.getElementById('prev'), next=document.getElementById('next'), pages=[...manual.querySelectorAll('article')];
 function show(n,scroll=true){
  n=Math.max(0,Math.min(pages.length-1,n)); jump.value=String(n); prev.disabled=n===0;next.disabled=n===pages.length-1;
  pages.forEach((p,i)=>p.hidden=n!==i);manual.dataset.lang=lang.value;document.documentElement.lang=lang.value;
  history.replaceState(null,'','#'+lang.value+'-'+n); if(scroll)manual.scrollIntoView()
 }
 const hash=location.hash.match(/^#(en|nb|ru|de)-(\\d+)$/);if(hash)lang.value=hash[1];show(hash?+hash[2]:0,false);
 prev.onclick=()=>show(+jump.value-1);next.onclick=()=>show(+jump.value+1);lang.onchange=jump.onchange=()=>show(+jump.value);
 document.addEventListener('keydown',e=>{if(e.target.tagName==='SELECT'||e.altKey||e.ctrlKey||e.metaKey)return;if(e.key==='ArrowRight'||e.key==='ArrowLeft')show(+jump.value+(e.key==='ArrowRight'?1:-1))})
})();
"""


def say(*values):
    return "".join(f'<span lang="{k}">{escape(v, quote=False)}</span>' for k, v in zip(LANG, values, strict=True))


def lines(values):
    """One numbered list per language, a line for every sentence."""
    lists = [re.split(SENTENCE, v) for v in values]
    if len(set(map(len, lists))) != 1:
        raise ValueError(("the languages differ in sentences", list(map(len, lists)), values[0]))
    return "".join(f'<ol lang="{k}">{"".join(f"<li>{escape(x, quote=False)}</li>" for x in v)}</ol>'
                   for k, v in zip(LANG, lists, strict=True))


def picture(name, alt):
    return (f'<a class="plate" href="{name}" target="_blank" rel="noopener">'
            f'<img src="{name}" alt="{escape(alt)}"></a>')


def page(folder, title, cables, notes):
    """The four-language reader page, from the files that build() has just written."""
    steps = json.loads((folder / "steps.json").read_text("utf8"))
    names = {(p, int(c)): (name, colour) for name, colour, c, p in re.findall(
        r"^\| \d+ \| ([^|]+) \| ([^|]+) \((\d+)\) \| \x60([^\x60]+)\x60", (folder / "parts.md").read_text("utf8"), re.M)}
    kit = f'<a href="kit.md">{say("Kit comparison", "Sammenlign settene", "Состав наборов", "Teilevergleich")}</a>'
    total = len(steps)
    options = "".join(f'<option value="{i}">{i or "▦"} / {total}</option>' for i in range(total + 1))
    views = "".join(f"<figure>{picture(name + '.png', name)}<figcaption>{say(*label)}</figcaption></figure>" for name, label in (
        ("front", ("Front", "Forfra", "Спереди", "Vorne")), ("back", ("Rear", "Bakfra", "Сзади", "Hinten")),
        ("underside", ("Below", "Underside", "Снизу", "Unten"))))
    out = [f'<article id="s0"><h2>{say("Overview", "Oversikt", "Обзор", "Übersicht")}</h2><p><strong>'
           f'{say("EV3 cables needed", "EV3-kabler du trenger", "Кабели EV3", "Benötigte EV3-Kabel")} · {cables}</strong>'
           f" · {kit} · 45544 + 45560</p>", *(f"<p>{say(*note)}</p>" for note in notes),
           f'{picture("cover.png", title)}<div class="views">{views}</div></article>']
    for n, (step, (_, new)) in enumerate(zip(steps, stages(folder / "model.ldr", empty=True), strict=True), 1):
        figures = picture(f"steps/{n:02}.png", f"{title} · {n}")
        if step.get("second"):
            figures += (f'<figure>{picture(f"steps/{n:02}-detail.png", f"{title} · {n} +")}'
                        f"<figcaption>{say(*step['second'])}</figcaption></figure>")
        items = "".join(f'<li data-key="{p}" data-col="{c}" data-qty="{q}"><b>{q} × {p}</b> <small>{names[p, c][1]} · {c}</small>'
                        f"<div>{names[p, c][0]}</div></li>" for (p, c), q in count(new).items())
        box = (f'<aside><h3>{say("Add", "Legg til", "Добавьте", "Hinzufügen")} · {len(new)}</h3><ul>{items}</ul></aside>' if new else
               f'<aside><h3>{say("No new parts", "Ingen nye deler", "Новых деталей нет", "Keine neuen Teile")}</h3></aside>')
        out.append(f'<article id="s{n}"><h2>{say(*(f"{word} {n}" for word in ("Step", "Trinn", "Шаг", "Schritt")))}</h2>'
                   f'<div class="how">{lines(step["text"])}</div><div class="grid"><div>{figures}</div>{box}</div></article>')
    return f"""---
pagetitle: "{title}"
format:
  html:
    theme: none
    minimal: true
    toc: false
lang: en
---

\x60\x60\x60{{=html}}
<style>
{STYLE}</style><div id="manual" data-lang="en"><header><div class="eyebrow">EV3 · 45544 + 45560</div>
<h1>{title}</h1><p class="note">{say(*OWN)}</p></header>
<nav><select aria-label="Language" id="language"><option value="en">English</option><option value="nb">Bokmål</option><option value="ru">Русский</option><option value="de">Deutsch</option></select><div class="buttons"><button type="button" id="prev" aria-label="Previous">←</button>
<select id="jump" aria-label="Step">{options}</select><button type="button" id="next" aria-label="Next">→</button></div></nav>
<div class="note">{say(*START)} {say("Tap a drawing to enlarge.", "Trykk på bildet for å forstørre.", "Нажмите на рисунок, чтобы увеличить.", "Zum Vergrößern auf die Zeichnung tippen.")}</div><div aria-live="polite">{"".join(out)}</div>
<footer>{CREDIT} &nbsp; / &nbsp; <a href="model.ldr">LDraw</a> &nbsp; / &nbsp;
<a href="parts.md">{say("Inventory", "Deleliste", "Детали", "Teileliste")}</a> &nbsp; / &nbsp; {kit} &nbsp; / &nbsp; <a href="credits.json">LDraw.org · CC BY 2.0 / 4.0</a>
<br>© Brick Studio · {say("Own drawings", "Egne tegninger", "Собственные рисунки", "Eigene Zeichnungen")}</footer></div><script>
{SCRIPT}</script>
\x60\x60\x60"""


# Where a plug sits in its socket, and which way the cable leaves, in the frame of the part.
SOCKETS = {95658: ((0, -59, -230), -1), 99455: ((0, -2, 172), 1),
           **dict.fromkeys((95648, 95650, 95652, 99380), ((0, -46, 20), 1))}
PORTS = {**{k: ((-57.3 + 27.9*i, 18, 130), 1) for i, k in enumerate("ABCD")},
         **{k: ((-57 + 38.2*i, 18, -130), -1) for i, k in enumerate("1234")}}


def cable(part, brick, port, *way, out=40, lift=0):
    """The way of a cable as an arrow, from the socket of a motor or sensor over the points of way to a port of the EV3.

    lift: the arrow comes down to the port from this far above, so that it leaves the letters below the ports free."""
    def ends(row, place, sign):
        _, _, x, y, z, m = row
        def put(v, base=(0, 0, 0)):
            return [b + sum(m[3*r + c]*v[c] for c in range(3)) for r, b in enumerate(base)]
        at, along = put(place, (x, y, z)), put((0, 0, sign))
        return [[a + d*far for a, d in zip(at, along)] for far in (2, out)]
    start, finish = ends(part, *SOCKETS[part[0]]), ends(brick, *PORTS[port])
    if lift:
        finish[1] = [a - lift*brick[5][3*r + 1] for r, a in enumerate(finish[1])]
    return [*start, *map(list, way), *finish[::-1]]


class Shapes(Library):
    """The library with the cross hole of the 24-tooth gear, which its LDraw file draws without a hole primitive."""
    def holes(self, part):
        extra = [(np.array([0., 0., -10.]), np.array([0., 0., 10.]))] if part == "3648b.dat" else []
        return super().holes(part) + extra


def spread(library, rows, ways, given, gap=26):
    """Parts that share a pin or axle stand one behind the other, not in one place. Hand-written ways, the first ones, stay."""
    def box(ids, way):
        points = np.vstack([moves.solid(library, rows[i], 400) for i in ids]) + way
        return points.min(0), points.max(0)
    fixed = [box(ids, way) for ids, way in ways[:given] if any(way)]
    result = ways[:given]
    def seat(entry):
        ids, way = entry
        return (box(ids, np.zeros(3))[0] + box(ids, np.zeros(3))[1]) @ np.array(way)/2/np.linalg.norm(way)
    for ids, way in sorted((w for w in ways[given:] if any(w[1])), key=seat):
        way = np.array(way, float)
        along = way/np.linalg.norm(way)
        room = gap*np.abs(along)
        for _ in range(60):
            low, high = box(ids, way)
            if not any(np.all(low - room < b - .5) and np.all(high + room > a + .5) for a, b in fixed):
                break
            way = way + 5*along
        fixed.append(box(ids, way))
        result = [*result, (ids, tuple(np.round(way, 2).tolist()))]
    return result


def scenes(library, steps, rows, first, eyes):
    """One drawing job for every picture of the steps: file, eye, shown rows, number of pale ones, arrows, options."""
    unit_of, jobs = {}, []
    for n, (step, start) in enumerate(zip(steps, first, strict=True), 1):
        new = list(range(start, start + len(step["parts"])))
        units = {name: [i for i, u in unit_of.items() if u == name] for name in step.get("join", ())}
        if not all(units.values()):
            raise ValueError((n, "joins a unit that does not exist", list(units)))
        fresh = [i for ids in units.values() for i in ids] + new
        unit = step.get("unit")
        body = [i for i, u in unit_of.items() if u == unit and i not in fresh]
        unit_of |= dict.fromkeys(fresh, unit)
        if not fresh and not step.get("arrows"):
            raise ValueError((n, "nothing goes on in this step"))

        def compare(name, view):
            """The finished step twice, the second time with some parts turned."""
            bright = {i for i in body + fresh if rows[i][0] in view["show"] or i + 1 in view["show"]}
            shown = sorted(body + fresh, key=bright.__contains__)
            old = len(shown) - len(bright)
            right = [rows[i] for i in shown]
            wrong = [list(row) for row in right]
            for place, degrees, *group in view["wrong"]:
                c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
                if group:
                    turn = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
                    for k in (shown.index(number - 1) for number in group[0]):
                        wrong[k][2] = (turn @ np.subtract(wrong[k][2], place) + place).round(9).tolist()
                        wrong[k][3] = (turn @ np.reshape(wrong[k][3], (3, 3))).round(9).ravel().tolist()
                    continue
                k = min(range(len(right)), key=lambda k: math.dist(right[k][2], place))
                wrong[k][3] = (np.reshape(wrong[k][3], (3, 3)) @ [[c, -s, 0], [s, c, 0], [0, 0, 1]]).round(9).ravel().tolist()
            jobs.append([f"steps/{name}.png", view["eye"], right, old, [list(a) for a in view.get("arrows", ())], dict(
                flip=view.get("flip", step.get("flip", False)), zoom=view.get("zoom", 0), wrong=wrong, known=True, apart=0, gone=[], ways=[])])

        def draw(name, view):
            gone = view.get("away", step.get("away", ()))
            gone = {i for i in body if (rows[i][2][0] > 0) == (gone == "left")} if isinstance(gone, str) else {i - 1 for i in gone}
            shown = [i for i in body if i not in gone]
            old = len(shown)
            place = {i: old + k for k, i in enumerate(fresh)}
            def own(ids):
                ids = [ids] if isinstance(ids, (int, str)) else ids
                return [place[i] for one in ids for i in (half(one) if isinstance(one, str) else [start + one - 1])]
            def half(name):
                name, _, side = name.partition(" ")
                axis, first = (2, "rear") if side in ("front", "rear") else (0, "left")
                return [i for i in units[name] if not side or (rows[i][2][axis] > 0) == (side == first)]
            given = [(own(ids), tuple(way)) for ids, way in step.get("pull", ())]
            loose = [(own(ids), *rest) for ids, *rest in step.get("slide", ())]
            sub = [rows[i] for i in shown + fresh]
            if far := view.get("apart", step.get("apart", 0)):
                sub = [[a, b, [x + math.copysign(far, x), y, z], m] for a, b, (x, y, z), m in sub]
            # Two units of the same name, such as left and right motor, move on their own.
            bodies = [body for ids in units.values() for body in moves.groups(library, sub, [place[i] for i in ids])]
            bodies += [[place[i]] for i in new]
            free = {i for ids, *_ in loose for i in ids}
            still = [(i, (0, 0, 0)) for i, *_ in loose]
            # Without pale parts the first part of a unit stays where it is.
            ways, notes = moves.pulls(library, sub, old, [b for b in bodies if not free & set(b)], [*given, *still])
            ways = spread(library, sub, ways, len(given))
            sub, arrows = pull(library, sub, [(i, v) for i, v in ways if any(v)])
            sub, more = moves.slides(library, sub, loose)
            for problem, ids in notes:
                print(f"step {n}: {problem}:", ", ".join(f"{i-old+1} {sub[i][0]}" for i in ids))
            eye = view.get("eye") or eyes.get(name) or (1, -.55, .6)
            if len(eye) != 3 or not math.isfinite(math.hypot(*eye)) or not (eye[0] or eye[2]):
                raise ValueError((name, eye))
            if (up := step.get("up")) and "eye" not in view:
                raise ValueError((name, "give an eye"))
            extra = dict(gone=sorted(gone), flip=view.get("flip", step.get("flip", False)), **(dict(up=up) if up else {}), zoom=view.get("zoom", 0), known="eye" in view, apart=far,
                         ways=[([(shown + fresh)[i] for i in ids], list(way)) for ids, way, *_ in [*ways, *loose] if any(way)])
            jobs.append([f"steps/{name}.png", eye, sub, old, arrows + more + [list(a) for a in step.get("arrows", ())], extra])

        draw(f"{n:02}", step)
        if step.get("second"):
            (compare if "wrong" in step["second"] else draw)(f"{n:02}-detail", step["second"])
    return jobs


def side_by_side(file):
    """Put the wrong way beside the right one, with a tick and a cross."""
    other = file.with_name(file.name + ".wrong.png")
    pictures = [Image.open(p) for p in (file, other)]
    texts = PngImagePlugin.PngInfo()
    for key, value in pictures[0].text.items():
        texts.add_text(key, value)
    wide, gap, top = 760, 40, 110
    halves = [p.convert("RGB") for p in pictures]
    halves = [p.resize((wide, round(p.height*wide/p.width)), Image.LANCZOS) for p in halves]
    sheet = Image.new("RGB", (2*wide + gap, top + max(p.height for p in halves)), "white")
    pen = ImageDraw.Draw(sheet)
    for x, half in zip((0, wide + gap), halves, strict=True):
        sheet.paste(half, (x, top))
    pen.line([(wide + gap/2, 0), (wide + gap/2, sheet.height)], fill="#c9d6d6", width=4)
    x = wide/2
    pen.line([(x - 40, 50), (x - 12, 80), (x + 42, 16)], fill="#00a05a", width=16, joint="curve")
    x += wide + gap
    for sign in (1, -1):
        pen.line([(x - 34, 50 - sign*34), (x + 34, 50 + sign*34)], fill="#d2322d", width=16)
    sheet.save(file, pnginfo=texts, optimize=True)
    other.unlink()


def build(script, title, steps, cables, notes, cover=(1, -.6, 1), front=(.05, -.12, 1), back=(-.05, -.12, -1),
          underside=(.15, 1, .25)):
    """notes: overview paragraphs, each in four languages. guide.qmd is only written next to the generator."""
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("library", type=Path, help="Scratch directory containing ldraw-library.zip")
    cli.add_argument("--output", type=Path, help="Write a fresh build here")
    cli.add_argument("--data-only", action="store_true", help="Skip drawing while editing")
    opts = cli.parse_args()
    scratch = fieldguide.prepare.BUILD = opts.library.resolve()
    root = Path(script).resolve().parent
    folder = (opts.output or root).resolve()
    (folder / "steps").mkdir(exist_ok=True, parents=True)
    prefix = root.name + "-"
    names, colors = fieldguide.library(folder, {str(p[0]).lower() for step in steps for p in step["parts"]}, prefix)

    ldr = [f"0 {title}", "0 Name: model.ldr", "0 Author: Brick Studio",
           "0 // Design: Brick Studio", f"0 // {CREDIT}. See credits.json."]
    info, at = [], 0
    for n, step in enumerate(steps, 1):
        if n > 1:
            ldr.append("0 STEP")
        lines(step["text"])
        ldr.append("0 // " + step["text"][0])
        for part, col, x, y, z, rotation in step["parts"]:
            pid = str(part).lower()
            if col not in colors or col in (16, 24):
                raise ValueError((pid, col))
            nums = " ".join(f"{a:.9f}".rstrip("0").rstrip(".") if a else "0" for a in (x, y, z, *rotation))
            ldr.append(f"1 {col} {nums} {pid}.dat")
        size = len(step["parts"])
        info.append(dict(text=step["text"], first=at + 1, last=at + size, source="[Parts](parts.md)"))
        info[-1] |= {k: step[k] for k in ("unit", "join") if step.get(k)}
        if step.get("second"):
            info[-1]["second"] = step["second"].get("text", RIGHT_WRONG if "wrong" in step["second"] else OTHER)
        at += size
    save(folder / "model.ldr", "\n".join(ldr))
    groups = stages(folder / "model.ldr", empty=True)
    rows = [row for _, new in groups for row in new]
    if [len(new) for _, new in groups] != [len(step["parts"]) for step in steps]:
        raise ValueError("steps")
    views = dict(cover=cover, front=front, back=back, underside=underside)
    dump(folder / "cameras.json", views)
    dump(folder / "steps.json", info)
    dump(folder / "transforms.json", rows)

    out = [f"# {title}", "", f"{CREDIT} · [Parts](parts.md) · [LDraw](model.ldr)", "", "![Complete assembly](cover.png)", "",
           "[Front](front.png) · [Back](back.png) · [Underside](underside.png)", "",
           *fieldguide.captions([f"{a} {b}" for a, b in zip(START, OWN, strict=True)])]
    for n, (step, (_, new)) in enumerate(zip(info, groups, strict=True), 1):
        out += [f"## {n} / {len(steps)}", "", *fieldguide.captions(step["text"])]
        out += [f"- **{qty} ×** {names[pid]} · {colors[color]} · \x60{pid}\x60" for (pid, color), qty in count(new).items()]
        out += ["", f"![{title} · {n}](steps/{n:02}.png)", ""]
        if step.get("second"):
            out += [f"![Second drawing · {n}](steps/{n:02}-detail.png)", ""]
        out += [step["source"], ""]
    out += ["## Credits", "", f"{CREDIT}. Design and drawings by Brick Studio. [LDraw.org](https://library.ldraw.org/) "
            "geometry rendered in colour. [Part authors and notices](credits.json) · "
            "[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)."]
    save(folder / "BUILD.md", "\n".join(out))
    bom = [f"# {title} · {len(rows)} placements", "",
           "One row per part and colour. Count each complete motor, sensor or EV3 unit once. Step 1 or the overview names the cables.", "",
           "| Count | Part | Colour | LDraw | Steps |", "|---:|---|---|---|---|"]
    for (p, c), qty in sorted(count(rows).items()):
        uses = ", ".join(f"{i} × {k}" for i, (_, new) in enumerate(groups, 1) if (k := count(new)[p, c]))
        bom.append(f"| {qty} | {names[p]} | {colors[c]} ({c}) | \x60{p}\x60 | {uses} |")
    save(folder / "parts.md", "\n".join(bom))
    if folder == root:
        save(root / "guide.qmd", page(root, title, cables, notes))

    eyes = json.loads(chosen.read_text("utf8")) if (chosen := root / "views.json").is_file() else {}
    jobs = scenes(Shapes(scratch / "ldraw-library.zip"), steps, rows, [step["first"] - 1 for step in info], eyes)
    jobs += [[view + ".png", eye, rows, 0, [], {}] for view, eye in views.items()]
    # Pictures that have not changed since the last run in this scratch folder are kept.
    done = scratch / (prefix + "plates.json")
    known = json.loads(done.read_text("utf8")) if done.is_file() and folder == root else {}
    code = b"".join(p.read_bytes() for p in (HERE / "ownplates.cjs", HERE.parents[1] / "renderer.cjs"))
    sums = {job[0]: sha256(code + json.dumps([job[:2], *job[2:-1], {k: v for k, v in job[-1].items() if k not in ("known", "ways", "gone", "apart")}]).encode()).hexdigest() for job in jobs}
    todo = [job for job in jobs if known.get(job[0]) != sums[job[0]] or not (folder / job[0]).is_file()]
    dump(scratch / (prefix + "jobs.json"), jobs)
    print(f"{root.name}: {len(groups)} steps, {len(rows)} references, {len(jobs)} plates, {len(todo)} to draw", flush=True)
    if opts.data_only:
        return
    metadata = dict(Source="SOURCES.md", Copyright="Design: Brick Studio. Reconstruction: Brick Studio.",
                    License="LDraw parts: CC BY 2.0 / CC BY 4.0 as specified in credits.json",
                    Description="Independent static drawing with parts from LDraw.org. See SOURCES.md.")
    if folder == root:
        done.unlink(missing_ok=True)
        for old in set((root / "steps").glob("*.png")) - {root / job[0] for job in jobs}:
            old.unlink()
    subprocess.run(["node", str(HERE / "ownplates.cjs"), str(scratch / (prefix + "cad.json")), str(folder)],
                   input=json.dumps([metadata, todo]).encode(), check=True)
    for job in todo:
        if job[-1].get("wrong"):
            side_by_side(folder / job[0])
    if folder == root:
        dump(done, sums)
