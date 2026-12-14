from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parent
CAD_DIR = ROOT / "cad"
SCENE_DIR = ROOT / "scene_cad"
OUT = ROOT / "blender_render_v2"
OUT.mkdir(parents=True, exist_ok=True)


MECHANISM_STYLE = {
    "upper_plate": ((0.67, 0.70, 0.73, 1), 0.62, 0.30),
    "uav_adapter": ((0.49, 0.53, 0.57, 1), 0.72, 0.28),
    "guide_sleeve": ((0.78, 0.80, 0.82, 1), 0.28, 0.38),
    "guide_rod": ((0.31, 0.34, 0.37, 1), 0.86, 0.20),
    "lower_platform": ((0.72, 0.75, 0.78, 1), 0.55, 0.32),
    "spring_bases": ((0.43, 0.47, 0.51, 1), 0.68, 0.28),
    "spring_lower_seats": ((0.75, 0.77, 0.79, 1), 0.50, 0.30),
    "spring_upper_seats": ((0.75, 0.77, 0.79, 1), 0.50, 0.30),
    "spring_guides": ((0.31, 0.35, 0.39, 1), 0.84, 0.20),
    "spring_coils": ((0.08, 0.32, 0.46, 1), 0.60, 0.24),
    "lateral_flexures": ((0.40, 0.20, 0.49, 1), 0.24, 0.42),
    "damper_cartridges": ((0.83, 0.42, 0.10, 1), 0.20, 0.34),
    "damper_collars": ((0.40, 0.43, 0.46, 1), 0.70, 0.28),
    "stop_posts": ((0.21, 0.23, 0.25, 1), 0.78, 0.24),
    "stop_caps": ((0.55, 0.17, 0.12, 1), 0.08, 0.58),
    "ball_joint": ((0.12, 0.13, 0.14, 1), 0.92, 0.14),
    "socket": ((0.55, 0.58, 0.61, 1), 0.74, 0.24),
    "force_sensor": ((0.77, 0.55, 0.12, 1), 0.64, 0.28),
    "sensor_collar": ((0.54, 0.58, 0.61, 1), 0.76, 0.25),
    "probe_shaft": ((0.36, 0.39, 0.42, 1), 0.84, 0.20),
    "contact_tip": ((0.75, 0.23, 0.16, 1), 0.25, 0.42),
    "wear_face": ((0.15, 0.16, 0.17, 1), 0.35, 0.44),
    "cable_gland": ((0.09, 0.10, 0.11, 1), 0.30, 0.50),
}

SCENE_STYLE = {
    "uav_body": ((0.36, 0.39, 0.42, 1), 0.55, 0.33),
    "uav_battery": ((0.12, 0.14, 0.16, 1), 0.25, 0.40),
    "uav_arms": ((0.25, 0.28, 0.31, 1), 0.70, 0.26),
    "uav_motors": ((0.16, 0.18, 0.20, 1), 0.78, 0.22),
    "uav_hubs": ((0.80, 0.45, 0.10, 1), 0.68, 0.25),
    "uav_propellers": ((0.09, 0.12, 0.14, 0.76), 0.10, 0.38),
    "uav_landing_gear": ((0.16, 0.18, 0.20, 1), 0.68, 0.27),
    "uav_payload_mount": ((0.58, 0.61, 0.64, 1), 0.68, 0.28),
    "bridge_girder_web": ((0.69, 0.70, 0.68, 1), 0.02, 0.76),
    "bridge_deck_slab": ((0.76, 0.76, 0.73, 1), 0.01, 0.80),
    "bridge_bottom_flange": ((0.62, 0.63, 0.61, 1), 0.02, 0.76),
    "bridge_surface_defect": ((0.07, 0.05, 0.04, 1), 0.0, 0.92),
    "rig_base": ((0.30, 0.33, 0.36, 1), 0.64, 0.28),
    "rig_rails": ((0.20, 0.22, 0.24, 1), 0.84, 0.20),
    "rig_carriage": ((0.60, 0.63, 0.66, 1), 0.62, 0.28),
    "rig_wall_module": ((0.74, 0.73, 0.69, 1), 0.02, 0.80),
    "rig_uprights": ((0.25, 0.28, 0.31, 1), 0.68, 0.26),
    "rig_top_frame": ((0.46, 0.49, 0.52, 1), 0.60, 0.30),
    "rig_camera_marker": ((0.10, 0.11, 0.12, 1), 0.32, 0.44),
}

EXPLODE_DZ_MM = {
    "uav_adapter": 34,
    "upper_plate": 27,
    "guide_sleeve": 16,
    "guide_rod": 8,
    "lateral_flexures": 14,
    "stop_posts": 18,
    "stop_caps": 18,
    "spring_upper_seats": 15,
    "spring_coils": 8,
    "spring_guides": 8,
    "damper_cartridges": 10,
    "damper_collars": 10,
    "spring_bases": 8,
    "spring_lower_seats": 5,
    "lower_platform": 0,
    "socket": -4,
    "ball_joint": -8,
    "force_sensor": -14,
    "sensor_collar": -16,
    "probe_shaft": -19,
    "contact_tip": -24,
    "wear_face": -26,
    "cable_gland": 36,
}


def reset_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.materials,
        bpy.data.cameras,
        bpy.data.lights,
    ):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)


def make_material(name: str, style: tuple[tuple[float, float, float, float], float, float], alpha: float = 1.0):
    color, metallic, roughness = style
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.surface_render_method = "DITHERED"
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], alpha)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Coat Weight"].default_value = 0.08 if metallic > 0.45 else 0.0
    return mat


def configure_scene(name: str, width: int = 2200, height: int = 1650) -> bpy.types.Scene:
    scene = bpy.context.scene
    scene.name = name
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.render.use_file_extension = True
    scene.render.use_freestyle = True
    scene.render.line_thickness = 0.72
    scene.view_layers[0].use_freestyle = True
    scene.view_layers[0].freestyle_settings.linesets[0].linestyle.thickness = 0.72
    scene.view_layers[0].freestyle_settings.linesets[0].linestyle.color = (0.03, 0.04, 0.05)
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.89, 0.92, 1)
    bg.inputs["Strength"].default_value = 0.32

    for label, loc, energy, size in (
        ("Key", (-0.85, -1.05, 1.65), 760, 1.10),
        ("Fill", (1.10, -0.55, 1.00), 430, 0.95),
        ("Rim", (0.20, 1.10, 1.45), 620, 0.85),
    ):
        light_data = bpy.data.lights.new(name=label, type="AREA")
        light_data.energy = energy
        light_data.shape = "DISK"
        light_data.size = size
        light_obj = bpy.data.objects.new(label, light_data)
        light_obj.location = loc
        bpy.context.collection.objects.link(light_obj)
        direction = Vector((0, 0, 0.12)) - light_obj.location
        light_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return scene


def import_stl(path: Path, name: str, style: tuple, *, alpha: float = 1.0) -> bpy.types.Object:
    bpy.ops.wm.stl_import(filepath=str(path), global_scale=0.001)
    obj = bpy.context.selected_objects[0]
    obj.name = name
    obj.data.name = f"{name}_mesh"
    obj.data.materials.append(make_material(f"MAT_{name}", style, alpha))
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def import_mechanism(*, exploded: bool = False, ghost: bool = False) -> dict[str, bpy.types.Object]:
    imported: dict[str, bpy.types.Object] = {}
    for name, style in MECHANISM_STYLE.items():
        path = CAD_DIR / f"{name}.stl"
        if not path.exists():
            continue
        alpha = 0.24 if ghost and name in {
            "upper_plate",
            "uav_adapter",
            "guide_sleeve",
            "lower_platform",
            "lateral_flexures",
            "damper_cartridges",
            "damper_collars",
        } else 1.0
        obj = import_stl(path, name, style, alpha=alpha)
        if exploded:
            obj.location.z += EXPLODE_DZ_MM.get(name, 0) / 1000.0
        imported[name] = obj
    return imported


def import_prefixed(prefix: str, *, alpha_map: dict[str, float] | None = None) -> dict[str, bpy.types.Object]:
    imported: dict[str, bpy.types.Object] = {}
    for path in sorted(SCENE_DIR.glob(f"{prefix}_*.stl")):
        basename = path.stem[len(prefix) + 1 :]
        style_name = f"{prefix}_{basename}"
        style = SCENE_STYLE.get(
            style_name,
            MECHANISM_STYLE.get(basename, ((0.55, 0.58, 0.61, 1), 0.45, 0.30)),
        )
        alpha = (alpha_map or {}).get(basename, 1.0)
        imported[basename] = import_stl(path, style_name, style, alpha=alpha)
    return imported


def add_camera(name: str, location: tuple[float, float, float], target: tuple[float, float, float], scale: float):
    camera_data = bpy.data.cameras.new(name)
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = scale
    camera = bpy.data.objects.new(name, camera_data)
    bpy.context.collection.objects.link(camera)
    camera.location = location
    direction = Vector(target) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = camera


def render_to(path: Path, location, target, scale) -> None:
    add_camera(path.stem, location, target, scale)
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def render_mechanism_set() -> None:
    reset_scene()
    import_mechanism()
    configure_scene("mechanism_iso", 2300, 1700)
    render_to(OUT / "mechanism_iso.png", (0.27, -0.32, 0.23), (0, 0, 0.075), 0.235)

    reset_scene()
    import_mechanism(exploded=True)
    configure_scene("mechanism_exploded", 2400, 1750)
    render_to(OUT / "mechanism_exploded.png", (0.32, -0.37, 0.27), (0, 0, 0.088), 0.31)

    reset_scene()
    import_mechanism(ghost=True)
    configure_scene("mechanism_ghost", 2200, 1750)
    render_to(OUT / "mechanism_cutaway.png", (0.25, -0.31, 0.20), (0, 0, 0.075), 0.235)


def place_mission(offset_x_mm: float = 0.0) -> dict[str, dict[str, bpy.types.Object]]:
    bridge = import_prefixed("bridge")
    uav = import_prefixed("uav")
    mechanism = import_prefixed("mission_mechanism")
    for collection in (uav, mechanism):
        for obj in collection.values():
            obj.location.x += offset_x_mm / 1000.0
    return {"bridge": bridge, "uav": uav, "mechanism": mechanism}


def rotate_lower_head(objects: dict[str, bpy.types.Object], angle_deg: float) -> None:
    pivot = Vector((0.012, 0, 0.120))
    transform = (
        Matrix.Translation(pivot)
        @ Matrix.Rotation(math.radians(angle_deg), 4, "Y")
        @ Matrix.Translation(-pivot)
    )
    for name in (
        "lower_platform",
        "force_sensor",
        "sensor_collar",
        "probe_shaft",
        "contact_tip",
        "wear_face",
    ):
        obj = objects["mechanism"].get(name)
        if obj:
            obj.matrix_world = transform @ obj.matrix_world


def render_mission_set() -> None:
    reset_scene()
    place_mission()
    configure_scene("mission_scene", 2600, 1750)
    render_to(OUT / "mission_scene.png", (0.95, -1.20, 0.62), (-0.18, 0, 0.13), 0.54)

    reset_scene()
    import_prefixed("test_rig")
    import_prefixed("mission_mechanism")
    import_prefixed(
        "uav",
        alpha_map={"uav_body": 0.15, "uav_propellers": 0.08, "uav_battery": 0.15},
    )
    configure_scene("test_rig", 2500, 1750)
    render_to(OUT / "test_rig.png", (1.05, -1.35, 0.70), (-0.10, 0, 0.12), 0.60)

    states = (
        ("approach", -28.0, 0.0),
        ("impact", -2.5, 0.0),
        ("align", 0.0, -4.0),
        ("stable", 0.0, 0.0),
    )
    for name, offset, angle in states:
        reset_scene()
        objects = place_mission(offset_x_mm=offset)
        if angle:
            rotate_lower_head(objects, angle)
        configure_scene(f"contact_{name}", 1900, 1500)
        render_to(
            OUT / f"contact_{name}.png",
            (0.52, -0.78, 0.50),
            (0.02, 0, 0.13),
            0.28,
        )


def render_candidates() -> None:
    palette = {
        "frame": ((0.61, 0.64, 0.67, 1), 0.40, 0.34),
        "supports": ((0.08, 0.37, 0.54, 1), 0.48, 0.28),
        "probe": ((0.76, 0.25, 0.18, 1), 0.22, 0.42),
    }
    for candidate in ("single_axis", "three_leg", "proposed"):
        reset_scene()
        for group, style in palette.items():
            path = SCENE_DIR / f"candidate_{candidate}_{group}.stl"
            if path.exists():
                import_stl(path, f"{candidate}_{group}", style)
        configure_scene(f"candidate_{candidate}", 1800, 1600)
        render_to(
            OUT / f"candidate_{candidate}.png",
            (0.22, -0.28, 0.18),
            (0, 0, 0.070),
            0.215 if candidate != "proposed" else 0.235,
        )


def main() -> None:
    render_mechanism_set()
    render_mission_set()
    render_candidates()
    print(OUT)


if __name__ == "__main__":
    main()
