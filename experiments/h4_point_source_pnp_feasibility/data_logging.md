# Data Logging Convention — ROS2 Capture (H4)

Companion to `protocol.md` (methodology/gates) and `capture_plan.md` (physical
layout, run sequence). This file defines how each run actually gets recorded
and organized on disk, so runs stay comparable and traceable across a full
capture session. New capture stays on the same stack as the original dataset
(`tae1_0.db3`): ROS2 + `ros2 bag record`, not a standalone script.

## Recording stack

- OAK-D ROS2 driver (whatever package is already set up on the NUC, e.g.
  `depthai-ros`), publishing at minimum:
  - `/left/image_raw`, `/right/image_raw` — **raw**, not the on-board
    rectified output. `protocol.md` A.2 step 5 already flags this: the
    on-board rectification is exactly what produced the unverified
    `tae1_0.db3` streams in `research-log.md` #7, so apply the Gate-0-passed
    calibration in post instead of trusting the node's own rectification.
  - `/left/camera_info`, `/right/camera_info`
  - `/tf_static` (camera/IMU extrinsics)
- VectorNav ROS2 driver, publishing `/vectornav/imu`.

## What to record

Use an explicit topic list, not `-a` — keeps bags comparable to
`tae1_0.db3`'s topic set and avoids pulling in unrelated topics:

```bash
ros2 bag record -o <run_id> \
  /left/image_raw /right/image_raw \
  /left/camera_info /right/camera_info \
  /vectornav/imu /tf_static
```

Before recording, confirm all five topics are actually publishing
(`ros2 topic hz <topic>`) — an empty or stalled topic silently produces a
short/empty bag, which is how `/tf` ended up at 0 messages in the original
dataset (`_STATUS.md`'s data audit).

## Run ID / directory naming convention

Format: `YYYYMMDD_<phase>_<condition>_<seq>`. This maps 1:1 onto
`capture_plan.md`'s run sequence so the folder name alone says which step of
the plan it satisfies:

| Run ID pattern | Capture plan step |
|---|---|
| `YYYYMMDD_gate0_static_NN` | Run sequence step 1 — static, no sources, clear air |
| `YYYYMMDD_stage0_clear_allon_NN` | Step 2 — clear air, all 4 on |
| `YYYYMMDD_haze_low_allon_NN` | Step 3 — low haze, all 4 on |
| `YYYYMMDD_haze_medium_allon_NN` (`NN` 01-05) | Step 4 — medium haze, all 4 on, x5 |
| `YYYYMMDD_haze_medium_occl3_off-<src_id>_NN` | Step 5a — 3-of-4, rotate which is off (4 sub-runs) |
| `YYYYMMDD_haze_medium_occl2_pair-<id>-<id>_NN` | Step 5b — 2-of-4 (most- and least-separated pair) |
| `YYYYMMDD_haze_high_allon_NN` | Step 6 — high haze, all 4 on, stress test |
| `YYYYMMDD_haze_medium_sourcesoff_NN` | Step 7 — medium haze, sources off, fog-only control |

Calibration captures (Path A's ChArUco shots, Path B's checkerboard grid) are
not `ros2 bag`s — Path A is managed by Luxonis's `calibrate.py`, Path B is
raw image pairs. Keep them under `YYYYMMDD_calib_pathA/` and
`YYYYMMDD_calib_pathB/` respectively, next to the bag directories, so a full
session's captures stay in one place chronologically.

## Per-run metadata sidecar

Next to each bag directory, write `<run_id>.meta.yaml`:

```yaml
run_id: 20261005_haze_medium_occl3_off-src01_03
timestamp_utc: 2026-10-05T09:14:00Z
haze_level: medium
haze_reference_contrast: 0.42   # Michelson contrast from capture_plan.md's
                                  # reference target, measured just before
                                  # this run
sources_on: [src_02, src_03, src_04]
sources_off: [src_01]
notes: ""
```

This is what fills `_STATUS.md`'s original gap #3 ("연무 농도의 정량 기록
없음") with an actual number per run, and keeps the occlusion sweep auditable
without relying on the folder name or memory alone.

## After each run

1. `ros2 bag info <run_id>` before moving to the next condition — confirms
   message counts/rates look sane (matches the expected ~20 Hz stereo /
   ~100 Hz IMU rates from the original audit). Catch a bad run here, not
   during later analysis.
2. Write the `.meta.yaml` immediately, not reconstructed from memory later.
3. Bags are too large for this git repo (same reason `tae1_0.db3` isn't
   tracked — see `README.md`). Keep them on the NUC / external storage, and
   reference the run ID (not a raw path, which won't resolve on other
   machines) in the matching `research-log.md` entry.
4. **Notion mirror — local first, always.** `research-log.md` is canonical;
   the Notion dashboard's "실험 진행 현황" subpage
   (https://app.notion.com/p/3ea42e9f7cb281969caae61934c695de) is a mirror of
   it, same as `AGENTS.md`'s local-is-canonical rule for `_STATUS.md`. Do not
   write a new run's results into that Notion page directly from the Ubuntu
   side. The sequence is: write the `research-log.md` entry here → `git push`
   → (on the machine holding the BRAIN vault) `git pull`, then copy the same
   entry into that Notion subpage. Writing Notion first and backfilling local
   later is backwards and will drift.
