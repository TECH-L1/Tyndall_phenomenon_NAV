## H15-0 premise: sigma 1 px in high fog, divergent seeds > 3 of 30 in at least 6 of 8 cells (4 trajectories x B1, B2)
- cells with more than 3 divergent: 6 of 8 -> premise REPLICATED

## divergent seeds in high fog (sigma 1 / 2 / 3 px)
| trajectory | B1 | B2 |
|---|---|---|
| T1 | 13 / 1 / 0 | 11 / 0 / 0 |
| T2 | 0 / 0 / 0 | 0 / 0 / 0 |
| T3 | 7 / 2 / 1 | 7 / 4 / 0 |
| T4 | 17 / 5 / 0 | 18 / 4 / 0 |

## H15-1: sigma 3 px, divergent <= 3 of 30 in all 8 high-fog cells
- max divergent 1 -> SUPPORTED

## H15-2a harm in low and medium fog (16 cells: 4 trajectories x {low_all4, medium_repeat2} x B1, B2): sigma 3 / sigma 1 position median <= 1.5 and divergent <= 3 of 30
- cells meeting the criterion: 15 of 16 (position ratio 0.56 to 1.58); needs 16 of 16 -> NOT SUPPORTED

## H15-2b attitude in low and medium fog: sigma 3 / sigma 1 attitude median <= 1.1 in at least 14 of 16 cells
- cells meeting the criterion: 13 of 16 (ratio 0.67 to 1.89) -> NOT SUPPORTED
- cells above 1.1: [('T1', 'medium_repeat2', 'B1', 1.14), ('T3', 'medium_repeat2', 'B1', 1.89), ('T3', 'medium_repeat2', 'B2', 1.62)]

## H15-3: fog-matched setting F (sigma 3 px in high fog, sigma 1 px in low and medium) meets H15-1, H15-2a, and H15-2b
- F equals the sigma 1 px results in low and medium fog and the sigma 3 px results in high fog. H15-1 is the same test as above; H15-2a and H15-2b are met by construction (ratio 1.0).
- -> SUPPORTED (only H15-1 can fail)

## sigma 2 px (descriptive): divergent seeds in high fog and attitude ratio sigma 2 / sigma 1 in low and medium fog
- max divergent in high fog at 2 px: 5 of 30
- attitude ratio sigma 2 / sigma 1 in low and medium fog: 0.77 to 1.83; cells above 1.1: 5 of 16

## H15-4 beam gain at medium_pair_narrow: B2/B1 attitude ratio <= 0.5 under sigma 3 px in at least 3 of 4 trajectories
- ratio at sigma 1 px: [0.39, 0.28, 0.1, 0.2]; at sigma 3 px: [0.47, 0.43, 0.22, 0.26]
- -> SUPPORTED

## medians (position m / attitude deg), sigma 1 px and sigma 3 px
| trajectory | run | est | sigma 1 | sigma 3 |
|---|---|---|---|---|
| T1 | low_all4 | B1 | 0.012 / 0.538 | 0.012 / 0.519 |
| T1 | low_all4 | B2 | 0.012 / 0.534 | 0.011 / 0.485 |
| T1 | medium_repeat2 | B1 | 0.022 / 0.893 | 0.025 / 1.014 |
| T1 | medium_repeat2 | B2 | 0.015 / 0.637 | 0.012 / 0.425 |
| T1 | medium_pair_narrow | B1 | 0.023 / 0.871 | 0.016 / 0.554 |
| T1 | medium_pair_narrow | B2 | 0.007 / 0.340 | 0.007 / 0.261 |
| T1 | high_all4 | B1 | 0.253 / 2.724 | 0.044 / 1.564 |
| T1 | high_all4 | B2 | 0.282 / 2.135 | 0.024 / 0.767 |
| T2 | low_all4 | B1 | 0.011 / 0.302 | 0.010 / 0.264 |
| T2 | low_all4 | B2 | 0.011 / 0.301 | 0.010 / 0.267 |
| T2 | medium_repeat2 | B1 | 0.018 / 0.586 | 0.016 / 0.617 |
| T2 | medium_repeat2 | B2 | 0.014 / 0.422 | 0.011 / 0.443 |
| T2 | medium_pair_narrow | B1 | 0.068 / 2.219 | 0.037 / 1.227 |
| T2 | medium_pair_narrow | B2 | 0.016 / 0.626 | 0.014 / 0.524 |
| T2 | high_all4 | B1 | 0.165 / 2.857 | 0.030 / 1.187 |
| T2 | high_all4 | B2 | 0.068 / 1.868 | 0.026 / 0.993 |
| T3 | low_all4 | B1 | 0.009 / 0.369 | 0.009 / 0.371 |
| T3 | low_all4 | B2 | 0.009 / 0.369 | 0.009 / 0.371 |
| T3 | medium_repeat2 | B1 | 0.015 / 0.488 | 0.023 / 0.923 |
| T3 | medium_repeat2 | B2 | 0.013 / 0.410 | 0.014 / 0.664 |
| T3 | medium_pair_narrow | B1 | 0.080 / 2.455 | 0.052 / 1.580 |
| T3 | medium_pair_narrow | B2 | 0.007 / 0.246 | 0.013 / 0.343 |
| T3 | high_all4 | B1 | 0.124 / 2.463 | 0.034 / 1.403 |
| T3 | high_all4 | B2 | 0.098 / 2.016 | 0.024 / 1.094 |
| T4 | low_all4 | B1 | 0.005 / 0.154 | 0.005 / 0.120 |
| T4 | low_all4 | B2 | 0.005 / 0.155 | 0.005 / 0.122 |
| T4 | medium_repeat2 | B1 | 0.015 / 0.588 | 0.008 / 0.396 |
| T4 | medium_repeat2 | B2 | 0.011 / 0.431 | 0.008 / 0.326 |
| T4 | medium_pair_narrow | B1 | 0.048 / 1.679 | 0.028 / 0.977 |
| T4 | medium_pair_narrow | B2 | 0.009 / 0.337 | 0.007 / 0.251 |
| T4 | high_all4 | B1 | 1.306 / 2.142 | 0.016 / 0.801 |
| T4 | high_all4 | B2 | 1.305 / 1.985 | 0.012 / 0.611 |