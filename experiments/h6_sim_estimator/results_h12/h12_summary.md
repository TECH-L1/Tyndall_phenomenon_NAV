## H12-0 premise (new seeds 600-629): F0 holds at nominal and fails at src_pos 0.01 m or src_axis 1 deg
- F0 nominal holds = True; F0 src_pos 0.01 holds = False; F0 src_axis 1 deg holds = False -> premise REPLICATED

## holds per filter and setting (flags a,b,c per trajectory : B2/B1 attitude ratio at pair_narrow, max divergent seeds)
| factor | level | F0 | F1 | F2 | F3 |
|---|---|---|---|---|---|
| none | 0.0 | yes T1 111 0.41,1 / T4 111 0.21,3 | NO T1 101 0.64,0 / T4 111 0.50,1 | NO T1 101 0.51,0 / T4 111 0.47,1 | NO T1 011 0.43,0 / T4 101 0.74,0 |
| src_pos | 0.01 | NO T1 101 0.54,2 / T4 110 0.35,5 | NO T1 101 0.57,1 / T4 111 0.27,2 | yes T1 111 0.28,0 / T4 111 0.35,1 | NO T1 001 0.53,0 / T4 101 0.73,0 |
| src_pos | 0.02 | NO T1 111 0.47,3 / T4 110 0.44,7 | yes T1 111 0.46,3 / T4 111 0.26,1 | NO T1 011 0.20,0 / T4 111 0.44,0 | NO T1 011 0.45,0 / T4 101 0.82,0 |
| src_pos | 0.05 | NO T1 111 0.27,2 / T4 010 0.31,10 | yes T1 111 0.30,0 / T4 111 0.29,0 | yes T1 111 0.23,0 / T4 111 0.33,0 | NO T1 011 0.46,0 / T4 101 0.67,0 |
| src_axis | 1.0 | NO T1 101 0.68,1 / T4 111 0.33,3 | NO T1 101 0.85,0 / T4 101 0.83,1 | NO T1 101 0.60,0 / T4 101 0.74,1 | NO T1 011 0.44,0 / T4 101 0.79,0 |
| src_axis | 2.0 | NO T1 101 1.31,1 / T4 101 0.60,3 | NO T1 101 0.94,1 / T4 101 0.89,1 | NO T1 101 0.66,0 / T4 101 0.92,1 | NO T1 011 0.46,0 / T4 101 0.90,0 |
| src_axis | 5.0 | NO T1 101 1.80,1 / T4 101 1.02,3 | NO T1 101 1.06,1 / T4 101 0.93,1 | NO T1 101 0.64,0 / T4 101 0.95,1 | NO T1 001 0.56,0 / T4 101 1.13,0 |

## H12-1: F1 or F2 holds at BOTH src_pos 0.01 m and src_axis 1 deg
- F1: src_pos 0.01 False, src_axis 1.0 False
- F2: src_pos 0.01 True, src_axis 1.0 False
- -> NOT SUPPORTED

## H12-2: tolerance (largest level with all lower tested levels holding) of F1 or F2 exceeds F0 for both factors
- F0 src_pos: tolerance below lowest tested level
- F0 src_axis: tolerance below lowest tested level
- F1 src_pos: tolerance below lowest tested level
- F1 src_axis: tolerance below lowest tested level
- F2 src_pos: tolerance 0.01
- F2 src_axis: tolerance below lowest tested level
- F3 src_pos: tolerance below lowest tested level
- F3 src_axis: tolerance below lowest tested level
- -> NOT SUPPORTED

## H12-3: no harm at nominal (F1, F2, F3 hold at nominal and median pos/att within 1.1 x F0 in every trajectory, condition, estimator cell)
- F1: holds False, largest ratio to F0 1.139
- F2: holds False, largest ratio to F0 3.113
- F3: holds False, largest ratio to F0 7.428
- -> NOT SUPPORTED

## H12-4 (descriptive): map recovery, median initial -> final map error (F2, F3), B2 at pair_narrow, both trajectories pooled
- src_pos 0.01 F2: position 16.7 -> 17.4 mm, axis 0.00 -> 0.08 deg
- src_pos 0.01 F3: position 16.7 -> 21.1 mm, axis 0.00 -> 0.41 deg
- src_pos 0.02 F2: position 33.3 -> 30.2 mm, axis 0.00 -> 0.11 deg
- src_pos 0.02 F3: position 33.3 -> 32.0 mm, axis 0.00 -> 0.40 deg
- src_pos 0.05 F2: position 83.3 -> 66.7 mm, axis 0.00 -> 0.15 deg
- src_pos 0.05 F3: position 83.3 -> 79.5 mm, axis 0.00 -> 0.29 deg
- src_axis 1.0 F2: position 0.0 -> 5.2 mm, axis 0.75 -> 0.78 deg
- src_axis 1.0 F3: position 0.0 -> 15.6 mm, axis 0.75 -> 0.84 deg
- src_axis 2.0 F2: position 0.0 -> 4.7 mm, axis 1.50 -> 1.25 deg
- src_axis 2.0 F3: position 0.0 -> 15.4 mm, axis 1.50 -> 1.32 deg
- src_axis 5.0 F2: position 0.0 -> 4.0 mm, axis 3.76 -> 2.64 deg
- src_axis 5.0 F3: position 0.0 -> 14.1 mm, axis 3.76 -> 2.76 deg