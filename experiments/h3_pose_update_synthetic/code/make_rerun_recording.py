"""Create a time-resolved Rerun recording of the synthetic beam-line pose update."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import rerun as rr
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "src"))
from beam_geometry import line_innovation, line_to_theta_rho, project_world_line, world_line_from_endpoints  # noqa: E402


def solve_pose(rng, lines, K, p_true, r_true):
    baseline, sigma_theta, sigma_rho = 0.12, np.radians(0.35), 1.0
    sigma_p, sigma_r = 0.45, np.radians(7.0)
    p_prior = p_true + rng.normal(0, sigma_p, 3)
    r_prior = Rotation.from_rotvec(rng.normal(0, sigma_r, 3)).as_matrix() @ r_true
    observations = []
    for line in lines:
        for offset in [np.zeros(3), np.array([baseline, 0.0, 0.0])]:
            p_camera = p_true + r_true.T @ offset
            z = line_to_theta_rho(project_world_line(line, K, r_true, p_camera))
            z += [rng.normal(0, sigma_theta), rng.normal(0, sigma_rho)]
            observations.append((offset, line, z))

    def residual(delta):
        p = p_prior + delta[:3]
        r = Rotation.from_rotvec(delta[3:]).as_matrix() @ r_prior
        values = [*(delta[:3] / sigma_p), *(delta[3:] / sigma_r)]
        for offset, line, z in observations:
            p_camera = p + r.T @ offset
            innovation = line_innovation(z, project_world_line(line, K, r, p_camera))
            values.extend([innovation[0] / sigma_theta, innovation[1] / sigma_rho])
        return np.asarray(values)

    solution = least_squares(residual, np.zeros(6), max_nfev=120)
    p_post = p_prior + solution.x[:3]
    r_post = Rotation.from_rotvec(solution.x[3:]).as_matrix() @ r_prior
    return p_prior, r_prior, p_post, r_post, residual(solution.x)[6:]


def log_pose(path, position, rotation, color):
    rr.log(path, rr.Transform3D(translation=position, mat3x3=rotation))
    rr.log(f"{path}/marker", rr.Points3D([position], radii=0.06, colors=[color]))
    rr.log(
        f"{path}/axes",
        rr.Arrows3D(
            origins=np.repeat(position[None, :], 3, axis=0),
            vectors=(rotation.T * 0.25),
            colors=[[255, 80, 80], [80, 255, 80], [80, 120, 255]],
        ),
    )


def main():
    output = Path(__file__).resolve().parents[1] / "results" / "beam_pose_update_demo.rrd"
    output.parent.mkdir(parents=True, exist_ok=True)
    rr.init("scattering_beam_pose_update", spawn=False)
    rr.save(output)

    K = np.array([[520.0, 0.0, 320.0], [0.0, 520.0, 240.0], [0.0, 0.0, 1.0]])
    endpoints = [
        (np.array([-0.9, -0.4, 4.5]), np.array([1.8, 0.35, 5.1])),
        (np.array([0.7, -0.7, 5.0]), np.array([0.1, 1.5, 5.6])),
    ]
    lines = [world_line_from_endpoints(source, target) for source, target in endpoints]
    colors = [[255, 160, 0], [70, 210, 255]]
    for index, (source, target) in enumerate(endpoints):
        rr.log(f"world/beams/beam_{index + 1}", rr.LineStrips3D([[source, target]], colors=[colors[index]], radii=0.02), static=True)
        rr.log(f"world/beams/beam_{index + 1}/source", rr.Points3D([source], radii=0.08, colors=[colors[index]]), static=True)

    rng = np.random.default_rng(20260828)
    trace_true, trace_prior, trace_post = [], [], []
    for frame in range(60):
        time_s = frame * 0.1
        rr.set_time("time", duration=time_s)
        p_true = np.array([-0.35 + 0.014 * frame, -0.35 + 0.12 * np.sin(0.13 * frame), 0.02])
        r_true = Rotation.from_euler("zyx", [6 + 0.25 * frame, -2.0, 1.0], degrees=True).as_matrix()
        p_prior, r_prior, p_post, r_post, line_residual = solve_pose(rng, lines, K, p_true, r_true)
        trace_true.append(p_true)
        trace_prior.append(p_prior)
        trace_post.append(p_post)
        rr.log("world/trajectory/ground_truth", rr.LineStrips3D([trace_true], colors=[[80, 255, 130]], radii=0.01))
        rr.log("world/trajectory/imu_prior", rr.LineStrips3D([trace_prior], colors=[[255, 90, 90]], radii=0.01))
        rr.log("world/trajectory/beam_corrected", rr.LineStrips3D([trace_post], colors=[[80, 150, 255]], radii=0.015))
        log_pose("world/current/ground_truth", p_true, r_true, [80, 255, 130])
        log_pose("world/current/imu_prior", p_prior, r_prior, [255, 90, 90])
        log_pose("world/current/beam_corrected", p_post, r_post, [80, 150, 255])
        rr.log("metrics/position_error_imu_prior_m", rr.Scalars([float(np.linalg.norm(p_prior - p_true))]))
        rr.log("metrics/position_error_beam_corrected_m", rr.Scalars([float(np.linalg.norm(p_post - p_true))]))
        rr.log("metrics/line_nis_per_dof", rr.Scalars([float(np.mean(line_residual**2))]))
    print(output)


if __name__ == "__main__":
    main()
