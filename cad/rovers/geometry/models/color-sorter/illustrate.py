"""Make the Color Sorter assembly guide from stable LDraw references."""
import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CAD = ROOT / 'cad'
VARIANTS = CAD / 'variants'
SAVED = ROOT / 'robots' / HERE.name / 'guide'
sys.path[:0] = [str(CAD), str(VARIANTS), str(VARIANTS / 'simple-sugo-standard')]
from lead_tray import add_leads
from step_plan import load, reader
from generate import select_steps


def trim(path):
    """Keep a small, consistent white edge around the step and its tray."""
    from PIL import Image, ImageChops
    with Image.open(path) as image:
        rgb = image.convert('RGB')
    diff = ImageChops.difference(rgb,Image.new('RGB',rgb.size,'white'))
    box = diff.convert('L').point(lambda v: 255 if v > 8 else 0).getbbox()
    if not box:
        raise ValueError(f'Blank illustration {path}')
    l,t,r,b = box
    if r-l < rgb.width*.9 or b-t < rgb.height*.9:
        rgb.crop((max(l-20,0),max(t-20,0),min(rgb.width,r+20),min(rgb.height,b+20))).save(
            path, quality=94,method=4)


def render(directory, plan, rows, frames, chosen, cover):
    import numpy as np
    from PIL import Image
    import draw
    import fast, details, fitting, wiring, insets, treads, trials, batteries
    fast.install()
    from connections import reference

    draw.tube = insets.ribbon
    draw.PAL[28] = 'a38866'
    def placement(line):
        fields = line.split()
        name, matrix = reference(fields)
        return Path(name).stem, int(fields[1]), matrix

    parts = {i: placement(row) for i, row in rows.items()}

    base_parts = parts.copy()

    def visible_arrows(automatic, eye):
        """Keep the heads of far-side arrows in the gap before the beam."""
        def pull(library, rows, moves):
            moved, lines = automatic(library, rows, moves)
            adjusted = []
            for start, end in lines:
                direction = np.subtract(end, start)
                # Allow for the depth of the beam as well as the width of
                # the green socket outline on the near side.
                margin = 24 if direction @ eye > 0 else 11
                gap = np.linalg.norm(direction)
                end = np.asarray(end) - min(.48, margin / gap) * direction
                adjusted.append((start, end))
            return moved, adjusted
        return pull

    def picture(file, number, old, groups, spec):
        fixed = spec.get('fixedRoutes', [])
        if groups and fixed or not set(fixed) <= set(spec.get('routes', [])):
            raise ValueError(f"Check the pale leads of {spec['id']}")
        # Leads that nobody touches in this step are pale like the parts in place.
        old = old + [(insets.ribbon(name, wiring.Lead(plan['routes'][name])), plan['routes'][name]['colour'], np.eye(4))
                     for name in fixed]
        routes = [plan['routes'][name] for name in spec.get('routes', []) if name not in fixed]
        # Leads already in the EV3 travel with it into the frame.
        offset = spec['pull'][0][1] if spec.get('id') == 'tilt' else [0, 0, 0]
        opts = dict(boxparts=[parts[i][:2] for i in spec.get('refs', [])] if number else [],
                    tags=spec.get('tags', []), cables=[(wiring.Lead(r).moved(offset), r['colour']) for r in routes])
        key = spec.get('id')
        if key == 'battery':
            details.battery(file, number, parts, spec)
        elif key == 'switch-wrap':
            treads.wrap(parts, number).save(file)
        elif key in ('find-index', 'index'):
            details.zero_check(parts, number, key == 'find-index').save(file)
        elif key in ('stroke','return'):
            details.bins(parts, number, key=='return').save(file)
        elif key in ('direction-start','direction-belt','direction-gate'):
            trials.picture(parts, number, key).save(file)
        elif key in batteries.VIEWS:
            batteries.picture(base_parts, plan, number, spec).save(file)
        elif key == 'release':
            index = next(n for n, f in enumerate(frames, 1) if f.step['id'] == 'index')
            details.ready(parts, number, index).save(file)
        elif key in ('scan','load'):
            left = [parts[i] for i in spec['draw'] if i not in range(25,29)]
            details.sample(file, parts, number, spec, left)
        elif groups:
            if key == 'front-bridge-seat':
                # The full seated conveyor appears below the two working views.
                opts.update(W=1760, H=820, overview=False)
            elif key == 'rocker-sleeve':
                # One open end is enough. The section shows the centred sleeve.
                opts.update(view=False)
            draw.auto(file, number, old, groups, spec['eye'], hand=spec.get('arrows', []),
                      whole=spec.get('whole', False), **opts)
        else:
            new = [] if number else [(*parts[i], np.zeros(3)) for i in spec['refs']]
            draw.step(file, number, old, new, spec['eye'], **opts)
        if key == 'motor-mount':
            # The two blue pins enter from the back. Show their full
            # approaches from that side as well as the black pin in front.
            other = file.with_suffix('.back.png')
            draw.auto(other, None, old, groups, [-1,-.48,.71], view=False,
                      W=855, H=490, boxparts=[])
            with Image.open(file) as first, Image.open(other) as second:
                panel = details.place(first.convert('RGB'),second.convert('RGB'))
            panel.save(file)
        with Image.open(file) as image:
            if key in plan['sections']:
                pic = details.section(parts, plan['sections'][key],key)
                image = details.place(image.convert('RGB'),pic)
            elif key == 'motor-mount':
                image = details.place(image.convert('RGB'),details.compare_pin(parts))
            image = insets.additions(image,base_parts,frames,number,plan)
            add_leads(image, number, plan, spec).save(directory / (file.stem + '.webp'), quality=90, method=4)
        trim(directory / (file.stem + '.webp'))

    with TemporaryDirectory(dir=directory) as tmp:
        if cover:
            picture(Path(tmp) / 'cover.png', None, [], [], plan['cover'])
            parts.update(base_parts)
        for n in chosen:
            f = frames[n-1]
            key = f.step['id']
            saved = parts.copy()
            if key in ('right-wrap','thread'):
                for i in range(363,388):
                    parts[i]=(*parts[i][:2],fitting.around(i,0))
            if key=='chute-seat':
                q = fitting.tilt(parts[192][2],30)
                for i in f.step['join']:
                    part,colour,m=parts[i]
                    parts[i]=(part,colour,q@m)
            old = [parts[i] for i in f.before]
            groups = [([parts[i] for i in ids], offset) for ids, offset in f.pull]
            ids = list(f.before)+[i for group,_ in f.pull for i in group]
            # Keep the captive red slide visible behind the grey triangles.
            # All other previous pieces keep the normal faded shading.
            if key in ('triangles-seat','top-triangles-seat'):
                draw.raster.tint = {parts[i][2].tobytes() for i in [298,306,*range(308,318)]}
            default = draw.marks
            pull, joints = draw._p.pull, draw._p.joints
            if key in fitting.ARROWS:
                draw._p.joints = fitting.joints(joints,ids,key,parts)
                draw._p.pull = fitting.arrows(pull,draw._p.joints,key)
            spec = f.step.copy()
            reverse = ("braces","other-brace","straps","gate-frame","second-frame")
            below = ("triangles","top-triangles")
            if key in reverse:
                eye = np.array(f.step["eye"],float)
                eye[0] *= -1
                spec["eye"] = eye.tolist()
            if key in below:
                spec["eye"] = [.15,.92,.37]
            if key in reverse + below + ("console-left","console-right","front-leg","rear-leg","return-leg",
                       "return-foot","front-post","back-post","outlet-shaft"):
                draw._p.pull = visible_arrows(draw._p.pull, spec["eye"])
            draw.marks = details.mount_sockets(default,ids,f.step,parts)
            try:
                picture(Path(tmp) / f'{n}.png', n, old, groups, spec)
            finally:
                draw.raster.tint = set()
                draw.marks = default
                draw._p.pull, draw._p.joints = pull, joints
                parts.update(saved)
            print(n, f.step['id'], *draw.REPORT.get(n, ()), flush=True)


LEADS = {'11145-0': 25, '11146-0': 35, '11147-0': 50}


def manual(plan, data):
    folder = '../../../../../robots/color-sorter/guide'
    result = [
        '# Color Sorter · LEGO Education 45544', '',
        '[Design and drawing credits](CREDITS.md) · [Model](model.ldr) · [Build plan](plan.json) · [Parts by colour and length](PARTS.md)', '',
        data['credit'][0], '',
        f'![Completed Color Sorter]({folder}/cover.webp)', '',
        *(t[0] for t in data['use']), '',
        'The 387 placements include eight loose colour samples and one EV3 with its pack. '
        'Count the brick and pack separately for 388 pieces. Add four black leads for 392 items.', '',
        '| EV3 port | Device | Lead |', '| --- | --- | --- |',
        '| A | Medium motor for the feed gate | 35 cm |',
        '| D | Large motor for the belt | 50 cm |',
        '| 1 | Touch sensor at the left end of the belt | 35 cm |',
        '| 3 | Colour sensor beside the screen | 25 cm |', '',
        'Keep the feed gate empty during the hand checks and the motor test. The tray positions, motor directions, '
        'travel of the black arm and click of the touch sensor need a trial on the physical model. Index the belt by hand.', '',
    ]
    for n,(spec,row) in enumerate(zip(plan['steps'],data['steps'],strict=True),1):
        if str(n) in plan['chapters']:
            result.extend(['## '+plan['chapters'][str(n)][0], ''])
        pages = [row['page'], *row.get('extraPages', [])]
        references = [f"[LEGO p. {i}]({plan['original']}#page={i})" for i in pages if i]
        result.extend([' · '.join([f'### {n}', *references]), ''])
        for k,line in enumerate(row['text'][0].splitlines(),1):
            result.append(f'{k}. {line}')
        if row['parts']:
            labels = []
            for entry in row['parts'].split():
                code,count = entry.split(':')
                labels.append(f'{count} × {LEADS[code]} cm lead' if code in LEADS else f'{count} × `{code}`')
            result.extend(['', ' · '.join(labels)])
        result.extend(['',f'![Step {n}]({folder}/{n}.webp)',''])
    return '\n'.join(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'build'/'color-sorter')
    parser.add_argument('--check', action='store_true')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--only')
    group.add_argument('--images', action='store_true')
    group.add_argument('--cover', action='store_true')
    args = parser.parse_args()
    plan, rows, frames = load(HERE)
    data = reader(plan, rows)
    for step, frame in zip(data['steps'], frames, strict=True):
        key = frame.step['id']
        step['page'] = plan['sourcePages'][key]
        if key in plan['extraPages']:
            step['extraPages'] = plan['extraPages'][key]
        # The EV3 part includes its pack and the leads are drawn as routes. List them in the reader's tray too.
        if key in plan['trayExtras']:
            step['parts'] = ' '.join(filter(None, [step['parts'], plan['trayExtras'][key]]))
    if args.check and data != json.loads((SAVED/'model.json').read_text(encoding='utf8')):
        raise ValueError('Guide differs from plan')
    book = manual(plan, data)
    if args.check and book != (HERE/'BUILD.md').read_text(encoding='utf8'):
        raise ValueError('BUILD.md differs from plan')
    chosen = list(range(1, len(frames)+1)) if args.images else []
    if args.only:
        chosen = select_steps(args.only, len(frames), {f.step['id']:i for i,f in enumerate(frames, 1)})
    directory = args.output
    directory.mkdir(exist_ok=True, parents=True)
    if not args.only:
        (directory/'BUILD.md').write_text(book, encoding='utf8')
        (directory/'model.json').write_text(json.dumps(data, indent=1, ensure_ascii=False)+'\n', encoding='utf8')
    if chosen or args.images or args.cover:
        render(directory, plan, rows, frames, chosen, args.images or args.cover)
    print(f'{len(frames)} steps, {len(rows)} pieces')


if __name__ == '__main__':
    os.environ['OMP_NUM_THREADS'] = os.environ['OPENBLAS_NUM_THREADS'] = '1'
    main()
