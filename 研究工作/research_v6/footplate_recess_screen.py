"""Compare shifting the footplate with machining a shallow annular relief."""

from dataclasses import asdict
from math import cos, hypot, pi, radians, sin
from pathlib import Path
import hashlib
import json
import sys

from ring_tolerance_budget import Envelope, bounding_values, support_clearance


HERE = Path(__file__).resolve().parent
PARTS = HERE.parent / "final40/cad/parts"
sys.path.insert(0, str(HERE.parent / "research/python_deps"))
import cadquery as cq


PIVOT = (0, 0, 25)
AXIS_Y = (0, 1, 25)
OWNER = "项目团队"


def export_candidate(shape, destination):
    cq.exporters.export(shape, str(destination))
    encoded_owner = "\\X2\\" + OWNER.encode("utf-16-be").hex().upper() + "\\X0\\"
    step = destination.read_text()
    # Set the author entry in FILE_NAME, leaving the STEP body as exported.
    destination.write_text(step.replace("('Author')", "('" + encoded_owner + "')", 1))
    exported = cq.importers.importStep(str(destination)).val()
    assert exported.isValid() and len(exported.Solids()) == 1
    assert abs(exported.Volume() - shape.Volume()) < 1e-6
    assert encoded_owner in destination.read_text()


def annular_recess(foot, top, depth, inner_radius, outer_radius):
    tool = (
        cq.Workplane("XY").workplane(offset=top - depth)
        .circle(outer_radius).circle(inner_radius).extrude(depth + 0.10).val()
    )
    result = foot.cut(tool)
    assert result.isValid() and len(result.Solids()) == 1
    return result


def make_corner_ring(case, nominal_height):
    height = nominal_height + case.height_tol
    radius = case.radius + case.radius_tol
    low = PIVOT[2] - case.midplane_eccentricity - height / 2
    return (
        cq.Workplane("XY").workplane(offset=low).circle(radius).circle(14).extrude(height).val()
        .cut(cq.Solid.makeCylinder(1.5, 50, cq.Vector(-25, 0, 25), cq.Vector(1, 0, 0)))
        .cut(cq.Solid.makeCylinder((case.bore_diameter + case.bore_diameter_tol) / 2, 50,
                                    cq.Vector(0, -25, 25), cq.Vector(0, 1, 0)))
    )


def coplanar_contact_area(first, second, elevation):
    def faces_at(shape):
        return [face for face in shape.Faces()
                if face.geomType() == "PLANE"
                and abs(face.Center().z - elevation) < 1e-7
                and face.BoundingBox().zlen < 1e-7]

    return sum(a.intersect(b).Area() for a in faces_at(first) for b in faces_at(second))


def main():
    case = Envelope()
    height = 6.0
    foot = cq.importers.importStep(str(PARTS / "50_three_point_footplate.step")).val()
    pads = [cq.importers.importStep(str(PARTS / f"51_pad_{i}.step")).val() for i in range(3)]
    probe = cq.importers.importStep(str(PARTS / "56_probe_plunger.step")).val()
    interfaces = {
        label: cq.importers.importStep(str(PARTS / f"{label}.step")).val()
        for label in ["52_joint_standoff_30", "52_joint_standoff_150",
                      "52_joint_standoff_270", "53_probe_cartridge_body"]
    }
    axis_distance = case.axis_to_foot
    inner, outer, depth = 13.0, 19.0, 0.25
    radius_tolerance, depth_tolerance = 0.10, 0.05
    smallest_depth = depth - depth_tolerance
    axial_shift = 0.20
    foot_top = foot.BoundingBox().zmax
    foot_thickness = foot.BoundingBox().zlen
    new_foot = annular_recess(foot, foot_top, depth, inner, outer)
    removed_volume = foot.Volume() - new_foot.Volume()
    assert abs(removed_volume - pi * (outer**2 - inner**2) * depth) < 1e-7
    assert abs(new_foot.BoundingBox().zmin - foot.BoundingBox().zmin) < 1e-7
    volume_added = new_foot.cut(foot).Volume()
    assert volume_added < 1e-7

    # Dimensions measured with both parts at home in the same STEP datum.
    pad_contact = min(pad.BoundingBox().zmin for pad in pads)
    protrusion = pad_contact - probe.BoundingBox().zmin
    shift_foot = foot.translate((0, 0, -axial_shift))
    nominal_interfaces = {
        name: {
            "original_distance_mm": component.distance(foot),
            "translated_distance_mm": component.distance(shift_foot),
            "recess_distance_mm": component.distance(new_foot),
            "recess_overlap_volume_mm3": component.intersect(new_foot).Volume(),
        }
        for name, component in interfaces.items()
    }
    for interfaces_result in nominal_interfaces.values():
        assert abs(interfaces_result["translated_distance_mm"] - 0.20) < 1e-7
        assert abs(interfaces_result["original_distance_mm"]) < 1e-7
        assert abs(interfaces_result["recess_distance_mm"]) < 1e-7
        assert interfaces_result["recess_overlap_volume_mm3"] < 1e-7
    interface_areas = {}
    surfaces = (
        [(name, part, foot_top) for name, part in interfaces.items()]
        + [(f"51_pad_{i}", pad, foot.BoundingBox().zmin) for i, pad in enumerate(pads)]
    )
    for name, part, elevation in surfaces:
        original = coplanar_contact_area(foot, part, elevation)
        modified = coplanar_contact_area(new_foot, part, elevation)
        assert original > 0 and abs(original - modified) < 1e-7
        interface_areas[name] = {"original_mm2": original, "recess_mm2": modified}

    theta = radians(case.tilt + case.tilt_overrun)
    ring_r = case.radius + case.radius_tol
    ring_h = height + case.height_tol
    half_span = ring_h / 2 + case.midplane_eccentricity
    # In the foot frame, a point on the high inner shoulder has |x| <=
    # inner+r_tol. By inverse rotation its approach toward that shoulder is
    # at most (half_span + |x|sin(theta))/cos(theta). The expression increases
    # throughout the stated angle interval. The outer shoulder lies outside
    # the ring's invariant radius from the tilt axis.
    inner_clearance = (
        axis_distance - case.shaft_to_foot_tol
        - (half_span + (inner + radius_tolerance) * sin(theta)) / cos(theta)
    )
    worst_plane_d = axis_distance - case.shaft_to_foot_tol + smallest_depth
    floor_clearance = support_clearance(
        ring_h, ring_r, worst_plane_d, -case.midplane_eccentricity, case.tilt + case.tilt_overrun
    )
    # The outer shoulder still contributes Euclidean clearance. Apply the
    # horizontal separation from the ring's entire radial envelope.
    outer_clearance = outer - radius_tolerance - hypot(ring_r, half_span)
    # For the inner shoulder, z separation above applies when the ring is
    # directly above it. Convert it to a Euclidean lower bound with the
    # same tilted slab inequality, valid also for ring points outside Rin.
    inner_euclidean_bound = inner_clearance * cos(theta)
    interval_clearance = min(floor_clearance, inner_euclidean_bound, outer_clearance)
    assert interval_clearance > case.clearance_target

    physical_corner = foot.translate((0, 0, case.shaft_to_foot_tol))
    corner_recess = annular_recess(
        physical_corner, foot_top + case.shaft_to_foot_tol, smallest_depth,
        inner + radius_tolerance, outer - radius_tolerance,
    )
    worst_ring = make_corner_ring(case, height)
    checks = []
    for angle in (-12.25, -10.0, -6.0, 0.0, 6.0, 10.0, 12.25):
        moving = corner_recess.rotate(PIVOT, AXIS_Y, angle)
        distance = worst_ring.distance(moving)
        volume = worst_ring.intersect(moving).Volume()
        assert distance >= interval_clearance - 1e-6 and volume < 1e-6
        checks.append({"tilt_deg": angle, "solid_distance_mm": distance, "overlap_mm3": volume})

    report = {
        "owner": OWNER,
        "local_scope": "Ring and footplate clearance with home checks on the named CAD contact interfaces.",
        "assumed_deviations": asdict(case),
        "nominal_recess_mm": {"inner_radius": inner, "outer_radius": outer, "depth": depth},
        "recess_tolerances_mm": {"radial_size": radius_tolerance, "depth": depth_tolerance},
        "removed_volume_mm3": removed_volume,
        "added_volume_outside_original_part_mm3": volume_added,
        "initial_plate_thickness_mm": foot_thickness,
        "remaining_plate_thickness_nominal_mm": foot_thickness - depth,
        "remaining_plate_thickness_with_cutter_tolerance_mm": foot_thickness - depth - depth_tolerance,
        "nominal_probe_protrusion_mm": {
            "original": protrusion, "translated": protrusion - axial_shift, "recess": protrusion,
        },
        "original_mounting_interfaces": nominal_interfaces,
        "retained_coplanar_contact_areas": interface_areas,
        "ring_clearance_mm": {
            "translated_plane_bound": bounding_values(height, case, axial_shift)["minimum_clearance_bound_mm"],
            "recess_floor_bound": floor_clearance,
            "inner_shoulder_bound": inner_euclidean_bound,
            "outer_shoulder_bound": outer_clearance,
            "combined_recess_bound": interval_clearance,
        },
        "solid_checks_at_declared_adverse_dimensions": checks,
        "base_foot_sha256": hashlib.sha256((PARTS/"50_three_point_footplate.step").read_bytes()).hexdigest(),
    }
    destination = HERE / "V6_足环环形避让槽_候选.step"
    export_candidate(new_foot, destination)
    (HERE / "footplate_recess_screen.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
