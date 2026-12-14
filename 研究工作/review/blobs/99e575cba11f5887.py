from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "tikz" / "data"
DATA.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class Case:
    name: str
    mass: float
    normal_k: float
    normal_c: float
    lateral_k: float
    lateral_c: float
    tilt_k: float
    tilt_c: float
    speed: float = 0.12
    gap: float = 0.020
    hold_penetration: float = 0.004
    contact_k: float = 80000.0
    contact_c: float = 18.0
    friction_s: float = 0.50
    friction_k: float = 0.40
    lateral_target: float = 0.0
    tilt_initial: float = 0.0


def base_motion(t: float, case: Case) -> tuple[float, float]:
    ramp_time = (case.gap + case.hold_penetration) / case.speed
    if t < ramp_time:
        return case.speed * t, case.speed
    return case.gap + case.hold_penetration, 0.0


def lateral_base_motion(t: float, case: Case) -> tuple[float, float]:
    ramp_time = (case.gap + case.hold_penetration) / case.speed
    if case.lateral_target == 0:
        return 0.0, 0.0
    if t < ramp_time:
        return case.lateral_target * t / ramp_time, case.lateral_target / ramp_time
    return case.lateral_target, 0.0


def simulate(case: Case, duration: float = 0.85) -> dict[str, np.ndarray | float]:
    # State: normal displacement, normal velocity, lateral displacement,
    # lateral velocity, probe tilt, angular velocity.
    def rhs(t: float, y: np.ndarray) -> np.ndarray:
        p, vp, q, vq, th, omega = y
        pb, vpb = base_motion(t, case)
        qb, vqb = lateral_base_motion(t, case)

        spring_force = case.normal_k * (pb - p) + case.normal_c * (vpb - vp)
        delta = max(0.0, p - case.gap)
        contact_force = max(0.0, case.contact_k * delta + case.contact_c * delta * vp)

        lateral_spring = case.lateral_k * (qb - q) + case.lateral_c * (vqb - vq)
        friction_force = 0.0
        relative_tangent_speed = vq - vqb
        if contact_force > 1e-9:
            static_limit = case.friction_s * contact_force
            if abs(lateral_spring) <= static_limit:
                friction_force = -lateral_spring
            else:
                direction = -1.0 if relative_tangent_speed > 1e-8 else 1.0
                friction_force = direction * case.friction_k * contact_force

        contact_offset = 0.018 * np.sin(th)
        contact_moment = contact_force * contact_offset
        restoring_moment = -case.tilt_k * th - case.tilt_c * omega
        inertia = 0.00018  # kg m^2, nominal CAD estimate

        return np.array(
            [
                vp,
                (spring_force - contact_force) / case.mass,
                vq,
                (lateral_spring + friction_force) / case.mass,
                omega,
                (restoring_moment + contact_moment) / inertia,
            ]
        )

    t_eval = np.linspace(0, duration, 8501)
    solution = solve_ivp(
        rhs,
        (0, duration),
        np.array([0.0, case.speed, 0.0, 0.0, case.tilt_initial, 0.0]),
        t_eval=t_eval,
        method="Radau",
        rtol=1e-8,
        atol=1e-10,
        max_step=2e-4,
    )
    p, vp, q, vq, th, omega = solution.y
    delta = np.maximum(0.0, p - case.gap)
    fn = np.maximum(0.0, case.contact_k * delta + case.contact_c * delta * vp)
    lateral_force = case.lateral_k * (
        np.array([lateral_base_motion(t, case)[0] for t in solution.t]) - q
    )
    friction_limit = case.friction_s * fn
    slip = np.abs(lateral_force) > friction_limit

    contact_idx = np.flatnonzero(fn > 1e-6)
    first_contact = float(solution.t[contact_idx[0]]) if contact_idx.size else float("nan")
    peak = float(np.max(fn))
    tail = fn[contact_idx[-min(500, contact_idx.size) :]] if contact_idx.size else np.zeros(1)
    steady = float(np.mean(tail))
    ripple = float(np.std(tail) / max(steady, 1e-9)) if steady > 1e-8 else float("nan")
    if np.isfinite(first_contact) and steady > 1e-8:
        tolerance = 0.10 * steady
        outside = np.flatnonzero(np.abs(fn - steady) > tolerance)
        outside = outside[outside >= contact_idx[0]]
        if outside.size == 0:
            stable_time = 0.0
        elif outside[-1] + 1 < solution.t.size:
            stable_time = float(solution.t[outside[-1] + 1] - first_contact)
        else:
            stable_time = float("nan")
    else:
        stable_time = float("nan")

    return {
        "time": solution.t,
        "force": fn,
        "normal": p * 1000.0,
        "lateral": q * 1000.0,
        "tilt_deg": np.rad2deg(th),
        "slip": slip.astype(np.int8),
        "first_contact": first_contact,
        "peak_force": peak,
        "steady_force": steady,
        "ripple": ripple,
        "settle_time": stable_time,
        "max_abs_lateral": float(np.max(np.abs(q)) * 1000.0),
        "max_abs_tilt": float(np.max(np.abs(np.rad2deg(th)))),
        "slip_fraction": float(np.mean(slip)) if slip.size else 0.0,
    }


def main() -> None:
    cases = [
        Case("rigid", 0.8, 120000, 7, 120000, 7, 500, 4, hold_penetration=0.000025, contact_k=120000),
        Case("single_axis", 0.8, 1500, 18, 120000, 7, 500, 4, hold_penetration=0.002, contact_k=60000, contact_c=12),
        Case("proposed", 0.8, 1500, 35, 1800, 28, 8, 1.2, hold_penetration=0.002, contact_k=30000, contact_c=55),
    ]
    results = {case.name: simulate(case) for case in cases}

    with (DATA / "contact_response.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["t", "f1", "f2", "f3"])
        for idx in range(0, results["rigid"]["time"].size, 5):
            writer.writerow(
                [
                    f"{results['rigid']['time'][idx]:.7f}",
                    f"{results['rigid']['force'][idx]:.7f}",
                    f"{results['single_axis']['force'][idx]:.7f}",
                    f"{results['proposed']['force'][idx]:.7f}",
                ]
            )

    summary = []
    for case in cases:
        result = results[case.name]
        summary.append(
            {
                "case": case.name,
                "parameters": case.__dict__,
                "metrics": {
                    key: result[key]
                    for key in (
                        "first_contact",
                        "peak_force",
                        "steady_force",
                        "ripple",
                        "settle_time",
                        "max_abs_lateral",
                        "max_abs_tilt",
                        "slip_fraction",
                    )
                },
            }
        )

    sweep = []
    for speed in (0.08, 0.12, 0.16):
        for k in (900.0, 1200.0, 1500.0, 1800.0):
            result = simulate(
                Case(
                    f"sweep_{speed}_{k}",
                    0.8,
                    k,
                    35.0,
                    1800.0,
                    28.0,
                    8.0,
                    1.2,
                    contact_k=30000,
                    contact_c=55,
                    speed=speed,
                )
            )
            sweep.append(
                {
                    "speed": speed,
                    "normal_k": k,
                    "peak_force": result["peak_force"],
                    "settle_time": result["settle_time"],
                }
            )

    (Path(__file__).resolve().parent / "simulation_results.json").write_text(
        json.dumps({"cases": summary, "sweep": sweep}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    for row in summary:
        print(row["case"], row["metrics"])


if __name__ == "__main__":
    main()
