"""csheet.py OUT.png COLS SIZE FILE... : contact sheet with numbers"""
import sys
from PIL import Image,ImageDraw
out,cols,size=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=sys.argv[4:]
W=Image.new('RGB',(cols*size,((len(F)+cols-1)//cols)*size),'white'); d=ImageDraw.Draw(W)
for i,f in enumerate(F):
    a=Image.open(f).convert('RGBA'); a.thumbnail((size-10,size-10)); x,y=(i%cols)*size,(i//cols)*size
    W.paste(a,(x+(size-a.width)//2,y+(size-a.height)//2),a); d.rectangle((x,y,x+size-1,y+size-1),outline='#999'); d.text((x+6,y+4),f.split('-')[-1][:-4],fill='red')
W.save(out)
