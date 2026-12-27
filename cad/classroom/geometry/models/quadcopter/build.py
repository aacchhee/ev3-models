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


def row(line):
    q = line.split()
    return [q[-1][:-4], int(q[1]), list(map(float,q[2:5])), list(map(float,q[5:14]))]


def plate(folder, frame):
    prefix = 'quadcopter-' if folder == HERE else 'quadcopter-controller-'
    return prefix + frame.step['id']


def jobs(library, folder, parts, frame):
    import pull
    import sight
    name = plate(folder,frame)
    before = len(frame.before)
    keys = frame.before + [i for ids,_ in frame.pull for i in ids]
    rows = [row(parts[k]) for k in keys]
    eye = frame.step['eye']
    moves = [([keys.index(i) for i in ids],v) for ids,v in frame.pull]
    moved,arrows = pull.pull(library,rows,moves,keys)
    rings, second = [], None
    if frame.step.get('tags', {}).get('layout'):
        # A loose picking order. The next plate installs the retaining axle.
        if arrows:
            raise ValueError('Loose parts cannot have insertion arrows')
    elif arrows:
        view = sight.check(library, rows, moves, before, eye, whole=bool(frame.step.get('join')))
        if view['left']:
            tags = frame.step.get('tags',{})
            shafts = set(tags.get('section',[])[:1]) | {tags.get('other')}
            seats = {b for a,b,*_ in pull.joints(library,rows) if keys[a] in shafts}
            if any(socket.row not in seats for socket in view['left']):
                raise ValueError(f"{name}: hidden sockets outside section {view['left']}")
            print(name,'internal bores in section',view['left'])
        eye,second,rings = view['eye'],view['second'],view['rings']
        if view['hidden'] != ([],[]):
            print(name,'new camera', [round(x,2) for x in eye], 'and second' if second else '')
    elif moves and before:
        arrows = frame.step['arrows']
    else:
        before = 0
    # The two strips stay in the gap and behind the wheel while the lower
    # gear is fitted. Draw them at full colour without adding them to the tray.
    from aids import tool, tool_views
    tags = frame.step.get('tags',{})
    props = [tool(strip) for strip in tags.get('strips',[])]
    base = dict(parts=moved + props,old=before,arrows=arrows)
    yield dict(base,eye=eye,rings=rings,file=str(PLATES/(name+'.png')))
    yield from tool_views(frame, {i:row(line) for i,line in parts.items()}, LIB/name)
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
    from aids import add_tools
    add_tools(LIB/'quadcopter-cad.json')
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
           'Two 45544 core sets cover the 185-piece airframe and the optional 52-piece controller together. '
           'Close both empty battery compartments. Leave both EV3s switched off and unplugged.', '',
           'Use the revised drawings and parts boxes. The original pages are for comparison. '
           + ('The fork and hub differ at steps 15–18. Fit the black pin from page 7 together with the blue pin from page 8 at step 16. '
              'Fit the frame pins from page 12 in steps 29 and 36, '
              'then mount the whole frame in step 44.' if controller else
              'In steps 30–61 the tray counts all four arms. Complete one arm at a time with an adult. '
              'Fit front, left, rear and right in that order. These match PDF pages 30, 32, 33 and 31 respectively.'), '']
    if controller:
        doc.extend(['This separate display uses one medium motor and two touch sensors. '
                    'A helper must support the EV3 underneath throughout. Keep the crank still, it can hit the EV3. The crossbar is a grip. The frame cannot stand alone.', ''])
    else:
        doc.extend(['Use four large motors. The direction labels for the software exercise are virtual. '
                    'With ports 1–4 nearest you, A is front, B rear, C left and D right. '
                    'The gyro is an optional simulated input on 2. Never power the blades.', ''])
        doc.extend(['Never turn the blades. Stop at any resistance. Support each motor case on a firm pad '
                    'about 24 mm high and 28 × 50 mm across. Use a caliper, blunt flat tweezers (6 mm wide with tips at most 1 mm thick) '
                    'and two smooth rigid plastic strips, 1.50 × 2 × 50 mm and 3 × 6 × 50 mm. '
                    'Fit the upper 8-tooth gear early as an axle stop. Keep the motor supported and both strips '
                    'in place during closure and gear fitting until step 56.', ''])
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
        hints = ['quadControls' if controller else 'quadChannels']
        if not controller:
            hints = ['quadStatic']
            if number in (1,84):
                hints.append('quadChannels')
            if 42 <= number <= 52:
                hints.append('quadHold')
            if 53 <= number <= 55:
                hints.append('quadGap')
            if 61 <= number <= 84:
                hints.append('quadBrace')
        if controller and k == 'pivot-axle':
            hints.append('quadPath')
        elif controller and 13 <= number <= 21:
            hints.append('quadFork')
        elif controller and number in (22,29,36,44):
            hints.append('quadFrame')
        elif not controller and 30 <= number <= 61:
            hints.append('quadFour' if tray else 'quadRepeat')
        else:
            hints.append('quadChanges')
        if frame.before and frame.pull and not step.get('tags', {}).get('layout'):
            hints.append('added')
        lines.append('          hint: ' + ' '.join(hints))
        lines.append('          text: '+json.dumps(item['text'],ensure_ascii=False))
        item['parts'] = {part:int(n) for part,n in (tok.split(':') for tok in tray.split())}
        item['pictures'] = [path]
        totals.update(item['parts'])
        doc.extend([f'### Step {number}',''])
        if controller and k == 'pivot-axle':
            doc.extend(['The drawing shows the whole axle path. Keep the first bush on the axle.', ''])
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
