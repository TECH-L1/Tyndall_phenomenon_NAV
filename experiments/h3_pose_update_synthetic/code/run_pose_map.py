"""Locked H3 synthetic MAP pose update using surveyed stereo beam-line factors."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation


def wrap_pi(angle: float) -> float:
    return (angle + np.pi / 2) % np.pi - np.pi / 2


def canonical(theta: float, rho: float) -> tuple[float, float]:
    if rho < 0:
        theta += np.pi
        rho = -rho
    return wrap_pi(theta), rho


def line_measurement(K: np.ndarray, p_world: np.ndarray, r_cw: np.ndarray, line: tuple[np.ndarray, np.ndarray]) -> tuple[float, float]:
    """Project a world Pluecker line to canonical image-line theta/rho."""
    p_line, direction = line
    direction = direction / np.linalg.norm(direction)
    moment_world = np.cross(p_line, direction)
    t_cw = -r_cw @ p_world
    moment_camera = r_cw @ moment_world + np.cross(t_cw, r_cw @ direction)
    image_line = np.linalg.inv(K).T @ moment_camera
    image_line /= np.hypot(image_line[0], image_line[1])
    return canonical(float(np.arctan2(image_line[1], image_line[0])), float(-image_line[2]))


def pose_error(p_est: np.ndarray, r_est: np.ndarray, p_true: np.ndarray, r_true: np.ndarray) -> tuple[float, float]:
    position = float(np.linalg.norm(p_est - p_true))
    relative = r_est @ r_true.T
    attitude = float(np.degrees(np.linalg.norm(Rotation.from_matrix(relative).as_rotvec())))
    return position, attitude


def optimize_case(
    rng: np.random.Generator,
    beam_count: int,
    K: np.ndarray,
    lines: list[tuple[np.ndarray, np.ndarray]],
    p_true: np.ndarray,
    r_true: np.ndarray,
) -> tuple[float, float, float, float, float]:
    baseline = 0.12
    sigma_theta = np.radians(0.35)
    sigma_rho = 1.0
    sigma_position = 0.45
    sigma_attitude = np.radians(7.0)

    p_prior = p_true + rng.normal(0, sigma_position, 3)
    r_prior = Rotation.from_rotvec(rng.normal(0, sigma_attitude, 3)).as_matrix() @ r_true

    measurements = []
    for line in lines[:beam_count]:
        for offset_camera in [np.zeros(3), np.array([baseline, 0.0, 0.0])]:
            p_camera = p_true + r_true.T @ offset_camera
            theta, rho = line_measurement(K, p_camera, r_true, line)
            measurements.append((offset_camera, line, theta + rng.normal(0, sigma_theta), rho + rng.normal(0, sigma_rho)))

    def residual(delta: np.ndarray) -> np.ndarray:
        p_est = p_prior + delta[:3]
        r_est = Rotation.from_rotvec(delta[3:]).as_matrix() @ r_prior
        result = [*(delta[:3] / sigma_position), *(delta[3:] / sigma_attitude)]
        for offset_camera, line, theta_obs, rho_obs in measurements:
            p_camera = p_est + r_est.T @ offset_camera
            theta_pred, rho_pred = line_measurement(K, p_camera, r_est, line)
            result.extend([wrap_pi(theta_pred - theta_obs) / sigma_theta, (rho_pred - rho_obs) / sigma_rho])
        return np.asarray(result)

    solved = least_squares(residual, np.zeros(6), method="trf", max_nfev=120)
    p_est = p_prior + solved.x[:3]
    r_est = Rotation.from_rotvec(solved.x[3:]).as_matrix() @ r_prior
    prior_position, prior_attitude = pose_error(p_prior, r_prior, p_true, r_true)
    post_position, post_attitude = pose_error(p_est, r_est, p_true, r_true)
    residual_vector = residual(solved.x)[6:]
    nis_per_dof = float(np.mean(residual_vector**2)) if len(residual_vector) else np.nan
    return prior_position, prior_attitude, post_position, post_attitude, nis_per_dof


def main() -> None:
    output = Path(__file__).resolve().parents[1] / "results"
    output.mkdir(parents=True, exist_ok=True)
    K = np.array([[520.0, 0.0, 320.0], [0.0, 520.0, 240.0], [0.0, 0.0, 1.0]])
    lines = [
        (np.array([-0.9, -0.4, 4.5]), np.array([0.9, 0.25, 0.2])),
        (np.array([0.7, -0.7, 5.0]), np.array([-0.2, 0.85, 0.3])),
    ]
    p_true = np.array([0.1, -0.2, 0.0])
    r_true = Rotation.from_euler("zyx", [8.0, -2.0, 1.0], degrees=True).as_matrix()
    rng = np.random.default_rng(20260828)

    rows = []
    for beam_count in [1, 2]:
        for trial in range(200):
            values = optimize_case(rng, beam_count, K, lines, p_true, r_true)
            rows.append(
                {
                    "beam_count": beam_count,
                    "trial": trial,
                    "prior_position_m": values[0],
                    "prior_attitude_deg": values[1],
                    "post_position_m": values[2],
                    "post_attitude_deg": values[3],
                    "line_nis_per_dof": values[4],
                }
            )
    (output / "metrics.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    summary = []
    for beam_count in [1, 2]:
        group = [row for row in rows if row["beam_count"] == beam_count]
        summary.append(
            {
                "beam_count": beam_count,
                "prior_median_position_m": float(np.median([row["prior_position_m"] for row in group])),
                "post_median_position_m": float(np.median([row["post_position_m"] for row in group])),
                "prior_median_attitude_deg": float(np.median([row["prior_attitude_deg"] for row in group])),
                "post_median_attitude_deg": float(np.median([row["post_attitude_deg"] for row in group])),
                "median_line_nis_per_dof": float(np.median([row["line_nis_per_dof"] for row in group])),
            }
        )
    (output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    labels = ["1 beam", "2 beams"]
    x = np.arange(len(labels))
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.8))
    for axis, prior_key, post_key, ylabel in [
        (axes[0], "prior_median_position_m", "post_median_position_m", "Median position error (m)"),
        (axes[1], "prior_median_attitude_deg", "post_median_attitude_deg", "Median attitude error (deg)"),
    ]:
        axis.bar(x - 0.18, [row[prior_key] for row in summary], 0.36, label="IMU prior")
        axis.bar(x + 0.18, [row[post_key] for row in summary], 0.36, label="prior + beam lines")
        axis.set_xticks(x, labels)
        axis.set_ylabel(ylabel)
        axis.grid(axis="y", alpha=0.25)
    axes[0].legend()
    fig.suptitle("H3 synthetic covariance-aware stereo beam-line pose update")
    fig.tight_layout()
    fig.savefig(output / "pose_error_summary.png", dpi=180)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
