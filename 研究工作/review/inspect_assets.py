import json, math, collections, zipfile
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
from pypdf import PdfReader

OUT=Path(__file__).parent
c=json.loads((OUT/'catalog.json').read_text())
pdfs=[]
for v in c['unique']:
    if v['ext']!='.pdf': continue
    reader=PdfReader(v['blob'])
    lines=[]
    for i,p in enumerate(reader.pages):
        lines.append(f'\n### 第{i+1}页\n'+(p.extract_text() or ''))
    text=''.join(lines)
    (OUT/'text'/(v['hash'][:16]+'.txt')).write_text(text)
    pdfs.append({'hash':v['hash'][:16],'pages':len(reader.pages),'text_chars':len(text),'names':list(dict.fromkeys(v['names'])),'sources':list(dict.fromkeys(v['sources'])),'blob':v['blob']})
(OUT/'pdf_index.json').write_text(json.dumps(pdfs,ensure_ascii=False,indent=2))

font_path='/System/Library/Fonts/STHeiti Medium.ttc'
font=ImageFont.truetype(font_path,20)
imgs=[v for v in c['unique'] if v['ext']=='.png']
image_index=[]
for i,v in enumerate(imgs):
    p=Image.open(v['blob'])
    image_index.append({'i':i,'hash':v['hash'][:16],'names':list(dict.fromkeys(v['names'])),'sources':list(dict.fromkeys(v['sources'])),'size':p.size,'blob':v['blob']})
for start in range(0,len(imgs),12):
    canvas=Image.new('RGB',(2400,1900),'#eeeeee')
    draw=ImageDraw.Draw(canvas)
    for j,v in enumerate(imgs[start:start+12]):
        x=(j%3)*800;y=(j//3)*475
        img=Image.open(v['blob']).convert('RGB'); img.thumbnail((786,420))
        canvas.paste(img,(x+(800-img.width)//2,y))
        label=f'{start+j:03d} {Path(v["names"][0]).name}'
        draw.text((x+8,y+424),label[:52],font=font,fill='black')
        draw.text((x+8,y+448),v['hash'][:12],font=font,fill='#444444')
    canvas.save(OUT/f'sheet_{start//12:02d}.jpg',quality=90)
(OUT/'image_index.json').write_text(json.dumps(image_index,ensure_ascii=False,indent=2))
for v in pdfs:
    if v['pages']>1 or any('drawing' in n for n in v['names']):print(v)
print('图片数',len(imgs),'缩略图页数',math.ceil(len(imgs)/12))
