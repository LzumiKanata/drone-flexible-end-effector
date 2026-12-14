from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from PIL import Image,ImageDraw
from lxml import etree as E
import re,sys
root=Path.cwd()
sys.path.insert(0,str(root/'work/v2_figure_review'))
from update_word import xpath,text
out=root/'work/v2_all_figures'
with ZipFile(next((root/'outputs/申报表V2_工程图修订_2026-12-12').glob('*.docx'))) as z:
 doc=E.fromstring(z.read('word/document.xml'))
 rel={r.get('Id'):r.get('Target') for r in E.fromstring(z.read('word/_rels/document.xml.rels'))}
 items={}
 for p in xpath(doc,'//w:body//w:p'):
  b=xpath(p,'.//a:blip/@r:embed')
  if b: media=rel[b[-1]]
  m=re.match(r'^图(\d+)\s{2}',text(p))
  if m: items[int(m[1])]=("word/"+media,text(p))
 sizes = [2,3,4,8,9,10,15,17,18,21]
 for k in range(2):
  ids=sizes[k*5:k*5+5]
  sheet=Image.new('RGB',(1120,960),'#eee')
  draw=ImageDraw.Draw(sheet)
  for i,n in enumerate(ids):
   media, title=items[n]
   pic=Image.open(BytesIO(z.read(media))).convert('RGB')
   pic.thumbnail((535,288))
   x,y=560*(i%2),320*(i//2)
   sheet.paste(pic,(x+(560-pic.width)//2,y+19))
   draw.text((x+12,y+3),f'Fig {n} {media}',fill='black')
   print(n,media,title)
  sheet.save(out/f'proof{k}.png')
 for i,t in enumerate(xpath(doc,'//w:tbl')):
  cells=[text(c)[:38] for c in xpath(t,'./w:tr[1]/w:tc')]
  print(i, len(xpath(t,'./w:tr')), cells, bool(xpath(t,'./w:tr[1]/w:trPr/w:tblHeader')))
