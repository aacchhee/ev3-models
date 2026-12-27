"""Build the model and source indexes from permanent robot folders."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "studio/guides"
URL = "https://github.com/aacchhee/ev3-models"
STATES = {"illustrated": "Illustrated", "incomplete": "Red · incomplete steps",
          "work-in-progress": "Work in progress", "candidate": "Candidate"}


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def illustrated_steps(name, source, guide):
    """Keep the four sets of captions with the numbered, boxed drawings on GitHub."""
    lines = ["# " + name, "", f"[{source['author']}]({source['url']}) · "
             f"[CC BY-NC-SA 4.0]({guide['license']}) · [LDraw](../../ldraw/AUTHORS.md)", ""]
    for credit in guide["credit"]:
        lines.extend([credit, ""])
    for translated in guide["use"][:1]:
        for note in translated:
            lines.extend([note, ""])
    previous = None
    for number, step in enumerate(guide["steps"], 1):
        option = step.get("optional")
        if option and option != previous:
            lines.extend(["## " + " · ".join(guide["extra"][option - 1]), ""])
        previous = option
        lines.extend([f"### {number} / {len(guide['steps'])}", "",
                      f"![{number}](guide/{number}.webp)", ""])
        for lang, caption in zip(("EN", "NB", "RU", "DE"), step["text"], strict=True):
            lines.extend([f"**{lang}**", ""])
            lines.extend(f"{i}. {text}" for i, text in enumerate(caption.splitlines(), 1))
            lines.append("")
    return lines


def documents():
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
        if key in catalogue:
            source = catalogue[key]
            if source != load(folder / "profile.json") or r["api"] != [x["id"] for x in source["profiles"]]:
                raise ValueError("Stale profile " + key)
            ids = ", ".join(f"`{i}`" for i in r["api"])
            credit = f"[{source['author']}]({source['url']})"
            if "youtube" in source:
                credit += f" · [YouTube]({source['youtube']})"
            sources.append(f"| [{name}](../../robots/{key}) | {credit} | {ids} |")
            page += [f"Source · {credit}", "", f"[Python profiles](profile.json) · {ids}",
                     "", f"[Report a problem]({URL}/issues/new?title=%5B{key}%5D%20&body={URL}/tree/main/robots/{key})", ""]
        guide = folder / "guide/model.json"
        if guide.exists():
            data = load(guide)
            if r.get("boxedGuide"):
                if not data.get("boxed"):
                    raise ValueError(f"Expected a parts box on every picture for {key}")
                yield folder / "BUILD.md", illustrated_steps(name, catalogue[key], data)
                page[4:4] = ["[Illustrated building instructions · EN / NB / RU / DE](BUILD.md)", ""]
            page += ["[Step descriptions and parts](guide/model.json)", ""]
            if (folder / "guide/cover.webp").exists():
                page += ["![Model](guide/cover.webp)", ""]
            for i, step in enumerate(data["steps"], 1):
                if not (folder / f"guide/{i}.webp").exists():
                    raise ValueError(f"Missing step {i} for {key}")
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
