"""Generate the four print guides from the same plan and lesson texts as the reader."""
from pathlib import Path
import json,collections
root=Path('robots/ball-staircase')
D=Path('studio/guides')
plan=json.loads((root/'cad/plan.json').read_text())
import yaml
def T(x):
 return x.split('|')
def doc(n):
 return yaml.safe_load((D/(n+'.yml')).read_text())
key=root.name
r=plan['reader']
titles=doc('labels')[key]
needs=list(zip(*(v.splitlines() for v in doc('lessons/needs')[key])))
features=doc('lessons/overviews')[key][:3]
activities=doc('lessons/projects')['activities']
projects={n:[activities[n][x] for x in ('name','setup','task','check')] for n in r['projects']}
legend=T('Red means that this guide still needs checking. No real build recorded.|Rødt betyr at veiledningen fortsatt må sjekkes. Ingen bygging med ekte klosser er registrert.|Красный знак означает, что инструкция ещё требует проверки. Сборка из настоящих деталей не подтверждена.|Rot bedeutet, dass diese Anleitung noch geprüft werden muss. Ein echter Aufbau ist bisher nicht bestätigt.')
credit=T('Illustrations by Andrey Chesnokov|Illustrasjoner av Andrey Chesnokov|Иллюстрации Андрея Чеснокова|Zeichnungen von Andrey Chesnokov')

data=json.loads((root/'guide/model.json').read_text())
lengths=json.loads((D/'lengths.json').read_text())
parts=collections.Counter()
for s in data['steps']:
 for k in s['parts'].split():
  p,n=k.split(':')
  parts[p]+=int(n)
def tray(t):
 text=[]
 for k,n in t.items():
  p=k.split('-')[0]
  length=lengths[p]
  badge=f' <img src="../../studio/guides/length-{length}.svg" width="25" alt="{length}">' if length else ''
  text.append(f'<img src="../../studio/guides/own/parts/{k}.webp" width="73" alt="{p}"> **{n}×** {p}'+badge)
 return '  '.join(text)
(root/'PARTS.md').write_text('# 45544 · 169 + 2\n\n'+'\n\n'.join(tray({k:v}) for k,v in sorted(parts.items()))+'\n\n**A** 50 cm · **1** 35 cm\n\n'+'\n\n'.join(needs[1]+needs[2])+'\n')
for i,suffix in enumerate(['','.nb','.ru','.de']):
 title=titles[i]
 section=lambda words: T(words)[i]
 links=' · '.join(f'[{x.upper()}](GUIDE{y}.md)' for x,y in zip(['en','nb','ru','de'],['','.nb','.ru','.de']))
 lines=['# '+title,links,'## 0 · '+section('Overview|Oversikt|Обзор|Überblick'),'![45544](guide/cover.webp)', '🔴 ★★★ · 136 '+section('build steps + 6 service steps|byggetrinn + 6 vedlikeholdstrinn|шагов сборки + 6 шагов обслуживания|Bauschritte + 6 Wartungsschritte')+' · [169 + 2](PARTS.md)',legend[i],r['use'][0][i],needs[0][i],needs[1][i],needs[2][i], '**'+r['use'][1][i]+'**',*[x[i] for x in [r['use'][2],r['use'][4]]],'![⚙](guide/72.webp)',*['- '+a[i] for a in features],r['credit'][i]+' · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · [SOURCES](SOURCES.md) · [LDraw](../../ldraw/AUTHORS.md)',credit[i]]
 for n,s in enumerate(data['steps'],1):
  if n==137:lines.append("## "+section("Change the batteries|Bytt batteriene|Замена батареек|Batterien wechseln"))
  t={k:int(v) for k,v in (p.split(':') for p in s['parts'].split())}
  lines.extend([f'## {n} / {136 if n<=136 else 142}',f'![{n}](guide/{n}.webp)',tray(t),'\n'.join(f'{j}. {line}' for j,line in enumerate(s['text'][i].splitlines(),1))])
  if n==136: lines.append('['+section('Report a problem|Meld fra om et problem|Сообщить о проблеме|Problem melden')+'](https://github.com/aacchhee/ev3-models/issues/new?title=Ball%20Staircase)')

 lines.append('## '+section('Projects|Prosjekter|Проекты|Projekte'))
 lines+=['### '+section('Set up|Gjør klart|Подготовка|Vorbereitung'),r['use'][3][i]]
 for k,a in projects.items():
  lines+=['### '+a[0][i],a[1][i],a[2][i],a[3][i]]
 lines.append('## '+section('Model files|Modellfiler|Файлы модели|Modelldateien'))
 lines.append(' · '.join(f'[{n}.py]({n}.py)' for n in ['count','pace','release']))
 (root/('GUIDE'+suffix+'.md')).write_text('\n\n'.join(filter(None,lines))+'\n')
