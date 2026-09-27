# Controlled Active-Beam Capture Protocol — Real H1/H3 Gate

## Purpose

Acquire the smallest dataset that can genuinely test beam-centerline extraction and stereo-IMU pose aiding.
This protocol turns the synthetic estimator assumptions into measured quantities.

## Safety and optical choice

- Prefer collimated LED spotlights or low-power, eye-safe class-rated sources with beam stops.
- Do not direct a laser into the stereo cameras or an occupied work volume; avoid specular targets and set a
  maximum image-intensity saturation gate before each run.
- Use a narrow but resolvable beam (approximately 3--10 px transverse width at the relevant range), rather
  than a fog-machine plume illuminated by a broad source.

## Coordinate system and beam survey

Define `W` with a rigid calibration board/AprilTag grid on the floor or wall. For each beam `j`, record:

\[
p^W_{s,j},\quad d^W_j,\quad \text{source ID},\quad \text{emitter type},\quad \text{power/drive setting}.
\]

Survey both the source aperture center and a beam-stop/target point; set

\[
d^W_j=\frac{p^W_{target,j}-p^W_{s,j}}{\lVert p^W_{target,j}-p^W_{s,j}\rVert}.
\]

Use a minimum 30 degree pairwise direction separation between two primary beams. Keep their visible image
segments separated or provide distinct modulation/color IDs so that crossings do not create association
ambiguity. A third beam is recommended for redundancy.

## Camera/IMU data that must be logged

| Requirement | Why |
|---|---|
| `/left/image_rect`, `/right/image_rect` **and both `camera_info`** | The current bag lacks camera intrinsics in-band; `K_l`, `K_r`, distortion, and rectification must be reproducible. |
| IMU and `tf_static` camera--IMU extrinsic | Required for propagation and beam factor transform. |
| Hardware timestamps or measured camera offset | The current nearest-pair audit reached 4.015 ms; log synchronization quality explicitly. |
| Fixed exposure/gain/white balance metadata | Makes intensity-profile quality comparable between frames. |
| Beam survey file based on `config/beam_map.template.yaml` | Converts pixels to known 3D line constraints. |
| Trajectory reference | Enables ATE/RPE. Use motion capture when available; otherwise surveyed repeatable rail/robot path plus external tracking. |
| Haze reference | Record fog-machine setting plus a simple transmissometer/known-length contrast target. |

## Capture matrix

For the *same* robot trajectory and beam layout, collect at least five repetitions for each condition:

| Condition | Beam state | Purpose |
|---|---|---|
| clear | on | verifies beams do not become false structural edges; establishes texture-VIO baseline |
| low haze | on | validates initial scattering visibility |
| medium haze | on | primary operating point |
| high haze | on | texture-degraded stress condition |
| medium haze | off | separates optical-beam benefit from fog-only effects |

Run at least one sequence where source endpoints are visible and one where only a beam segment is visible.
Hold each beam in view for at least 3 seconds under translation and rotation. Include deliberate camera motion
in all three axes; a static camera cannot test pose observability.

## Pre-run acceptance checks

1. In both cameras, beam centerline length >= 80 px and transverse width is 3--10 px over a substantial ROI.
2. Saturated pixels occupy < 5% of the beam ROI; source blob is masked separately from the centerline.
3. At least two non-parallel beams are simultaneously visible in >= 60 consecutive stereo pairs.
4. Camera calibration reprojection error and beam survey uncertainty are recorded.
5. A five-second static segment permits IMU bias initialization.

If any condition fails, change optical geometry/exposure rather than attempting to rescue the dataset with
post-processing.

## Evaluation plan after capture

1. Run the multi-centroid extractor and assess centerline error against surveyed-beam reprojection.
2. Calibrate `Sigma_ell` so held-out beam-line NIS is near one; report acceptance and false-update rates.
3. Compare IMU-only, conventional stereo VIO, point-source-only, beam-line+IMU, and full fusion.
4. Report ATE/RPE by haze level, NIS/innovation whiteness, and ablations for beam count, covariance adaptation,
   and source endpoint availability.

## Go/no-go for real estimator integration

Proceed to the real beam factor only when the held-out sequence has stable stereo associations, finite and
calibrated line covariance, and at least two surveyed beam axes satisfying the simultaneous-visibility gate.
