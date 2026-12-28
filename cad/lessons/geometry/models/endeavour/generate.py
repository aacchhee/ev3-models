"""Resolve Endeavour's stable IDs and rebuild its EV3Lessons plates and reader data."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE.parent), str(ROOT / "cad")]
import step_plan
import buildsteps as sheets
import prepare
from connections import Library


def guide(book):
    """Convert named camera, wiring and free-slide settings for the lessons renderer."""
    plan, sights = [], {}
    drawing = book["drawing"]
    names = {s["id"] for s in book["steps"]}
    reader = book["reader"]
    if (set(drawing) | set(reader["chapters"]) | {reader["finished"]}) - names:
        raise ValueError("Obsolete drawing or reader reference")
    for step in book["steps"]:
        name = step["id"]
        row = {**step, **drawing.get(name, {})}
        slides = {tuple(ids): seats for ids, *seats in row.pop("slides", [])}
        row["pull"] = []
        for ids, vector in step.get("pull", []):
            if tuple(ids) in slides:
                row.setdefault("slide", []).append([ids, vector, *slides.pop(tuple(ids))])
            else:
                row["pull"].append([ids, vector])
        if slides:
            raise ValueError(f"{name} needs a pull for {list(slides)}")
        if second := row.get("second"):
            sights[sheets.label(row)] = dict(wish=row["eye"], eye=row["eye"], second=second)
        plan.append(row)
    return plan, sights


def documents(book, plan, parts, lines):
    reader = book["reader"]
    front = reader["front"]
    steps, staged = [], []
    build = ["# Endeavour building order by Brick Studio", "",
             "[Source and credits](CREDITS.md) · [Drawing recipe](REBUILD.md)", ""]
    public = ["  chapters:"]
    def quoted(items):
        return "[" + ", ".join(json.dumps(x, ensure_ascii=False) for x in items) + "]"

    for n, row in enumerate(plan, 1):
        name = row["id"]
        if titles := reader["chapters"].get(name):
            build += ["## " + " · ".join(titles), ""]
            public += ["    - title: " + quoted(titles), "      steps:"]
        tray = sheets.tray([parts[k-1] for k in row["refs"]], row.get("cables", {}))
        stem = f"endeavour-step-{n:02}"
        build += [f"### {n} / {len(plan)}", ""]
        for lang, actions in zip(sheets.LANGS, row["text"], strict=True):
            build += [f"**{lang}**", "", *(f"{i}. {t}" for i, t in enumerate(actions, 1)), ""]
        build += [tray.replace(":", " × "), "", f"![{n}](../../../../../studio/guides/lessons/cad-tracked/{stem}.png)", ""]
        public.append(f"        - plate: {stem}")
        if name == reader["finished"]:
            public.append("          page: 1")
        if tray:
            public.append("          tray: " + tray)
        hint = sheets.side(front, row, row["eye"])
        if "only" in row:
            hint.insert(0, "moduleView")
        if second := row.get("second"):
            hint.append(sheets.other(front, row["eye"], second))
        if row.get("off") or row.get("unplug"):
            hint.append("takeOff")
        if n == 1:
            hint += ["added", "rings"]
        captions = ["\n".join(x) for x in row["text"]]
        public += ["          hint: " + " ".join(hint), "          text: " + quoted(captions)]
        # routine.py checks each placement against its physical tray. Collapse
        # captive hubs and button to the corresponding complete LDraw assemblies.
        if n > 1:
            staged.append("0 STEP")
        for key in row["refs"]:
            design = parts[key-1][0]
            if design not in sheets.WITHIN:
                staged.append(lines[key].replace(design+".dat", sheets.WHOLE.get(design, design)+".dat"))
        counts = dict((k, int(v)) for k, v in (pair.split(":") for pair in tray.split()))
        steps.append(dict(text=captions, parts=counts, pictures=[f"steps/{stem}.png"]))
    return {"BUILD.md": "\n".join(build), "public.yml": "\n".join(public)+"\n",
            "staged.ldr": "\n".join(staged)+"\n",
            "reader.json": json.dumps(dict(kit=reader["kit"], steps=steps), ensure_ascii=False, indent=1)+"\n"}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=ROOT / "build/endeavour")
    cli.add_argument("--only", help="one or more comma-separated step IDs or numbers")
    cli.add_argument("--images", action="store_true", help="draw all steps and both covers")
    cli.add_argument("--covers", action="store_true", help="draw both covers")
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    output = args.output.resolve()
    output.mkdir(exist_ok=True, parents=True)
    book, lines, frames = step_plan.load(HERE)
    # buildsteps expects ID minus one. Use a dictionary, never position in a file.
    parts = {k-1: sheets.piece(line) for k, line in lines.items()}
    plan, sights = guide(book)
    docs = documents(book, plan, parts, lines)
    for file, value in docs.items():
        if args.check and file in ("public.yml", "BUILD.md") and (HERE/file).read_text() != value:
            raise ValueError(f"{file} differs from the plan")
        (output/file).write_text(value, encoding="utf8")
    print(f"{len(frames)} frames, {len(parts)} placements")
    if not (args.images or args.only or args.covers):
        return
    import details
    wanted = set(args.only.split(",")) if args.only else set()
    raw = [j for j in sheets.pictures(plan, parts, "endeavour")
           if not wanted or str(j[0]) in wanted or plan[j[0]-1]["id"] in wanted]
    if len(raw) != (len(wanted) or len(plan)):
        cli.error("unknown or duplicate step selection")
    draw_covers = args.covers or (args.images and not args.only)
    prepare.BUILD = output
    library = Library(prepare.source("ldraw-library.zip"))
    designs = {p[0] for j in raw for p in j[3]}
    if draw_covers:
        designs.update(p[0] for p in parts.values())
        designs.add("933c01")
    prepare.geometry(designs, prefix="endeavour-")
    source = output/"endeavour-cad.json"
    details.cable_source(source, book["routes"], parts)
    if args.images or args.only:
        folder = output/"steps"
        folder.mkdir(exist_ok=True)
        jobs = [sheets.pulled(library, job, plan[job[0]-1]) for job in raw]
        # Routing renders the completed robot, including all seven leads.
        exploded = [j for j in jobs if plan[j[0]-1]["id"] != book["reader"]["finished"]]
        if exploded:
            # The main picture shows only the plugs. details.routing adds the cables beside it.
            main_view = [{k: v for k, v in row.items() if k != "routes"} for row in plan]
            sheets.draw(exploded, main_view, parts, sights, {}, library, folder, source)
        details.labels(jobs, plan, library, parts, folder)
        details.routing(raw, plan, folder, source, book["routes"], parts)
        details.sections(jobs, plan, library, parts, folder)
    if draw_covers:
        details.covers(book, parts, source, output)


if __name__ == "__main__":
    main()
