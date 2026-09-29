"""H5 synthetic point-source P3P/PnP pose feasibility (pre-registered in ../protocol.md).

Demonstrates the track's core claim -- full 6-DOF per-frame pose recovery from
>=3 non-collinear surveyed light sources, compared against an IMU-only
(texture-lost) prior -- using synthetic projections, before any real OAK-D
capture. Source layout is inspired by capture_plan.md's src_01..04 but is not
a literal reproduction of the real room.
"""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation


def pose_error(p_est: np.ndarray, r_est: np.ndarray, p_true: np.ndarray, r_true: np.ndarray) -> tuple[float, float]:
    position = float(np.linalg.norm(p_est - p_true))
    relative = r_est @ r_true.T
    attitude = float(np.degrees(np.linalg.norm(Rotation.from_matrix(relative).as_rotvec())))
    return position, attitude


def project(world_pts: np.ndarray, K: np.ndarray, r_true: np.ndarray, p_true: np.ndarray) -> np.ndarray:
    cam_pts = (r_true @ (world_pts - p_true).T).T
    pixels = (K @ cam_pts.T).T
    return pixels[:, :2] / pixels[:, 2:3]


def solve_p3p_4pt(world_pts: np.ndarray, pixel_pts: np.ndarray, K: np.ndarray):
    ok, rvec, tvec = cv2.solvePnP(world_pts, pixel_pts, K, None, flags=cv2.SOLVEPNP_P3P)
    if not ok:
        return None
    r_est, _ = cv2.Rodrigues(rvec)
    t_est = tvec.flatten()
    return r_est, -r_est.T @ t_est


def solve_epnp_ransac(world_pts: np.ndarray, pixel_pts: np.ndarray, K: np.ndarray):
    ok, rvec, tvec, _ = cv2.solvePnPRansac(
        world_pts,
        pixel_pts,
        K,
        None,
        flags=cv2.SOLVEPNP_EPNP,
        reprojectionError=2.0,
        confidence=0.999,
        iterationsCount=200,
    )
    if not ok:
        return None
    r_est, _ = cv2.Rodrigues(rvec)
    t_est = tvec.flatten()
    return r_est, -r_est.T @ t_est


def rigid_transform(world_pts: np.ndarray, camera_pts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Kabsch alignment: find R, t such that camera_pts[i] ~= R @ world_pts[i] + t."""
    centroid_w = world_pts.mean(axis=0)
    centroid_c = camera_pts.mean(axis=0)
    ww = world_pts - centroid_w
    cc = camera_pts - centroid_c
    h = ww.T @ cc
    u, _, vt = np.linalg.svd(h)
    d = np.sign(np.linalg.det(vt.T @ u.T))
    r = vt.T @ np.diag([1.0, 1.0, d]) @ u.T
    t = centroid_c - r @ centroid_w
    return r, t


def solve_p3p_3pt_all(world_pts: np.ndarray, pixel_pts: np.ndarray, K: np.ndarray, rng: np.random.Generator, n_restarts: int = 80) -> list:
    """Exactly 3 points: cv2's P3P flags always require 4 (internally disambiguated), so this
    solves the raw cosine-law system from protocol.md directly -- the un-disambiguated P3P
    ambiguity (up to 4 real positive-distance solutions) -- via multi-start least squares
    instead of the closed-form quartic, to avoid a hand-derived-polynomial bug under time
    pressure. Each surviving root is lifted to a camera pose via Kabsch alignment.
    """
    k_inv = np.linalg.inv(K)

    def bearing(pixel: np.ndarray) -> np.ndarray:
        v = k_inv @ np.array([pixel[0], pixel[1], 1.0])
        return v / np.linalg.norm(v)

    f = np.array([bearing(pixel_pts[i]) for i in range(3)])
    d12 = np.linalg.norm(world_pts[0] - world_pts[1])
    d13 = np.linalg.norm(world_pts[0] - world_pts[2])
    d23 = np.linalg.norm(world_pts[1] - world_pts[2])
    cos12, cos13, cos23 = f[0] @ f[1], f[0] @ f[2], f[1] @ f[2]

    def residual(x: np.ndarray) -> np.ndarray:
        x1, x2, x3 = x
        return np.array(
            [
                d12**2 - (x1**2 + x2**2 - 2 * x1 * x2 * cos12),
                d13**2 - (x1**2 + x3**2 - 2 * x1 * x3 * cos13),
                d23**2 - (x2**2 + x3**2 - 2 * x2 * x3 * cos23),
            ]
        )

    scale = max(d12, d13, d23)
    roots: list[np.ndarray] = []
    for _ in range(n_restarts):
        x0 = rng.uniform(0.2, 3.0, 3) * scale
        sol = least_squares(residual, x0, method="lm", xtol=1e-14, ftol=1e-14, max_nfev=2000)
        if not (sol.success and np.max(np.abs(sol.fun)) < 1e-6 and np.all(sol.x > 0)):
            continue
        if not any(np.allclose(sol.x, existing, rtol=1e-3, atol=1e-4) for existing in roots):
            roots.append(sol.x)

    candidates = []
    for x1, x2, x3 in roots:
        camera_pts = np.array([x1 * f[0], x2 * f[1], x3 * f[2]])
        r_est, t_est = rigid_transform(world_pts, camera_pts)
        candidates.append((r_est, -r_est.T @ t_est))
    return candidates


def main() -> None:
    output = Path(__file__).resolve().parents[1] / "results"
    output.mkdir(parents=True, exist_ok=True)

    K = np.array([[520.0, 0.0, 320.0], [0.0, 520.0, 240.0], [0.0, 0.0, 1.0]])

    # Non-collinear, non-coplanar layout inspired by capture_plan.md's src_01..04
    # (near-left / near-right / far-center / mid-depth-different-height).
    # Coordinates are in the camera-nominal frame (X right, Y down, Z depth),
    # matching h3_pose_update_synthetic's convention.
    world_pts_all = np.array(
        [
            [-0.60, 0.30, 1.5],  # src_01 red, near-left
            [0.80, 0.25, 1.5],  # src_02 green, near-right
            [0.05, 0.20, 3.0],  # src_03 blue, far-center
            [0.20, -0.35, 2.2],  # src_04 white, mid-depth, different height
        ]
    )

    p_true = np.array([0.05, -0.05, 0.0])
    r_true = Rotation.from_euler("zyx", [6.0, -3.0, 2.0], degrees=True).as_matrix()

    sigma_pixel = 1.0  # source blob sub-pixel centroid noise (px)
    sigma_position = 0.45  # IMU-only (texture-lost) prior drift -- same scale as h3
    sigma_attitude = np.radians(7.0)

    rng = np.random.default_rng(20261001)
    n_trials = 200

    rows = []
    for source_count in [4, 3, 2]:
        world_pts = world_pts_all[:source_count]
        true_pixels = project(world_pts, K, r_true, p_true)

        for trial in range(n_trials):
            p_prior = p_true + rng.normal(0, sigma_position, 3)
            r_prior = Rotation.from_rotvec(rng.normal(0, sigma_attitude, 3)).as_matrix() @ r_true
            prior_position, prior_attitude = pose_error(p_prior, r_prior, p_true, r_true)

            noisy_pixels = (true_pixels + rng.normal(0, sigma_pixel, true_pixels.shape)).astype(np.float64)

            row = {
                "source_count": source_count,
                "trial": trial,
                "prior_position_m": prior_position,
                "prior_attitude_deg": prior_attitude,
            }

            if source_count == 4:
                p3p = solve_p3p_4pt(world_pts, noisy_pixels, K)
                epnp = solve_epnp_ransac(world_pts, noisy_pixels, K)
                row["solved"] = p3p is not None
                if p3p is not None:
                    row["post_position_m"], row["post_attitude_deg"] = pose_error(p3p[1], p3p[0], p_true, r_true)
                if epnp is not None:
                    row["epnp_position_m"], row["epnp_attitude_deg"] = pose_error(epnp[1], epnp[0], p_true, r_true)

            elif source_count == 3:
                candidates = solve_p3p_3pt_all(world_pts, noisy_pixels, K, rng)
                row["n_candidates"] = len(candidates)
                row["solved"] = len(candidates) > 0
                if candidates:
                    errs = [pose_error(p, r, p_true, r_true) for r, p in candidates]
                    row["oracle_position_m"], row["oracle_attitude_deg"] = min(errs, key=lambda e: e[0])
                    row["worst_position_m"], row["worst_attitude_deg"] = max(errs, key=lambda e: e[0])

            else:  # source_count == 2 -- PnP undefined, protocol's expected fallback boundary
                row["solved"] = False

            rows.append(row)

    (output / "metrics.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")

    summary = []
    for source_count in [4, 3, 2]:
        group = [row for row in rows if row["source_count"] == source_count]
        entry = {
            "source_count": source_count,
            "prior_median_position_m": float(np.median([row["prior_position_m"] for row in group])),
            "prior_median_attitude_deg": float(np.median([row["prior_attitude_deg"] for row in group])),
        }
        solved = [row for row in group if row["solved"]]
        entry["solved_fraction"] = len(solved) / len(group)
        if source_count == 4:
            entry["p3p_median_position_m"] = float(np.median([row["post_position_m"] for row in solved]))
            entry["p3p_median_attitude_deg"] = float(np.median([row["post_attitude_deg"] for row in solved]))
            epnp_rows = [row for row in group if "epnp_position_m" in row]
            entry["epnp_median_position_m"] = float(np.median([row["epnp_position_m"] for row in epnp_rows]))
            entry["epnp_median_attitude_deg"] = float(np.median([row["epnp_attitude_deg"] for row in epnp_rows]))
        elif source_count == 3:
            entry["median_n_candidates"] = float(np.median([row["n_candidates"] for row in solved]))
            entry["oracle_median_position_m"] = float(np.median([row["oracle_position_m"] for row in solved]))
            entry["oracle_median_attitude_deg"] = float(np.median([row["oracle_attitude_deg"] for row in solved]))
            entry["worst_median_position_m"] = float(np.median([row["worst_position_m"] for row in solved]))
            entry["worst_median_attitude_deg"] = float(np.median([row["worst_attitude_deg"] for row in solved]))
        summary.append(entry)

    (output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    labels = ["4 sources\n(P3P, disambiguated)", "3 sources\n(oracle-disambiguated)", "2 sources\n(no PnP)"]
    prior_pos = [row["prior_median_position_m"] for row in summary]
    prior_att = [row["prior_median_attitude_deg"] for row in summary]
    post_pos = [summary[0]["p3p_median_position_m"], summary[1]["oracle_median_position_m"], summary[2]["prior_median_position_m"]]
    post_att = [summary[0]["p3p_median_attitude_deg"], summary[1]["oracle_median_attitude_deg"], summary[2]["prior_median_attitude_deg"]]

    x = np.arange(len(labels))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for axis, prior_vals, post_vals, ylabel in [
        (axes[0], prior_pos, post_pos, "Median position error (m)"),
        (axes[1], prior_att, post_att, "Median attitude error (deg)"),
    ]:
        axis.bar(x - 0.18, prior_vals, 0.36, label="IMU-only prior (texture lost)")
        axis.bar(x + 0.18, post_vals, 0.36, label="point-source PnP")
        axis.set_xticks(x, labels, fontsize=8)
        axis.set_ylabel(ylabel)
        axis.grid(axis="y", alpha=0.25)
    axes[0].legend(fontsize=8)
    fig.suptitle("H5 synthetic point-source PnP pose vs. IMU-only prior")
    fig.tight_layout()
    fig.savefig(output / "pose_error_summary.png", dpi=180)

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
