"""Back-end geometry for surveyed volumetric beam-line observations.

The functions here deliberately operate on one *line-level* measurement per camera/frame.
They do not insert the correlated front-end centroids separately into a state estimator.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class PlueckerLine:
    direction: np.ndarray  # unit 3-vector
    moment: np.ndarray  # point x direction


def world_line_from_endpoints(source_w: np.ndarray, target_w: np.ndarray) -> PlueckerLine:
    source_w = np.asarray(source_w, dtype=float)
    direction = np.asarray(target_w, dtype=float) - source_w
    direction /= np.linalg.norm(direction)
    return PlueckerLine(direction=direction, moment=np.cross(source_w, direction))


def project_world_line(
    line_w: PlueckerLine,
    K: np.ndarray,
    R_cw: np.ndarray,
    p_wc: np.ndarray,
) -> np.ndarray:
    """Return a unit-normal homogeneous image line from world line and camera pose.

    Pose convention: p_C = R_CW (p_W - p_WC).
    """
    R_cw, p_wc, K = np.asarray(R_cw), np.asarray(p_wc), np.asarray(K)
    t_cw = -R_cw @ p_wc
    direction_c = R_cw @ line_w.direction
    moment_c = R_cw @ line_w.moment + np.cross(t_cw, direction_c)
    image_line = np.linalg.solve(K.T, moment_c)
    image_line /= np.hypot(image_line[0], image_line[1])
    return image_line


def line_to_theta_rho(image_line: np.ndarray) -> np.ndarray:
    a, b, c = np.asarray(image_line, dtype=float)
    norm = np.hypot(a, b)
    a, b, c = a / norm, b / norm, c / norm
    theta, rho = np.arctan2(b, a), -c
    if rho < 0:
        theta += np.pi
        rho = -rho
    theta = (theta + np.pi / 2) % np.pi - np.pi / 2
    return np.array([theta, rho])


def wrap_line_angle(angle: float) -> float:
    return (angle + np.pi / 2) % np.pi - np.pi / 2


def line_innovation(observed_theta_rho: np.ndarray, predicted_image_line: np.ndarray) -> np.ndarray:
    """Return [angle, signed-normal-offset] residual in canonical line coordinates."""
    predicted = line_to_theta_rho(predicted_image_line)
    observed = np.asarray(observed_theta_rho, dtype=float)
    return np.array([wrap_line_angle(observed[0] - predicted[0]), observed[1] - predicted[1]])
