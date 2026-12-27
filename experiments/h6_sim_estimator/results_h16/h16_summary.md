# H16 (seeds 1100-1129, measured IMU noise, matched Q, R1, sigma_px 1 px)

## Part 1: beam gain, medium_pair_wide and medium_pair_narrow x 4 trajectories (8 cells). ratio = median attitude RMSE of B2 / of B1

| trajectory | run | B1 att | B2-A ratio | B2-S1 ratio | B2-S4 ratio | B2-S14 ratio |
|---|---|---|---|---|---|---|
| T1 | medium_pair_wide | 0.620 | 0.416 | 0.437 | 0.450 | 0.453 |
| T1 | medium_pair_narrow | 0.808 | 0.568 | 0.691 | 0.541 | 0.661 |
| T2 | medium_pair_wide | 0.663 | 0.248 | 0.260 | 0.236 | 0.247 |
| T2 | medium_pair_narrow | 1.998 | 0.442 | 0.484 | 0.451 | 0.492 |
| T3 | medium_pair_wide | 1.910 | 0.344 | 0.371 | 0.349 | 0.375 |
| T3 | medium_pair_narrow | 2.403 | 0.154 | 0.150 | 0.156 | 0.155 |
| T4 | medium_pair_wide | 0.816 | 0.350 | 0.383 | 0.337 | 0.366 |
| T4 | medium_pair_narrow | 1.888 | 0.238 | 0.260 | 0.243 | 0.260 |

- H16-0 baseline A ratio <= 0.5 in 7/8 cells (needs >= 4) -> PREMISE REPLICATED
- H16-1 S1: ratio lower than A in 1/8 cells (needs >= 6), median of ratio_S1/ratio_A = 1.086 (needs <= 0.90) -> NOT SUPPORTED
- H16-2 S4: ratio lower than A in 3/8 cells (needs >= 6), median of ratio_S4/ratio_A = 1.014 (needs <= 0.90) -> NOT SUPPORTED
- H16-3 S14: ratio lower than A in 1/8 cells (needs >= 6), median of ratio_S14/ratio_A = 1.090 (needs <= 0.90) -> NOT SUPPORTED
- H16-4 A: position ratio B2/B1 <= 1.5 in 8/8 cells (needs >= 7; max 1.20) -> SUPPORTED
- H16-4 S1: position ratio B2/B1 <= 1.5 in 8/8 cells (needs >= 7; max 1.17) -> SUPPORTED
- H16-4 S4: position ratio B2/B1 <= 1.5 in 8/8 cells (needs >= 7; max 1.19) -> SUPPORTED
- H16-4 S14: position ratio B2/B1 <= 1.5 in 8/8 cells (needs >= 7; max 1.15) -> SUPPORTED

## Part 2: centre-offset robustness, T1 (offset applied to the detected centre, which feeds the point measurement and, for A and S4, the beam origin)

### medium_pair_narrow: median attitude RMSE [deg]: B1, then B2 per setting; ratio B2/B1 in brackets
| offset | B1 | B2-A | B2-S1 | B2-S4 | B2-S14 |
|---|---|---|---|---|---|
| none 0 px | 0.808 | 0.459 [0.57] | 0.558 [0.69] | 0.438 [0.54] | 0.535 [0.66] |
| u 1 px | 0.874 | 0.767 [0.88] | 0.889 [1.02] | 0.756 [0.87] | 0.875 [1.00] |
| u 2 px | 0.936 | 1.143 [1.22] | 1.264 [1.35] | 1.138 [1.22] | 1.255 [1.34] |
| u 5 px | 1.162 | 2.312 [1.99] | 2.423 [2.09] | 2.316 [1.99] | 2.428 [2.09] |
| v 2 px | 0.970 | 1.134 [1.17] | 1.224 [1.26] | 1.091 [1.12] | 1.183 [1.22] |
| v 5 px | 1.237 | 2.424 [1.96] | 2.493 [2.02] | 2.376 [1.92] | 2.444 [1.98] |

### medium_repeat2: median attitude RMSE [deg]: B1, then B2 per setting; ratio B2/B1 in brackets
| offset | B1 | B2-A | B2-S1 | B2-S4 | B2-S14 |
|---|---|---|---|---|---|
| none 0 px | 0.929 | 0.684 [0.74] | 0.661 [0.71] | 0.686 [0.74] | 0.662 [0.71] |
| u 1 px | 0.749 | 0.453 [0.60] | 0.453 [0.60] | 0.449 [0.60] | 0.448 [0.60] |
| u 2 px | 0.586 | 0.445 [0.76] | 0.513 [0.88] | 0.432 [0.74] | 0.509 [0.87] |
| u 5 px | 0.443 | 2.572 [5.81] | 2.760 [6.23] | 2.583 [5.83] | 2.775 [6.26] |
| v 2 px | 1.035 | 0.748 [0.72] | 0.701 [0.68] | 0.749 [0.72] | 0.706 [0.68] |
| v 5 px | 1.338 | 1.140 [0.85] | 1.086 [0.81] | 1.147 [0.86] | 1.080 [0.81] |

- premise (descriptive): A ratio at 2 px: horizontal 1.22, vertical 1.17
- H16-5 S1 ratio <= 0.5 at 2 px horizontal and vertical: 1.35, 1.26 -> NOT SUPPORTED
- H16-6 S1 attitude at 0 px <= 1.1 x A: 0.558 vs 0.459 (ratio 1.22) -> NOT SUPPORTED
- H16-7 S1 gain does not reverse at 5 px (B2/B1 <= 1.0 horizontal and vertical): 2.09, 2.02 -> NOT SUPPORTED

## Part 3: harm check, 4-source and 3-source medium fog (medium_repeat2, medium_missing3 x 4 trajectories = 8 cells), B2

- A: divergent per cell [0, 0, 0, 0, 0, 0, 0, 0] (max 0)
- S1: divergent per cell [0, 0, 0, 0, 0, 0, 0, 0] (max 0)
- S4: divergent per cell [0, 0, 0, 0, 0, 0, 0, 0] (max 0)
- S14: divergent per cell [0, 0, 0, 0, 0, 0, 0, 0] (max 0)
- H16-8 S1: divergent <= 3/30 in 8/8 cells (needs >= 7); median att and pos ratio to A <= 1.1 in 5/8 cells (needs >= 7; att 0.88-1.18, pos 0.86-1.23) -> NOT SUPPORTED
- H16-9 S4: divergent <= 3/30 in 8/8 cells (needs >= 7); median att and pos ratio to A <= 1.1 in 8/8 cells (needs >= 7; att 0.99-1.01, pos 0.99-1.02) -> SUPPORTED
- H16-10 S14: divergent <= 3/30 in 8/8 cells (needs >= 7); median att and pos ratio to A <= 1.1 in 5/8 cells (needs >= 7; att 0.87-1.15, pos 0.86-1.23) -> NOT SUPPORTED

| trajectory | run | B1 att | B2-A att | B2-S1 att | B2-S4 att | B2-S14 att |
|---|---|---|---|---|---|---|
| T1 | medium_repeat2 | 0.929 | 0.684 | 0.661 | 0.686 | 0.662 |
| T1 | medium_missing3 | 1.538 | 0.531 | 0.559 | 0.532 | 0.561 |
| T2 | medium_repeat2 | 0.523 | 0.451 | 0.454 | 0.458 | 0.460 |
| T2 | medium_missing3 | 1.310 | 0.467 | 0.464 | 0.464 | 0.456 |
| T3 | medium_repeat2 | 0.641 | 0.535 | 0.468 | 0.534 | 0.467 |
| T3 | medium_missing3 | 2.607 | 0.449 | 0.485 | 0.450 | 0.489 |
| T4 | medium_repeat2 | 0.499 | 0.380 | 0.449 | 0.375 | 0.435 |
| T4 | medium_missing3 | 1.551 | 0.482 | 0.532 | 0.481 | 0.529 |

## Part 4 (descriptive): high fog, divergent seeds of 30 per trajectory T1/T2/T3/T4

- sigma_px 1 px, B1: [7, 0, 5, 14]
- sigma_px 1 px, B2-A: [9, 0, 3, 11]
- sigma_px 1 px, B2-S1: [8, 1, 8, 13]
- sigma_px 1 px, B2-S4: [9, 1, 3, 11]
- sigma_px 1 px, B2-S14: [8, 0, 8, 13]
- sigma_px 3 px, B1: [0, 0, 2, 0]
- sigma_px 3 px, B2-A: [0, 0, 3, 0]
- sigma_px 3 px, B2-S1: [0, 0, 1, 0]
- sigma_px 3 px, B2-S4: [0, 0, 2, 0]
- sigma_px 3 px, B2-S14: [0, 0, 1, 0]