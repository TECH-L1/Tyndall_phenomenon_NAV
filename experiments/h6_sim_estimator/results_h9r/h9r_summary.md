## Nominal (no perturbation): holds = True; detail {'T1': (True, True, True, 0.0157767525230853, 0.5047484370552208, 1), 'T4': (True, True, True, 0.007832699464132429, 0.25744508303388336, 1)}

## Per setting: (a) pos B1/B0 <= 0.25 at medium_repeat2; (b) att B2/B1 <= 0.6 at pair_narrow; (c) max divergent seeds <= 3 -- values per trajectory (ratio_a, ratio_b, max_div)
| factor | level | T1 (a,b,c : ra, rb, div) | T4 (a,b,c : ra, rb, div) | holds |
|---|---|---|---|---|
| src_pos | 0.005 | 101 : 0.020, 0.695, 1 | 111 : 0.016, 0.337, 1 | NO |
| src_pos | 0.01 | 101 : 0.032, 0.791, 0 | 111 : 0.034, 0.462, 1 | NO |
| src_pos | 0.02 | 111 : 0.037, 0.567, 0 | 111 : 0.061, 0.473, 3 | yes |
| src_pos | 0.05 | 111 : 0.064, 0.448, 1 | 110 : 0.099, 0.315, 4 | NO |
| src_axis | 0.5 | 111 : 0.016, 0.544, 1 | 111 : 0.008, 0.273, 1 | yes |
| src_axis | 1.0 | 101 : 0.016, 0.738, 1 | 111 : 0.008, 0.359, 1 | NO |
| src_axis | 2.0 | 101 : 0.016, 1.302, 1 | 101 : 0.008, 0.724, 1 | NO |
| src_axis | 5.0 | 101 : 0.016, 1.828, 1 | 101 : 0.008, 0.870, 1 | NO |
| baseline | 0.01 | 111 : 0.016, 0.391, 1 | 111 : 0.008, 0.221, 1 | yes |
| baseline | 0.02 | 111 : 0.016, 0.303, 1 | 111 : 0.008, 0.192, 1 | yes |
| baseline | 0.05 | 111 : 0.015, 0.200, 1 | 111 : 0.008, 0.136, 1 | yes |
| baseline | 0.1 | 111 : 0.017, 0.079, 1 | 111 : 0.009, 0.089, 0 | yes |
| focal | 0.01 | 111 : 0.014, 0.469, 1 | 111 : 0.011, 0.246, 1 | yes |
| focal | 0.02 | 111 : 0.016, 0.501, 1 | 111 : 0.020, 0.241, 1 | yes |
| focal | 0.05 | 101 : 0.036, 0.860, 1 | 111 : 0.050, 0.308, 1 | NO |
| rect_v | 1.0 | 111 : 0.016, 0.565, 1 | 111 : 0.008, 0.268, 0 | yes |
| rect_v | 2.0 | 111 : 0.015, 0.596, 1 | 111 : 0.009, 0.282, 1 | yes |
| rect_v | 5.0 | 101 : 0.013, 0.660, 1 | 111 : 0.008, 0.187, 1 | NO |
| rect_v | 25.0 | 101 : 0.012, 0.641, 1 | 111 : 0.009, 0.161, 1 | NO |
| rect_s | 0.005 | 111 : 0.016, 0.240, 1 | 111 : 0.008, 0.339, 1 | yes |
| rect_s | 0.01 | 111 : 0.017, 0.125, 1 | 111 : 0.008, 0.498, 1 | yes |
| rect_s | 0.027 | 111 : 0.021, 0.060, 1 | 111 : 0.013, 0.389, 0 | yes |

## H9-1: realistic survey/calibration errors (src_pos 0.01 m, src_axis 1 deg, baseline 1 %, focal 1 %, rect_v 2 px, rect_s 0.5 %) each hold
- {'src_pos': False, 'src_axis': False, 'baseline': True, 'focal': True, 'rect_v': True, 'rect_s': True} -> NOT SUPPORTED

## H9-2 (descriptive): tolerance = largest level L such that every level <= L holds
- src_pos: none (smallest level already fails)
- src_axis: 0.5
- baseline: 0.1
- focal: 0.02
- rect_v: 2.0
- rect_s: 0.027
- Gate-0 magnitudes of the old rig: rect_v 25 px holds = False; rect_s 2.7 % holds = True