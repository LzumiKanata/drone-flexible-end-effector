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
before=base/'申报书_项目简介补齐版_2026-12-13'
src=next(before.glob('*.docx'))
dest=base/'申报书_项目简介修订版_2026-12-13'
title='创新项目申报表_40页项目简介修订版'
abstract=('已完成柔顺末端参数化建模、三足与中心探头的四接触建模及边界工况仿真。'
          '设计创新在于让三足负责支撑和抗滑，中心探头独立伸缩；即使总反力相同，也要同时校核足端抗滑余量和探头检测力窗，据此筛选预紧、刚度和突出量。'
          '拟先预试确认档位，再按三种末端、三级速度、三级姿态、每组合10次设计完整台架矩阵（270次），验证柔顺末端能否降低初触峰值、稳定探头力并减少滑移。')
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
    assert len(ps)>=1 and ps[0].text.startswith('面向桥侧')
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
    preview=next(i for i,t in enumerate(texts) if '已完成柔顺末端参数化建模' in t.replace(' ','').replace('\n',''))
    assert '稳定探头力并减少滑移' in texts[preview].replace(' ','').replace('\n','')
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
