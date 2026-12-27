# Trackable texture by fog condition

| run | fog | corners_f100 | corners_f300 | tracks_started | median_survival_frames | mean_survival_frames | frac_alive_at_399 | mean_gray | gray_std |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gate0 | 0.000000 | 140 | 265 | 140 | 121.500000 | 142.071429 | 0.314286 | 15.326472 | 15.769318 |
| medium_off | 0.040000 | 141 | 270 | 141 | 120.000000 | 137.673759 | 0.297872 | 15.236787 | 15.673469 |
| envoff_f0250 | 0.250000 | 142 | 273 | 142 | 122.000000 | 142.126761 | 0.309859 | 14.844148 | 15.228036 |
| envoff_f0500 | 0.500000 | 144 | 267 | 144 | 122.500000 | 142.680556 | 0.305556 | 14.406152 | 14.701751 |
| envoff_f1000 | 1.000000 | 140 | 272 | 140 | 120.500000 | 137.007143 | 0.292857 | 13.614248 | 13.692111 |

## Changes by fog level

All T4 runs have no light sources.
- Fog 0.0: gate0 has 140 frame-100 corners and 265 frame-300 corners, versus 140 and 265 at fog 0.0; median survival is 121.5 frames and 31.4% remain alive at frame 399 (baseline 121.5 frames and 31.4%).
- Fog 0.04: medium_off has 141 frame-100 corners and 270 frame-300 corners, versus 140 and 265 at fog 0.0; median survival is 120.0 frames and 29.8% remain alive at frame 399 (baseline 121.5 frames and 31.4%).
- Fog 0.25: envoff_f0250 has 142 frame-100 corners and 273 frame-300 corners, versus 140 and 265 at fog 0.0; median survival is 122.0 frames and 31.0% remain alive at frame 399 (baseline 121.5 frames and 31.4%).
- Fog 0.5: envoff_f0500 has 144 frame-100 corners and 267 frame-300 corners, versus 140 and 265 at fog 0.0; median survival is 122.5 frames and 30.6% remain alive at frame 399 (baseline 121.5 frames and 31.4%).
- Fog 1.0: envoff_f1000 has 140 frame-100 corners and 272 frame-300 corners, versus 140 and 265 at fog 0.0; median survival is 120.5 frames and 29.3% remain alive at frame 399 (baseline 121.5 frames and 31.4%).

## Mask coverage

| run | mean excluded | min excluded | max excluded | excluded f100 | excluded f300 |
| --- | --- | --- | --- | --- | --- |
| gate0 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| medium_off | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| envoff_f0250 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| envoff_f0500 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| envoff_f1000 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |

## Measurement definitions

Grayscale uses OpenCV BGR-to-gray conversion; the full-frame median determines the bright-pixel threshold, and a 61×61 ellipse dilates pixels above 200 or more than 60 above that median in each frame.

Corner counts at frames 100 and 300 are independent and capped at 500; only frame-100 corners start tracks, with no replenishment, and each surviving track is checked against the current allowed mask.

Survival includes frame 100 (range 1–300 frames); forward and backward LK statuses must succeed and round-trip error must be at most 1 pixel, with subpixel mask lookup using the containing pixel.

track_survival_T4.csv records each starting corner, its survival length, last surviving frame, and final alive status.

mean_gray and gray_std are pooled population statistics of unmasked pixels across all 400 frames (including static frames 0–99); survival statistics cover frames 100–399 (20 Hz).

The adaptive mask changes the region being measured between conditions; masked-area differences and the 500-corner cap can limit direct comparisons, and long-term track survival also reflects camera motion and visibility.
