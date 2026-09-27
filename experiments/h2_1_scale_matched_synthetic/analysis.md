# H2.1 Analysis — Scale-Matched Candidate Initialization

**Run:** `run_003`  
**Result:** supported under the controlled synthetic model.

With the only locked change—Gaussian smoothing of the high-pass candidate image at sigma 2 px—the
projection-distribution multi-centroid estimator had median angle errors of:

| Noise sigma (DN) | Multi-centroid | Hough baseline |
|---:|---:|---:|
| 4 | 0.0055 deg | 0.2730 deg |
| 8 | 0.0053 deg | 27.9072 deg |
| 16 | 0.0119 deg | 49.2491 deg |
| 28 | 0.0306 deg | 53.9936 deg |
| 40 | 0.0391 deg | 52.2983 deg |

The reported angular one-sigma uncertainty also increased monotonically across this sweep (0.0059 ->
0.0379 deg), consistent with the intended confidence signal. The H2.1 success criterion is met.

This is only an implementation/conditioning result: the simulator has one known-width beam and lacks the
diffuse plumes, saturation, clutter, and multiple scattering found in the real bag. The next front-end test
must therefore be controlled real active-beam imagery, not a claim of real-world robustness.

Artifacts: `results/summary.json`, `results/angle_error_vs_noise.png`, `results/example_multicentroid.png`.
