from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from shutil import copytree,copy2
from collections import Counter
from io import BytesIO
import re,sys
from PIL import Image,PngImagePlugin
from pypdf import PdfReader,PdfWriter
from lxml import etree as E
W=Path(__file__).resolve().parent
ROOT=W.parents[1]
sys.path.insert(0,str(W.parent/'v2_figure_review'))
from update_word import xpath,text,xml,rewrite_text,update_picture
base=ROOT/'outputs/申报表V2_X500装机版_2026-12-12'
out=ROOT/'outputs/申报表V2_流程详图版_2026-12-12'
title='创新项目申报表_V2_流程详图版'
figures={
    2:('image4.png','图02_完整技术路线','三条研究支路、台架对照及复测回路'),
    18:('image3.png','图18_完整台架试验流程','单次台架试验的准备、状态判断、异常处置与归档（拟）')
}

def build():
    out.mkdir(exist_ok=True)
    with ZipFile(next(base.glob('*.docx'))) as z:
        parts={k:z.read(k) for k in z.namelist()}
    doc=E.fromstring(parts['word/document.xml'])
    rel={r.get('Id'):r.get('Target') for r in E.fromstring(parts['word/_rels/document.xml.rels'])}
    paras=xpath(doc,'//w:body//w:p')
    for n,(media,stem,label) in figures.items():
        target='media/'+media
        para,=[p for p in paras if any(rel[r]==target for r in xpath(p,'.//a:blip/@r:embed'))]
        caption,=[p for p in paras if text(p).startswith(f'图{n}  ')]
        picture=W/f'{stem}.png'
        update_picture(para,picture,label,4650000 if n == 2 else 5080000)
        rewrite_text(caption,f'图{n}  {label}')
        with Image.open(picture) as im:
            meta=PngImagePlugin.PngInfo()
            meta.add_itxt('Ownership','项目团队')
            b=BytesIO()
            im.save(b,format='PNG',pnginfo=meta)
            parts['word/'+target]=b.getvalue()
    parts['word/document.xml']=xml(doc)
    with ZipFile(out/f'{title}.docx','w',ZIP_DEFLATED) as z:
        for name,data in parts.items():
            z.writestr(name,data)

def publish():
    pdf=PdfReader(W/f'render/{title}.pdf')
    images={}; tables={}
    for i,page in enumerate(pdf.pages,1):
        for kind,n in re.findall(r'(?m)^\s*(图|表)\s*(\d+)\s{2}',page.extract_text()):
            catalog=images if kind=='图' else tables
            assert int(n) not in catalog
            catalog[int(n)]=i
    assert set(images)==set(range(1,24)) and set(tables)==set(range(1,5))
    assert all(len(pdf.pages[i-1].images)>=count for i,count in Counter(images.values()).items())
    assert len(pdf.pages)>=40
    writer=PdfWriter(clone_from=pdf)
    writer.add_metadata({'/Title':title,'/Ownership':'项目团队'})
    for tag,current in (('图',images),('表',tables)):
        for n,i in sorted(current.items()):
            writer.add_outline_item(f'{tag}{n}（第{i}页）',i-1)
    writer.write(out/f'{title}.pdf')
    copytree(base/'图表源文件',out/'图表源文件',dirs_exist_ok=True,copy_function=copy2)
    dest=out/'图表源文件/流程及示意图'
    for previous in ('图02_技术路线与判据','图18_试验与异常处置'):
        for old in dest.glob(previous+'.*'):
            old.unlink()
    for _,stem,_ in figures.values():
        for ext in ('.drawio','.svg','.png'):
            copy2(W/f'{stem}{ext}',dest)
    old=(base/'图表证据与修改说明.md').read_text()
    old=re.sub(r'PDF为\d+页',f'PDF为{len(pdf.pages)}页',old)
    old=re.sub(r'(?m)^\| 图(\d+) \| \d+ \|',lambda m:f'| 图{m[1]} | {images[int(m[1])]} |',old)
    (out/'图表证据与修改说明.md').write_text(old)
    (out/'装机与CAD核对说明.md').write_text((base/'装机与CAD核对说明.md').read_text().replace('图1见第6页',f'图1见第{images[1]}页'))
    print('页数',len(pdf.pages),'图2',images[2],'图18',images[18],'表',tables)

if __name__=='__main__':
    (publish if '--publish' in sys.argv else build)()
