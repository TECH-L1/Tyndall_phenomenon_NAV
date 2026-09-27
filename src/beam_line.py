"""Geometry and projection-distribution front-end for volumetric beam lines."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass
class LineEstimate:
    theta: float
    rho: float
    covariance: np.ndarray
    points_xy: np.ndarray
    weights: np.ndarray

    @property
    def homogeneous(self) -> np.ndarray:
        return np.array([np.cos(self.theta), np.sin(self.theta), -self.rho])


def wrap_pi(angle: float) -> float:
    """Wrap an unoriented image-line normal angle to [-pi/2, pi/2)."""
    return (angle + np.pi / 2) % np.pi - np.pi / 2


def canonical_theta_rho(theta: float, rho: float) -> tuple[float, float]:
    if rho < 0:
        theta += np.pi
        rho = -rho
    return wrap_pi(theta), float(rho)


def weighted_line(points_xy: np.ndarray, weights: np.ndarray) -> tuple[float, float]:
    """Weighted total-least-squares fit of a 2D line in normal form."""
    weights = np.asarray(weights, dtype=float)
    weights = np.maximum(weights, 1e-12)
    points_xy = np.asarray(points_xy, dtype=float)
    mean = np.average(points_xy, axis=0, weights=weights)
    centered = points_xy - mean
    scatter = (centered * weights[:, None]).T @ centered / weights.sum()
    values, vectors = np.linalg.eigh(scatter)
    normal = vectors[:, np.argmin(values)]
    theta = float(np.arctan2(normal[1], normal[0]))
    rho = float(normal @ mean)
    return canonical_theta_rho(theta, rho)


def line_residuals(points_xy: np.ndarray, theta: float, rho: float) -> np.ndarray:
    normal = np.array([np.cos(theta), np.sin(theta)])
    return np.asarray(points_xy) @ normal - rho


def bootstrap_covariance(
    points_xy: np.ndarray,
    weights: np.ndarray,
    theta: float,
    rho: float,
    draws: int = 200,
    seed: int = 0,
) -> np.ndarray:
    """Estimate theta/rho covariance, retaining only the line-level measurement."""
    if len(points_xy) < 3:
        return np.diag([np.inf, np.inf])
    rng = np.random.default_rng(seed)
    probabilities = weights / np.sum(weights)
    samples = []
    for _ in range(draws):
        indices = rng.choice(len(points_xy), size=len(points_xy), replace=True, p=probabilities)
        theta_i, rho_i = weighted_line(points_xy[indices], weights[indices])
        # Align the unoriented normal to the reference before taking differences.
        dtheta = wrap_pi(theta_i - theta)
        samples.append([dtheta, rho_i - rho])
    covariance = np.cov(np.asarray(samples).T)
    return covariance + np.diag([1e-10, 1e-8])


def projection_multicentroid(
    gray: np.ndarray,
    percentile: float = 98.5,
    bins: int = 24,
    min_points_per_bin: int = 8,
    bootstrap_draws: int = 200,
    candidate_sigma: float = 0.0,
) -> LineEstimate | None:
    """Estimate a beam centerline from transverse intensity projections.

    A ridge candidate is initially selected by a high percentile only to obtain an axis. The
    returned fit uses multiple brightness-weighted transverse centroids and produces one
    correlated line-level covariance, not one factor per centroid.
    """
    image = np.asarray(gray, dtype=np.float64)
    if image.ndim != 2 or image.size == 0:
        raise ValueError("gray must be a non-empty 2D image")
    background = cv2.GaussianBlur(image, (0, 0), 15.0)
    highpass = np.clip(image - background, 0.0, None)
    candidate_image = (
        cv2.GaussianBlur(highpass, (0, 0), candidate_sigma) if candidate_sigma > 0 else highpass
    )
    threshold = np.percentile(candidate_image, percentile)
    ys, xs = np.nonzero(candidate_image >= threshold)
    if len(xs) < max(30, bins * min_points_per_bin):
        return None

    candidate_xy = np.column_stack([xs, ys]).astype(float)
    candidate_w = candidate_image[ys, xs] + 1e-6
    center = np.average(candidate_xy, axis=0, weights=candidate_w)
    centered = candidate_xy - center
    _, vectors = np.linalg.eigh((centered * candidate_w[:, None]).T @ centered)
    axis = vectors[:, -1]
    normal = np.array([-axis[1], axis[0]])
    s = centered @ axis
    n = centered @ normal
    lo, hi = np.quantile(s, [0.05, 0.95])
    if hi - lo < 20:
        return None

    centroid_points, centroid_weights = [], []
    edges = np.linspace(lo, hi, bins + 1)
    for start, end in zip(edges[:-1], edges[1:]):
        use = (s >= start) & (s < end)
        if np.count_nonzero(use) < min_points_per_bin:
            continue
        local_n = n[use]
        local_w = candidate_w[use]
        mu = float(np.average(local_n, weights=local_w))
        spread = float(np.average((local_n - mu) ** 2, weights=local_w))
        effective_n = float((local_w.sum() ** 2) / np.sum(local_w**2))
        variance_mu = max(spread / max(effective_n, 1.0), 0.04)
        s_mid = float(np.average(s[use], weights=local_w))
        centroid_points.append(center + axis * s_mid + normal * mu)
        centroid_weights.append(1.0 / variance_mu)

    if len(centroid_points) < 3:
        return None
    points_xy = np.asarray(centroid_points)
    weights = np.asarray(centroid_weights)
    theta, rho = weighted_line(points_xy, weights)
    covariance = bootstrap_covariance(points_xy, weights, theta, rho, draws=bootstrap_draws)
    return LineEstimate(theta, rho, covariance, points_xy, weights)


def hough_longest_line(gray: np.ndarray) -> tuple[float, float] | None:
    """Threshold/Hough baseline returning the longest detected segment as a line."""
    scaled = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    edges = cv2.Canny(scaled, 50, 150, apertureSize=3)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=40, minLineLength=30, maxLineGap=8)
    if lines is None:
        return None
    best = max(lines[:, 0, :], key=lambda item: float(np.hypot(item[2] - item[0], item[3] - item[1])))
    p0, p1 = np.asarray(best[:2], dtype=float), np.asarray(best[2:], dtype=float)
    direction = p1 - p0
    if np.linalg.norm(direction) < 1e-9:
        return None
    normal = np.array([-direction[1], direction[0]]) / np.linalg.norm(direction)
    return canonical_theta_rho(float(np.arctan2(normal[1], normal[0])), float(normal @ p0))
