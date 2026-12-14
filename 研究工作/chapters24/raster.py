from pathlib import Path
from PIL import Image,PngImagePlugin
from pypdf import PdfReader,PdfWriter
import pypdfium2
W=Path(__file__).resolve().parent
art=W/'art'
targets=sorted((art/'pdf').glob('*.pdf'))
art.joinpath('png').mkdir(exist_ok=True)
assert len(targets)==11
for fn in targets:
 with pypdfium2.PdfDocument(fn) as doc:
  assert len(doc)==1
  page=doc[0]
  width,height=page.get_size()
  assert abs(width-841.89)<2 and abs(height-595.28)<2,(fn,width,height)
  im=page.render(scale=3.2).to_pil().convert('RGB')
  meta=PngImagePlugin.PngInfo();meta.add_itxt('Ownership','项目团队')
  im.save(art/'png'/f'{fn.stem}.png',pnginfo=meta)
for j,subset in enumerate((targets[:5],targets[5:])):
 c=Image.new('RGB',(1560,770),'#ececec')
 for i,fn in enumerate(subset):
  im=Image.open(art/'png'/f'{fn.stem}.png');im.thumbnail((508,365))
  c.paste(im,(i%3*520+6,i//3*385+8))
 c.save(W/f'检查{j}.jpg',quality=93)
