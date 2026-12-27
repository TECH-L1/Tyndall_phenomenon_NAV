## Corrected medium condition (medium_repeat2..5 replace the modified medium_all4 map; POST-HOC)
| run | est | pos RMSE m [5-95] | att RMSE deg [5-95] | acc pt | acc ang | mis-assoc |
|---|---|---|---|---|---|---|
| medium_repeat2 | B1 | 0.058 [0.055-0.065] | 2.419 [2.280-2.575] | 1688 | 0 | 14 |
| medium_repeat2 | B2 | 0.013 [0.012-0.036] | 0.524 [0.494-1.400] | 1678 | 1414 | 0 |
| medium_repeat3 | B1 | 0.059 [0.055-0.065] | 2.419 [2.284-2.579] | 1688 | 0 | 15 |
| medium_repeat3 | B2 | 0.013 [0.012-0.036] | 0.525 [0.494-1.400] | 1680 | 1418 | 0 |
| medium_repeat4 | B1 | 0.058 [0.055-0.065] | 2.419 [2.279-2.578] | 1688 | 0 | 14 |
| medium_repeat4 | B2 | 0.013 [0.012-0.035] | 0.525 [0.492-1.400] | 1678 | 1408 | 0 |
| medium_repeat5 | B1 | 0.059 [0.055-0.065] | 2.419 [2.280-2.575] | 1689 | 0 | 14 |
| medium_repeat5 | B2 | 0.013 [0.012-0.036] | 0.525 [0.494-1.400] | 1679 | 1420 | 0 |

H6-1 at corrected medium: pos ratio 0.134, att ratio 2.507 -> FAIL
no-harm at corrected medium (B2/B1): pos 0.222, att 0.217 -> PASS

## Detector centroid bias vs oracle projection (evaluation use of oracle; active sources, blob within 15 px)
| condition | eye | n matched / n expected | median dx px | median dy px | RMS offset px |
|---|---|---|---|---|---|
| clear_all4 | left | 800/1600 | -0.53 | -0.56 | 0.79 |
| low_all4 | left | 800/1600 | -0.29 | -0.55 | 0.92 |
| medium_repeat2 | left | 999/1600 | +0.26 | -0.32 | 2.97 |
| high_all4 | left | 1479/1600 | +0.02 | +0.52 | 5.53 |