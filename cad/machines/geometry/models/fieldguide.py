"""Compile static, independently numbered guides from local placements and the pinned LDraw archive."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

from render import stages

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]
import prepare
from pull import Library, pull

LANG = ("EN", "NB", "RU", "DE")
INTRO = (
    "Start with loose parts. Pale pieces are already in place. Detail views show selected pieces only. Check the proposed joints before closing the frame. No physical test.",
    "Begynn med løse deler. Lyse deler er allerede montert. Detaljbilder viser utvalgte deler. Kontroller de foreslåtte festene før du lukker rammen. Ikke fysisk testet.",
    "Начните с отдельных деталей. Уже установленные детали показаны бледнее. На крупных планах видны только выбранные детали. Проверьте предложенные крепления, прежде чем закрывать раму. Физических испытаний не было.",
    "Beginne mit losen Teilen. Bereits eingebaute Teile sind blass. Detailbilder zeigen nur ausgewählte Teile. Prüfe die vorgeschlagenen Verbindungen vor dem Schließen des Rahmens. Kein Praxistest.",
)
LICENCES = {"2.0": "https://creativecommons.org/licenses/by/2.0/",
            "4.0": "https://creativecommons.org/licenses/by/4.0/"}


def save(path, data):
    path.write_text(data.rstrip() + "\n", encoding="utf8", newline="\n")


def dump(path, value):
    save(path, json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))


def library(folder, ids, prefix):
    prepare.geometry(ids, prefix=prefix)
    authors = json.loads((prepare.BUILD / (prefix + "cad-credits.json")).read_text("utf8"))
    names = {}
    refs = json.loads((prepare.BUILD / (prefix + "cad.json")).read_text("utf8"))
    credit = {}
    with ZipFile(prepare.BUILD / "ldraw-library.zip") as archive:
        index = {name.lower(): name for name in archive.namelist()}
        config = archive.read(index["ldraw/ldconfig.ldr"]).decode("utf8", "replace")
        colors = {int(code): label.replace("_", " ") for label, code in
                  re.findall(r"!COLOUR\s+(\S+)\s+CODE\s+(\d+)", config)}
        for name in sorted(refs):
            key = next(index[p + name] for p in ("ldraw/parts/", "ldraw/p/") if p + name in index)
            hdr = archive.read(key).decode("utf8", "replace").splitlines()
            notice = next((s[11:] for s in hdr if s.startswith("0 !LICENSE ")), "")
            if "CC BY" not in notice or not any(k in notice for k in LICENCES):
                raise ValueError((key, notice))
            credit.setdefault(notice, []).append(name)
            names[name[:-4]] = " ".join(hdr[0][2:].lstrip("~_=").split()).replace("|", "/")
    dump(folder / "credits.json", dict(library="https://library.ldraw.org/", licenses=LICENCES,
                                        notices=credit, authors=authors))
    return names, colors


def count(rows):
    return Counter((p, c) for p, c, *_ in rows)


def captions(values):
    if len(values) != 4 or any(not isinstance(s, str) or not s.strip() for s in values):
        raise ValueError(values)
    return [f"**{lang}** · {value}\n" for lang, value in zip(LANG, values, strict=True)]


def build(script, title, by, source_url, steps, cover=(1, -.6, 1), front=(.05, -.12, 1),
          back=(-.05, -.12, -1), underside=(.15, 1, .25), outline=False, width=0):
    """Write the guide. width is the least width of a step picture in pixels.

    A step may have no parts when it moves a finished unit (move) or shows the way of a cable (arrows).
    These keys use the part numbers of model.ldr, from 1:
    show: the parts in the picture, for a unit built on the table. The new parts always show.
    move: [(numbers, way)], like pull, also for parts of earlier steps. They get their full colour back.
    apart: [(numbers, way)], draw loose halves further apart. No arrows, no colour.
    zoom: frame the coloured parts and arrows with this many LDU around them.
    drop: arrows that hide behind an equal one in the picture, counted from 1, are left out.
    again: a second camera for the same picture.
    """
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("library", type=Path, help="Scratch directory containing ldraw-library.zip")
    cli.add_argument("--output", type=Path, help="Write a fresh build here")
    cli.add_argument("--data-only", action="store_true", help="Skip drawing while editing")
    opts = cli.parse_args()
    prepare.BUILD = opts.library.resolve()
    root = Path(script).resolve().parent
    folder = (opts.output or root).resolve()
    (folder / "steps").mkdir(exist_ok=True, parents=True)
    prefix = root.name + "-"
    ids = {str(row[0]).lower().removesuffix(".dat") for step in steps for row in step["parts"]}
    names, colors = library(folder, ids, prefix)
    ldr = [f"0 {title}", "0 Name: model.ldr", "0 Author: Brick Studio",
           f"0 // Design: {by} - {source_url}", "0 // Static reconstruction. See SOURCES.md and credits.json."]
    for n, step in enumerate(steps, 1):
        if n > 1:
            ldr.append("0 STEP")
        if not step["source"].strip() or not (step["parts"] or step.get("move") or step.get("arrows")):
            raise ValueError(n)
        ldr.append("0 // " + step["text"][0])
        for part, col, x, y, z, rotation in step["parts"]:
            pid = str(part).lower().removesuffix(".dat")
            if col not in colors or col in (16, 24):
                raise ValueError((pid, col))
            nums = " ".join(f"{a:.9f}".rstrip("0").rstrip(".") if a else "0" for a in (x, y, z, *rotation))
            ldr.append(f"1 {col} {nums} {pid}.dat")
    save(folder / "model.ldr", "\n".join(ldr))
    groups = stages(folder / "model.ldr", empty=True)
    views = dict(cover=cover, front=front, back=back, underside=underside)
    dump(folder / "cameras.json", views)
    rows, jobs, data = [], [], []
    lines = [f"# {title}", "", f"{by} · [Original]({source_url}) · [Sources and fit checks](SOURCES.md) · "
             "[Parts](parts.md) · [LDraw](model.ldr)", "", "![Complete assembly](cover.png)", "",
             "[Front](front.png) · [Back](back.png) · [Underside](underside.png)", "", *captions(INTRO)]

    joints = Library(prepare.BUILD / "ldraw-library.zip") if any(
        step.get("pull") or step.get("move") for step in steps) else None

    def plate(filename, eye, indices, start, size, step=None):
        if len(eye) != 3 or not math.isfinite(math.hypot(*eye)) or not (eye[0] or eye[2]):
            raise ValueError(eye)
        step = step or {}
        # A step names its own parts from 1 in pull, any part from 1 in move. They move out along their way in.
        moves = [([start+i-1 for i in ids], way) for ids, way in step.get("pull", ())]
        moves += [([i-1 for i in ids], way) for ids, way in step.get("move", ())]
        fresh = {i for ids, _ in moves for i in ids} | set(range(start, len(rows)))
        indices = sorted(set(indices), key=lambda i: (i in fresh, i))
        if not indices or min(indices) < 0 or max(indices) >= len(rows) or not (step or fresh & set(indices)):
            raise ValueError((filename, indices))
        shown, arrows = [rows[i] for i in indices], list(step.get("arrows", ()))
        for ids, way in step.get("apart", ()):
            for i in {i-1 for i in ids} & set(indices):
                part, color, position, matrix = shown[indices.index(i)]
                shown[indices.index(i)] = [part, color, [a+b for a, b in zip(position, way)], matrix]
        if any(any(way) for _, way in moves):
            shown, found = pull(joints, shown, [([indices.index(i) for i in ids], way) for ids, way in moves],
                                [f"#{i+1}" for i in indices])
            arrows = found+arrows
        arrows = [line for i, line in enumerate(arrows, 1) if i not in step.get("drop", ())]
        job = [filename, eye, shown, sum(i not in fresh for i in indices), size, arrows]
        if step and (width or step.get("zoom")):
            job.append(dict(zoom=step.get("zoom", 0), width=width))
        jobs.append(job)

    for n, (step, (_, new)) in enumerate(zip(steps, groups, strict=True), 1):
        if len(new) != len(step["parts"]):
            raise ValueError(n)
        old = len(rows)
        rows.extend(new)
        info = {k: v for k, v in step.items() if k not in ("parts", "pull", "move", "apart", "arrows", "drop", "zoom", "show")}
        data.append(dict(info, first=old + 1, last=len(rows)))
        filename = f"steps/{n:02}.png"
        shown = [i-1 for i in step["show"]]+list(range(old, len(rows))) if step.get("show") else range(len(rows))
        plate(filename, step["eye"], shown, old, 960, step)
        lines += [f"## {n} / {len(steps)}", "", *captions(step["text"])]
        for (pid, color), qty in count(new).items():
            lines.append(f"- **{qty} ×** {names[pid]} · {colors[color]} · \x60{pid}\x60")
        lines += ["", f"![{title} · {n}]({filename})", ""]
        if step.get("focus") or step.get("again"):
            detail = f"steps/{n:02}-detail.png"
            if step.get("again"):
                plate(detail, step["again"], shown, old, 960, step)
            else:
                plate(detail, step.get("detail_eye", step["eye"]), step["focus"], old, 760)
            lines += [f"![Detail · {n}]({detail})", ""]
        lines += [step["source"], ""]
    for view, eye in views.items():
        plate(view + ".png", eye, range(len(rows)), 0, 1160)
    dump(folder / "steps.json", data)
    dump(folder / "transforms.json", rows)
    bom = [f"# {title} · {len(rows)} placements", "",
           "One row per part and colour. Count each complete motor, sensor or EV3 unit once. "
           "See [source notes](SOURCES.md) for cables, groups and accessories.", "",
           "| Count | Part | Colour | LDraw | Steps |", "|---:|---|---|---|---|"]
    for (p, c), qty in sorted(count(rows).items()):
        uses = ", ".join(f"{i} × {k}" for i, (_, grp) in enumerate(groups, 1) if (k := count(grp)[p, c]))
        bom.append(f"| {qty} | {names[p]} | {colors[c]} ({c}) | \x60{p}\x60 | {uses} |")
    save(folder / "parts.md", "\n".join(bom))
    lines += ["## Credits", "", f"Original design by {by}. Independent static reconstruction and new drawings by "
              "Brick Studio. [LDraw.org](https://library.ldraw.org/) geometry rendered in colour with "
              "assembly highlights. [Part authors and notices](credits.json) · "
              "[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) · "
              "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)."]
    save(folder / "BUILD.md", "\n".join(lines))
    print(f"{root.name}: {len(groups)} steps, {len(rows)} references, {len(jobs)} plates", flush=True)
    if opts.data_only:
        return
    metadata = dict(Source=source_url, Copyright=f"Design: {by}. Reconstruction: Brick Studio.",
                    License="LDraw parts: CC BY 2.0 / CC BY 4.0 as specified in credits.json",
                    Description="Independent static drawing with parts from LDraw.org. See SOURCES.md.")
    subprocess.run(["node", str(HERE / "fieldplates.cjs"), str(prepare.BUILD / (prefix + "cad.json")), str(folder)],
                   input=json.dumps([metadata, jobs, outline]).encode(), check=True)
    for name, *_ in jobs:
        image = (folder / name).read_bytes()
        if not image.startswith(b"\x89PNG") or b"Source\0" + source_url.encode() not in image:
            raise ValueError(name)
