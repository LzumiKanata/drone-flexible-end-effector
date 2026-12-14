from pathlib import Path
from PIL import Image, ImageDraw
import pypdfium2 as pdf
path=next(Path('work/revise_final/render').glob('*.pdf'))
d=pdf.PdfDocument(path)
for n in range(0,len(d),10):
 out=Image.new('RGB',(900,550),'#d2d8df')
 for i in range(n,min(n+10,len(d))):
    im=d[i].render(scale=0.27).to_pil().convert('RGB')
    x=(i-n)%5*180+9
    y=(i-n)//5*275+19
    out.paste(im,(x,y))
    ImageDraw.Draw(out).text((x,y+231),str(i+1),fill='black')
 out.save(f'work/revise_final/contact{n+1}.jpg')
