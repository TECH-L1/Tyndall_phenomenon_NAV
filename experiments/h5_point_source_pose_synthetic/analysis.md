# H5 Analysis — Synthetic Point-Source P3P/PnP Pose vs. IMU-Only Prior

**Run:** `run_007`
**Result:** supported under the stated synthetic geometry and noise model; the 3-source
ambiguity and 2-source failure boundary are both reproduced numerically, not just
described.

Per-frame pose was resected from surveyed 3D point sources (non-collinear/non-coplanar
layout inspired by `h4/capture_plan.md`'s `src_01..04`) against pixel measurements with
1 px centroid noise, and compared to an IMU-only prior (0.45 m / 7 deg drift, same scale
as `h3`) representing the texture-completely-lost condition. 200 Monte-Carlo trials per
source count:

| Source count | Method | IMU-only prior (median) | Point-source result (median) |
|---|---|---:|---:|
| 4 | P3P (cv2, 4-point disambiguated) | 0.726 m / 10.80 deg | **0.011 m / 0.36 deg** |
| 4 | EPnP + RANSAC (cross-check) | — | 0.011 m / 0.36 deg |
| 3 | oracle-disambiguated (best of the raw candidates) | 0.736 m / 10.57 deg | **0.013 m / 0.37 deg** |
| 3 | worst raw candidate (if picked without disambiguation) | — | 3.04 m / 164.6 deg |
| 2 | no PnP solution (0/200 solved) | 0.679 m / 10.85 deg | n/a — fallback boundary |

EPnP+RANSAC agrees with P3P to the third decimal, cross-validating the two solvers.
Raw (un-disambiguated) 3-point P3P returned a median of **2 real positive-distance
candidates** per trial, solved via the cosine-law system directly (multi-start
least-squares on the three quadratic equations, not a hand-derived closed-form quartic
— see code docstring) rather than `cv2`'s P3P flags, which always require 4 points
internally. Picking the wrong candidate without the 4th source is not a small error: the
worst-candidate median (3.04 m / 164.6 deg) is a near-180-degree mirror-pose failure, not
a graceful degradation — this is the first numeric evidence *for this track* of why
`capture_plan.md`/`h4/protocol.md` requires a 4th, redundant source rather than treating
3 as sufficient.

The 2-source case fails to produce any PnP solution in all 200 trials (as expected —
fewer than 3 correspondences cannot resect a pose), reproducing the protocol's stated
fallback boundary ("PnP를 기대대로 fail 시키고 beam-line/IMU-only가 넘겨받는" — `h4/protocol.md`
capture matrix) directly rather than by assertion.

**What this does and does not establish.** This validates the geometric/disambiguation
mechanics of the P3P/PnP implementation and the 4-source design rationale under an ideal,
photometrically-flattened synthetic scenario (see `../protocol.md` for the "same
apparent brightness" assumption and what it deliberately does not test — color-ID
robustness under haze, Beer-Lambert cross-validation). It does not establish real-world
accuracy: no scattering, detection, or rectification error is modeled, and `_STATUS.md`'s
blocker (OAK-D rectification unverified) still gates any real-data claim.

Artifacts: `results/metrics.json`, `results/summary.json`, `results/pose_error_summary.png`,
`code/run_point_source_pnp.py`.
