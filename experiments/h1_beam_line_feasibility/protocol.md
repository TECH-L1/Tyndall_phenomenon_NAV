# H1 Protocol — Stereo Beam-Line Feasibility

**Status:** locked before execution (2026-08-28)  
**Type:** confirmatory feasibility experiment  
**Data:** `D:\07_datasets\Tyndall phenomenon\tae1_0.db3`

## Hypothesis

H1: A laterally scattered beam yields a temporally persistent, stereo-consistent 2D centerline with finite covariance in enough frames of `tae1_0.db3` to justify a beam-line measurement factor.

## Prediction

Among uniformly sampled synchronized stereo pairs, at least one temporally contiguous candidate track will exhibit:

- a non-saturated bright elongated ROI in both cameras;
- a fitted line with finite `Sigma_ell` and at least 40 px visible length;
- stable image-line orientation after allowance for camera motion; and
- valid left/right matching consistent with rectified stereo geometry or a common source endpoint.

The initial **go/no-go gate** is qualitative plus quantitative: a candidate must be visible in at least 10 consecutive sampled frames and pass the front-end gates in both cameras. The exact accepted-pair rate is exploratory because this bag was not collected to this protocol.

## Baselines

1. Hough/RANSAC line from thresholded bright pixels.
2. Projection-distribution multi-centroid weighted TLS line.

## Measurements

- accepted candidate count and rate;
- visible line length in pixels;
- fitted `theta`, `rho`, residual RMS, and covariance eigenvalues;
- temporal angular/offset jitter;
- stereo source/line association validity;
- failure label: no beam, saturation, blob-only, flare, fragmented beam, or stereo mismatch.

## Anti-leakage / interpretation rules

- Do not tune thresholds based on a desired navigation result; record changes in `analysis.md`.
- Do not claim absolute pose accuracy, because the bag has no ground truth.
- Do not treat same-beam centroids as independent VIO features.
- H1 support means only that a usable *image measurement* exists; it does not validate H3 navigation improvement.

## Execution plan

1. Decode uniform stereo samples from the rosbag and render contact sheets.
2. Visually locate likely beam/source intervals.
3. Run a deterministic initial centerline extractor on candidate ROIs.
4. Record results, perform an outer-loop decision: deepen, pivot, or collect new controlled data.
