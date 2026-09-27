# Focused Literature Survey

## Directly relevant foundations

| ID | Contribution | Relation to this project | Gap retained |
|---|---|---|---|
| Tang et al. (2025), [DOI](https://doi.org/10.3390/rs17020266) | Fits star-trail projection distributions to extract synchronized endpoint centroid groups. | Inspires multi-centroid estimation from 1D projected intensity profiles. | Star trails encode exposure-time motion; a scattered beam requires spatial cross-section fitting and uncertainty modelling. |
| Kannapiran et al. (2021), [DOI](https://doi.org/10.1109/IROS51168.2021.9636526) | Uses 3D points, lines, and planes in VIO for feature-poor scenes. | Supports Pluecker-line reprojection and inertial fusion. | Their lines come from scene/RGB-D geometry, not intentionally illuminated scattering volumes. |
| Guan et al. (2021), [article](https://opg.optica.org/jlt/abstract.cfm?uri=jlt-39-22-7040) | Fuses visible-light positioning, SLAM, LiDAR, odometry, and rolling-shutter camera. | Establishes the known-light-source localization baseline. | Requires LED identification/direct LOS, not a volumetric beam line as a visual constraint. |
| Crocetti et al. (2025), [arXiv](https://arxiv.org/abs/2502.13708) | Steers active illumination to textured regions for ego-motion in dark scenes. | Shows active light can improve ego-motion. | Treats light as an illumination aid, not as the geometric observation itself. |
| Prybyl et al. (2015), [paper](https://www.fit.vut.cz/research/publication-file/10659/Camera-Pose-Estimation-from-Lines-using-Plucker-Coordinates_paper.pdf) | Camera pose from 2D--3D line correspondences using Pluecker coordinates. | Provides pose-geometry baseline and observability context. | Does not address line extraction from scattering media or IMU uncertainty. |

## Working novelty boundary

The project must demonstrate all three elements together:

1. **Projection-distribution multi-centroid centerline extraction** tailored to lateral scattering;
2. **Covariance-aware active volumetric beam-line factor** for stereo-IMU navigation;
3. **Controlled degraded-visibility validation** against IMU-only, point-source-only, and conventional stereo VIO.

Dropping any of the three risks reducing the work to either ordinary VIO line features, visible-light positioning, or an image-processing-only paper.
