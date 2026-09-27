"""Locked H2 synthetic evaluation of multi-centroid beam centerline fitting."""

from __future__ import annotations

import json
import sys
import argparse
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "src"))
from beam_line import hough_longest_line, line_residuals, projection_multicentroid, wrap_pi  # noqa: E402


def synthetic_beam(rng: np.random.Generator, noise_sigma: float, height: int = 480, width: int = 640):
    theta = rng.uniform(-1.2, 1.2)
    rho = rng.uniform(0.30 * min(height, width), 0.72 * min(height, width))
    normal = np.array([np.cos(theta), np.sin(theta)])
    direction = np.array([-normal[1], normal[0]])
    yy, xx = np.mgrid[:height, :width]
    points = np.dstack([xx, yy])
    signed_distance = points @ normal - rho
    longitudinal = (points - np.array([width / 2, height / 2])) @ direction
    finite = np.abs(longitudinal) < 0.38 * min(height, width)
    amplitude = 120.0 * (0.75 + 0.25 * np.cos(longitudinal / 42.0))
    beam = amplitude * np.exp(-(signed_distance**2) / (2 * 4.0**2)) * finite
    background = 28.0 + 0.025 * xx + 0.015 * yy + cv2.GaussianBlur(rng.normal(0, 9, (height, width)), (0, 0), 35)
    image = background + beam + rng.normal(0, noise_sigma, (height, width))
    return np.clip(image, 0, 255).astype(np.uint8), theta, rho


def error(theta: float, rho: float, theta_true: float, rho_true: float) -> tuple[float, float]:
    dtheta = wrap_pi(theta - theta_true)
    # line-normal sign can create a mirrored rho representation after wrapping.
    if abs(dtheta) > np.pi / 2 - 1e-6:
        dtheta = wrap_pi(theta + np.pi - theta_true)
    return abs(np.degrees(dtheta)), abs(rho - rho_true)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "results")
    parser.add_argument("--candidate-sigma", type=float, default=0.0)
    args = parser.parse_args()
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20260828)
    rows = []
    examples = []
    for noise_sigma in [4, 8, 16, 28, 40]:
        for trial in range(40):
            image, theta_true, rho_true = synthetic_beam(rng, noise_sigma)
            proposal = projection_multicentroid(
                image,
                percentile=98.8,
                bins=28,
                bootstrap_draws=100,
                candidate_sigma=args.candidate_sigma,
            )
            baseline = hough_longest_line(image)
            row = {"noise_sigma": noise_sigma, "trial": trial}
            if proposal is not None:
                row["proposal_angle_error_deg"], row["proposal_offset_error_px"] = error(
                    proposal.theta, proposal.rho, theta_true, rho_true
                )
                row["proposal_sigma_theta_deg"] = float(np.degrees(np.sqrt(proposal.covariance[0, 0])))
                row["proposal_centroids"] = int(len(proposal.points_xy))
                if noise_sigma == 16 and trial == 0:
                    visual = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
                    for point in proposal.points_xy.astype(int):
                        cv2.circle(visual, tuple(point), 2, (0, 255, 255), -1)
                    cv2.imwrite(str(output / "example_multicentroid.png"), visual)
            else:
                row["proposal_angle_error_deg"] = None
                row["proposal_offset_error_px"] = None
                row["proposal_sigma_theta_deg"] = None
                row["proposal_centroids"] = 0
            if baseline is not None:
                row["hough_angle_error_deg"], row["hough_offset_error_px"] = error(
                    baseline[0], baseline[1], theta_true, rho_true
                )
            else:
                row["hough_angle_error_deg"] = None
                row["hough_offset_error_px"] = None
            rows.append(row)

    (output / "metrics.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    summary = []
    for noise_sigma in [4, 8, 16, 28, 40]:
        group = [row for row in rows if row["noise_sigma"] == noise_sigma]
        def median(field):
            values = [row[field] for row in group if row[field] is not None]
            return float(np.median(values)) if values else None
        summary.append(
            {
                "noise_sigma": noise_sigma,
                "proposal_detect_rate": float(np.mean([row["proposal_angle_error_deg"] is not None for row in group])),
                "hough_detect_rate": float(np.mean([row["hough_angle_error_deg"] is not None for row in group])),
                "proposal_median_angle_error_deg": median("proposal_angle_error_deg"),
                "hough_median_angle_error_deg": median("hough_angle_error_deg"),
                "proposal_median_sigma_theta_deg": median("proposal_sigma_theta_deg"),
            }
        )
    (output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    fig, ax = plt.subplots(figsize=(7, 4))
    x = [row["noise_sigma"] for row in summary]
    ax.plot(x, [row["proposal_median_angle_error_deg"] for row in summary], "o-", label="multi-centroid")
    ax.plot(x, [row["hough_median_angle_error_deg"] for row in summary], "s--", label="Hough baseline")
    ax.set(xlabel="Additive noise sigma (DN)", ylabel="Median line-angle error (deg)", title="H2 synthetic centerline extraction")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output / "angle_error_vs_noise.png", dpi=180)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
