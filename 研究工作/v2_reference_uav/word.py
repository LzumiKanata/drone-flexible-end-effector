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
base=ROOT/'outputs/申报表V2_整机安装校正版_2026-12-12'
out=ROOT/'outputs/申报表V2_X500装机版_2026-12-12'
title='创新项目申报表_V2_X500装机版'
label='Holybro X500 V2 与V4柔顺末端的装机轴测及探头端视'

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
    intro,=[p for p in paras if text(p).startswith('图1左示四旋翼机架')]
    source=W/'图01_整机轴测与探头端视.png'
    original_width=int(xpath(pic,'.//wp:extent/@cx')[0])
    original_height=int(xpath(pic,'.//wp:extent/@cy')[0])
    with Image.open(source) as img:
        width=min(original_width,round((original_height+95000)*img.width/img.height))
    update_picture(pic,source,label,width)
    rewrite_text(cap,f'图1  {label}')
    rewrite_text(intro,'图1左侧采用Holybro发布的X500 V2机架CAD，利用原载荷导轨布置转接件并连接V4末端。'
                     '桨叶为按1045规格绘制的外形示意。右侧为本项目三足及独立中心探头。'
                     'X500 V2作为装机核查候选，选型与试验按表1推进。')
    status,=[p for p in paras if text(p)=='图1为概念布置']
    rewrite_text(status,'图1基于X500 V2厂商CAD')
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
                 'X500V2与V4装机参考.step','装配几何核对.json'):
        copy2(W/name,dest)
    copy2(W/'图01_工程线图.svg',dest/'图01_整机轴测与探头端视.svg')
    report=(base/'图表证据与修改说明.md').read_text()
    report=re.sub(r'PDF为\d+页',f'PDF为{len(rendered.pages)}页',report)
    report=re.sub(r'(?m)^\| 图(\d+) \| \d+ \|',lambda m:f'| 图{m[1]} | {index[int(m[1])]} |',report)
    (out/'图表证据与修改说明.md').write_text(report)
    (out/'装机与CAD核对说明.md').write_text(
        f'# 装机与CAD核对说明\n\n图1见第{index[1]}页。机架使用Holybro厂商发布的X500 V2 STEP，'
        '包含244个实体，保持原始几何与比例。项目V4末端在装配STEP中保留84个实体。'
        '桨叶供图中识读，外形按1045名义直径示意，装配STEP采用厂商机架原始内容。\n\n'
        '- 两根厂商CAD导轨的中心距为60 mm，转接件引用其轴线布置。新法兰沿用V4原安装面和四孔基准。'
        '已检查机架与新增转接件、机架与末端的名义刚体交叠。\n'
        '- 探头名义突出量2.522 mm。按254 mm桨盘估算，水平姿态下桨盘前缘与未压缩探头端面沿接近方向相隔约78.6 mm。'
        '这是一项轴向投影核对，俯仰、壁面倾斜、柔顺行程、支架变形与动态净空待进一步核查。\n'
        '- X500 V2供候选装机核查使用。结构强度、质量与质心、台架接触能力和实飞表现仍需实测。\n\n'
        '机架来源 [Holybro X500 V2 官方参数与 CAD 下载页](https://holybro.com/products/px4-development-kit-x500-v2)。\n',
        encoding='utf-8')
    print('页数',len(rendered.pages),'图1',index[1],'四表页码',tables)


if __name__=='__main__':
    (publish if '--publish' in sys.argv else build)()
