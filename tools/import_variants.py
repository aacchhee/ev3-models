"""Put set variants of our own robots beside the originals. Run in the public repo.
Source folders: build/set-variants/<robot>/ with model.json, cover.webp, steps/N.webp."""
import json,re,shutil
from pathlib import Path
SRC=Path('build/set-variants'); G=Path('studio/guides'); L=G/'lessons'
CORE=["One core set","Ett grunnsett","Один базовый набор","Ein Basis-Set"]
HOME=["Core and Home sets","Grunnsett og hjemmesett","Базовый и домашний наборы","Basis- und Home-Set"]
FIRST=["Original","Original","Исходная","Original"]
BOTH=["Core and expansion sets","Grunnsett og utvidelsessett","Базовый и ресурсный наборы","Basis- und Ergänzungsset"]
# robot: suffix, name and note of the variant, its set, then name and note of the original
V={
'upright-rover':('core',CORE,["The nose is built from grey beams, so no expansion set is needed.","Nesen er bygd av grå bjelker, så du trenger ikke utvidelsessettet.","Нос собран из серых балок, поэтому ресурсный набор не нужен.","Die Nase besteht aus grauen Balken, daher brauchst du kein Ergänzungsset."],'core',
  BOTH,["The nose has two curved black panels from the expansion set.","Nesen har to buede svarte paneler fra utvidelsessettet.","В носу стоят две изогнутые чёрные панели из ресурсного набора.","Die Nase hat zwei gebogene schwarze Paneele aus dem Ergänzungsset."]),
'twin-track-sled':('core',CORE,["The tracks have no rubber pads, so they grip less on a smooth floor.","Beltene har ingen gummiputer og får mindre grep på glatt gulv.","На гусеницах нет резиновых накладок, на гладком полу они держат хуже.","Die Ketten haben keine Gummipolster und greifen auf glattem Boden weniger."],'core',
  BOTH,["Red rubber pads give the tracks more grip.","Røde gummiputer gir beltene bedre grep.","Красные резиновые накладки улучшают сцепление гусениц.","Rote Gummipolster geben den Ketten mehr Halt."]),
'compact-maze-rover':('home',HOME,["Black wheels with 43 mm tyres from the Home set replace the narrow wheels.","Svarte hjul med 43 mm dekk fra hjemmesettet erstatter de smale hjulene.","Вместо узких колёс стоят чёрные колёса с шинами 43 мм из домашнего набора.","Schwarze Räder mit 43-mm-Reifen aus dem Home-Set ersetzen die schmalen Räder."],'two',
  FIRST,["Needs two narrow wheels that are in no EV3 set.","Trenger to smale hjul som ikke finnes i noe EV3-sett.","Нужны два узких колеса, которых нет ни в одном наборе EV3.","Braucht zwei schmale Räder, die in keinem EV3-Set liegen."]),
'frame-clock':('home',HOME,["Needs only a second grey frame besides one core set.","Trenger bare en ekstra grå ramme i tillegg til ett grunnsett.","Кроме базового набора нужна только вторая серая рамка.","Braucht außer einem Basis-Set nur einen zweiten grauen Rahmen."],'two',
  FIRST,["Also needs four thin links from the expansion set.","Trenger også fire tynne lenker fra utvidelsessettet.","Нужны ещё четыре тонкие тяги из ресурсного набора.","Braucht auch vier dünne Verbinder aus dem Ergänzungsset."]),
}
def rows(path,new):
    text=path.read_text(encoding='utf8').rstrip('\n')
    for key,value in new.items():
        text=re.sub(rf'^{re.escape(key)}:.*(?:\n  .*)*\n?','',text+'\n',flags=re.M).rstrip('\n')+f'\n{key}:{value}'
    path.write_text(text+'\n',encoding='utf8')
j=lambda v:json.dumps(v,ensure_ascii=False)
needs,sets,variants,ids={},{},{},[]
for robot,(suffix,name,about,which,first,firstAbout) in V.items():
    d=json.loads((SRC/robot/'model.json').read_text(encoding='utf8')); ID=f'{robot}-{suffix}'; ids.append(ID)
    assert d['variant_of']==robot
    out=Path('robots')/ID/'guide'; shutil.rmtree(out,ignore_errors=True); out.mkdir(parents=True)
    for i in range(len(d['steps'])): shutil.copyfile(SRC/robot/'steps'/f'{i+1}.webp',out/f'{i+1}.webp')
    shutil.copyfile(SRC/robot/'cover.webp',out/'cover.webp')
    m=dict(name=d['name'][0],variantOf=robot,kit=d['kit'],lesson='',ports=d['ports'],optional='',use=d['use'],credit=d['credit'],boxed=True,
           steps=[{'text':s['text'],'parts':s['parts']} for s in d['steps']])
    (out/'model.json').write_text(json.dumps(m,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    needs[ID]=' '+j(d['needs']); sets[ID]=' '+which
    variants[robot]=f'\n  name: {j(first)}\n  about: {j(firstAbout)}'
    variants[ID]=f'\n  name: {j(name)}\n  about: {j(about)}'
rows(L/'needs.yml',needs); rows(L/'sets.yml',sets); rows(L/'variants.yml',variants)
p=G/'status.yml'; s=p.read_text(encoding='utf8')
# Importing drawings supplies no review evidence. Even an existing variant needs a fresh check.
def remove_imported(match):
    return ', '.join(key for key in match[0].split(', ') if key not in ids)
s=re.sub(r'(?<=  models: \[)[^\]\n]+', remove_imported, s)
pending=re.search(r'(?m)^review-pending:\n  colour: red\n  text: .*\n  models: \[([^\]]*)\]',s)
if not pending:
    raise ValueError("Missing review-pending status")
s=s[:pending.start(1)]+', '.join([*filter(None,pending[1].split(', ')),*ids])+s[pending.end(1):]
p.write_text(s,encoding='utf8')
