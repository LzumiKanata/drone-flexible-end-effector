from pathlib import Path
from PIL import Image,ImageChops,ImageDraw
from pypdf import PdfReader
import json
R=Path(__file__).resolve().parent;old=R.parent/'final40/render_final';new=R/'render1';changed=[]
assert len(PdfReader(new/'创新项目申报书_40页研究深化版.pdf').pages)==40
for i in range(1,41):
 a=Image.open(old/f'page-{i}.png').convert('RGB');b=Image.open(new/f'page-{i}.png').convert('RGB')
 if a.size!=b.size or ImageChops.difference(a,b).getbbox():changed.append(i)
for start in range(0,len(changed),4):
 sheet=Image.new('RGB',(1818,2634),'#eeeeee');d=ImageDraw.Draw(sheet)
 for j,i in enumerate(changed[start:start+4]):
  x=j%2*909;y=j//2*1317;d.text((x+15,y+5),f'Updated page {i}',fill='black');sheet.paste(Image.open(new/f'page-{i}.png'),(x,y+30))
 sheet.save(new/f'review-{start//4+1}.jpg',quality=88)
(R/'visual_review.json').write_text(json.dumps(dict(pages=40,changed_pages=changed,unchanged_pages_pixel_identical=True),ensure_ascii=False,indent=2));print('改动页',changed)
