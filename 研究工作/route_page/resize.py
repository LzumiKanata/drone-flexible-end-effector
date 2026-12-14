from pathlib import Path
from shutil import copy2
from io import BytesIO
from zipfile import ZipFile
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph
from PIL import Image, PngImagePlugin
from pypdf import PdfReader,PdfWriter
import pypdfium2

here=Path(__file__).resolve().parent
outputs=here.parents[1]/'outputs'
old=outputs/'申报书_三处批注修订_2026-12-13'
dest=outputs/'申报书_总体路线整页版_2026-12-13'
title='创新项目申报表_40页总体路线整页版'
src=old/'创新项目申报表_40页批注修订版.docx'
art=here/'figures'

def paras(doc):
    return [Paragraph(n,doc._body) for n in doc._element.body.xpath('.//w:p')]

def layout():
    doc=Document(src)
    ps=paras(doc)
    find=lambda tag:next(p for p in ps if p.text.startswith(tag))
    sh=next(s for s in doc.inline_shapes if (s._inline.docPr.get('descr') or '').startswith('图 4-1 多模块'))
    p=Paragraph(sh._inline.xpath('ancestor::w:p')[0],doc._body)
    p.paragraph_format.line_spacing=1
    p.paragraph_format.space_before=Pt(0)
    p.paragraph_format.space_after=Pt(0)
    p.paragraph_format.keep_with_next=False
    p.paragraph_format.keep_together=True
    heading=find('4.1 总体实现路线')
    heading.paragraph_format.page_break_before=True
    heading.paragraph_format.keep_with_next=True
    heading.paragraph_format.space_before=Pt(0)
    heading.paragraph_format.space_after=Pt(1)
    heading.paragraph_format.line_spacing=1
    find('4、项目研究技术路线').paragraph_format.keep_with_next=False
    next(v for v in ps if v.text.startswith('(3)近壁气动补偿')).paragraph_format.page_break_before=True
    following=find('4.2 多模块自适应柔顺末端设计技术路线')
    following.paragraph_format.page_break_before=True
    height=Pt(float(sys.argv[2]) if len(sys.argv)>2 else 643)
    sh.height=height
    width=sh.width
    ref=sh._inline.xpath('.//a:blip')[0].get(qn('r:embed'))
    media=str(doc.part.related_parts[ref].partname).lstrip('/')
    mode=sys.argv[1] if len(sys.argv)>1 else 'relax'
    if mode in ('relax','tight','tail'):
        for label in ('经费与任务衔接','表 6-1'):
            find(label).paragraph_format.page_break_before=False
    if mode in ('relax','tight','tail'):
        budget=find('六、经费预算及使用计划')
        row=budget._p.xpath('ancestor::w:tr')[0]
        cant=row.trPr.find(qn('w:cantSplit'))
        if cant is not None:
            row.trPr.remove(cant)
    if mode in ('tight','tail'):
        start=ps.index(find('五、预期研究成果'))
        stop=ps.index(find('八、项目承担单位评议组意见'))
        for p1 in ps[start:stop]:
            if p1.text.strip() and len(p1.text)>45:
                p1.paragraph_format.line_spacing=1.06
                p1.paragraph_format.space_after=Pt(2)
        budget_index=ps.index(find('六、经费预算及使用计划'))
        for q in ps[budget_index-7:budget_index]:
            if not q.text.strip():
                q.paragraph_format.line_spacing=Pt(2)
                q.paragraph_format.space_after=Pt(0)
                q.paragraph_format.space_before=Pt(0)
        if mode=='tail':
            find('八、项目承担单位评议组意见').paragraph_format.page_break_before=True
    staged=here/'staged.docx'
    doc.save(staged)
    pdf=pypdfium2.PdfDocument(art/'图4-1.pdf')
    real=pdf[0].render(scale=3.1).to_pil().convert('RGB')
    w,h=real.size
    ratio=float(width)/height
    iw,ih=max(w,round(h*ratio)),max(h,round(w/ratio))
    canvas=Image.new('RGB',(iw,ih),'white')
    canvas.paste(real,((iw-w)//2,(ih-h)//2))
    meta=PngImagePlugin.PngInfo()
    meta.add_itxt('Ownership','项目团队')
    b=BytesIO()
    canvas.save(b,format='PNG',pnginfo=meta)
    (art/'图4-1.png').write_bytes(b.getvalue())
    dest.mkdir(exist_ok=True)
    with ZipFile(staged) as ref,ZipFile(dest/f'{title}.docx','w') as out:
        for v in ref.infolist():
            out.writestr(v,b.getvalue() if v.filename==media else ref.read(v))
    assert [v.text for v in paras(Document(src))]==[v.text for v in paras(Document(dest/f'{title}.docx'))]

def publish():
    raw=PdfReader(here/'render'/f'{title}.pdf')
    assert len(raw.pages)==40
    out=PdfWriter(clone_from=raw)
    out.add_metadata({'/Title':title,'/Ownership':'项目团队'})
    for label,tag in [('总体实现路线','4.1 总体实现路线'),('末端设计路线','4.2 多模块自适应柔顺末端设计技术路线'),
                      ('台架验证','核心台架对照试验因素'),('签批页','专家组签名')]:
        n=next(i for i,p in enumerate(raw.pages) if tag in p.extract_text())
        out.add_outline_item(label,n)
    out.write(dest/f'{title}.pdf')
    sources=dest/'总体路线图源'
    sources.mkdir(exist_ok=True)
    for ext in ('fodg','pdf','png'):copy2(art/f'图4-1.{ext}',sources)
    print('发布 40 页。')

if __name__=='__main__':
    (publish if '--publish' in sys.argv else layout)()
