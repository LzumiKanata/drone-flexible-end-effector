from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from shutil import copytree,copy2
from copy import deepcopy
from io import BytesIO
from collections import Counter
import re
import sys
from lxml import etree as E
from PIL import Image,PngImagePlugin
from pypdf import PdfReader,PdfWriter

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'v2_figure_review'))
from update_word import xpath,xml,text,update_picture,rewrite_text,W
BASE=ROOT/'outputs/申报表V2_全稿图表修订_2026-12-12'
OUT=ROOT/'outputs/申报表V2_整机与图表终稿_2026-12-12'
TITLE='创新项目申报表_V2_整机与图表终稿'
NUM={5:204,6:205,7:206,11:210,12:213,13:214,19:201,20:211,22:215,23:216}
EXTRA={
 'bridge_200.png':(1,'图01_无人机与探头集成','无人机、安装接口与接触探头总体布置（侧视与轴测，平台为概念外形）',5100000),
 'image4.png':(2,'图02_技术路线与判据','项目技术路线与台架判据复核',4870000),
 'image3.png':(18,'图18_试验与异常处置','单次台架试验、判据核对与异常处置（拟）',4700000),
 'bridge_212.png':(21,'图21_离散边界对照',None,None),
}
INSTALL=[
 ('接口或指标','现状','装机前核查与记录'),
 ('整机质量、质心与惯量','平台及检测头待选型','分组称量机体与载荷，复核装机后的质心和惯量。'),
 ('接口与旋翼净空','图1为概念布置','确认安装基准和孔位，核查旋翼、支架与壁面净空。'),
 ('姿态与持续法向力','3–8 N为稳定段总力研究窗','核查贴壁姿态、升力余量、持续法向力与偏心力矩。'),
 ('检测头与载荷窗口','探头质量、峰值限值待确认','结合标定确定稳态与峰值限值，检查线缆牵拉和振动。'),
]
FAULTS=[
 ('异常信号','本次操作','记录与复核'),
 ('过载或行程触限','停止进给，按台架程序卸载','记录过载峰值、触限位置与停机时刻。复核量程、限位及安装。'),
 ('滑移或支足离壁','中止当前判稳并保存信号','保留力、位移、足端状态及对应时刻，核查壁面、介质及倾角。'),
 ('振动干扰或波形失真','标记该段为待复核','联查姿态、位移与双力通道。通过静置基线、空载及接触对照辨别来源。'),
 ('同步丢失、饱和或缺测','结束异常试次并保留原始数据','检查触发、量程和接线。复核通过后使用新试次编号复测。'),
]


def create_table(model, rows):
    result=deepcopy(model)
    sample=xpath(result,'./w:tr')
    for row in sample[1:]:
        result.remove(row)
    for j,values in enumerate(rows):
        row=sample[0] if j==0 else deepcopy(sample[-1])
        if j:
            result.append(row)
        for cell,val in zip(xpath(row,'./w:tc'),values):
            rewrite_text(cell,val)
    return result


def rewrite():
    OUT.mkdir(exist_ok=True)
    with ZipFile(next(BASE.glob('*.docx'))) as src:
        raw={x:src.read(x) for x in src.namelist()}
    doc=E.fromstring(raw['word/document.xml'])
    tables=xpath(doc,'//w:tbl')
    content_tables=[text(t) for t in tables[5:33]]
    formulas=[E.tostring(n) for n in xpath(doc,'//m:oMath')]
    rel={r.get('Id'):r.get('Target') for r in E.fromstring(raw['word/_rels/document.xml.rels'])}
    paras=xpath(doc,'//w:body//w:p')
    caps={}
    for p in paras:
        match=re.match(r'^图(\d+)\s{2}',text(p))
        if match:
            caps[int(match[1])]=p
    for media,(n,stem,label,width) in {**EXTRA,**{
        f'bridge_{media}.png':(n,f'build/图{n:02d}',None,None) for n,media in NUM.items()
    }}.items():
        para,=[p for p in paras if any(rel[item].endswith('/'+media) for item in xpath(p,'.//a:blip/@r:embed'))]
        source=HERE/f'{stem}.png'
        drawing_width=width or int(xpath(para,'.//wp:extent/@cx')[0])
        if label is None:
            label=text(caps[n]).split('  ',1)[1]
        else:
            rewrite_text(caps[n],f'图{n}  {label}')
        update_picture(para,source,label,drawing_width)
        pic=Image.open(source).convert('RGB')
        meta=PngImagePlugin.PngInfo()
        meta.add_itxt('Ownership','项目团队')
        b=BytesIO()
        pic.save(b,format='PNG',pnginfo=meta)
        target,=[r for r in rel.values() if r.endswith('/'+media)]
        raw['word/'+target]=b.getvalue()

    original_caps={int(m[1]):p for p in paras if (m:=re.match(r'^表([12])\s{2}',text(p)))}
    assert len(original_caps)==2
    template=deepcopy(original_caps[1])
    for p in paras:
        old=text(p)
        if re.search(r'表[12](?!\d)',old):
            assert len(xpath(p,'.//w:t'))==1
            rewrite_text(p,re.sub(r'表([12])(?!\d)',lambda m:f'表{int(m[1])+1}',old))

    p,=[p for p in paras if text(p).startswith('本项目以机械本体和台架验证为主要范围')]
    rewrite_text(p,'图1示意四旋翼机体、转接件、柔顺末端和中心探头的装机关系。机体仅用于表达布置，'
                   '具体平台、安装接口与检测头型号须经选型确定。本项目优先验证末端机构和双路测力，'
                   '装机前按表1核查质量、净空及贴壁载荷。')
    matrix=next(t for t in tables if text(t).startswith('试验层级因素与分组'))
    cap=deepcopy(template)
    rewrite_text(cap,'表1  飞行平台与检测端装机核查（拟）')
    p.addnext(cap)
    cap.addnext(create_table(matrix,INSTALL))

    state=next(t for t in tables if text(t).startswith('接触状态主要测量信号拟采用的判定方法'))
    cap=deepcopy(template)
    rewrite_text(cap,'表4  异常处置与试次复核（拟）')
    state.addnext(cap)
    cap.addnext(create_table(matrix,FAULTS))

    for t in (cap.getnext(),):
        assert len(xpath(t,'./w:tr'))==5
    compact=p.getnext().getnext()
    sizes=('1700','2000','4406')
    for col,size in zip(xpath(compact,'./w:tblGrid/w:gridCol'),sizes):
        col.set(f'{{{W}}}w',size)
    for row in xpath(compact,'./w:tr'):
        for cell,size in zip(xpath(row,'./w:tc'),sizes):
            xpath(cell,'./w:tcPr/w:tcW')[0].set(f'{{{W}}}w',size)
            for spacing in xpath(cell,'./w:p/w:pPr/w:spacing'):
                spacing.set(f'{{{W}}}line','240')
                spacing.set(f'{{{W}}}after','20')
    found=next(t for t in tables if text(t).startswith('配置通过数主要观察'))
    for row in xpath(found,'./w:tr')[:-1]:
        for pr in xpath(row,'./w:tc/w:p/w:pPr'):
            if not xpath(pr,'./w:keepNext'):
                E.SubElement(pr,f'{{{W}}}keepNext')
    assert len(xpath(doc,'//w:tbl'))==37
    assert all(x in [text(t) for t in xpath(doc,'//w:tbl')] for x in content_tables)
    assert formulas==[E.tostring(n) for n in xpath(doc,'//m:oMath')]
    raw['word/document.xml']=xml(doc)
    with ZipFile(OUT/f'{TITLE}.docx','w',ZIP_DEFLATED) as out:
        for key,data in raw.items():
            out.writestr(key,data)


def publish():
    pdf=PdfReader(HERE/f'render/{TITLE}.pdf')
    index={}
    table_index={}
    for no,p in enumerate(pdf.pages,1):
        body=p.extract_text()
        for n in re.findall(r'(?m)^\s*图\s*(\d+)\s{2}',body):
            assert int(n) not in index
            index[int(n)]=no
        for n in re.findall(r'(?m)^\s*表\s*([1-4])\s{2}',body):
            assert int(n) not in table_index
            table_index[int(n)]=no
    assert set(index)==set(range(1,24)),index
    assert set(table_index)==set(range(1,5)),table_index
    assert len(pdf.pages)>=40
    assert all(len(pdf.pages[no-1].images)>=n for no,n in Counter(index.values()).items())
    writer=PdfWriter(clone_from=pdf)
    writer.add_metadata({'/Title':TITLE,'/Ownership':'项目团队'})
    for k,p in sorted(index.items()):
        writer.add_outline_item(f'图{k}（第{p}页）',p-1)
    for k,p in sorted(table_index.items()):
        writer.add_outline_item(f'表{k}（第{p}页）',p-1)
    writer.write(OUT/f'{TITLE}.pdf')
    copytree(BASE/'图表源文件',OUT/'图表源文件',dirs_exist_ok=True)
    source=OUT/'图表源文件'
    assembly=source/'整机方案'
    assembly.mkdir(exist_ok=True)
    for file in ('图01_无人机与探头集成.png','图01_无人机与探头集成_矢量.pdf','无人机与探头概念总装.step'):
        copy2(HERE/file,assembly)
    copy2(HERE/'图01_工程线图.svg',assembly/'图01_无人机与探头集成.svg')
    for stem,previous,folder in [('图02_技术路线与判据','图02_总体技术路线','流程及示意图'),
                                 ('图18_试验与异常处置','图18_台架试验与数据处理','保留图源')]:
        for ext in ('.drawio','.png'):
            (source/folder/f'{previous}{ext}').unlink(missing_ok=True)
            copy2(HERE/f'{stem}{ext}',source/'流程及示意图')
    for file in ('数值图表_可编辑.xlsx','新版数值图_矢量图册.pdf'):
        copy2(HERE/'build'/file,source)
    for n in NUM:
        copy2(HERE/'build'/f'图{n:02d}.png',source/'单图')
    for ext in ('.xlsx','.png','_矢量.pdf'):
        copy2(HERE/f'图21_离散边界对照{ext}',source/'保留图源')
    report=(BASE/'图表证据与修改说明.md').read_text()
    report=re.sub(r'PDF为\d+页',f'PDF为{len(pdf.pages)}页',report)
    report=re.sub(r'(?m)^\| 图(\d+) \| \d+ \|',lambda x:f'| 图{x[1]} | {index[int(x[1])]} |',report)
    (OUT/'图表证据与修改说明.md').write_text(report)
    (OUT/'整机与补表说明.md').write_text(
      '# 整机与图表复核\n\n'
      f'- 图1（第{index[1]}页）为整机侧视与轴测工程线图。末端与探头取自项目CAD，四旋翼和连接件按概念几何绘制。'
      '机型、安装尺寸、旋翼净空和真实载荷须在选型及装机前核查。\n'
      f'- 表1（第{table_index[1]}页）集中记录装机所需输入，表4（第{table_index[4]}页）整理异常试次处置。原试验矩阵和采集表顺延为表2和表3。\n'
      f'- 图2（第{index[2]}页）和图18（第{index[18]}页）的起点、终点、判断节点和分支箭头已逐项核查。'
      '技术路线图给出复测回路，单次试验流程设独立的异常终点。\n'
      '- 数据图采用蓝、赭橙、蓝绿辅助分组，并保留黑字、线型和点形。工程图以黑白线图表达。\n\n'
      '制图参考 [Nature Research Figure Guide](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/) '
      '及 [ASQ 流程图符号说明](https://asq.org/quality-resources/flowchart)。\n')
    print('PDF页数',len(pdf.pages),'图号与页码',index,'编号表与页码',table_index)


if __name__=='__main__':
    (publish if '--publish' in sys.argv else rewrite)()
