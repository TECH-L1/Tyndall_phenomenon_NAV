# H2 Protocol — Projection-Distribution Centerline Extraction

**Status:** locked before execution (2026-08-28)  
**Type:** confirmatory synthetic experiment

## Hypothesis

H2: Under controlled beam width, contrast, and additive noise, transverse projection-distribution multi-centroid fitting yields lower line-angle jitter than a threshold + Hough baseline, while returning an uncertainty that increases as SNR degrades.

## Synthetic image model

Each image contains one finite beam centerline plus a low-frequency background and Gaussian sensor noise. At sampled longitudinal coordinates `s_i`, the transverse radiance profile is Gaussian with controllable amplitude, width, and center perturbation. Distractor lines and blob sources are added in a held-out stress condition.

## Baseline and proposal

1. **Baseline:** Canny + probabilistic Hough transform; select the longest segment.
2. **Proposal:** PCA initial axis -> transverse projected profiles -> robust weighted centroids -> weighted TLS line and bootstrap covariance.

## Metrics

- absolute line-angle error (degrees);
- signed normal-offset error (pixels);
- error versus reported one-sigma uncertainty calibration;
- accepted detection rate;
- failure label under blob-only and clutter cases.

## Prediction and gate

At moderate SNR, the proposal should have lower median angle error than Hough and a monotonic increase in reported uncertainty as noise rises. If not, the front-end claim must be narrowed before controlled hardware data collection.
