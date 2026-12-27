# H17: larger-amplitude (T5) and faster (T6) trajectories (seeds 1200-1229, measured IMU noise, matched Q, R1, sigma_px 1 px)

## inertial-only (B0) per trajectory: position [m] / attitude [deg]
- T5: 1.635 / 0.981
- T6: 1.595 / 0.967

## H17-1 position bound: B1/B0 position ratio <= 0.25 in at least 5 of 6 cells (clear, low, medium_repeat2 x T5, T6)
- T5 clear_all4: B0 1.635, B1 0.0025, ratio 0.0015 -> PASS
- T5 low_all4: B0 1.635, B1 0.0060, ratio 0.0037 -> PASS
- T5 medium_repeat2: B0 1.635, B1 0.0136, ratio 0.0083 -> PASS
- T6 clear_all4: B0 1.595, B1 0.0027, ratio 0.0017 -> PASS
- T6 low_all4: B0 1.595, B1 0.0055, ratio 0.0034 -> PASS
- T6 medium_repeat2: B0 1.595, B1 0.0066, ratio 0.0041 -> PASS
- cells passed 6/6 -> SUPPORTED

## H17-2 beam gain (medium_pair_wide, medium_pair_narrow x T5, T6 = 4 cells): (a) att B2/B1 <= 0.5 in >= 2 of 4; (b) pos B2/B1 <= 1.5 in >= 3 of 4
- T5 medium_pair_wide: att B1 0.434 B2 0.242 (ratio 0.557); pos B1 0.0213 B2 0.0198 (ratio 0.932)
- T5 medium_pair_narrow: att B1 0.709 B2 0.277 (ratio 0.390); pos B1 0.0214 B2 0.0083 (ratio 0.388)
- T6 medium_pair_wide: att B1 1.009 B2 0.338 (ratio 0.335); pos B1 0.0267 B2 0.0207 (ratio 0.774)
- T6 medium_pair_narrow: att B1 1.424 B2 0.236 (ratio 0.166); pos B1 0.0420 B2 0.0062 (ratio 0.148)
- (a) 3/4 -> SUPPORTED; (b) 4/4 -> SUPPORTED

## H17-3 R1 divergent <= 2/30 in at least 15 of 16 medium cells: 16/16 (max 1) -> SUPPORTED; R0 divergent total 60 (problem present)

## H17-4 gain does not depend on motion: median of the 4 B2/B1 attitude ratios (T5, T6 pairs) <= 0.5, and in each of the 4 cells attitude B2 <= 1.0 deg
- median ratio 0.363; B2 attitude <= 1.0 deg in 4/4 cells -> SUPPORTED

## C0 control: accepted point and angle updates with sources off (medium_off)
- total accepted updates 0 -> PASS

## descriptive: medians [pos m / att deg]
| trajectory | run | B1 | B2 | divergent B1 / B2 |
|---|---|---|---|---|
| T5 | clear_all4 | 0.0025 / 0.125 | 0.0025 / 0.122 | 0 / 0 |
| T5 | low_all4 | 0.0060 / 0.150 | 0.0060 / 0.153 | 0 / 0 |
| T5 | medium_repeat2 | 0.0136 / 0.515 | 0.0112 / 0.429 | 0 / 0 |
| T5 | medium_pair_wide | 0.0213 / 0.434 | 0.0198 / 0.242 | 0 / 0 |
| T5 | medium_pair_narrow | 0.0214 / 0.709 | 0.0083 / 0.277 | 1 / 1 |
| T5 | medium_missing3 | 0.0377 / 1.345 | 0.0096 / 0.435 | 0 / 0 |
| T6 | clear_all4 | 0.0027 / 0.147 | 0.0026 / 0.146 | 0 / 0 |
| T6 | low_all4 | 0.0055 / 0.187 | 0.0053 / 0.184 | 0 / 0 |
| T6 | medium_repeat2 | 0.0066 / 0.493 | 0.0059 / 0.431 | 0 / 0 |
| T6 | medium_pair_wide | 0.0267 / 1.009 | 0.0207 / 0.338 | 0 / 0 |
| T6 | medium_pair_narrow | 0.0420 / 1.424 | 0.0062 / 0.236 | 0 / 1 |
| T6 | medium_missing3 | 0.0433 / 1.500 | 0.0081 / 0.444 | 0 / 0 |