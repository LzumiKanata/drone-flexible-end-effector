"""Prepare native draw.io drawings and verify their numerical inputs."""
from pathlib import Path
import ast
import csv
from collections import defaultdict
from xml.etree import ElementTree as ET

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
DEST = WORK / "figures"
INK = "#202020"
MID = "#6A6A6A"
LIGHT = "#F2F2F2"


class Figure:
    def __init__(self, name):
        self.name = name
        self.file = ET.Element("mxfile", host="Desktop")
        self.file.append(ET.Comment(" 项目团队 "))
        diagram = ET.SubElement(self.file, "diagram", name=name, id="figure")
        model = ET.SubElement(diagram, "mxGraphModel", background="#FFFFFF")
        self.root = ET.SubElement(model, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")
        self.count = 1

    def cell(self, **attributes):
        self.count += 1
        return ET.SubElement(self.root, "mxCell", id=str(self.count), parent="1", **attributes)

    def box(self, x, y, w, h, content="", *, fill="#FFFFFF", stroke=INK,
            font=23, bold=False, align="center", shape="rounded=0", spacing=5):
        style = (f"{shape};fillColor={fill};strokeColor={stroke};strokeWidth=1.6;"
                 f"html=1;whiteSpace=wrap;align={align};verticalAlign=middle;"
                 f"fontColor={INK};fontFamily=PingFang SC;fontSize={font};"
                 f"fontStyle={int(bold)};spacing={spacing};")
        cell = self.cell(value=content.replace("\n", "<br>"), vertex="1", style=style)
        ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h),
                      attrib={"as": "geometry"})

    def label(self, x, y, w, h, content, *, font=23, bold=False, align="left"):
        self.box(x, y, w, h, content, fill="none", stroke="none",
                 font=font, bold=bold, align=align, shape="text", spacing=0)

    def line(self, points, *, arrow=False, dashed=False, color=INK, width=2):
        style = (f"edgeStyle=none;rounded=0;endArrow={'block' if arrow else 'none'};"
                 f"endFill=1;strokeWidth={width};strokeColor={color};dashed={int(dashed)};")
        cell = self.cell(edge="1", style=style)
        geo = ET.SubElement(cell, "mxGeometry", relative="1", attrib={"as": "geometry"})
        for end, name in ((points[0], "sourcePoint"), (points[-1], "targetPoint")):
            ET.SubElement(geo, "mxPoint", x=str(end[0]), y=str(end[1]), attrib={"as": name})
        if len(points) > 2:
            array = ET.SubElement(geo, "Array", attrib={"as": "points"})
            for x, y in points[1:-1]:
                ET.SubElement(array, "mxPoint", x=str(x), y=str(y))

    def save(self):
        ET.indent(self.file)
        ET.ElementTree(self.file).write(DEST / f"{self.name}.drawio", encoding="utf-8",
                                        xml_declaration=True)


def feasibility():
    source = ROOT / "work/research_v3/results/four_contact_map.csv"
    rows = defaultdict(dict)
    with source.open() as stream:
        for row in csv.DictReader(stream):
            rows[row["group"]][float(row["angle_deg"]), float(row["error_mm"])] = row["feasible"] == "True"
    model = ROOT / "work/final40/figures/12_four_contact.vsz"
    expected = {}
    for line in model.read_text().splitlines():
        if line.startswith("SetData2D"):
            code, matrix = (ast.literal_eval(arg) for arg in ast.parse(line).body[0].value.args)
            expected[code] = matrix

    fig = Figure("图08_准静态通过节点")
    fig.label(24, 8, 875, 40, "在 25 个初始姿态采样角（0–12°）下，边界节点相同",
              font=24, bold=True)
    origin, scale = 188, 125
    y_axis = 280
    for tick in range(6):
        x = origin + scale * tick
        fig.line([(x, 59), (x, y_axis)], color="#C5C5C5", width=1)
        fig.line([(x, y_axis), (x, y_axis + 8)], width=1.4)
        fig.label(x - 25, y_axis + 8, 50, 31, str(tick), font=22, align="center")
    fig.line([(origin, y_axis), (origin + 5 * scale, y_axis)], width=1.6)
    fig.label(380, 322, 260, 32, "切向定位误差 / mm", font=23, align="center")
    summaries = []
    for j, group in enumerate(("P0", "Q")):
        values = rows[group]
        angles = sorted({angle for angle, _ in values})
        errors = sorted({error for _, error in values})
        grid = [[int(values[angle, error]) for error in errors] for angle in angles]
        assert grid == expected[group]
        assert len({tuple(row) for row in grid}) == 1
        last = max(error for error, ok in zip(errors, grid[0]) if ok)
        first_fail = min(error for error, ok in zip(errors, grid[0]) if not ok)
        assert all(bool(value) == (error <= last) for error, value in zip(errors, grid[0]))
        cy = 112 + j * 111
        fig.label(25, cy - 22, 127, 42, "前期 P0" if j == 0 else "联合 Q", font=26, bold=True)
        fig.line([(origin, cy), (origin+last*scale, cy)], width=7)
        fig.line([(origin+first_fail*scale, cy), (origin+5*scale, cy)], color=MID, width=3, dashed=True)
        fig.box(origin+last*scale-6, cy-6, 12, 12, fill=INK, shape="ellipse")
        fig.box(origin+first_fail*scale-7, cy-7, 14, 14, fill="#FFFFFF", stroke=MID, shape="rhombus")
        fig.label(origin+last*scale-73, cy-47, 136, 29, f"{last:.1f} 通过", font=21, align="right")
        fig.label(origin+first_fail*scale-13, cy+12, 168, 29, f"{first_fail:.1f} 未通过", font=21)
        summaries.append((group, len(angles), len(errors), f"{last:.1f}", f"{first_fail:.1f}"))
    fig.line([(28, 383), (77, 383)], width=6)
    fig.label(90, 368, 204, 30, "通过的采样范围", font=21)
    fig.line([(304, 383), (353, 383)], color=MID, width=3, dashed=True)
    fig.label(366, 368, 204, 30, "未通过的采样范围", font=21)
    fig.label(596, 368, 285, 30, "定位误差采样间隔 0.1 mm", font=21)
    fig.save()
    with (DEST / "图08_边界核对.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("配置", "姿态采样数", "定位误差采样数", "最后通过_mm", "首个未通过_mm"))
        writer.writerows(summaries)


def bench():
    fig = Figure("图17_拟建台架与测点")
    fig.label(22, 12, 954, 38, "机械布置  /  侧视示意", font=28, bold=True)
    fig.line([(22, 55), (999, 55)], color="#A0A0A0", width=1)
    fig.box(27, 136, 149, 108, "线性进给台\n位移与速度", fill=LIGHT, bold=True)
    fig.box(213, 151, 120, 78, "总力测点\nN", fill="#E2E2E2", bold=True)
    fig.box(374, 126, 208, 129, "可换末端\n缓冲与双轴对准", fill=LIGHT, bold=True)
    fig.box(638, 165, 112, 57, "探头力 Q", fill="#E2E2E2", bold=True)
    fig.box(802, 165, 86, 57, "探 头", fill="#FFFFFF", font=22)
    fig.box(951, 106, 30, 180, fill="#C9C9C9")
    fig.label(830, 62, 160, 36, "可调倾角壁板", font=23, bold=True, align="right")
    fig.line([(176,190),(213,190)],arrow=True)
    fig.line([(333,190),(374,190)],arrow=True)
    fig.line([(582,193),(638,193)],arrow=True)
    fig.line([(750,193),(802,193)],arrow=True)
    fig.line([(888,193),(951,193)],arrow=True)
    fig.line([(582,145),(615,145),(615,119),(951,119)],arrow=True)
    fig.line([(582,237),(615,237),(615,268),(951,268)],arrow=True)
    fig.label(666, 88, 195, 27, "三足支撑支路", font=21)
    fig.label(29, 73, 136, 32, "法向进给 xₙ", font=21)
    fig.line([(164, 89), (239, 89)], arrow=True, width=1.4)
    fig.label(26, 280, 950, 34, "位移和倾角相对壁板测量。足端力可独立测量时，逐足记录。", font=21)
    fig.line([(22, 328), (999, 328)], color="#A0A0A0", width=1)
    fig.label(22, 341, 954, 38, "信号采集  /  共用时间基准", font=28, bold=True)
    for x, name in [(26,"总力与探头力"),(278,"位移与倾角"),(530,"独立足端力*"),(782,"接触影像*")]:
        fig.box(x, 396, 200, 52, name, fill=LIGHT, font=22)
        fig.line([(x+100,448),(x+100,473)],arrow=True)
    fig.box(26, 473, 956, 63, "统一触发与时标核对   →   校准、饱和检查   →   保存原始数据与工况编号",
            fill="#E7E7E7", font=23, bold=True)
    fig.label(26, 551, 956, 37, "* 按器材条件配置。接线、量程及采样率在器材确定后细化。", font=21)
    fig.save()


def workflow():
    fig = Figure("图18_台架试验与数据处理")
    fig.label(22, 12, 965, 41, "同条件试验与异常处置", font=28, bold=True)
    fig.line([(22, 58), (990, 58)], color="#A0A0A0", width=1)
    for x, label in [
        (24,"01  单元标定\n刚度、零点、回差与时延"),
        (336,"02  配对运行\n同速度、姿态与壁板条件"),
        (648,"03  同步采集\n双力、位姿、足端"),
    ]:
        fig.box(x, 82, 274, 86, label, fill=LIGHT, font=22, bold=True)
    fig.line([(298,125),(336,125)],arrow=True)
    fig.line([(610,125),(648,125)],arrow=True)
    fig.line([(785,168),(785,209)],arrow=True)
    fig.box(664, 209, 242, 104, "过载、触限\n或信号异常？", shape="rhombus", font=20)
    fig.box(336, 226, 274, 72, "04  按统一判据评估\n峰值、双力窗与接触状态", fill=LIGHT, font=22)
    fig.line([(664,261),(610,261)],arrow=True)
    fig.label(614, 228, 44, 28, "否", font=18, align="center")
    fig.box(24, 226, 274, 72, "05  同编号配对统计\n保存差值与失败工况", fill=LIGHT, font=22)
    fig.line([(336,261),(298,261)],arrow=True)
    fig.box(648, 353, 274, 68, "停机／待复核\n保存原因与原始记录", fill="#E5E5E5", font=22)
    fig.line([(785,313),(785,353)],arrow=True)
    fig.label(792, 317, 39, 28, "是", font=18)
    fig.box(24, 353, 544, 68, "回填标定参数后复算差异工况\n分别保存原配置、修正配置与复测记录", fill="#FFFFFF", font=22)
    fig.line([(160,298),(160,353)],arrow=True)
    fig.label(24, 438, 899, 31, "因故重试时保留原记录。试验阈值与停机条件由预试确定。", font=21)
    fig.save()


if __name__ == "__main__":
    feasibility()
    bench()
    workflow()
