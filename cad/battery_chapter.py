"""Append the service chapter without counting the same parts a second time."""
import json
from pathlib import Path
import shutil


def append_service(guide, folder, output=None, *, check=False):
    """Build the reader from the CAD steps plus illustrated service actions."""
    if not guide.get("leadSteps"):
        return guide
    data = json.loads((folder / "battery.json").read_text(encoding="utf8"))
    pages = list(guide["steps"])
    for step in data["steps"]:
        image = Path(step["image"])
        if len(image.parts) != 2 or image.parts[0] not in ("guide", "battery") or image.suffix != ".webp":
            raise ValueError(f"Expected a local service illustration, got {image}")
        source = folder / image
        if not source.is_file() or not source.stat().st_size:
            raise ValueError(f"Missing {source}")
        pages.append({"parts": "", "text": step["text"], "optional": 1})
        name = f"{len(pages)}.webp"
        if check and source.read_bytes() != (folder / "guide" / name).read_bytes():
            raise ValueError(f"Stale service picture {name}")
        if output is not None and not check:
            output.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(source, output / name)
    title = ["Change the batteries", "Bytt batterier", "Замена батарей", "Batterien wechseln"]
    return dict(guide, power=data["power"], extra=[title], steps=pages)
