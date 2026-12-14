from io import BytesIO
from pathlib import Path
from shutil import copy2
import re
import sys
from zipfile import ZipFile

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph
from PIL import Image, PngImagePlugin
from lxml import etree
from pypdf import PdfReader,PdfWriter

here=Path(__file__).resolve().parent
workspace=here.parents[1]
old=workspace/'outputs/无图片版_40页研究整合版_2026-12-13'
dest=workspace/'outputs/申报书_图表与版面修订_2026-12-13'
title='创新项目申报表_40页图表修订版'
src=old/'创新项目申报表_40页研究整合版.docx'
f=here/'figures'
arr={'1-4':'图21','1-5':'图22','4-1':'图4-1','4-4':'图4-4','4-5':'图4-5',
     '4-8':'图05','4-9':'图06','4-10':'图07','4-11':'图11','4-12':'图20'}

def build():
    doc=Document(src)
    old_content=[p.text for p in [Paragraph(n,doc._body) for n in doc._element.body.xpath('.//w:p')]]
    replacements={}
    for shape in doc.inline_shapes:
        match=re.match(r'图\s*([14]-\d+)\b',shape._inline.docPr.get('descr') or '')
        if match is None or match[1] not in arr:
            continue
        rid=shape._inline.xpath('.//a:blip')[0].get(qn('r:embed'))
        name=str(doc.part.related_parts[rid].partname).lstrip('/')
        with Image.open(f/f'{arr[match[1]]}.png') as original:
            image=original.convert('RGB')
        ratio=shape.width/shape.height
        w,h=image.size
        width=max(w,round(h*ratio))
        height=max(h,round(w/ratio))
        canvas=Image.new('RGB',(width,height),'white')
        canvas.paste(image,((width-w)//2,(height-h)//2))
        tag=PngImagePlugin.PngInfo()
        tag.add_itxt('Ownership','项目团队')
        data=BytesIO()
        canvas.save(data,format='PNG',pnginfo=tag)
        replacements[name]=data.getvalue()
    assert len(replacements)==len(arr)
    paras=[Paragraph(n,doc._body) for n in doc._element.body.xpath('.//w:p')]
    mode=sys.argv[1] if len(sys.argv)>1 else 'baseline'
    if mode=='balanced':
        # Let the flowcharts use the space available after the preceding paragraph.
        for shape in doc.inline_shapes:
            desc=shape._inline.docPr.get('descr') or ''
            if desc in {'图 4-3','图 2-2'}:
                node=shape._inline.xpath('ancestor::w:p')[0]
                Paragraph(node,doc._body).paragraph_format.page_break_before=False
        # Keep sparse continuation rows with enough adjacent material. Preserve all form entries.
        for p in paras:
            if p.text.startswith(('接触状态、信号','计算、台架和飞行验证','表 6-1')):
                p.paragraph_format.keep_with_next=True
    assert old_content==[p.text for p in paras]
    if mode=='baseline':
        archive_source=src
    else:
        archive_source=here/'staged.docx'
        doc.save(archive_source)
    dest.mkdir(exist_ok=True)
    with ZipFile(archive_source) as d, ZipFile(dest/f'{title}.docx','w') as z:
        for info in d.infolist():
            z.writestr(info,replacements.get(info.filename,d.read(info)))
    print('已替换图件',len(replacements))

def publish():
    raw=PdfReader(here/'render'/f'{title}.pdf')
    assert len(raw.pages)==40,len(raw.pages)
    out=PdfWriter(clone_from=raw)
    out.add_metadata({'/Title':title,'/Ownership':'项目团队'})
    for label,pattern in [('项目方案','随着低空经济与无人机'),('前期机械数值对照','八个规定边界工况的模型'),
                          ('技术路线','4.1 总体实现路线'),('台架验证','核心台架对照试验因素'),
                          ('经费预算','原稿分项预算合计')]:
        page=next(i for i,p in enumerate(raw.pages) if pattern in p.extract_text())
        out.add_outline_item(label,page)
    images=0
    for p in raw.pages:
        xobj=p['/Resources'].get('/XObject',{})
        content=p.get_contents()
        assert p.extract_text().strip() or (content is not None and content.operations)
        if content is not None:
            images+=sum(op==b'Do' and a[0] in xobj and xobj[a[0]].get('/Subtype')=='/Image' for a,op in content.operations)
    assert images==25,images
    out.write(dest/f'{title}.pdf')
    art=dest/'本轮图表源文件'
    art.mkdir(exist_ok=True)
    for k,n in arr.items(): copy2(f/f'{n}.png',art/f'图{k}.png')
    for n in ('图4-1','图4-4','图4-5'):
        for ext in ('fodg','pdf'): copy2(f/f'{n}.{ext}',art/f'{n}.{ext}')
    for n in ('数值图表_可编辑.xlsx','新版数值图_矢量图册.pdf','sources.json'):
        copy2(f/n,art/n)
    (art/'图源索引.txt').write_text('数值图册和工作簿中的内部图号与申报书编号对应：\n'+
       '\n'.join(f'{v} → 图{k}' for k,v in arr.items() if '-' not in v)+'\n')
    print('已核验40页、25处图片，10张已更新。')

if __name__=='__main__': (publish if '--publish' in sys.argv else build)()
