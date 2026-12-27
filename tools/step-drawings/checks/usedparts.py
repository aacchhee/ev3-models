"""usedparts.py LIBRARY.zip OUT.zip MODELS_FOLDER: a small copy of the LDraw library with only the files that the models use (and what those files use).
Enough to draw and check all models in the folder. A model with a new part needs the full library from library.ldraw.org/library/updates/complete.zip."""
import sys, zipfile
from pathlib import Path
src=zipfile.ZipFile(sys.argv[1]); names={}
for n in src.namelist(): names.setdefault(n.lower(),n)
def find(ref):
    r=ref.replace('\\','/').lower()
    return next((names[p+r] for p in ('ldraw/parts/','ldraw/p/','ldraw/models/','parts/','p/') if p+r in names),None)
def refs(text): return {l.split(None,14)[14].strip() for l in text.splitlines() if l.startswith('1 ') and len(l.split(None,14))==15}
todo=set()
for f in Path(sys.argv[3]).rglob('*.ldr'): todo|=refs(f.read_text(encoding='utf-8-sig',errors='replace'))
keep={n for k,n in names.items() if k.count('/')<=1 and not k.endswith('/')}; done=set()
while todo:
    r=todo.pop()
    if r.lower() in done: continue
    done.add(r.lower()); n=find(r)
    if n: keep.add(n); todo|=refs(src.read(n).decode('utf-8','replace'))
with zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED) as out:
    for n in sorted(keep): out.writestr(zipfile.ZipInfo(n,(2026,11,29,0,0,0)),src.read(n),zipfile.ZIP_DEFLATED)
print(len(keep),'files')
