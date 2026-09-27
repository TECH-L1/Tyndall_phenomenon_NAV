# H3 Protocol — Beam-Line Pose MAP Update

**Status:** locked before execution (2026-08-28)  
**Type:** confirmatory synthetic estimator experiment

## Hypothesis

H3: Given two surveyed, non-parallel 3D beam axes observed in synchronized stereo and a realistic IMU-derived pose prior, covariance-aware beam-line reprojection factors reduce position and attitude error versus the prior alone.

## Setup

- calibrated stereo pair, known intrinsics and baseline;
- two static non-parallel Pluecker world lines;
- simulated true camera pose;
- Gaussian line-parameter observations generated from the forward model;
- perturbed IMU prior; and
- MAP optimization over six pose increments using prior + line residuals.

## Baselines

1. IMU prior only.
2. IMU prior + one beam observed by stereo.
3. IMU prior + two non-parallel beams observed by stereo.

## Metrics

- position error norm (m);
- attitude geodesic error (deg);
- optimizer success rate;
- NIS of the line residuals.

## Interpretation rule

This validates only implementation and geometry under the assumed noise model. It does not substitute for real-haze navigation evidence or alter H1's current-bag result.
