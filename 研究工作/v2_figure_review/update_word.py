"""Patch V2's figure slots while preserving its document template parts."""
from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import io
import json
import re

from lxml import etree as ET
from PIL import Image, ImageChops, PngImagePlugin
import pypdfium2

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
FIGURES = WORK / "figures"
OUTPUT = ROOT / "outputs/申报表V2_图表优化_2026-12-12"
SOURCE = next((WORK / "source/01_当前主稿").glob("*.docx"))
DESTINATION = OUTPUT / "创新项目申报表_V2_图表优化版.docx"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
NS = {"w": W, "a": A, "r": R, "wp": WP, "pic": PIC,
      "m": "http://schemas.openxmlformats.org/officeDocument/2006/math"}
OWNER = "项目团队"


def xpath(element, query):
    return element.xpath(query, namespaces=NS)


def xml(element):
    return ET.tostring(element, encoding="UTF-8", xml_declaration=True, standalone=True)


def text(element):
    return "".join(xpath(element, ".//w:t/text()"))


def rewrite_text(element, content):
    nodes = xpath(element, ".//w:t")
    assert len(nodes) == 1, text(element)
    nodes[0].text = content


def update_picture(paragraph, picture, label, width):
    with Image.open(picture) as image:
        height = round(width * image.height / image.width)
    for extent in xpath(paragraph, ".//wp:extent | .//a:xfrm/a:ext"):
        extent.set("cx", str(width))
        extent.set("cy", str(height))
    for item in xpath(paragraph, ".//wp:docPr"):
        item.set("descr", label)
    for item in xpath(paragraph, ".//pic:cNvPr"):
        item.set("name", picture.name)


def cap_table(table_template, caption_template):
    caption = deepcopy(caption_template)
    rewrite_text(caption, "表1  核心对照与边界试验矩阵（拟）")
    ET.SubElement(xpath(caption, "./w:pPr")[0], f"{{{W}}}keepNext")
    table = deepcopy(table_template)
    content_rows = [
        ("试验层级", "因素与分组", "计划规模与记录"),
        ("核心对照", "3级接近速度 × 3级初始姿态 × 3类末端",
         "27种组合，每组10次，共270次。按同一工况编号配对。"),
        ("边界追加", "低摩擦、较高接近速度及偏差上限，以预试定档",
         "不少于30次。记录力窗失守、滑移、离壁与触限。"),
        ("探索对照", "换芯、阻尼旁路、倾转锁止及条件具备后的曲面",
         "单列工况与次数。曲面另记曲率半径和测点位置。"),
    ]
    for row in xpath(table, "./w:tr")[len(content_rows):]:
        table.remove(row)
    for index, (row, values) in enumerate(zip(xpath(table, "./w:tr"), content_rows)):
        properties = xpath(row, "./w:trPr")
        if not properties:
            properties = [ET.Element(f"{{{W}}}trPr")]
            row.insert(0, properties[0])
        if not xpath(row, "./w:trPr/w:cantSplit"):
            ET.SubElement(properties[0], f"{{{W}}}cantSplit")
        if index == 0 and not xpath(row, "./w:trPr/w:tblHeader"):
            ET.SubElement(properties[0], f"{{{W}}}tblHeader")
        for cell, value in zip(xpath(row, "./w:tc"), values):
            rewrite_text(cell,value)
    return caption, table


def crop_calc_plot():
    pdf_path = FIGURES / "图21_离散边界对照.pdf"
    with pypdfium2.PdfDocument(pdf_path) as pdf:
        assert len(pdf) == 1
        raster = pdf[0].render(scale=4).to_pil().convert("RGB")
        left, top, right, bottom = ImageChops.difference(
            raster, Image.new("RGB", raster.size, "white")
        ).getbbox()
        cropped = raster.crop((max(left-20, 0), max(top-20,0), min(right+20, raster.width),
                               min(bottom+20,raster.height)))
        cropped.save(pdf_path.with_suffix(".png"))


def marked_png(path):
    with Image.open(path) as image:
        buffer = io.BytesIO()
        marker = PngImagePlugin.PngInfo()
        marker.add_itxt("Ownership", OWNER)
        image.save(buffer, format="PNG", pnginfo=marker)
        return buffer.getvalue()


def main():
    crop_calc_plot()
    with ZipFile(SOURCE) as archive:
        original = {name: archive.read(name) for name in archive.namelist()}
    doc = ET.fromstring(original["word/document.xml"])
    relations = ET.fromstring(original["word/_rels/document.xml.rels"])
    paragraphs = xpath(doc, "/w:document/w:body//w:p")
    original_math = [ET.tostring(node, with_tail=False) for node in xpath(doc, "//m:oMath")]
    original_caption_numbers = [int(match.group(1)) for p in paragraphs
                                if (match := re.match(r"^图(\d+)\s{2}", text(p)))]
    assert original_caption_numbers == list(range(1,23))
    original_images = len(xpath(doc, "//a:blip[@r:embed]"))

    pictures = {
        "word/media/bridge_207.png": (FIGURES / "图08_准静态通过节点.png", 485,
                                   "两种配置的切向定位误差通过节点", 4740000),
        "word/media/image3.png": (FIGURES / "图18_台架试验与数据处理.png", 705,
                                 "台架对照、异常处置、配对统计与参数回填", 4900000),
        "word/media/bridge_212.png": (FIGURES / "图21_离散边界对照.png", 843,
                                   "八个编号工况的保守摩擦余量及稳定探头力", 5100000),
    }
    changes = {}
    for target, (figure, index, description, width) in pictures.items():
        update_picture(paragraphs[index], figure, description, width)
        changes[target] = marked_png(figure)

    bench = deepcopy(paragraphs[705])
    drawing_id = max(int(v) for v in xpath(doc, "//wp:docPr/@id")) + 1
    for node in xpath(bench, ".//wp:docPr"):
        node.set("id", str(drawing_id))
        node.set("name", "拟建台架与测点")
    picture_id = "rIdV2BenchFigure"
    assert all(relation.get("Id") != picture_id for relation in relations)
    xpath(bench, ".//a:blip")[0].set(f"{{{R}}}embed", picture_id)
    tag = relations[0].tag
    ET.SubElement(relations, tag, Id=picture_id, Type=f"{R}/image", Target="media/v2_bench_plan.png")
    new_figure = FIGURES / "图17_拟建台架与测点.png"
    update_picture(bench, new_figure, "台架机械布置、总力和探头力测点及同步采集", 5010000)
    changes["word/media/v2_bench_plan.png"] = marked_png(new_figure)

    bench_caption = deepcopy(paragraphs[706])
    rewrite_text(bench_caption, "图17  拟建台架的机械布置、测力位置与同步采集")
    methods_table = next(t for t in xpath(doc, "//w:tbl")
                         if xpath(t, "./w:tr[1]/w:tc[1]//w:t/text()") == ["测量或控制量"])
    table_caption, matrix = cap_table(methods_table, paragraphs[706])
    methods_caption = deepcopy(table_caption)
    rewrite_text(methods_caption, "表2  台架测量项目与记录要求（拟）")
    xpath(methods_caption, "./w:pPr/w:spacing")[0].set(f"{{{W}}}before", "100")
    methods_table.addprevious(methods_caption)
    bench_intro = deepcopy(paragraphs[704])
    rewrite_text(bench_intro, "拟将总力测点布置在进给端与末端之间，将探头力测点布置在独立探头支路。"
                            "位移、倾角及足端观测按同一时标记录。图17给出测点位置与同步关系，"
                            "具体接线、量程及采样频率随实际器材确定。")
    for node in (bench_intro, bench, bench_caption):
        paragraphs[705].addprevious(node)
    paragraphs[706].addnext(matrix)
    paragraphs[706].addnext(table_caption)

    edits = {
        486: "图8  四接触准静态网格中切向定位误差的通过节点",
        487: "在0–12°的25个初始姿态采样角下，逐一检查摩擦余量、各足载荷、残余倾角和探头力窗口。"
             "摩擦、足载荷及残余倾角按24个误差方位汇总。P0与Q在各采样角下的通过结果分别一致，"
             "最后通过节点为2.4和3.3 mm。图示为规定网格的计算结果，现场可用范围待试验确定。",
        704: "以可调倾角的平面壁板完成核心对照。试验分组与计划次数见表1。具体档位和停机条件由预试确定。"
             "换芯容差、阻尼旁路及倾转锁止按专题记录。曲面工况在夹具和测量条件落实后开展。",
        706: "图18  台架试验、异常处置与同条件数据处理流程（拟）",
        844: "图21  八个规定工况的摩擦余量与稳定探头力（数值计算）",
        863: "同编号使用相同工况。P0、Q与QF仅在编号内错开显示，点间无连线。"
             "两图虚线分别标记零摩擦余量及0.8–1.2 N研究力窗。Q-R综合通过数见对照表。",
        961: "数据图保留逐工况CSV和可编辑源文件。图8使用原准静态网格结果，图21对应规定边界场景表。"
             "总体路线图及台架图保留可编辑图源。后续试验沿用场景编号、数据字典及版本记录。",
    }
    for index, new_text in edits.items():
        rewrite_text(paragraphs[index], new_text)
    for index in (819, 825, 904, 920):
        previous = text(paragraphs[index])
        match = re.match(r"图(\d+)(.*)", previous)
        rewrite_text(paragraphs[index], f"图{int(match.group(1))+1}{match.group(2)}")

    current_captions = [int(match.group(1)) for p in xpath(doc, "/w:document/w:body//w:p")
                        if (match := re.match(r"^图(\d+)\s{2}", text(p)))]
    assert current_captions == list(range(1, 24))
    assert len(xpath(doc, "//a:blip[@r:embed]")) == original_images+1
    assert original_math == [ET.tostring(node, with_tail=False) for node in xpath(doc, "//m:oMath")]
    assert len(xpath(doc, "//w:tbl")) == 35
    ids = xpath(doc, "//wp:docPr/@id")
    assert len(ids)==len(set(ids))
    changes["word/document.xml"] = xml(doc)
    changes["word/_rels/document.xml.rels"] = xml(relations)
    core = ET.fromstring(original["docProps/core.xml"])
    keyword_tag = "{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}keywords"
    keywords = core.find(keyword_tag)
    if keywords is None:
        keywords = ET.SubElement(core, keyword_tag)
    keywords.text = OWNER
    changes["docProps/core.xml"] = xml(core)
    with ZipFile(DESTINATION, "w", ZIP_DEFLATED) as revised:
        for key in dict.fromkeys(original.keys() | changes.keys()):
            revised.writestr(key, changes[key] if key in changes else original[key])
    with ZipFile(DESTINATION) as revised:
        assert revised.testzip() is None
        assert all(revised.read(name) == value for name, value in original.items() if name not in changes)
    check = {"original_figures": 22, "revised_figures": 23, "new_editable_tables": 1,
             "math_nodes_preserved": len(original_math),
             "preserved_package_parts": len(set(original) - set(changes))}
    (WORK / "word_validation.json").write_text(json.dumps(check, ensure_ascii=False, indent=2))
    print(check)


if __name__ == "__main__":
    main()
