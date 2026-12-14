from pathlib import Path
from copy import deepcopy
from collections import defaultdict
from shutil import copy2
from zipfile import ZipFile
import csv,re,hashlib,json,sys
from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Mm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from PIL import Image,PngImagePlugin
from lxml import etree as E
from pypdf import PdfReader,PdfWriter

W=Path(__file__).resolve().parent
ROOT=W.parents[1]
SRC=Path('/Users/projectuser/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files/wxid_effthor05von22_4a32/temp/RWTemp/2026-12/5a66f164a47dfb5dff3313a6caf69fa2/无图片版.docx')
ART=ROOT/'outputs/2与4_接触机理与台架连接修订版_2026-12-13'
SUM=ROOT/'outputs/申报表V2_流程详图版_2026-12-12/图表源文件'
DEST=ROOT/'outputs/无图片版_图表整合与格式校订_2026-12-13'
TITLE='创新项目申报表_图表整合版'
OWNER='项目团队'
FIGURE_IDS={217:'2-1',218:'2-2',227:'2-3',243:'2-4',261:'2-5',285:'4-2',286:'4-3',305:'4-4',316:'4-5',326:'4-6',327:'4-7'}
CAPTIONS={
 174:'图 1-1  《低空无人机应用公路桥梁巡检技术指南（试行）》发布',
 180:'图 1-2  无人机桥梁巡检作业场景（示例）',
 189:'图 1-3  桥梁混凝土桥墩剥落与露筋病害（示例）',
 198:'图 1-6  电阻应变式力传感器（示例）',
 202:'图 1-7  多旋翼飞行平台（示例）',
}
EQUATIONS={222,232,236,238,249,250,251,254,256,274,276,278,281,290,292,294,
           296,299,301,303,309,312,314,320,322}
LEVEL_0={170,411,433,467,475}
LEVEL_1={171,207,263,270,328,359,398,403}
LEVEL_2={177,186,192,195,204,208,210,264,266,268,271,272,288,307,317,412,414,416,418}
LEVEL_3={211,229,245}
LEVEL_4={212,219}

def element(parent,q):
    child=parent.find(qn('w:'+q))
    if child is None:
        child=OxmlElement('w:'+q)
        parent.append(child)
    return child

def style_font(pr,zh='宋体',en='Times New Roman'):
    ff=element(pr,'rFonts')
    for k in list(ff.attrib):
        if k.split('}')[-1].lower().endswith('theme'):
            ff.attrib.pop(k)
    for k,v in [('ascii',en),('hAnsi',en),('eastAsia',zh),('cs',en)]:
        ff.set(qn('w:'+k),v)

def font(par,zh='宋体',latin='Times New Roman',size=11,bold=None):
    for run in par.runs:
        rp=run._r.get_or_add_rPr()
        style_font(rp,zh,latin)
        run.font.size=Pt(size)
        if bold is not None:run.font.bold=bold

def put_after(anchor,doc):
    p=doc.add_paragraph()
    anchor._p.addnext(p._p)
    return p

def layout(p,after=4,before=0,first=0,center=False,keep=False):
    f=p.paragraph_format
    f.space_after=Pt(after)
    f.space_before=Pt(before)
    f.first_line_indent=Pt(first)
    f.line_spacing=1.15
    f.keep_with_next=keep
    f.widow_control=True
    if center:p.alignment=WD_ALIGN_PARAGRAPH.CENTER

def line_after(anchor,doc,value,size=10,bold=False,center=False,keep=False):
    p=put_after(anchor,doc);p.add_run(value)
    layout(p,first=0,center=center,keep=keep)
    font(p,size=size,bold=bold)
    return p

def photo(p,path,description,width=152):
    for item in list(p._p):
        if item.tag!=qn('w:pPr'):p._p.remove(item)
    layout(p,after=4,before=2,center=True)
    snap=element(p._p.get_or_add_pPr(),'snapToGrid')
    snap.set(qn('w:val'),'0')
    with Image.open(path) as im:
        if im.mode!='RGB':im=im.convert('RGB')
        tags=PngImagePlugin.PngInfo()
        tags.add_itxt('Ownership',OWNER)
        b=BytesIO()
        im.save(b,format='PNG',pnginfo=tags)
        b.seek(0)
    ph=p.add_run().add_picture(b,width=Mm(width))
    ph._inline.docPr.set('descr',description)

def heading(doc,p,level):
    name=f'申报标题 {level+1}'
    if name not in doc.styles:
        st=doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
        pr=st.element.get_or_add_pPr()
        element(pr,'outlineLvl').set(qn('w:val'),str(level))
        style_font(st.element.get_or_add_rPr(),'黑体')
        st.font.bold=True
        st.font.size=Pt((16,14,13,12,11.5)[level])
    p.style=doc.styles[name]
    outline=element(p._p.get_or_add_pPr(),'outlineLvl')
    outline.set(qn('w:val'),str(level))
    layout(p,after=5,before=(10,9,7,6,5)[level],first=0,keep=True)
    p.alignment=WD_ALIGN_PARAGRAPH.LEFT
    text=p.text
    set_text(p,text)
    font(p,'黑体',size=(16,14,13,12,11.5)[level],bold=True)
    for run in p.runs:
        run.font.color.rgb=RGBColor.from_string('203545')
        pr=run._r.get_or_add_rPr()
        for name in ('spacing','position','kern','w'):
            child=pr.find(qn('w:'+name))
            if child is not None:
                pr.remove(child)

def set_text(p,t):
    runs=[r for r in p.runs if r.text]
    if runs:
        runs[0].text=t
        for r in runs[1:]:
            r.text=''
    else:p.add_run(t)

def format_caption(p):
    layout(p,after=4,before=1,center=True)
    font(p,size=10.5,bold=True)

def nested_table(doc,after,rows,widths):
    # python-docx inserts the table at the document end. Move it inside the same template cell.
    table=doc.add_table(rows=len(rows),cols=len(widths))
    table.style='Table Grid'
    table.autofit=False
    for col,width in zip(table.columns,widths):col.width=Mm(width)
    after._p.addnext(table._tbl)
    for i,(row,values) in enumerate(zip(table.rows,rows)):
        trp=row._tr.get_or_add_trPr()
        element(trp,'cantSplit')
        if i==0:element(trp,'tblHeader')
        for cell,width,text in zip(row.cells,widths,values):
            cell.width=Mm(width);cell.text=text
            if i==0:element(cell._tc.get_or_add_tcPr(),'shd').set(qn('w:fill'),'EAF2F7')
            p=cell.paragraphs[0]
            layout(p,after=2,before=2,center=True,keep=i<len(rows)-1)
            font(p,size=10,bold=i==0)
    return table

def get_raw():
    p21=SUM/'保留图源/图21_同编号数值输入.csv'
    p22=ROOT/'outputs/02_研究数据/四组配对工况.csv'
    def data(path):
        with path.open(encoding='utf-8-sig',newline='') as raw:
            return list(csv.DictReader(raw))
    b=data(p21);q=data(p22)
    assert len(b)==8 and len(q)==384
    configs={c:sum(float(r[c+'_margin_N'])>=0 and .8<=float(r[c+'_probe_N'])<=1.2 for r in b)
             for c in ('P0','Q','QF')}
    by=defaultdict(list)
    for r in q:by[(r['law'],round(float(r['gap_mm']),3))].append(r)
    ids=set(range(96))
    assert all({int(r['id']) for r in v}==ids for v in by.values())
    assert configs=={'P0':5,'Q':8,'QF':8}
    return p21,p22,configs,by

def append_evidence(doc,p):
    p21,p22,conf,by=get_raw()
    cur=line_after(p,doc,'前期机械数值对照（按原计算批次列示）',11,bold=True,keep=True)
    cur=line_after(cur,doc,'这两批数值用于说明抗滑与探头负载的设计权衡。它们沿用原机械接触模型及设定工况，曲面、近壁气动、旋翼闭环与飞行验证另按第 4 节开展。',10.5)
    f=put_after(cur,doc);photo(f,SUM/'保留图源/图21_离散边界对照.png','图1-4 八个边界工况机械模型计算')
    f.paragraph_format.keep_with_next=True
    c=line_after(f,doc,'图 1-4  八个规定边界工况的模型抗滑余量与稳定探头力',10.5,True,True)
    cur=line_after(c,doc,f'在这八个预设场景中，同时满足抗滑余量非负及探头力处于 0.8–1.2 N 研究窗的工况，P0 为 {conf["P0"]}/8，Q 与近恒力目标方案 QF 均为 8/8。')
    f=put_after(cur,doc);photo(f,SUM/'单图/图22.png','图1-5 安装误差与探头力的配对计算')
    f.paragraph_format.keep_with_next=True
    c=line_after(f,doc,'图 1-5  两档突出量和两种力律的安装误差配对计算',10.5,True,True)
    cur=line_after(c,doc,'四个配置共享 96 个场景编号，共 384 条计算结果。线性芯在 1.200／2.522 mm 档的稳态入窗数为 0／96 与 90／96，近恒力目标两档均为 96／96。研究力窗须按真实检测头标定修订。')
    return {'边界模型CSV':p21,'配对模型CSV':p22}

def build():
    DEST.mkdir(exist_ok=True)
    doc=Document(SRC)
    p=[Paragraph(node,doc._body) for node in doc._element.body.xpath('.//w:p')]
    old=[r.text for r in p]
    assert len(p)==488 and len(doc.inline_shapes)==17
    for i,q in enumerate(p):
        if i in EQUATIONS:
            layout(q,after=4,before=3,center=True)
            font(q,'Cambria Math','Cambria Math',11)
            continue
        if i in CAPTIONS:
            set_text(q,CAPTIONS[i]);format_caption(q);continue
        levels=[k for k,subset in enumerate((LEVEL_0,LEVEL_1,LEVEL_2,LEVEL_3,LEVEL_4)) if i in subset]
        if levels:
            heading(doc,q,levels[0]);continue
        # Preserve school cover, identification fields, mentor/member sections and approval pages.
        if not (171<=i<=358 or 398<=i<=461) or i in FIGURE_IDS:
            continue
        if not q.text.strip():continue
        qtc=q._p.getparent()
        cell_nested=qtc.tag==qn('w:tc') and len(q._p.xpath('ancestor::w:tbl'))>=2
        layout(q,after=4,first=0 if cell_nested or i in {175,181,190,199,203} else 22)
        font(q,size=10 if cell_nested or i in {175,181,190,199,203} else 11)
    updated={}
    for i,fig in FIGURE_IDS.items():
        file=ART/fig[0]/'图源'/f'{fig}.png'
        assert p[i]._p.xpath('.//w:drawing') and file.is_file()
        photo(p[i],file,f'图 {fig}',153)
        updated[fig]=file
        if fig=='2-2':
            line_after(p[i],doc,'图示为同源的 X500 V2 装机参考及现有 V4 末端。V4 三足共用足环、中心探头独立伸缩，正文提出的三足独立伸缩为拟研究构型。',9.5)
    route=put_after(p[271],doc)
    photo(route,W/'art/4-1.png','图 4-1 多模块柔顺末端与稳定接触的总体实现路线',153)
    files=append_evidence(doc,p[194])
    tabcap=line_after(p[322],doc,'表 4-1  核心台架对照试验因素与计划次数',10.5,True,True,True)
    nested_table(doc,tabcap,[('试验因素','水平设置','计数与参数口径'),
        ('接近速度','3 级','具体速度由预试定档'),
        ('壁面姿态','3 级','具体角度由工装和预试确定'),
        ('末端类型','刚性、单轴弹性、多模块柔顺','3 类互作对照'),
        ('重复与合计','每组合 10 次','27 种组合，计划 270 次')],(34,59,58))
    doc.core_properties.keywords=OWNER
    doc.save(DEST/f'{TITLE}.docx')
    assert [p[i].text for i in EQUATIONS]==[old[i] for i in EQUATIONS]
    assert all(node.text==old[i] for i,node in enumerate(p) if i not in CAPTIONS)
    d=Document(DEST/f'{TITLE}.docx')
    assert len(d.inline_shapes)==20
    report={'source_document_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),
            'original_paragraph_count':len(p),'original_equations_checked':len(EQUATIONS),
            'original_paragraph_text_changes':{'only_figure_captions':sorted(CAPTIONS)},
            'figure_replacements':len(updated),'additional_figures':3,'additional_editable_tables':1}
    (DEST/'整合核对.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    assets=DEST/'图源与仿真数据';assets.mkdir(exist_ok=True)
    for a,src in files.items():copy2(src,assets/f'{a}.csv')
    for f in ('4-1.svg','4-1.pdf','4-1.png'):copy2(W/'art'/f,assets/f'图{f}')
    for fig,file in updated.items():
        for ext in ('.svg','.png'):
            copy2(file.with_suffix(ext),assets/f'图{fig}{ext}')
    for name,src in [('图1-4_边界模型.png',SUM/'保留图源/图21_离散边界对照.png'),
                     ('图1-5_配对模型.png',SUM/'单图/图22.png'),
                     ('图1-4_可编辑数据.xlsx',SUM/'保留图源/图21_离散边界对照.xlsx'),
                     ('数值图表源.xlsx',SUM/'数值图表_可编辑.xlsx')]:
        copy2(src,assets/name)

def publish():
    raw=PdfReader(W/f'render/{TITLE}.pdf')
    doc=PdfReader(W/'无图片版.pdf')
    current=PdfWriter(clone_from=raw)
    current.add_metadata({'/Title':TITLE,'/Ownership':OWNER})
    bookmarks={
      '项目方案':r'随着低空经济与无人机巡检技术',
      '前期机械数值对照':r'图\s*1-4\s+八个规定边界',
      '总体实现路线':r'4\.1\s*总体实现路线',
      '台架试验矩阵':r'表\s*4-1\s+核心台架',
      '预期研究成果':r'完成一套复合柔顺末端',
      '经费预算':r'原稿分项预算合计',
    }
    pages=[pg.extract_text() for pg in raw.pages]
    found={}
    for label,pat in bookmarks.items():
        num=next((i for i,t in enumerate(pages) if re.search(pat,t)),None)
        assert num is not None,(label,pat)
        found[label]=num+1
        current.add_outline_item(label,num)
    total=0
    for p in raw.pages:
        content=p.get_contents()
        operations=content.operations if content is not None else []
        xobj=p['/Resources']['/XObject']
        for args,op in operations:
            if op==b'Do' and args[0] in xobj and xobj[args[0]].get('/Subtype')=='/Image':
                total+=1
    assert total==20,total
    current.write(DEST/f'{TITLE}.pdf')
    j=json.loads((DEST/'整合核对.json').read_text())
    j.update({'original_pdf_pages':len(doc.pages),'revised_pdf_pages':len(raw.pages),'figures_displayed':total,'selected_pages':found})
    (DEST/'整合核对.json').write_text(json.dumps(j,ensure_ascii=False,indent=2))
    print(j)

if __name__=='__main__':
    (publish if '--publish' in sys.argv else build)()
