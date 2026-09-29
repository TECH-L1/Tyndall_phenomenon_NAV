# 산란 가시광 빔 중심선 기반 Stereo-IMU Constraint 모델

> 상태: 설계 초안 v0.1  
> 목표: 연무(Mie/Tyndall-type lateral scattering)로 가시화된 **방향성 광축**을 표면 특징점이 아닌
> `volumetric beam line landmark`로 관측하고, stereo-IMU pose 추정에 불확실성을 포함해 결합한다.

## 1. 문제 정의와 연구 주장

일반 VIO는 장면 표면의 texture를 추적한다. 그러나 연무가 짙어지면 표면 texture는 약해지지만,
의도적으로 배치한 좁은 방향성 광원(spotlight/laser/LED+collimator)의 광축은 측방 산란 때문에
영상에서 길쭉한 밝은 구조로 보인다. 이 연구는 이 구조를 다음처럼 사용한다.

1. 각 영상에서 밝은 빔의 **sub-pixel 중심선**을 추정한다.
2. 조사(survey)된 월드 3D 광축을 현재 pose에서 예측한 영상선과 비교한다.
3. fitting 품질에서 얻은 covariance로 line residual을 가중하여 IMU propagation을 보정한다.

핵심 주장은 “연무에서도 잘 보이는 광원 점”이 아니라 **연무가 만들어 준 3D 광축의 선 기하**다.
광도는 range를 단독 복원하는 주 관측치가 아니라, 중심선의 신뢰도를 추정하는 보조 채널로 둔다.

## 2. 좌표계·표기

| 기호 | 의미 |
|---|---|
| `W` | 월드 좌표계 |
| `B` | IMU body 좌표계 |
| `C_l`, `C_r` | 좌·우 카메라 좌표계 |
| `T_CW=(R_CW,t_CW)` | `p_C = R_CW p_W + t_CW`를 만족하는 world-to-camera 변환 |
| `K_C` | 해당 카메라의 intrinsic matrix |
| `u=[u,v,1]^T` | homogeneous pixel |
| `L=(d,m)` | Plücker 3D line. `||d||=1`, `m=p\times d`, `d^T m=0` |
| `ell=[a,b,c]^T` | homogeneous image line. `ell^T u=0` |

광원 `j`의 조사값은 source 위치 `p^W_{s,j}`와 단위 방사 방향 `d^W_j`로 정한다.

\[
L^W_j=(d^W_j,m^W_j),\qquad m^W_j=p^W_{s,j}\times d^W_j.
\]

초기 실험에서는 이 값들을 tape/total station/체커보드 기반 hand-eye 절차로 **사전 측량한 상수**로
취급한다. 광축과 source 위치를 동시에 SLAM state로 푸는 문제는 후속 단계다.

## 3. 핵심 가정

### 3.1 기하·센서 가정

1. 광원, 광축, stereo-IMU extrinsic은 한 시퀀스 안에서 정적이다.
2. 좌·우 카메라는 시간 동기화되어 있고, rectification 및 intrinsic/extrinsic calibration이 유효하다.
3. 빔 발산각은 작업 거리에서 작아 하나의 3D 직선으로 근사할 수 있다.
4. 한 프레임의 빔 ROI는 background subtraction 후 단일 지배 중심선을 가진다.
5. rolling shutter, 포화(saturation), 직접 lens flare가 심한 프레임은 quality gate로 제거한다.

### 3.2 산란·광도 가정

1. 중심선 **위치** 추정에는 빔 단면이 국소적으로 unimodal하다는 것만 요구한다.
2. 첫 모델은 single-scattering 근사가 크게 붕괴하지 않는 농도에서 동작한다고 둔다.
3. 카메라 exposure/gain은 고정하거나 frame metadata로 정규화한다.
4. 다중산란, 포화, 비균일 연무는 “range 관측”으로 억지 해석하지 않고 covariance 증가/관측 거부의
   원인으로 처리한다.

> 주의: 광원 밝기만으로 거리를 구하는 모델은 `1/r^2`, 소광, 광원 방사패턴, 산란 위상함수,
> 카메라 response가 얽혀 있다. v0.1에서는 이를 pose range factor로 사용하지 않는다.

## 4. Projection-distribution multi-centroid 중심선 추출

Tang et al. (2025)은 star trail의 projection distribution에서 시작·끝 시점 centroid를 찾는다.
여기서는 같은 발상을 시간축이 아니라 **빔의 공간 주축**으로 전치한다.

### 4.1 ROI 정렬과 단면 투영

전처리된 ROI `I(u,v)`에서 ridge/Hough/PCA로 초기 주축 방향 `e_s`와 법선 `e_n`을 구한다.
ROI 좌표를 `(s,n)`으로 회전한 뒤, `s_i` 위치마다 좁은 폭 `Delta s`를 적분한 횡단면 profile을 만든다.

\[
P_i(n)=\sum_{|s-s_i|<\Delta s/2}\bigl(I(s,n)-B(s,n)\bigr).
\]

각 profile은 robust Gaussian + background로 맞춘다.

\[
P_i(n)=A_i\exp\left[-\frac{(n-\mu_i)^2}{2\sigma_i^2}\right]+b_{0,i}+b_{1,i}n+\epsilon_i.
\]

여기서 `mu_i`가 `i`번째 **beam-axis centroid**이고, fit Hessian 또는 bootstrap으로 분산
`Var(mu_i)`를 구한다. Gaussian이 부적합하면 intensity-weighted centroid를 fallback으로 쓰되
해당 샘플의 분산을 크게 준다.

### 4.2 중심선과 covariance

가중 total least squares/RANSAC으로 centroid 집합을 2D line `ell_z`에 맞춘다.

\[
\ell_z=\arg\min_{\ell}\n+\sum_i w_i\,\frac{(\ell^T\tilde u_i)^2}{\ell_1^2+\ell_2^2},\qquad
w_i=\frac{q_i}{\operatorname{Var}(\mu_i)+\epsilon}.
\]

`q_i in [0,1]`는 SNR, saturation mask, profile goodness-of-fit, local width stability를 합친 quality다.
결과는 canonical line parameter로 저장한다.

\[
z_\ell=[\theta,\rho]^T,\quad
\ell=[\cos\theta,\sin\theta,-\rho]^T,\quad \rho\ge0.
\]

공분산은 fitting Jacobian `J`와 diagonal weight `W`로 근사한다.

\[
\Sigma_{\ell,raw}\simeq(J^T WJ)^{-1},\qquad
\Sigma_\ell=\gamma_{corr}\Sigma_{\ell,raw}+\Sigma_{cal}+\Sigma_{medium}.
\]

인접 centroid는 같은 빔에서 왔으므로 독립이 아니다. `gamma_corr>1`로 상관을 보수적으로
inflation하며, 초기에 `gamma_corr`는 calibration sequence로 정한다. 다수 centroid를 독립 point
factor로 중복 삽입하지 않는 것이 원칙이다.

## 5. 3D 광축의 영상선 예측

월드 line을 카메라로 변환하면

\[
d^C=R_{CW}d^W,\qquad
m^C=R_{CW}m^W+t_{CW}\times(R_{CW}d^W).
\]

카메라 중심과 3D line이 만드는 interpretation plane의 normal은 `m^C`이므로, 예상 영상선은

\[
\hat\ell\sim K_C^{-T}m^C.
\]

동치로, 어느 중심선 pixel이든 normalized bearing `K_C^{-1}u`가 interpretation plane 위에 있어야 한다.

\[
(m^C)^T K_C^{-1}u=0.
\]

좌·우 카메라에는 동일식을 각각 `T_{C_lW}`, `T_{C_rW}`로 평가한다. 관측된 두 영상선을 공통 frame의
두 interpretation plane으로 back-project하여 3D line을 triangulate할 수도 있지만, v0.1의 주 factor는
**조사된 world line을 직접 재투영하는 방식**이다. 이는 작은 stereo baseline에서의 ill-conditioning을
피한다.

## 6. 추정 상태와 동역학

### 6.1 v0.1 core state

\[
x_k=\left[
{}^Wp_{B,k},\ {}^Wv_{B,k},\ q_{WB,k},\ b_{g,k},\ b_{a,k}
\right].
\]

- position, velocity, attitude 및 gyro/accelerometer bias는 표준 IMU strapdown propagation으로 예측한다.
- camera-IMU extrinsic과 stereo calibration은 검증 완료된 상수로 둔다.
- 구현은 MSCKF/EKF 또는 factor graph 모두 가능하다. 첫 구현은 기존 VIO의 update 단계에 line factor를
  추가하는 것이 가장 짧다.
- **필터 선택 확정 (2026-10-01, `research-log.md` #10):** factor graph(iSAM2/GTSAM)가 "가변적 관측치
  조합(point-source pose factor → beam-line factor → IMU-only)을 자연스럽게 처리한다"는 근거로 한때
  우선 검토됐으나, 이는 EKF에서도 관측 없는 프레임에 update를 생략하고 propagation만 하는 방식(표준
  GPS 음영구간 INS 결합과 동일 구조)으로 동일하게 처리된다. 구현 친숙도를 이유로 **LC-EKF
  (error-state Kalman filter, loosely-coupled)를 1차 구현 타겟으로 확정**한다. 광원 ≥3개 프레임은
  point-source pose factor(PnP를 필터 밖에서 먼저 풀어 얻은 (R̂,t̂,Σ_pose)를 EKF 측정치로 사용)를,
  1~2개는 본 절의 beam-line factor를, 0개는 propagation만 적용한다. NIS(=innovation의 정규화 제곱)로
  일관성을 검증한다 — 아래 `chi^2` 게이트와 수학적으로 동일한 도구다. factor graph/tightly-coupled는
  스무딩·재선형화가 필요해지는 후속 확장으로 남긴다.

### 6.2 선택 확장 상태

\[
x_k^+=\left[x_k,\eta_k\right],\qquad \eta_k=\log\beta_k.
\]

`beta`는 유효 소광계수다. v0.1에서는 state에 넣지 않고 `Sigma_medium`을 조절하는 quality latent로
사용한다. 광원 출력, 노출, 연무 기준계가 확보된 후에만 random walk 상태로 승격한다.

미측량 광축까지 동시에 추정하려면 line마다 4-DOF minimal Plücker error state를 추가할 수 있으나,
초기 논문에서는 known-beacon 모델과 섞지 않는다.

## 7. Beam-line measurement model

관측은 추출기 출력 `z_{ell,k}=[theta_k,rho_k]^T`이며,

\[
z_{\ell,k}=h_\ell(x_k;L_j^W,K_C,T_{CB})+v_{\ell,k},\qquad
v_{\ell,k}\sim\mathcal N(0,\Sigma_{\ell,k}).
\]

예측선 `hat ell=[a,b,c]^T`는 같은 canonical parameter `hat z_ell=[hat theta,hat rho]^T`로 바꾼다.
innovation은

\[
r_\ell=
\begin{bmatrix}
\operatorname{wrap}(\theta-\hat\theta)\\
\rho-\hat\rho
\end{bmatrix},\qquad
\chi^2=r_\ell^T\Sigma_\ell^{-1}r_\ell.
\]

`chi^2` gate, Huber/Cauchy robust loss 및 minimum beam-length/SNR gate를 모두 통과한 경우에만 EKF update
또는 factor insertion을 한다.

point-to-line residual을 직접 쓸 경우에는

\[
r_i=\frac{\hat\ell^T\tilde u_i}{\sqrt{\hat\ell_1^2+\hat\ell_2^2}}
\]

를 사용할 수 있다. 이 경우에도 centroid correlation을 반영한 full covariance가 없으면, line-level
`[theta,rho]` factor를 우선한다.

## 8. 가관측성 및 배치 원칙

| 관측 조합 | 순간 기하 제약 | 남는 주요 모호성 |
|---|---:|---|
| 단안 + 알려진 3D 광축 1개 | 2 DOF | pose 4 DOF가 미결정 |
| stereo + 알려진 3D 광축 1개 | 최대 4 DOF | 광축 방향 translation, 광축 주위 rotation에 약함 |
| stereo line + 알려진 source endpoint | 약 5 DOF | 광축 주위 rotation이 약함 |
| 서로 비평행인 광축 2개 이상 + IMU | 강한 pose 제약 | 실제 배치·시야 공통성이 관건 |

따라서 **광축 하나만으로 absolute 6-DOF를 주장하지 않는다.** 한 개 빔은 IMU drift를 누르는 보조 constraint로
유효하고, full-pose resection을 목표로 하면 다음 촬영에서 비평행 빔 2--3개와 식별 가능한 source endpoint를
배치한다.

## 9. 처리 파이프라인

```text
rectified stereo image + IMU
  -> fixed-exposure / background normalization / saturation mask
  -> candidate beam ROI (ridge + temporal association)
  -> PCA axis initialization
  -> transverse projection distributions P_i(n)
  -> robust multi-centroid {mu_i, Var(mu_i), q_i}
  -> weighted line fit (theta, rho, Sigma_ell)
  -> left-right beam/source association and quality gate
  -> predicted surveyed beam-line reprojection
  -> robust covariance-aware Stereo-IMU update
```

## 10. 최소 검증 계획과 성공 판정

### Stage 0 — 현 데이터 feasibility

1. `/left/image_rect`, `/right/image_rect`에서 동일 광축 candidate가 동시에 검출되는지 확인한다.
2. frame별 beam length, `Sigma_ell`, inlier ratio, 좌우 epipolar/3D-line consistency를 기록한다.
3. source point와 beam-line의 연결이 시간적으로 유지되는지 확인한다.

성공은 “밝은 blob이 있다”가 아니라, 충분한 연속 프레임에서 유한하고 재현 가능한 `Sigma_ell`과
좌우 일관성을 얻는 것이다.

### Stage 1 — 제어 촬영

- 같은 경로에서 clear / low / medium / high haze 조건을 반복한다.
- surveyed non-parallel beam 2--3개, 알려진 source 위치·방향, 고정 exposure/gain을 둔다.
- motion-capture/total station/정밀 wheel-encoder 등으로 GT를 추가한다.

비교군은 IMU-only, point-source-only, conventional stereo VIO, beam-line-only+IMU, 그리고
full fusion이다. 주요 지표는 ATE/RPE, update acceptance, NIS consistency, beam constraint의
reprojection error 및 haze level별 failure rate다.

## 11. 명시적으로 피할 주장

- “Tyndall beam 하나로 full 6-DOF pose를 즉시 복원한다.”
- “밝기 하나만으로 보정 없는 절대 range를 얻는다.”
- “한 광축의 많은 centroid는 많은 독립 랜드마크다.”
- “인공 연무 전체를 단일산란 Beer--Lambert로 항상 설명할 수 있다.”

## 12. 초기 구현 순서

1. 오프라인 좌영상에서 ROI 기반 multi-centroid/line covariance 추출기를 만든다.
2. 좌우 프레임 동시 검출과 line/source association을 추가한다.
3. 조사 line을 넣은 재투영 residual과 NIS gate를 구현한다.
4. IMU-only 대비 constraint update의 일관성부터 검증한다.
5. 새 제어 데이터 확보 후 기존 VIO와 정량 비교한다.

## 참고

- Tang et al., *Multi-Centroid Extraction Method for High-Dynamic Star Sensors Based on Projection Distribution of Star Trail*, Remote Sensing, 2025. https://doi.org/10.3390/rs17020266
- 내부 데이터 상태와 기존 아이디어: `_STATUS.md`, `research-log.md`
