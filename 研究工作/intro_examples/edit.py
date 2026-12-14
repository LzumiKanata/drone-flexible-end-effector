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
before=base/'申报书_项目简介申报稿_2026-12-13'
src=next(before.glob('*.docx'))
dest=base/'申报书_项目简介对标修订版_2026-12-13'
title='创新项目申报表_项目简介对标修订版'
abstract='针对无人机桥梁壁面接触检测中的冲击、偏载与滑移问题，本项目拟研制三足支撑与中心探头协同的被动柔顺末端。基于前期参数化建模与四点接触仿真，研究探头分力对三足抗滑能力的影响，提出兼顾检测力窗与抗滑余量的载荷分流设计方法，结合双轴倾转与多源感知实现贴合及接触状态判断。拟试制样机，开展270次刚性、单轴弹性与复合柔顺末端台架对照，评价初触峰值、探头力稳定性和滑移边界，形成可标定的设计方法与验证依据。'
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
    assert len(ps)>=1 and ps[0].text.startswith('本项目拟研制')
    p=ps[0]
    index=next(i for i,v in enumerate(orig) if v._p is p._p)
    assert len(p.runs)==1
    p.runs[0].text=abstract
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
    preview=next(i for i,t in enumerate(texts) if '针对无人机桥梁壁面' in t.replace(' ','').replace('\n',''))
    assert '形成可标定的设计方法与验证依据' in texts[preview].replace(' ','').replace('\n','')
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
