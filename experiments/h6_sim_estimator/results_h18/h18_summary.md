# H18: layout L2 (seeds 1300-1329, measured IMU noise, matched Q, R1, sigma_px 1 px)

## H18-0 usable beams per trajectory (L2_medium_all4): a source counts as usable if >= 90 % of detected cores have a model segment >= 15 px, >= 80 % deliver a shaft direction, and the median angle error vs the model at the true pose is <= 5 deg
- T1 src_01: cores 800, length>=15px 100 %, shaft 57 %, angle error median 0.4 deg -> not usable
- T1 src_02: cores 794, length>=15px 100 %, shaft 92 %, angle error median 0.2 deg -> usable
- T1 src_03: cores 800, length>=15px 100 %, shaft 75 %, angle error median 0.4 deg -> not usable
- T1 src_04: cores 780, length>=15px 100 %, shaft 50 %, angle error median 0.4 deg -> not usable
  => usable beams on T1: 1
- T2 src_01: cores 800, length>=15px 100 %, shaft 40 %, angle error median 0.7 deg -> not usable
- T2 src_02: cores 798, length>=15px 100 %, shaft 65 %, angle error median 0.3 deg -> not usable
- T2 src_03: cores 800, length>=15px 100 %, shaft 48 %, angle error median 0.5 deg -> not usable
- T2 src_04: cores 688, length>=15px 100 %, shaft 41 %, angle error median 0.2 deg -> not usable
  => usable beams on T2: 0
- T3 src_01: cores 800, length>=15px 100 %, shaft 55 %, angle error median 0.7 deg -> not usable
- T3 src_02: cores 800, length>=15px 100 %, shaft 62 %, angle error median 0.2 deg -> not usable
- T3 src_03: cores 800, length>=15px 100 %, shaft 72 %, angle error median 0.5 deg -> not usable
- T3 src_04: cores 764, length>=15px 100 %, shaft 54 %, angle error median 0.2 deg -> not usable
  => usable beams on T3: 0
- T4 src_01: cores 800, length>=15px 100 %, shaft 36 %, angle error median 0.7 deg -> not usable
- T4 src_02: cores 800, length>=15px 100 %, shaft 83 %, angle error median 0.2 deg -> usable
- T4 src_03: cores 798, length>=15px 100 %, shaft 71 %, angle error median 0.5 deg -> not usable
- T4 src_04: cores 782, length>=15px 100 %, shaft 58 %, angle error median 0.2 deg -> not usable
  => usable beams on T4: 1
- H18-0: >= 3 usable beams on 0/4 trajectories (needs >= 3) -> NOT SUPPORTED

## H18-1 position bound: B1/B0 <= 0.25 in at least 11 of 12 cells (clear, low, medium_all4 x 4 trajectories)
- T1 L2_clear_all4: B0 1.792, B1 0.0033, ratio 0.0018 -> PASS
- T1 L2_low_all4: B0 1.792, B1 0.0040, ratio 0.0022 -> PASS
- T1 L2_medium_all4: B0 1.792, B1 0.0057, ratio 0.0032 -> PASS
- T2 L2_clear_all4: B0 1.835, B1 0.0051, ratio 0.0028 -> PASS
- T2 L2_low_all4: B0 1.835, B1 0.0094, ratio 0.0051 -> PASS
- T2 L2_medium_all4: B0 1.835, B1 0.0153, ratio 0.0083 -> PASS
- T3 L2_clear_all4: B0 1.922, B1 0.0050, ratio 0.0026 -> PASS
- T3 L2_low_all4: B0 1.922, B1 0.0062, ratio 0.0032 -> PASS
- T3 L2_medium_all4: B0 1.922, B1 0.0103, ratio 0.0054 -> PASS
- T4 L2_clear_all4: B0 1.831, B1 0.0039, ratio 0.0021 -> PASS
- T4 L2_low_all4: B0 1.831, B1 0.0050, ratio 0.0027 -> PASS
- T4 L2_medium_all4: B0 1.831, B1 0.0080, ratio 0.0044 -> PASS
- cells passed 12/12 -> SUPPORTED

## H18-2 beam gain with 4 sources: att B2/B1 <= 0.5 (L2_medium_all4 x 4 trajectories), needs >= 3 of 4
- T1: att B1 0.126 B2 0.121 (ratio 0.958); pos B1 0.0057 B2 0.0054
- T2: att B1 0.309 B2 0.294 (ratio 0.953); pos B1 0.0153 B2 0.0147
- T3: att B1 0.141 B2 0.159 (ratio 1.122); pos B1 0.0103 B2 0.0094
- T4: att B1 0.156 B2 0.151 (ratio 0.963); pos B1 0.0080 B2 0.0077
- 0/4 -> NOT SUPPORTED

## H18-3 more beams do not hurt: median att ratio B2/B1 over L2_medium_all4 (4 cells) <= median over L2_medium_pair_a and L2_medium_pair_b (8 cells)
- 2 sources: [0.78, 0.277, 0.894, 0.296, 0.881, 0.643, 1.228, 0.577] (median 0.711); 3 sources: [1.221, 1.046, 1.12, 1.128] (median 1.124); 4 sources: [0.958, 0.953, 1.122, 0.963] (median 0.961)
- -> NOT SUPPORTED

## H18-4 harm: R1 divergent <= 3/30 in at least 30 of 32 medium cells (all4, tri, pair_a, pair_b x 4 trajectories x B1, B2), and pos B2/B1 <= 1.5 in at least 14 of 16 B2/B1 pairs
- divergent <= 3/30 in 32/32 cells (max 2); position ratio <= 1.5 in 16/16 (max 1.22) -> SUPPORTED

## C0 control: accepted updates with sources off (L2_medium_off)
- total accepted updates 0 -> PASS

## descriptive: medians [pos m / att deg] and divergent seeds
| trajectory | run | B1 | B2 | divergent B1 / B2 |
|---|---|---|---|---|
| T1 | L2_clear_all4 | 0.0033 / 0.101 | 0.0032 / 0.100 | 0 / 0 |
| T1 | L2_low_all4 | 0.0040 / 0.114 | 0.0037 / 0.116 | 0 / 0 |
| T1 | L2_medium_all4 | 0.0057 / 0.126 | 0.0054 / 0.121 | 0 / 0 |
| T1 | L2_medium_tri | 0.0051 / 0.137 | 0.0051 / 0.168 | 0 / 0 |
| T1 | L2_medium_pair_a | 0.0111 / 0.341 | 0.0099 / 0.266 | 0 / 0 |
| T1 | L2_medium_pair_b | 0.0687 / 1.463 | 0.0193 / 0.406 | 0 / 0 |
| T2 | L2_clear_all4 | 0.0051 / 0.128 | 0.0047 / 0.129 | 0 / 0 |
| T2 | L2_low_all4 | 0.0094 / 0.224 | 0.0094 / 0.224 | 0 / 0 |
| T2 | L2_medium_all4 | 0.0153 / 0.309 | 0.0147 / 0.294 | 0 / 0 |
| T2 | L2_medium_tri | 0.0093 / 0.136 | 0.0090 / 0.142 | 0 / 0 |
| T2 | L2_medium_pair_a | 0.0208 / 0.475 | 0.0205 / 0.425 | 0 / 0 |
| T2 | L2_medium_pair_b | 0.1071 / 1.750 | 0.0353 / 0.519 | 0 / 0 |
| T3 | L2_clear_all4 | 0.0050 / 0.117 | 0.0049 / 0.116 | 0 / 0 |
| T3 | L2_low_all4 | 0.0062 / 0.116 | 0.0063 / 0.120 | 0 / 0 |
| T3 | L2_medium_all4 | 0.0103 / 0.141 | 0.0094 / 0.159 | 0 / 0 |
| T3 | L2_medium_tri | 0.0097 / 0.121 | 0.0086 / 0.136 | 0 / 0 |
| T3 | L2_medium_pair_a | 0.0184 / 0.384 | 0.0170 / 0.338 | 0 / 0 |
| T3 | L2_medium_pair_b | 0.0477 / 0.806 | 0.0241 / 0.518 | 1 / 1 |
| T4 | L2_clear_all4 | 0.0039 / 0.120 | 0.0040 / 0.119 | 0 / 0 |
| T4 | L2_low_all4 | 0.0050 / 0.130 | 0.0047 / 0.126 | 0 / 0 |
| T4 | L2_medium_all4 | 0.0080 / 0.156 | 0.0077 / 0.151 | 2 / 0 |
| T4 | L2_medium_tri | 0.0070 / 0.105 | 0.0064 / 0.119 | 0 / 0 |
| T4 | L2_medium_pair_a | 0.0154 / 0.335 | 0.0188 / 0.412 | 0 / 0 |
| T4 | L2_medium_pair_b | 0.0402 / 0.741 | 0.0169 / 0.428 | 0 / 1 |