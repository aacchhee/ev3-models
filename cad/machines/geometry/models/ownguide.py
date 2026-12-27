"""Guides for our own designs: short steps with arrows, a plain credit, and the reader page guide.qmd.

The shared field guide writes the lists and texts. The step pictures are drawn here, because a unit
that is built on the table needs a picture without the robot, and then goes in as a whole.
"""
from html import escape
import json
from pathlib import Path
import re
import subprocess
import sys

import fieldguide
from pull import Library, pull
from render import stages

CREDIT = "Model inspired by Fllcasts"
LANG = ("en", "nb", "ru", "de")
OWN = ("Our own design, checked in CAD, not built yet.",
       "Vår egen konstruksjon, kontrollert i CAD, ikke bygget ennå.",
       "Наша собственная конструкция. Проверена в САПР, ещё не собрана.",
       "Unsere eigene Konstruktion, im CAD geprüft, noch nicht gebaut.")
START = ("Pale parts are already in place. New parts are pulled out, and green arrows show where they go.",
         "Lyse deler er montert fra før. Nye deler er trukket ut, og grønne piler viser hvor de skal.",
         "Бледные детали уже установлены. Новые детали выдвинуты, зелёные стрелки показывают их место.",
         "Blasse Teile sind schon eingebaut. Neue Teile sind herausgezogen, grüne Pfeile zeigen ihren Platz.")
# Wording of the shared field guide that does not apply to a design of our own.
PLAIN = (("Brick Studio · [Original](SOURCES.md) · [Sources and fit checks](SOURCES.md)", CREDIT),
         (" See [source notes](SOURCES.md) for cables, groups and accessories.", " Cables and batteries are separate."),
         ("0 // Design: Brick Studio - SOURCES.md\n0 // Static reconstruction. See SOURCES.md and credits.json.",
          f"0 // {CREDIT}. See credits.json."),
         ("Original design by Brick Studio. Independent static reconstruction and new drawings by",
          f"{CREDIT}. Design and drawings by"))
STYLE = """\
*{box-sizing:border-box}body{margin:0;background:#f2f5f5;color:#162c35;font:17px/1.45 system-ui,sans-serif}#manual{max-width:1060px;margin:auto;background:#fff;padding:22px clamp(14px,3vw,38px)}
header{border-left:5px solid #00786f;padding-left:16px}h1,h2,h3,figure,p{margin:.4em 0}h1{font-size:1.8rem;line-height:1.1}h2{font-size:1.45rem}h3,.eyebrow{color:#00695f;font-size:.85rem;letter-spacing:.1em;font-weight:700}
nav,.buttons{display:flex;align-items:center;gap:7px;flex-wrap:wrap}nav{position:sticky;top:0;z-index:2;background:#163644;padding:10px;justify-content:space-between;margin:18px 0 10px}
button,select{min-width:46px;min-height:46px;cursor:pointer;border-radius:6px;border:0;background:white;color:#163644;font:600 1rem system-ui;padding:0 9px}
button{background:#b2efde;font-size:1.5rem}button:disabled{opacity:.5}a{color:#00655a}img{display:block;width:100%;height:auto;object-fit:contain;max-height:57vh}figure img{max-height:35vh}
.grid{display:grid;grid-template-columns:minmax(0,2fr) minmax(210px,1fr);gap:18px;align-items:start}.views{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));text-align:center}
.note,figcaption,footer,small{font-size:.9rem;color:#475e65}footer{margin-top:20px;border-top:1px solid #cbd9da;padding:16px 0}ul{list-style:none;padding:0;margin:0}li{border-bottom:1px solid #c9d6d6;padding:9px 0;font-size:.9rem;overflow-wrap:anywhere}li b{font-size:1rem;display:block}aside{background:#f4f7f7;padding:12px}
.how ol{list-style:decimal;padding-left:1.6em;margin:.4em 0}.how li{border:0;padding:2px 0;font-size:1.05rem}
#manual span[lang],#manual ol[lang]{display:none}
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


class Steps(list):
    """The steps of one guide. add() returns the numbers of the new parts, counted from 0 over the whole model."""

    def add(self, eye, text, *groups, show=None, carry=(), beside=(), arrows=(), zoom=0, up=(0, -1, 0), lift=None,
            second=None):
        """groups: (way, rows) of new parts, way is the shift in LDU from the seat to where the part is drawn.
        A third value of True means that no straight way leads there. Then the arrow stands in arrows. It works in carry too.
        show: earlier parts in the picture, all by default. carry: (way, numbers) of earlier parts, such as a
        finished unit, in full colour. beside: the same, but the parts stay pale. arrows: extra ones by hand. zoom: LDU around the coloured parts.
        up: (0, 1, 0) draws the model upside down. lift: (way, numbers) of a finished unit that is set down and
        then fixed with the new parts, so they are drawn at the lifted unit. Its own arrow stands in arrows.
        second: another picture, with its own eye, show, zoom or up. A step without groups moves a finished unit
        (carry) or shows the way of a cable (arrows), or both."""
        first = sum(len(step["parts"]) for step in self)
        parts, moves, bent = [], [], []
        for way, numbers, *free in carry:
            (bent if any(free) else moves).append((list(numbers), way))
        for way, rows, *free in groups:
            (bent if any(free) else moves).append((list(range(first + len(parts), first + len(parts) + len(rows))), way))
            parts += rows
        show = show if show is None or not beside else [*show, *(i for _, numbers in beside for i in numbers)]
        view = dict(eye=eye, show=None if show is None else list(show), moves=moves, beside=[(list(numbers), way) for way, numbers in beside], arrows=arrows, zoom=zoom, up=up, lift=lift, bent=bent)
        step = dict(parts=parts, text=text.split("|"), eye=eye, views=[view])
        if not parts:
            # A finished unit goes in, or a cable is plugged in. The shared field guide wants to see one of the two.
            step["arrows"] = list(arrows) or [way for _, way in moves + bent]
        if second:
            step["views"].append({**view, **second})
            step.update(dict(focus=list(range(first, first + len(parts))), detail_eye=second.get("eye", eye)) if parts
                        else dict(again=second.get("eye", eye)))
        self.append(step)
        return list(range(first, first + len(parts)))

    def aside(self, way, numbers, middle=0):
        """The same as apart(), but for earlier parts in carry."""
        rows = [row for step in self for row in step["parts"]]
        return [((s*way[0], *way[1:]), found) for s in (1, -1) if (found := [i for i in numbers if (rows[i][2] - middle)*s > 0])]


def apart(way, rows, middle=0):
    """Mirrored parts as groups for add(): way for those at x > middle, and the mirrored way for the others."""
    return [((s*way[0], *way[1:]), found) for s in (1, -1) if (found := [row for row in rows if (row[2] - middle)*s > 0])]


def draw(folder, geometry, title, steps, views):
    """Draw every step with its new parts pulled back, and the finished model from four sides."""
    placed = json.loads((folder / "transforms.json").read_text("utf8"))
    library, jobs, first = Library(geometry.parent / "ldraw-library.zip"), [], 0
    for n, step in enumerate(steps, 1):
        last = first + len(step["parts"])
        for view, suffix in zip(step["views"], ("", "-detail")):
            fresh, (way, unit) = set(range(first, last)), view["lift"] or ((0, 0, 0), ())
            bright = sorted({i for numbers, _ in view["moves"] + view["bent"] for i in numbers} | fresh | set(unit))
            pale = [i for i in (range(first) if view["show"] is None else sorted(view["show"])) if i not in bright]
            order, rows, arrows = pale + bright, {}, list(view["arrows"])
            apart_from = [*view["bent"], *([(sorted(fresh | set(unit)), way)] if unit else [])]
            loose = {i for numbers, _ in apart_from for i in numbers}
            for part, shift in [*apart_from, ([i for i in order if i not in loose], (0, 0, 0))]:
                if not part:
                    continue
                try:
                    found, lines = pull(library, [placed[i] for i in part],
                                        [([part.index(i) for i in numbers if i in part], move) for numbers, move in view["moves"] + view["beside"]],
                                        [f"#{i + 1}" for i in part])
                except ValueError as error:
                    raise ValueError(f"{title}, step {n}: {error}") from None
                rows |= {i: [*row[:2], [a + b for a, b in zip(row[2], shift)], row[3]] for i, row in zip(part, found)}
                arrows += [[[a + b for a, b in zip(point, shift)] for point in line] for line in lines]
            jobs.append([f"steps/{n:02}{suffix}.png", view["eye"], [rows[i] for i in order], len(pale), arrows,
                         view["zoom"], view["up"], len(fresh)])
        first = last
    jobs += [[name + ".png", eye, placed, 0, [], 0, [0, -1, 0], 0] for name, eye in views.items()]
    credit = dict(Source="https://library.ldraw.org/", Copyright="Brick Studio. " + CREDIT + ".",
                  License="LDraw parts: CC BY 2.0 / CC BY 4.0 as specified in credits.json", Description=title)
    subprocess.run(["node", str(Path(__file__).with_name("ownplates.cjs")), str(geometry), str(folder)],
                   input=json.dumps([credit, jobs]).encode(), check=True)


def actions(text):
    """The sentences of a step, one line each in the reader."""
    return re.split(r"(?<=[.!?:])\s+(?=[«„\"A-ZÆØÅÄÖÜА-ЯЁ])", text)


def say(*values):
    return "".join(f'<span lang="{k}">{escape(v, quote=False)}</span>' for k, v in zip(LANG, values, strict=True))


def picture(name, alt):
    return (f'<a class="plate" href="{name}" target="_blank" rel="noopener">'
            f'<img src="{name}" alt="{escape(alt)}"></a>')


def page(folder, title, cables, notes, sets):
    """The four-language reader page, from the files that the field guide has just written."""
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
           f" · {kit} · {sets}</p>", *(f"<p>{say(*note)}</p>" for note in notes),
           f'{picture("cover.png", title)}<div class="views">{views}</div></article>']
    for n, (step, (_, new)) in enumerate(zip(steps, stages(folder / "model.ldr", empty=True), strict=True), 1):
        figures = picture(f"steps/{n:02}.png", f"{title} · {n}")
        if step.get("focus") or step.get("again"):
            figures += (f'<figure>{picture(f"steps/{n:02}-detail.png", f"{title} · {n} +")}<figcaption>'
                        f'{say("Second drawing", "Andre tegning", "Второй рисунок", "Zweite Zeichnung")}</figcaption></figure>')
        how = "".join(f'<ol lang="{lang}">' + "".join(f"<li>{escape(line, quote=False)}</li>" for line in actions(text)) + "</ol>"
                      for lang, text in zip(LANG, step["text"], strict=True))
        items = "".join(f'<li data-key="{p}" data-col="{c}" data-qty="{q}"><b>{q} × {p}</b> <small>{names[p, c][1]} · {c}</small>'
                        f"<div>{names[p, c][0]}</div></li>" for (p, c), q in fieldguide.count(new).items())
        add = say("Add", "Legg til", "Добавьте", "Hinzufügen")
        aside = f'<aside><h3>{add} · {len(new)}</h3><ul>{items}</ul></aside>' if new else ""
        out.append(f'<article id="s{n}"><h2>{say(*(f"{word} {n}" for word in ("Step", "Trinn", "Шаг", "Schritt")))}</h2>'
                   f'<div class="how">{how}</div><div class="grid"><div>{figures}</div>'
                   f'{aside}</div></article>')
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
{STYLE}</style><div id="manual" data-lang="en"><header><div class="eyebrow">EV3 · {sets}</div>
<h1>{title}</h1><p class="note">{say(*OWN)}</p></header>
<nav><select aria-label="Language" id="language"><option value="en">English</option><option value="nb">Bokmål</option><option value="ru">Русский</option><option value="de">Deutsch</option></select><div class="buttons"><button type="button" id="prev" aria-label="Previous">←</button>
<select id="jump" aria-label="Step">{options}</select><button type="button" id="next" aria-label="Next">→</button></div></nav>
<div class="note">{say(*(f"{a} {b}" for a, b in zip(START, ("Tap a drawing to enlarge.", "Trykk på bildet for å forstørre.", "Нажмите на рисунок, чтобы увеличить.", "Zum Vergrößern auf die Zeichnung tippen."))))}</div><div aria-live="polite">{"".join(out)}</div>
<footer>{CREDIT} &nbsp; / &nbsp; <a href="model.ldr">LDraw</a> &nbsp; / &nbsp;
<a href="parts.md">{say("Inventory", "Deleliste", "Детали", "Teileliste")}</a> &nbsp; / &nbsp; {kit} &nbsp; / &nbsp; <a href="credits.json">LDraw.org · CC BY 2.0 / 4.0</a>
<br>© Brick Studio · {say("Own drawings", "Egne tegninger", "Собственные рисунки", "Eigene Zeichnungen")}</footer></div><script>
{SCRIPT}</script>
\x60\x60\x60"""


def build(script, title, steps, cables, notes, sets="45544 + 45560", **views):
    """steps: a Steps list. notes: overview paragraphs, each in four languages. guide.qmd is only written next to the generator."""
    fieldguide.INTRO = tuple(f"{a} {b}" for a, b in zip(START, OWN))
    pictures = "--data-only" not in sys.argv
    if pictures:
        sys.argv.append("--data-only")
    fieldguide.build(script, title, "Brick Studio", "SOURCES.md",
                     [{k: v for k, v in step.items() if k != "views"} | {"source": "[Parts](parts.md)"} for step in steps],
                     outline=True, **views)
    root = Path(script).resolve().parent
    target = Path(sys.argv[sys.argv.index("--output") + 1]).resolve() if "--output" in sys.argv else root
    for name in ("BUILD.md", "parts.md", "model.ldr"):
        text = (target / name).read_text("utf8")
        for old, new in PLAIN:
            text = text.replace(old, new)
        fieldguide.save(target / name, text)
    if target == root:
        fieldguide.save(root / "guide.qmd", page(root, title, cables, notes, sets))
    if pictures:
        draw(target, fieldguide.prepare.BUILD / f"{root.name}-cad.json", title, steps,
             json.loads((target / "cameras.json").read_text("utf8")))
