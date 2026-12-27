B0 (T4, medians over seeds): pos 0.470 m, att 0.53 deg

## H10-4 (descriptive) grid: median pos [m] / att [deg] ; divergent /30 ; usable(B1,B2)
| fog | intensity | run | B1 pos/att | B2 pos/att | att ratio B2/B1 | div B1/B2 | usable B1/B2 |
|---|---|---|---|---|---|---|---|
| 0.01 | 500 | env_f010_i0500 | 0.004 / 0.07 | 0.004 / 0.07 | 1.033 | 0/0 | 1/1 |
| 0.01 | 1500 | low_all4 | 0.005 / 0.16 | 0.005 / 0.16 | 1.013 | 0/0 | 1/1 |
| 0.01 | 4500 | env_f010_i4500 | 0.007 / 0.30 | 0.007 / 0.29 | 0.995 | 0/0 | 1/1 |
| 0.02 | 500 | env_f020_i0500 | 0.006 / 0.19 | 0.006 / 0.19 | 0.995 | 0/0 | 1/1 |
| 0.02 | 1500 | env_f020_i1500 | 0.009 / 0.39 | 0.010 / 0.40 | 1.025 | 0/0 | 1/1 |
| 0.02 | 4500 | env_f020_i4500 | 0.058 / 2.07 | 0.012 / 0.59 | 0.283 | 12/14 | 0/0 |
| 0.04 | 500 | env_f040_i0500 | 0.007 / 0.28 | 0.008 / 0.31 | 1.113 | 0/0 | 1/1 |
| 0.04 | 1500 | medium_repeat2 | 0.015 / 0.59 | 0.011 / 0.44 | 0.740 | 1/0 | 1/1 |
| 0.04 | 4500 | env_f040_i4500 | 1.586 / 2.63 | 0.354 / 1.05 | 0.398 | 17/15 | 0/0 |
| 0.08 | 500 | env_f080_i0500 | 0.011 / 0.50 | 0.011 / 0.45 | 0.913 | 0/0 | 1/1 |
| 0.08 | 1500 | env_f080_i1500 | 1.624 / 2.84 | 0.012 / 0.58 | 0.205 | 17/13 | 0/0 |
| 0.08 | 4500 | env_f080_i4500 | 0.022 / 0.82 | 0.011 / 0.44 | 0.533 | 7/5 | 0/0 |
| 0.12 | 500 | env_f120_i0500 | 0.015 / 0.58 | 0.010 / 0.44 | 0.758 | 1/0 | 1/1 |
| 0.12 | 1500 | high_all4 | 1.523 / 2.64 | 0.356 / 1.07 | 0.404 | 17/15 | 0/0 |
| 0.12 | 4500 | env_f120_i4500 | 0.031 / 1.09 | 0.013 / 0.51 | 0.465 | 6/5 | 0/0 |
| 0.25 | 1500 | env_f0250_i1500 | 0.023 / 0.88 | 0.011 / 0.43 | 0.493 | 7/5 | 0/0 |
| 0.25 | 4500 | env_f0250_i4500 | 0.039 / 1.66 | 0.017 / 0.76 | 0.459 | 0/0 | 1/1 |
| 0.5 | 1500 | env_f0500_i1500 | 0.738 / 1.57 | 1.869 / 1.43 | 0.910 | 16/20 | 0/0 |
| 0.5 | 4500 | env_f0500_i4500 | 0.419 / 2.43 | 0.060 / 0.73 | 0.300 | 14/6 | 0/0 |
| 1.0 | 1500 | env_f1000_i1500 | 0.189 / 1.86 | 0.241 / 0.87 | 0.469 | 10/10 | 0/0 |
| 1.0 | 4500 | env_f1000_i4500 | 0.208 / 1.71 | 0.886 / 0.83 | 0.482 | 11/24 | 0/0 |

## H10-1 texture death (off-map renders): corners_f100 at fog 1.0 <= 0.5 x corners_f100 at fog 0
- gate0: fog 0, corners_f100 140 (1.00 x fog-0), frac_alive_at_399 0.314, median survival 121.500000
- medium_off: fog 0.04, corners_f100 141 (1.01 x fog-0), frac_alive_at_399 0.298, median survival 120.000000
- envoff_f0250: fog 0.25, corners_f100 142 (1.01 x fog-0), frac_alive_at_399 0.310, median survival 122.000000
- envoff_f0500: fog 0.5, corners_f100 144 (1.03 x fog-0), frac_alive_at_399 0.306, median survival 122.500000
- envoff_f1000: fog 1, corners_f100 140 (1.00 x fog-0), frac_alive_at_399 0.293, median survival 120.500000
- -> NOT SUPPORTED (fog 1.0 corners 140 vs 140)

## H10-2 operating region: fog <= 0.04 x 3 intensities (9 cells), B1 and B2 both usable in >= 8 of 9 cells
- cells with both usable: 7/9 -> NOT SUPPORTED

## H10-3 texture-dead regime: at the lowest fog in {0.25, 0.5, 1.0} where texture corners <= 0.5 x fog-0, B1 usable in at least one intensity
- texture not dead within the tested range: H10-3 not evaluable