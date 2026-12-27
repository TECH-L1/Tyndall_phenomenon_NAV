# Research Findings

## Research Question

Can known active-light axes, made visible by lateral Mie scattering in haze, provide uncertainty-aware line constraints for stereo-IMU navigation when surface texture is unreliable?

## Current Understanding

The proposed observation is not a conventional structural image line: it is the projection of a surveyed 3D active-light axis through a scattering volume. The front end should therefore estimate a continuous beam centerline and its uncertainty from multiple correlated transverse intensity profiles. The back end should use one line-level measurement per beam/camera/frame, rather than treating all centroids as independent landmarks.

The current rosbag has synchronized rectified stereo images (1,658 pairs at about 20 Hz) and IMU (8,290 messages at about 100 Hz), but no `/tf` trajectory. It can establish H1 front-end feasibility and filter self-consistency, not absolute trajectory accuracy. A controlled acquisition is mandatory for H3.

## Key Results

- **Design result:** `beam_line_constraint_model.md` fixes the v0.1 measurement model: Pluecker world beam line -> predicted image line -> covariance-aware line residual.
- **Data readiness:** `tae1_0.db3` is present and readable; Python 3.11, OpenCV 4.13.0, and `rosbags` are installed. H1 can proceed without further dependency installation.
- **run_001 (H1 data audit):** 24 uniform 1280 x 800 stereo pairs were decoded. The bag shows a saturated floor-level source and diffuse evolving plume, but no narrow persistent collimated beam centerline in either camera. H1 is therefore inconclusive for this bag; no line constraint may be fabricated from scene edges.
- **run_003 (H2.1 synthetic):** scale-matched candidate smoothing reduced median line-angle error to 0.0119 deg at 16 DN, versus 49.2491 deg for Hough. The raw initializer's failure mechanism was identified and corrected in a separately locked follow-up.
- **run_004 (H3 synthetic):** two non-parallel surveyed stereo beams reduced median pose-prior error from 0.674 m / 9.990 deg to 0.415 m / 3.058 deg in 200 trials. One beam mainly aided attitude, validating the predicted weak position modes.

## Patterns and Insights

- Generic point/line VIO is established, so novelty cannot be “we add lines to VIO.” The distinctive claim must be active volumetric scattering, projection-distribution centerline extraction, and physically informed uncertainty adaptation.
- A single beam does not alone establish 6-DoF pose. Its correct initial role is an inertial aiding constraint; non-parallel beams and/or a source endpoint are needed for strong instantaneous observability.
- Scale matching is not an implementation detail: it is the mechanism that separates a several-pixel beam ridge from pixel-scale sensor noise before projection-distribution centroiding.

## Lessons and Constraints

- **Do not trust `/left,right/image_rect` as properly rectified without independently verifying it.** A static-background ORB-match affine check (right→left) on three sample frames found a ~25 px constant vertical offset and a ~2.7% horizontal scale mismatch between the two streams, and the light source's raw disparity was fully explained by that same affine (residual <1 px) — meaning no source-specific disparity has actually been confirmed yet. Any disparity-based range or PnP work must first pass a rectification-quality gate (static features, not the source, should show near-zero vertical parallax) before being trusted.
- Do not interpret source brightness as an uncalibrated absolute range measurement.
- Do not multiply confidence by inserting many same-beam centroids as independent residuals.
- Do not make an ATE/RPE claim from the present bag, because it has no ground-truth trajectory.
- The star-trail paper supplies a useful fitting pattern, but its exposure-time LSF is not the beam's physical longitudinal intensity model.
- The existing rosbag is a valid negative/control recording for scattering degradation, not a valid positive recording for a volumetric-beam landmark experiment.

## Open Questions

0. Is a valid stereo rectification/calibration available for this rig at all, or must one be established (OAK-D factory calibration or a fresh stereo calibration) before any disparity-based claim can be trusted?
1. Is a detectable beam present in both stereo images, rather than only a source blob or lens flare?
2. Does the candidate persist across time with a sufficiently stable line covariance?
3. Is a surveyed world beam axis recoverable from the physical setup, or must the next data collection include explicit beam calibration targets?
4. How should `Sigma_medium` be calibrated against haze density and multi-scattering?
5. Can the synthetic covariance be calibrated on real beam imagery so its NIS is close to one?

## Optimization Trajectory

`run_001`: H1 bag audit; no valid beam candidate. `run_002`: raw H2 front end exposed a noise-selection failure. `run_003`: scale-matched H2.1 restored accurate synthetic centerlines. `run_004`: two-beam MAP fusion reduced synthetic position/attitude error. The trajectory is a feasibility progression, not a real-trajectory benchmark.

## Simulation Study H6–H19 (2026-10, Unreal render + ESKF; details in `experiments/h6_sim_estimator/`)

- **Point sources:** position error 0.005–0.022 m in clear to medium fog against 0.437 m for IMU only; attitude gain is limited in fog because the detected centre offset grows (RMS 0.8 to 5.5 px).
- **Beam direction:** with two sources in medium fog the beam roll observation improves attitude 2.4–2.6 times; clear and low fog give B2 = B1 because the shaft is not detected.
- **Association rule R1** (50 % peak) removes the medium-fog divergence; it fails in high fog (decoy 53 %).
- **Noise basis:** conclusions refer to the measured IMU noise, not the legacy assumption (`results_posthoc/b0_noise_ablation.md`). The IMU-only error is dominated by gyro noise coupled through gravity, not by accelerometer bias (corrected 2026-10-14, `research-log.md` #47).
- **Hand-derivation checks** (`pipeline/hand_check/`, output `results_posthoc/hand_derivation_check.txt`) reproduce the B0 gyro term (1.43 vs 1.46 m), attitude (0.965 vs 0.927 deg) and the wrong-association probability (0.296 vs MC 0.287). Two point sources give rank 5; the unobserved mode is camera rotation about the line through the two sources, which the IMU holds and the beams fill.
- **Lesson:** a single-epoch information model does not explain the L2 two-source gains; the covariance recursion along the trajectory (`hand_riccati.py`) does.
- **Abstract status:** `paper/PLANS_초록_최종_산란매질_빔관측.md` (16차), 41/41 numbers checked by `pipeline/verify_abstract.py`.
