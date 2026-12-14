from __future__ import annotations

from pathlib import Path

import cadquery as cq
from PIL import Image, ImageDraw, ImageFont

import build_cad_model as m


ROOT = Path(__file__).resolve().parent
CAD = ROOT / "cad"


def support_unit_parts() -> dict[str, cq.Shape]:
    guide = cq.Workplane("XY").circle(1.6).extrude(74)
    lower_base = cq.Workplane("XY").circle(10).extrude(6)
    lower_cup = cq.Workplane("XY").workplane(offset=6).circle(5.7).extrude(2.5)
    coil = m.make_coil((0, 0), 8.5, 55)
    upper_cup = (
        cq.Workplane("XY")
        .workplane(offset=63.5)
        .circle(5.7)
        .extrude(5)
    )
    upper_base = (
        cq.Workplane("XY")
        .workplane(offset=68.5)
        .circle(8.2)
        .extrude(5.5)
    )
    return {
        "guide_rod": guide.val(),
        "lower_base": lower_base.val(),
        "lower_cup": lower_cup.val(),
        "spring_coil": coil,
        "upper_cup": upper_cup.val(),
        "upper_base": upper_base.val(),
    }


def export_support_unit() -> Path:
    parts = support_unit_parts()
    assembly = cq.Assembly(name="single_compliant_support_unit")
    colors = {
        "guide_rod": cq.Color(0.30, 0.34, 0.38, 1),
        "lower_base": cq.Color(0.62, 0.66, 0.69, 1),
        "lower_cup": cq.Color(0.72, 0.75, 0.78, 1),
        "spring_coil": cq.Color(0.17, 0.32, 0.42, 1),
        "upper_cup": cq.Color(0.72, 0.75, 0.78, 1),
        "upper_base": cq.Color(0.58, 0.62, 0.66, 1),
    }
    for name, shape in parts.items():
        assembly.add(shape, name=name, color=colors[name])
    step_path = CAD / "single_compliant_support_unit.step"
    assembly.save(str(step_path))
    cq.exporters.export(
        cq.Compound.makeCompound(list(parts.values())),
        str(CAD / "single_compliant_support_unit.stl"),
    )
    return step_path


def render_support_unit() -> Path:
    parts = support_unit_parts()
    plotter = m.make_plotter(parts)
    plotter.camera_position = [(120, -130, 95), (0, 0, 38), (0, 0, 1)]
    plotter.reset_camera(bounds=plotter.bounds, render=False)
    plotter.camera.parallel_scale = 60
    out = CAD / "single_support_unit.png"
    plotter.screenshot(str(out), return_img=False)
    plotter.close()
    return out


def make_engineering_sheet() -> tuple[Path, Path]:
    front = Image.open(CAD / "engineering_front.png").convert("RGB")
    top = Image.open(CAD / "engineering_top.png").convert("RGB")
    support = Image.open(CAD / "single_support_unit.png").convert("RGB")

    canvas_w, canvas_h = 3000, 2000
    canvas = Image.new("RGB", (canvas_w, canvas_h), "white")
    draw = ImageDraw.Draw(canvas)
    font_title = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 38)
    font_head = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 24)
    font_body = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 20)

    draw.text((70, 36), "被动柔顺末端机构概念工程图", font=font_title, fill="#111111")
    draw.text(
        (72, 88),
        "CAD-BRE-UAV-002 | 单位 mm | 方案级尺寸，不作加工放行",
        font=font_body,
        fill="#555555",
    )
    draw.line((70, 132, 2930, 132), fill="#222222", width=3)

    panels = [
        (front, (70, 170, 1450, 1050), "正投影 / 含隐藏线"),
        (top, (1530, 170, 2330, 970), "俯视投影 / 安装孔与支撑布置"),
        (support, (2380, 170, 2930, 970), "单组柔顺支撑单元"),
    ]
    for image, box, label in panels:
        box_w = box[2] - box[0]
        box_h = box[3] - box[1]
        panel = m.crop_white(image, padding=30)
        panel.thumbnail((box_w - 16, box_h - 50), Image.Resampling.LANCZOS)
        x = box[0] + (box_w - panel.width) // 2
        y = box[1] + 35 + (box_h - 50 - panel.height) // 2
        canvas.paste(panel, (x, y))
        draw.rectangle(box, outline="#B9C0C6", width=2)
        draw.text((box[0] + 14, box[1] + 10), label, font=font_head, fill="#111111")

    table_top = 1120
    draw.rectangle((70, table_top, 2930, 1900), outline="#222222", width=2)
    draw.line((70, table_top + 62, 2930, table_top + 62), fill="#222222", width=2)
    draw.text((95, table_top + 15), "关键尺寸与设计假设", font=font_head, fill="#111111")
    col1, col2 = 95, 760
    rows = [
        ("上部承载板外径", "Ø120 mm"),
        ("下部浮动平台外径", "Ø88 mm"),
        ("弹簧布置节圆直径", "Ø68 mm"),
        ("整机名义高度", "156 mm"),
        ("设计工作行程", "12 mm"),
        ("可更换检测头直径", "Ø28 mm"),
        ("横向柔性叶片", "4 片 / 厚 2.2 mm"),
        ("阻尼筒", "3 组 / 外径 Ø9 mm"),
        ("接触界面", "传感器卡环 + 可更换耐磨面"),
        ("弹簧名义自由长度", "58 mm"),
        ("概念材料", "AL6061-T6 / 弹簧钢 / PLA 试制件"),
        ("概念公差", "关键配合待设计冻结；本图不标加工公差"),
        ("用途", "方案论证、接口协调、后续详细设计输入"),
    ]
    for idx, (name, value) in enumerate(rows):
        y = table_top + 80 + idx * 45
        draw.text((col1, y), name, font=font_body, fill="#111111")
        draw.text((col2, y), value, font=font_body, fill="#333333")
        draw.line((90, y + 36, 2910, y + 36), fill="#D6DBDF", width=1)

    draw.rectangle((2100, 1730, 2910, 1880), outline="#222222", width=2)
    draw.text((2124, 1750), "STATUS: CONCEPT / NOT FOR MANUFACTURING", font=font_head, fill="#8A2D1F")
    draw.text((2124, 1792), "需完成强度、公差、疲劳和装配干涉复核", font=font_body, fill="#333333")
    draw.text((2124, 1830), "2026-12-02 | Sheet 1/1", font=font_body, fill="#555555")

    png_path = CAD / "engineering_drawing.png"
    pdf_path = CAD / "engineering_drawing.pdf"
    canvas.save(png_path, dpi=(300, 300))
    canvas.save(pdf_path, "PDF", resolution=300.0)
    return png_path, pdf_path


def main() -> None:
    export_support_unit()
    render_support_unit()
    png_path, pdf_path = make_engineering_sheet()
    print(png_path)
    print(pdf_path)


if __name__ == "__main__":
    main()
