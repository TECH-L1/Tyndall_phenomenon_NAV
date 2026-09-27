"""Gate 0 acceptance check: verify stereo rectification quality from static features.

Fits a single global affine (right -> left) from ORB matches on STATIC scene
content (an optional region, e.g. a light source or moving subject, can be
excluded) and reports whether the residual is consistent with a properly
rectified pair. See experiments/h4_point_source_pnp_feasibility/protocol.md
Part A.3 and research-log.md #7 for why this check exists: a ~25 px vertical
offset and ~2.7% horizontal scale mismatch were found on tae1_0.db3, fully
explaining what first looked like light-source disparity.

Pass condition (protocol.md A.3): median vertical residual < 1 px and
horizontal scale within 0.5% of 1.0.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np


def fit_static_affine(
    left_gray: np.ndarray,
    right_gray: np.ndarray,
    exclude_box: tuple[int, int, int, int] | None = None,
    max_distance: float = 35.0,
    ransac_thresh_px: float = 2.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (affine right->left, matched left pts, matched right pts) used in the fit."""
    orb = cv2.ORB_create(4000)
    kp1, des1 = orb.detectAndCompute(left_gray, None)
    kp2, des2 = orb.detectAndCompute(right_gray, None)
    if des1 is None or des2 is None:
        raise RuntimeError("No ORB features found in one or both images")

    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    matches = sorted(bf.match(des1, des2), key=lambda m: m.distance)

    pts_l, pts_r = [], []
    for m in matches:
        if m.distance > max_distance:
            continue
        p1 = np.array(kp1[m.queryIdx].pt)
        p2 = np.array(kp2[m.trainIdx].pt)
        if exclude_box is not None:
            x0, x1, y0, y1 = exclude_box
            if x0 < p1[0] < x1 and y0 < p1[1] < y1:
                continue
        pts_l.append(p1)
        pts_r.append(p2)

    if len(pts_l) < 12:
        raise RuntimeError(f"Only {len(pts_l)} usable static matches; need more texture or a lower --max-distance")

    pts_l = np.array(pts_l)
    pts_r = np.array(pts_r)
    affine, inliers = cv2.estimateAffine2D(pts_r, pts_l, method=cv2.RANSAC, ransacReprojThreshold=ransac_thresh_px)
    if affine is None:
        raise RuntimeError("Affine fit failed to converge")
    return affine, pts_l, pts_r


def report(affine: np.ndarray, pts_l: np.ndarray, pts_r: np.ndarray) -> dict:
    pred_l = (affine[:, :2] @ pts_r.T).T + affine[:, 2]
    residual = pts_l - pred_l
    dy_med = float(np.median(residual[:, 1]))
    scale_x = float(affine[0, 0])
    scale_y = float(affine[1, 1])
    passed = abs(dy_med) < 1.0 and abs(scale_x - 1.0) < 0.005 and abs(scale_y - 1.0) < 0.005
    return {
        "n_matches": int(len(pts_l)),
        "translation_xy_px": [float(affine[0, 2]), float(affine[1, 2])],
        "scale_xy": [scale_x, scale_y],
        "residual_dy_median_px": dy_med,
        "residual_rms_px": float(np.sqrt((residual**2).sum(axis=1)).mean()),
        "gate0_pass": passed,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path, help="Path to a left rectified image (static scene, no moving subject ideally)")
    parser.add_argument("right", type=Path, help="Path to the matching right rectified image")
    parser.add_argument(
        "--exclude-box",
        type=int,
        nargs=4,
        metavar=("X0", "X1", "Y0", "Y1"),
        default=None,
        help="Pixel box (in the LEFT image) to exclude from the fit, e.g. a light source or moving subject",
    )
    args = parser.parse_args()

    left = cv2.imread(str(args.left), cv2.IMREAD_GRAYSCALE)
    right = cv2.imread(str(args.right), cv2.IMREAD_GRAYSCALE)
    if left is None or right is None:
        raise SystemExit(f"Could not read one of: {args.left}, {args.right}")

    exclude_box = tuple(args.exclude_box) if args.exclude_box else None
    affine, pts_l, pts_r = fit_static_affine(left, right, exclude_box=exclude_box)
    result = report(affine, pts_l, pts_r)

    for key, value in result.items():
        print(f"{key}: {value}")
    print()
    print("GATE 0: PASS" if result["gate0_pass"] else "GATE 0: FAIL — do not trust disparity from this rig/calibration yet")


if __name__ == "__main__":
    main()
