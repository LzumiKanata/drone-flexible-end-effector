from pathlib import Path
from shutil import copy2
import csv
import hashlib
import json
import re

from pypdf import PdfReader, PdfWriter

from revise_word import BASE, DEST, ROOT, TITLE, WORK

LABELS = {
    5: "解析约束。重新核算161个总反力位置。线型分别表示抗扰下界、计入及忽略探头分流的上界。",
    6: "CAD派生计算。左图使用361个方向结果，右图使用181个残余载荷水平。点线标记刚度可行带闭合位置，约0.074 N。",
    7: "公差角点计算。复算121个刚度位置，圆点标出350 N/m、2.522 mm名义设计点。",
    8: "准静态网格。保留上版离散节点图。P0与Q的最后通过节点分别为2.4和3.3 mm，首个失效节点分别为2.5和3.4 mm。",
    11: "左图为两个CAD候选的派生反射质量，右图为36条先导计算峰值。右图同一编号表示共同工况，按点展示。",
    12: "准静态解析结果。复算左右图预算，轴承损失图取非负扭矩域，边界内的余量取决于0.020 N导向阻力假设。",
    13: "同版轮廓数据。左图按等比例坐标显示工作轮廓、滚子中心轨迹和构造线。右图中的5个圆点是给定回缩位置的理论结果。",
    19: "前期双质量模型。四种主配置各96工况，以不平滑的经验阶梯显示。原表刚性R最大值40.6919 N，已完整纳入坐标范围。",
    20: "七自由度模型。三种配置共用120个工况，以经验阶梯显示两项指标。右图虚线为0.8–1.2 N研究力窗。累计占比以该批工况为分母。",
    21: "边界数值计算。保留上版离散散点，三种配置按同一八项工况比较。零摩擦余量和力窗用虚线标示。",
    22: "同一批96个编号的工况、两种力律、两档突出量，共384条原表结果。两面板用相同尺度，逐点显示并保留力窗外结果。",
    23: "无外部输入、无凸轮传动惯量的单次数值释放算例。全时程含2501个保存点，圆点每0.020 s标示一个既有输出值。",
}


def main():
    sources = DEST / "图表源文件"
    picdir = sources / "单图"
    inputs = sources / "数据与原图档案"
    other = sources / "保留图源"
    for folder in (sources, inputs, other, picdir):
        folder.mkdir(exist_ok=True)
    ledger = json.loads((WORK/"build/sources.json").read_text())
    rows = []
    for number, records in ledger.items():
        loc = inputs / f"图{int(number):02d}"
        loc.mkdir(exist_ok=True)
        for entry in records:
            source = ROOT / entry["source"]
            target = loc / source.name
            copy2(source, target)
            assert hashlib.sha256(target.read_bytes()).hexdigest() == entry["sha256"]
            rows.append((number, str(target.relative_to(sources)), entry["sha256"], entry["check"]))
        copy2(WORK / f"build/图{int(number):02d}.png", picdir)
    for old in sorted((BASE / "图表源文件").iterdir()):
        if not old.is_file():
            continue
        target = other / old.name
        copy2(old, target)
        if old.suffix == ".csv":
            check = "保留前版已核对的离散数值与原始工况，不改文件内容。"
            rows.append((old.name[1:3], str(target.relative_to(sources)),
                         hashlib.sha256(target.read_bytes()).hexdigest(), check))
    with (sources/"来源与校验清单.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(("图号", "交付相对路径", "SHA-256", "核对方式"))
        writer.writerows(sorted(rows, key=lambda r: (int(r[0]), r[1])))
    for name in ("数值图表_可编辑.xlsx", "新版数值图_矢量图册.pdf"):
        copy2(WORK / "build" / name, sources)

    original = PdfReader(WORK / f"render/{TITLE}.pdf")
    page_index = {}
    for no, page in enumerate(original.pages, 1):
        for match in re.finditer(r"(?m)^\s*图\s*(\d+)\s+", page.extract_text()):
            number = int(match.group(1))
            assert number not in page_index
            page_index[number] = no
            assert len(page.images) >= 1, (number, no)
    assert set(page_index) == set(range(1, 24)), page_index
    assert len(original.pages) >= 40
    pdf_output = DEST / f"{TITLE}.pdf"
    writer = PdfWriter(clone_from=original)
    writer.add_metadata({"/Title": TITLE, "/Ownership": "项目团队"})
    section = writer.add_outline_item("数值图表", page_index[5]-1)
    for number in LABELS:
        writer.add_outline_item(f"图{number}｜第{page_index[number]}页",page_index[number]-1,parent=section)
    with pdf_output.open("wb") as stream:
        writer.write(stream)
    final = PdfReader(pdf_output)
    assert len(final.pages) == len(original.pages)
    assert final.metadata.get("/Ownership") == "项目团队"
    assert all(p.extract_text() == q.extract_text() for p, q in zip(final.pages, original.pages))
    lead = (
        "# 图表证据与修改说明\n\n"
        f"本次从V2图表优化版另存并更新10张数值图，复核图8和图21的原有离散表达。"
        f"本机导出的PDF为{len(final.pages)}页，共23幅编号图。图号及页码以下方索引为准。\n\n"
        "数值图均出自项目已有解析计算、CAD派生量或模型仿真。现有材料中没有与这些数值图对应的台架或飞行实测记录。"
        "项目模型假设、失败工况和数值范围随图注明示。\n\n"
        "| 图号 | PDF页 | 证据与呈现方式 |\n| --- | ---: | --- |\n"
    )
    index = "".join(f"| 图{num} | {page_index[num]} | {fact} |\n" for num, fact in LABELS.items())
    source_note = (
        "\n图表源文件内的XLSX可用Excel或LibreOffice Calc直接编辑。各图对应的数据表可在"
        "工作表菜单取消隐藏。曲线和散点以原生图表导出，另附可放大的矢量图册和独立PNG。"
        "CSV清单逐项列明输入档案、SHA-256及核对方法。原始记录的内容和哈希已核对。\n"
    )
    (DEST/"图表证据与修改说明.md").write_text(lead+index+source_note,encoding="utf-8")
    print(f"已交付{len(final.pages)}页、23图、{len(rows)}条源文件校验记录；图号页码 {page_index}")


if __name__ == "__main__":
    main()
