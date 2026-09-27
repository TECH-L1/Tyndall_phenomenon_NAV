# H2 Analysis — Raw Projection-Distribution Initialization

**Run:** `run_002`  
**Result:** mechanism identified; raw initializer not retained.

The raw high-pass percentile implementation was excellent only at low noise (median angle error 0.006 deg at
4 DN), then failed sharply: 1.406 deg at 8 DN, 31.812 deg at 16 DN, and over 50 deg at higher noise.
The Hough baseline also failed in the same regime, but the proposed front end's candidate selection was not
robust enough for use on real haze imagery.

The failure mechanism is specific: high-percentile raw high-pass pixels become isolated noise extrema before
they represent the several-pixel-wide beam ridge. This led to the pre-registered H2.1 scale-matched follow-up.

Artifacts: `results/summary.json`, `results/angle_error_vs_noise.png`.
