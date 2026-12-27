## H8-1 position bound (R1): median pos RMSE(B1) <= 0.25 x median pos RMSE(B0), clear/low/medium(4 sources), all trajectories (12 cells); criterion >= 11/12
- T1 clear_all4: B0 0.487 m, B1 0.005 m, ratio 0.011 -> PASS
- T1 low_all4: B0 0.487 m, B1 0.012 m, ratio 0.025 -> PASS
- T1 medium_repeat2: B0 0.487 m, B1 0.022 m, ratio 0.045 -> PASS
- T2 clear_all4: B0 0.459 m, B1 0.003 m, ratio 0.006 -> PASS
- T2 low_all4: B0 0.459 m, B1 0.011 m, ratio 0.024 -> PASS
- T2 medium_repeat2: B0 0.459 m, B1 0.017 m, ratio 0.038 -> PASS
- T3 clear_all4: B0 0.409 m, B1 0.002 m, ratio 0.006 -> PASS
- T3 low_all4: B0 0.409 m, B1 0.009 m, ratio 0.023 -> PASS
- T3 medium_repeat2: B0 0.409 m, B1 0.015 m, ratio 0.036 -> PASS
- T4 clear_all4: B0 0.460 m, B1 0.002 m, ratio 0.004 -> PASS
- T4 low_all4: B0 0.460 m, B1 0.005 m, ratio 0.012 -> PASS
- T4 medium_repeat2: B0 0.460 m, B1 0.014 m, ratio 0.030 -> PASS
- cells passed: 12/12 -> SUPPORTED

## H8-2 beam attitude aid (R1), 2 sources, medium: (a) att RMSE(B2) <= 0.5 x att RMSE(B1) in >= 4 of 8 cells; (b) pos RMSE(B2) <= 1.5 x pos RMSE(B1) in >= 7 of 8 cells
- T1 medium_pair_wide: att B1 0.643 B2 0.250 (ratio 0.388) PASS; pos B1 0.019 B2 0.025 (ratio 1.315) PASS
- T1 medium_pair_narrow: att B1 0.841 B2 0.329 (ratio 0.390) PASS; pos B1 0.023 B2 0.007 (ratio 0.321) PASS
- T2 medium_pair_wide: att B1 0.694 B2 0.122 (ratio 0.176) PASS; pos B1 0.032 B2 0.035 (ratio 1.089) PASS
- T2 medium_pair_narrow: att B1 2.117 B2 0.605 (ratio 0.286) PASS; pos B1 0.065 B2 0.016 (ratio 0.247) PASS
- T3 medium_pair_wide: att B1 2.210 B2 0.647 (ratio 0.293) PASS; pos B1 0.070 B2 0.031 (ratio 0.440) PASS
- T3 medium_pair_narrow: att B1 2.516 B2 0.251 (ratio 0.100) PASS; pos B1 0.082 B2 0.007 (ratio 0.083) PASS
- T4 medium_pair_wide: att B1 0.794 B2 0.333 (ratio 0.419) PASS; pos B1 0.023 B2 0.021 (ratio 0.910) PASS
- T4 medium_pair_narrow: att B1 1.673 B2 0.324 (ratio 0.193) PASS; pos B1 0.048 B2 0.009 (ratio 0.182) PASS
- (a) 8/8 -> SUPPORTED; (b) 8/8 -> SUPPORTED

## H8-3 association rule generalizes: R1 divergent seeds (pos RMSE > 0.5 m) <= 2/30 in 32 medium cells, criterion >= 30/32; and R0 total >= 16 (problem replicates)
- R1 cells <= 2: 32/32 (cells above 2: []) -> SUPPORTED
- R0 divergent seeds total: 130 -> replicated

## C0 control: accepted point updates with no active source (max over seeds)
- T1: R0 gate0 B1 0, R0 gate0 B2 0, R0 medium_off B1 0, R0 medium_off B2 0, R1 gate0 B1 0, R1 gate0 B2 0, R1 medium_off B1 0, R1 medium_off B2 0
- T2: R0 gate0 B1 0, R0 gate0 B2 0, R0 medium_off B1 0, R0 medium_off B2 0, R1 gate0 B1 0, R1 gate0 B2 0, R1 medium_off B1 0, R1 medium_off B2 0
- T3: R0 gate0 B1 0, R0 gate0 B2 0, R0 medium_off B1 0, R0 medium_off B2 0, R1 gate0 B1 0, R1 gate0 B2 0, R1 medium_off B1 0, R1 medium_off B2 0
- T4: R0 gate0 B1 0, R0 gate0 B2 0, R0 medium_off B1 0, R0 medium_off B2 0, R1 gate0 B1 0, R1 gate0 B2 0, R1 medium_off B1 0, R1 medium_off B2 0

## H8-4 per-trajectory table (median pos m / att deg; divergent seeds /30), rule R1; rule R0 divergent in brackets
| traj | run | B0 | B1 | B2 | div B1 [R0] | div B2 [R0] |
|---|---|---|---|---|---|---|
| T1 | clear_all4 | 0.487 / 0.72 | 0.005 / 0.22 | 0.005 / 0.22 | 0 [0] | 0 [0] |
| T1 | low_all4 | 0.487 / 0.72 | 0.012 / 0.54 | 0.012 / 0.53 | 0 [0] | 0 [0] |
| T1 | medium_repeat2 | 0.487 / 0.72 | 0.022 / 0.91 | 0.015 / 0.64 | 1 [7] | 1 [7] |
| T1 | high_all4 | 0.487 / 0.72 | 0.418 / 2.57 | 0.105 / 1.92 | 14 [13] | 10 [8] |
| T1 | medium_pair_wide | 0.487 / 0.72 | 0.019 / 0.64 | 0.025 / 0.25 | 0 [1] | 0 [0] |
| T1 | medium_pair_narrow | 0.487 / 0.72 | 0.023 / 0.84 | 0.007 / 0.33 | 0 [9] | 1 [11] |
| T1 | medium_missing3 | 0.487 / 0.72 | 0.027 / 1.31 | 0.011 / 0.52 | 0 [5] | 1 [8] |
| T2 | clear_all4 | 0.459 / 0.72 | 0.003 / 0.13 | 0.003 / 0.13 | 1 [1] | 1 [1] |
| T2 | low_all4 | 0.459 / 0.72 | 0.011 / 0.30 | 0.011 / 0.30 | 1 [1] | 1 [1] |
| T2 | medium_repeat2 | 0.459 / 0.72 | 0.017 / 0.58 | 0.013 / 0.42 | 0 [0] | 1 [2] |
| T2 | high_all4 | 0.459 / 0.72 | 0.161 / 2.95 | 0.065 / 1.79 | 2 [2] | 0 [0] |
| T2 | medium_pair_wide | 0.459 / 0.72 | 0.032 / 0.69 | 0.035 / 0.12 | 0 [0] | 0 [0] |
| T2 | medium_pair_narrow | 0.459 / 0.72 | 0.065 / 2.12 | 0.016 / 0.60 | 1 [1] | 1 [3] |
| T2 | medium_missing3 | 0.459 / 0.72 | 0.042 / 1.36 | 0.013 / 0.45 | 1 [1] | 1 [5] |
| T3 | clear_all4 | 0.409 / 0.71 | 0.002 / 0.12 | 0.002 / 0.12 | 1 [1] | 1 [1] |
| T3 | low_all4 | 0.409 / 0.71 | 0.009 / 0.37 | 0.009 / 0.37 | 1 [1] | 1 [1] |
| T3 | medium_repeat2 | 0.409 / 0.71 | 0.015 / 0.50 | 0.013 / 0.42 | 0 [3] | 0 [0] |
| T3 | high_all4 | 0.409 / 0.71 | 0.242 / 2.63 | 0.092 / 1.61 | 11 [10] | 9 [7] |
| T3 | medium_pair_wide | 0.409 / 0.71 | 0.070 / 2.21 | 0.031 / 0.65 | 0 [0] | 0 [0] |
| T3 | medium_pair_narrow | 0.409 / 0.71 | 0.082 / 2.52 | 0.007 / 0.25 | 1 [4] | 1 [5] |
| T3 | medium_missing3 | 0.409 / 0.71 | 0.091 / 2.49 | 0.011 / 0.46 | 1 [2] | 1 [3] |
| T4 | clear_all4 | 0.460 / 0.72 | 0.002 / 0.12 | 0.002 / 0.12 | 1 [1] | 1 [1] |
| T4 | low_all4 | 0.460 / 0.72 | 0.005 / 0.16 | 0.005 / 0.15 | 0 [0] | 0 [0] |
| T4 | medium_repeat2 | 0.460 / 0.72 | 0.014 / 0.57 | 0.011 / 0.44 | 1 [7] | 2 [8] |
| T4 | high_all4 | 0.460 / 0.72 | 2.359 / 2.47 | 1.308 / 1.13 | 20 [18] | 18 [16] |
| T4 | medium_pair_wide | 0.460 / 0.72 | 0.023 / 0.79 | 0.021 / 0.33 | 0 [0] | 0 [3] |
| T4 | medium_pair_narrow | 0.460 / 0.72 | 0.048 / 1.67 | 0.009 / 0.32 | 1 [8] | 1 [11] |
| T4 | medium_missing3 | 0.460 / 0.72 | 0.040 / 1.46 | 0.010 / 0.50 | 1 [6] | 1 [10] |