from io import BytesIO
from pathlib import Path
from shutil import copy2
from zipfile import ZipFile

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph
from PIL import Image, PngImagePlugin
from lxml import etree
from pypdf import PdfReader, PdfWriter
import pypdfium2

here=Path(__file__).resolve().parent
root=here.parents[1]
outputs=root/'outputs'
older=outputs/'无图片版_40页研究整合版_2026-12-13'/'创新项目申报表_40页研究整合版.docx'
latest=outputs/'申报书_图表与版面修订_2026-12-13'/'创新项目申报表_40页图表修订版.docx'
dest=outputs/'申报书_三处批注修订_2026-12-13'
title='创新项目申报表_40页批注修订版'
source=here/'figures'
build=here/'render'
def item(parent,name):
    child=parent.find(qn(f'w:{name}'))
    if child is None:
        child=OxmlElement(f'w:{name}')
        parent.append(child)
    return child

def type_format(properties,size,bold,zh):
    fonts=item(properties,'rFonts')
    fonts.attrib.clear()
    for k,v in [('ascii','Times New Roman'),('hAnsi','Times New Roman'),('eastAsia',zh),('cs','Times New Roman')]:
        fonts.set(qn('w:'+k),v)
    for name,value in [('b','1' if bold else '0'),('bCs','1' if bold else '0'),('i','0'),('iCs','0'),
                       ('sz',str(round(2*size))),('szCs',str(round(2*size))),('color','202020')]:
        a=item(properties,name)
        a.attrib.clear()
        a.set(qn('w:val'),value)

def content(doc):
    return [Paragraph(n,doc._body) for n in doc._element.body.xpath('.//w:p')]

def imgparts(doc):
    matches={}
    for shape in doc.inline_shapes:
        name=shape._inline.docPr.get('descr','').replace(' ','').split('多模块柔顺',1)[0]
        for no in ('1-4','1-5','4-1'):
            if not name.startswith('图'+no) or name.startswith('图'+no+'0') or name.startswith('图'+no+'1') or name.startswith('图'+no+'2'):
                continue
            r_id=shape._inline.xpath('.//a:blip')[0].get(qn('r:embed'))
            matches[no]=(str(doc.part.related_parts[r_id].partname).lstrip('/'),shape)
    assert len(matches)==3
    return matches

def build_doc():
    dest.mkdir(exist_ok=True)
    doc=Document(latest)
    old=Document(older)
    paras=content(doc)
    a=next(i for i,p in enumerate(paras) if p.text.startswith('八、项目承担单位评议'))
    b=next(i for i,p in enumerate(paras) if '表格栏高不够可增加' in p.text)
    for i in range(a,b+1):
        p=paras[i]
        if not p.text.strip():
            continue
        bold=p.text.startswith(('八、','九、'))
        note=i==b
        size=13 if bold else 9.5 if note else 11
        zh='黑体' if bold else '宋体'
        type_format(item(p._p.get_or_add_pPr(),'rPr'),size,bold,zh)
        for run in p.runs:
            type_format(run._r.get_or_add_rPr(),size,bold,zh)
    staged=here/'staged.docx'
    doc.save(staged)
    latest_images=imgparts(doc)
    original_images=imgparts(old)
    swaps={}
    with ZipFile(older) as original:
        for no in ['1-4','1-5']:
            swaps[latest_images[no][0]]=original.read(original_images[no][0])
    pdf=pypdfium2.PdfDocument(source/'图4-1.pdf')
    assert len(pdf)==1
    im=pdf[0].render(scale=3.4).to_pil().convert('RGB')
    shape=latest_images['4-1'][1]
    ratio=shape.width/shape.height
    w,h=im.size
    cw,ch=max(w,round(h*ratio)),max(h,round(w/ratio))
    canvas=Image.new('RGB',(cw,ch),'white');canvas.paste(im,((cw-w)//2,(ch-h)//2))
    png=BytesIO()
    marker=PngImagePlugin.PngInfo();marker.add_itxt('Ownership','项目团队')
    canvas.save(png,format='PNG',pnginfo=marker)
    swaps[latest_images['4-1'][0]]=png.getvalue()
    (source/'图4-1.png').write_bytes(png.getvalue())
    with ZipFile(staged) as orig, ZipFile(dest/f'{title}.docx','w') as out:
        for i in orig.infolist():
            out.writestr(i,swaps.get(i.filename,orig.read(i)))
    actual=content(Document(dest/f'{title}.docx'))
    before=content(Document(latest))
    assert [p.text for p in actual]==[p.text for p in before]
    changed=[i for i,(x,y) in enumerate(zip(before,actual))
             if etree.tostring(x._p,method='c14n')!=etree.tostring(y._p,method='c14n')]
    assert changed and all(a<=i<=b for i in changed),changed
    assert len(Document(dest/f'{title}.docx').inline_shapes)==25

def publish():
    raw=PdfReader(build/f'{title}.pdf')
    assert len(raw.pages)==40
    for p in raw.pages:
        assert p.extract_text().strip()
    out=PdfWriter(clone_from=raw)
    out.add_metadata({'/Title':title,'/Ownership':'项目团队'})
    for label,text in [('前期数值对照','八个规定边界工况的模型抗滑余量'),('总体技术路线','4.1 总体实现路线'),
                       ('集成试验','核心台架对照试验因素'),('签批页','专家组签名')]:
        n=next(i for i,p in enumerate(raw.pages) if text in p.extract_text())
        out.add_outline_item(label,n)
    out.write(dest/f'{title}.pdf')
    art=dest/'本轮图源'
    art.mkdir(exist_ok=True)
    for suffix in ('fodg','pdf','png'): copy2(source/f'图4-1.{suffix}',art)
    original_figs=older.parent/'图源与仿真数据'
    for names in ('图1-4_边界模型.png','图1-5_配对模型.png','图1-4_可编辑数据.xlsx',
                  '边界模型CSV.csv','配对模型CSV.csv'):
        copy2(original_figs/names,art)
    print('40页，25张内嵌图，正文逐段一致；签批区字重字号及三张图已复核。')

if __name__=='__main__':
    import sys
    (publish if '--publish' in sys.argv else build_doc)()
