"""bringin.py MODEL... : replace a guide's chapters in ev3lessons.yml with public.yml and copy its step drawings."""
# run with python3 (PIL); pictures become 256-colour PNGs with their credit notes
import re, sys
from multiprocessing import Pool
from pathlib import Path
from PIL import Image, ImageChops
from PIL.PngImagePlugin import PngInfo, iTXt
def poor(im,small):
    gap=ImageChops.difference(im,small.convert('RGB')); worst=ImageChops.lighter(ImageChops.lighter(*gap.split()[:2]),gap.split()[2])
    return sum(worst.histogram()[40:])>40
def shrink(src,out):
    im=Image.open(src); note=PngInfo()
    for k,v in im.text.items(): note.add_itxt(k,v) if isinstance(v,iTXt) else note.add_text(k,v)
    im=im.convert('RGB'); small=im.quantize(256,dither=Image.Dither.NONE)
    # Few pixels of a strong colour, such as the end of one blue pin, can lose their colour. Then try harder, or keep the full picture.
    if poor(im,small): small=im.quantize(256,kmeans=3,dither=Image.Dither.NONE)
    if poor(im,small): small=im
    small.save(out,optimize=True,pnginfo=note)
site=Path('studio/guides/lessons'); src=Path(__file__).resolve().parents[3] / Path('cad/lessons/geometry/models')
yml=site/'ev3lessons.yml'; text=yml.read_text(encoding='utf8')
for m in sys.argv[1:]:
    block=re.search(rf'(?ms)^{re.escape(m)}:\n.*?(?=^\S|\Z)',text); old=block[0]
    head=old[:re.search(r'(?m)^  chapters:',old).start()]
    head=re.sub(r'(?m)^  every:.*\n','',head)  # the plan names every author's page itself
    new=(src/m/'public.yml').read_text(encoding='utf8').rstrip('\n').split('\n')
    files=sorted((src/m/'steps').glob(f'{m}-step-*.png')); n=len(files)
    assert n==sum('- plate:' in l for l in new),f'{m}: {n} drawings, run redo.sh first'
    text=text.replace(old,head+'\n'.join(new)+'\n\n')
    for f in (site/'cad-tracked').glob(f'{m}-step-*.png'): f.unlink()
    with Pool(4) as pool: pool.starmap(shrink,[(f,site/'cad-tracked'/f.name) for f in files])
    yml.write_text(text.rstrip('\n')+'\n',encoding='utf8',newline='\n')
    print(m,n)
