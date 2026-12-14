from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "blender_render_v2"
CAD = ROOT / "cad"
OUT = ROOT / "figures_tikz"
OUT.mkdir(parents=True, exist_ok=True)

INK = (22, 31, 39)
GRAY = (91, 102, 113)
LIGHT = (215, 222, 228)
PALE = (245, 248, 250)
BLUE = (28, 105, 150)
ORANGE = (204, 111, 24)
RED = (184, 67, 45)
PURPLE = (104, 66, 125)
GREEN = (38, 128, 92)

TITLE_FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 42)
SUB_FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 25)
PANEL_FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 27)
BODY_FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 21)
SMALL_FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 18)


def load_rgba(path: Path) -> Image.Image:
    image = Image.open(path).convert("RGBA")
    background = Image.new("RGBA", image.size, (255, 255, 255, 255))
    return Image.alpha_composite(background, image).convert("RGB")


def trim(image: Image.Image, pad: int = 18) -> Image.Image:
    gray = image.convert("L")
    mask = gray.point(lambda value: 255 if value < 247 else 0)
    box = mask.getbbox()
    if box is None:
        return image
    left, top, right, bottom = box
    return image.crop(
        (
            max(0, left - pad),
            max(0, top - pad),
            min(image.width, right + pad),
            min(image.height, bottom + pad),
        )
    )


def fit(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    image = trim(image)
    scale = min(size[0] / image.width, size[1] / image.height)
    return image.resize(
        (max(1, round(image.width * scale)), max(1, round(image.height * scale))),
        Image.Resampling.LANCZOS,
    )


def draw_panel_label(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, color=INK) -> None:
    draw.rounded_rectangle(
        (xy[0], xy[1], xy[0] + draw.textlength(text, font=PANEL_FONT) + 28, xy[1] + 44),
        radius=5,
        fill=(255, 255, 255),
        outline=LIGHT,
        width=2,
    )
    draw.text((xy[0] + 14, xy[1] + 7), text, font=PANEL_FONT, fill=color)


def make_cover() -> None:
    canvas = Image.new("RGB", (2400, 1450), "white")
    draw = ImageDraw.Draw(canvas)
    image = fit(load_rgba(SOURCE / "mission_scene.png"), (1940, 1180))
    canvas.paste(image, ((canvas.width - image.width) // 2, 120 + (1180 - image.height) // 2))

    labels = [
        (85, 115, "桥梁梁侧检测面", "局部缺陷仅作接触工况示意"),
        (1700, 115, "四旋翼承载平台", "姿态保持与接近速度作为外部输入"),
        (90, 1320, "被动柔顺末端", "弹簧 / 阻尼 / 柔性叶片 / 限位"),
        (900, 1320, "力—位移—姿态测量", "统一时间戳与台架标定"),
        (1715, 1320, "可更换检测头", "面向后续检测传感器接口"),
    ]
    for x, y, title, subtitle in labels:
        width = 630 if y < 200 else 620
        draw.rounded_rectangle((x, y, x + width, y + 86), radius=6, fill="white", outline=LIGHT, width=2)
        draw.text((x + 18, y + 12), title, font=PANEL_FONT, fill=INK)
        draw.text((x + 18, y + 51), subtitle, font=SMALL_FONT, fill=GRAY)
    canvas.save(OUT / "fig00_cover.png", dpi=(300, 300))


def make_system_figure() -> None:
    canvas = Image.new("RGB", (2300, 1420), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((70, 42), "无人机—桥梁壁面接触检测系统与机械接口", font=TITLE_FONT, fill=INK)
    draw.text(
        (72, 101),
        "任务对象、载荷接口、被动柔顺末端和检测头处于同一条真实接触链中",
        font=SUB_FONT,
        fill=GRAY,
    )
    image = fit(load_rgba(SOURCE / "mission_scene.png"), (1640, 1100))
    canvas.paste(image, (55, 185 + (1100 - image.height) // 2))

    side_x = 1740
    draw.line((1700, 190, 1700, 1290), fill=LIGHT, width=3)
    blocks = [
        ("飞行平台", "四旋翼提供接近、悬停与退让；\n本课题不重做飞控和检测算法。", BLUE),
        ("被动柔顺末端", "法向弹簧缓冲；阻尼抑制振荡；\n柔性叶片约束横向漂移。", PURPLE),
        ("自对准链", "中心球铰允许有限倾转；\n机械限位承担超行程保护。", ORANGE),
        ("接触测量", "力传感器、位移与姿态共用\n触发信号，形成可复核数据链。", GREEN),
    ]
    y = 235
    for title, body, color in blocks:
        draw.rounded_rectangle((1750, y, 2245, y + 205), radius=8, fill=PALE, outline=LIGHT, width=2)
        draw.rectangle((1750, y, 1764, y + 205), fill=color)
        draw.text((1784, y + 20), title, font=PANEL_FONT, fill=INK)
        draw.multiline_text((1784, y + 74), body, font=BODY_FONT, fill=GRAY, spacing=9)
        y += 238

    draw.text(
        (70, 1340),
        "系统边界：末端机构改变接触动力学，不替代无人机悬停控制、导航、空域审批及检测传感器算法。",
        font=SMALL_FONT,
        fill=GRAY,
    )
    canvas.save(OUT / "fig05_system_composition.png", dpi=(300, 300))


def make_mechanism_sheet() -> None:
    canvas = Image.new("RGB", (2300, 1560), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((70, 40), "被动柔顺末端机构的装配、分解与内部载荷路径", font=TITLE_FONT, fill=INK)
    draw.text(
        (72, 99),
        "同一套参数化 B-rep 模型生成四个视图，避免示意图与 CAD 结构不一致",
        font=SUB_FONT,
        fill=GRAY,
    )
    cells = [
        (SOURCE / "mechanism_iso.png", "(a) 完整装配轴测图"),
        (SOURCE / "mechanism_exploded.png", "(b) 零件装配关系爆炸图"),
        (SOURCE / "mechanism_cutaway.png", "(c) 半透明剖视与内部载荷路径"),
        (CAD / "engineering_front.png", "(d) 隐藏线正交投影"),
    ]
    margin_x, margin_y, gap = 50, 165, 22
    cell_w = (2300 - 2 * margin_x - gap) // 2
    cell_h = (1560 - margin_y - 40 - gap) // 2
    for idx, (path, label) in enumerate(cells):
        row, col = divmod(idx, 2)
        x = margin_x + col * (cell_w + gap)
        y = margin_y + row * (cell_h + gap)
        draw.rectangle((x, y, x + cell_w, y + cell_h), outline=LIGHT, width=2)
        panel = fit(load_rgba(path), (cell_w - 30, cell_h - 80))
        canvas.paste(panel, (x + (cell_w - panel.width) // 2, y + 15 + (cell_h - 70 - panel.height) // 2))
        draw.text((x + 18, y + cell_h - 48), label, font=PANEL_FONT, fill=INK)
    canvas.save(OUT / "fig07_3d_concept.png", dpi=(300, 300))


def make_candidates() -> None:
    canvas = Image.new("RGB", (2300, 1260), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((70, 40), "候选柔顺构型的三维对照", font=TITLE_FONT, fill=INK)
    draw.text(
        (72, 100),
        "不是概念图标：三种模型均由独立 B-rep 结构生成，用于比较误差适应、横向约束与限位空间",
        font=SUB_FONT,
        fill=GRAY,
    )
    items = [
        ("single_axis", "A  单轴弹簧导向", "法向缓冲明确\n横向自适应有限", BLUE),
        ("three_leg", "B  三斜撑 RCC", "多向误差适应较强\n弹簧耦合明显", ORANGE),
        ("proposed", "C  并联弹簧 + 柔性叶片", "法向柔顺与横向约束解耦\n具备限位与自对准链", GREEN),
    ]
    margin, gap = 55, 28
    cell_w = (2300 - 2 * margin - 2 * gap) // 3
    cell_h = 950
    for idx, (stem, title, note, color) in enumerate(items):
        x = margin + idx * (cell_w + gap)
        y = 190
        draw.rounded_rectangle((x, y, x + cell_w, y + cell_h), radius=8, fill="white", outline=LIGHT, width=2)
        draw.rectangle((x, y, x + cell_w, y + 8), fill=color)
        draw.text((x + 20, y + 24), title, font=PANEL_FONT, fill=INK)
        image = fit(load_rgba(SOURCE / f"candidate_{stem}.png"), (cell_w - 36, 610))
        canvas.paste(image, (x + (cell_w - image.width) // 2, y + 100 + (610 - image.height) // 2))
        draw.multiline_text((x + 24, y + 760), note, font=BODY_FONT, fill=GRAY, spacing=12)
        draw.text(
            (x + 24, y + 878),
            "通过几何与参数验证，而非以结构名称下结论",
            font=SMALL_FONT,
            fill=color,
        )
    canvas.save(OUT / "fig19_candidate_models.png", dpi=(300, 300))


def make_contact_sequence() -> None:
    canvas = Image.new("RGB", (2300, 1430), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((70, 38), "壁面接触过程的四阶段三维演示", font=TITLE_FONT, fill=INK)
    draw.text(
        (72, 98),
        "接近、首次冲击、姿态自适应和稳定检测分别对应不同的结构状态与评价指标",
        font=SUB_FONT,
        fill=GRAY,
    )
    stages = [
        ("approach", "① 预接触", "保持受控接近速度\n检测头尚未接触壁面", BLUE),
        ("impact", "② 首次接触", "弹簧与阻尼吸收冲击\n关注峰值力与限位余量", ORANGE),
        ("align", "③ 自对准贴合", "球铰吸收有限倾转\n柔性叶片抑制横向漂移", PURPLE),
        ("stable", "④ 稳定检测", "接触力保持在窗口内\n记录波动、滑移与稳定时间", GREEN),
    ]
    margin, gap = 52, 24
    cell_w = (2300 - 2 * margin - gap) // 2
    cell_h = 560
    for idx, (stem, title, note, color) in enumerate(stages):
        row, col = divmod(idx, 2)
        x = margin + col * (cell_w + gap)
        y = 160 + row * (cell_h + gap)
        draw.rounded_rectangle((x, y, x + cell_w, y + cell_h), radius=8, fill="white", outline=LIGHT, width=2)
        draw.rectangle((x, y, x + 9, y + cell_h), fill=color)
        image = fit(load_rgba(SOURCE / f"contact_{stem}.png"), (cell_w - 360, cell_h - 36))
        canvas.paste(image, (x + 22, y + (cell_h - image.height) // 2))
        draw.text((x + cell_w - 310, y + 54), title, font=PANEL_FONT, fill=INK)
        draw.multiline_text((x + cell_w - 310, y + 120), note, font=BODY_FONT, fill=GRAY, spacing=12)
        if idx < 3:
            draw.text((x + cell_w - 56, y + cell_h - 64), "→", font=TITLE_FONT, fill=color)
    draw.text(
        (70, 1375),
        "三维状态来自 CAD 几何变换；力值评价仍以正文降阶仿真与后续台架实验为准。",
        font=SMALL_FONT,
        fill=GRAY,
    )
    canvas.save(OUT / "fig08_contact_process.png", dpi=(300, 300))


def make_test_rig() -> None:
    canvas = Image.new("RGB", (2300, 1420), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((70, 40), "桥梁壁面接触稳定性台架与三组样机对照", font=TITLE_FONT, fill=INK)
    draw.text(
        (72, 100),
        "台架保持机构、感知与壁面模块同轴布置，逐级加入速度、倾角、偏差和表面扰动",
        font=SUB_FONT,
        fill=GRAY,
    )
    image = fit(load_rgba(SOURCE / "test_rig.png"), (1660, 1130))
    canvas.paste(image, (55, 190 + (1130 - image.height) // 2))
    draw.line((1705, 190, 1705, 1300), fill=LIGHT, width=3)

    draw.text((1740, 205), "实验对象", font=PANEL_FONT, fill=INK)
    groups = [
        ("A", "刚性末端", "冲击与振荡基线", BLUE),
        ("B", "单轴弹性", "仅法向柔顺对照", ORANGE),
        ("C", "多向被动柔顺", "拟设计复合机构", GREEN),
    ]
    y = 270
    for code, title, note, color in groups:
        draw.ellipse((1742, y, 1802, y + 60), fill=color)
        draw.text((1764, y + 12), code, font=PANEL_FONT, fill="white")
        draw.text((1824, y + 4), title, font=PANEL_FONT, fill=INK)
        draw.text((1824, y + 44), note, font=SMALL_FONT, fill=GRAY)
        y += 100

    draw.text((1740, 620), "测量与工况", font=PANEL_FONT, fill=INK)
    metrics = [
        "六维力/力矩：冲击峰值、稳态力、波动",
        "位移与视觉：切向漂移、接触姿态",
        "IMU：检测头/平台姿态与振动",
        "可换壁面：平面、粗糙、倾斜、局部曲率",
        "变量：速度、角度、横向偏差、预紧与阻尼",
    ]
    y = 685
    for metric in metrics:
        draw.ellipse((1743, y + 8, 1756, y + 21), fill=GREEN)
        draw.multiline_text((1770, y), metric, font=SMALL_FONT, fill=GRAY, spacing=7)
        y += 92

    draw.rounded_rectangle(
        (1740, 1210, 2245, 1320),
        radius=7,
        fill=PALE,
        outline=LIGHT,
        width=2,
    )
    draw.text((1762, 1228), "阶段门", font=PANEL_FONT, fill=INK)
    draw.text(
        (1762, 1276),
        "单元标定 → 台架对照 → 仿真一致性 → 无人机集成",
        font=SMALL_FONT,
        fill=GRAY,
    )
    canvas.save(OUT / "fig12_experiment_platform.png", dpi=(300, 300))


def make_global_principle() -> None:
    canvas = Image.new("RGB", (2300, 1370), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((70, 40), "桥梁壁面接触检测的物理链与信息链", font=TITLE_FONT, fill=INK)
    draw.text(
        (72, 100),
        "机械结构改变接触状态，测量系统把接触状态转化为可复核指标",
        font=SUB_FONT,
        fill=GRAY,
    )
    image = fit(load_rgba(SOURCE / "mission_scene.png"), (1240, 1030))
    canvas.paste(image, (55, 180 + (1030 - image.height) // 2))
    draw.rounded_rectangle((52, 170, 1325, 1240), radius=8, outline=LIGHT, width=2)
    draw.text((80, 1205), "真实任务几何：桥梁梁侧、四旋翼平台、柔顺末端与检测头", font=SMALL_FONT, fill=GRAY)

    draw.line((1370, 190, 1370, 1260), fill=LIGHT, width=3)
    stages = [
        (
            "01  物理接触链",
            "桥梁壁面 → 可更换检测头 → 力传感器 →\n球铰/浮台 → 弹簧·阻尼·柔性叶片 → UAV接口",
            BLUE,
            205,
        ),
        (
            "02  可测状态",
            "Fₙ、Fₜ、xₚ、sₜ、θₚ、ẋₚ 共用触发信号；\n台架层与飞行层分开记录，不混用证据。",
            PURPLE,
            505,
        ),
        (
            "03  设计参数",
            "kₛ、cₛ、k_g、x₀、δₘ、θₘ；\n通过单簧 → 单支撑 → 整机三级标定锁定。",
            ORANGE,
            805,
        ),
        (
            "04  验收指标",
            "Fₙ,max、F̄ₙ、σ_F/F̄ₙ、tₛ；\n同时检查倾转、切向滑移、复位和接触成功率。",
            GREEN,
            1105,
        ),
    ]
    for title, note, color, y in stages:
        draw.rounded_rectangle((1410, y, 2240, y + 225), radius=8, fill=PALE, outline=LIGHT, width=2)
        draw.rectangle((1410, y, 1425, y + 225), fill=color)
        draw.text((1450, y + 20), title, font=PANEL_FONT, fill=INK)
        draw.multiline_text((1450, y + 82), note, font=BODY_FONT, fill=GRAY, spacing=13)
        if y < 1100:
            draw.line((1825, y + 225, 1825, y + 268), fill=color, width=3)
            draw.polygon(
                [(1812, y + 254), (1838, y + 254), (1825, y + 276)],
                fill=color,
            )

    canvas.save(OUT / "fig17_global_principle.png", dpi=(300, 300))


def make_all() -> None:
    make_cover()
    make_global_principle()
    make_system_figure()
    make_mechanism_sheet()
    make_candidates()
    make_contact_sequence()
    make_test_rig()
    print(OUT)


if __name__ == "__main__":
    make_all()
