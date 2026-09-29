# Point-Source Pose Synthetic Feasibility — H5 (pre-registration)

> Pre-registered before any code is run, per this track's convention
> (`research-log.md` #2, #7). This is the point-source analogue of what
> `h2`/`h2.1` and `h3` did for the beam-line path before `h1`'s real capture:
> exercise the geometric/filter algorithm end-to-end in simulation while the
> real blocker (`_STATUS.md` — OAK-D rectification not yet re-verified) is
> still open.

## Why this protocol exists

`_STATUS.md`의 `blocker`가 풀리기 전까지는 `h4_point_source_pnp_feasibility`의
실물 촬영을 진행할 수 없다. 그 공백 동안 point-source PnP 경로의 기하·필터
알고리즘 자체는 synthetic 데이터로 먼저 검증할 수 있다 — `h2`/`h2.1`(beam-line
프런트엔드)과 `h3`(beam-line pose MAP)가 이미 이 track에서 쓴 방법이다.

## 시나리오 가정

- 광원 4개, 비공선·비공면 배치(`capture_plan.md`/`point_source_map.template.yaml`과
  동일한 서베이 관례), 색상 R/G/B/W로 구분.
- **"같은 광량으로 보이는" 가정**: 소스마다 거리 $s_i$·산란각 $\theta_i$가 달라도
  카메라에 도달하는 산란광 세기가 서로 같도록 $I_{0,i}$가 사전에 조정됐다고
  가정한다. 광학 섹션의 단일산란 모델
  $L_{sc}(s,\theta)=I_0e^{-\beta s}\cdot\beta\cdot p(\theta;g)\cdot e^{-\beta r_{cam}}/r_{cam}^2$에서
  $I_{0,i}$를 소스별로 다르게 주면 목표 $L_{sc,i}$를 맞출 수 있다 — 물리 법칙의
  예외가 아니라 조명 스펙 설계다.
- 결과: **밝기가 correspondence에도 range 추정에도 신호가 되지 못한다.** 이
  시나리오는 photometric 채널을 의도적으로 무력화하고, 순수 기하 채널
  (P3P/PnP) + 색상 ID만으로 pose가 복원되는지를 스트레스 테스트하는 설계다.

## 전체 파이프라인과 단계별 수식

### 0. 오프라인 1회: 캘리브레이션·서베이

$K_l,K_r,R,T$ (Gate 0 검증 완료로 가정), world frame 원점, 소스별
$P_i^W\ (i=1..4)$와 `color_id` — `point_source_map.yaml`.

### 1. Per-frame per-camera 검출

- 배경정규화 + saturation mask.
- **색상채널 분리**: 밝기가 전 소스 동일하므로 hue/RGB-dominance 기반 분리가
  유일한 1차 신호다 (단일 밝기 threshold로는 4개를 구분할 수 없음).
- **sub-pixel centroid**: `research-log.md`/Notion에서 채택한 Tang et al.
  공간축 전치 방식 — blob 강도의 x/y projection-distribution에 가중 중심을
  피팅한다. 단일 intensity-threshold centroid보다 view-dependent Mie phase
  function로 인한 좌우 비대칭 모양에 강건하다(단, 이 비대칭 자체는
  `research-log.md` #7에서 미확인 상태로 되돌려졌으므로 이 synthetic에서는
  대칭 가우시안 blob으로 단순화하고 노이즈만 준다).
- 출력: 카메라당 최대 4개의 $(color\_id,\ u_i=[u_i,v_i]^T,\ \Sigma_{u_i})$.

### 2. Correspondence (색상 ID)

- 좌/우 blob을 `color_id`로 직접 매칭 — 밝기로 tie-break할 수 없으므로 색이
  유일한 채널.
- 안전장치: Gate-0 통과 rectification을 전제로 epipolar 정합(같은 행인지)을
  2차 검증으로 건다.

### 3. P3P/PnP 해석 — 기하 핵심

투영 모델 (pinhole):

$$P_i^C=RP_i^W+t,\qquad u_i\sim K\,P_i^C/(P_i^C)_z$$

bearing 단위벡터: $f_i=\dfrac{K^{-1}u_i}{\lVert K^{-1}u_i\rVert}$

서베이 거리 $d_{12},d_{13},d_{23}$(알려진 값)와 측정각
$\cos\theta_{ij}=f_i\cdot f_j$로 코사인 법칙 3개를 세운다:

$$d_{ij}^2=x_i^2+x_j^2-2x_ix_j\cos\theta_{ij},\qquad (i,j)\in\{(1,2),(1,3),(2,3)\}$$

$x_i=\lVert C-P_i^W\rVert$ 세 미지수를 소거하면 한 변수의 **4차 다항식**이
되어 최대 4개의 후보 $(x_1,x_2,x_3)$가 나온다. 각 후보에서
$x_if_i$(카메라좌표 위치)와 $P_i^W$(월드좌표 위치)의 두 강체 삼각형을
Horn's method/Umeyama로 정합해 $(R,t)$ 후보를 얻는다.

**모호성 해소 (4번째 소스, redundancy):**

$$\hat k=\arg\min_k\ \lVert u_4-\pi(K,R_k,t_k,P_4^W)\rVert^2$$

4개 모두 가시일 때는 P3P closed-form과 별도로 RANSAC+EPnP도 병행해
교차검증한다(EPnP는 4개 가상 control point의 가중합 표현 + 선형시스템으로
$n\ge4$를 $O(n)$에 푼다).

최종 정련은 표준 비선형 최소자승:

$$\min_{R,t}\ \sum_i\lVert u_i-\pi(K,R,t,P_i^W)\rVert^2$$

### 4. 공분산 전파

reprojection residual $r(x)=u_i-\pi(K,R,t,P_i^W)$의 pose 파라미터에 대한
Jacobian $J=\partial r/\partial(R,t)$를 해에서 수치미분하고,

$$\Sigma_{pose}\approx\left(J^T\Sigma_u^{-1}J\right)^{-1}$$

로 근사한다(Gauss-Newton 정규방정식의 공분산 근사 — `h3`의
`least_squares` 잔차 스케일링과 같은 정신).

### 5. LC-EKF 융합

전파(IMU strapdown):

$$\dot{\hat p}=\hat v,\quad \dot{\hat v}=\hat R(a_m-\hat b_a)+g,\quad \dot{\hat R}=\hat R\,[\omega_m-\hat b_g]_\times$$

갱신(광원 ≥3, point-source pose factor):

$$\nu=\begin{bmatrix}\mathrm{Log}(\hat R_k^TR_{WB,k})\\ \hat t_k-p_{B,k}\end{bmatrix},\qquad
S=HPH^T+\Sigma_{pose,k},\qquad K_{gain}=PH^TS^{-1}$$

$\delta\hat x=K_{gain}\nu$를 명목상태에 주입, 오차상태 리셋, Joseph form으로
공분산 갱신:

$$P\leftarrow(I-K_{gain}H)P(I-K_{gain}H)^T+K_{gain}\Sigma_{pose,k}K_{gain}^T$$

일관성 검증: $\mathrm{NIS}=\nu^TS^{-1}\nu$를 자유도 6 카이제곱 분포와 비교.

광원 1~2개(이 시나리오에서는 다루지 않음 — point-source 전용 스트레스
테스트): beam-line factor로 대체. 0개: propagation만.

## 이 시나리오가 검증하지 "못"하는 것

- 광량을 소스·거리 무관하게 균일하도록 설계했으므로, 광학 섹션의
  Beer-Lambert/HG 포토메트릭 일치도 교차검증은 이 synthetic 세팅에서
  자명하게 통과하거나 애초에 무의미하다 — 실물 데이터에서만 검증 가능한
  채널.
- 색상 ID가 완벽하다고 가정했으므로 열린 질문 2(짙은 안개의 파장의존 산란이
  색상 판별을 흔드는가)는 이 시나리오로 답할 수 없다. 필요하면 색상 채널에
  haze-dependent hue shift 노이즈를 주입하는 별도 variant가 필요하다.

## 평가 계획

`h3`와 동일한 패턴: IMU-only prior vs PnP-corrected 200회 Monte-Carlo,
광원 수 4→3→2 sweep(occlusion), position/attitude error 중앙값 비교 +
NIS per-DOF 분포. 비공선·비공면 배치와 $K$는
`capture_plan.md`/`point_source_map.template.yaml`의 실제 계획값을 그대로
synthetic 월드좌표로 써서, 실물 촬영 전 광원 배치 설계 자체를 검증하는
역할도 겸한다.

## Go/no-go

이 synthetic 결과는 기하·필터 구현의 정확성 증거일 뿐, 실물 성능 주장의
근거로 쓰지 않는다(`findings.md`의 기존 원칙과 동일). `h4` Gate 0 통과 전에는
어떤 결론도 "확인됨"으로 격상하지 않는다.
