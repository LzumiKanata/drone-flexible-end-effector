from __future__ import annotations

import json
import math
from pathlib import Path

import cadquery as cq

import build_cad_model as mechanism


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "scene_cad"
OUT.mkdir(parents=True, exist_ok=True)


def rotated_mechanism(parts: dict[str, cq.Shape]) -> dict[str, cq.Shape]:
    """Place the vertical test mechanism horizontally for wall contact."""
    transformed: dict[str, cq.Shape] = {}
    for name, shape in parts.items():
        transformed[name] = (
            shape.rotate((0, 0, 0), (0, 1, 0), -90)
            .translate((12, 0, 120))
        )
    return transformed


def make_uav() -> dict[str, cq.Shape]:
    body = (
        cq.Workplane("XY")
        .box(78, 66, 16)
        .edges(">Z or <Z")
        .fillet(4)
        .translate((-207, 0, 120))
        .val()
    )
    battery = (
        cq.Workplane("XY")
        .box(46, 38, 13)
        .edges(">Z or <Z")
        .fillet(2.5)
        .translate((-212, 0, 134))
        .val()
    )
    arms = []
    motors = []
    hubs = []
    blades = []
    for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        angle = 45 if sy * sx > 0 else -45
        arms.append(
            cq.Workplane("XY")
            .box(88, 8, 5)
            .rotate((0, 0, 0), (0, 0, 1), angle)
            .translate((-207 + sx * 22, sy * 22, 121))
            .val()
        )
        mx = -207 + sx * 51
        my = sy * 51
        motors.append(
            cq.Workplane("XY")
            .workplane(offset=125)
            .center(mx, my)
            .circle(11)
            .extrude(10)
            .val()
        )
        hubs.append(
            cq.Workplane("XY")
            .workplane(offset=136)
            .center(mx, my)
            .circle(4)
            .extrude(5)
            .val()
        )
        for blade_angle in (0, 90):
            blades.append(
                cq.Workplane("XY")
                .workplane(offset=139)
                .center(mx, my)
                .ellipse(27, 3.2)
                .extrude(1.2)
                .rotate((mx, my, 0), (mx, my, 1), blade_angle)
                .val()
            )
    skids = []
    for y in (-36, 36):
        skids.append(
            cq.Workplane("XY")
            .box(105, 4, 4)
            .translate((-206, y, 104))
            .val()
        )
        for x in (-244, -168):
            skids.append(
                cq.Workplane("XY")
                .box(4, 4, 22)
                .translate((x, y, 113))
                .val()
            )
    payload_mount = (
        cq.Workplane("XY")
        .box(28, 30, 8)
        .translate((-151, 0, 120))
        .edges(">X or <X")
        .fillet(2)
        .val()
    )
    return {
        "uav_body": body,
        "uav_battery": battery,
        "uav_arms": cq.Compound.makeCompound(arms),
        "uav_motors": cq.Compound.makeCompound(motors),
        "uav_hubs": cq.Compound.makeCompound(hubs),
        "uav_propellers": cq.Compound.makeCompound(blades),
        "uav_landing_gear": cq.Compound.makeCompound(skids),
        "uav_payload_mount": payload_mount,
    }


def make_bridge() -> dict[str, cq.Shape]:
    web = (
        cq.Workplane("XY")
        .box(12, 280, 230)
        .edges("|X")
        .fillet(2)
        .translate((20, 0, 145))
        .val()
    )
    deck = (
        cq.Workplane("XY")
        .box(160, 320, 18)
        .edges(">Z or <Z")
        .fillet(2)
        .translate((24, 0, 270))
        .val()
    )
    flange = (
        cq.Workplane("XY")
        .box(38, 280, 14)
        .translate((20, 0, 30))
        .val()
    )
    cracks = []
    for y0, z0, length, angle in (
        (-8, 142, 22, -18),
        (-1, 130, 18, 28),
        (5, 118, 20, -32),
    ):
        cracks.append(
            cq.Workplane("XY")
            .box(1.2, 2.2, length)
            .rotate((0, 0, 0), (1, 0, 0), angle)
            .translate((13.4, y0, z0))
            .val()
        )
    return {
        "bridge_girder_web": web,
        "bridge_deck_slab": deck,
        "bridge_bottom_flange": flange,
        "bridge_surface_defect": cq.Compound.makeCompound(cracks),
    }


def make_test_rig() -> dict[str, cq.Shape]:
    base = (
        cq.Workplane("XY")
        .box(390, 250, 14)
        .edges(">Z or <Z")
        .fillet(4)
        .translate((-70, 0, 7))
        .val()
    )
    rails = []
    for y in (-56, 56):
        rails.append(
            cq.Workplane("XY")
            .box(300, 13, 11)
            .translate((-80, y, 24))
            .val()
        )
    carriage = (
        cq.Workplane("XY")
        .box(96, 132, 11)
        .edges(">Z or <Z")
        .fillet(2)
        .translate((-90, 0, 36))
        .val()
    )
    wall_module = (
        cq.Workplane("XY")
        .box(22, 184, 166)
        .edges("|X")
        .fillet(2)
        .translate((28, 0, 126))
        .val()
    )
    uprights = []
    for x, y in ((-190, -88), (-190, 88), (-24, -88), (-24, 88)):
        uprights.append(
            cq.Workplane("XY")
            .box(12, 12, 120)
            .translate((x, y, 74))
            .val()
        )
    top_frame = (
        cq.Workplane("XY")
        .box(168, 188, 10)
        .translate((-107, 0, 138))
        .val()
    )
    sensor_marker = (
        cq.Workplane("XY")
        .box(26, 38, 18)
        .translate((-120, 52, 118))
        .edges(">Z or <Z")
        .fillet(2)
        .val()
    )
    return {
        "rig_base": base,
        "rig_rails": cq.Compound.makeCompound(rails),
        "rig_carriage": carriage,
        "rig_wall_module": wall_module,
        "rig_uprights": cq.Compound.makeCompound(uprights),
        "rig_top_frame": top_frame,
        "rig_camera_marker": sensor_marker,
    }


def make_candidate_components() -> dict[str, dict[str, cq.Shape]]:
    upper_single = cq.Workplane("XY").workplane(offset=128).circle(41).extrude(7).val()
    lower_single = cq.Workplane("XY").workplane(offset=48).circle(29).extrude(6).val()
    legs = []
    coils = []
    for angle in (45, 135, 225, 315):
        x = 24 * math.cos(math.radians(angle))
        y = 24 * math.sin(math.radians(angle))
        legs.append(
            cq.Workplane("XY")
            .workplane(offset=54)
            .center(x, y)
            .circle(2.2)
            .extrude(74)
            .val()
        )
        coils.append(mechanism.make_coil((x, y), 66, 44))
    probe = (
        cq.Workplane("XY")
        .workplane(offset=27)
        .circle(10)
        .extrude(21)
        .union(cq.Workplane("XY").workplane(offset=18).circle(13).extrude(9))
        .val()
    )
    single = {
        "frame": cq.Compound.makeCompound([upper_single, lower_single]),
        "supports": cq.Compound.makeCompound(legs + coils),
        "probe": probe,
    }

    upper_rcc = cq.Workplane("XY").workplane(offset=132).circle(44).extrude(7).val()
    lower_rcc = cq.Workplane("XY").workplane(offset=54).circle(28).extrude(6).val()
    inclined = []
    for angle in (90, 210, 330):
        x0 = 28 * math.cos(math.radians(angle))
        y0 = 28 * math.sin(math.radians(angle))
        start = cq.Vector(x0, y0, 60)
        end = cq.Vector(0, 0, 128)
        direction = end - start
        inclined.append(
            cq.Solid.makeCylinder(
                4.1,
                direction.Length,
                start,
                direction.normalized(),
            )
        )
    rcc = {
        "frame": cq.Compound.makeCompound([upper_rcc, lower_rcc]),
        "supports": cq.Compound.makeCompound(inclined),
        "probe": probe,
    }

    proposed_parts = mechanism.build_parts()
    proposed = {
        "frame": cq.Compound.makeCompound(
            [
                proposed_parts[name]
                for name in (
                    "uav_adapter",
                    "upper_plate",
                    "guide_sleeve",
                    "guide_rod",
                    "lower_platform",
                    "ball_joint",
                    "socket",
                )
            ]
        ),
        "supports": cq.Compound.makeCompound(
            [
                proposed_parts[name]
                for name in (
                    "spring_bases",
                    "spring_lower_seats",
                    "spring_upper_seats",
                    "spring_guides",
                    "spring_coils",
                    "lateral_flexures",
                    "damper_cartridges",
                    "damper_collars",
                    "stop_posts",
                    "stop_caps",
                )
            ]
        ),
        "probe": cq.Compound.makeCompound(
            [
                proposed_parts[name]
                for name in (
                    "force_sensor",
                    "sensor_collar",
                    "probe_shaft",
                    "contact_tip",
                    "wear_face",
                )
            ]
        ),
    }
    return {"single_axis": single, "three_leg": rcc, "proposed": proposed}


def save_groups(prefix: str, groups: dict[str, cq.Shape]) -> None:
    assembly = cq.Assembly(name=prefix)
    palette = {
        "uav_body": cq.Color(0.40, 0.44, 0.48, 1),
        "uav_battery": cq.Color(0.18, 0.22, 0.25, 1),
        "uav_arms": cq.Color(0.30, 0.34, 0.38, 1),
        "uav_motors": cq.Color(0.20, 0.22, 0.24, 1),
        "uav_hubs": cq.Color(0.78, 0.50, 0.18, 1),
        "uav_propellers": cq.Color(0.15, 0.18, 0.20, 0.82),
        "uav_landing_gear": cq.Color(0.22, 0.24, 0.26, 1),
        "uav_payload_mount": cq.Color(0.55, 0.58, 0.61, 1),
        "bridge_girder_web": cq.Color(0.67, 0.68, 0.66, 1),
        "bridge_deck_slab": cq.Color(0.75, 0.75, 0.72, 1),
        "bridge_bottom_flange": cq.Color(0.63, 0.64, 0.62, 1),
        "bridge_surface_defect": cq.Color(0.12, 0.10, 0.09, 1),
        "rig_base": cq.Color(0.40, 0.43, 0.46, 1),
        "rig_rails": cq.Color(0.30, 0.33, 0.36, 1),
        "rig_carriage": cq.Color(0.62, 0.65, 0.68, 1),
        "rig_wall_module": cq.Color(0.70, 0.70, 0.68, 1),
        "rig_uprights": cq.Color(0.34, 0.37, 0.40, 1),
        "rig_top_frame": cq.Color(0.52, 0.55, 0.58, 1),
        "rig_camera_marker": cq.Color(0.15, 0.16, 0.18, 1),
    }
    for name, shape in groups.items():
        assembly.add(shape, name=name, color=palette.get(name, cq.Color(0.55, 0.58, 0.61, 1)))
        cq.exporters.export(shape, str(OUT / f"{prefix}_{name}.stl"))
    assembly.save(str(OUT / f"{prefix}.step"))


def save_candidates(candidates: dict[str, dict[str, cq.Shape]]) -> None:
    palette = {
        "frame": cq.Color(0.58, 0.61, 0.64, 1),
        "supports": cq.Color(0.18, 0.42, 0.57, 1),
        "probe": cq.Color(0.74, 0.31, 0.23, 1),
    }
    for name, groups in candidates.items():
        assembly = cq.Assembly(name=f"candidate_{name}")
        for group, shape in groups.items():
            assembly.add(shape, name=group, color=palette[group])
            cq.exporters.export(shape, str(OUT / f"candidate_{name}_{group}.stl"))
        assembly.save(str(OUT / f"candidate_{name}.step"))


def main() -> None:
    mechanism_parts = mechanism.build_parts()
    mission_parts = rotated_mechanism(mechanism_parts)
    save_groups("mission_mechanism", mission_parts)
    save_groups("mission_uav", make_uav())
    save_groups("bridge_segment", make_bridge())
    save_groups("test_rig", make_test_rig())
    save_candidates(make_candidate_components())
    manifest = {
        "mission_mechanism": sorted(mission_parts),
        "uav": sorted(make_uav()),
        "bridge": sorted(make_bridge()),
        "test_rig": sorted(make_test_rig()),
        "candidates": sorted(make_candidate_components()),
    }
    (OUT / "scene_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(OUT)


if __name__ == "__main__":
    main()
