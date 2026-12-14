from io import BytesIO
from pathlib import Path
from shutil import copy2
from zipfile import ZipFile
from docx import Document
from docx.oxml.ns import qn
from PIL import Image, PngImagePlugin
import pypdfium2

here=Path(__file__).resolve().parent
out=here.parents[1]/'outputs'
before=out/'申报书_总体路线整页版_2026-12-13'/'创新项目申报表_40页总体路线整页版.docx'
dest=out/'申报书_总体路线参考样式版_2026-12-13'
title='创新项目申报表_40页总体路线参考样式版'
sources=here/'figures'
dest.mkdir(exist_ok=True)
doc=Document(before)
shape=next(v for v in doc.inline_shapes if (v._inline.docPr.get('descr') or '').startswith('图 4-1 多模块'))
rid=shape._inline.xpath('.//a:blip')[0].get(qn('r:embed'))
name=str(doc.part.related_parts[rid].partname).lstrip('/')
f=pypdfium2.PdfDocument(sources/'图4-1.pdf')
im=f[0].render(scale=3.1).to_pil().convert('RGB')
w,h=im.size
ratio=float(shape.width)/shape.height
canvas=Image.new('RGB',(max(w,round(h*ratio)),max(h,round(w/ratio))),'white')
canvas.paste(im,((canvas.width-w)//2,(canvas.height-h)//2))
b=BytesIO()
tags=PngImagePlugin.PngInfo()
tags.add_itxt('Ownership','项目团队')
canvas.save(b,format='PNG',pnginfo=tags)
with ZipFile(before) as src,ZipFile(dest/f'{title}.docx','w') as dst:
    assert name in src.namelist()
    for entry in src.infolist():
        dst.writestr(entry,b.getvalue() if entry.filename==name else src.read(entry))
with ZipFile(before) as src,ZipFile(dest/f'{title}.docx') as dst:
    assert [n for n in src.namelist() if src.read(n)!=dst.read(n)]==[name]
art=dest/'总体路线图源'
art.mkdir(exist_ok=True)
(art/'图4-1.png').write_bytes(b.getvalue())
for ext in ('fodg','pdf'):
    copy2(sources/f'图4-1.{ext}',art)
