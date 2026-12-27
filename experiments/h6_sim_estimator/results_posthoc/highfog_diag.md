## A. Detection level (T4)
| run | core detected | median center offset px | p95 offset px | fragmented cores | wrong-peak cores | mean peak of true core |
|---|---|---|---|---|---|---|
| medium_repeat2 | 100 % | 1.12 | 3.71 | 31.1 % | 0.8 % | 136 |
| high_all4 | 100 % | 2.30 | 6.99 | 37.8 % | 28.9 % | 149 |

## B. Estimator timeline (T4, high_all4, rule R1, seeds 200-229)

### B1: divergent 20 of 30
| group | n | accepted point updates per frame, frames 0-19 | wrong-associated updates in frames 0-19 | attitude error at frame 20 [deg] | attitude error at frame 100 [deg] | first frame with position error > 0.5 m | accepted per frame after that | accepted per frame, frames 200-399 |
|---|---|---|---|---|---|---|---|---|
| divergent | 20 | 5.62 | 49.50 | 2.70 | 2.79 | 207.00 | 0.02 | 0.02 |
| not divergent | 10 | 5.47 | 0.00 | 0.94 | 0.94 | n/a | n/a | 5.00 |

### B2: divergent 18 of 30
| group | n | accepted point updates per frame, frames 0-19 | wrong-associated updates in frames 0-19 | attitude error at frame 20 [deg] | attitude error at frame 100 [deg] | first frame with position error > 0.5 m | accepted per frame after that | accepted per frame, frames 200-399 |
|---|---|---|---|---|---|---|---|---|
| divergent | 18 | 5.67 | 50.50 | 2.41 | 2.58 | 207.00 | 0.02 | 0.03 |
| not divergent | 12 | 5.38 | 0.00 | 0.68 | 0.72 | n/a | n/a | 5.00 |
## A2. How often the strongest nearby blob outshines the true core (R1 would discard the true core if that blob is inside the gate)
| run | true core is not the strongest blob within 40 px | a blob within 40 px has >= 2x the true core peak | median peak ratio (strongest nearby / true core), those cases |
|---|---|---|---|
| medium_repeat2 | 0.8 % | 0.0 % | 1.03 |
| high_all4 | 28.9 % | 0.0 % | 1.15 |
## C. Counterfactual: only the true core blobs are given to the filter (association is trivially correct; fog center bias and core shape remain). T4, high_all4, R1, seeds 200-229
| estimator | detections given | divergent of 30 | median position RMSE [m] | median attitude RMSE [deg] |
|---|---|---|---|---|
| B1 | all blobs (as in the study) | 20 | 2.359 | 2.465 |
| B1 | true core blobs only | 11 | 0.020 | 0.767 |
| B2 | all blobs (as in the study) | 18 | 1.308 | 1.125 |
| B2 | true core blobs only | 6 | 0.012 | 0.499 |
## D. Counterfactual 2: true core blobs only, and the filter measurement noise for points raised from 1.0 px. T4, high_all4, R1, seeds 200-229
| estimator | assumed point noise [px] | divergent of 30 | median position RMSE [m] | median attitude RMSE [deg] |
|---|---|---|---|---|
| B1 | 1 | 11 | 0.020 | 0.767 |
| B1 | 2 | 0 | 0.014 | 0.877 |
| B1 | 3 | 0 | 0.015 | 0.800 |
| B1 | 5 | 0 | 0.015 | 0.675 |
| B2 | 1 | 6 | 0.012 | 0.499 |
| B2 | 2 | 0 | 0.010 | 0.690 |
| B2 | 3 | 0 | 0.011 | 0.611 |
| B2 | 5 | 0 | 0.010 | 0.462 |
## E. Counterfactual 3: all blobs as in the study (association errors possible), only the assumed point noise changed. T4, high_all4, R1, seeds 200-229
| estimator | assumed point noise [px] | divergent of 30 | median position RMSE [m] | median attitude RMSE [deg] |
|---|---|---|---|---|
| B1 | 1 | 20 | 2.359 | 2.465 |
| B1 | 2 | 11 | 0.014 | 0.895 |
| B1 | 3 | 0 | 0.016 | 0.815 |
| B1 | 5 | 0 | 0.015 | 0.677 |
| B2 | 1 | 18 | 1.308 | 1.125 |
| B2 | 2 | 11 | 0.011 | 0.708 |
| B2 | 3 | 0 | 0.012 | 0.628 |
| B2 | 5 | 0 | 0.011 | 0.465 |