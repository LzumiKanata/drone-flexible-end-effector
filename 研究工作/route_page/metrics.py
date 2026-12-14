from pathlib import Path
import fitz
f=fitz.open(next(Path('work/route_page/render').glob('*.pdf')))
print('pages',len(f))
for i,p in enumerate(f):
    imgs=p.get_image_info()
    boxes=[b[:4] for b in p.get_text('blocks')]+[x['bbox'] for x in imgs]
    assert boxes
    if i in (19,20,21,22,23) or i>=34 or any(q['bbox'][3]-q['bbox'][1]>450 for q in imgs):
        print(i+1, round(min(b[1] for b in boxes)),round(max(b[3] for b in boxes)),len(p.get_text()),[(round(x['bbox'][0]),round(x['bbox'][1]),round(x['bbox'][2]),round(x['bbox'][3]),round(x['bbox'][3]-x['bbox'][1])) for x in imgs])
        if i in (20,21,22) or i>=35:
            p.get_pixmap(matrix=fitz.Matrix(.9,.9)).save(f'work/route_page/page{i+1}.png')
