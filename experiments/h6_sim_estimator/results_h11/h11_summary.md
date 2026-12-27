B0 (T4, seeds 500-529): median pos 0.522 m

## H11-1: R1-failing moderate-fog cells (7): premise = R1 usable (both estimators) in <= 2 cells; criterion = R3b usable in >= 5 of 7
| cell | div B1/B2 R1 | div B1/B2 R3a | div B1/B2 R3b | usable R1 / R3a / R3b | att B1/B2 R3b |
|---|---|---|---|---|---|
| env_f020_i4500 | 14/17 | 5/5 | 5/5 | 0 / 0 / 0 | 0.61/0.43 |
| env_f040_i4500 | 20/15 | 11/5 | 11/5 | 0 / 0 / 0 | 0.81/0.48 |
| env_f080_i1500 | 18/16 | 8/3 | 8/3 | 0 / 0 / 0 | 0.67/0.46 |
| env_f080_i4500 | 14/13 | 0/1 | 0/1 | 0 / 1 / 1 | 0.84/0.43 |
| high_all4 | 20/15 | 11/5 | 11/5 | 0 / 0 / 0 | 0.81/0.48 |
| env_f120_i4500 | 9/8 | 5/3 | 5/3 | 0 / 0 / 0 | 1.05/0.52 |
| env_f0250_i1500 | 14/15 | 0/1 | 0/1 | 0 / 1 / 1 | 0.84/0.43 |
- R1 usable cells: 0/7 -> premise REPLICATED
- R3b usable cells: 2/7 -> NOT SUPPORTED ; R3a usable cells (secondary): 2/7

## H11-2a: no harm in the 10 cells where R1 was usable (H10): R3b usable in >= 9 of 10
- R3b usable: 10/10 -> SUPPORTED ; largest median ratio R3b/R1 over cells: 1.000 (cells above 1.1: 0)

## H11-2b: no harm on the H8 medium cells (4 trajectories x 4 conditions = 16 cells x B1,B2): R3b divergent seeds <= 2/30 in >= 30 of 32 (cell, estimator) pairs
- pairs with divergence <= 2: 32/32 -> SUPPORTED ; largest median ratio R3b/R1: 1.004

## C0 control: accepted point updates with no active source (max over seeds)
- gate0: R1 B1 0, R1 B2 0, R3a B1 0, R3a B2 0, R3b B1 0, R3b B2 0
- medium_off: R1 B1 0, R1 B2 0, R3a B1 0, R3a B2 0, R3b B1 0, R3b B2 0

## H11-3 (descriptive): beam-axis survey error (random tilt sigma 0, 1, 2 deg), divergent B1/B2 | median att B1/B2
| cell | axis sigma | R1 | R3a | R3b |
|---|---|---|---|---|
| env_f040_i4500 | 0.0 | 20/15 | 2.50/1.25 | 11/5 | 0.81/0.48 | 11/5 | 0.81/0.48 |
| env_f040_i4500 | 1.0 | 20/16 | 2.50/2.03 | 11/7 | 0.81/0.64 | 11/7 | 0.81/0.64 |
| env_f040_i4500 | 2.0 | 20/16 | 2.50/1.96 | 11/6 | 0.81/0.80 | 11/6 | 0.81/0.80 |
| env_f080_i1500 | 0.0 | 18/16 | 3.05/2.52 | 8/3 | 0.67/0.46 | 8/3 | 0.67/0.46 |
| env_f080_i1500 | 1.0 | 18/15 | 3.05/2.18 | 8/2 | 0.67/0.56 | 8/2 | 0.67/0.56 |
| env_f080_i1500 | 2.0 | 18/15 | 3.05/1.84 | 8/2 | 0.67/0.71 | 8/2 | 0.67/0.71 |
| high_all4 | 0.0 | 20/15 | 2.55/1.48 | 11/5 | 0.81/0.48 | 11/5 | 0.81/0.48 |
| high_all4 | 1.0 | 20/17 | 2.55/2.06 | 11/8 | 0.81/0.65 | 11/8 | 0.81/0.65 |
| high_all4 | 2.0 | 20/17 | 2.55/1.90 | 11/7 | 0.81/0.78 | 11/7 | 0.81/0.78 |

## Extreme-fog cells (descriptive): divergent B1/B2
- env_f0500_i1500: R1 11/16, R3a 16/23, R3b 16/23
- env_f0500_i4500: R1 13/10, R3a 13/10, R3b 13/10
- env_f1000_i1500: R1 8/13, R3a 8/13, R3b 8/13
- env_f1000_i4500: R1 16/21, R3a 16/21, R3b 16/21