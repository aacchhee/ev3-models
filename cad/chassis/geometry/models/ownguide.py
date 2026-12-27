"""Guides for our own designs: the shared field guide with a plain credit, and the reader page guide.qmd.

An assemble.py lists every part once (PARTS, see parts) and then the steps, which name parts by these numbers.
"""
from html import escape
import json
from pathlib import Path
import re
import sys

from assembly import basis
import fieldguide
from render import stages

CREDIT = "Model inspired by Fllcasts"
LANG = ("en", "nb", "ru", "de")
OWN = ("Our own design, checked in CAD, not built yet.",
       "Vår egen konstruksjon, kontrollert i CAD, ikke bygget ennå.",
       "Наша собственная конструкция. Проверена в САПР, ещё не собрана.",
       "Unsere eigene Konstruktion, im CAD geprüft, noch nicht gebaut.")
START = ("Pale parts are already fitted. New parts are in full colour, and green arrows show where they go in.",
         "Bleke deler er montert fra før. Nye deler har full farge, og grønne piler viser hvor de skal inn.",
         "Бледные детали уже установлены. Новые детали показаны в полном цвете, зелёные стрелки показывают, куда их вставить.",
         "Blasse Teile sind schon eingebaut. Neue Teile sind farbig, grüne Pfeile zeigen, wohin sie gehören.")
BEFORE = ("Before you start", "Før du begynner", "Перед началом", "Bevor du anfängst")
SENTENCE = re.compile(r"(?<=[.!?]) +(?=[A-ZÆØÅÉÄÖÜА-ЯЁ0-9])")
# Wording of the shared field guide that does not apply to a design of our own.
# Nothing that the reader can open leads to SOURCES.md, because that file names the page that inspired us.
PLAIN = (("Brick Studio · [Original](SOURCES.md) · [Sources and fit checks](SOURCES.md)", CREDIT),
         ("See [source notes](SOURCES.md) for cables, groups and accessories.", "Step 1 names the cables."),
         ("0 // Design: Brick Studio - SOURCES.md", "0 // Design: Brick Studio"),
         ("0 // Static reconstruction. See SOURCES.md and credits.json.", f"0 // {CREDIT}. See credits.json."),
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
ol.how{margin:.4em 0;padding-left:1.6em;font-size:1.1rem}ol.how li{border:0;padding:3px 0;font-size:1em}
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


def parts(table):
    """Rows of "number part colour x y z rotation". rotation is a code for assembly.basis or nine numbers."""
    rows = {}
    for n, line in enumerate(table.strip().splitlines(), 1):
        number, pid, colour, x, y, z, *turn = line.split()
        if int(number) != n:
            raise ValueError(line)
        rows[n] = (pid, int(colour), float(x), float(y), float(z),
                   basis(turn[0]) if len(turn) == 1 else tuple(map(float, turn)))
    return rows


def step(rows, first, last, eye, en, nb, ru, de, **keys):
    """A step with the new parts first to last. last < first means no new parts. More keys: see fieldguide.build."""
    return dict(keys, parts=[rows[i] for i in range(first, last+1)], eye=eye, text=[en, nb, ru, de])


def say(*values):
    return "".join(f'<span lang="{k}">{escape(v, quote=False)}</span>' for k, v in zip(LANG, values, strict=True))


def actions(values):
    """One numbered line per sentence."""
    return "".join(f'<ol class="how" lang="{k}">'+"".join(f"<li>{escape(line, quote=False)}</li>" for line in SENTENCE.split(v))+"</ol>"
                   for k, v in zip(LANG, values, strict=True))


def picture(name, alt):
    return (f'<a class="plate" href="{name}" target="_blank" rel="noopener">'
            f'<img src="{name}" alt="{escape(alt)}"></a>')


def page(folder, title, cables, notes):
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
           f" · {kit} · 45544 + 45560</p>", f"<h3>{say(*BEFORE)}</h3><ul>", *(f"<li>{say(*note)}</li>" for note in notes), "</ul>",
           f'{picture("cover.png", title)}<div class="views">{views}</div></article>']
    for n, (step, (_, new)) in enumerate(zip(steps, stages(folder / "model.ldr", empty=True), strict=True), 1):
        figures = picture(f"steps/{n:02}.png", f"{title} · {n}")
        if step.get("again"):
            figures += (f'<figure>{picture(f"steps/{n:02}-detail.png", f"{title} · {n} +")}<figcaption>'
                        f'{say("The same step from another side", "Samme trinn fra en annen side", "Тот же шаг с другой стороны", "Derselbe Schritt von einer anderen Seite")}'
                        "</figcaption></figure>")
        elif step.get("focus"):
            figures += (f'<figure>{picture(f"steps/{n:02}-detail.png", f"{title} · {n} +")}<figcaption>'
                        f'{say("Detail · selected parts", "Detalj · utvalgte deler", "Крупный план · выбранные детали", "Detail · ausgewählte Teile")}'
                        "</figcaption></figure>")
        items = "".join(f'<li data-key="{p}" data-col="{c}" data-qty="{q}"><b>{q} × {p}</b> <small>{names[p, c][1]} · {c}</small>'
                        f"<div>{names[p, c][0]}</div></li>" for (p, c), q in fieldguide.count(new).items())
        out.append(f'<article id="s{n}"><h2>{say(*(f"{word} {n}" for word in ("Step", "Trinn", "Шаг", "Schritt")))}</h2>'
                   f'{actions(step["text"])}<div class="grid"><div>{figures}</div>'
                   +(f'<aside><h3>{say("Add", "Legg til", "Добавьте", "Hinzufügen")} · {len(new)}</h3><ul>{items}</ul></aside>' if new else "<div></div>")
                   +"</div></article>")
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
<div class="note">{say("Pale parts are already fitted. Tap a drawing to enlarge.", "Lyse deler er montert. Trykk på bildet for å forstørre.", "Бледные детали уже установлены. Нажмите на рисунок, чтобы увеличить.", "Blasse Teile sind schon eingebaut. Zum Vergrößern auf die Zeichnung tippen.")}</div><div aria-live="polite">{"".join(out)}</div>
<footer>{CREDIT} &nbsp; / &nbsp; <a href="model.ldr">LDraw</a> &nbsp; / &nbsp;
<a href="parts.md">{say("Inventory", "Deleliste", "Детали", "Teileliste")}</a> &nbsp; / &nbsp; {kit} &nbsp; / &nbsp; <a href="credits.json">LDraw.org · CC BY 2.0 / 4.0</a>
<br>© Brick Studio · {say("Own drawings", "Egne tegninger", "Собственные рисунки", "Eigene Zeichnungen")}</footer></div><script>
{SCRIPT}</script>
\x60\x60\x60"""


def build(script, title, steps, cables, notes, **views):
    """notes: overview paragraphs, each in four languages. guide.qmd is only written next to the generator."""
    fieldguide.INTRO = tuple(" ".join(part) for part in zip(START, OWN, *notes, strict=True))
    for n, step in enumerate(steps, 1):
        step["source"] = "[Parts](parts.md)"
        if len({len(SENTENCE.split(text)) for text in step["text"]}) != 1:
            raise ValueError((n, "number of sentences differs", step["text"]))
    fieldguide.build(script, title, "Brick Studio", "SOURCES.md", steps, outline=True, width=900, **views)
    root = Path(script).resolve().parent
    target = Path(sys.argv[sys.argv.index("--output") + 1]) if "--output" in sys.argv else root
    for name in ("BUILD.md", "parts.md", "model.ldr"):
        text = (target / name).read_text("utf8")
        for old, new in PLAIN:
            text = text.replace(old, new)
        fieldguide.save(target / name, text)
    if target == root:
        fieldguide.save(root / "guide.qmd", page(root, title, cables, notes))
