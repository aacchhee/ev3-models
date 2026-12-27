"""Make the repository copy of a stable lesson as usable as the reader."""
from pathlib import Path
import json

import yaml

ROOT = Path(__file__).resolve().parents[4]
GUIDES = ROOT / "studio/guides"
ART = "../../../../../studio/guides/own/parts"
BADGES = Path(__file__).with_name("badges")


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def heading(model, reader):
    profile = load(ROOT / "robots" / model / "profile.json")
    needs = yaml.safe_load((GUIDES / "lessons/needs.yml").read_bytes())[model]
    if isinstance(needs, dict):
        labels = yaml.safe_load((GUIDES / "labels.yml").read_bytes())

        def group(section, rows, lang):
            title = "**" + labels["need-" + section][lang] + "**"
            if len(rows) == 1:
                return title + " · " + rows[0][lang]
            return title + "\n\n" + "\n".join("- " + row[lang] for row in rows)

        needs = ["\n\n".join(group(section, rows, lang) for section, rows in needs.items())
                 for lang in range(4)]
    return [f"# {profile['profiles'][0]['name']}", "",
            f"[{profile['author']}]({profile['url']}) · [CC BY-NC-SA 4.0]({reader['license']}) · "
            "[LDraw](../../../../../ldraw/AUTHORS.md)", "",
            *(item for text in reader["credit"] + needs for item in (text, ""))]


def box(tray, lengths):
    if not tray:
        return []
    pictures, counts = [], []
    for piece in tray.split():
        key, count = piece.split(":")
        number = key.split("-")[0]
        length = lengths[number]
        if not (GUIDES / "own/parts" / f"{key}.webp").is_file():
            raise ValueError(f"Missing illustration for {key}")
        pictures.append(f'<img src="{ART}/{key}.webp" alt="{key}" width="72">')
        badge = {"11145": "<br>25 cm", "11146": "<br>35 cm"}.get(number, "")
        if length:
            if not (BADGES / f"{length}.svg").is_file():
                raise ValueError(f"Missing length badge for {key}")
            badge = f"<br>![{length}](../badges/{length}.svg)"
        counts.append(f"**{count}×**{badge}")
    return ["| " + " | ".join(pictures) + " |", "|" + ":---:|" * len(counts),
            "| " + " | ".join(counts) + " |", ""]


if __name__ == "__main__":
    # Regenerate the shared squares from the reader's LDraw length index.
    BADGES.mkdir(exist_ok=True)
    for number in set(load(GUIDES / "lengths.json").values()) - {None}:
        (BADGES / f"{number}.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 28 28">\n'
            '  <rect x="1" y="1" width="26" height="26" stroke="black" stroke-width="2" fill="white"/>\n'
            '  <text x="14" y="20" fill="#0055bf" text-anchor="middle" font-family="sans-serif" '
            f'font-size="16" font-weight="bold">{number}</text>\n</svg>\n', encoding="utf8")
