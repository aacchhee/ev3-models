"""Build the model and source indexes from permanent robot folders."""
import argparse
from itertools import takewhile
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "studio/guides"
URL = "https://github.com/aacchhee/ev3-models"
STATES = {"illustrated": "Illustrated", "incomplete": "Original guide only",
          "work-in-progress": "Work in progress", "candidate": "Candidate"}


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def illustrated_steps(name, source, guide, *, accessories=False):
    """Keep the four sets of captions with the numbered, boxed drawings on GitHub."""
    terms = "CC BY-SA 4.0" if guide["license"] == "https://creativecommons.org/licenses/by-sa/4.0/" else "CC BY-NC-SA 4.0"
    lines = ["# " + name, "", f"[{source['author']}]({source['url']}) · "
             f"[{terms}]({guide['license']}) · [LDraw](../../ldraw/AUTHORS.md)", ""]
    for credit in guide["credit"]:
        lines.extend([credit, ""])
    if guide.get("lesson") in ("ev3ram-coin-pusher", "ev3ram-table-tennis"):
        lines += ["[All details and battery steps](index.html) · [Alle detaljer og batteribytte](nb.html) · "
                  "[Все детали и замена батарей](ru.html) · [Alle Details und Batteriewechsel](de.html)", "",
                  "Guide redesign and drawings: Andrey Chesnokov", "", "![Overview](guide/cover.webp)", ""]
    for translated in guide["use"][:1]:
        for note in translated:
            lines.extend([note, ""])
    if accessories:
        lines.extend(["[FEED.md](FEED.md)", ""])
    previous = None
    for number, step in enumerate(guide["steps"], 1):
        option = step.get("optional")
        if option and option != previous:
            lines.extend(["## " + " · ".join(guide["extra"][option - 1]), ""])
        previous = option
        lines.extend([f"### {number} / {len(guide['steps'])}", "",
                      f"![{number}](guide/{number}.webp)", ""])
        if accessories:
            for view in range(1, step.get("detail", 0) + 1):
                suffix = str(view) if view > 1 else ""
                lines.extend([f"![{number} · {view}](guide/{number}-d{suffix}.webp)", ""])
        for lang, caption in zip(("EN", "NB", "RU", "DE"), step["text"], strict=True):
            lines.extend([f"**{lang}**", ""])
            lines.extend(f"{i}. {text}" for i, text in enumerate(caption.splitlines(), 1))
            lines.append("")
    return lines


def vehicle_steps(source, guide):
    """Show the same unboxed trays, leads and four captions in the repository."""
    lengths = load(GUIDES / "lengths.json")
    robot = guide["lesson"]
    folder = ROOT / "robots" / robot
    credits = Path(load(folder / "robot.json")["model"]).with_name("CREDITS.md")
    service = load(folder / "battery.json")
    guide = dict(guide, steps=[s for s in guide["steps"] if not s.get("optional")])
    # Every feature is a line of its own in JSON notation, under the name of the robot.
    rows = iter((GUIDES / "lessons/overviews.yml").read_text(encoding="utf8").splitlines())
    features = []
    if robot + ":" in rows:  # Reads on to that line.
        features = [json.loads(row[4:]) for row in takewhile(lambda row: row.startswith("  - "), rows)]
    if len(features) not in (3, 4) or not all(len(row) == 4 and all(row) for row in features):
        raise ValueError("Check overview translations for " + robot)
    # Use the same profile status as the reader, including before review.
    for line in (GUIDES / "status.yml").read_text(encoding="utf8").splitlines():
        if line.startswith("  colour: "):
            colour = line.split(": ", 1)[1]
        elif line.startswith("  text: "):
            reason = line.split(": ", 1)[1]
        elif line.startswith("  models: ") and robot in line.partition("[")[2].partition("]")[0].split(", "):
            mark = {"red": "🔴", "yellow": "🟡", "green": "🟢", "white": "⚪"}[colour]
            reasons = json.loads(reason)
            break
    else:
        raise ValueError("Missing status for " + robot)
    count = sum(int(item.split(":")[1]) for step in guide["steps"] for item in step["parts"].split())
    level = "Easy · Lett · Легко · Leicht" if count <= 85 else "Medium · Middels · Средне · Mittel"
    # Boxed designs use the same work allowance for meshing gears as levels.cjs.
    if guide.get("boxed"):
        gears = {"10928", "3647", "94925", "32269", "32270", "18575", "3648", "32198", "32498",
                 "3649", "32072", "4716", "27938", "62821", "65413", "65414", "48168", "48452"}
        geared = any(key.split("-")[0] in gears for step in guide["steps"] for key in step["parts"].split())
        work = count + 25 * geared
        level = ("Easy · Lett · Легко · Leicht" if work <= 85 else "Medium · Middels · Средне · Mittel"
                 if work <= 140 else "Hard · Krevende · Сложно · Schwer")
    quantity = 2 if guide["kit"] == "2 × 45544" else 1
    kit = "45544" if quantity == 2 else guide["kit"]
    lines = ["# " + guide["name"], "", "## 0 · Overview · Oversikt · Обзор · Überblick", "",
             "![EV3](guide/cover.webp)", "", f"**{level}** · {len(guide['steps'])} steps", "",
             f"{quantity} × LEGO MINDSTORMS Education EV3 · {kit} · "
             "No extra parts · Ingen ekstra deler · Дополнительные детали не нужны · Keine Zusatzteile", "",
             f"[Fllcasts]({source['url']}) · [CC BY-SA 4.0]({guide['license']}) · "
             f"[LDraw](../../ldraw/AUTHORS.md) · [Credits](../../{credits.as_posix()})", ""]
    if robot == "low-tower-crane":
        lines[8] = f"{quantity} × LEGO MINDSTORMS Education EV3 · {kit}"
        lines.extend(["[Cup and support · Kopp og støtte · Стакан и опора · Becher und Stütze](PYTHON.md)",
                      "", "![73](lift.svg)", ""])
    languages = ("EN", "NB", "RU", "DE")
    labels = (GUIDES / "labels.yml").read_text(encoding="utf8").splitlines()
    wire_key = json.loads(next(row.split(": ", 1)[1] for row in labels if row.startswith("leadPaths: ")))
    features_title = ("What it can do", "Dette kan den", "Что умеет робот", "Das kann er")
    for i, lang in enumerate(languages):
        lines.extend([f"{mark} **{lang}** · {reasons[i]}", "", f"**{features_title[i]}**", ""])
        lines.extend([f"{guide['summary'][i]}", ""])
        lines.extend("- " + feature[i] for feature in features)
        lines.extend(["", service["power"][i], ""])
        lines.extend(note[i] + "\n" for note in guide["use"])
    lines.extend(["## 1 · Build · Bygg · Сборка · Bauen", ""])
    for number, step in enumerate(guide["steps"], 1):
        lines.extend([f"### {number} / {len(guide['steps'])}", ""])
        if step["parts"]:
            lines.append("<table><tr>")
        for entry in step["parts"].split():
            key, count = entry.split(":")
            part = key.split("-")[0]
            length = lengths.get(part)
            badge = f'<br><img width="28" alt="{length}" src="../../studio/guides/length-{length}.svg">' if length else ""
            label = {"11145": "25 cm", "11146": "35 cm"}.get(part, part)
            lines.append(f'<td align="center"><img alt="{part}" width="88" '
                         f'src="../../studio/guides/own/parts/{key}.webp"><br>'
                         f'<strong>{count}×</strong>{badge}<br>{label}</td>')
        if step["parts"]:
            lines.append("</tr></table>")
        lines.extend(["", f"![{number}](guide/{number}.webp)", ""])
        for lang, caption, key in zip(languages, step["text"], wire_key, strict=True):
            lines.extend([f"**{lang}**", ""])
            lines.extend(f"{i}. {text}" for i, text in enumerate(caption.splitlines(), 1))
            lines.append("")
            if number in guide["leadSteps"]:
                lines.extend([key, ""])
    lines.extend(["## 2 · Change the batteries · Bytt batterier · Замена батарей · Batterien wechseln", ""])
    for number, step in enumerate(service["steps"], 1):
        lines.extend([f"### 2.{number}", ""])
        if step.get("image"):
            lines.extend([f"![2.{number}]({step['image']})", ""])
        for lang, caption in zip(languages, step["text"], strict=True):
            lines.extend([f"**{lang}**", ""])
            lines.extend(f"{i}. {text}" for i, text in enumerate(caption.splitlines(), 1))
            lines.append("")
    if robot == "geared-mantis":
        lines.extend(["Guide redesign and drawings: Andrey Chesnokov", "",
                      "Ny veiledning og tegninger: Andrey Chesnokov", "",
                      "Переработка инструкции и рисунки: Andrey Chesnokov", "",
                      "Überarbeitung der Anleitung und Zeichnungen: Andrey Chesnokov", ""])
    for credit in guide["credit"]:
        lines.extend([credit, ""])
    return lines


def documents():
    for size in sorted(filter(None, set(load(GUIDES / "lengths.json").values()))):
        yield GUIDES / f"length-{size}.svg", [
            '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">',
            '<rect x="1" y="1" width="30" height="30" fill="white" stroke="black" stroke-width="2"/>',
            '<text x="16" y="22" text-anchor="middle" font-family="sans-serif" font-size="17" '
            f'font-weight="bold" fill="#0657cc">{size}</text></svg>', ""]
    catalogue = {r["id"]: r for r in load(GUIDES / "catalogue.json")}
    records = {p.parent.name: load(p) for p in sorted((ROOT / "robots").glob("*/robot.json"))}
    wip = load(ROOT / "work-in-progress.json")
    links = load(ROOT / "proprietary/links.json")
    external = {r["id"] for r in links}
    if len(external) != len(links) or external.intersection(set(records) | set(wip)):
        raise ValueError("Repeated proprietary ID")
    if any(not r[k].startswith("https://") for r in links for k in ("url", "education") if k in r):
        raise ValueError("Use HTTPS for external references")
    if set(catalogue) != {key for key, r in records.items() if r.get("api")} or set(wip) & catalogue.keys():
        raise ValueError("Check catalogue membership against the robot records")
    drafts = {key: r["name"] for key, r in records.items() if r["guide"] == "work-in-progress"}
    if drafts and drafts != wip:
        raise ValueError("Check work-in-progress links")
    sources = ["# Sources and Python profiles", "", "[Editing instructions](../../STEP-PLANS.md)", "",
               "| Robot | Designer and source | Profile IDs |", "|---|---|---|"]
    index = ["# Model inventory", "", "See the [step plan standard](STEP-PLANS.md), [guide rules](BUILDING-GUIDE-RULES.md) and "
             "[source credits](studio/guides/INVENTORY.md). A drawing alone cannot confirm a physical build.", "",
             "| Robot | Instructions | CAD |", "|---|---|---|"]
    for key, r in sorted(records.items(), key=lambda item: item[1]["name"].casefold()):
        folder = ROOT / "robots" / key
        name, state = r["name"].replace("|", "·"), STATES[r["guide"]]
        page = ["# " + name, "", state, ""]
        if (folder / "GUIDE.md").is_file():
            page += ["[Building guide](GUIDE.md) · [Norsk bokmål](GUIDE.nb.md) · "
                     "[Русский](GUIDE.ru.md) · [Deutsch](GUIDE.de.md)", ""]
        model = r.get("model")
        if model:
            path = ROOT / model
            if not path.is_file():
                raise ValueError("Missing " + model)
            page += [f"[LDraw model](../../{model})", ""]
            if (path.parent / "plan.json").is_file():
                page += [f"[Step plan](../../{path.parent.relative_to(ROOT)}/plan.json) · "
                         "[Editing instructions](../../STEP-PLANS.md)", ""]
            if (path.parent / "BUILD.md").is_file():
                page += [f"[Build notes](../../{path.parent.relative_to(ROOT)}/BUILD.md)", ""]
        if (folder / "PARTS.md").is_file():
            page += ["[Parts and cables](PARTS.md)", ""]
        if (folder / "PYTHON.md").is_file():
            page += ["[Python example, simulation and changing ports](PYTHON.md)", ""]
        if key in catalogue:
            source = catalogue[key]
            if source != load(folder / "profile.json") or r["api"] != [x["id"] for x in source["profiles"]]:
                raise ValueError("Stale profile " + key)
            ids = ", ".join(f"`{i}`" for i in r["api"])
            credit = f"[{source['author']}]({source['url']})"
            if "youtube" in source:
                credit += f" · [YouTube]({source['youtube']})"
            if r.get("inspiration"):
                credit = f"Brick Studio · [Fllcasts]({source['url']})"
            sources.append(f"| [{name}](../../robots/{key}) | {credit} | {ids} |")
            page += [f"Source · {credit}", "", f"[Python profiles](profile.json) · {ids}",
                     "", f"[Report a problem]({URL}/issues/new?title=%5B{key}%5D%20&body={URL}/tree/main/robots/{key})", ""]
        if (folder / "patterns.py").is_file() and (folder / "PATTERNS.md").is_file():
            page += ["[Pattern controls](PATTERNS.md) · [Brick Studio program](patterns.py)", ""]
        guide = folder / "guide/model.json"
        if guide.exists():
            data = load(guide)
            if r.get("inspiration"):
                yield folder / "BUILD.md", vehicle_steps(catalogue[key], data)
                page[4:4] = ["[Illustrated building instructions · EN / NB / RU / DE](BUILD.md)", ""]
            if r.get("boxedGuide"):
                if not data.get("boxed"):
                    raise ValueError(f"Expected a parts box on every picture for {key}")
                files = []
                if (folder / "patterns.py").is_file():  # The last steps send the reader to this file.
                    files = ["**Model files · Modellfiler · Файлы модели · Modelldateien** · "
                             "[patterns.py](patterns.py) · [PATTERNS.md](PATTERNS.md)", ""]
                yield folder / "BUILD.md", illustrated_steps(
                    name, catalogue[key], data, accessories=r.get("feedGuide", False)) + files
                page[4:4] = ["[Illustrated building instructions · EN / NB / RU / DE](BUILD.md)", ""]
                if model and "/by-nc-sa/" in data.get("license", "") and (credits := (ROOT / model).with_name("CREDITS.md")).is_file():
                    page += [f"Design, CAD, drawings and captions · {data['designer']} · [CC BY-NC-SA 4.0]({data['license']}) · "
                             f"[Credits and changes](../../{credits.relative_to(ROOT)})", "",
                             "This is the designer's licence. The GPL of this repository covers only the programs.", ""]
            page += ["[Step descriptions and parts](guide/model.json)", ""]
            if (folder / "guide/cover.webp").exists():
                page += ["![Model](guide/cover.webp)", ""]
            for i, step in enumerate(data["steps"], 1):
                if not (folder / f"guide/{i}.webp").exists():
                    raise ValueError(f"Missing step {i} for {key}")
                if data.get("leadSteps") and step.get("optional"):
                    if not data["steps"][i-2].get("optional"):
                        page += ["", "## " + " · ".join(data["extra"][0]), ""]
                        start = i
                    page += [f"[2.{i - start + 1}](guide/{i}.webp)"]
                else:
                    page += [f"[Step {i}](guide/{i}.webp)"]
            page += [""]
        elif key in wip:
            raise ValueError("Missing draft guide " + key)
        cad = f"[LDraw]({model})" if model else "—"
        index.append(f"| [{name}](robots/{key}) | {state} | {cad} |")
        yield folder / "README.md", page
    index += ["", f"[Work in progress]({URL}/tree/development/robots) · "
              "[More proprietary robots](https://aacchhee.github.io/brickstudio/editor/proprietary.html)", ""]
    yield ROOT / "MODEL-INVENTORY.md", index
    yield GUIDES / "INVENTORY.md", sources + [""]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    for path, lines in documents():
        content = "\n".join(lines)
        if check:
            if not path.is_file() or path.read_text(encoding="utf8") != content:
                raise SystemExit(f"Regenerate {path.relative_to(ROOT)} with python tools/inventory.py")
        else:
            path.write_text(content, encoding="utf8")
