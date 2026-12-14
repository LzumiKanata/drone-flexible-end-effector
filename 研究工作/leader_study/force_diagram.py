"""Write the editable free-body diagram for rendering by draw.io Desktop."""

from pathlib import Path
from xml.etree import ElementTree as ET


folder = Path(__file__).resolve().parent
document = ET.Element("mxfile", host="Desktop")
document.append(ET.Comment(" 项目团队 "))
diagram = ET.SubElement(document, "diagram", id="wall-forces", name="贴墙静力")
model = ET.SubElement(diagram, "mxGraphModel", page="1", pageWidth="920", pageHeight="510", background="#FFFFFF")
root = ET.SubElement(model, "root")
ET.SubElement(root, "mxCell", id="0")
ET.SubElement(root, "mxCell", id="1", parent="0")


def box(identifier, x, y, width, height, *, label="", style=""):
    cell = ET.SubElement(root, "mxCell", id=identifier, value=label, vertex="1", parent="1", style=style)
    ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(width), height=str(height), attrib={"as": "geometry"})


def line(identifier, start, end, *, arrow=False, dashed=False, width=2, color="#202020"):
    style = f"edgeStyle=none;endArrow={'block' if arrow else 'none'};endFill=1;strokeWidth={width};strokeColor={color};dashed={int(dashed)};"
    cell = ET.SubElement(root, "mxCell", id=identifier, edge="1", parent="1", style=style)
    geometry = ET.SubElement(cell, "mxGeometry", relative="1", attrib={"as": "geometry"})
    for point, name in ((start, "sourcePoint"), (end, "targetPoint")):
        ET.SubElement(geometry, "mxPoint", x=str(point[0]), y=str(point[1]), attrib={"as": name})


def label(identifier, x, y, width, value, *, size=24, bold=False):
    style = f"text;fillColor=none;strokeColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;fontFamily=PingFang SC;fontSize={size};fontStyle={int(bold)};fontColor=#202020;"
    box(identifier, x, y, width, 35, label=value, style=style)


label("title", 22, 12, 550, "普通共面四旋翼推垂直墙的静力关系", size=26, bold=True)
box("wall", 838, 68, 28, 378, style="fillColor=#D9D9D9;strokeColor=#5A5A5A;strokeWidth=1;")
label("wall_label", 795, 453, 120, "垂直墙", size=21)
line("body", (210, 266), (470, 310), width=5)
line("mount_a", (340, 288), (520, 378), width=3, color="#777777")
line("mount_b", (520, 378), (838, 378), width=3, color="#777777")
box("center", 333, 281, 14, 14, style="ellipse;fillColor=#222222;strokeColor=none;")
box("contact", 831, 371, 14, 14, style="ellipse;fillColor=#222222;strokeColor=none;")
line("reference", (340, 288), (340, 67), dashed=True, color="#808080")
line("thrust", (340, 288), (375, 81), arrow=True, width=4)
line("gravity", (340, 288), (340, 455), arrow=True, width=4)
line("reaction", (838, 378), (656, 378), arrow=True, width=4)
line("arm_ref", (350, 288), (592, 288), dashed=True, color="#8A8A8A")
line("arm", (592, 288), (592, 378), width=1, color="#777777")
line("tick_one", (585, 297), (599, 282), width=1, color="#777777")
line("tick_two", (585, 385), (599, 370), width=1, color="#777777")
label("arm_label", 607, 312, 208, "力臂 ℓ", size=21)
label("thrust_label", 388, 80, 230, "旋翼合推力 T")
line("angle_mark", (340, 174), (359, 176), width=1, color="#555555")
label("tilt", 367, 154, 35, "θ")
label("gravity_label", 353, 424, 175, "重力 mg")
label("reaction_label", 647, 387, 177, "墙面反力 N")
label("center_label", 225, 295, 105, "整机质心", size=21)
label("moment", 504, 164, 285, "偏心接触力矩大小 Nℓ", size=22)
label("balance", 504, 104, 320, "T cos θ = mg，T sin θ = N", size=22)

ET.indent(document)
ET.ElementTree(document).write(folder / "贴墙静力示意.drawio", encoding="utf-8", xml_declaration=True)
