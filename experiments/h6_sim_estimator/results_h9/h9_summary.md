## Nominal (no perturbation): holds = True; detail {'T1': (True, True, True, 0.05198951307600498, 0.39120717760388524, 0), 'T4': (True, True, True, 0.031412084030894384, 0.2061156060603886, 1)}

## Per setting: (a) pos B1/B0 <= 0.25 at medium_repeat2; (b) att B2/B1 <= 0.5 at pair_narrow; (c) max divergent seeds <= 3 -- values per trajectory (ratio_a, ratio_b, max_div)
| factor | level | T1 (a,b,c : ra, rb, div) | T4 (a,b,c : ra, rb, div) | holds |
|---|---|---|---|---|
| src_pos | 0.005 | 111 : 0.059, 0.466, 0 | 111 : 0.055, 0.247, 3 | yes |
| src_pos | 0.01 | 111 : 0.122, 0.478, 3 | 110 : 0.111, 0.321, 6 | NO |
| src_pos | 0.02 | 111 : 0.195, 0.471, 3 | 110 : 0.246, 0.375, 8 | NO |
| src_pos | 0.05 | 011 : 0.331, 0.233, 3 | 010 : 0.341, 0.208, 7 | NO |
| src_axis | 0.5 | 111 : 0.052, 0.487, 0 | 111 : 0.031, 0.209, 1 | yes |
| src_axis | 1.0 | 101 : 0.052, 0.653, 0 | 111 : 0.031, 0.300, 1 | NO |
| src_axis | 2.0 | 101 : 0.052, 1.187, 0 | 101 : 0.031, 0.635, 2 | NO |
| src_axis | 5.0 | 101 : 0.052, 1.986, 0 | 101 : 0.031, 1.139, 2 | NO |
| baseline | 0.01 | 111 : 0.051, 0.287, 0 | 111 : 0.032, 0.185, 1 | yes |
| baseline | 0.02 | 111 : 0.051, 0.224, 0 | 111 : 0.033, 0.168, 1 | yes |
| baseline | 0.05 | 111 : 0.050, 0.147, 0 | 111 : 0.033, 0.125, 1 | yes |
| baseline | 0.1 | 111 : 0.060, 0.046, 1 | 111 : 0.035, 0.092, 1 | yes |
| focal | 0.01 | 111 : 0.041, 0.379, 0 | 111 : 0.046, 0.187, 0 | yes |
| focal | 0.02 | 111 : 0.051, 0.397, 0 | 111 : 0.073, 0.179, 1 | yes |
| focal | 0.05 | 101 : 0.129, 0.777, 0 | 110 : 0.171, 0.283, 4 | NO |
| rect_v | 1.0 | 111 : 0.053, 0.417, 0 | 111 : 0.030, 0.198, 1 | yes |
| rect_v | 2.0 | 111 : 0.052, 0.422, 1 | 111 : 0.033, 0.191, 1 | yes |
| rect_v | 5.0 | 111 : 0.077, 0.285, 1 | 110 : 0.032, 0.240, 4 | NO |
| rect_v | 25.0 | 111 : 0.040, 0.317, 0 | 111 : 0.032, 0.217, 1 | yes |
| rect_s | 0.005 | 111 : 0.056, 0.241, 0 | 111 : 0.028, 0.241, 1 | yes |
| rect_s | 0.01 | 111 : 0.061, 0.097, 0 | 111 : 0.029, 0.282, 1 | yes |
| rect_s | 0.027 | 111 : 0.081, 0.048, 1 | 111 : 0.046, 0.333, 1 | yes |

## H9-1: realistic survey/calibration errors (src_pos 0.01 m, src_axis 1 deg, baseline 1 %, focal 1 %, rect_v 2 px, rect_s 0.5 %) each hold
- {'src_pos': False, 'src_axis': False, 'baseline': True, 'focal': True, 'rect_v': True, 'rect_s': True} -> NOT SUPPORTED

## H9-2 (descriptive): tolerance = largest level L such that every level <= L holds
- src_pos: 0.005
- src_axis: 0.5
- baseline: 0.1
- focal: 0.02
- rect_v: 2.0
- rect_s: 0.027
- Gate-0 magnitudes of the old rig: rect_v 25 px holds = True; rect_s 2.7 % holds = True