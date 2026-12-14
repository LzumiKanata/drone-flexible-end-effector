from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from shutil import copy2, copytree
import re
import sys

from lxml import etree as ET
from pypdf import PdfReader, PdfWriter

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
BASE = ROOT / "outputs/申报表V2_论文图表修订_2026-12-12"
OUT = ROOT / "outputs/申报表V2_工程图修订_2026-12-12"
TITLE = "创新项目申报表_V2_工程图修订版"
sys.path.insert(0, str(WORK.parent/"v2_figure_review"))
from update_word import xpath, xml, text, update_picture, rewrite_text

CHARTS = {
    1: (200, 5000000, "线性末端总装主视图、侧视图及轴测线图（简化）"),
    14: (217, 5100000, "接触端端视图与线性探头芯轴向剖视图"),
    16: (219, 3540000, "候选C凸轮单元拆去观察侧侧板后的主视图与轴测线图"),
}


def revise():
    OUT.mkdir(exist_ok=True)
    baseline, = BASE.glob("*.docx")
    with ZipFile(baseline) as file:
        parts = {name: file.read(name) for name in file.namelist()}
    doc = ET.fromstring(parts["word/document.xml"])
    original_math = [ET.tostring(node) for node in xpath(doc, "//m:oMath")]
    relation = {a.get("Id"):a.get("Target") for a in
                ET.fromstring(parts["word/_rels/document.xml.rels"])}
    paras = xpath(doc, "//w:body//w:p")
    captions = {int(match.group(1)):p for p in paras
                if (match := re.match(r"^图(\d+)\s{2}", text(p)))}
    assert len(captions)==23
    for num,(image,width,label) in CHARTS.items():
        target = f"media/bridge_{image}.png"
        source = WORK/f"图{num:02d}_工程线图.png"
        para, = [p for p in paras if any(relation[rid] == target for rid in xpath(p,".//a:blip/@r:embed"))]
        update_picture(para, source, label, width)
        rewrite_text(captions[num], f"图{num}  {label}")
        parts[f"word/{target}"] = source.read_bytes()
    assert original_math == [ET.tostring(node) for node in xpath(doc, "//m:oMath")]
    parts["word/document.xml"]=xml(doc)
    with ZipFile(OUT/f"{TITLE}.docx", "w",ZIP_DEFLATED) as file:
        for name,raw in parts.items():
            file.writestr(name,raw)


def publish():
    source_dir=OUT/"图表源文件"
    copytree(BASE/"图表源文件", source_dir,dirs_exist_ok=True)
    engineering = source_dir/"CAD工程线图"
    engineering.mkdir(exist_ok=True)
    for number in CHARTS:
        for suffix in (".svg","_矢量.pdf",".png"):
            copy2(WORK/f"图{number:02d}_工程线图{suffix}",engineering)
    raw = PdfReader(WORK/f"render/{TITLE}.pdf")
    index={}
    for i,p in enumerate(raw.pages,1):
        captions = re.findall(r"(?m)^\s*图\s*(\d+)\s+",p.extract_text())
        for n in map(int,captions):
            assert n not in index and len(p.images)>0
            index[n]=i
    assert len(index)==23 and len(raw.pages)>=40
    writer = PdfWriter(clone_from=raw)
    writer.add_metadata({"/Title":TITLE,"/Ownership":"项目团队"})
    for n,(_,_,label) in CHARTS.items():
        writer.add_outline_item(f"图{n} {label}",index[n]-1)
    writer.write(OUT/f"{TITLE}.pdf")
    old = (BASE/"图表证据与修改说明.md").read_text()
    old = re.sub(r"PDF为\d+页",f"PDF为{len(raw.pages)}页",old)
    old = re.sub(r"(?m)^\| 图(\d+) \| \d+ \|",lambda m:f"| 图{m[1]} | {index[int(m[1])]} |",old)
    (OUT/"图表证据与修改说明.md").write_text(old)
    extra = (
        "# 工程图修订说明\n\n"
        "三张图均由同版CAD投影或实体截面生成。图面采用黑白工程线条，图名置于正文图注。"
        "SVG用于编辑，配套PDF可独立查看和打印。\n\n"
        f"- 图1（第{index[1]}页）为V4线性末端的简化主、侧视图及轴测线图，采用发布版CAD实体及其投影，省略了螺旋弹簧的外形线。\n"
        f"- 图14（第{index[14]}页）为V4接触端端视图与探头芯放大轴向剖视图，保留剖面线与轴线。\n"
        f"- 图16（第{index[16]}页）为候选C移除观察侧侧板后的主视图及轴测线图。\n\n"
        "三幅线图用于申报书结构表达。加工尺寸、公差及技术要求须以经校审的制造图为依据。\n"
    )
    (OUT/"工程图修订说明.md").write_text(extra)
    print("页数与工程图索引",len(raw.pages),{n:index[n] for n in CHARTS})


if __name__ == "__main__":
    (publish if "--publish" in sys.argv else revise)()
