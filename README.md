# Tyndall_phenomenon_NAV

Fog and haze wash out the surface texture that visual-inertial navigation relies on, but they also
scatter light from active sources toward the camera, which makes the sources and their beams visible.
This repository studies whether surveyed light sources revealed by scattering can serve as navigation
landmarks for a stereo camera with an IMU. Two observation types are considered: point sources, which
give a per-frame pose by P3P/PnP when three or more are visible (the primary claim), and beam axes,
which give line constraints when fewer sources are visible (the fallback). The repository holds the
design notes, protocols fixed before each run, synthetic validation code for hypotheses H1–H5, and a
simulation study (H6–H19) that runs both observation types in one filter on Unreal-rendered stereo images.
No real-data pose result exists yet.

<p align="center">
  <a href="media/sim/fog_compare_T4_gain6.mp4"><img src="media/sim/preview_fog_compare_T4.webp" width="800" alt="Four rendered views of the same camera motion in clear, low, medium and high fog; the light beams appear as the fog gets denser"></a>
  <br>
  <em>Same camera motion in four fog densities. The beams become visible only when there is fog to scatter the light.
  Unreal render, 6x display gain, 2x speed.</em>
</p>

<p align="center">
  <a href="media/sim/T4_medium_2_close_sources_real_imu_noise_seed200_estimators_vs_truth.mp4"><img src="media/sim/preview_estimators_vs_truth_T4.webp" width="800" alt="Left: rendered camera view with two light sources in medium fog. Right: estimated paths against ground truth, and position error over time for three estimators"></a>
  <br>
  <em>Two light sources in medium fog, measured IMU noise, one example run (seed 200), 2x speed.
  Median position error over 30 seeds for this case: IMU only 2.0 m, with source points 0.052 m, with points and
  beam direction 0.011 m.</em>
</p>

Click a clip for the full-length video. All simulation videos: [`media/sim/`](media/sim/README.md).

Project page: <https://tech-l1.github.io/Tyndall_phenomenon_NAV/> ([한국어](https://tech-l1.github.io/Tyndall_phenomenon_NAV/ko/))

## Purpose

- Define measurement models for scattering-revealed point sources and beam axes in a stereo-IMU estimator
  (`beam_line_constraint_model.md`, `experiments/h4_point_source_pnp_feasibility/protocol.md`).
- Check the geometry and estimators on synthetic data before spending effort on real captures (H2, H2.1, H3, H5).
- Specify a controlled real capture (calibration gate, source layout, haze levels, occlusion sweep) that can
  test the claim against IMU-only dead reckoning.

## Current status

The track has been **on hold since 2026-10-18**.

| Item | Status |
|---|---|
| H1 — beam line in the existing haze recording | Inconclusive: the recording has no separable beam centerline |
| H2 / H2.1 — beam centerline front end | Supported in synthetic data (0.0119° vs. 49.2° for Hough at 16 DN) |
| H3 — beam-line pose update | Supported in synthetic data (two beams: 0.674 m / 9.99° → 0.415 m / 3.06°) |
| H5 — point-source P3P/PnP pose | Supported in synthetic data (four sources: 0.011 m / 0.36°; three sources can flip to a mirror pose; two give no solution) |
| H6–H19 — points and beam direction in one ESKF, rendered images | Supported in simulation in clear to medium fog; the default setting fails in high fog (see below) |
| H4 — real point-source PnP capture | Not started: blocked at Gate 0 (OAK-D re-calibration and rectification check) |

Main simulation numbers, with measured ADIS16448 IMU noise (medians over 30 seeds):

- IMU only: 1.9–2.0 m and 0.92–0.94°.
- Four point sources, clear to medium fog: 0.002–0.023 m, with the source map assumed exact.
- Two sources in medium fog: adding the beam direction lowers the attitude error by a factor of 1.9–6.6 in the first
  source layout. In a second layout the factor is 0.8–3.6, so the gain depends on the layout.
- High fog: 4–14 of 30 runs diverge in 6 of 8 combinations.
- With two close sources, a 2 px shift of the detected source centre reverses the beam benefit. With four sources the
  benefit remains at 2 px. Only one trajectory was tested.

Full report with limits: `experiments/h6_sim_estimator/실험보고서_점빔관측_종합.md` (Korean).

Details: `findings.md` (English summary), `_STATUS.md` (status, Korean), `research-log.md` (dated log,
Korean). The log in this repository stops at #13 (2026-10-02). Documents from H6 on cite later entries
(#14 and up) that are not included here.

## Repository layout

| Path | What |
|---|---|
| `findings.md` | Summary of results, lessons and open questions |
| `_STATUS.md` | Track status, next action and blocker (Korean; the front matter is read by the author's note tooling) |
| `research-log.md` | Dated, append-only decision and result log (Korean) |
| `research-state.yaml` | Project state as of 2026-08-28; its hypothesis IDs (H1–H4) predate the experiment folder numbering below |
| `beam_line_constraint_model.md` | Beam-line measurement model, observability and validation plan (Korean; English version in `beam_line_constraint_model_en.md`) |
| `config/*.template.yaml` | Source and beam map templates; copy to the non-`.template` name after surveying |
| `experiments/h1_beam_line_feasibility/` | H1: audit of the existing haze recording and a controlled beam-capture protocol |
| `experiments/h2_projection_centroid_synthetic/` | H2: synthetic projection-distribution centerline extraction (raw initializer) |
| `experiments/h2_1_scale_matched_synthetic/` | H2.1: scale-matched follow-up to H2 (protocol and analysis; uses the H2 script) |
| `experiments/h3_pose_update_synthetic/` | H3: synthetic stereo beam-line pose update |
| `experiments/h4_point_source_pnp_feasibility/` | H4: real point-source PnP protocol, capture plan and data-logging convention (not yet run) |
| `experiments/h5_point_source_pose_synthetic/` | H5: synthetic P3P/PnP pose with 4/3/2 sources |
| `experiments/h6_sim_estimator/` | H6–H19: point and beam ESKF study on Unreal renders (protocols, pipeline, recorded results; Korean) |
| `media/sim/` | Rendered simulation videos (H.264, playable on GitHub) and the two README previews (animated WebP) |
| `site/` | Project page, published to GitHub Pages by `.github/workflows/pages.yml` together with four clips from `media/sim/` |
| `unreal_sim_setup.md` | Notes on the Unreal scene, source layouts and trajectories (Korean) |
| `paper/` | PLANS 2027 abstract draft, follow-up plan and earlier versions (Korean) |
| `구매/` | Parts list and KiCad LED driver board for the H4 capture |
| `src/` | Shared code: beam-line extraction, line geometry, Gate 0 check, rosbag sample extraction |
| `literature/survey.md` | Focused literature survey and novelty boundary |
| `to_human/progress-001.html` | Progress snapshot from 2026-08-28, before the switch to point sources as the primary claim |
| `image.png` | Annotated view of the earlier haze test scene (robot and light source boxed) |
| `LICENSE` | BSD 3-Clause Clear License, for the source code only (see [License](#license)) |
| `CONTRIBUTING.md`, `.github/`, `.pre-commit-config.yaml` | Branch and commit rules, PR template, lint CI, pre-commit hooks |

Each `experiments/*/` folder has a `protocol.md` written before the run and an `analysis.md` written after it.
Run outputs go to `experiments/*/results/`, which is not tracked. H6 keeps one protocol per stage and stores
most recorded outputs in tracked `results_*/` folders.

## Reproducing the synthetic results

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install numpy scipy matplotlib "opencv-python<5"

python experiments/h2_projection_centroid_synthetic/code/run_synthetic.py
python experiments/h2_projection_centroid_synthetic/code/run_synthetic.py \
    --candidate-sigma 2 --output experiments/h2_1_scale_matched_synthetic/results
python experiments/h3_pose_update_synthetic/code/test_geometry.py
python experiments/h3_pose_update_synthetic/code/run_pose_map.py
python experiments/h5_point_source_pose_synthetic/code/run_point_source_pnp.py
```

The `run_*` scripts write `summary.json` and plots to the matching `experiments/*/results/` folder; the
geometry test only prints. Expected medians:

| Run | Expected result |
|---|---|
| H2 | Multi-centroid angle error 1.406° at 8 DN and 31.812° at 16 DN (the documented failure) |
| H2.1 | Multi-centroid 0.0119° vs. Hough 49.2491° at 16 DN |
| H3 geometry test | `geometry projection check: PASS` |
| H3 | Two beams: 0.6738 m / 9.991° → 0.4153 m / 3.058° |
| H5 | Four sources 0.011 m / 0.36°; three sources: correct candidate 0.013 m / 0.37°, wrong candidate 3.04 m / 164.6°; two sources 0/200 solved |

These numbers were reproduced on 2026-12-17 in a clean environment (Python 3.14, NumPy 2.5, SciPy 1.18,
Matplotlib 3.11, OpenCV 4.14). Keep OpenCV below 5: with OpenCV 5.1 the H2 scripts stop with an `IndexError`
in `src/beam_line.py` (`hough_longest_line`), because `cv2.HoughLinesP` returns a different array shape.
`experiments/h3_pose_update_synthetic/code/make_rerun_recording.py` also needs `rerun-sdk` and was not
re-checked.

The H6–H19 runs cannot be repeated from this repository alone: the pipeline reads rendered images and scripts
from a local Unreal project (`C:/2_sim_for_Tyndall`) that is not included.

## Real-data capture (OAK-D)

The full method is in `experiments/h4_point_source_pnp_feasibility/protocol.md` (calibration gate and
evaluation) and `capture_plan.md` (layout and run order). This section is the command-line path through them,
on an Ubuntu host with the OAK-D attached.

```bash
pip install rosbags numpy pyyaml depthai "opencv-python<5"
```

### 1. Gate 0 — calibration (protocol.md Part A). Do not skip this.

The earlier recording's `/left,right/image_rect` streams had a ~25 px constant vertical misalignment and a
~2.7 % horizontal scale mismatch (`research-log.md` #7). That was enough to fake a light-source disparity,
so every disparity-based step now waits for Gate 0.

- **A.1 — read the factory calibration (reference only):**

  ```bash
  python3 -c "
  import depthai as dai
  with dai.Device() as device:
      calib = device.readCalibration()
      calib.eepromToJsonFile('oak_factory_calibration.json')
  print('saved oak_factory_calibration.json')
  "
  ```

- **A.1b — Path A, try first:** Luxonis's `calibrate.py` (from `luxonis/depthai`) with a ChArUco board,
  13–20 shots at 0.3–2 m and varied angles, written to the OAK-D EEPROM. This stays consistent with the
  on-board stereo pipeline.
- **A.2 — Path B, cross-check:** the pose grid in `protocol.md` A.2 (9x6 board, 40 mm squares, 32 shots at
  1.0/2.0/3.5 m), then OpenCV `calibrateCamera` per camera, `stereoCalibrate` with `CALIB_FIX_INTRINSIC`, and
  `stereoRectify`. A large baseline or focal-length mismatch with Path A points to a physical problem such as
  a loose mount. There is no script for this step yet.
- **A.3 — acceptance check:** record a few seconds of a static scene without light sources, extract one
  left/right pair, then run:

  ```bash
  python3 src/check_rectification.py path/to/static_left.png path/to/static_right.png
  ```

  It prints `GATE 0: PASS` or `GATE 0: FAIL` (pass: median vertical residual < 1 px and horizontal scale within
  0.5 % of 1.0). On FAIL, fix the calibration or the mount before going on; do not correct for it afterwards.

To pull sample stereo pairs out of an existing rosbag2 recording first:

```bash
python3 src/extract_stereo_samples.py path/to/your.db3 ./samples --samples 20
```

### 2. Point-source capture (after Gate 0 passes)

Follow `capture_plan.md`: four non-collinear, non-coplanar LED sources, with surveyed positions written into
`config/point_source_map.yaml` (copy from `point_source_map.template.yaml`), then the clear → low → medium →
high haze runs and the occlusion sweep. Sources are matched to the map by permutation-PnP; LED colors are only
labels, because the stereo pair is monochrome. Recording and naming follow `data_logging.md`.

## Data

The earlier haze recording (`tae1_0.db3`, rosbag2, ~3.4 GB) is not in this repository because of its size.
It has no ground-truth trajectory and failed the rectification check, so it is kept only as a negative/control
sequence and is not needed to reproduce anything above. New captures are also kept outside git.

## Contributing

See `CONTRIBUTING.md` for branch names, Conventional Commits, and the pre-commit hooks (gitleaks, file size).

## License

The source code in this repository (Python scripts, configuration templates, CI workflows, and the project page's HTML
and CSS) is released under the [BSD 3-Clause Clear License](LICENSE), copyright (c) 2026 TAEHWAN LEE. You may use,
modify and redistribute the code, including commercially, as long as you keep the copyright notice and the license text.
The license grants no patent rights.

It does not cover anything else here: the abstract and manuscript drafts in `paper/`, the other documents and notes,
the videos, images and figures, the recorded results, and the hardware design files in `구매/`. Please ask before reusing
those (open an issue).

**한국어:** 라이선스는 소스 코드에만 적용됩니다. 저작권 표시와 라이선스 문구를 남기면 자유롭게 쓰고 고치고 배포할 수 있으며,
특허 권리는 허락하지 않습니다. 논문 원고(`paper/`), 문서, 영상·그림, 기록된 결과, 하드웨어 설계 파일은 포함되지 않으니
사용하려면 먼저 이슈로 문의해 주세요.
