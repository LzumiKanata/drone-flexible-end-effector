from pathlib import Path
from shutil import copytree
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.text.paragraph import Paragraph
from lxml import etree
from pypdf import PdfReader,PdfWriter

here=Path(__file__).resolve().parent
base=here.parents[1]/'outputs'
before=base/'申报书_总体路线参考样式版_2026-12-13'
src=next(before.glob('*.docx'))
dest=base/'申报书_项目简介补齐版_2026-12-13'
title='创新项目申报表_40页项目简介补齐版'
abstract=('面向桥侧、桥墩曲面及箱梁内壁接触检测，针对初触冲击、贴合不稳和探头力波动，拟研制三足柔顺支撑、中心探头独立伸缩和双轴被动对准的末端。'
          '建立四接触模型，分析三足与探头的载荷分配，同时约束支足抗滑和探头检测力，并结合多源感知研究近壁气动补偿。'
          '拟开展270次同工况台架对照，比较刚性、单轴弹性和多模块柔顺末端的冲击峰值、稳态力误差及滑移，交付样机、参数范围和稳定接触工况图。')
assert len(abstract)<=200

def paragraphs(d):
    return [Paragraph(n,d._body) for n in d._element.body.xpath('.//w:p')]

def build():
    d=Document(src)
    orig=paragraphs(d)
    marker=next(p for p in orig if p.text.strip()=='项目简介')
    row=marker._p.xpath('ancestor::w:tr')[0]
    cell=row.tc_lst[1]
    ps=[Paragraph(n,d._body) for n in cell.p_lst]
    assert len(ps)>=1 and all(not p.text.strip() for p in ps)
    p=ps[0]
    index=next(i for i,v in enumerate(orig) if v._p is p._p)
    p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    fmt=p.paragraph_format
    fmt.space_before=Pt(0)
    fmt.space_after=Pt(0)
    fmt.first_line_indent=Pt(0)
    fmt.line_spacing=Pt(14.5)
    fmt.keep_together=True
    r=p.add_run(abstract)
    r.font.name='Times New Roman'
    r.font.size=Pt(10.5)
    r.font.bold=False
    r.font.italic=False
    r.font.color.rgb=RGBColor.from_string('202020')
    rf=r._r.get_or_add_rPr().rFonts
    rf.set(qn('w:eastAsia'),'宋体')
    for p in ps[1:]:
        p.paragraph_format.space_before=Pt(0)
        p.paragraph_format.space_after=Pt(0)
        p.paragraph_format.line_spacing=Pt(1)
    dest.mkdir(exist_ok=True)
    d.save(dest/f'{title}.docx')
    n=paragraphs(Document(dest/f'{title}.docx'))
    previous=paragraphs(Document(src))
    assert len(n)==len(previous) and n[index].text==abstract
    changed=[i for i,(a,b) in enumerate(zip(previous,n)) if a.text!=b.text]
    assert changed==[index]
    print('简介字符数（含标点）',len(abstract))

def publish():
    raw=PdfReader(here/'render'/f'{title}.pdf')
    assert len(raw.pages)==40,len(raw.pages)
    texts=[p.extract_text() for p in raw.pages]
    preview=next(i for i,t in enumerate(texts) if '针对初触冲击' in t.replace(' ','').replace('\n',''))
    assert '稳定接触工况图' in texts[preview].replace(' ','').replace('\n','')
    assert '4.1 总体实现路线' in texts[21]
    assert all(t.strip() for t in texts)
    result=PdfWriter(clone_from=raw)
    result.add_metadata({'/Title':title,'/Ownership':'项目团队'})
    result.add_outline_item('项目简介',preview)
    for label,p in [('总体实现路线',21),('签批页',39)]:
        result.add_outline_item(label,p)
    result.write(dest/f'{title}.pdf')
    copytree(before/'总体路线图源',dest/'总体路线图源',dirs_exist_ok=True)
    print('简介页',preview+1,'总页数',len(raw.pages))
if __name__=='__main__':
    import sys
    (publish if '--publish' in sys.argv else build)()
