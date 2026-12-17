# Point-Source PnP Capture & Calibration Protocol — H4 Gate

> Pre-registered before any new data is collected, per this track's convention
> (see `research-log.md` #2, #7). This is now the primary claim path
> (`research-log.md` #6/#7): known non-collinear light sources revealed by
> scattering, resected per-frame via P3P/PnP. `h1_beam_line_feasibility` remains
> the fallback/degraded-mode constraint for when fewer than 3 sources are visible.

## Why this protocol exists

`research-log.md` #7 found that `tae1_0.db3`'s `/left,right/image_rect` streams
carry a ~25 px constant vertical misalignment and a ~2.7% horizontal scale
mismatch, confirmed on static background features independent of the light
source. No disparity-based claim (point-source or beam-line) is trustworthy
until this is fixed and independently verified. Calibration is therefore
Gate 0, before any light-source capture.

## Part A — Calibration (Gate 0)

### A.1 Pull current factory calibration

1. With the OAK-D connected via USB, use the DepthAI SDK to read the on-device
   calibration: `dai.Device()` → `device.readCalibration()` →
   `calibHandler.eepromToJsonFile(...)`, and extract `K_left`, `K_right`,
   `D_left`, `D_right`, and the left→right extrinsic (`R`, `T`).
2. Record the calibration date/serial if available. Do not assume the factory
   calibration matches what produced `tae1_0.db3` — the bag may have been
   recorded through a different pipeline or after mechanical disturbance.

### A.1b Path A — Luxonis official tool, flash to EEPROM (try first, 2026-10-01)

Install the DepthAI SDK (`pip install depthai`) and use `luxonis/depthai`'s
`calibrate.py` with a ChArUco board (checkerboard + ArUco markers, square/marker
size passed as CLI args). Capture 13-20 shots at 30cm-2m across varied angles
and positions. The tool auto-detects corners, computes the stereo calibration,
reports reprojection error, and (after review) flashes it to the OAK-D's
EEPROM. Advantage: this calibration is 100% consistent with the OAK-D's
on-board SGBM stereo pipeline, unlike a calibration computed externally and
applied only in post.

### A.2 Path B — OpenCV manual stereo calibration (cross-check, do regardless of Path A's result)

Cross-check against Path A: compare Path B's recovered baseline/focal length
to Path A's (75 mm baseline from `/tf_static`). A large mismatch suggests a
physical problem (loose mount, etc.), not just calibration noise.

**Board.** 9x6 internal-corner checkerboard (10x7 squares), 40 mm squares,
printed on A3 and mounted on a rigid flat backing (foam-core or acrylic).
Flatness matters more than square size — a warped print is the most common
cause of a calibration that looks converged but is wrong. A ChArUco 8x5 board
of similar size is an acceptable substitute and more robust to partial
occlusion, but is not required.

**Session setup.** Lock exposure, gain, and focus for the whole session, at
the same settings intended for the Part C haze capture (auto-exposure off).
Keep both camera and board static during each individual pair's exposure.

**Pose grid** — capture at each cell below, always tilted (never
fronto-parallel only; a purely fronto-parallel set leaves a focal-length /
distance ambiguity in the solve):

| Distance | Lateral / vertical position | Tilt | Shots |
|---|---|---|---:|
| 1.0 m | center, left edge, right edge | 0°, +30° yaw, -30° yaw | 9 |
| 2.0 m | center, left edge, right edge, top edge, bottom edge | 0°, +30° yaw | 10 |
| 3.5 m | center, left edge, right edge | 0°, +30° pitch, -30° pitch | 9 |
| 2.0 m | all 4 image corners | ~20-30° tilt toward camera | 4 |

Total 32 stereo pairs (raise the earlier ">= 25" floor to this grid). The
distances span the same 1-4 m volume Part C will shoot in; edge/corner
coverage constrains radial distortion, which is worst there; the tilt mix
constrains focal length and distortion jointly.

**Processing.**
1. `cv2.findChessboardCorners` + `cv2.cornerSubPix` on both cameras per pair;
   drop any pair where either camera fails to detect corners.
2. Mono-calibrate each camera individually first (`cv2.calibrateCamera`).
   Target per-camera reprojection RMS < 0.3 px; if a camera misses this,
   identify and re-shoot its worst-contributing views before going further.
3. `cv2.stereoCalibrate` with `CALIB_FIX_INTRINSIC` using the mono K/D as
   fixed, solving for `R`, `T` only — more stable than a fully joint solve
   when the mono step already converged well.
4. `cv2.stereoRectify` + `initUndistortRectifyMap` to produce the new
   rectification maps.
5. Prefer recording **raw** `/left/image_raw`, `/right/image_raw` plus
   `camera_info` going forward, and applying this calibration's rectification
   in post, rather than trusting whatever the OAK-D's on-board node applies —
   that on-board rectification is exactly what produced the unverified
   `tae1_0.db3` streams in `#7`. Do not reuse the on-board rectified output
   unless A.1 and this recalibration agree (see A.3).

### A.3 Acceptance gate — static-feature residual check

Reuse the exact diagnostic from `research-log.md` #7:

1. Record >= 3 short static clips (no light sources, camera and scene both
   still) after applying the new rectification.
2. Detect ORB features, match left↔right, fit a single global affine
   (right→left) via RANSAC.
3. **Pass condition:** the fitted affine is within noise of identity+baseline
   translation — median residual vertical parallax < 1 px, horizontal scale
   within 0.5% of 1.0, translation consistent with the true stereo baseline
   (75 mm from `/tf_static`, converted through the calibrated focal length).
4. **Fail condition:** any systematic residual (constant offset, scale, shear)
   above these thresholds. If it fails, do not proceed to Part B — recalibrate
   or inspect the rig (loose mount, wrong firmware rectification config) first.

Log the affine parameters and residuals in this experiment's `analysis.md`
before touching light-source data, mirroring how `#7` logged them for
`tae1_0.db3`.

## Part B — Light source design

### B.1 Count and geometry

- Deploy 4 sources: 3 required for a single-frame P3P solution, the 4th for
  redundancy (resolves the P3P up-to-4-solutions ambiguity without needing
  temporal continuity, and gives an internal consistency check — same
  "GPS-like overdetermined solve" idea from `research-log.md` #1 stage 2).
- Keep them strictly non-collinear and non-coplanar-degenerate with the
  camera's expected viewing direction (avoid all 4 nearly in one plane
  parallel to the image plane — that is a classical PnP degeneracy).
- Pairwise separation should span a large fraction of the frame at the
  working distance, not be clustered in one corner.

### B.2 Identity / correspondence

- **Updated 2026-09-30 (`research-log.md` #12): color ID is not used.** The
  stereo pair (OAK-D CAM_B/C, OV9282) is monochrome, so LED color cannot be
  distinguished. Source colors are only human-facing labels.
- Primary: brute-force all assignment permutations of the 3–4 candidates
  through `solvePnP` and keep the assignment with lowest reprojection error —
  standard and does not require any hardware ID scheme or modulation. This
  preserves the novelty differentiation already established against VLP
  (`research-log.md` #7 context, prior literature pass): the mechanism is
  scattering-revealed geometry, not a communicated ID. Permutation ambiguity
  is reduced by an asymmetric, non-coplanar layout (`capture_plan.md`).
- Known risk: in thick haze a wrong assignment may still give a low
  reprojection error (silent failure). Measure the per-haze-level
  correspondence failure rate, including silent failures, in Stage 0 / Phase 4
  (open question 2).
- Superseded (original plan, before 2026-09-30): distinct always-on colors as
  primary ID with permutation-PnP as fallback.

### B.3 Survey

- Extend `config/beam_map.template.yaml`'s convention: record each source's
  `position_w_m`, `source_id`, `color`, and `survey_std_m` (target 5 mm,
  matching the beam map). A `point_source_map.template.yaml` mirrors this
  (see below) and should be filled in as `point_source_map.yaml` after survey.
- Survey source positions in the same world frame `W` used for
  `beam_map.yaml` and IMU/camera extrinsics, so both experiments' data are
  comparable in one frame if beams are added later.

## C — Capture matrix

Same structure as `h1_beam_line_feasibility/controlled_capture_protocol.md`,
reused here rather than re-derived:

| Condition | Sources | Purpose |
|---|---|---|
| clear | all 4 on | baseline correspondence check, confirms permutation-PnP assignment is stable without haze |
| low haze | all 4 on | first scattering-visibility check |
| medium haze | all 4 on | primary operating point |
| high haze | all 4 on | stress test — correspondence and PnP conditioning under heavy scattering |
| medium haze | 3 of 4 on (rotate which is off) | occlusion-degradation sweep: tests the 4→3 source graceful-degradation claim |
| medium haze | 2 of 4 on | tests the sub-3-source fallback boundary (expect PnP to fail cleanly; this is where beam-line or IMU-only must take over) |

Log which claims a plain IMU-only baseline still supports vs. what PnP adds.

Move the camera through translation and rotation on all three axes in every
run — a static camera does not exercise pose observability. Hold every
occlusion configuration for at least 3 seconds of continuous visibility.

## D — Trajectory ground truth

Reuse `h1`'s requirement: motion capture if available; otherwise a surveyed,
repeatable path with external tracking. Full pose GT is more important here
than for the beam-line case, since the claim being tested is full 6-DOF
per-frame resection, not just an IMU-aiding constraint.

## E — Pre-run acceptance checks

1. Part A.3's rectification gate passes.
2. In both cameras, each source blob is resolvable as a single connected
   component (not merged with another source or with a saturated background
   region) at every haze level being tested.
3. At least 3 sources are simultaneously visible and correctly identified in
   >= 60 consecutive stereo pairs for the "all on" conditions.
4. A five-second static segment at the start of each run permits IMU bias
   initialization.

If any check fails, fix optical geometry/exposure/source separation rather
than attempting to rescue the dataset in post-processing — same principle as
`h1`'s protocol.

## F — Evaluation plan

1. Per-frame `solvePnP` (P3P/AP3P for the minimal 3-source case, RANSAC PnP
   when 4 are visible) against the surveyed `point_source_map.yaml`.
2. Compare against: IMU-only dead reckoning, and (if time permits) the
   `h1` beam-line+IMU constraint, to show the two paths are complementary
   rather than competing.
3. Report ATE/RPE by haze level and by source count (4/3/2), directly
   validating the graceful-degradation table from
   `beam_line_constraint_model.md` section 8 extended to the point case.
4. Report correspondence failure rate separately from pose error — a wrong
   ID assignment that still yields a low-residual PnP solution is a silent
   failure mode worth quantifying on its own.

## Go/no-go for treating this as the paper's primary result

Proceed only when: Gate 0 passes, >= 3 sources are simultaneously resolvable
and correctly identified across haze levels up to the intended stress
condition, and per-frame PnP pose error against GT is bounded and clearly
better than IMU-only dead reckoning at the primary operating haze level.
