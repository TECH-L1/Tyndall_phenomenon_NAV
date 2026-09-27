# H2.1 Protocol — Scale-Matched Beam Candidate Initialization

**Status:** locked before execution (2026-08-28)  
**Type:** confirmatory follow-up to run_002

## Mechanistic motivation

H2 `run_002` showed that raw high-pass percentile selection is dominated by pixel-scale noise once the
noise tail exceeds the beam ridge tail. The synthetic beam has a transverse Gaussian width of 4 px, so
convolving the high-pass response at approximately that scale should increase beam-ridge SNR while
suppressing isolated noise extrema.

## Hypothesis

H2.1: Replacing raw candidate-axis initialization with a scale-matched Gaussian-smoothed high-pass image
will restore lower median angle error than Hough through the moderate-noise range, without hiding the
uncertainty increase at low SNR.

## Fixed change

Only candidate/weight image changes from `highpass` to `GaussianBlur(highpass, sigma=2 px)`.
Synthetic images, seed, thresholds, metrics, baseline, and number of trials remain identical to H2.

## Success criterion

At noise sigma 8 and 16 DN, multi-centroid median angle error is below Hough's and below 1 degree at
noise sigma 16. Failure means the front end needs directional/matched-filter detection rather than simple
scale matching.
