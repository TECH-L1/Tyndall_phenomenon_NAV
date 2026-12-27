# Beam-Line Constraint Model for Stereo-IMU Estimation

> Status: design draft v0.1 (English share copy of `beam_line_constraint_model.md`)
> Confidential until publication. Share only with lab members and the advisor.

## 1. Idea

A narrow directional source (spotlight, laser, LED with collimator) becomes visible as a bright line in haze because of lateral scattering. We treat the **3D beam axis** as a line landmark rather than a surface feature:

1. Extract a sub-pixel centerline of the beam in each image, with covariance.
2. Reproject the surveyed world-frame axis with the current pose estimate and compare it to the observed line.
3. Weight the residual by the fitted covariance and correct IMU propagation.

Beam brightness is not used as a range measurement. It only informs the confidence of the centerline.

## 2. Notation

| Symbol | Meaning |
|---|---|
| $W,\ B,\ C_l,\ C_r$ | world, IMU body, left camera, right camera frames |
| $T_{CW}=(R_{CW},t_{CW})$ | world-to-camera: $p_C=R_{CW}p_W+t_{CW}$ |
| $K_C$ | camera intrinsic matrix |
| $\tilde u=[u,v,1]^\top$ | homogeneous pixel |
| $L=(d,m)$ | Plücker line, $\lVert d\rVert=1$, $m=p\times d$, $d^\top m=0$ |
| $\ell=[a,b,c]^\top$ | homogeneous image line, $\ell^\top\tilde u=0$ |

Source $j$ is surveyed by position $p^W_{s,j}$ and unit direction $d^W_j$:

$$
L^W_j=(d^W_j,\,m^W_j),\qquad m^W_j=p^W_{s,j}\times d^W_j .
$$

In v0.1 these are constants (tape, total station, checkerboard hand-eye). Jointly estimating them is future work.

## 3. Assumptions

**Geometry and sensors**

1. Source, axis, and stereo-IMU extrinsics are static within a sequence.
2. Cameras are synchronized and rectification, intrinsics, extrinsics are valid.
3. Divergence is small over the working range, so the beam is one 3D line.
4. After background subtraction, each beam ROI has one dominant centerline.
5. Frames with saturation, rolling-shutter distortion, or direct lens flare are gated out.

**Scattering and photometry**

1. Centerline *position* only needs a locally unimodal cross-section.
2. Single scattering is a reasonable approximation at the operating density.
3. Exposure and gain are fixed or normalized with frame metadata.
4. Multiple scattering, saturation, and non-uniform haze inflate covariance or reject the observation; they are not interpreted as range.

## 4. Centerline extraction

### 4.1 Cross-section profiles

Rotate the ROI $I$ into axis/normal coordinates $(s,n)$ using an initial principal axis from ridge/Hough/PCA. With background $B$ and slab width $\Delta s$,

$$
P_i(n)=\sum_{|s-s_i|<\Delta s/2}\bigl(I(s,n)-B(s,n)\bigr).
$$

Each profile is fit by a robust Gaussian plus linear background:

$$
P_i(n)=A_i\exp\!\left[-\frac{(n-\mu_i)^2}{2\sigma_i^2}\right]+b_{0,i}+b_{1,i}n+\epsilon_i .
$$

$\mu_i$ is the $i$-th centroid and $\operatorname{Var}(\mu_i)$ comes from the fit Hessian or a bootstrap. If the Gaussian fit fails, use the intensity-weighted centroid with inflated variance.

### 4.2 Line fit

$$
\ell_z=\arg\min_{\ell}\ \sum_i w_i\,\frac{(\ell^\top\tilde u_i)^2}{\ell_1^2+\ell_2^2},\qquad
w_i=\frac{q_i}{\operatorname{Var}(\mu_i)+\epsilon},
$$

where $q_i\in[0,1]$ combines SNR, saturation mask, profile goodness of fit, and local width stability. The canonical parameters are

$$
z_\ell=[\theta,\rho]^\top,\qquad \ell=[\cos\theta,\ \sin\theta,\ -\rho]^\top,\quad \rho\ge 0 .
$$

### 4.3 Covariance

With fitting Jacobian $J$ and diagonal weight matrix $W$,

$$
\Sigma_{\ell,\mathrm{raw}}\simeq(J^\top W J)^{-1},\qquad
\Sigma_\ell=\gamma_{\mathrm{corr}}\,\Sigma_{\ell,\mathrm{raw}}+\Sigma_{\mathrm{cal}}+\Sigma_{\mathrm{medium}} .
$$

Neighboring centroids come from the same beam and are correlated, so $\gamma_{\mathrm{corr}}>1$ (set from a calibration sequence). Centroids are never inserted as independent point factors.

## 5. Predicted image line

Transform the world line into the camera:

$$
d^C=R_{CW}d^W,\qquad
m^C=R_{CW}m^W+t_{CW}\times(R_{CW}d^W).
$$

The interpretation plane through the camera center has normal $m^C$, so

$$
\hat\ell\sim K_C^{-\top}m^C,
\qquad
(m^C)^\top K_C^{-1}\tilde u=0\ \ \text{for any pixel on the beam.}
$$

Evaluate this for $T_{C_lW}$ and $T_{C_rW}$ separately. The primary factor reprojects the **surveyed** line directly; triangulating a line from the two observed lines is avoided because of ill-conditioning at short baselines.

## 6. State and dynamics

### 6.1 Core state

$$
x_k=\bigl[{}^Wp_{B,k},\ {}^Wv_{B,k},\ q_{WB,k},\ b_{g,k},\ b_{a,k}\bigr].
$$

Standard strapdown IMU propagation. Camera-IMU extrinsics and stereo calibration are fixed. The first implementation is a loosely coupled error-state EKF:

| Beams visible | Update |
|---|---|
| $\ge 3$ sources | point-source pose factor (PnP solved outside the filter, $(\hat R,\hat t,\Sigma_{\mathrm{pose}})$ as measurement) |
| 1–2 | beam-line factor (this document) |
| 0 | propagation only |

Consistency is checked with NIS, which is the same quantity as the $\chi^2$ gate below. Factor-graph / tightly coupled variants are deferred.

### 6.2 Optional extension

$$
x^+_k=[x_k,\ \eta_k],\qquad \eta_k=\log\beta_k ,
$$

with $\beta$ the effective extinction coefficient. In v0.1 it is not a state; it only scales $\Sigma_{\mathrm{medium}}$. Unsurveyed axes would add a 4-DOF minimal Plücker error state per line, kept separate from the known-beacon model.

## 7. Measurement model

$$
z_{\ell,k}=h_\ell(x_k;\,L^W_j,K_C,T_{CB})+v_{\ell,k},\qquad
v_{\ell,k}\sim\mathcal N(0,\Sigma_{\ell,k}).
$$

Convert $\hat\ell$ to $\hat z_\ell=[\hat\theta,\hat\rho]^\top$. The innovation and gate statistic are

$$
r_\ell=
\begin{bmatrix}\operatorname{wrap}(\theta-\hat\theta)\\ \rho-\hat\rho\end{bmatrix},
\qquad
\chi^2=r_\ell^\top\Sigma_\ell^{-1}r_\ell .
$$

The update is applied only if $\chi^2$, a Huber/Cauchy robust loss, and minimum beam-length / SNR gates all pass.

Point-to-line alternative:

$$
r_i=\frac{\hat\ell^\top\tilde u_i}{\sqrt{\hat\ell_1^2+\hat\ell_2^2}} .
$$

It requires the full centroid covariance; otherwise prefer the line-level $[\theta,\rho]$ factor.

## 8. Observability

| Observation | Instantaneous constraint | Remaining ambiguity |
|---|---:|---|
| mono + 1 known axis | 2 DOF | 4 pose DOF |
| stereo + 1 known axis | up to 4 DOF | translation along the axis, rotation about it |
| stereo line + known source endpoint | about 5 DOF | rotation about the axis |
| $\ge 2$ non-parallel axes + IMU | strong pose constraint | placement and shared field of view |

A single beam does **not** give absolute 6-DOF. It is an auxiliary constraint that suppresses IMU drift. Full-pose resection needs 2–3 non-parallel beams and identifiable source endpoints.

## 9. Pipeline

```text
rectified stereo + IMU
  -> fixed exposure / background normalization / saturation mask
  -> beam ROI candidates (ridge + temporal association)
  -> PCA axis initialization
  -> transverse profiles P_i(n)
  -> robust centroids {mu_i, Var(mu_i), q_i}
  -> weighted line fit (theta, rho, Sigma_ell)
  -> left-right association + quality gate
  -> reprojection of surveyed line
  -> robust covariance-aware stereo-IMU update
```

## 10. Validation plan

**Stage 0 (existing data):** detect the same axis in both cameras; log beam length, $\Sigma_\ell$, inlier ratio, epipolar and 3D-line consistency; check temporal continuity of the source-to-beam link. Success means finite, reproducible $\Sigma_\ell$ and left-right consistency over many consecutive frames, not "a bright blob exists."

**Stage 1 (controlled capture):** repeat one path at clear / low / medium / high haze with 2–3 surveyed non-parallel beams, known source poses, fixed exposure, and external ground truth. Baselines: IMU-only, point-source-only, conventional stereo VIO, beam-line + IMU, full fusion. Metrics: ATE/RPE, update acceptance, NIS consistency, beam reprojection error, failure rate by haze level.

## 11. Claims to avoid

- One beam recovers full 6-DOF pose.
- Brightness alone gives uncalibrated absolute range.
- Many centroids on one axis are many independent landmarks.
- Artificial haze is always explained by single-scattering Beer–Lambert.

## Reference

- Tang et al., *Multi-Centroid Extraction Method for High-Dynamic Star Sensors Based on Projection Distribution of Star Trail*, Remote Sensing, 2025. https://doi.org/10.3390/rs17020266
