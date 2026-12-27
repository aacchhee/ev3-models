import json,shutil,os,re
from pathlib import Path
SRC=Path('build/simple-sugo-standard-parts'); ID='simple-sugo-standard'
G=Path('studio/guides'); out=Path('robots')/ID/'guide'; shutil.rmtree(out,ignore_errors=True); out.mkdir(parents=True)
d=json.loads((SRC/'model.json').read_text())
steps=[]
for i,s in enumerate(d['steps']):
    shutil.copyfile(SRC/'steps'/f'{i+1}.webp',out/f'{i+1}.webp')
    row={'text':s['text'],'parts':s['parts']}
    if s.get('optional'): row['optional']=1 if i<33 else 2
    steps.append(row)
shutil.copyfile(SRC/'cover.webp',out/'cover.webp')
m=dict(name=d['name'],variantOf='simple-sugo',kit=d['kit'],lesson='simple-sugo',ports={k:{'colour':'color'}.get(v.split(',')[0],v.split(',')[0]) for k,v in d['ports'].items()},optional='D',projects=['flag'],use=d['use'],
 credit=["After Simple SuGo by Phil Malone, GEARS · © 2020 EV3Lessons.com · Changed to use core set parts · Drawings by Brick Studio with LDraw.org parts",
 "Etter Simple SuGo av Phil Malone, GEARS · © 2020 EV3Lessons.com · Endret til deler fra grunnsettet · Tegninger fra Brick Studio med deler fra LDraw.org",
 "По модели Simple SuGo, автор Phil Malone, GEARS · © 2020 EV3Lessons.com · Переделано под детали базового набора · Рисунки Brick Studio с деталями LDraw.org",
 "Nach Simple SuGo von Phil Malone, GEARS · © 2020 EV3Lessons.com · Für Teile des Basis-Sets geändert · Zeichnungen von Brick Studio mit Teilen von LDraw.org"],
 license=d['license'],boxed=True,extra=[["Extra: a second colour sensor","Ekstra: en fargesensor til","Дополнительно: второй датчик цвета","Extra: ein zweiter Farbsensor"],["Extra: a victory flag","Ekstra: et seiersflagg","Дополнительно: победный флаг","Extra: eine Siegesflagge"]],steps=steps)
(out/'model.json').write_text(json.dumps(m,ensure_ascii=False,indent=1)+'\n')
for f in out.iterdir(): f.chmod(0o644)
# The flag project has its texts in lessons/projects.yml.
p=G/'lessons/projects.yml'; t=p.read_text(); f=json.loads((SRC/'flag-project.json').read_text())
j=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':'))
t=re.sub(r'\n  flag:\n(    .*\n)+',lambda _:'\n  flag:\n'+''.join(f'    {k}: {j(f[k])}\n' for k in('name','setup','task','check')),t); p.write_text(t)
