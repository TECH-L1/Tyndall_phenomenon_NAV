"""Minimal numerical test for the surveyed line projection used by the backend."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "src"))
from beam_geometry import project_world_line, world_line_from_endpoints  # noqa: E402


def main() -> None:
    K = np.array([[500.0, 0.0, 320.0], [0.0, 500.0, 240.0], [0.0, 0.0, 1.0]])
    source = np.array([-1.0, 0.2, 4.0])
    target = np.array([1.0, 0.7, 5.0])
    line = world_line_from_endpoints(source, target)
    image_line = project_world_line(line, K, np.eye(3), np.zeros(3))
    for point in [source, target, 0.5 * (source + target)]:
        pixel = K @ point
        pixel /= pixel[2]
        assert abs(float(image_line @ pixel)) < 1e-8
    print("geometry projection check: PASS")


if __name__ == "__main__":
    main()
