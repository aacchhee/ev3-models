"""Append seated axle sections to fresh SamBot plates before reader installation."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import buildsteps as build
from cutaway import cutaway
from connections import Library


def main():
    library = Library(Path("build/lib/ldraw-library.zip"))
    parts = [build.piece(line) for line in build.rows(HERE / "model.ldr")]
    # Seen from behind with the chassis upside down. The black axle spans
    # the left and middle motors. The grey one belongs only to the right.
    sections = {
        53: [(120, [4, 1], None)],
        54: [(119, [11], None)],
        56: [(120, [121, 4, 1], 121), (119, [11, 123], 123)],
    }
    for number, cross_sections in sections.items():
        panels = []
        for axle, show, hub in cross_sections:
            detail = dict(axis=axle, show=show, hub=hub, eye=[0, 0, -1], reverse=True, width=54, overhang=16)
            panels.append(build.framed(cutaway(library, parts, detail)))
        build.beside(HERE / "steps" / f"sambot-step-{number:02}.png", panels)


if __name__ == "__main__":
    main()
