from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import re
import sys

from lxml import etree as ET

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
sys.path.insert(0, str(WORK.parent / "v2_figure_review"))
from update_word import xpath, xml, text, rewrite_text, update_picture

BASE = ROOT / "outputs/申报表V2_图表优化_2026-12-12"
DEST = ROOT / "outputs/申报表V2_论文图表修订_2026-12-12"
TITLE = "创新项目申报表_V2_论文图表修订版"
IMAGES = {
    5: (204, "探头分流约束下的切向刚度边界（解析计算）"),
    6: (205, "安装方向的CAD重力映射与残余载荷约束（计算）"),
    7: (206, "公差角点给出的名义突出量边界及设计点（计算）"),
    11: (210, "CAD传动反射质量与12个共同先导工况的探头峰值（计算）"),
    12: (213, "准静态误差预算与轴承损失零余量边界（解析计算）"),
    13: (214, "凸轮工作轮廓、滚子构造位置与压力角（解析计算）"),
    19: (201, "前期双质量模型的总反力峰值经验分布（每种配置96工况）"),
    20: (211, "七自由度模型的总力峰值与稳定探头力经验分布（120个共同工况）"),
    22: (215, "两档突出量下的安装误差与稳定探头力（384条配对计算结果）"),
    23: (216, "原目标力律模型的无外部输入释放（单次数值算例）"),
}
EDITS = {
    "先导场景中，忽略凸轮惯量": (
        "先导场景中，忽略凸轮惯量、B版和C版的探头瞬态峰值最大值分别约为1.896、5.697和5.109 N。"
        "C的峰值低于B。关键工况经Radau复核。探头可承受的瞬态峰值须单独确认，再用于设定接近速度、"
        "缓冲及介质条件。"
    ),
    "由耗散功率将轴承损失扭矩": (
        "由耗散功率将轴承损失扭矩映射到回缩阻力。B版相应系数上界约0.5311/mm和4.8217/mm。"
        "两处轴承损失与导向阻力共同占用预算。图12b按导向阻力0.020 N计算，"
        "实线为零余量边界，线下且两扭矩非负的范围满足该预算。"
    ),
    "轮廓图增加轴心": (
        "图13a按等比例坐标绘制轴心O、半径2.5 mm的滚子及0、2、4 mm回缩参考位置。"
        "点线表示滚子和构造边，粗实线表示工作轮廓。图13b的圆点取自整数回缩位置的解析计算，"
        "同版CAD工作曲线的法向重建力另行归档。"
    ),
    "前期已完成双质量法向模型120组": (
        "前期双质量模型完成120组参数筛选及6种配置各96工况的对照。图19展示其中四种主配置，"
        "阶梯高度表示每组工况的累计占比。刚性R的最大峰值为40.69 N。"
        "筛选P的峰值中位数约8.67 N，单轴S约7.65 N。阻尼作用仍需按工况验证。"
    ),
    "首轮七自由度研究将前期参数": (
        "首轮七自由度计算比较P0、联合候选Q和较硬探头Q-R，三者共用冻结参数后生成的120个工况。"
        "图20经验分布描述该批数值输出，右图虚线标出0.8和1.2 N的研究力窗。"
        "采用CAD惯量的后续计算批次另列，其结果待台架试验复核。"
    ),
    "前述线性芯和近恒力芯使用了不同": (
        "为控制安装位置对恢复力律比较的影响，安排两种力律与两档突出量的交叉对照。"
        "复用两组前期结果，补充192次积分，四组共用相同编号的96个工况。"
        "图22逐点显示计算结果，灰虚线标出0.8–1.2 N研究力窗。"
    ),
    "数据图保留逐工况CSV和可编辑源文件": (
        "数据图按解析边界、CAD派生量和动力学输出标注来源，分别保留逐工况原表、"
        "原生图表工程及核对记录。总体路线和台架图保留可编辑源文件。"
        "后续试验沿用工况编号、数据字典及版本记录。"
    ),
}


def main():
    baseline, = BASE.glob("*.docx")
    with ZipFile(baseline) as file:
        original = {key: file.read(key) for key in file.namelist()}
    doc = ET.fromstring(original["word/document.xml"])
    relation = {a.get("Id"): a.get("Target") for a in
                ET.fromstring(original["word/_rels/document.xml.rels"])}
    paragraphs = xpath(doc, "/w:document/w:body//w:p")
    captions = {int(match.group(1)): para for para in paragraphs
                if (match := re.match(r"^图(\d+)\s{2}", text(para)))}
    assert set(captions) == set(range(1, 24))
    drawings = {}
    for para in paragraphs:
        for rid in xpath(para, ".//a:blip/@r:embed"):
            drawings[relation[rid]] = para
    formulas = [ET.tostring(node) for node in xpath(doc, "//m:oMath")]
    changes = {}
    for number, (media, label) in IMAGES.items():
        target = f"media/bridge_{media}.png"
        raster = WORK / f"build/图{number:02d}.png"
        update_picture(drawings[target], raster, label, 5100000 if number in (6,11,12,13,20,22) else 4790000)
        rewrite_text(captions[number], f"图{number}  {label}")
        changes["word/"+target] = raster.read_bytes()
    for prefix, edited in EDITS.items():
        matches = [p for p in paragraphs if text(p).startswith(prefix)]
        assert len(matches) == 1, (prefix, len(matches))
        rewrite_text(matches[0], edited)
    expected = ET.fromstring(original["word/document.xml"])
    assert formulas == [ET.tostring(node) for node in xpath(doc, "//m:oMath")]
    assert len(xpath(doc, "//w:tbl")) == len(xpath(expected, "//w:tbl")) == 35
    assert xpath(doc, "//a:blip/@r:embed") == xpath(expected, "//a:blip/@r:embed")
    assert len(formulas) == 75 and len(xpath(doc, "//a:blip")) == 24
    changes["word/document.xml"] = xml(doc)
    DEST.mkdir(exist_ok=True)
    dest = DEST / f"{TITLE}.docx"
    with ZipFile(dest,"w",ZIP_DEFLATED) as target:
        for key, data in original.items():
            target.writestr(key, changes.get(key, data))
    with ZipFile(dest) as target:
        assert target.testzip() is None
        assert all(target.read(key) == data for key, data in original.items() if key not in changes)
    print(f"{dest.name}，核对23个图题、24个插图、35处表格、75个公式对象")


if __name__ == "__main__":
    main()
