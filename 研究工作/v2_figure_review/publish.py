"""Publish the reviewed application PDF and matching editable figure sources."""
from pathlib import Path
import hashlib
import json
import re
import shutil

from PIL import Image, PngImagePlugin
from pypdf import PdfReader, PdfWriter

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
OUTPUT = ROOT / "outputs/申报表V2_图表优化_2026-12-12"
SOURCES = OUTPUT / "图表源文件"
RENDER = WORK / "release"
SOURCE_PDF = next((WORK / "source/01_当前主稿").glob("*.pdf"))
ORIGINAL_RENDER = next((WORK / "baseline").glob("*.pdf"))
FINAL_RENDER = RENDER / "创新项目申报表_V2_图表优化版.pdf"
OWNER = "项目团队"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


rendered = PdfReader(FINAL_RENDER)
document_text = [p.extract_text() for p in rendered.pages]
captions = {}
for i, body in enumerate(document_text, 1):
    for kind, number in re.findall(r"(?m)^(图|表)\s*(\d+)\s{2}", body):
        captions.setdefault(f"{kind}{number}", []).append(i)
assert all(len(captions[f"图{n}"]) == 1 for n in range(1, 24))
assert len(captions["表1"]) == len(captions["表2"]) == 1
assert captions["图17"] == captions["图18"]
assert re.search(r"(?m)^8\s+1\.1\s+1\.05\s+7", document_text[captions["图21"][0]-1])
research_form = [i for i, page in enumerate(document_text, 1)
                 if "科研项目（指导教师主持的在研科研项目）" in page and "项目来源" in page]
assert len(research_form) == 1

final = PdfWriter(clone_from=rendered)
final.add_metadata({"/Ownership": OWNER, "/Title": "创新项目申报表 V2 图表优化版"})
for name, case in [("准静态通过节点", "图8"), ("拟建台架与测点", "图17"),
                   ("试验与数据处理流程", "图18"), ("试验矩阵", "表1"),
                   ("规定边界工况数值对照", "图21")]:
    final.add_outline_item(f"{case} {name}", captions[case][0]-1)
dest_pdf = OUTPUT / FINAL_RENDER.name
with dest_pdf.open("wb") as stream:
    final.write(stream)
delivered = PdfReader(dest_pdf)
assert delivered.metadata["/Ownership"] == OWNER
assert [p.extract_text() for p in delivered.pages] == document_text
assert all(a.get_contents().get_data() == b.get_contents().get_data()
           for a,b in zip(delivered.pages,rendered.pages))

projects = ["图08_准静态通过节点", "图17_拟建台架与测点", "图18_台架试验与数据处理"]
for name in projects:
    shutil.copyfile(WORK / "figures" / (name + ".drawio"), SOURCES / (name + ".drawio"))
shutil.copyfile(WORK/"figures/图21_离散边界对照.xlsx", SOURCES/"图21_离散边界对照.xlsx")
for name in projects + ["图21_离散边界对照"]:
    with Image.open(WORK/"figures"/(name + ".png")) as pic:
        meta = PngImagePlugin.PngInfo()
        meta.add_itxt("Ownership", OWNER)
        pic.save(SOURCES/(name + ".png"), pnginfo=meta)
for name in ["图08_边界核对.csv", "图21_同编号数值输入.csv"]:
    shutil.copyfile(WORK/"figures"/name, SOURCES/name)
shutil.copyfile(ROOT/"work/research_v3/results/four_contact_map.csv",
                SOURCES/"图08_原始离散网格.csv")

section = """# V2 申报表图表检查与修改说明

原 V2 正文的图1至图22均有图片和图注。封面校徽另计。审核发现缺项主要集中在实施说明。台架原有试验流程和测量要求，缺少显示传感器所在支路的实体布置示意。关键试验分组和次数散落在段落中。图8使用颜色区分二元判定，两个面板重复呈现相同的姿态方向信息。原图20的图例、浅色符号和判据线在缩小打印后较难分辨。

| 修订项 | PDF位置 | 主要变化 |
| --- | ---: | --- |
| 图8 准静态通过节点 | 第21页 | 将每种配置的25个姿态角、51个误差节点与原 Veusz 模型逐值核对。各配置在采样姿态上的二值边界分别一致，可压为两条采样范围。标注最后通过和首个未通过节点。 |
| 图17 拟建台架及测点 | 第32页 | 新增总力、探头独立轴向力、三足支撑支路和可调倾角壁板。绘出统一时标下拟记录的各类信号。 |
| 图18 试验与数据处理 | 第32页 | 原图17重绘。增加过载、触限和信号异常分支，保留异常原始记录和参数回填前后版本。 |
| 表1 试验矩阵 | 第33页 | 新增可编辑 Word 表格。核心对照含27种组合、每组10次，共270次。边界追加不少于30次，探索工况单列。 |
| 表2 测量项目 | 第33页 | 沿用测量要求和判据，补独立表题。 |
| 图21 规定边界数值对照 | 第39页 | 原图20重绘。采用三类灰度标记和组内错开，保留零余量及探头研究力窗两种参照。八个条件的输入表置于同页。 |

图17与图18为拟建方案。具体传感器型号、量程、采样率、接线图和台架实物照片可在器材确定或样机装配后补齐。图8和图21基于既有数值计算。图8注明离散节点，图21各配置共用场景编号，列出的通过数适用于该计算批次。

交接包附带的 V2 PDF 为55页。本机用同一排版环境重导出 V2 原稿和修订稿，均为45页。科研项目填报栏目独占第5页。原75处 Word 数学对象及模板样式保留。修订后序号为图1至图23，申报表正文保留。

图源目录含 draw.io 原生图源、原生电子表格散点图及所用数据表。图8原始网格取自本项目四接触计算。图21使用既有八个边界工况记录，保留 P0、Q、QF 的原始纵坐标。横向显示偏移为−0.17、0、+0.17。Q-R通过数仍在正文对照表。

<!-- 项目团队 -->
"""
(OUTPUT/"图表检查与修改说明.md").write_text(section)
b_hash = {sha(f) for f in (WORK/"baseline").glob("page-*.png")}
identical_count = sum(sha(f) in b_hash for f in RENDER.glob("page-*.png"))
validation = json.loads((WORK/"word_validation.json").read_text())
validation.update(package_pdf_preview_pages=len(PdfReader(SOURCE_PDF).pages),
                  v2_local_render_pages=len(PdfReader(ORIGINAL_RENDER).pages),
                  revised_pages=len(rendered.pages), research_form_pages=research_form,
                  unaltered_render_pages=identical_count,
                  captions=captions, record_owner=OWNER)
validation["sha256"] = {str(f.relative_to(OUTPUT)): sha(f) for f in OUTPUT.rglob("*")
                        if f.is_file() and not f.name.startswith(".")}
(OUTPUT/".图表交付核验.json").write_text(json.dumps(validation,ensure_ascii=False,indent=2))
print({key: value for key, value in validation.items() if key not in ("sha256", "captions")})
