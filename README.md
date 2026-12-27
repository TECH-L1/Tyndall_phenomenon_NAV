# Tyndall_phenomenon_NAV

Private research repo. Scattering-revealed light sources as navigation
landmarks in fog/haze. Current state and next action: `_STATUS.md`. Running
decision log: `research-log.md`. Design math: `beam_line_constraint_model.md`.

## Setup (Ubuntu, OAK-D host)

```bash
git clone https://github.com/TECH-L1/Tyndall_phenomenon_NAV.git
cd Tyndall_phenomenon_NAV

python3 -m venv .venv
source .venv/bin/activate
pip install rosbags opencv-python numpy depthai pyyaml
```

The old bag (`tae1_0.db3`, ~3.4 GB) is not in this repo — it's too large for
git. It also failed Gate 0 (see below), so it is not needed to proceed; the
point is to capture fresh, verified data on this machine. Only copy it over
(e.g. `scp`/USB) if you specifically want it for reference/comparison.

## Order of operations

Everything below is spelled out in
`experiments/h4_point_source_pnp_feasibility/protocol.md` (methodology and
gates) and `capture_plan.md` (physical layout, run sequence). This is just
the command-line path through them.

### 1. Gate 0 — calibration (protocol.md Part A). Do not skip this.

`research-log.md` #7 found that the old rig's `/left,right/image_rect`
streams had a ~25 px constant vertical misalignment and a ~2.7% horizontal
scale mismatch — invisible unless you specifically check for it, and enough
to fake a false "light source disparity" signal. Everything below exists to
catch that before it happens again.

**A.1 — pull the OAK-D's current factory calibration (reference only):**

```bash
python3 -c "
import depthai as dai
with dai.Device() as device:
    calib = device.readCalibration()
    calib.eepromToJsonFile('oak_factory_calibration.json')
print('saved oak_factory_calibration.json')
"
```

**A.1b — Path A, try first (2026-10-01 decision, `research-log.md` #10):**
Luxonis's official `calibrate.py` (from `luxonis/depthai`) with a ChArUco
board, 13-20 shots at 30cm-2m across varied angles, flashed straight to the
OAK-D's EEPROM. This stays 100% consistent with the OAK-D's on-board SGBM
stereo pipeline, unlike a calibration computed externally and only applied
in post. See `experiments/h4_point_source_pnp_feasibility/protocol.md`
A.1b for the full write-up.

**A.2 — Path B, cross-check regardless of Path A's result.** Capture the
pose grid in `protocol.md` Part A.2 (9x6 board, 40 mm squares, 32 shots
across 1.0/2.0/3.5 m and varied tilts), then run OpenCV mono + stereo
calibration as described there (`cv2.calibrateCamera` per camera, then
`cv2.stereoCalibrate` with `CALIB_FIX_INTRINSIC`, then `cv2.stereoRectify`).
Compare the recovered baseline/focal length against Path A's — a large
mismatch flags a physical problem (loose mount, etc.), not just calibration
noise. There isn't a canned script for this step yet — ask for one if you
want it before shooting.

**A.3 — Gate 0 acceptance check**, using the new rectification: record a few
seconds of a static scene (no light sources), extract one representative
left/right pair, then:

```bash
python3 src/check_rectification.py path/to/static_left.png path/to/static_right.png
```

Read the printed `GATE 0: PASS` / `GATE 0: FAIL`. On FAIL, fix the
calibration or rig mount before doing anything else — do not proceed to
step 2 and do not try to "correct for it" post hoc.

If you already have a rosbag2 recording and want to pull sample stereo pairs
out of it first (mirrors how the old bag was audited):

```bash
python3 src/extract_stereo_samples.py path/to/your.db3 ./samples --samples 20
```

### 2. Point-source capture (once Gate 0 passes)

Follow `experiments/h4_point_source_pnp_feasibility/capture_plan.md`: 4
non-collinear, non-coplanar LED sources, surveyed positions written into
`config/point_source_map.yaml` (copy from `point_source_map.template.yaml`),
then the clear -> low -> medium -> high haze + occlusion-sweep run sequence
in that file.

### 3. After capture

Log what happened in `research-log.md` (new dated entry, same convention as
existing ones — pre-register before you look at results where practical) and
update `_STATUS.md`'s `next_action`/`blocker`.

## Layout

| Path | What |
|---|---|
| `_STATUS.md` | current state, next action, blocker |
| `research-log.md` | dated, append-only decision/result log |
| `findings.md` | structured summary: key results, lessons, open questions |
| `beam_line_constraint_model.md` | beam-line measurement model (fallback/degraded-mode path) |
| `config/*.template.yaml` | copy to the non-`.template` name after surveying |
| `experiments/h1_beam_line_feasibility/` | beam-line design + real/synthetic feasibility runs |
| `experiments/h2*/`, `h3*/` | synthetic centerline extraction and pose-fusion validation |
| `experiments/h4_point_source_pnp_feasibility/` | primary claim: point-source PnP, protocol + capture plan + data logging convention |
| `experiments/h5_point_source_pose_synthetic/` | synthetic P3P/PnP pose validation (4/3/2-source occlusion sweep) run before `h4`'s real capture |
| `experiments/h6_sim_estimator/` | simulated point/beam estimator comparison: protocols, pipeline, results |
| `media/sim/` | rendered simulation videos (H.264, playable on GitHub) |
| `src/` | shared processing/diagnostic scripts |
| `experiments/h6_sim_estimator/` | Unreal-render ESKF study H6–H19 (points, beams, association rules, noise basis, hand-derivation checks); entry points `analysis.md`, `실험보고서_점빔관측_종합.md`, `pipeline/verify_abstract.py` |
| `paper/` | PLANS 2027 abstract (`PLANS_초록_최종_산란매질_빔관측.md`), paste-ready text, post-submission plan, backups in `_archive/` (see its `README.md`) |
| `unreal_sim_setup.md` | Unreal scene, layouts L1/L2, trajectories T1–T6, simulator repo pointers |
| `literature/` | reference PDFs and notes |
| `to_human/` | notes addressed to the user |
