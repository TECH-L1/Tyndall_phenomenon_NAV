# H1 Analysis — Initial Stereo Data Audit

**Run:** `run_001`  
**Type:** confirmatory data-audit result  
**Date:** 2026-08-28

## Execution

- Decoded all 1,658 left and 1,658 right `sensor_msgs/Image` messages from `tae1_0.db3` using `rosbags`.
- Uniformly sampled 24 left frames and timestamp-nearest right frames.
- Wrote full-resolution 1280 x 800 stereo samples, contact sheets, and timestamp manifest to `results/samples/`.
- Right-minus-left timestamp offset in this audit: min 0.252 ms, median 0.973 ms, max 4.015 ms.

## Result

The sampled sequence consistently contains:

- a bright source/blob near the floor at the lower-left region;
- a smoke/fog plume whose shape and density change substantially;
- a calibration target, checkerboard floor, and ordinary structural image edges.

It does **not** visibly contain a narrow, persistent, directionally identifiable collimated beam whose
centerline can be separated from the plume in both cameras. The bright source is frequently saturated and the
surrounding scattering is diffuse, not a single tube-like radiance ridge. A line detector applied without a
physical beam candidate would mostly fit checkerboard/furniture edges or plume boundaries, which would not test
the proposed observation model.

## H1 decision

**H1 is inconclusive for the current bag and fails the v0.1 go/no-go gate for beam-line extraction.**

This is not evidence that the method is false. It establishes that `tae1_0.db3` lacks the required optical
excitation/visibility for a valid confirmatory test. The correct pivot is a controlled active-beam capture,
not threshold tuning on this bag.

## Consequences for the end-to-end program

1. Retain the current bag for IMU/stereo ingestion, haze robustness baselines, and point-source/plume failure
   analysis only.
2. Do not start a pose-estimator experiment using a line synthesized from scene edges; that would invalidate the
   research claim.
3. Make a controlled dataset the next required artifact: at least two non-parallel, surveyed collimated beams;
   fixed manual exposure/gain; camera calibration; clear/haze repetitions; and a trajectory reference.
4. Before capture, unit-test the centerline extractor on synthetic beam images, then use real beam frames as the
   next H1 confirmatory run.

## Artifacts

- left contact sheet: `results/samples/contact_sheet_left.png` (not tracked)
- right contact sheet: `results/samples/contact_sheet_right.png` (not tracked)
- timestamp manifest: `results/samples/manifest.json` (not tracked)
- [decoder](../../src/extract_stereo_samples.py)
