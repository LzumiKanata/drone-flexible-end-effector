"""Load-to-deflection screening for a radial strip through a footpad."""

from dataclasses import dataclass
from math import acos, hypot, pi, sqrt
from pathlib import Path
import csv
import json
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "research/python_deps"))
from scipy.integrate import quad


@dataclass(frozen=True)
class FootStrip:
    """A clamped beam surrogate in N, mm, and MPa."""

    root_radius: float
    effective_width: float
    land_thickness: float
    groove_thickness: float
    groove_inner: float
    groove_outer: float
    pad_center: float = 20.0
    pad_radius: float = 3.5
    poisson: float = 0.35
    shear_correction: float = 5 / 6

    def thickness(self, position):
        if self.groove_inner <= position <= self.groove_outer:
            return self.groove_thickness
        return self.land_thickness

    def circular_pad_actions(self, position, load):
        """Section moment and shear from the pad pressure outboard of position."""
        offset = position - self.pad_center
        radius = self.pad_radius
        if offset <= -radius:
            return load * (-offset), load
        if offset >= radius:
            return 0.0, 0.0
        chord_half = sqrt(radius**2 - offset**2)
        pressure = load / (pi * radius**2)
        shear = pressure * (radius**2 * acos(offset / radius) - offset * chord_half)
        first_moment = pressure * 2 / 3 * chord_half**3
        return first_moment - offset * shear, shear

    def compliance_displacement(self, observation, load, youngs_modulus):
        """Normal displacement from virtual work with a unit observation force."""
        def integrand(section):
            moment, shear = self.circular_pad_actions(section, load)
            thickness = self.thickness(section)
            area = self.effective_width * thickness
            inertia = self.effective_width * thickness**3 / 12
            shear_modulus = youngs_modulus / (2 * (1 + self.poisson))
            return (moment * (observation - section) / (youngs_modulus * inertia)
                    + shear / (self.shear_correction * shear_modulus * area))

        changes = [self.groove_inner, self.groove_outer, self.pad_center - self.pad_radius,
                   self.pad_center + self.pad_radius]
        points = sorted({p for p in changes if self.root_radius < p < observation})
        value, error = quad(integrand, self.root_radius, observation, points=points,
                            epsabs=1e-10, epsrel=1e-9)
        assert error < 1e-7
        return value

    def nominal_bending_stress(self, load):
        """Smooth-section stress, with no notch or plate load sharing."""
        candidates = (
            (self.root_radius, self.land_thickness),
            (self.groove_inner, self.groove_thickness),
        )
        return max(
            6 * self.circular_pad_actions(position, load)[0] / (self.effective_width * thickness**2)
            for position, thickness in candidates
        )


def verify_strip_math():
    # Before the pad's leading edge the load is equivalent to a force at the
    # pad center and the straight, uniform cantilever has a closed solution.
    strip = FootStrip(10.0, 7.0, 2.0, 2.0, 13.0, 19.0)
    x = 6.0
    span = strip.pad_center - strip.root_radius
    force, modulus = 8.0, 3000.0
    inertia = strip.effective_width * strip.land_thickness**3 / 12
    area = strip.effective_width * strip.land_thickness
    shear_modulus = modulus / (2 * (1 + strip.poisson))
    exact = (force * x**2 * (3 * span - x) / (6 * modulus * inertia)
             + force * x / (strip.shear_correction * shear_modulus * area))
    actual = strip.compliance_displacement(strip.root_radius + x, force, modulus)
    assert abs(actual - exact) < 1e-12
    # At the center half the pad force is outboard, with the standard
    # half-circle centroid 4a/(3pi) from the diametral section.
    m, v = strip.circular_pad_actions(strip.pad_center, force)
    assert abs(v - force / 2) < 1e-12
    assert abs(m - v * 4 * strip.pad_radius / (3 * pi)) < 1e-12
    return {"uniform_strip_displacement_error_mm": abs(actual - exact),
            "half_pad_resultant_verified": True}


def main():
    geometry = json.loads((HERE / "footplate_recess_screen.json").read_text())
    ring = geometry["assumed_deviations"]
    ring_height = json.loads((HERE / "ring_tolerance_budget.json").read_text())["nominal_ring_height_mm"]
    maximum_ring_projection = hypot(
        ring["radius"] + ring["radius_tol"],
        (ring_height + ring["height_tol"]) / 2 + ring["midplane_eccentricity"],
    )
    available_displacement = (
        geometry["ring_clearance_mm"]["combined_recess_bound"] - ring["clearance_target"]
    )
    rows = []
    for root in (10.0, 12.2):
        for width in (7.0, 14.0):
            for label, remaining_thickness in (("uniform", 2.0), ("grooved", 1.70)):
                strip = FootStrip(root, width, 2.0, remaining_thickness, 12.9, 19.1)
                for force in (2.0, 4.0, 8.0):
                    displacement = strip.compliance_displacement(maximum_ring_projection, force, 3000.0)
                    at_pad = strip.compliance_displacement(strip.pad_center, force, 3000.0)
                    rows.append({
                        "section": label, "ideal_clamp_radius_mm": root,
                        "effective_strip_width_mm": width, "single_pad_load_N": force,
                        "hypothetical_modulus_MPa": 3000.0,
                        "deflection_at_ring_projection_mm": displacement,
                        "deflection_at_pad_center_mm": at_pad,
                        "minimum_modulus_for_full_gap_target_MPa":
                            3000.0 * displacement / available_displacement,
                        "smooth_nominal_bending_stress_MPa": strip.nominal_bending_stress(force),
                    })
    with (HERE / "footplate_bending_screen.csv").open("w", newline="") as stream:
        stream.write("\ufeff")
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    report = {
        "owner": "项目团队",
        "case_count": len(rows),
        "available_normal_deflection_for_clearance_target_mm": available_displacement,
        "maximum_ring_projection_mm": maximum_ring_projection,
        "screening_verification": verify_strip_math(),
        "reference_8N_grooved_cases": [
            row for row in rows if row["section"] == "grooved" and row["single_pad_load_N"] == 8.0
        ],
        "evidence_scope": [
            "Single fixed radial strip and a uniform pressure over one circular footpad.",
            "Width, clamping radius, force and modulus are scenario inputs without material validation.",
            "Three-dimensional plate spreading, screw and flange compliance, notch and contact state are excluded.",
            "Deflection budget assigns the full residual clearance to footplate normal deflection.",
        ],
    }
    (HERE / "footplate_bending_screen.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
