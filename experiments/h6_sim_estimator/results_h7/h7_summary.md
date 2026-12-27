## H7-0 replication of the problem (R0 on fresh seeds 100-129): divergent seeds summed over 7 medium conditions x (B1, B2); criterion >= 16
- R0 total = 43 -> MET

## Divergent seeds (pos RMSE > 0.5 m) per cell, fresh seeds
| run | est | R0 | R1 | R2 |
|---|---|---|---|---|
| medium_repeat2 | B1 | 3 | 0 | 0 |
| medium_repeat2 | B2 | 4 | 0 | 0 |
| medium_pair_wide | B1 | 0 | 0 | 0 |
| medium_pair_wide | B2 | 1 | 0 | 0 |
| medium_pair_narrow | B1 | 7 | 0 | 0 |
| medium_pair_narrow | B2 | 10 | 0 | 0 |
| medium_missing1 | B1 | 0 | 0 | 0 |
| medium_missing1 | B2 | 0 | 0 | 0 |
| medium_missing2 | B1 | 0 | 0 | 0 |
| medium_missing2 | B2 | 0 | 0 | 0 |
| medium_missing3 | B1 | 2 | 0 | 0 |
| medium_missing3 | B2 | 5 | 0 | 0 |
| medium_missing4 | B1 | 3 | 0 | 0 |
| medium_missing4 | B2 | 8 | 0 | 0 |
| high_all4 | B1 | 9 | 12 | 8 |
| high_all4 | B2 | 14 | 15 | 10 |
| low_all4 | B1 | 0 | 0 | 0 |
| low_all4 | B2 | 0 | 0 | 0 |
| clear_all4 | B1 | 0 | 0 | 0 |
| clear_all4 | B2 | 0 | 0 | 0 |

## H7-1: every one of the 14 medium cells has <= 2/30 divergent seeds
- R1: max cell = 0, cells above 2: [] -> SUPPORTED
- R2: max cell = 0, cells above 2: [] -> SUPPORTED

## H7-2: no accuracy harm (median over 30 fresh seeds, R/R0 <= 1.1) in clear, low, medium_repeat2
- R1: cells with ratio > 1.1: [] -> SUPPORTED
- R2: cells with ratio > 1.1: [] -> SUPPORTED

## H7-3: high_all4, R2 has <= 5/30 divergent seeds for both B1 and B2
- R2: B1 8, B2 10 -> NOT SUPPORTED; R1 (reported): B1 12, B2 15; R0: B1 9, B2 14

## H7-4 (descriptive): initial error doubled (0.10 m, 2 deg, prior doubled), divergent seeds
| run | est | R0 | R1 | R2 |
|---|---|---|---|---|
| medium_repeat2 | B1 | 8 | 2 | 2 |
| medium_repeat2 | B2 | 9 | 2 | 2 |
| high_all4 | B1 | 18 | 19 | 21 |
| high_all4 | B2 | 19 | 19 | 18 |

## C0 control: accepted point updates with no active source (max over seeds)
- R0: gate0 B1 0, gate0 B2 0, medium_off B1 0, medium_off B2 0
- R1: gate0 B1 0, gate0 B2 0, medium_off B1 0, medium_off B2 0
- R2: gate0 B1 0, gate0 B2 0, medium_off B1 0, medium_off B2 0

## Medians (pos m / att deg) for reference, fresh seeds
| run | est | R0 | R1 | R2 |
|---|---|---|---|---|
| medium_repeat2 | B1 | 0.022 / 0.91 | 0.022 / 0.89 | 0.022 / 0.91 |
| medium_repeat2 | B2 | 0.016 / 0.73 | 0.015 / 0.65 | 0.016 / 0.68 |
| medium_pair_wide | B1 | 0.019 / 0.68 | 0.019 / 0.64 | 0.024 / 0.81 |
| medium_pair_wide | B2 | 0.025 / 0.26 | 0.024 / 0.25 | 0.032 / 0.26 |
| medium_pair_narrow | B1 | 0.024 / 0.93 | 0.023 / 0.85 | 0.024 / 0.87 |
| medium_pair_narrow | B2 | 0.007 / 0.35 | 0.007 / 0.32 | 0.007 / 0.33 |
| medium_missing1 | B1 | 0.040 / 1.71 | 0.040 / 1.71 | 0.045 / 2.26 |
| medium_missing1 | B2 | 0.036 / 1.49 | 0.036 / 1.49 | 0.059 / 1.61 |
| medium_missing2 | B1 | 0.041 / 1.55 | 0.040 / 1.53 | 0.049 / 1.68 |
| medium_missing2 | B2 | 0.031 / 1.15 | 0.030 / 1.13 | 0.039 / 1.18 |
| medium_missing3 | B1 | 0.026 / 1.28 | 0.026 / 1.27 | 0.036 / 1.79 |
| medium_missing3 | B2 | 0.011 / 0.54 | 0.011 / 0.52 | 0.011 / 0.55 |
| medium_missing4 | B1 | 0.023 / 0.97 | 0.023 / 0.94 | 0.023 / 0.95 |
| medium_missing4 | B2 | 0.018 / 0.79 | 0.018 / 0.78 | 0.018 / 0.78 |
| high_all4 | B1 | 0.217 / 2.67 | 0.232 / 2.65 | 0.128 / 2.27 |
| high_all4 | B2 | 0.179 / 1.57 | 0.380 / 1.57 | 0.186 / 1.30 |
| low_all4 | B1 | 0.012 / 0.54 | 0.012 / 0.54 | 0.012 / 0.54 |
| low_all4 | B2 | 0.012 / 0.53 | 0.012 / 0.53 | 0.012 / 0.53 |
| clear_all4 | B1 | 0.005 / 0.23 | 0.005 / 0.23 | 0.005 / 0.22 |
| clear_all4 | B2 | 0.005 / 0.23 | 0.005 / 0.23 | 0.005 / 0.22 |