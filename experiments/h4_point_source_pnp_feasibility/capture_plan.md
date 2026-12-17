# H4 Concrete Capture Plan — Room Layout, Sources, Run Sequence

Companion to `protocol.md` (methodology and gates) and `data_logging.md`
(how each run below actually gets recorded and named on disk). This file is
the physical instantiation: where things sit, what order runs happen in, and
how the world frame is fixed. Distances below are parametrized around the
existing scene's 1-4 m working volume; adjust to the actual room but keep the
*relative* spread and non-planarity rules — those are what make PnP
well-conditioned, not the absolute numbers.

## World frame

Reuse the existing floor checkerboard / calibration target already in the
scene (per `_STATUS.md`: "체커보드 바닥, 캘리브레이션 타깃"). Fix the origin
at one known, marked corner of that board: X along its rows, Y along its
columns, Z up. Record this choice once in `point_source_map.yaml`'s
`world_frame` field so it is unambiguous later. Both `beam_map.yaml` (if beams
are added later) and `point_source_map.yaml` must share this same frame.

## Haze density reference (fills `_STATUS.md` gap #3)

Place a fixed high-contrast reference (a printed black/white edge or a
Michelson-style bar target) at a known distance from the camera, visible in
every run including high haze. Before each condition, record its apparent
contrast (simple pixel-intensity Michelson contrast from a still frame) as
the quantitative haze-level tag — this is the "얼마나 나쁜가"의 분모" this
track has been missing since `_STATUS.md`'s first audit.

Run the fog machine for 30-60 s before each haze condition and let it settle
into a roughly uniform fill rather than shooting into a fresh, turbulent
plume — turbulent, spatially non-uniform haze is exactly the condition
`beam_line_constraint_model.md` 3.2 flags as breaking the single-scattering
approximation.

## Source mounts

Four independently switchable LED point sources (needed for the occlusion
sweep), each on its own small clamp/tripod so it can be repositioned and
surveyed independently.

| ID | Color (human label only, not used for ID — monochrome stereo, `protocol.md` B.2) | Placement (relative to camera start position) | Why |
|---|---|---|---|
| `src_01` | red | near, left, ~1.5 m depth | near/left anchor |
| `src_02` | green | near, right, ~1.5 m depth, different lateral offset than src_01 | near/right anchor, breaks left-right symmetry |
| `src_03` | blue | far, center, ~3.0 m depth | depth spread — this is what fixes translation-along-view-axis, the weakest mode in the beam-line table |
| `src_04` | white | mid-depth (~2.2 m), different **height** than the other three | breaks coplanarity — without this, all 4 points can sit near one plane and PnP degenerates |

Survey each with tape measure or laser distance meter against the world-frame
origin; target `survey_std_m: 0.005` as in the template. Do not eyeball
positions — write measured numbers into `point_source_map.yaml` before the
first run.

## Camera / robot path

Reuse the UGV (or handheld rig) already used for the existing dataset. One
repeatable path, run identically across every condition so results are
comparable:

1. 5 s static at a fixed start point (IMU bias init, per protocol.md Part E).
2. ~1-2 m straight traverse while yawing ±20°, keeping all 4 sources in the
   combined stereo FOV throughout.
3. Return to the start point along the same line.

Hold every occlusion configuration (Part C's 4/3/2-source rows) for at least
3 continuous seconds within this path, not as a separate static shot.

## Run sequence

Order matters — cheapest diagnostic first, so a bad setup is caught before
the session is spent:

1. **Static, no sources, clear air.** Gate 0 check (protocol.md A.3). Must
   pass before anything below is attempted.
2. **Clear air, all 4 on**, full path. Confirms permutation-PnP correspondence
   with no haze confound, and gives the best-case (highest-SNR) PnP accuracy
   number to compare everything else against.
3. **Low haze, all 4 on**, full path.
4. **Medium haze, all 4 on**, full path — repeat 5x (primary operating
   point; matches `h1`'s repetition count for its primary condition).
5. **Medium haze, occlusion sweep** — 3-of-4 on (4 sub-runs, rotate which
   source is off), then 2-of-4 on for the most-separated pair and the
   least-separated pair (2 sub-runs). This is the direct test of the
   graceful-degradation claim from the observability table.
6. **High haze, all 4 on**, full path — stress test.
7. **Medium haze, all sources off**, full path — fog-only control, isolates
   what the sources add from what haze alone does to background texture
   (mirrors `h1`'s "medium haze / off" row).

## Ground truth note

If no motion-capture rig is available: the clear-air run (step 2) can be
cross-checked with PnP against the floor checkerboard's own corners, since
it is still visible without haze — a free, no-extra-equipment GT check for
that one condition. It does not help once haze hides the floor board, so
haze runs still need the surveyed-path / external-tracking fallback in
`protocol.md` Part D.
