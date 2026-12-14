"""V6 local geometry under a declared box of dimensional deviations."""

from dataclasses import asdict, dataclass
from itertools import product
from math import atan2, cos, degrees, pi, radians, sin
from pathlib import Path
import csv
import hashlib
import json
import random
import sys


HERE = Path(__file__).resolve().parent
FOOT_STEP = HERE.parent / "final40/cad/parts/50_three_point_footplate.step"
SOURCE_RING = HERE / "outer_gimbal_h6p0.step"


@dataclass(frozen=True)
class Envelope:
    """Distances in mm, angles in degrees. All deviations are study inputs."""

    radius: float = 18.0
    bore_diameter: float = 4.2
    axis_to_foot: float = 7.0
    tilt: float = 12.0
    height_tol: float = 0.05
    radius_tol: float = 0.03
    shaft_to_foot_tol: float = 0.05
    bore_diameter_tol: float = 0.03
    midplane_eccentricity: float = 0.025
    tilt_overrun: float = 0.25
    ligament_target: float = 0.80
    clearance_target: float = 0.30


def support_clearance(height, radius, axis_to_foot, offset, angle):
    """The ring lies above the foot at home. Offset > 0 moves it away."""
    angle = radians(abs(angle))
    return axis_to_foot - (height / 2 - offset) * cos(angle) - radius * sin(angle)


def remaining_ligament(height, bore, offset):
    return (height - bore) / 2 - abs(offset)


def bounding_values(height, case, foot_shift=0.0):
    return {
        "minimum_ligament_mm": remaining_ligament(
            height - case.height_tol, case.bore_diameter + case.bore_diameter_tol,
            case.midplane_eccentricity,
        ),
        "minimum_clearance_bound_mm": support_clearance(
            height + case.height_tol, case.radius + case.radius_tol,
            case.axis_to_foot + foot_shift - case.shaft_to_foot_tol,
            -case.midplane_eccentricity, case.tilt + case.tilt_overrun,
        ),
    }


def allowable_heights(case, foot_shift=0.0):
    angle = radians(case.tilt + case.tilt_overrun)
    lower = (
        case.bore_diameter + case.bore_diameter_tol
        + 2 * (case.ligament_target + case.midplane_eccentricity) + case.height_tol
    )
    upper = (
        2 * (case.axis_to_foot + foot_shift - case.shaft_to_foot_tol
             - case.clearance_target - (case.radius + case.radius_tol) * sin(angle))
        / cos(angle) - 2 * case.midplane_eccentricity - case.height_tol
    )
    return lower, upper


def equivalent_limits(height, case):
    gap = bounding_values(height, case)["minimum_clearance_bound_mm"]
    minimum_foot_increase = max(0.0, case.clearance_target - gap)
    low, high = 0.0, case.tilt + case.tilt_overrun
    for _ in range(64):
        center = (low + high) / 2
        current = support_clearance(
            height + case.height_tol, case.radius + case.radius_tol,
            case.axis_to_foot - case.shaft_to_foot_tol,
            -case.midplane_eccentricity, center,
        )
        if current >= case.clearance_target:
            low = center
        else:
            high = center
    return {
        "minimum_axis_to_foot_increase_for_gap_target_mm": minimum_foot_increase,
        "maximum_actual_tilt_at_current_foot_distance_deg": low,
        "maximum_nominal_stop_with_same_overrun_deg": low - case.tilt_overrun,
    }


def sample_box(height, case, foot_shift):
    intervals = [
        (height - case.height_tol, height + case.height_tol),
        (case.radius - case.radius_tol, case.radius + case.radius_tol),
        (case.axis_to_foot + foot_shift - case.shaft_to_foot_tol,
         case.axis_to_foot + foot_shift + case.shaft_to_foot_tol),
        (-case.midplane_eccentricity, case.midplane_eccentricity),
        (0.0, case.tilt + case.tilt_overrun),
        (case.bore_diameter - case.bore_diameter_tol, case.bore_diameter + case.bore_diameter_tol),
    ]
    # Positive derivative of support projection over the allowed tilt proves
    # the largest absolute angle is the worst one for this envelope.
    max_axial_projection = intervals[0][1] / 2 + case.midplane_eccentricity
    critical_deg = degrees(atan2(intervals[1][0], max_axial_projection))
    assert intervals[4][1] < critical_deg
    # Compare the formula with all corners and asymmetric interior samples.
    analytic = bounding_values(height, case, foot_shift)
    corners = list(product(*intervals))
    rng = random.Random(20261209)
    samples = corners + [tuple(rng.uniform(*interval) for interval in intervals) for _ in range(10000)]
    minima = [float("inf"), float("inf")]
    for h, r, d, e, a, bore in samples:
        minima[0] = min(minima[0], remaining_ligament(h, bore, e))
        minima[1] = min(minima[1], support_clearance(h, r, d, e, a))
    assert abs(minima[0] - analytic["minimum_ligament_mm"]) < 1e-12
    assert abs(minima[1] - analytic["minimum_clearance_bound_mm"]) < 1e-12
    return {"box_corners": len(corners), "interior_samples": len(samples) - len(corners)}


def cad_check(case, height, foot_shift):
    # Separate numerical check against the existing real footplate surface.
    sys.path.insert(0, str(HERE.parent / "research/python_deps"))
    import cadquery as cq

    pivot_z = 25.0
    pivot = (0, 0, pivot_z)
    foot = cq.importers.importStep(str(FOOT_STEP)).val()
    nominal = cq.importers.importStep(str(SOURCE_RING)).val()
    assert abs(foot.BoundingBox().zmax - (pivot_z - case.axis_to_foot)) < 1e-6

    def make_ring(actual_h, radius, offset, bore):
        ring = (
            cq.Workplane("XY").workplane(offset=pivot_z + offset - actual_h / 2)
            .circle(radius).circle(14).extrude(actual_h).val()
        )
        return ring.cut(
            cq.Solid.makeCylinder(1.5, 50, cq.Vector(-25, 0, pivot_z), cq.Vector(1, 0, 0))
        ).cut(
            cq.Solid.makeCylinder(bore / 2, 50, cq.Vector(0, -25, pivot_z), cq.Vector(0, 1, 0))
        )

    cases = [
        ("nominal_V6", nominal, 6.0, 18.0, 0.0, 7.0, case.tilt),
        ("worst_gap_at_current_d", make_ring(
            height + case.height_tol, case.radius + case.radius_tol,
            -case.midplane_eccentricity, case.bore_diameter + case.bore_diameter_tol,
        ), height + case.height_tol, case.radius + case.radius_tol, -case.midplane_eccentricity,
          case.axis_to_foot - case.shaft_to_foot_tol, case.tilt + case.tilt_overrun),
        ("worst_gap_with_extra_d", make_ring(
            height + case.height_tol, case.radius + case.radius_tol,
            -case.midplane_eccentricity, case.bore_diameter + case.bore_diameter_tol,
        ), height + case.height_tol, case.radius + case.radius_tol, -case.midplane_eccentricity,
          case.axis_to_foot + foot_shift - case.shaft_to_foot_tol, case.tilt + case.tilt_overrun),
        ("thinnest_ligament", make_ring(
            height - case.height_tol, case.radius - case.radius_tol,
            -case.midplane_eccentricity, case.bore_diameter + case.bore_diameter_tol,
        ), height - case.height_tol, case.radius - case.radius_tol, -case.midplane_eccentricity,
          case.axis_to_foot - case.shaft_to_foot_tol, case.tilt + case.tilt_overrun),
    ]
    results = []
    for label, ring, h, r, e, d, angle in cases:
        assert ring.isValid() and len(ring.Solids()) == 1
        for signed_angle in (-angle, angle):
            face = foot.translate((0, 0, case.axis_to_foot - d)).rotate(
                pivot, (0, 1, pivot_z), signed_angle,
            )
            lower = support_clearance(h, r, d, e, signed_angle)
            distance = ring.distance(face)
            overlap = ring.intersect(face).Volume()
            assert overlap < 1e-6 and distance >= lower - 1e-6
            results.append({
                "case": label, "angle_deg": signed_angle, "cad_distance_mm": distance,
                "support_plane_lower_mm": lower, "overlap_volume_mm3": overlap,
            })
    return results


def main():
    case = Envelope()
    height = 6.0
    foot_shift = 0.20
    search_rows = []
    for spacing in range(41):
        shift = spacing / 100
        lower, upper = allowable_heights(case, shift)
        search_rows.append({
            "axis_to_foot_increment_mm": shift, "height_lower_mm": lower,
            "height_upper_mm": upper, "window_width_mm": upper - lower,
            "window_exists": upper >= lower,
        })
    with (HERE / "ring_tolerance_height_windows.csv").open("w", newline="") as stream:
        stream.write("\ufeff")
        writer = csv.DictWriter(stream, fieldnames=list(search_rows[0]))
        writer.writeheader()
        writer.writerows(search_rows)

    lower, upper = allowable_heights(case)
    adjusted_lower, adjusted_upper = allowable_heights(case, foot_shift)
    report = {
        "owner": "项目团队",
        "scope": "Two geometric criteria for one ring/footplate pair; no strength or full assembly retest.",
        "assumed_study_inputs": asdict(case),
        "nominal_ring_height_mm": height,
        "worst_at_current_foot_spacing": bounding_values(height, case),
        "current_nominal_height_bounds_mm": [lower, upper],
        "equivalent_single_change_at_6mm": equivalent_limits(height, case),
        "minimum_foot_spacing_increase_for_nonempty_height_interval_mm":
            max(0.0, case.clearance_target - bounding_values(lower, case)["minimum_clearance_bound_mm"]),
        "illustrative_spacing_increment_mm": foot_shift,
        "worst_after_illustrative_spacing_increment": bounding_values(height, case, foot_shift),
        "adjusted_nominal_height_bounds_mm": [adjusted_lower, adjusted_upper],
        "independent_box_comparison": sample_box(height, case, 0.0),
        "cad_checks": cad_check(case, height, foot_shift),
        "source_step_sha256": {
            f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in (FOOT_STEP, SOURCE_RING)
        },
    }
    (HERE / "ring_tolerance_budget.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({k: v for k, v in report.items() if k not in ("cad_checks", "source_step_sha256")}, indent=2))


if __name__ == "__main__":
    main()
