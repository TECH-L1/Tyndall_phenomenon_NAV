# H15R part A: measured noise, old Q vs matched Q (seeds 200-229, R1, sigma_px 1 px)

## HR-0 premise: inertial-only position median >= 1.5 m on all 4 trajectories with the old Q
- B0 old Q: [2.022, 2.077, 2.124, 2.026] -> REPLICATED

## inertial-only (B0) old Q vs matched Q: position [m] / attitude [deg]
- T1: old 2.022 / 0.968; matched 1.950 / 0.927
- T2: old 2.077 / 0.965; matched 1.969 / 0.924
- T3: old 2.124 / 0.977; matched 1.880 / 0.931
- T4: old 2.026 / 0.983; matched 2.012 / 0.944

## HR-1 position bound with matched Q: B1/B0 position ratio <= 0.25 in at least 11 of 12 cells (clear, low, medium_repeat2 x 4 trajectories)
- T1 clear_all4: B0 1.950, B1 0.0055, ratio 0.0028 -> PASS
- T1 low_all4: B0 1.950, B1 0.0121, ratio 0.0062 -> PASS
- T1 medium_repeat2: B0 1.950, B1 0.0232, ratio 0.0119 -> PASS
- T2 clear_all4: B0 1.969, B1 0.0034, ratio 0.0017 -> PASS
- T2 low_all4: B0 1.969, B1 0.0100, ratio 0.0051 -> PASS
- T2 medium_repeat2: B0 1.969, B1 0.0161, ratio 0.0082 -> PASS
- T3 clear_all4: B0 1.880, B1 0.0033, ratio 0.0018 -> PASS
- T3 low_all4: B0 1.880, B1 0.0121, ratio 0.0065 -> PASS
- T3 medium_repeat2: B0 1.880, B1 0.0194, ratio 0.0103 -> PASS
- T4 clear_all4: B0 2.012, B1 0.0025, ratio 0.0012 -> PASS
- T4 low_all4: B0 2.012, B1 0.0072, ratio 0.0036 -> PASS
- T4 medium_repeat2: B0 2.012, B1 0.0113, ratio 0.0056 -> PASS
- cells passed 12/12 -> SUPPORTED

## HR-2 beam gain with matched Q (medium_pair_wide, medium_pair_narrow x 4 trajectories): (a) att B2/B1 <= 0.5 in >= 4 of 8; (b) pos B2/B1 <= 1.5 in >= 7 of 8
- T1 medium_pair_wide: att B1 0.661 B2 0.273 (ratio 0.413); pos B1 0.0203 B2 0.0236 (ratio 1.163)
- T1 medium_pair_narrow: att B1 0.898 B2 0.467 (ratio 0.520); pos B1 0.0231 B2 0.0090 (ratio 0.390)
- T2 medium_pair_wide: att B1 0.699 B2 0.178 (ratio 0.255); pos B1 0.0308 B2 0.0346 (ratio 1.125)
- T2 medium_pair_narrow: att B1 2.114 B2 0.865 (ratio 0.409); pos B1 0.0646 B2 0.0235 (ratio 0.364)
- T3 medium_pair_wide: att B1 1.818 B2 0.652 (ratio 0.358); pos B1 0.0600 B2 0.0340 (ratio 0.567)
- T3 medium_pair_narrow: att B1 2.551 B2 0.386 (ratio 0.151); pos B1 0.0828 B2 0.0112 (ratio 0.135)
- T4 medium_pair_wide: att B1 0.750 B2 0.286 (ratio 0.381); pos B1 0.0215 B2 0.0224 (ratio 1.043)
- T4 medium_pair_narrow: att B1 1.878 B2 0.453 (ratio 0.241); pos B1 0.0521 B2 0.0113 (ratio 0.218)
- (a) 7/8 -> SUPPORTED; (b) 8/8 -> SUPPORTED

## HR-3 association rule with matched Q: R1 divergent <= 2/30 in at least 30 of 32 medium cells; R0 divergent total >= 16
- R1 cells with <= 2/30: 32/32 (max 1) -> SUPPORTED; R0 divergent total 78 -> problem replicates

## HR-4 matched Q does not degrade: matched/old median ratio <= 1.1 in at least 10 of 12 cells (B1 in clear, low, medium_repeat2 x 4 trajectories), for position and for attitude
- position: 10/12 (ratio 0.55-1.12); attitude: 9/12 (ratio 0.83-1.21) -> NOT SUPPORTED

## descriptive: medians matched Q [pos m / att deg]
- T1 clear_all4 B1: old 0.0063 / 0.247; matched 0.0055 / 0.222
- T1 low_all4 B1: old 0.0124 / 0.557; matched 0.0121 / 0.535
- T1 medium_repeat2 B1: old 0.0225 / 0.926; matched 0.0232 / 0.943
- T1 medium_repeat2 B2: old 0.0156 / 0.679; matched 0.0157 / 0.689
- T1 medium_pair_narrow B1: old 0.0237 / 1.002; matched 0.0231 / 0.898
- T1 medium_pair_narrow B2: old 0.0087 / 0.356; matched 0.0090 / 0.467
- T2 clear_all4 B1: old 0.0058 / 0.174; matched 0.0034 / 0.153
- T2 low_all4 B1: old 0.0122 / 0.315; matched 0.0100 / 0.279
- T2 medium_repeat2 B1: old 0.0177 / 0.606; matched 0.0161 / 0.536
- T2 medium_repeat2 B2: old 0.0138 / 0.454; matched 0.0137 / 0.443
- T2 medium_pair_narrow B1: old 0.0664 / 2.106; matched 0.0646 / 2.114
- T2 medium_pair_narrow B2: old 0.0172 / 0.618; matched 0.0235 / 0.865
- T3 clear_all4 B1: old 0.0054 / 0.166; matched 0.0033 / 0.147
- T3 low_all4 B1: old 0.0110 / 0.375; matched 0.0121 / 0.429
- T3 medium_repeat2 B1: old 0.0174 / 0.547; matched 0.0194 / 0.662
- T3 medium_repeat2 B2: old 0.0161 / 0.459; matched 0.0168 / 0.530
- T3 medium_pair_narrow B1: old 0.0851 / 2.581; matched 0.0828 / 2.551
- T3 medium_pair_narrow B2: old 0.0100 / 0.265; matched 0.0112 / 0.386
- T4 clear_all4 B1: old 0.0045 / 0.166; matched 0.0025 / 0.138
- T4 low_all4 B1: old 0.0069 / 0.194; matched 0.0072 / 0.228
- T4 medium_repeat2 B1: old 0.0150 / 0.577; matched 0.0113 / 0.482
- T4 medium_repeat2 B2: old 0.0114 / 0.450; matched 0.0088 / 0.382
- T4 medium_pair_narrow B1: old 0.0447 / 1.554; matched 0.0521 / 1.878
- T4 medium_pair_narrow B2: old 0.0097 / 0.333; matched 0.0113 / 0.453


# H15R part B: sigma_px sweep under measured noise with matched Q (seeds 900-929)

## HRB-0 premise: sigma 1 px high-fog cells with > 3/30 divergent: 6/8 -> REPLICATED (needs >= 6)

## divergent seeds in high fog (sigma 1 / 2 / 3 px)
| trajectory | B1 | B2 |
|---|---|---|
| T1 | 4 / 0 / 0 | 10 / 0 / 0 |
| T2 | 0 / 0 / 0 | 0 / 0 / 0 |
| T3 | 8 / 2 / 0 | 4 / 3 / 0 |
| T4 | 13 / 4 / 0 | 14 / 3 / 0 |

## HRB-1 sigma 3 px, high-fog divergent <= 3/30 in all 8 cells: max 0 -> SUPPORTED

## HRB-2a low/medium 16 cells: position sigma3/sigma1 <= 1.5 and divergent <= 3/30: 16/16 (position ratio 0.59-1.28) -> SUPPORTED
## HRB-2b attitude sigma3/sigma1 <= 1.1 in >= 14 of 16 cells: 13/16 (ratio 0.66-1.44) -> NOT SUPPORTED
   cells above 1.1: [('T2', 'medium_repeat2', 'B1', 1.16), ('T3', 'medium_repeat2', 'B1', 1.44), ('T3', 'medium_repeat2', 'B2', 1.29)]
## HRB-3 fog-matched setting F meets HRB-1 (by construction for low/medium): SUPPORTED
## HRB-4 medium_pair_narrow B2/B1 attitude ratio <= 0.5 under sigma 3 px in >= 3 of 4 trajectories: sigma1 [0.59, 0.43, 0.16, 0.22]; sigma3 [1.08, 0.62, 0.33, 0.32] -> NOT SUPPORTED

## sigma 2 px (descriptive)
- max divergent in high fog at 2 px: 4/30

## medians (position m / attitude deg), sigma 1 px and sigma 3 px, matched Q
| trajectory | run | est | sigma 1 | sigma 3 |
|---|---|---|---|---|
| T1 | low_all4 | B1 | 0.012 / 0.546 | 0.012 / 0.546 |
| T1 | low_all4 | B2 | 0.012 / 0.542 | 0.011 / 0.508 |
| T1 | medium_repeat2 | B1 | 0.023 / 0.953 | 0.024 / 1.046 |
| T1 | medium_repeat2 | B2 | 0.016 / 0.679 | 0.009 / 0.451 |
| T1 | medium_pair_narrow | B1 | 0.020 / 0.787 | 0.011 / 0.366 |
| T1 | medium_pair_narrow | B2 | 0.009 / 0.465 | 0.008 / 0.397 |
| T1 | high_all4 | B1 | 0.068 / 2.699 | 0.041 / 1.631 |
| T1 | high_all4 | B2 | 0.323 / 2.071 | 0.020 / 0.822 |
| T2 | low_all4 | B1 | 0.011 / 0.282 | 0.010 / 0.268 |
| T2 | low_all4 | B2 | 0.011 / 0.287 | 0.011 / 0.266 |
| T2 | medium_repeat2 | B1 | 0.017 / 0.540 | 0.014 / 0.625 |
| T2 | medium_repeat2 | B2 | 0.014 / 0.439 | 0.009 / 0.456 |
| T2 | medium_pair_narrow | B1 | 0.064 / 2.080 | 0.035 / 1.146 |
| T2 | medium_pair_narrow | B2 | 0.024 / 0.884 | 0.020 / 0.715 |
| T2 | high_all4 | B1 | 0.103 / 2.551 | 0.026 / 1.225 |
| T2 | high_all4 | B2 | 0.075 / 2.120 | 0.023 / 1.036 |
| T3 | low_all4 | B1 | 0.012 / 0.441 | 0.011 / 0.409 |
| T3 | low_all4 | B2 | 0.012 / 0.441 | 0.011 / 0.410 |
| T3 | medium_repeat2 | B1 | 0.020 / 0.668 | 0.026 / 0.962 |
| T3 | medium_repeat2 | B2 | 0.017 / 0.529 | 0.016 / 0.685 |
| T3 | medium_pair_narrow | B1 | 0.080 / 2.449 | 0.051 / 1.499 |
| T3 | medium_pair_narrow | B2 | 0.012 / 0.387 | 0.016 / 0.491 |
| T3 | high_all4 | B1 | 0.132 / 2.598 | 0.037 / 1.435 |
| T3 | high_all4 | B2 | 0.087 / 2.271 | 0.026 / 1.129 |
| T4 | low_all4 | B1 | 0.007 / 0.227 | 0.006 / 0.178 |
| T4 | low_all4 | B2 | 0.007 / 0.226 | 0.006 / 0.166 |
| T4 | medium_repeat2 | B1 | 0.011 / 0.493 | 0.009 / 0.484 |
| T4 | medium_repeat2 | B2 | 0.009 / 0.365 | 0.008 / 0.367 |
| T4 | medium_pair_narrow | B1 | 0.053 / 1.899 | 0.029 / 1.031 |
| T4 | medium_pair_narrow | B2 | 0.011 / 0.427 | 0.009 / 0.327 |
| T4 | high_all4 | B1 | 0.380 / 2.332 | 0.020 / 0.979 |
| T4 | high_all4 | B2 | 0.356 / 1.776 | 0.010 / 0.711 |