from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from shutil import copy2, copytree
import re
import sys

from lxml import etree as ET
from PIL import Image,ImageChops,PngImagePlugin
import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter

WORK=Path(__file__).resolve().parent
ROOT=WORK.parents[1]
BASE=ROOT/'outputs/申报表V2_工程图修订_2026-12-12'
DEST=ROOT/'outputs/申报表V2_全稿图表修订_2026-12-12'
TITLE='创新项目申报表_V2_全稿图表修订版'
sys.path.insert(0,str(WORK.parent/'v2_figure_review'))
from update_word import xpath, text, xml, update_picture, rewrite_text, W

FIGURES={
  2:('image4.png','图02_总体技术路线',5020000,'总体技术路线与台架判据复核'),
  4:('bridge_203.png','图04_载荷分流与抗滑判据',5000000,'四接触载荷分流与两支路摩擦容量'),
  8:('bridge_207.png','图08_离散准静态工况',5100000,'四接触准静态网格的通过与未通过节点'),
  9:('bridge_208.png','图09_接触端平面工程图',4350000,'接触端平面图与接触点坐标（从壁面侧观察，尺寸单位为mm）'),
  15:('bridge_218.png','图15_探头芯剖视与局部尺寸',5100000,'探头芯轴向剖视与径向包络局部放大（尺寸单位为mm）'),
}


def prepare_pngs():
    for number,(_,stem,_,_) in FIGURES.items():
        target=WORK/f'{stem}.png'
        if number in (9,15):
            source=WORK/f'{stem}.pdf'
            with pdfium.PdfDocument(source) as pdf:
                assert len(pdf)==1
                page = pdf[0].render(scale=4).to_pil().convert('RGB')
                l,t,r,b=ImageChops.difference(page,Image.new('RGB',page.size,'white')).getbbox()
                im=page.crop((l-20,t-20,r+20,b+20))
            reader=PdfReader(source)
            p=reader.pages[0]
            h=float(p.mediabox.height)
            p.cropbox.lower_left=((l-20)/4,h-(b+20)/4)
            p.cropbox.upper_right=((r+20)/4,h-(t-20)/4)
            writer=PdfWriter()
            writer.add_page(p)
            writer.add_metadata({'/Title':stem,'/Ownership':'项目团队'})
            writer.write(WORK/f'{stem}_矢量.pdf')
        else:
            with Image.open(target) as pic:
                im=pic.convert('RGB')
        data=PngImagePlugin.PngInfo()
        data.add_itxt('Ownership','项目团队')
        im.save(target,pnginfo=data)


def element(parent,name,**attrs):
    node=parent.find(f'{{{W}}}{name}')
    if node is None:
        node=ET.SubElement(parent,f'{{{W}}}{name}')
    for key,val in attrs.items():
        node.set(f'{{{W}}}{key}',val)
    return node


def props(parent,name):
    node=parent.find(f'{{{W}}}{name}')
    if node is None:
        node=ET.Element(f'{{{W}}}{name}')
        parent.insert(0,node)
    return node


def build():
    prepare_pngs()
    DEST.mkdir(exist_ok=True)
    with ZipFile(next(BASE.glob('*.docx'))) as f:
        original={key:f.read(key) for key in f.namelist()}
    rel={r.get('Id'):r.get('Target') for r in ET.fromstring(original['word/_rels/document.xml.rels'])}
    by_name={entry[0]:entry for entry in FIGURES.values()}
    doc=ET.fromstring(original['word/document.xml'])
    equations=[ET.tostring(n) for n in xpath(doc,'//m:oMath')]
    changes={}
    numbered={}
    seen=[]
    for p in xpath(doc,'//w:body//w:p'):
        emb=xpath(p,'.//a:blip/@r:embed')
        if emb:
            media=rel[emb[-1]].split('/')[-1]
            figure_paragraph=p
            if media in by_name:
                _,stem,width,label=by_name[media]
                target=WORK/f'{stem}.png'
                update_picture(p,target,label,width)
                changes['word/'+rel[emb[-1]]]=target.read_bytes()
        match=re.match(r'^图(\d+)\s{2}',text(p))
        if not match:
            continue
        n=int(match[1])
        numbered[n]=p
        assert re.search('img|image|bridge|v2_',rel[xpath(figure_paragraph,'.//a:blip/@r:embed')[0]])
        if p.getprevious() is figure_paragraph:
            element(props(figure_paragraph,'pPr'),'keepNext')
        if n in FIGURES:
            rewrite_text(p,f'图{n}  {FIGURES[n][3]}')
        seen.append(n)
    assert seen==list(range(1,24))
    for n,extra in {
        4:'名义计算中，N约6.523 N，Q约0.979 N，三足合力约5.544 N。足端与探头摩擦系数分别取0.35和0.10。',
        15:'局部图B表达径向包络间隙。弹簧线材在实际螺旋轨迹上的位置由装配模型确定。',
    }.items():
        from copy import deepcopy
        target=numbered[n]
        reference=target.getnext()
        while reference is not None and (reference.tag!=f'{{{W}}}p' or len(xpath(reference,'.//w:t'))!=1):
            reference=reference.getnext()
        if reference is None:
            reference=target
        p=deepcopy(reference)
        rewrite_text(p,extra)
        pr=props(p,'pPr')
        element(pr,'jc',val='left')
        for flag in ('pageBreakBefore','keepNext'):
            for node in pr.findall(f'{{{W}}}{flag}'):
                pr.remove(node)
        for run in xpath(p,'./w:r[w:t]'):
            element(props(run,'rPr'),'b',val='0')
        target.addnext(p)
    tables=xpath(doc,'//w:tbl')
    assert len(tables)==35
    before=[text(t) for t in tables]
    for table in tables[5:33]:
        rows=xpath(table,'./w:tr')
        header=rows[0]
        element(element(header,'trPr'),'tblHeader')
        for row in rows:
            element(element(row,'trPr'),'cantSplit')
        for cell in xpath(header,'./w:tc'):
            cp=props(cell,'tcPr')
            element(cp,'shd',val='clear',fill='EFEFEF')
            for run in xpath(cell,'./w:p/w:r[w:t]'):
                element(props(run,'rPr'),'b',val='1')
                element(props(run,'rPr'),'color',val='222222')
        if text(header).startswith('内摩擦 / N'):
            for row in rows[:-1]:
                for p in xpath(row,'./w:tc/w:p'):
                    element(props(p,'pPr'),'keepNext')
    assert before==[text(t) for t in tables]
    assert equations==[ET.tostring(n) for n in xpath(doc,'//m:oMath')]
    assert len(changes)==5
    changes['word/document.xml']=xml(doc)
    with ZipFile(DEST/f'{TITLE}.docx','w',ZIP_DEFLATED) as z:
        for name,data in original.items():
            z.writestr(name,changes.get(name,data))


def publish():
    pdf=PdfReader(WORK/f'render/{TITLE}.pdf')
    index={}
    for i,p in enumerate(pdf.pages,1):
        for n in re.findall(r'(?m)^\s*图\s*(\d+)\s+',p.extract_text()):
            assert int(n) not in index
            index[int(n)]=i
    assert set(index)==set(range(1,24))
    for i in set(index.values()):
        assert len(pdf.pages[i-1].images) >= list(index.values()).count(i), i
    assert len(pdf.pages)>=40
    writer=PdfWriter(clone_from=pdf)
    writer.add_metadata({'/Title':TITLE,'/Ownership':'项目团队'})
    for n,p in sorted(index.items()):
        writer.add_outline_item(f'图{n}（第{p}页）',p-1)
    writer.write(DEST/f'{TITLE}.pdf')
    copytree(BASE/'图表源文件',DEST/'图表源文件',dirs_exist_ok=True)
    sources=DEST/'图表源文件'
    obsolete=sources/'保留图源'
    for old in obsolete.glob('图08_准静态通过节点.*'):
        old.unlink()
    for n,(_,stem,_,_) in FIGURES.items():
        into=sources/('CAD工程线图' if n in (9,15) else '流程及示意图')
        into.mkdir(exist_ok=True)
        for suffix in (('.dxf','.svg','_矢量.pdf','.png') if n in (9,15) else ('.drawio','.png')):
            copy2(WORK/f'{stem}{suffix}',into)
    report=(BASE/'图表证据与修改说明.md').read_text()
    report=re.sub(r'PDF为\d+页',f'PDF为{len(pdf.pages)}页',report)
    report=re.sub(r'(?m)^\| 图(\d+) \| \d+ \|',lambda x:f'| 图{x[1]} | {index[int(x[1])]} |',report)
    report=report.replace('保留上版离散节点图','以独立标记显示全部通过和未通过节点')
    (DEST/'图表证据与修改说明.md').write_text(report)
    art=(BASE/'工程图修订说明.md').read_text()
    art=re.sub(r'图(\d+)（第\d+页）',lambda x:f'图{x[1]}（第{index[int(x[1])]}页）',art)
    (DEST/'工程图修订说明.md').write_text(art)
    print(len(pdf.pages),index)


if __name__=='__main__':
    (publish if '--publish' in sys.argv else build)()
