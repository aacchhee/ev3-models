"""Length number for the parts box (rule 2.6), look as in LEGO's 45544 parts overview: blue number in a white square with a black border.
length(description): '15' for straight beams from 5 holes, '6' for axles from 3 studs, else None. The LDraw part's first line is the description.
badge(draw, x, y, n, font): square centred on (x, y). Run this file to test it: python lengths.py path/to/ldraw/parts"""
import re, sys
from pathlib import Path
BLUE=(0,85,191); BLACK=(0,0,0)
def length(text):
    t=re.sub(r'\s+',' ',text.lstrip('0 ~=').strip())
    m=re.match(r'Technic Beam (\d+)(?= x 0\.5|$| with|\s*\()',t)
    if m and int(m[1])>=5 and 'x 0.5' not in t and 'Bent' not in t: return m[1]
    m=re.match(r'Technic Axle (\d+(?:\.5)?)(?=$| |\()',t)
    if m and float(m[1])>=3: return m[1]
def of(parts,part): return length((Path(parts)/f'{part}.dat').read_text(errors='replace').split('\n')[0])
def badge(d,x,y,n,font,r=20):
    w=max(r,int(d.textlength(n,font=font)/2)+7); d.rectangle((x-w,y-w,x+w,y+w),fill='white',outline=BLACK,width=4); d.text((x,y),n,font=font,fill=BLUE,anchor='mm')
if __name__=='__main__':
    want={'32316':'5','32524':'7','40490':'9','32525':'11','41239':'13','32278':'15','32523':None,'60483':None,'32526':None,'32140':None,'32009':None,'32348':None,'32271':None,'64179':None,'4519':'3','3705':'4','32073':'5','3706':'6','44294':'7','3707':'8','60485':'9','3737':'10','3708':'12','32062':None,'87083':'4','2780':None,'6558':None}
    for p,w in want.items(): g=of(sys.argv[1],p); print(p,g,'' if g==w else f'EXPECTED {w}')
