"""Project the two Quadcopter plans into the EV3Lessons reader, Markdown and plates."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
LIB = ROOT / 'build/lib'
LESSONS = ROOT / 'studio/guides/lessons'
PLATES = LESSONS / 'cad-tracked'
sys.path[:0] = [str(ROOT / x) for x in ('cad','cad/classroom','tools/routine-check','tools/hole-marks')]
import step_plan

ARMS = range(40,160)  # Part IDs of the four identical arms


def row(line):
    q = line.split()
    return [q[-1][:-4], int(q[1]), list(map(float,q[2:5])), list(map(float,q[5:14]))]


def plate(folder, frame):
    prefix = 'quadcopter-' if folder == HERE else 'quadcopter-controller-'
    return prefix + frame.step['id']


def drawn(parts, frame):
    """The rows of one drawing, before its new parts are pulled out."""
    keys = frame.before + [i for ids,_ in frame.pull for i in ids]
    rows = [row(parts[k]) for k in keys]
    tags = frame.step.get('tags',{})
    if 'start' in tags:
        # An axle that goes in over several steps, drawn where the last one left it.
        shaft,_,axis = tags['section']
        rows[keys.index(shaft)][2][axis] += tags['start']
    return keys, rows


def jobs(library, folder, parts, frame):
    import pull
    import sight
    name = plate(folder,frame)
    before = len(frame.before)
    keys, rows = drawn(parts,frame)
    tags = frame.step.get('tags',{})
    eye = frame.step['eye']
    moves = [([keys.index(i) for i in ids],v) for ids,v in frame.pull]
    moved,arrows = pull.pull(library,rows,moves,keys)
    rings, second = [], None
    if arrows:
        view = sight.check(library, rows, moves, before, eye, whole=bool(frame.step.get('join')))
        if view['left']:
            shafts = set(tags.get('section',[])[:1]) | {tags.get('other')}
            seats = {b for a,b,*_ in pull.joints(library,rows) if keys[a] in shafts}
            if any(socket.row not in seats for socket in view['left']):
                raise ValueError(f"{name}: hidden sockets outside section {view['left']}")
            print(name,'internal bores in section',view['left'])
        eye,second,rings = view['eye'],view['second'],view['rings']
        if view['hidden'] != ([],[]):
            print(name,'new camera', [round(x,2) for x in eye], 'and second' if second else '')
        if second and 'reverse' in frame.step.get('detail',{}):
            # The holes face away here. This picture is for the pins.
            second = frame.step['detail']['reverse']
            if sight.check(library,rows,moves,before,second,whole=True)['hidden'][1]:
                raise ValueError(f'{name}: the reverse picture hides a pin')
            view['rings2'] = []
    elif moves and before:
        arrows = frame.step['arrows']
    else:
        before = 0
    base = dict(parts=moved,old=before,arrows=arrows)
    yield dict(base,eye=eye,rings=rings,file=str(PLATES/(name+'.png')))
    if 'detail' in frame.step:
        from sections import inset_jobs
        yield from inset_jobs(library,frame,dict(zip(keys,rows)),LIB/name)
    if tags.get('halo'):
        yield dict(base,eye=eye,rings=[],file=str(LIB/(name+'-plain.png')))
    if second and ('section' not in tags or 'other' in tags):
        yield dict(base,eye=second,rings=view['rings2'],file=str(LIB/(name+'.png')))


def render(folder,parts,frames,selected):
    import prepare
    from connections import Library
    prepare.BUILD = LIB
    prepare.geometry({row(x)[0] for x in parts.values()},prefix='quadcopter-')
    library = Library(ROOT/'ldraw/used-parts.zip')
    batch = []
    for frame in frames:
        if selected and frame.step['id'] not in selected:
            continue
        batch.extend(jobs(library,folder,parts,frame))
    env = dict(os.environ,EV3_CAD_SOURCE=str(LIB/'quadcopter-cad.json'))
    subprocess.run(['node',str(HERE/'plates.cjs')],env=env,input=json.dumps(batch),text=True,check=True)

    from sections import finish
    files = {Path(job['file']) for job in batch}
    for frame in frames:
        name = plate(folder,frame)+'.png'
        if PLATES/name in files:
            finish(library,frame,{k:row(line) for k,line in parts.items()},PLATES/name,
                   LIB/name if LIB/name in files else None, LIB)


def badge(folder, length):
    """Use the reader's LDraw length and the parts-box square in Markdown too."""
    if not length:
        return ''
    from PIL import Image, ImageDraw, ImageFont
    from lengths import badge as draw_badge
    directory = HERE/'lengths'
    directory.mkdir(exist_ok=True)
    path = directory/f'{length}.png'
    tile = Image.new('RGB',(81,81),'white')
    draw_badge(ImageDraw.Draw(tile),40,40,length,ImageFont.truetype('DejaVuSans-Bold.ttf',42),40)
    tile.save(path)
    return f'<br><img width="25" alt="{length}" src="{os.path.relpath(path,folder)}">'


def project(folder, plan, parts, frames):
    """Refresh the source-page links, multilingual reader and the standalone English guide."""
    lengths = json.loads((LESSONS.parent/'lengths.json').read_text())
    controller = folder != HERE
    key = 'quadcopter/controller' if controller else 'quadcopter'
    lessons = LESSONS/'ev3lessons.yml'
    content = lessons.read_text()
    start = content.index('\n' + key + ':\n')
    end = content.index('\n\n', start + 1)
    section = content[start:end]
    lines = [section[:section.index('\n  pages:')], '  pages: ' + ('22' if controller else '43'),
             '  actionLines: true', '  cover: ' + plate(folder,frames[-1]), '  chapters:']
    book = step_plan.reader(plan,parts)
    recipe = '../README.md' if controller else 'README.md'
    other = '[Airframe](../BUILD.md)' if controller else '[Optional controller](controller/BUILD.md)'
    doc = ['# Quadcopter' + (' · Optional controller' if controller else ''), '',
           other + ' · [Parts](#parts) · [Drawing source](' + recipe + ')', '',
           'Original design by Sanjay Seshan & Arvind Seshan · © 2020 EV3Lessons.com. '
           '[Original manual](' + book['source'] + '). '
           'Redrawn by Brick Studio with parts from LDraw.org (CC BY 2.0 and 4.0). '
           '[CC BY-NC-SA 4.0](' + book['license'] + ').', '',
           'Two 45544 core sets cover the 185-piece airframe and the optional 51-piece controller together. '
           'Both are display models. Leave the batteries out and connect no cables.', '',
           'Follow the drawings and parts boxes. The original pages are for comparison.', '']
    if controller:
        doc.extend(['This separate model uses one medium motor and two touch sensors. '
                    'It cannot stand alone. Hold it or lay it down while you build.', ''])
    else:
        doc.extend(['The end with ports 1–4 is the front. In steps 30–50 each parts box counts all four arms. '
                    'Finish one arm before starting the next. Never turn or power the blades.', ''])
    totals = Counter()
    for number,(frame,item) in enumerate(zip(frames,book['steps'],strict=True),1):
        step = frame.step
        k = step['id']
        page = plan['pages'][k]
        name = plate(folder,frame)
        path = os.path.relpath(PLATES/(name+'.png'),folder)
        if k in plan['chapters']:
            title = plan['chapters'][k]
            lines.extend(['    - title: '+json.dumps(title,ensure_ascii=False), '      steps:'])
            doc.extend(['## '+title[0],''])
        lines.extend(['        - page: '+str(page), '          plate: '+name])
        tray = item['parts']
        if tray:
            lines.append('          tray: '+tray)
        if number == 1:
            hint = 'quadStatic'
        elif not controller and set(step['refs']) & set(ARMS):
            hint = 'quadFour'
        else:
            hint = 'added' if frame.before and frame.pull else ''
        lines.append('          hint: ' + (hint or "''"))
        lines.append('          text: '+json.dumps(item['text'],ensure_ascii=False))
        item['parts'] = {part:int(n) for part,n in (tok.split(':') for tok in tray.split())}
        item['pictures'] = [path]
        totals.update(item['parts'])
        doc.extend([f'### Step {number}',''])
        doc.extend(f'{i}. {line}' for i,line in enumerate(step['text'][0],1))
        doc.append('')
        if tray:
            pics = []
            for part,qty in item['parts'].items():
                part_file = LESSONS.parent/'own/parts'/(part+'.webp')
                if not part_file.exists():
                    raise FileNotFoundError(part_file)
                img = os.path.relpath(part_file,folder)
                length = lengths.get(part.split('-')[0])
                pics.append(f'<img width="72" alt="{part}" src="{img}"><br>× {qty}'+badge(folder,length))
            doc.extend(['| '+' | '.join(pics)+' |','|'+':---:|'*len(pics),''])
        doc.extend([f'![Step {number}]({path})','',f'[Source page {page}]('+book['source']+f'#page={page})',''])
    doc.extend(['## Parts','','| Piece and LDraw colour | Count |','|---|---:|'])
    doc.extend(f'| {k} | {n} |' for k,n in sorted(totals.items()))
    doc.extend([f'| **Total** | **{sum(totals.values())}** |',''])
    lessons.write_text(content[:start]+'\n'.join(lines)+content[end:])
    (folder/'reader.json').write_text(json.dumps(book,indent=2,ensure_ascii=False)+'\n')
    (folder/'BUILD.md').write_text('\n'.join(doc))


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--reader-only',action='store_true')
    cli.add_argument('--controller',action='store_true')
    cli.add_argument('--step',action='append')
    args=cli.parse_args()
    folder=HERE/'controller' if args.controller else HERE
    plan,parts,frames=step_plan.load(folder)
    if args.step:
        unknown = set(args.step) - {f.step['id'] for f in frames}
        if unknown:
            cli.error(f"unknown step IDs {sorted(unknown)}")
    project(folder,plan,parts,frames)
    if not args.reader_only:
        render(folder,parts,frames,args.step)
