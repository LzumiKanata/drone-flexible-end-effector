from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
from pathlib import Path

import cadquery as cq
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
CAD_DIR = ROOT / "cad"
CAD_DIR.mkdir(parents=True, exist_ok=True)

# Dimensions in millimetres. These are concept-level dimensions and must be
# verified against the final UAV payload, sensor head and spring selection.
DIMS = {
    "top_plate_d": 120.0,
    "top_plate_t": 8.0,
    "lower_plate_d": 88.0,
    "lower_plate_t": 7.0,
    "spring_pcd": 68.0,
    "spring_free_length": 58.0,
    "spring_coil_d": 11.0,
    "guide_d": 3.2,
    "probe_d": 26.0,
    "overall_height": 156.0,
    "lateral_leaf_t": 2.2,
    "lateral_leaf_w": 22.0,
    "lateral_leaf_h": 72.0,
    "damper_d": 9.0,
}


def cut_through_cylinders(
    base: cq.Workplane,
    positions: list[tuple[float, float]],
    radius: float,
    z0: float,
    z1: float,
) -> cq.Workplane:
    if not positions:
        return base
    cutter = (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .pushPoints(positions)
        .circle(radius)
        .extrude(z1 - z0)
    )
    return base.cut(cutter)


def make_coil(center_xy: tuple[float, float], z0: float, length: float) -> cq.Shape:
    radius = DIMS["spring_coil_d"] / 2
    wire_radius = 0.75
    turns = 13
    pitch = length / turns
    helix_wire = cq.Wire.makeHelix(pitch=pitch, height=length, radius=radius)
    coil = (
        cq.Workplane("XZ")
        .center(radius, 0)
        .circle(wire_radius)
        .sweep(cq.Workplane().add(helix_wire), isFrenet=True)
    )
    return coil.val().translate((center_xy[0], center_xy[1], z0))


def build_parts() -> dict[str, cq.Shape]:
    parts: dict[str, cq.Shape] = {}

    # Upper mounting plate with six M4 clearance holes.
    z_top = 136
    plate = (
        cq.Workplane("XY")
        .workplane(offset=z_top)
        .circle(DIMS["top_plate_d"] / 2)
        .extrude(DIMS["top_plate_t"])
    )
    bolt_positions = [
        (42 * math.cos(math.radians(angle)), 42 * math.sin(math.radians(angle)))
        for angle in range(30, 390, 60)
    ]
    plate = cut_through_cylinders(plate, bolt_positions, 2.2, z_top - 1, z_top + 9)
    plate = cut_through_cylinders(plate, [(0, 0)], 11, z_top - 1, z_top + 9)
    parts["upper_plate"] = plate.val()

    # UAV payload adapter.
    adapter = (
        cq.Workplane("XY")
        .workplane(offset=z_top + 7)
        .circle(24)
        .extrude(11)
        .cut(
            cq.Workplane("XY")
            .workplane(offset=z_top + 6)
            .circle(8)
            .extrude(13)
        )
    )
    parts["uav_adapter"] = adapter.val()

    # Central sleeve and sliding guide.
    sleeve = (
        cq.Workplane("XY")
        .workplane(offset=78)
        .circle(10.5)
        .extrude(58)
        .cut(
            cq.Workplane("XY")
            .workplane(offset=77)
            .circle(6.2)
            .extrude(60)
        )
    )
    parts["guide_sleeve"] = sleeve.val()
    guide_rod = cq.Workplane("XY").workplane(offset=60).circle(2.8).extrude(58)
    parts["guide_rod"] = guide_rod.val()

    # Four vertical flexure leaves provide passive lateral constraint while
    # remaining mechanically independent of the normal compression springs.
    lateral_leaves = []
    for angle in (0, 90, 180, 270):
        leaf = (
            cq.Workplane("XY")
            .box(
                DIMS["lateral_leaf_t"],
                DIMS["lateral_leaf_w"],
                DIMS["lateral_leaf_h"],
            )
            .rotate((0, 0, 0), (0, 0, 1), angle)
            .translate((24 * math.cos(math.radians(angle)), 24 * math.sin(math.radians(angle)), 88))
            .edges("|X")
            .fillet(0.55)
        )
        lateral_leaves.append(leaf.val())
    parts["lateral_flexures"] = cq.Compound.makeCompound(lateral_leaves)

    # Lower floating platform.
    z_lower = 54
    lower = (
        cq.Workplane("XY")
        .workplane(offset=z_lower)
        .circle(DIMS["lower_plate_d"] / 2)
        .extrude(DIMS["lower_plate_t"])
    )
    lower = cut_through_cylinders(lower, [(0, 0)], 8.0, z_lower - 1, z_lower + 8)
    parts["lower_platform"] = lower.val()

    # Three spring cartridges.
    spring_parts: list[cq.Shape] = []
    lower_seats: list[cq.Shape] = []
    upper_seats: list[cq.Shape] = []
    guide_rods: list[cq.Shape] = []
    coils: list[cq.Shape] = []
    for angle in (90, 210, 330):
        x = (DIMS["spring_pcd"] / 2) * math.cos(math.radians(angle))
        y = (DIMS["spring_pcd"] / 2) * math.sin(math.radians(angle))
        spring_parts.append(
            cq.Workplane("XY")
            .workplane(offset=59)
            .center(x, y)
            .circle(8.5)
            .extrude(6)
            .val()
        )
        lower_seats.append(
            cq.Workplane("XY")
            .workplane(offset=65)
            .center(x, y)
            .circle(5.7)
            .extrude(2.5)
            .val()
        )
        guide = (
            cq.Workplane("XY")
            .workplane(offset=62)
            .center(x, y)
            .circle(DIMS["guide_d"] / 2)
            .extrude(70)
            .val()
        )
        guide_rods.append(guide)
        coils.append(make_coil((x, y), 67, 55))
        upper_seats.append(
            cq.Workplane("XY")
            .workplane(offset=122)
            .center(x, y)
            .circle(8.2)
            .extrude(5)
            .val()
        )
        spring_parts.append(
            cq.Workplane("XY")
            .workplane(offset=127)
            .center(x, y)
            .circle(5.6)
            .extrude(8)
            .val()
        )
    parts["spring_bases"] = cq.Compound.makeCompound(spring_parts)
    parts["spring_lower_seats"] = cq.Compound.makeCompound(lower_seats)
    parts["spring_upper_seats"] = cq.Compound.makeCompound(upper_seats)
    parts["spring_guides"] = cq.Compound.makeCompound(guide_rods)
    parts["spring_coils"] = cq.Compound.makeCompound(coils)

    # Three compact viscous/elastomer damper cartridges sit on a separate
    # pitch circle so that they do not share the load path with the springs.
    damper_bodies = []
    damper_collars = []
    for angle in (0, 120, 240):
        x = 44 * math.cos(math.radians(angle))
        y = 44 * math.sin(math.radians(angle))
        damper_bodies.append(
            cq.Workplane("XY")
            .workplane(offset=67)
            .center(x, y)
            .circle(DIMS["damper_d"] / 2)
            .extrude(48)
            .val()
        )
        damper_collars.append(
            cq.Workplane("XY")
            .workplane(offset=112)
            .center(x, y)
            .circle(6.2)
            .extrude(3.5)
            .val()
        )
    parts["damper_cartridges"] = cq.Compound.makeCompound(damper_bodies)
    parts["damper_collars"] = cq.Compound.makeCompound(damper_collars)

    # Mechanical over-travel stops, angularly offset from the springs.
    stop_posts = []
    stop_caps = []
    for angle in (30, 150, 270):
        x = 48 * math.cos(math.radians(angle))
        y = 48 * math.sin(math.radians(angle))
        stop_posts.append(
            cq.Workplane("XY")
            .workplane(offset=61)
            .center(x, y)
            .circle(2.6)
            .extrude(75)
            .val()
        )
        stop_caps.append(
            cq.Workplane("XY")
            .workplane(offset=57)
            .center(x, y)
            .circle(5.4)
            .extrude(4)
            .val()
        )
    parts["stop_posts"] = cq.Compound.makeCompound(stop_posts)
    parts["stop_caps"] = cq.Compound.makeCompound(stop_caps)

    # Spherical self-alignment joint.
    ball = cq.Workplane("XY").workplane(offset=44).sphere(8.0)
    parts["ball_joint"] = ball.val()
    socket = (
        cq.Workplane("XY")
        .workplane(offset=50)
        .circle(10.5)
        .extrude(6)
        .cut(cq.Workplane("XY").workplane(offset=45).sphere(8.2))
    )
    parts["socket"] = socket.val()

    # Inline force sensor, probe shaft and replaceable contact tip.
    sensor = cq.Workplane("XY").workplane(offset=28).circle(12).extrude(14)
    parts["force_sensor"] = sensor.val()
    collar = (
        cq.Workplane("XY")
        .workplane(offset=12)
        .circle(14.0)
        .circle(11.5)
        .extrude(3.0)
    )
    parts["sensor_collar"] = collar.val()
    probe_shaft = cq.Workplane("XY").workplane(offset=12).circle(5.0).extrude(18)
    parts["probe_shaft"] = probe_shaft.val()
    tip = (
        cq.Workplane("XY")
        .workplane(offset=1)
        .circle(14)
        .extrude(11)
        .edges(">Z")
        .fillet(1.0)
    )
    parts["contact_tip"] = tip.val()
    wear_face = (
        cq.Workplane("XY")
        .workplane(offset=0.6)
        .circle(10.5)
        .extrude(1.8)
        .edges(">Z")
        .fillet(0.35)
    )
    parts["wear_face"] = wear_face.val()

    # Cable gland and strain-relief boss on the payload side.
    gland = (
        cq.Workplane("XY")
        .workplane(offset=141)
        .center(52, 0)
        .circle(4.8)
        .extrude(12)
    )
    parts["cable_gland"] = gland.val()
    return parts


def export_cad(parts: dict[str, cq.Shape]) -> None:
    for name, shape in parts.items():
        cq.exporters.export(shape, str(CAD_DIR / f"{name}.step"))
        cq.exporters.export(shape, str(CAD_DIR / f"{name}.stl"))

    assembly = cq.Assembly(name="bridge_contact_end_effector")
    colors = {
        "upper_plate": cq.Color(0.72, 0.75, 0.78, 1),
        "uav_adapter": cq.Color(0.55, 0.60, 0.65, 1),
        "guide_sleeve": cq.Color(0.65, 0.68, 0.72, 1),
        "guide_rod": cq.Color(0.35, 0.38, 0.42, 1),
        "lower_platform": cq.Color(0.75, 0.78, 0.80, 1),
        "spring_bases": cq.Color(0.50, 0.55, 0.60, 1),
        "spring_lower_seats": cq.Color(0.64, 0.67, 0.70, 1),
        "spring_upper_seats": cq.Color(0.64, 0.67, 0.70, 1),
        "spring_guides": cq.Color(0.38, 0.41, 0.44, 1),
        "spring_coils": cq.Color(0.16, 0.34, 0.46, 1),
        "lateral_flexures": cq.Color(0.43, 0.25, 0.48, 1),
        "damper_cartridges": cq.Color(0.84, 0.54, 0.18, 1),
        "damper_collars": cq.Color(0.55, 0.56, 0.58, 1),
        "stop_posts": cq.Color(0.30, 0.32, 0.34, 1),
        "stop_caps": cq.Color(0.45, 0.22, 0.18, 1),
        "ball_joint": cq.Color(0.18, 0.18, 0.18, 1),
        "socket": cq.Color(0.52, 0.55, 0.58, 1),
        "force_sensor": cq.Color(0.78, 0.62, 0.20, 1),
        "sensor_collar": cq.Color(0.60, 0.63, 0.66, 1),
        "probe_shaft": cq.Color(0.44, 0.47, 0.50, 1),
        "contact_tip": cq.Color(0.72, 0.36, 0.28, 1),
        "wear_face": cq.Color(0.30, 0.31, 0.32, 1),
        "cable_gland": cq.Color(0.18, 0.20, 0.22, 1),
    }
    for name, shape in parts.items():
        assembly.add(shape, name=name, color=colors[name])
    assembly.save(str(CAD_DIR / "compliant_end_effector_assembly.step"))

    compound = cq.Compound.makeCompound(list(parts.values()))
    cq.exporters.export(compound, str(CAD_DIR / "compliant_end_effector_assembly.stl"))
    for name, direction, width, height in (
        ("engineering_front", (0, -1, 0), 1600, 1200),
        ("engineering_top", (0, 0, 1), 1400, 1400),
        ("engineering_iso", (1, -1, 1), 1600, 1400),
    ):
        cq.exporters.export(
            compound,
            str(CAD_DIR / f"{name}.svg"),
            exportType="SVG",
            opt={
                "width": width,
                "height": height,
                "marginLeft": 80,
                "marginTop": 80,
                "projectionDir": direction,
                "showAxes": False,
                "showHidden": True,
                "strokeWidth": 0.5,
                "strokeColor": (17, 17, 17),
                "hiddenColor": (160, 160, 160),
            },
        )
    (CAD_DIR / "dimensions.json").write_text(
        json.dumps(DIMS, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def cq_to_polydata(shape: cq.Shape) -> pv.PolyData:
    vertices, faces = shape.tessellate(0.22, 0.22)
    points = np.asarray([[v.x, v.y, v.z] for v in vertices], dtype=float)
    faces_array = np.empty((len(faces), 4), dtype=np.int64)
    faces_array[:, 0] = 3
    faces_array[:, 1:] = np.asarray(faces, dtype=np.int64)
    return pv.PolyData(points, faces_array.ravel())


def render_engineering_views() -> dict[str, Path]:
    node = shutil.which("node") or os.environ.get("CODEX_NODE_EXE")
    if not node:
        raise RuntimeError("Node.js is required to rasterize the CAD SVG drawings")
    outputs: dict[str, Path] = {}
    svg_paths = [CAD_DIR / f"{name}.svg" for name in ("engineering_front", "engineering_top", "engineering_iso")]
    subprocess.run(
        [
            node,
            str(ROOT / "render_cad_svg.cjs"),
            *map(str, svg_paths),
        ],
        cwd=str(ROOT),
        env=os.environ.copy(),
        check=True,
    )
    for svg_path in svg_paths:
        outputs[svg_path.stem] = svg_path.with_suffix(".png")
    return outputs


COLORS = {
    "upper_plate": "#b7bdc3",
    "uav_adapter": "#8d979f",
    "guide_sleeve": "#a3abb2",
    "guide_rod": "#59626b",
    "lower_platform": "#c4c9ce",
    "spring_bases": "#8c969e",
    "spring_lower_seats": "#a4abb1",
    "spring_upper_seats": "#a4abb1",
    "spring_guides": "#616b73",
    "spring_coils": "#31596f",
    "lateral_flexures": "#6f4878",
    "damper_cartridges": "#d68a2e",
    "damper_collars": "#8d969d",
    "stop_posts": "#41474c",
    "stop_caps": "#8a4b42",
    "ball_joint": "#2d3135",
    "socket": "#858e95",
    "force_sensor": "#c5a044",
    "sensor_collar": "#9aa3aa",
    "probe_shaft": "#707b83",
    "contact_tip": "#a65f4e",
    "wear_face": "#4c4f52",
    "cable_gland": "#303438",
    "lower_base": "#9aa3aa",
    "lower_cup": "#b7bdc3",
    "spring_coil": "#31596f",
    "upper_cup": "#b7bdc3",
    "upper_base": "#a4abb1",
}

TRANSLATE_EXPLODED = {
    "uav_adapter": 30,
    "upper_plate": 26,
    "guide_sleeve": 15,
    "guide_rod": 8,
    "spring_upper_seats": 15,
    "spring_bases": 8,
    "spring_lower_seats": 5,
    "spring_guides": 7,
    "spring_coils": 7,
    "lateral_flexures": 12,
    "damper_cartridges": 9,
    "damper_collars": 9,
    "stop_posts": 16,
    "stop_caps": 16,
    "socket": -3,
    "ball_joint": -8,
    "force_sensor": -14,
    "sensor_collar": -16,
    "probe_shaft": -18,
    "contact_tip": -22,
    "wear_face": -25,
    "cable_gland": 30,
}


def make_plotter(parts: dict[str, cq.Shape], *, exploded: bool = False, ghost: bool = False) -> pv.Plotter:
    plotter = pv.Plotter(off_screen=True, window_size=(2200, 1520), border=False)
    plotter.set_background("white")
    plotter.enable_parallel_projection()
    plotter.enable_depth_peeling(10)
    for name, shape in parts.items():
        mesh = cq_to_polydata(shape)
        if exploded and name in TRANSLATE_EXPLODED:
            mesh.translate((0, 0, TRANSLATE_EXPLODED[name]), inplace=True)
        opacity = 1.0
        if ghost and name in {
            "upper_plate",
            "uav_adapter",
            "guide_sleeve",
            "lower_platform",
            "spring_bases",
            "spring_lower_seats",
            "spring_upper_seats",
        }:
            opacity = 0.28
        plotter.add_mesh(
            mesh,
            color=COLORS[name],
            opacity=opacity,
            show_edges=True,
            edge_color="#20262b",
            line_width=0.75,
            smooth_shading=True,
            ambient=0.28,
            diffuse=0.72,
            specular=0.18,
            specular_power=18,
        )
    plotter.add_light(pv.Light(position=(160, -180, 220), intensity=0.9))
    plotter.add_light(pv.Light(position=(-100, 120, 160), intensity=0.45))
    return plotter


def render_views(parts: dict[str, cq.Shape], engineering: dict[str, Path]) -> list[Path]:
    render_paths: list[Path] = []

    iso = make_plotter(parts)
    iso.camera_position = [(215, -245, 185), (0, 0, 72), (0, 0, 1)]
    iso.reset_camera(bounds=iso.bounds, render=False)
    iso.camera.parallel_scale = 105
    path = CAD_DIR / "mechanism_isometric.png"
    iso.screenshot(str(path), return_img=False)
    iso.close()
    render_paths.append(path)

    exploded = make_plotter(parts, exploded=True)
    exploded.camera_position = [(230, -265, 205), (0, 0, 78), (0, 0, 1)]
    exploded.reset_camera(bounds=exploded.bounds, render=False)
    exploded.camera.parallel_scale = 120
    path = CAD_DIR / "mechanism_exploded.png"
    exploded.screenshot(str(path), return_img=False)
    exploded.close()
    render_paths.append(path)

    top = make_plotter(parts)
    top.camera_position = [(0, 0, 330), (0, 0, 70), (0, 1, 0)]
    top.reset_camera(bounds=top.bounds, render=False)
    top.camera.parallel_scale = 82
    path = CAD_DIR / "mechanism_top.png"
    top.screenshot(str(path), return_img=False)
    top.close()
    render_paths.append(path)

    ghost = make_plotter(parts, ghost=True)
    ghost.camera_position = [(190, -230, 160), (0, 0, 70), (0, 0, 1)]
    ghost.reset_camera(bounds=ghost.bounds, render=False)
    ghost.camera.parallel_scale = 105
    ghost_path = CAD_DIR / "mechanism_ghost.png"
    ghost.screenshot(str(ghost_path), return_img=False)
    ghost.close()
    return [
        render_paths[0],
        render_paths[1],
        engineering["engineering_front"],
        engineering["engineering_top"],
    ]


def build_contact_scene(parts: dict[str, cq.Shape]) -> Path:
    plotter = pv.Plotter(off_screen=True, window_size=(2800, 1800), border=False)
    plotter.set_background("white")
    plotter.enable_parallel_projection()
    plotter.enable_depth_peeling(10)

    # Wall below the replaceable tip.
    wall = cq.Workplane("XY").box(180, 150, 8).translate((0, 0, -8.5))
    wall_mesh = cq_to_polydata(wall.val())
    plotter.add_mesh(
        wall_mesh,
        color="#cfd2d5",
        show_edges=True,
        edge_color="#555b60",
        line_width=0.5,
        opacity=0.9,
    )

    # Simplified UAV frame, rotors and landing rail.
    drone_parts = []
    drone_parts.append(cq.Workplane("XY").box(115, 85, 16).translate((0, 0, 168)))
    for x in (-82, 82):
        drone_parts.append(cq.Workplane("XY").box(150, 8, 6).translate((0, 0, 174)))
        for y in (-38, 38):
            drone_parts.append(cq.Workplane("XY").cylinder(5, 4).translate((x, y, 178)))
    for x in (-70, 0, 70):
        drone_parts.append(cq.Workplane("XY").box(12, 12, 20).translate((x, -58, 164)))
    for item in drone_parts:
        plotter.add_mesh(
            cq_to_polydata(item.val()),
            color="#555d64",
            show_edges=True,
            edge_color="#20262b",
            line_width=0.45,
        )

    for name, shape in parts.items():
        plotter.add_mesh(
            cq_to_polydata(shape),
            color=COLORS[name],
            show_edges=True,
            edge_color="#20262b",
            line_width=0.75,
            smooth_shading=True,
        )
    plotter.add_light(pv.Light(position=(190, -240, 250), intensity=0.95))
    plotter.add_light(pv.Light(position=(-140, 100, 220), intensity=0.45))
    plotter.camera_position = [(235, -290, 205), (0, 0, 88), (0, 0, 1)]
    plotter.reset_camera(bounds=plotter.bounds, render=False)
    plotter.camera.parallel_scale = 128
    path = CAD_DIR / "system_3d.png"
    plotter.screenshot(str(path), return_img=False)
    plotter.close()
    return path


def crop_white(image: Image.Image, padding: int = 24) -> Image.Image:
    gray = image.convert("L")
    mask = gray.point(lambda x: 255 if x < 248 else 0)
    box = mask.getbbox()
    if box is None:
        return image
    left, top, right, bottom = box
    return image.crop(
        (
            max(0, left - padding),
            max(0, top - padding),
            min(image.width, right + padding),
            min(image.height, bottom + padding),
        )
    )


def fit_canvas(image: Image.Image, width: int = 2152, height: int = 1320, padding: int = 42) -> Image.Image:
    canvas = Image.new("RGB", (width, height), "white")
    image = crop_white(image)
    scale = min((width - 2 * padding) / image.width, (height - 2 * padding) / image.height)
    resized = image.resize(
        (round(image.width * scale), round(image.height * scale)),
        Image.Resampling.LANCZOS,
    )
    canvas.paste(resized, ((width - resized.width) // 2, (height - resized.height) // 2))
    return canvas


def make_mechanism_sheet(paths: list[Path]) -> Path:
    target_w, target_h = 2152, 1320
    canvas = Image.new("RGB", (target_w, target_h), "white")
    draw = ImageDraw.Draw(canvas)
    labels = ["(a) 装配轴测图", "(b) 爆炸图", "(c) 正投影图", "(d) 俯视投影图"]
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 28)
    pad = 24
    cell_w = (target_w - 3 * pad) // 2
    cell_h = (target_h - 3 * pad) // 2
    for idx, (path, label) in enumerate(zip(paths, labels)):
        row, col = divmod(idx, 2)
        image = crop_white(Image.open(path).convert("RGB"), padding=30)
        image.thumbnail((cell_w - 18, cell_h - 58), Image.Resampling.LANCZOS)
        x = pad + col * (cell_w + pad)
        y = pad + row * (cell_h + pad)
        px = x + (cell_w - image.width) // 2
        py = y + 8 + (cell_h - 54 - image.height) // 2
        canvas.paste(image, (px, py))
        draw.text((x + 10, y + cell_h - 42), label, font=font, fill=(23, 33, 43))
    out = ROOT / "figures_tikz" / "fig07_3d_concept.png"
    canvas.save(out, dpi=(300, 300))
    return out


def make_system_figure(path: Path) -> Path:
    image = Image.open(path).convert("RGB")
    out = ROOT / "figures_tikz" / "fig05_system_composition.png"
    fit_canvas(image).save(out, dpi=(300, 300))
    return out


def make_cover_figure(path: Path) -> Path:
    image = Image.open(path).convert("RGB")
    out = ROOT / "figures_tikz" / "fig00_cover.png"
    fit_canvas(image, padding=64).save(out, dpi=(300, 300))
    return out


def main() -> None:
    parts = build_parts()
    export_cad(parts)
    engineering = render_engineering_views()
    iso_paths = render_views(parts, engineering)
    contact_path = build_contact_scene(parts)
    mechanism_path = make_mechanism_sheet(iso_paths)
    system_path = make_system_figure(contact_path)
    cover_path = make_cover_figure(iso_paths[0])
    (CAD_DIR / "render_manifest.json").write_text(
        json.dumps(
            {
                "parts": {name: {"volume_mm3": round(shape.Volume(), 3)} for name, shape in parts.items()},
                "figures": [mechanism_path.name, contact_path.name, system_path.name, cover_path.name],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(mechanism_path)
    print(contact_path)
    print(system_path)
    print(cover_path)


if __name__ == "__main__":
    main()
