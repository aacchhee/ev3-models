"""Check the editable model, guide, individual joints and all set counts."""
import json
import subprocess
import sys

from illustrate import ROOT, HERE, SAVED, load

ROUTINE = ROOT/'tools'/'routine-check'
OUTPUT = ROOT/'build'/'color-sorter'/'tests'


def model_files(guide=SAVED):
    """Translate stable plan placements to the routine checker's sequential IDs."""
    plan, rows, frames = load(HERE)
    path = OUTPUT / 'models' / HERE.name
    path.mkdir(parents=True, exist_ok=True)
    model = path/'model.ldr'
    blocks = ['\n'.join(rows[i] for i in step['refs']) for step in plan['steps']]
    model.write_text('\n0 STEP\n'.join(blocks)+'\n', encoding='utf8')
    ordered = [i for step in plan['steps'] for i in step['refs']]
    index = {i: n for n, i in enumerate(ordered, 1)}
    exceptions = json.loads((HERE/'joint-exceptions.json').read_text(encoding='utf8'))
    for e in exceptions:
        e['placements'] = [index[i] for i in e['placements']]
    (OUTPUT/'joint-exceptions.json').write_text(json.dumps(exceptions, indent=2), encoding='utf8')
    data = json.loads((guide/'model.json').read_text(encoding='utf8'))
    for n, (s, step) in enumerate(zip(data['steps'], plan['steps'], strict=True), 1):
        s['parts'] = {k: int(v) for k,v in (t.split(':') for t in s['parts'].split())}
        # The model has no separate pack or leads. See trays().
        for t in plan['trayExtras'].get(step['id'], '').split():
            del s['parts'][t.split(':')[0]]
        s['pictures'] = [str(guide/f'{n}.webp')]
    (path/'reader.json').write_text(json.dumps(data, ensure_ascii=False), encoding='utf8')
    return model, index


def routine(guide=SAVED):
    model, index = model_files(guide)
    report = OUTPUT/'report.json'
    run = subprocess.run([sys.executable, str(ROUTINE/'routine.py'), str(model),
                          '--sets','45544','--json',str(report)], cwd=ROOT)
    if run.returncode not in (0,1):
        raise RuntimeError('Incomplete run')
    return json.loads(report.read_text(encoding='utf8')), index


def joint_seats():
    """Match all named sockets against the actual pin tips and library hole axes."""
    import numpy as np
    from assembly import lib, reference, placed
    _, rows, _ = load(HERE)
    parts = {i:reference(line.split()) for i,line in rows.items()}
    expected = {36:38,41:43,106:94,107:95,168:167,169:167,
                171:170,172:170,219:230,226:230,335:336,340:341}
    exceptions = json.loads((HERE/'joint-exceptions.json').read_text(encoding='utf8'))
    for e in exceptions:
        body,shaft = e['placements']
        if expected.pop(body,None) != shaft or e['finding']!='solid-plastic':
            raise ValueError(('Unexpected exception',e))
        p, t = parts[body]
        q, m = parts[shaft]
        if p not in ('32054.dat','87082.dat'):
            raise ValueError(('Unexpected socket',body,p))
        (a,b), = lib.holes(p)
        u,v = placed(np.array([a,b]),t)
        centre = (u+v)/2
        target = t[:3,3]+(-20*t[:3,0] if p=='32054.dat' else 0)
        x,y = placed(np.array(lib.pin_axis(q)),m)
        axis = (y-x)/np.linalg.norm(y-x)
        overlap = sorted([(x-centre)@axis,(y-centre)@axis])
        if (np.linalg.norm(centre-target)>.01 or min(-overlap[0],overlap[1])<8 or
                max(np.linalg.norm(np.cross(a-x,axis)) for a in (u,v))>.01):
            raise ValueError(('Check socket and tip',body,shaft,overlap))
    if expected:
        raise ValueError(('Unverified joints',expected))
    print('Verified ten axle tips in 32054 stops and two swivel pin seats in 87082')


def drawing_depths():
    """Compare the section planes and visible ruler marks to the actual LDraw bores."""
    import numpy as np
    from assembly import lib, reference, placed
    plan, lines, _ = load(HERE)
    parts = {i:reference(row.split()) for i,row in lines.items()}
    steps = {s['id']:s for s in plan['steps']}

    def position(i, basis, hole=None):
        name,mat = parts[i]
        ends = lib.pin_axis(name) if hole is None else lib.holes(name)[hole]
        return placed(np.array(ends),np.linalg.inv(parts[basis][1])@mat)

    def check(actual, expected, key):
        if not np.allclose(actual,expected,atol=.002):
            raise ValueError((key,actual,expected))

    for key,pin,panel in [('panel-18',336,339),('panel-17',341,344)]:
        (ids,pull), = steps[key]['pull']
        check(ids,[panel],key)
        check(parts[pin][1][:3,:3].T@pull,[35,0,0],key)
        bore = position(panel,pin,4)
        check(bore,[[10,0,0],[30,0,0]],key)
        shoulder = max(position(pin+1,pin,0)[:,0])
        tip = max(position(pin,pin)[:,0])
        start = bore[0,0]+np.linalg.norm(pull)
        check([.4*(start-tip),.4*(start-shoulder)],[6,14],key)

    check(position(200,199,0),[[20,0,0],[40,0,0]],'cam')
    check(position(199,199),[[-39.5,0,0],[39.5,0,0]],'cam')
    for shaft, z in [(310,0),(311,20),(312,60)]:
        check(position(shaft,308),[[0,-49.5,z],[0,9.5,z]],'retainer')
    check(position(308,308,3),[[0,-10,40],[0,10,40]],'empty hole')
    check(position(256,256,0).mean(axis=0),[0,0,0],'ruler hole')
    check(parts[256][1][0,3],parts[208][1][0,3],'foot and mount')
    print('Cam, three slide axles, both 6 mm air gaps and 14 mm slides, ruler hole checked')


def directions():
    """Check the side of each fixed pin collar and the named rocker holes."""
    import re
    import numpy as np
    from assembly import lib, reference
    from pull import joints
    from connections import placed
    from fitting import ARROWS, joints as marked, tilt, arrows
    from pull import pull
    _, lines, frames = load(HERE)
    parts={}
    for i,line in lines.items():
        fields=line.split()
        p,m=reference(fields)
        parts[i]=(p[:-4],int(fields[1]),m)

    def row(part):
        p,c,m=part
        return p,c,m[:3,3],m[:3,:3]

    # Local X is the centre line of these pins. The annular shoulder must
    # stay on its own side of each receiving beam throughout the move.
    shoulder={'2780':0,'3673':0,'3749':-1,'43093':-1,'6558':-10,'32556':-10}
    seats=[]
    ids=list(parts)
    for i,j,_,_,ends in joints(lib,[row(x) for x in parts.values()]):
        p,_,m=parts[ids[i]]
        if p in shoulder:
            v=m[:3,0]
            offset=(np.mean(ends,axis=0)-m[:3,3])@v-shoulder[p]
            seats.append((ids[i],ids[j],v,offset))

    # Hole numbers and their occupants on both 9L rocker arms, counting upwards.
    for beam, pins in [(216,(219,217,231,218)),(223,(226,224,231,225))]:
        p,_,m=parts[beam]
        holes=placed(np.array(lib.holes(p+'.dat')),m).mean(axis=1)
        holes=holes[np.argsort(-holes[:,1])]
        for pin,n in zip(pins,[1,2,3,8]):
            if np.linalg.norm(holes[n-1,1:]-parts[pin][2][1:3,3])>.002:
                raise ValueError(('Rocker hole',beam,n,pin))
    names={'rocker':2,'other-rocker':2,'rocker-shaft-seat':1,'rocker-seat':3,'hinges':8}
    checks=0
    for f in frames:
        key=f.step['id']
        if key in names:
            for lines in f.step['text']:
                numbers=re.findall(r'\d+', ' '.join(lines))
                if [n for n in numbers if n!='9']!=[str(names[key])]:
                    raise ValueError(('Hole number',key,lines))
        deltas={i:np.array(v) for group,v in f.pull for i in group}
        if set(f.step.get('join',[]))-set(deltas):
            raise ValueError(('Partial group move',key))
        known=set(f.assembled)
        for pin,socket,v,side in seats:
            if pin in known and socket in known:
                motion=deltas.get(pin,np.zeros(3))-deltas.get(socket,np.zeros(3))
                if np.any(motion):
                    checks+=1
                    if side*(motion@v)>.01:
                        raise ValueError(('Reversed collar',key,pin,socket))
        if key in ARROWS:
            example=parts.copy()
            if key=='chute-seat':
                t=tilt(parts[192][2],30)
                for i in f.step['join']:
                    p,c,m=parts[i]
                    example[i]=(p,c,t@m)
            ids=list(f.before)+list(deltas)
            each=marked(joints,ids,key,example)
            view=[row(example[i]) for i in ids]
            # Generate straight insertion arrows for these actual peg/shaft joints.
            import pull as module
            module.joints=each
            try:
                arrows(pull,each,key)(lib,view,[([ids.index(i) for i in group],v)
                                                for group,v in f.pull if any(v)])
            finally:
                module.joints=joints
    print(f'{checks} collar approaches, {len(ARROWS)} multi-socket views and rocker hole numbers checked')


def references():
    """Keep the step numbers and the measured values in the captions current."""
    import re
    import batteries as change
    import trials
    plan, _, _ = load(HERE)
    number = {s['id']:n for n,s in enumerate(plan['steps'],1)}
    text = {s['id']:[' '.join(t) for t in s['text']] for s in plan['steps']}
    word = r'(?:step|trinn|шаг\w*|Schritt)'
    links = {'socket-three':['console-front'],'belt-motor':['brace-seat'],
             'drive-rollers-seat':['motor-side-close'],'return-rollers-seat':['return-side-close'],
             'touch-wire':['console-front'],'route':['feet-lock'],'thread':['straps'],'retainer':['retainer-seat'],
             'slider':['crank-seat','top-triangles-seat'],'lay-feeder':['close-loop'],
             'find-index':['lay-feeder'],'return':['index'],'release':['return','index'],
             'battery-back':['socket-three','battery-out','battery-aside','colour-wire']}
    for key,rows in text.items():
        for language,row in enumerate(rows):
            found = [int(n) for n in re.findall(word+r' (\d+)',row)]
            if found!=[number[k] for k in links.get(key,[])]:
                raise ValueError(('Step reference',key,language,found))
    ends = [number[k] for k in ('find-index','release','direction-belt','direction-gate')]
    for row in plan['reader']['use'][-1]:
        if [int(n) for n in re.findall(r'\d+',row)]!=ends:
            raise ValueError(('Trial steps',row))
    values = {'direction-start':[trials.START],
              'direction-belt':[trials.BELT,trials.POWER,trials.LINK],
              'direction-gate':[trials.GATE,trials.POWER,2,trials.GATE,trials.POWER,2],
              'battery-aside':[round(.4*change.PINS),1]}
    for key,expected in values.items():
        for row in text[key]:
            found = [int(n) for n in re.findall(r'(?<!EV)\d+',row)]
            if found!=expected:
                raise ValueError(('Caption values',key,found))
    print('Step references and measured values agree in all four languages')


def inventory(rows):
    """Reconcile colour and design, including separate battery and leads."""
    from collections import Counter
    sys.path.insert(0,str(ROOT/'tools'/'hole-marks'))
    from lengths import length
    colours = {0:'Black',1:'Blue',2:'Green',4:'Red',14:'Yellow',15:'White',19:'Tan',
               28:'Dark tan',71:'Light grey',72:'Dark grey'}
    used = Counter((shape,colours[c]) for n,step,shape,c,v in rows)
    if used.pop(('95646c01','White'),0) != 1:
        raise ValueError('Expected the EV3 with the rechargeable pack')
    used.update([('95646','White'),('95656','Light grey')])
    used.update((f'cable{n}','Black') for n in (25,35,35,50))
    if sum(used.values())!=392:
        raise ValueError('Check the physical count')
    for line in (HERE/'PARTS.md').read_text(encoding='utf8').splitlines():
        if not line.startswith('| ') or not line[2].isdigit():
            continue
        element,shape,c,description,size,count,stock = line[2:-2].split(' | ')
        if int(count)!=used.pop((shape,c),None) or int(count)>int(stock):
            raise ValueError(('Check the stock for element',element))
        if size!=(length(description) or '–'):
            raise ValueError(('Length',element,size))
    if used:
        raise ValueError(('Missing parts',used))
    print('392 items by design and colour including the pack and four leads')


def trays():
    """The reader's trays add up to the parts list and name the leads that the pictures show."""
    from illustrate import LEADS
    plan, _, _ = load(HERE)
    data = json.loads((SAVED/'model.json').read_text(encoding='utf8'))
    leads, total = {}, 0
    for spec,row in zip(plan['steps'],data['steps'],strict=True):
        for entry in row['parts'].split():
            code,count = entry.split(':')
            total += int(count)
            if code in LEADS:
                leads[spec['id']] = [LEADS[code],int(count)]
    if leads!=plan['leadTrays'] or total!=392:
        raise ValueError(('Reader trays',leads,total))
    print('Reader trays list 392 items, with the pack and the four leads shown in the pictures')


def drawings(model):
    import guidefiles
    import routine as shared
    from PIL import Image
    rows = shared.read_model(model)
    inventory(rows)
    data = json.loads((model.parent/'reader.json').read_text(encoding='utf8'))
    titles = guidefiles.Titles(ROOT/'ldraw'/'used-parts.zip')
    plan, parts, frames = load(HERE)
    summary = []
    for result,issues in [guidefiles.check_counts(rows,data,titles,'45544'),
                          guidefiles.check_size(rows,titles),guidefiles.check_texts(rows,data,titles)]:
        if issues:
            raise ValueError((result,issues))
        summary.append(result)
    if len(parts)!=387 or len(data['steps'])!=len(frames) or set(plan['sourcePages'])!={s['id'] for s in plan['steps']}:
        raise ValueError('Check size and page map')
    for frame, row in zip(frames, data['steps'], strict=True):
        key = frame.step['id']
        pages = [row['page'], *row.get('extraPages', [])]
        # The battery section is not in the manual.
        if frame.step.get('optional') and pages == [0]:
            continue
        if len(set(pages)) != len(pages) or any(not 3<=i<=115 for i in pages):
            raise ValueError(('Check pages',key,pages))
    if plan['extraPages'] != {'drive-rollers-outer':[21],'return-rollers-outer':[46],
                              'seat-hinges':[69,72]}:
        raise ValueError('Check merged source references')
    if set(plan['sections'])-{f.step['id'] for f in frames}:
        raise ValueError('Orphan section')
    for f in frames:
        spec = plan['sections'].get(f.step['id'])
        if spec and set([spec[0],*spec[1],*spec[2]])-set(f.assembled):
            raise ValueError(('Unplaced part in section',f.step['id']))
    for name in ['cover',*range(1,len(frames)+1)]:
        with Image.open(SAVED/f'{name}.webp') as image:
            if image.format!='WEBP' or max(image.size)<700:
                raise ValueError(('Small or missing image',name))
            image.verify()
    print(' · '.join(summary))


def components(model,index):
    """Expect a single machine, eight independent samples and one captive slider."""
    import geometry
    from joints import joints
    import collections
    geometry.init(str(ROOT/'ldraw'/'used-parts.zip'))
    rows = geometry.rows(model)
    edges = collections.defaultdict(set)
    pairs = [(j['male'],h['hole']) for j in joints(rows) for h in j['holes']]
    pairs += [(i+1,j+1) for i,j in geometry.welds(rows)]
    for i,j in pairs:
        edges[i].add(j)
        edges[j].add(i)
    expected = [frozenset(index[i] for i in range(n,n+4)) for n in range(1,33,4)]
    expected.append(frozenset(index[i] for i in range(308,318)))
    expected.append(frozenset(index.values()).difference(*expected))
    todo = set(index.values())
    while todo:
        stack = [todo.pop()]
        group = set(stack)
        while stack:
            children = edges[stack.pop()] & todo
            stack.extend(children)
            group.update(children)
            todo -= children
        if group not in expected:
            raise ValueError(('Unexpected loose components',sorted(group)[:12],len(group)))
        expected.remove(group)
    if expected:
        raise ValueError('Missing machine, sample or slider')
    print('One connected machine, eight samples of four pieces and one ten-piece loose gate')


def review(report, index):
    """Account for the final-position checker's assumptions and rerun disputed paths."""
    import re
    import motion
    model = OUTPUT/'models'/HERE.name/'model.ldr'
    components(model,index)
    findings = {c['check']: c for c in report['checks']}
    if any(c['status'] not in ('OK','LOOK','FAULT') for c in findings.values()):
        raise ValueError('Incomplete routine report')
    if '12 documented exceptions' not in findings['joints']['summary']:
        raise ValueError('Mismatched joint exceptions')
    expected_loose = {frozenset(index[i] for i in range(n,n+4)) for n in range(1,33,4)}
    expected_loose.add(frozenset(sorted(index[i] for i in range(308,318))[:4]))
    pivots = {(index[i],index[j]) for i,j in [(338,335),(343,340),(339,336),(344,341)]}
    for item in findings['joints']['findings']:
        text = item['text']
        ids = tuple(map(int,re.findall(r'#(\d+)',text)))
        if text.endswith('parts joined only to each other') and frozenset(ids) in expected_loose:
            expected_loose.remove(frozenset(ids))
        elif 'can turn or slide' in text and ids in pivots:
            pivots.remove(ids)
        else:
            raise ValueError(('New joint or volume finding',item))
    if expected_loose or pivots:
        raise ValueError(('Unexpected change to loose groups or swivels',expected_loose,pivots))
    print('Verified all loose components and four pivoting guide panels')
    for item in findings['pictures']['findings']:
        # The reader title image has its own check. It is not an assembly step.
        if item['level']!='LOOK' or item['text']!='1 picture no step uses: cover.webp':
            raise ValueError(item)
    for name in ('counts','hole names','texts','step size'):
        if findings[name]['findings']:
            raise ValueError((name,findings[name]['findings'][:6]))
    parts,plan,frames = motion.poses()
    motion.insertion(parts,frames)
    motion.drive(parts)
    motion.exposed(parts,frames)
    motion.presentation(parts)
    motion.feed(parts)
    motion.trial(parts)
    motion.guards(parts,frames)
    motion.cables(parts,plan,frames)
    motion.batteries(parts,plan)
    print('Full geometry, motion and guide checks passed')


if __name__ == '__main__':
    from argparse import ArgumentParser
    import os
    os.environ['OPENBLAS_NUM_THREADS'] = os.environ['OMP_NUM_THREADS'] = '1'
    sys.path.insert(0,str(ROUTINE))
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--full',action='store_true',help='Run geometry, insertion and sampled movement checks')
    args = parser.parse_args()
    subprocess.run([sys.executable, str(HERE/'illustrate.py'), '--check'], check=True)
    subprocess.run([sys.executable, str(HERE/'check_fit.py')], check=True)
    joint_seats()
    drawing_depths()
    directions()
    references()
    trays()
    model, ids = model_files()
    drawings(model)
    if args.full:
        results, ids = routine()
        review(results,ids)
