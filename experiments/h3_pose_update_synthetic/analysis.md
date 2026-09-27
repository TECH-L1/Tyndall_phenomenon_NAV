# H3 Analysis — Synthetic Stereo Beam-Line Pose Update

**Run:** `run_004`  
**Result:** supported under the stated synthetic geometry and noise model.

The MAP estimator fused a perturbed IMU pose prior with line reprojection residuals from surveyed 3D beam axes.
Across 200 Monte-Carlo trials per setting:

| Configuration | Median position error | Median attitude error |
|---|---:|---:|
| IMU prior, 1-beam trials | 0.676 m | 10.292 deg |
| IMU prior + one stereo beam | 0.665 m | 7.726 deg |
| IMU prior, 2-beam trials | 0.674 m | 9.991 deg |
| IMU prior + two non-parallel stereo beams | **0.415 m** | **3.058 deg** |

The one-beam position change is intentionally small, matching the expected weak modes. Two non-parallel
beams reduce median position error by 38% and attitude error by 69% relative to the corresponding prior.
Median line NIS per degree of freedom was 0.42--0.47; this is conservative under the assumed noise model,
not yet a calibration result.

The simulation validates that the Pluecker projection and MAP factor implementation can influence both pose
components when the beam layout is observable. It does not establish performance in the current bag, which
lacks those beam observations and ground truth.

Artifacts: `results/summary.json`, `results/pose_error_summary.png`, `code/run_pose_map.py`.
