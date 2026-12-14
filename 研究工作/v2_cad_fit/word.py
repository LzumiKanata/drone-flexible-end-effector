from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from shutil import copy2,copytree
from collections import Counter
import re,sys
from lxml import etree as E
from PIL import Image
from pypdf import PdfReader,PdfWriter

W=Path(__file__).resolve().parent
ROOT=W.parents[1]
sys.path.insert(0,str(W.parent/'v2_figure_review'))
from update_word import xpath,text,xml,rewrite_text,update_picture
base=ROOT/'outputs/申报表V2_整机与图表终稿_2026-12-12'
out=ROOT/'outputs/申报表V2_整机安装校正版_2026-12-12'
title='创新项目申报表_V2_整机安装校正版'
label='无人机与V4柔顺末端的装机轴测及三足探头端视（机架为概念方案）'

def build():
    out.mkdir(exist_ok=True)
    relfile='word/_rels/document.xml.rels'
    document='word/document.xml'
    media='word/media/bridge_200.png'
    with ZipFile(next(base.glob('*.docx'))) as z:
        raw={k:z.read(k) for k in z.namelist()}
    root=E.fromstring(raw[document])
    ents={r.get('Id') for r in E.fromstring(raw[relfile]) if r.get('Target')=='media/bridge_200.png'}
    paras=xpath(root,'//w:body//w:p')
    pic,=[p for p in paras if any(i in ents for i in xpath(p,'.//a:blip/@r:embed'))]
    cap,=[p for p in paras if text(p).startswith('图1  ')]
    intro,=[p for p in paras if text(p).startswith('图1示意四旋翼机体')]
    source=W/'图01_整机轴测与探头端视.png'
    original_width=int(xpath(pic,'.//wp:extent/@cx')[0])
    original_height=int(xpath(pic,'.//wp:extent/@cy')[0])
    with Image.open(source) as img:
        width=min(original_width,round((original_height+95000)*img.width/img.height))
    update_picture(pic,source,label,width)
    rewrite_text(cap,f'图1  {label}')
    rewrite_text(intro,'图1左示四旋翼机架经四孔法兰连接V4末端，右示三足与独立中心探头。'
                    '探头名义突出2.522 mm。机架、机侧支架和检测头型号须经选型确定，'
                    '装机前按表1核查质量、净空与贴壁载荷。')
    raw[document]=xml(root)
    raw[media]=source.read_bytes()
    with ZipFile(out/f'{title}.docx','w',ZIP_DEFLATED) as z:
        for k,v in raw.items():
            z.writestr(k,v)

def publish():
    rendered=PdfReader(W/f'render/{title}.pdf')
    index={};tables={}
    for i,p in enumerate(rendered.pages,1):
        body=p.extract_text()
        for m in re.finditer(r'(?m)^\s*(图|表)\s*(\d+)\s{2}',body):
            d=index if m[1]=='图' else tables
            assert int(m[2]) not in d,(i,m.group())
            d[int(m[2])]=i
    assert len(index)==23 and len(tables)==4
    assert all(len(rendered.pages[p-1].images)>=n for p,n in Counter(index.values()).items())
    writer=PdfWriter(clone_from=rendered)
    writer.add_metadata({'/Title':title,'/Ownership':'项目团队'})
    for typ,items in (('图',index),('表',tables)):
        for n,page in sorted(items.items()):
            writer.add_outline_item(f'{typ}{n}（第{page}页）',page-1)
    writer.write(out/f'{title}.pdf')
    sources=out/'图表源文件'
    copytree(base/'图表源文件',sources,dirs_exist_ok=True,ignore=lambda directory,names:['整机方案'] if Path(directory).name=='图表源文件' else [])
    dest=sources/'整机方案'
    dest.mkdir(exist_ok=True)
    for name in ('图01_整机轴测与探头端视.png','图01_整机轴测与探头端视_矢量.pdf','图01_预览.png',
                 '无人机与V4探头概念总装.step','CAD核对记录.json'):
        copy2(W/name,dest)
    copy2(W/'图01_工程线图.svg',dest/'图01_整机轴测与探头端视.svg')
    report=(base/'图表证据与修改说明.md').read_text()
    report=re.sub(r'PDF为\d+页',f'PDF为{len(rendered.pages)}页',report)
    report=re.sub(r'(?m)^\| 图(\d+) \| \d+ \|',lambda m:f'| 图{m[1]} | {index[int(m[1])]} |',report)
    (out/'图表证据与修改说明.md').write_text(report)
    (out/'装机与CAD核对说明.md').write_text(
        f'# 装机与CAD核对说明\n\n图1见第{index[1]}页。整机模型直接装入V4原始84个STEP实体。'
        '接触端端视放大表达三个足垫与中心探头。工程图简化隐藏细节与螺旋弹簧的外形，STEP保留实体。\n\n'
        '- 接合面沿用V4原转接环安装基准。新增转接法兰的4个孔在半径14 mm处，孔径3.4 mm，中心通孔直径18 mm。'
        '已核对法兰与原转接环名义贴合、中心轴孔及四孔贯通。\n'
        '- 三足中心位于半径20 mm的分布圆上。探头端面相对足端面突出2.522 mm，已用实体包围盒沿探头轴核对。\n'
        '- 四旋翼机架、机侧支架及起落架均为示意性概念几何。最终机型、安装边界、强度、重心、旋翼净空和飞行工况须另行核查。\n',
        encoding='utf-8')
    print('页数',len(rendered.pages),'图1',index[1],'四表页码',tables)


if __name__=='__main__':
    (publish if '--publish' in sys.argv else build)()
