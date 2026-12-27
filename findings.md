# Research Findings

> Scope: H1–H5 (2026-08-26 to 2026-10-02, `research-log.md` #1–#13) and the simulation study
> H6–H19 (last section). Log entries after #13 are not included in this repository. Every pose
> number below is synthetic; no real-data pose result exists yet.

## Research Question

Can surveyed active light sources, made visible by scattering in haze, give stereo-IMU navigation usable geometric observations when surface texture is unreliable? Two observation types are studied:

1. **Point sources** (primary claim since 2026-09-27, `research-log.md` #8): three or more non-collinear surveyed sources give a per-frame P3P/PnP pose that is fused with the IMU.
2. **Beam axes** (degraded-mode fallback): the image of a surveyed 3D beam axis, made visible by lateral Mie scattering, is used as an uncertainty-aware line constraint when fewer than three sources are visible.

## Current Understanding

**Point-source path.** With three or more non-collinear sources in view, a single frame resolves the full 6-DoF pose. Unlike stars, which are at optical infinity and give attitude only, near-field sources keep their range, so position is observable as well. A fourth source resolves the discrete three-point ambiguity and adds an internal consistency check that needs no ground truth. Sources are identified by geometry (permutation-PnP), not by color or modulation (`research-log.md` #12).

**Beam-line path.** The beam observation is not a conventional structural image line: it is the projection of a surveyed 3D active-light axis through a scattering volume. The front end should therefore estimate a continuous beam centerline and its uncertainty from multiple correlated transverse intensity profiles. The back end should use one line-level measurement per beam/camera/frame, rather than treating all centroids as independent landmarks.

**Estimator.** A loosely coupled error-state EKF is the first implementation target: point-source poses (from PnP) and beam-line residuals update the filter when available, and frames without observations only propagate the IMU (`research-log.md` #10). A factor graph remains an option for later smoothing.

**Data.** The existing rosbag (not in this repository) has synchronized rectified stereo images (1,658 pairs at about 20 Hz) and IMU (8,290 messages at about 100 Hz), but no `/tf` trajectory, and its stored rectification failed a static-feature check. It is kept as a haze negative/control sequence. Real-data claims wait for a new calibrated capture (`experiments/h4_point_source_pnp_feasibility/`), which first has to pass Gate 0.

## Key Results

- **Design result:** `beam_line_constraint_model.md` fixes the v0.1 measurement model: Pluecker world beam line -> predicted image line -> covariance-aware line residual.
- **run_001 (H1 data audit):** 24 uniform 1280 x 800 stereo pairs were decoded. The bag shows a saturated floor-level source and diffuse evolving plume, but no narrow persistent collimated beam centerline in either camera. H1 is therefore inconclusive for this bag; no line constraint may be fabricated from scene edges.
- **run_002 (H2 synthetic):** the raw high-pass percentile initializer failed once pixel noise dominated ridge selection (1.406 deg at 8 DN, 31.812 deg at 16 DN). The failure mechanism was isolated.
- **run_003 (H2.1 synthetic):** scale-matched candidate smoothing reduced median line-angle error to 0.0119 deg at 16 DN, versus 49.2491 deg for Hough. This was a separately locked follow-up to run_002.
- **run_004 (H3 synthetic):** two non-parallel surveyed stereo beams reduced median pose-prior error from 0.674 m / 9.990 deg to 0.415 m / 3.058 deg in 200 trials. One beam mainly aided attitude, validating the predicted weak position modes.
- **run_005 → run_006 (source disparity, retracted):** run_005 reported a consistent -7 to -8 px source disparity in the old bag. run_006 then fitted a static-background affine and found a ~25 px constant vertical offset and a ~2.7 % horizontal scale mismatch between the stored rectified streams; the source's raw left/right offset followed the same global affine (residual 0.1–0.9 px). No source-specific disparity has been confirmed, and the run_005 conclusion was withdrawn.
- **run_007 (H5 synthetic point-source pose):** 200 Monte-Carlo trials per source count, 1 px centroid noise, compared with an IMU-only prior (`experiments/h5_point_source_pose_synthetic/analysis.md`):

  | Sources | Result (median) | IMU-only prior (median) |
  |---|---|---|
  | 4 | **0.011 m / 0.36 deg** (P3P and EPnP+RANSAC agree) | 0.726 m / 10.80 deg |
  | 3 | 2 raw candidates; correct one 0.013 m / 0.37 deg, wrong one 3.04 m / 164.6 deg | 0.736 m / 10.57 deg |
  | 2 | no PnP solution (0/200) | 0.679 m / 10.85 deg |

  Scattering, detection, and rectification errors are not modeled, so this checks the geometry and disambiguation logic, not real-world accuracy.

## Patterns and Insights

- Generic point/line VIO is established, so novelty cannot be “we add lines to VIO.” The distinctive claim must be active volumetric scattering, projection-distribution centerline extraction, and physically informed uncertainty adaptation.
- Known-light-source localization (visible light positioning) is also established (`literature/survey.md`). The point-source path differs in that the sources are revealed by scattering and identified by geometry, not by a communicated ID.
- Source count sets the failure boundary: four sources give a unique pose, three give a discrete ambiguity whose wrong branch is a near-mirror pose, and two give no PnP solution, so the beam-line path or IMU-only propagation must take over.
- A single beam does not alone establish 6-DoF pose. Its correct initial role is an inertial aiding constraint; non-parallel beams and/or a source endpoint are needed for strong instantaneous observability.
- Scale matching is not an implementation detail: it is the mechanism that separates a several-pixel beam ridge from pixel-scale sensor noise before projection-distribution centroiding.

## Lessons and Constraints

- **Do not trust `/left,right/image_rect` as properly rectified without independently verifying it.** A static-background ORB-match affine check (right→left) on three sample frames found a ~25 px constant vertical offset and a ~2.7% horizontal scale mismatch between the two streams, and the light source's raw disparity was fully explained by that same affine (residual <1 px) — meaning no source-specific disparity has actually been confirmed yet. Any disparity-based range or PnP work must first pass a rectification-quality gate (static features, not the source, should show near-zero vertical parallax) before being trusted.
- Do not use LED color to identify sources with this rig: the OAK-D stereo pair (CAM_B/C, OV9282) is monochrome. Colors are labels for people only.
- Do not interpret source brightness as an uncalibrated absolute range measurement.
- Do not multiply confidence by inserting many same-beam centroids as independent residuals.
- Do not make an ATE/RPE claim from the present bag, because it has no ground-truth trajectory.
- The star-trail paper supplies a useful fitting pattern, but its exposure-time LSF is not the beam's physical longitudinal intensity model.
- The existing rosbag is a valid negative/control recording for scattering degradation, not a valid positive recording for a volumetric-beam landmark experiment.

## Open Questions

0. Does the OAK-D pass Gate 0 (median vertical residual < 1 px, horizontal scale error < 0.5 %) after re-calibration (Path A: Luxonis `calibrate.py` flashed to EEPROM; Path B: OpenCV stereo calibration as a cross-check)?
1. Once rectification is verified, do the light sources show a real, source-specific stereo disparity?
2. How often does permutation-PnP choose a wrong assignment at each haze level, including silent failures that still have a low reprojection error?
3. Up to what haze density does the single-scattering (Beer–Lambert) approximation hold for the source images?
4. Is a detectable beam present in both stereo images, rather than only a source blob or lens flare, and does it persist with a stable line covariance?
5. Is a surveyed world beam axis recoverable from the physical setup, or must the next data collection include explicit beam calibration targets?
6. How should `Sigma_medium` be calibrated against haze density and multiple scattering, and can the synthetic covariance be calibrated on real imagery so its NIS is close to one?

## Optimization Trajectory

`run_001`: H1 bag audit; no valid beam candidate. `run_002`: raw H2 front end exposed a noise-selection failure. `run_003`: scale-matched H2.1 restored accurate synthetic centerlines. `run_004`: two-beam MAP fusion reduced synthetic position/attitude error. `run_005`: post-hoc source disparity check, later withdrawn. `run_006`: static-feature affine check found the rectification defect and introduced Gate 0. `run_007`: H5 synthetic point-source P3P/PnP against an IMU-only prior. The trajectory is a feasibility progression, not a real-trajectory benchmark.

## Simulation Study H6–H19 (2026-10, Unreal render + ESKF; details in `experiments/h6_sim_estimator/`)

- **Main result (measured ADIS16448 noise, matched Q, H15R):** IMU only 1.9–2.0 m / 0.92–0.94 deg; four point sources 0.002–0.023 m in clear to medium fog; with two sources in medium fog the beam direction improves attitude 1.9–6.6 times (`results_h15r/h15r_summary.md`).
- **Point sources (legacy noise model, H6b, T1):** position error 0.005–0.022 m in clear to medium fog against 0.437 m for IMU only; attitude gain is limited in fog because the detected centre offset grows (RMS 0.8 to 5.5 px).
- **Beam direction (legacy noise model, H6b, T1):** with two sources in medium fog the beam roll observation improves attitude 2.4–2.6 times; clear and low fog give B2 = B1 because the shaft is not detected.
- **Association rule R1** (50 % peak) removes the medium-fog divergence; it fails in high fog (decoy 53 %).
- **Noise basis:** the main conclusions refer to the measured IMU noise, not the legacy assumption (`results_posthoc/b0_noise_ablation.md`). The IMU-only error is dominated by gyro noise coupled through gravity, not by accelerometer bias (corrected 2026-10-14, `research-log.md` #47).
- **Hand-derivation checks** (`pipeline/hand_check/`, output `results_posthoc/hand_derivation_check.txt`) reproduce the B0 gyro term (1.43 vs 1.46 m), attitude (0.965 vs 0.927 deg) and the wrong-association probability (0.296 vs MC 0.287). Two point sources give rank 5; the unobserved mode is camera rotation about the line through the two sources, which the IMU holds and the beams fill.
- **Lesson:** a single-epoch information model does not explain the L2 two-source gains; the covariance recursion along the trajectory (`hand_riccati.py`) does.
- **Abstract status:** `paper/PLANS_초록_최종_산란매질_빔관측.md` (16차), 41/41 numbers checked by `pipeline/verify_abstract.py`.
