# Bootstrap summaries

95% percentile CIs from 10,000 seed resamples; NumPy default_rng(12345) reset for each group/comparison. Paired ratios use matching sorted seeds and the same indices for B1 and B2. Values below use six significant digits; CSV files retain full precision.

## B2/B1 ratios (R1)

| traj | run | metric | ratio [lo, hi] |
| --- | --- | --- | --- |
| T1 | medium_pair_wide | att_rmse | 0.388463 [0.366476, 0.418369] |
| T1 | medium_pair_wide | pos_rmse | 1.31456 [1.28086, 1.34396] |
| T1 | medium_pair_narrow | att_rmse | 0.390463 [0.36969, 0.42177] |
| T1 | medium_pair_narrow | pos_rmse | 0.320618 [0.30271, 0.338939] |
| T2 | medium_pair_wide | att_rmse | 0.176301 [0.161395, 0.192517] |
| T2 | medium_pair_wide | pos_rmse | 1.08924 [1.06977, 1.10612] |
| T2 | medium_pair_narrow | att_rmse | 0.285787 [0.257176, 0.306745] |
| T2 | medium_pair_narrow | pos_rmse | 0.247056 [0.221563, 0.266042] |
| T3 | medium_pair_wide | att_rmse | 0.292799 [0.277646, 0.308106] |
| T3 | medium_pair_wide | pos_rmse | 0.439983 [0.427259, 0.465396] |
| T3 | medium_pair_narrow | att_rmse | 0.0997118 [0.0884271, 0.106325] |
| T3 | medium_pair_narrow | pos_rmse | 0.0833975 [0.0770007, 0.0943304] |
| T4 | medium_pair_wide | att_rmse | 0.418887 [0.407465, 0.444936] |
| T4 | medium_pair_wide | pos_rmse | 0.90963 [0.884415, 0.936252] |
| T4 | medium_pair_narrow | att_rmse | 0.193442 [0.180577, 0.210451] |
| T4 | medium_pair_narrow | pos_rmse | 0.181868 [0.165737, 0.189508] |

## Selected R1 medians

| traj | run | est | pos_med [lo, hi] | att_med [lo, hi] |
| --- | --- | --- | --- | --- |
| T1 | clear_all4 | B1 | 0.00545115 [0.0053477, 0.00553276] | 0.22442 [0.219439, 0.229931] |
| T1 | clear_all4 | B2 | 0.0053762 [0.00532194, 0.00547313] | 0.223994 [0.218954, 0.228057] |
| T1 | low_all4 | B1 | 0.012111 [0.0119151, 0.0121798] | 0.539887 [0.534371, 0.542136] |
| T1 | low_all4 | B2 | 0.0118393 [0.0117333, 0.0118988] | 0.530735 [0.525763, 0.538778] |
| T1 | medium_repeat2 | B1 | 0.0219982 [0.0218554, 0.0222084] | 0.911244 [0.889536, 0.925379] |
| T1 | medium_repeat2 | B2 | 0.0153051 [0.0150863, 0.0155419] | 0.642268 [0.631277, 0.666139] |
| T2 | clear_all4 | B1 | 0.00268756 [0.00228869, 0.0028267] | 0.132888 [0.127797, 0.138431] |
| T2 | clear_all4 | B2 | 0.00268756 [0.00228869, 0.0028267] | 0.132888 [0.127797, 0.138431] |
| T2 | low_all4 | B1 | 0.0110523 [0.0109795, 0.0113163] | 0.29826 [0.292775, 0.303203] |
| T2 | low_all4 | B2 | 0.0112754 [0.0109259, 0.0115024] | 0.302708 [0.293392, 0.308395] |
| T2 | medium_repeat2 | B1 | 0.0173111 [0.0168172, 0.0177309] | 0.579198 [0.562899, 0.597805] |
| T2 | medium_repeat2 | B2 | 0.0133545 [0.012882, 0.013554] | 0.423745 [0.419127, 0.431867] |
| T3 | clear_all4 | B1 | 0.00231023 [0.00214889, 0.00241371] | 0.119141 [0.116684, 0.123146] |
| T3 | clear_all4 | B2 | 0.00231023 [0.00214889, 0.00241371] | 0.119141 [0.116684, 0.123146] |
| T3 | low_all4 | B1 | 0.00923169 [0.0090412, 0.00943075] | 0.368974 [0.363838, 0.377109] |
| T3 | low_all4 | B2 | 0.00915077 [0.00894946, 0.00925954] | 0.367573 [0.361371, 0.372413] |
| T3 | medium_repeat2 | B1 | 0.0148938 [0.0145106, 0.0151109] | 0.496172 [0.480008, 0.535087] |
| T3 | medium_repeat2 | B2 | 0.0131514 [0.012908, 0.0135936] | 0.416035 [0.402118, 0.437449] |
| T4 | clear_all4 | B1 | 0.0016618 [0.00152626, 0.00178791] | 0.117968 [0.112497, 0.121694] |
| T4 | clear_all4 | B2 | 0.00166008 [0.00156491, 0.00172969] | 0.117586 [0.112708, 0.122219] |
| T4 | low_all4 | B1 | 0.00543603 [0.00530446, 0.00561234] | 0.158126 [0.15573, 0.159761] |
| T4 | low_all4 | B2 | 0.00540237 [0.00524337, 0.00559137] | 0.153908 [0.152347, 0.158033] |
| T4 | medium_repeat2 | B1 | 0.0139999 [0.0134813, 0.0147283] | 0.571365 [0.554686, 0.591866] |
| T4 | medium_repeat2 | B2 | 0.0107298 [0.0104309, 0.011] | 0.440052 [0.431273, 0.453179] |

Input validation found no duplicate seeds, invalid RMSE values, or unmatched seeds in the requested paired comparisons.
