from pathlib import Path
import re, math, json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs/组长竞选学习资料_2026-12-09'

def font(style,size,bold=False):
    style.font.name='Times New Roman';style.font.size=Pt(size);style.font.bold=bold
    pr=style.element.get_or_add_rPr()
    f=pr.find(qn('w:rFonts'))
    if f is None:f=OxmlElement('w:rFonts');pr.insert(0,f)
    for a in list(f.attrib):
        if 'Theme' in a:del f.attrib[a]
    f.set(qn('w:eastAsia'),'Songti SC')
    style.font.color.rgb=RGBColor(0,0,0)

def link(p,url,label="原文链接"):
    rid=p.part.relate_to(url,RT.HYPERLINK,is_external=True)
    h=OxmlElement('w:hyperlink');h.set(qn('r:id'),rid)
    r=OxmlElement('w:r');pr=OxmlElement('w:rPr')
    col=OxmlElement('w:color');col.set(qn('w:val'),'333333');pr.append(col)
    ul=OxmlElement('w:u');ul.set(qn('w:val'),'single');pr.append(ul)
    r.append(pr);t=OxmlElement('w:t');t.text=label;r.append(t);h.append(r);p._p.append(h)

def content(p,text):
    urls=re.compile(r'\[([^\]]+)\]\((https?://[^\s)]+)\)|(https?://[^\s]+)')
    position=0
    for match in urls.finditer(text):
        p.add_run(text[position:match.start()])
        if match.group(3):
            link(p,match.group(3))
        else:
            link(p,match.group(2),match.group(1))
        position=match.end()
    p.add_run(text[position:])

def add_figure(doc, text, name):
    description, relative_path = re.fullmatch(r'!\[([^\]]+)\]\(([^)]+)\)',text).groups()
    image_path = OUT / relative_path
    with Image.open(image_path) as raster:
        image_width, image_height = raster.size
    width = min(16.6, 8.3*image_width/image_height)
    paragraph = doc.add_paragraph()
    paragraph.alignment = 1
    paragraph.paragraph_format.keep_with_next = True
    paragraph.paragraph_format.space_before = Pt(3)
    paragraph.paragraph_format.space_after = Pt(5)
    paragraph.paragraph_format.line_spacing = 1.0
    feature = paragraph.add_run().add_picture(str(image_path), width=Cm(width))
    feature._inline.docPr.set('descr',description)

def table(doc,lines):
    rows=[[x.strip() for x in l.strip().strip('|').split('|')] for l in lines]
    rows=[r for r in rows if not all(re.fullmatch(r'[:\- ]+',x) for x in r)]
    t=doc.add_table(rows=0,cols=len(rows[0]));t.autofit=False
    n=len(rows[0]); widths={3:[3.4,6.0,7.6],4:[3.6,4.7,4.4,4.3],5:[3.1,2.1,3.05,3.25,5.5]}.get(n,[17/n]*n)
    # Table grid and cell widths must agree for deterministic pagination.
    for c,w in zip(t.columns,widths):c.width=Cm(w)
    for i,row in enumerate(rows):
        cells=t.add_row().cells
        for j,(cell,txt) in enumerate(zip(cells,row)):
            cell.width=Cm(widths[j]);p=cell.paragraphs[0];content(p,txt)
            p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(4)
            p.paragraph_format.line_spacing=1.15
            for r in p.runs:r.font.size=Pt(10.5);r.bold=(i==0)
            tcpr=cell._tc.get_or_add_tcPr()
            margin=OxmlElement('w:tcMar')
            for side in ['top','left','bottom','right']:
                e=OxmlElement('w:'+side);e.set(qn('w:w'),'80');e.set(qn('w:type'),'dxa');margin.append(e)
            tcpr.append(margin)
            if i==0:
                sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'EEEEEE');tcpr.append(sh)
        trpr=t.rows[-1]._tr.get_or_add_trPr()
        no=OxmlElement('w:cantSplit');trpr.append(no)
        if i==0:
            e=OxmlElement('w:tblHeader');trpr.append(e)
            for c in cells:c.paragraphs[0].paragraph_format.keep_with_next=True
    props=t._tbl.tblPr; borders=OxmlElement('w:tblBorders')
    for side in ['top','left','bottom','right','insideH','insideV']:
        e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'BBBBBB');borders.append(e)
    props.append(borders)
    doc.add_paragraph().paragraph_format.space_after=Pt(0)

stats=[]
for src in sorted(OUT.glob('0[123]_*.md')):
    doc=Document();sec=doc.sections[0]
    sec.page_width=Cm(21);sec.page_height=Cm(29.7)
    sec.top_margin=Cm(1.9);sec.bottom_margin=Cm(1.9);sec.left_margin=Cm(2);sec.right_margin=Cm(2)
    sec.header_distance=Cm(.8);sec.footer_distance=Cm(.8)
    for name,size,bold in [('Normal',11.5,False),('Title',19,True),('Heading 1',15,True),('Heading 2',12.5,True),('Heading 3',11.5,True),('Caption',10,False)]:
        font(doc.styles[name],size,bold)
    for s in ['Normal','Heading 1','Heading 2','Heading 3']:
        pf=doc.styles[s].paragraph_format
        pf.line_spacing=1.25;pf.space_after=Pt(6);pf.widow_control=True
        if s!='Normal':pf.space_before=Pt(12);pf.keep_with_next=True
    for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):border.set(qn('w:val'),'nil')
    hp=sec.header.paragraphs[0];hp.text='无人机桥梁接触检测  /  组会学习资料';hp.style=doc.styles['Normal']
    for r in hp.runs:r.font.size=Pt(9);r.font.color.rgb=RGBColor(90,90,90)
    fp=sec.footer.paragraphs[0];fp.alignment=1
    fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');fp._p.append(fld)
    doc.core_properties.title=src.stem
    doc.core_properties.author='项目团队';doc.core_properties.keywords='项目团队'
    doc.core_properties.subject='项目系统学习与组会准备'
    doc.core_properties.comments='归属标记用于本资料的整理与表达，不声明外部论文、公式或软件归个人所有。'
    quick=src.name.startswith('03_')
    if quick:
        doc.styles['Normal'].font.size=Pt(11)
        doc.styles['Normal'].paragraph_format.line_spacing=1.10
        doc.styles['Normal'].paragraph_format.space_after=Pt(4)
        doc.styles['Heading 1'].font.size=Pt(13)
        doc.styles['Heading 1'].paragraph_format.space_before=Pt(8)
        doc.styles['Heading 1'].paragraph_format.space_after=Pt(4)
    lines=src.read_text().splitlines();i=0
    while i<len(lines):
        l=lines[i].strip()
        if not l or l.startswith('<!--'):i+=1;continue
        if l.startswith('|'):
            ts=[]
            while i<len(lines) and lines[i].strip().startswith('|'):ts.append(lines[i]);i+=1
            table(doc,ts);continue
        if l.startswith('# '):p=doc.add_paragraph(l[2:],'Title')
        elif l.startswith('## '):
            p=doc.add_paragraph(l[3:],'Heading 1')
            if quick and l=='## 四个不能混淆':p.paragraph_format.page_break_before=True
        elif l.startswith('### '):p=doc.add_paragraph(l[4:],'Heading 2')
        elif l.startswith('!['):
            add_figure(doc,l,src.name)
        elif re.match(r'^[图表]\d+　',l):
            p=doc.add_paragraph(style='Caption')
            content(p,l)
            p.paragraph_format.keep_with_next=l.startswith('表')
            p.paragraph_format.keep_together=True
            p.paragraph_format.space_before=Pt(0)
            p.paragraph_format.space_after=Pt(8)
        else:
            p=doc.add_paragraph();content(p,l)
            if re.match(r'\[R\d+\]|\[P\d+\]',l):
                p.paragraph_format.line_spacing=1.15
                for r in p.runs:r.font.size=Pt(10.5)
        i+=1
    dst=src.with_suffix('.docx');doc.save(dst)
    stats.append({'file':dst.name,'paragraphs':len(doc.paragraphs),'tables':len(doc.tables),'links':len([r for r in doc.part.rels.values() if r.reltype==RT.HYPERLINK])})

checks={
 '3kg_tilt_deg':math.degrees(math.atan(5/(3*9.81))),
 '3kg_thrust_N':math.hypot(5,3*9.81),
 '1.5kg_tilt_deg':math.degrees(math.atan(5/(1.5*9.81))),
 '1.5kg_thrust_N':math.hypot(5,1.5*9.81),
 'hover_vi_m_s':math.sqrt(29.43/(2*1.225*.45)),
 'hover_ideal_P_W':29.43*math.sqrt(29.43/(2*1.225*.45)),
 'fn_Hz':math.sqrt(500/.18)/(2*math.pi),
 'zeta':2/(2*math.sqrt(500*.18)),
 'ideal_compression_mm':.2*math.sqrt(.18/500)*1000,
 'UT_tof_us':2*.010/5900*1e6,
 'UT_timing_error_mm':5900*.02e-6/2*1000,
 'image_motion_px':1500*math.radians(5)*.01,
 'ring_gap_mm':7-3*math.cos(math.radians(12))-18*math.sin(math.radians(12))
}
(ROOT/'work/leader_study/authoring_checks.json').write_text(json.dumps({'documents':stats,'teaching_calculations':checks},ensure_ascii=False,indent=2))
print(json.dumps({'documents':stats,'teaching_calculations':checks},ensure_ascii=False,indent=2))
