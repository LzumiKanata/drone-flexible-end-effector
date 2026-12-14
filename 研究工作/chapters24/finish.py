from collections import OrderedDict
from copy import deepcopy
from html import escape
from pathlib import Path
from shutil import copy2
from zipfile import ZipFile
import hashlib
import json
import sys

from PIL import Image
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt
from lxml import etree as E
from pypdf import PdfReader,PdfWriter
import ezdxf

WORK=Path(__file__).resolve().parent
ROOT=WORK.parents[1]
ART=WORK/'art'
INP=Path('/Users/projectuser/Downloads/2与4_配图重绘交接包/01_原始材料')
OUT=ROOT/'outputs/2与4_独立重绘版_2026-12-13'
PLAN={
  2:OrderedDict([(5,['2-1','2-2']),(13,['2-3']),(28,['2-4']),(45,['2-5'])]),
  4:OrderedDict([(12,['4-2','4-3']),(30,['4-4']),(40,['4-5']),(49,['4-6','4-7'])])
}
TITLES={2:'2_研究内容_重新配图版',4:'4_技术路线_重新配图版'}
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
OWNER='项目团队'


def section_type(properties):
    kind=properties.find(qn('w:type'))
    if kind is None:
        kind=OxmlElement('w:type')
        properties.insert(0,kind)
    kind.set(qn('w:val'),'nextPage')

def landscape(original):
    properties=deepcopy(original)
    section_type(properties)
    size=properties.find(qn('w:pgSz'))
    size.set(qn('w:w'),'16838')
    size.set(qn('w:h'),'11906')
    size.set(qn('w:orient'),'landscape')
    margin=properties.find(qn('w:pgMar'))
    for edge in ('left','right','top','bottom'):
        margin.set(qn('w:'+edge),'615')
    grid=properties.find(qn('w:docGrid'))
    if grid is not None: properties.remove(grid)
    return properties

def section_after(doc,anchor,properties):
    p=doc.add_paragraph()
    anchor.addnext(p._p)
    p.paragraph_format.space_before=Pt(0)
    p.paragraph_format.space_after=Pt(0)
    p.paragraph_format.line_spacing=Pt(2)
    p._p.get_or_add_pPr().append(deepcopy(properties))
    return p._p

def body_snapshot(filename):
    with ZipFile(filename) as f:
        root=E.fromstring(f.read('word/document.xml'))
    items=root.xpath('w:body/*[not(self::w:sectPr)]',namespaces=NS)
    return root,items

def same_original(source,output,figure_count):
    original,old=body_snapshot(source)
    current,new=body_snapshot(output)
    found=0
    changed=0
    canonical=lambda node:E.tostring(node,method='c14n',exclusive=True,with_comments=False)
    for p in new:
        if found<len(old) and canonical(p)==canonical(old[found]):
            found+=1
        else:
            assert p.xpath('.//w:drawing | ./w:pPr/w:sectPr',namespaces=NS),E.tostring(p)[:200]
            changed+=len(p.xpath('.//w:drawing',namespaces=NS))
    assert found==len(old),(found,len(old))
    assert changed==figure_count
    math={'m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
    assert [canonical(e) for e in original.xpath('//m:oMath',namespaces=math)]==[canonical(e) for e in current.xpath('//m:oMath',namespaces=math)]

def create_word(n,report):
    folder=OUT/f'{n}'
    folder.mkdir(parents=True,exist_ok=True)
    source=next(INP.glob(f'{n}(*.docx'))
    doc=Document(source)
    original=[p._p for p in doc.paragraphs]
    start_section=deepcopy(doc._element.body.sectPr)
    section_type(start_section)
    wide=landscape(start_section)
    ids=[fid for group in PLAN[n].values() for fid in group]
    report_index=json.loads((ART/'索引.json').read_text())
    for anchor,group in PLAN[n].items():
        after=section_after(doc,original[anchor],start_section)
        for j,fid in enumerate(group):
            fig=doc.add_paragraph()
            after.addnext(fig._p)
            after=fig._p
            fig.alignment=WD_ALIGN_PARAGRAPH.CENTER
            f=fig.paragraph_format
            f.space_after=Pt(0)
            f.space_before=Pt(0)
            f.line_spacing=1
            if j: f.page_break_before=True
            snap=OxmlElement('w:snapToGrid')
            snap.set(qn('w:val'),'0')
            fig._p.get_or_add_pPr().append(snap)
            inline=fig.add_run().add_picture(str(ART/'png'/f'{fid}.png'),width=Mm(258))._inline
            inline.docPr.set('descr',f'图 {fid} {report_index[fid]["title"]}')
        if anchor==len(original)-1:
            end=doc._element.body.sectPr
            end.getparent().replace(end,deepcopy(wide))
        else:
            section_after(doc,after,wide)
    doc.core_properties.keywords=OWNER
    name=folder/f'{TITLES[n]}.docx'
    doc.save(name)
    same_original(source,name,len(ids))
    report[n]={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
               'original_blocks_preserved':len(original),'figures':ids}

def deliver(n):
    folder=OUT/f'{n}'
    local=folder/'图源'
    local.mkdir(exist_ok=True)
    ids=[fid for group in PLAN[n].values() for fid in group]
    index=json.loads((ART/'索引.json').read_text())
    writer=PdfWriter()
    listing=[]
    for f in ids:
        svg=local/f'{f}.svg'
        png=local/f'{f}.png'
        copy2(ART/f'{f}.svg',svg)
        copy2(ART/'png'/f'{f}.png',png)
        svg_title=escape(index[f]['title'])
        pdf=PdfReader(ART/'pdf'/f'{f}.pdf')
        writer.add_page(pdf.pages[0])
        writer.add_outline_item(f'图{f} {index[f]["title"]}',len(writer.pages)-1)
        if index[f]['cad']:
            dxf=ART/f'{f}.dxf'
            d=ezdxf.readfile(dxf)
            audited=d.audit()
            assert not audited.errors,(f,audited.errors)
            assert {'VISIBLE','CENTER','DIM','BORDER'} <= {layer.dxf.name for layer in d.layers}
            copy2(dxf,local/f'{f}.dxf')
        listing.append(f'<section><img loading="lazy" src="图源/{f}.svg" alt="{svg_title}"><p><a href="图源/{f}.svg">图 {f} 矢量源</a>　<a href="图源/{f}.png">高清 PNG</a></p></section>')
    if n==2:
        model=ART/'2-2_三独立支足概念组件.step'
        copy2(model,local/model.name)
    writer.add_metadata({'/Title':f'《{n}》重绘图册','/Ownership':OWNER})
    writer.write(folder/f'{n}_重绘矢量图册.pdf')
    page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>重绘配图预览</title><style>body{margin:auto;padding:24px;background:#f3f6f8;max-width:1160px;font:16px system-ui}section{background:#fff;margin:20px 0;padding:10px}img{width:100%}p{padding:0 20px}a{color:#21516a}</style>'
    (folder/f'{n}_配图预览.html').write_text(page+f'<h1>《{n}》重绘配图</h1>'+''.join(listing),encoding='utf-8')
    copy2(WORK/'plates.py',local/'plates.py')
    copy2(WORK/'new_topology_projection.json',local/'new_topology_projection.json')

def publish():
    for n in (2,4):
        folder=OUT/f'{n}'
        report=json.loads((OUT/'内容核对.json').read_text())[str(n)]
        source=WORK/'render'/str(n)/f'{TITLES[n]}.pdf'
        reader=PdfReader(source)
        landscape_count=sum(float(p.mediabox.width)>float(p.mediabox.height) for p in reader.pages)
        assert landscape_count==len(report['figures']),(n,len(reader.pages),landscape_count)
        file=folder/f'{TITLES[n]}.pdf'
        metadata=PdfWriter(clone_from=reader)
        metadata.add_metadata({'/Title':TITLES[n],'/Ownership':OWNER})
        for k,(i,p) in enumerate((i,p) for i,p in enumerate(reader.pages) if p.mediabox.width>p.mediabox.height):
            ops=p.get_contents().operations
            drawn=[args[0] for args,op in ops if op==b'Do']
            resources=p['/Resources']['/XObject']
            used=[name for name in drawn if resources[name]['/Subtype']=='/Image']
            assert len(used)==1,(n,i,used)
            metadata.add_outline_item(f"图{report['figures'][k]}",i)
        metadata.write(file)
        print(n,len(reader.pages),'页',landscape_count,'页横版图',report['original_blocks_preserved'],'段原文逐项保留')

if __name__=='__main__':
    if '--publish' in sys.argv:
        publish()
    else:
        verification={}
        for n in (2,4):
            create_word(n,verification)
            deliver(n)
        (OUT/'内容核对.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2))
