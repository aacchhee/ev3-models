"""Render the model with the 31313 tools and preserve the editable LDraw source."""
import argparse
import json
import math
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[3])]
import bonus
import cables
import step_plan


class GuitarLeads(cables.Leads):
    def picture(self, *args, **kwargs):
        found = super().picture(*args, **kwargs)
        for port, row, *_ in found:
            row[1] = {"1": 4, "4": 14, "D": 1}[port]
        return found


def elastic():
    """Wrap the stretched ring around the stems, behind the two balls."""
    import numpy as np

    _, parts, _ = step_plan.load(HERE)

    def placement(i):
        values = np.array(parts[i].split()[2:14], dtype=float)
        return values[:3], values[3:].reshape(3, 3)

    origin, basis = placement(247)
    upper = placement(69)[0] + [5, 0, 0]
    lower = placement(65)[0] + [3, 0, 0]
    # The wrap at each shoulder stays in its plane. The straight sections
    # run slightly sideways to reach the second ball pin.
    shaft = np.array([1, 0, 0])
    across = np.cross(shaft, lower - upper)
    across /= np.linalg.norm(across)
    down = np.cross(across, shaft)
    rings = []
    for centre, start in [(upper, math.pi), (lower, 0)]:
        for k in range(17):
            a = start + k * math.pi / 16
            radial = math.cos(a) * across + math.sin(a) * down
            ring = []
            for j in range(10):
                b = j * math.pi / 5
                p = centre + (6.4 + 1.3 * math.cos(b)) * radial + 1.3 * math.sin(b) * shaft
                ring.append(basis.T @ (p - origin))
            rings.append(ring)
    for j, end in enumerate(rings):
        start = rings[j - 1]
        for i in range(len(start)):
            corners = [start[i - 1], start[i], end[i], end[i - 1]]
            yield "4 16 " + " ".join(f"{v:.4f}" for q in corners for v in q)


def draw(options):
    _, parts, frames = step_plan.load(HERE)
    name = HERE.name
    # Stage the generated files outside the model. The editable source keeps its
    # ID comments and may be sorted independently of the assembly sequence.
    with TemporaryDirectory(prefix=name+"-") as tmp:
        root = Path(tmp)
        out = root / "output"
        out.mkdir()
        bonus.HERE = root / "cad/bonus/geometry/models"
        folder = bonus.HERE / name
        folder.mkdir(parents=True)
        (root/"studio").symlink_to(HERE.parents[4]/"studio", target_is_directory=True)
        (bonus.HERE/"bonus.cjs").symlink_to(HERE.parent/"bonus.cjs")
        (folder/"assemble.py").symlink_to(HERE/"assemble.py")
        if not options.render:
            (folder/"steps").symlink_to(HERE/"steps", target_is_directory=True)
            for file in HERE.glob("*.png"):
                (folder/file.name).symlink_to(file)
        bonus.PAGES[name] = 50
        cables.Leads = GuitarLeads
        original = bonus.prepare.geometry

        def shapes(*args, **kwargs):
            original(*args, **kwargs)
            mesh = out/(name+"-cad.json")
            data = json.loads(mesh.read_text())
            data["85544.dat"] = list(elastic())
            mesh.write_text(json.dumps(data))

        bonus.prepare.geometry = shapes
        bonus.generate(name, out, options.render, False, options.draft, options.pictures)
        if options.draft:
            return
        generated = (folder/"model.ldr").read_text().splitlines()
        expected = [(i,parts[i]) for frame in frames for i in frame.step["refs"]]
        if list(step_plan.part_rows(generated)) != expected:
            raise ValueError("Inconsistent part sequence")
        targets = ["BUILD.md","reader.json","assemblies.yml"]
        if options.render:
            targets += ["PARTS.md", *(f.relative_to(folder) for f in folder.rglob("*.png"))]
        for path in targets:
            if options.check:
                if (folder/path).read_bytes() != (HERE/path).read_bytes():
                    raise ValueError(f"Regeneration differs for {path}")
            else:
                (HERE/path).parent.mkdir(exist_ok=True)
                shutil.copyfile(folder/path, HERE/path)
        if options.check:
            check_images(json.loads((folder / "reader.json").read_text()))


def check_images(reader):
    """Check credits and all step pictures, sections and overview images."""
    if not (HERE / "CREDITS.md").is_file() or not (HERE / "PARTS.md").is_file():
        raise ValueError("Missing source notes or part credits")
    pages = {f"{HERE.name}-{view}.png": 1 for view in ("reference", "rear", "underside")}
    for step in reader["steps"]:
        pages.update({path: step["pages"][0] for path in step["pictures"]})
    found = {path.relative_to(HERE).as_posix() for path in HERE.rglob("*.png")}
    if set(pages) != found:
        raise ValueError(("Missing or stale pictures", sorted(set(pages) ^ found)))
    for name, page in pages.items():
        png = (HERE / name).read_bytes()
        source = f"{reader['source']}#page={page}"
        if not png.startswith(b"\x89PNG\r\n\x1a\n") or any(
            text.encode("latin1") not in png
            for text in (source, reader["designer"], bonus.LIBRARY)
        ):
            raise ValueError(f"Missing credits for {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--render", type=Path)
    parser.add_argument("--draft", type=Path)
    parser.add_argument("pictures", nargs="*")
    draw(parser.parse_args())
