"""Rebuild plates from an identified plan with the host repository's renderer."""
import sys, os, json, itertools
from pathlib import Path
import numpy as np
from collections import Counter,defaultdict
root=Path(os.environ.get('EV3_MODELS_SOURCE','.')).resolve()
sys.path[:0]=[str(root/p) for p in ('cad/variants','cad','tools/hole-marks','tools')]
import step_plan,assembly as g,pull,connections,keyed_leads as lead
if os.environ.get('EXTRA_ZIP'):g.lib=connections.Library(os.environ['EXTRA_ZIP'])
def tr(s):return s.split('|') if isinstance(s,str) else s
def dump(f,d):Path(f).write_text(json.dumps(d,indent=1,ensure_ascii=False,default=lambda x:x.tolist())+'\n')
def line(p,c,m):return '1 '+str(c)+' '+' '.join('0' if abs(v)<1e-6 else f'{v:.6f}'.rstrip('0').rstrip('.') for v in np.r_[m[:3,3],m[:3,:3].ravel()])+' '+p+'.dat'
def unpack(l):
 f=l.split();p,m=g.reference(f);return [p[:-4],int(f[1]),m]
def rows(ps):return [[p,c,m[:3,3].tolist(),m[:3,:3].ravel().tolist()] for p,c,m in ps]
def readldr(f):return {i:unpack(l) for i,l in step_plan.part_rows(Path(f).read_text().splitlines())}
def direction(d):
 return tr(['right|høyre|справа|rechts','below|undersiden|снизу|unten','front|forsiden|спереди|vorne','left|venstre|слева|links','above|oversiden|сверху|oben','back|baksiden|сзади|hinten'][int(np.argmax(np.r_[d,-d]))])
push='Fit from the {}.|Sett inn fra {}.|Вставьте {}.|Von {} einsetzen.'
class Guide:
 def __init__(self,key,title,ps,kit,ports,author,url,credit,eye):
  self.key=key;self.ps=ps;self.cad=Path('cad/licensed/geometry/models')/key;self.rob=Path('robots')/key
  self.cad.mkdir(parents=True,exist_ok=True);(self.rob/'guide').mkdir(parents=True,exist_ok=True)
  self.steps=[];self.done=[];self.h=defaultdict(list);self.eye=eye;self.chapter=None;self.routes={}
  self.meta=dict(name=title,designer=author,kit=kit,lesson=key,ports=ports,optional='',boxed=True,credit=tr(credit),use=[])
  self.url=url
  keys=list(ps)
  for a,b,d,p,q in pull.joints(g.lib,rows(ps.values())):
   i,j=keys[a],keys[b]
   v=d*np.sign(d@(np.mean(p,axis=0)-np.mean(q,axis=0)) or 1)
   self.h[i].append((j,v));self.h[j].append((i,-v))
 def add(self,refs,caption=None,axis=None,eye=None,only=None,join=None,key=None,**kw):
  refs=list(refs);join=join or [];before=self.done if only is None else only
  if only is not None:kw['only']=list(only)
  if join:kw['join']=join
  if self.chapter:kw['chapter']=tr(self.chapter);self.chapter=None
  moves=[];dirs=[]
  for i in (refs+join):
   links=[(j,v) for j,v in self.h[i] if j in before]
   if axis is not None:v=np.array(axis,float)
   elif links:v=links[0][1]
   else:continue
   if not np.any(v):continue
   v=v/np.linalg.norm(v)
   dirs.append(v)
   length=90
   if self.ps[i][0] in ('60485','3706','3707','3708','32073','3737','44294','55013','15462','87083'):length=170
   moves.append([[i],list(np.round(v*length,4))])
  if join and axis is not None:moves=[[join,list(np.array(axis)*120)]]
  if eye is None:
   eye=np.array(self.eye,float)
   if dirs:
    ax=dirs[0];idx=abs(ax).argmax()
    eye[idx]=np.sign(ax[idx])*max(.8,abs(eye[idx]))
   eye=eye.tolist()
  if not caption:
   if dirs and all(np.dot(v,dirs[0])>.99 for v in dirs) and max(abs(dirs[0]))>.99:
    caption=[s.format(t) for s,t in zip(tr(push),direction(dirs[0]))]
   else:caption='Match the coloured parts to the picture.|Legg de fargede delene som vist.|Расположите цветные детали по рисунку.|Lege die farbigen Teile wie im Bild an.'
  actions=tr(caption)
  assert len(actions)==4
  self.steps.append(dict(id=key or 'fit-'+str(refs[0]),refs=refs,eye=eye,pull=moves,text=[s.split('~') for s in actions],**kw))
  before.extend(refs+join)
 def wire(self,brick,dev,port,cm,via=None):
  port=str(port);a=lead.seated(self.ps[dev]);b=lead.seated(self.ps[brick],port)
  path=[(m[:3,3]+m[:3,2]*i).round(3).tolist() for m in (a,b) for i in (14,64)]
  if via is None:
   mid=np.mean([path[1],path[3]],axis=0);mid[1]=min(path[1][1],path[3][1])-65;via=[mid.tolist()]
  path=path[:2]+via+path[2:][::-1]
  prior=list(self.routes);self.routes[port]={'from':dev,'to':[brick,port],'cm':cm,'points':path,'colour':[901,902,904,907,906][len(prior)]}
  self.add([],f'{cm} cm to {port}. Keep the latch clear.|{cm} cm til {port}. Hold låsefliken fri.|Кабель {cm} см в порт {port}. Оставьте доступ к защёлке.|{cm} cm an {port}. Lass die Rastnase frei.',key='lead-'+port.lower(),routes=list(self.routes),fixedRoutes=prior,cables={str({25:11145,35:11146,50:11147}[cm]):1})
 def save(self):
  missing=set(self.ps)-set(self.done)
  assert not missing,missing
  lic=self.meta.get('license','Private study only')
  head='0 '+self.meta['name']+'\n0 Author: '+self.meta['designer']+'\n0 // '+self.url+'\n0 // '+self.meta['credit'][0]+'\n0 // '+lic+'\n'
  with (self.cad/'model.ldr').open('w') as f:
   f.write(head)
   for n,s in enumerate(self.steps):
    if n:f.write('0 STEP\n')
    for i in s['refs']:f.write('0 !BRICKSTUDIO ID '+str(i)+'\n'+line(*self.ps[i])+'\n')
  dump(self.cad/'plan.json',dict(format='lessons',reader=self.meta,cover=dict(refs=self.done,eye=self.eye),routes=self.routes,source='model.ldr',steps=self.steps))
  p,parts,frames=step_plan.load(self.cad)
  data=step_plan.reader(p,parts)
  for s,q in zip(self.steps,data['steps']):
   if 'chapter' in s:q['chapter']=s['chapter']
   for c in s.get('cables',{}):q['parts']=f'{c}-0:1'
  dump(self.rob/'guide/model.json',data)
  dump(self.rob/'robot.json',dict(name=self.meta['name'],guide='illustrated',model=str(self.cad/'model.ldr'),api=[self.key],boxedGuide=True))
  dump(self.rob/'profile.json',dict(id=self.key,group=self.meta['designer'],author=self.meta['designer'],url=self.url,kind='site',profiles=[dict(id=self.key,**{k:self.meta[k] for k in ['name','kit','ports','lesson','optional']})]))
  (self.rob/'parts.csv').write_text('design,quantity\n'+''.join(f'{p},{n}\n' for p,n in sorted(Counter([v[0] for v in self.ps.values()]+[c for s in self.steps for c in s.get('cables',{})]).items())))
  print(self.key,len(parts),len(frames))
def render(key):
 import draw
 from PIL import Image,ImageChops
 draw.PAL[70]='71432e';draw.PAL[28]='958a73'
 cad=Path('cad/licensed/geometry/models')/key;out=Path('robots')/key/'guide'
 plan,ls,fs=step_plan.load(cad);ps={i:unpack(v) for i,v in ls.items()}
 wire={}
 for label,r in plan['routes'].items():
  wire[label]=(lead.solid(draw,'lead'+label,*lead.lead(r,ps)),r['colour'],np.eye(4))
 def save(img,file):
  b=ImageChops.difference(img,Image.new('RGB',img.size,'white')).getbbox()
  if b:img=img.crop((max(0,b[0]-14),max(0,b[1]-14),min(img.width,b[2]+14),min(img.height,b[3]+14)))
  ex=Image.Exif();ex[0x8298]=plan['reader']['credit'][0]+' '+plan['reader'].get('license','Private')+' '+plan['reader']['name']
  img.save(file,quality=89,method=2,exif=ex)
 select=set(map(int,sys.argv[2:]))
 if not select or 0 in select:
  print(key,'cover',flush=True)
  items=[(*p,True) for p in list(ps.values())+list(wire.values())]
  save(draw.straight(items,plan['cover']['eye'],1200,920),out/'cover.webp')
 for n,f in enumerate(fs,1):
  if select and n not in select:continue
  file=out/f'{n}.webp'
  if not select and file.exists():continue
  s=f.step;before=f.before;ids=s['refs']+s.get('join',[])
  print(n,s['id'],flush=True)
  old=[ps[i] for i in before];off={i:np.array(v,float) for ii,v in f.pull for i in ii}
  new=[(*ps[i],off.get(i,np.zeros(3))) for i in ids]
  # A shaft stays flush with the arm while the half bush rises from below.
  def shifted(part,delta):
   a,c,m=part
   return a,c,g.shift(*delta)@m
  new=[(*shifted((a,c,m),f.end_offsets[k]),o) if k in f.end_offsets else (a,c,m,o)
       for k,(a,c,m,o) in zip(ids,new)]
  old=[shifted(part,f.start_offsets[k]) if k in f.start_offsets else part
       for k,part in zip(before,old)]
  scene=rows(old+[ps[i] for i in ids]);ar=[];rings=[]
  if off:
   mv=[([len(old)+ids.index(i) for i in ii],v) for ii,v in f.pull]
   try:ar=pull.pull(g.lib,scene,mv)[1]
   except ValueError as e:print('CHECK',e,flush=True)
   shifts=np.array([off.get(i,np.zeros(3)) for i in before+ids])
   rings=draw.marks(scene,shifts)
   if not ar:
    for i,v in off.items():
     if i!=ids[0] and s.get('join'):continue
     pt=ps[i][2][:3,3];ar.append((pt+.68*v,pt+.23*v))
  tags=[]
  for name in s.get('routes',[]):
   if name in s.get('fixedRoutes',[]):old.append(wire[name])
   else:
    new.append((*wire[name],np.zeros(3)))
    r=plan['routes'][name];tags.append((name,np.array(r['points'][-1]),0,-35,r['colour']))
  pic=None
  if off and os.getenv('AUTO') and not s.get('routes'):
   grouped=[([ps[i] for i in ii],v) for ii,v in f.pull]+[([ps[i] for i in ids if i not in off],[0.,0.,0.])]
   try:
    pic=draw.auto('/tmp/'+key+str(n)+'.png',n,old,grouped,s['eye'],whole=bool(s.get('join')),W=1500,H=1120,boxparts=[ps[i][:2] for i in s['refs']])
    print('VIEW',n,draw.REPORT[n],flush=True)
   except (ValueError,IndexError,KeyError,TypeError,ZeroDivisionError) as e:print('NEEDS VIEW',n,e,flush=True)
  if pic is None:
   pic=draw.step('/tmp/'+key+str(n)+'.png',n,old,new,s['eye'],arrows=ar,W=1040,H=850,rings=rings,boxparts=[ps[i][:2] for i in s['refs']],tags=tags)
  if n in (43,45):
   from PIL import ImageDraw
   items=[(*part,False) for part in old]+[(a,b,g.shift(*o)@c,True) for a,b,c,o in new]
   lo,hi=draw.frame(items,s['eye'],0,(0,-1,0))
   scale=min(960/(hi[0]-lo[0]),680/(hi[1]-lo[1]))
   cam=draw.camera(s['eye'])
   def pixel(v):return tuple(((cam@v)[:2]-(lo+hi)/2)*scale+[520,485])
   pen=ImageDraw.Draw(pic)
   for _,_,mat,delta in new:
    tip=mat[:3,3]+delta+[0,0,5 if n==43 else -5]
    for colour,width in [('white',6),('#00844f',3)]:
     for d in (np.array([6,0,0]),np.array([0,6,0])):
      pen.line([pixel(tip-d),pixel(tip+d)],colour,width)
  if n in (113,114,115):
   # Project the post hole and the captured section on the same camera as draw.step.
   from PIL import ImageDraw
   items=[(*part,False) for part in old]+[(a,b,c,True) for a,b,c,_ in new]
   lo,hi=draw.frame(items,s['eye'],0,(0,-1,0))
   scale=min(960/(hi[0]-lo[0]),680/(hi[1]-lo[1]))
   cam=draw.camera(s['eye'],(0,-1,0))
   def screen(v):return ((cam@v)[:2]-(lo+hi)/2)*scale+[520,485]
   post,end={113:(62,[203,262,-113]),114:(91,[-216,148,151]),115:(97,[41,222,234])}[n]
   a=screen(ps[post][2][:3,3]+[0,-80,0]);b=screen(end)
   pen=ImageDraw.Draw(pic)
   for i in range(0,20,2):
    p0=a+(b-a)*i/20;p1=a+(b-a)*(i+1)/20
    for colour,w in [('white',10),('#c3354a',6)]:pen.line([tuple(p0),tuple(p1)],colour,w)
   for x,y in [a,b]:
    for rad,col,w in [(22,'white',10),(22,'#c3354a',6)]:
     pen.ellipse([x-rad,y-rad,x+rad,y+rad],outline=col,width=w)
   from PIL import ImageFont
   cm=50 if n==115 else 35
   tile=Image.open('studio/guides/own/parts/'+('11147' if n==115 else '11146')+'-0.webp').convert('RGBA')
   tile.thumbnail((150,93))
   pen.rounded_rectangle((243,6,525,119),12,fill='#dff2e8',outline='#087453',width=2)
   pic.paste(tile,(252+(150-tile.width)//2,15+(93-tile.height)//2),tile)
   for y,t in [(39,'1×'),(84,str(cm)+' cm')]:
    pen.text((461,y),t,font=ImageFont.truetype('DejaVuSans-Bold.ttf',26),anchor='mm',fill='#16374a')
  save(pic,file)
if __name__=='__main__':render(sys.argv[1])
