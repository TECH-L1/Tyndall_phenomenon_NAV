## H13-0 premise: B1 attitude (pair_narrow) at 5 px offset >= 1.5 x at 0 px, either direction
- dir u: B1 att 0.843 -> 1.255 deg, ratio 1.49
- dir v: B1 att 0.843 -> 1.317 deg, ratio 1.56
- -> premise REPLICATED

## holds per method and offset (flags a,b,c and B2/B1 attitude ratio at pair_narrow, per direction)
| offset px | M0 | M1 |
|---|---|---|
| 0 | yes 111 0.40 | yes 111 0.47 |
| 1 | NO 101 0.75; 101 0.60 | NO 101 0.86; 111 0.43 |
| 2 | NO 101 1.09; 101 0.83 | NO 101 0.78; 111 0.41 |
| 3 | NO 101 1.37; 101 1.07 | NO 101 0.78; 111 0.43 |
| 5 | NO 101 1.85; 101 1.42 | NO 101 0.78; 111 0.46 |

## H13-1: M0 and M1 hold at 0 px (premise of comparison)
- M0 True, M1 True

## H13-2: tolerance(M1) > tolerance(M0)
- tolerance M0 0.0, M1 0.0
- -> NOT SUPPORTED

## H13-3 no harm at 0 px: M1 holds at 0 px and M1/M0 median ratio <= 1.1 (position and attitude, both runs)
- M1 holds True, largest ratio M1/M0 1.202 -> NOT SUPPORTED

## H13-4 (descriptive): |dtheta| of the detected beam angle vs M0 at 0 px, per offset (deg), blobs with a shaft in both
- M0 dir u: 1px median 1.28 p95 3.65 n=8136 | 2px median 2.58 p95 7.42 n=8127 | 3px median 3.95 p95 11.64 n=8122 | 5px median 6.73 p95 18.07 n=8008
- M0 dir v: 1px median 0.53 p95 3.56 n=8115 | 2px median 1.11 p95 7.54 n=8069 | 3px median 1.74 p95 12.22 n=7867 | 5px median 3.01 p95 178.70 n=7971
- M1 dir u: 1px median 0.65 p95 11.23 n=7199 | 2px median 0.59 p95 11.72 n=7235 | 3px median 0.55 p95 11.90 n=7237 | 5px median 0.75 p95 20.60 n=7249
- M1 dir v: 1px median 0.60 p95 10.97 n=6959 | 2px median 0.62 p95 21.13 n=6915 | 3px median 0.62 p95 56.38 n=6737 | 5px median 0.74 p95 179.79 n=6846

## Medians (pair_narrow attitude B1/B2 in deg; medium_repeat2 B1 position in m; divergent seeds of 30)
- none 0px: B1 att 0.843, B2-M0 0.334, B2-M1 0.395; B1 pos 0.0219; divergent B2-M0 0, B2-M1 0
- u 1px: B1 att 0.907, B2-M0 0.680, B2-M1 0.779; B1 pos 0.0209; divergent B2-M0 0, B2-M1 0
- v 1px: B1 att 0.931, B2-M0 0.558, B2-M1 0.396; B1 pos 0.0232; divergent B2-M0 0, B2-M1 0
- u 2px: B1 att 0.997, B2-M0 1.090, B2-M1 0.774; B1 pos 0.0198; divergent B2-M0 0, B2-M1 0
- v 2px: B1 att 1.026, B2-M0 0.854, B2-M1 0.426; B1 pos 0.0245; divergent B2-M0 0, B2-M1 0
- u 3px: B1 att 1.093, B2-M0 1.498, B2-M1 0.855; B1 pos 0.0188; divergent B2-M0 0, B2-M1 0
- v 3px: B1 att 1.110, B2-M0 1.186, B2-M1 0.482; B1 pos 0.0261; divergent B2-M0 0, B2-M1 0
- u 5px: B1 att 1.255, B2-M0 2.324, B2-M1 0.983; B1 pos 0.0169; divergent B2-M0 0, B2-M1 0
- v 5px: B1 att 1.317, B2-M0 1.864, B2-M1 0.601; B1 pos 0.0285; divergent B2-M0 0, B2-M1 0