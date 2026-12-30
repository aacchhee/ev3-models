"""Build the guide with the bonus renderer while retaining the editable LDraw source."""
import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import bonus
import assemble


@contextmanager
def drawing_options(enabled):
    """Keep the family routing, visibility and plug checks. Colour just the ribbon."""
    if not enabled:
        yield
        return
    import cables
    import numpy as np

    class Library(bonus.Library):
        def holes(self, part):
            holes = super().holes(part)
            # 3648b uses individual faces for its central cross instead of
            # an axlehole primitive. Its local limits match tools/socket_marks.py.
            if part == '3648b.dat' and not any(np.linalg.norm((a+b)[:2]) < .1 for a, b in holes):
                holes = [*holes, (np.array([0., 0., -10.]), np.array([0., 0., 10.]))]
            return holes

    class Leads(cables.Leads):
        def way(self, name, n):
            way, new = super().way(name, n)
            if name == '4' and n == assemble.number['port-c']:
                # Hold the infrared cable aside until the motor plug is seated.
                points = list(way['points'])
                points[2] = [-204, 25, -143]
                way = dict(way, points=points)
            return way, new

        def picture(self, n, rows, off=False, eye=None, seated=False):
            pictures = super().picture(n, rows, off, eye, seated)
            for port, row, _, arrows, *_ in pictures:
                row[1] = assemble.plan['cableColours'][port]
                if off:
                    # Leave room for each arrowhead beside the loose plug.
                    space = .5 if port in 'ABC' else .34
                    for line in arrows:
                        line[1] = tuple(space*a + (1-space)*b for a, b in zip(*line))
            return pictures

    import sections
    draw_section = sections.draw

    def cup(library, parts, detail, file, fields):
        # The rim has its axis along local Z. Present the same triangles
        # along local X to frame the tyre around the inserted rim.
        i = detail['axis'] - 1
        name, colour, at, matrix = parts[i]
        if name != '56145':
            return draw_section(library, parts, detail, file, fields)

        class Rim:
            def male(self, part):
                return part == '56145.dat'

            def pin_axis(self, part):
                return np.array([[-25, 0, 0], [25, 0, 0]])

            def triangles(self, part):
                shape = library.triangles(part)
                return shape[..., [2, 0, 1]] if part == '56145.dat' else shape

        rows = parts.copy()
        axes = np.reshape(matrix, (3, 3))[:, [2, 0, 1]]
        rows[i] = name, colour, at, axes.ravel()
        return draw_section(Rim(), rows, detail, file, fields)

    sections.draw = cup
    original = cables.Leads, bonus.Library
    try:
        cables.Leads, bonus.Library = Leads, Library
        yield
    finally:
        cables.Leads, bonus.Library = original
        sections.draw = draw_section


def generate(work, args):
    # The family writer replaces its model.ldr. Stage that copy separately.
    root = work / 'tree'
    models = root / 'cad/bonus/geometry/models'
    target = models / HERE.name
    target.mkdir(parents=True)
    (root / 'studio').symlink_to(HERE.parents[4] / 'studio', target_is_directory=True)
    (models / 'bonus.cjs').symlink_to(HERE.parent / 'bonus.cjs')
    (target / 'assemble.py').symlink_to(HERE / 'assemble.py')
    if not args.render:
        (target / 'steps').symlink_to(HERE / 'steps', target_is_directory=True)
    bonus.HERE = models
    bonus.PAGES[HERE.name] = 43
    output = work / 'output'
    output.mkdir()
    with drawing_options(args.render):
        bonus.generate(HERE.name, output, args.render, False, args.draft, args.pictures)
    if args.draft:
        return
    source = (HERE / 'model.ldr').read_text(encoding='utf8')
    expected = (target / 'model.ldr').read_text(encoding='utf8')
    rows = lambda text: [s for s in text.splitlines() if s.startswith(('0 !BRICKSTUDIO', '1 ', '0 STEP'))]
    if rows(source) != rows(expected):
        raise ValueError('Place ID and part pairs in the order of plan.json, with STEP between steps.')
    files = ['reader.json', 'assemblies.yml', 'BUILD.md']
    if args.render:
        files += ['PARTS.md', *(p.relative_to(target) for p in target.rglob('*.png'))]
    if args.check:
        reader = json.loads((target / 'reader.json').read_text(encoding='utf8'))
        pages = {picture: step['pages'][0] for step in reader['steps'] for picture in step['pictures']}
        for view in ('reference', 'rear', 'underside'):
            pages[f'{HERE.name}-{view}.png'] = 1
        if set(pages) != {str(p.relative_to(HERE)) for p in HERE.rglob('*.png')}:
            raise ValueError('Missing or stale pictures')
        for picture, page in pages.items():
            data = (HERE / picture).read_bytes()
            credits = (f"{reader['source']}#page={page}", reader['designer'], bonus.LIBRARY)
            if not 1 <= page <= 43 or any(s.encode('latin1') not in data for s in credits):
                raise ValueError(f'Missing source credit in {picture}')
        for name in ('CREDITS.md', 'PARTS.md'):
            if not (HERE / name).is_file():
                raise ValueError(f'Missing {name}')
    for file in files:
        data = (target / file).read_bytes()
        if args.check:
            if (HERE / file).read_bytes() != data:
                raise ValueError(f'Regeneration differs: {file}')
        else:
            (HERE / file).parent.mkdir(exist_ok=True)
            (HERE / file).write_bytes(data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--render', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--draft', type=Path)
    parser.add_argument('pictures', nargs='*')
    with TemporaryDirectory(prefix='sh3ll-') as temp:
        args = parser.parse_args()
        if args.pictures and not args.draft:
            parser.error('Choose a --draft directory for selected views.')
        if args.draft and (args.check or not args.render):
            parser.error('Use --draft with --render and without --check.')
        generate(Path(temp), args)
