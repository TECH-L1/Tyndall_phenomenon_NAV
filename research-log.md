# Tyndall 현상 — research log

## #2 · 2026-08-28 — autoresearch bootstrap: beam-line navigation loop

**질문 고정:** 측량된 능동 광축이 연무의 측방 Mie 산란으로 영상에 드러날 때, 그 중심선을
불확실도 포함 line constraint로 사용해 stereo-IMU 자세·위치 추정을 보조할 수 있는가.

- 설계 기준은 `beam_line_constraint_model.md`에 고정했다: multi-centroid는 같은 빔의 독립
  point feature 묶음이 아니라 covariance-aware 2D line measurement를 만드는 front end다.
- 논문 방향은 “line VIO” 자체가 아니라 `active volumetric scattering + projection-distribution
  multi-centroid + covariance-aware inertial fusion`의 결합이다.
- H1 feasibility protocol은 `experiments/h1_beam_line_feasibility/protocol.md`에 결과 관측 전에
  기록했다. 이 workspace는 Git repository가 아니므로 protocol commit 대신 timestamped append-only
  log를 pre-registration 기록으로 사용한다.
- 다음 inner loop: `tae1_0.db3`에서 좌우 영상 sample을 추출하고, 실제 stereo beam-line 관측 가능성을
  판정한다.

## #3 · 2026-08-28 — run_001: 현 rosbag H1 feasibility 결과 및 pivot

- `tae1_0.db3`의 전체 stereo message를 decoding하고, 24개 균일 시점(1280x800)을 timestamp-nearest
  좌우 pair로 추출했다. 좌우 시간차는 median 0.973 ms, maximum 4.015 ms다.
- 결과: floor-level saturated source와 diffuse fog plume은 관찰되지만, 좌·우에 동시에 남는 좁고
  방향성 있는 collimated beam centerline은 보이지 않는다.
- 판정: H1은 이 bag에서 **inconclusive**. 체커보드/가구 edge나 plume 경계를 광축으로 맞춰 pose update를
  만드는 것은 연구 주장과 불일치하므로 하지 않는다.
- Pivot: 이 bag은 haze degradation의 negative/control sequence로 보존한다. H1의 다음 confirmatory
  실험은 controlled active-beam acquisition이며, protocol과 artifact는
  `experiments/h1_beam_line_feasibility/analysis.md`에 기록했다.

## #4 · 2026-08-28 — run_002/003: synthetic multi-centroid front-end loop

- run_002(H2): raw high-pass percentile로 beam axis를 초기화하자 8 DN 이후 pixel-scale noise가 ridge보다
  먼저 선택되어 제안기가 붕괴했다. 실패 원인은 `h2_projection_centroid_synthetic/analysis.md`에 기록했다.
- run_003(H2.1): beam 폭에 맞춘 sigma=2 px smoothing만 추가하는 protocol을 사전에 고정했다. 16 DN에서
  multi-centroid median angle error는 0.0119 deg, Hough는 49.2491 deg였다. 단, 이는 synthetic conditioning
  결과이며 real haze robustness 주장이 아니다.

## #5 · 2026-08-28 — run_004: synthetic pose MAP loop

- 측량된 non-parallel 3D beam 2개, stereo, IMU prior를 가정한 200 Monte-Carlo MAP update에서 median
  position error가 0.674 m에서 0.415 m로, attitude error가 9.990 deg에서 3.058 deg로 감소했다.
- beam 1개는 position 개선이 0.676 -> 0.665 m로 작아 예상한 weak mode와 일치했다.
- 결론: Pluecker line projection과 covariance-aware factor의 geometry/implementation은 긍정적이나,
  새 controlled real data의 optical validity와 calibration 없이는 항법 성능을 주장하지 않는다.

## #6 · 2026-09-24 — run_005: 기존 추출 샘플에서 광원 disparity 사후 확인 (post-hoc, 비사전등록)

- 목적: `#1`의 "즉시 가능" 항목(광원이 stereo disparity로 삼각측량되는지) 확인. H1 프로토콜과 무관한
  ad-hoc 점검이라 사전등록 없음 — 결과는 참고용이며 정식 hypothesis test로 카운트하지 않는다.
- 환경 재확인: rosbags/OpenCV 4.13.0/numpy 모두 설치·정상 동작 확인. 2026-08-26 로그의
  "rosbags 미설치" 블로커는 2026-08-28 run_001 시점에 이미 해소돼 있었다 — 그 항목은 낡은 정보였다.
- `/tf_static`에서 stereo baseline을 직접 읽음: `oak_left_camera_frame`/`oak_right_camera_frame`이
  Y축 ±0.0375 m → **baseline 75 mm**(OAK-D 표준값과 일치). `/camera_info` 토픽은 bag에 없어
  focal length 미확보 — disparity를 미터 range로 환산은 아직 불가.
- `experiments/h1_beam_line_feasibility/results/samples`의 기존 51장(24쌍)에 threshold(>245)+
  connected-component centroid로 최대 blob을 검출해 좌우 비교.
  - 안정 구간(sample 000-006, 018)에서 수평 disparity 약 **-7~-8 px**로 일관 — 좌우 카메라가
    동일 산란체를 보고 있다는 첫 직접 증거.
  - 그러나 수직(y) 오프셋이 0이 아니라 **~26 px로 거의 일정하게** 남는다 — 진짜
    epipolar-rectified라면 나오면 안 되는 값. 원인 미확정: rectification/extrinsics 문제 /
    view-dependent Mie phase function에 의한 좌우 blob 형태 비대칭 / threshold-centroid 검출
    자체의 아티팩트, 세 가능성 모두 열려 있다.
- 판정: 삼각측량이 기하학적으로 성립할 가능성의 첫 증거는 확보했으나, y-오프셋 미해명 상태에서
  이 disparity 수치를 검증된 3D 위치로 주장하지 않는다.
- 다음 행동: 이미지 쌍을 육안 확인해 y-오프셋 원인을 분리한 뒤에만 metric range 계산을 시도한다.

## #7 · 2026-09-27 — run_006: #6 판정 정정 — y-오프셋은 산란 물리가 아니라 rectification 결함, 광원 disparity는 다시 미확인으로 되돌림

- 목적: `#6`에서 미해결로 남긴 26px y-오프셋의 원인(rectification 결함 / view-dependent Mie phase
  function 비대칭 / 검출 아티팩트) 분리.
- 방법: `sample_000/010/018`에서 광원 blob 영역을 제외한 정적 배경 특징점을 ORB+BFMatcher
  (distance<35)로 좌우 대응시키고, RANSAC affine(right→left)을 적합했다. 세 프레임 모두
  950~1270개 정적 대응점으로 안정적인 global affine을 얻었다 — vertical translation
  -24~-26 px, horizontal translation 0.5~1.4 px, x-scale 0.972~0.975 (y-scale은 ~1.000).
- 판정: 광원 blob의 raw 좌우 centroid 차이(예: sample_000 dx=-7.3, dy=-26.4)를 이 정적-배경
  affine에 그대로 넣어 예측한 값과 비교하면 잔차가 세 프레임 모두 0.1~0.9 px — 사실상 0이다.
  **광원은 배경과 완전히 동일한, 미보정된 global affine을 따르고 있으며, 광원 특유의 추가
  disparity(깊이 정보)는 이 세 프레임에서 검출되지 않는다.**
- **`#6`의 판정을 철회한다.** "광원이 좌우 disparity를 보인다 → 삼각측량 가능성의 첫 증거"라는
  결론은 틀렸다. 그 disparity는 대부분 rig 전체에 걸린 global mis-rectification(수직 ~25px 고정
  오프셋, 수평 스케일 ~2.7% 불일치)이었다. 이 크기의 misalignment는 산란 물리로 설명되지 않고,
  `/left,right/image_rect` 스트림의 rectification calibration이 부정확하거나 stale하다는 뜻이다.
- 영향: point-source PnP 경로든 beam-line 경로든, `tae1_0.db3`로는 어떤 정량적 disparity/range
  주장도 지금 불가능하다. `beam_line_constraint_model.md` Stage 1 계획과 `_STATUS.md`에는 "정적
  배경 특징점으로 rectification 품질을 먼저 검증하는 게이트"가 없었다 — 이번 결과로 이 게이트를
  Stage 0/Stage 1 착수 전 필수 항목으로 추가해야 한다.
- 다음 행동: (a) OAK-D 팩토리 캘리브레이션(EEPROM) 또는 DepthAI 재캘리브레이션으로 실제 stereo
  calibration을 확보, (b) 그것으로 두 스트림을 재-rectify한 뒤 동일한 static-affine 진단을 반복해
  잔차가 sub-pixel로 떨어지는지 확인, (c) 그 후에만 광원 disparity를 재측정한다.

## #8 · 2026-09-27 — 방향 결정: point-source PnP를 주 클레임으로, OAK-D 실물 재캘리브레이션부터

- 결정: `#6`의 재정렬(점광원 ≥3개 P3P/PnP = 주 클레임, beam-line = 열화 fallback)을 실행 단계로
  넘긴다. OAK-D 실물에 접근 가능하다는 것을 확인했고, `#7`에서 나온 Gate 0(rectification 미검증)을
  먼저 통과시킨 뒤에만 광원 3~4개 배치 촬영으로 간다.
- 신규 실험 폴더 `experiments/h4_point_source_pnp_feasibility/protocol.md`를 결과 관측 전에
  사전등록했다. 구성: (A) OAK-D 팩토리 캘리브레이션 확인 + 체커보드/ChArUco 재캘리브레이션 +
  `#7`과 동일한 정적-특징점 affine 잔차 검사를 Gate 0로 명문화, (B) 비공선 4광원(3은 최소 P3P,
  1은 redundancy) 배치·색상 ID·surveyed position, (C) `h1`의 촬영 매트릭스 구조를 재사용해
  clear/low/medium/high haze + 4→3→2 광원 occlusion sweep으로 관측성 표의 열화 단계를 직접
  검증, (F) IMU-only 대비 ATE/RPE와 correspondence 실패율을 분리 보고.
- `config/point_source_map.template.yaml`을 `beam_map.template.yaml`과 같은 world frame·survey
  관례로 신설했다. correspondence는 무변조 색상 ID를 기본으로 하되, 짙은 안개에서 파장 의존
  산란이 색상 판별을 흔들 수 있다는 위험을 Stage 0에서 먼저 확인하도록 명시했고, 실패 시
  permutation-PnP(최소 reprojection error로 대응 추정)를 fallback으로 남겼다.
- `_STATUS.md`의 `next_action`/`blocker`를 이 결정에 맞춰 갱신했다 — 다음 실제 행동은 h4
  프로토콜 Part A(캘리브레이션)이며, 그 전에는 어떤 disparity 기반 실험도 진행하지 않는다.

## #9 · 2026-09-30 — MAP 추정 정식화 통합 (point-source pose factor + beam-line factor + IMU preintegration)

- 목적: 지금까지 따로 다룬 요소(P3P/PnP, beam-line factor, 광학 모델)를 하나의 MAP 추정 문제로
  통합 정식화한다.
- 상태벡터는 변함없이 `x_k=[p,v,q,b_g,b_a]` (`beam_line_constraint_model.md` 6.1절과 동일). 전체
  궤적에 대한 비선형 최소자승 목적함수에 IMU preintegration factor(Forster et al. 2015), point-source
  pose factor(광원 ≥3개일 때 PnP를 필터 밖에서 먼저 풀어 얻은 `(R̂,t̂,Σ_pose)`를 그래프에 넣는
  loosely-coupled 방식), beam-line factor(광원 <3개일 때 fallback, `beam_line_constraint_model.md`
  7절 재사용) 세 항을 병렬로 얹는다.
- loosely-coupled를 우선하는 이유: raw pixel 단위로 풀면(tightly-coupled) 같은 blob에서 파생된 여러
  centroid 간 상관구조를 정직히 다루기 어렵고, beam-line 설계(7절)가 이미 같은 선택을 했다 — 두
  경로를 LC로 통일해 설계 철학의 일관성을 맞춘다. TC는 후속 확장으로 남긴다.

## #10 · 2026-10-01 — 필터 선택 정정(LC-EKF로 변경) + OAK-D 캘리브레이션 두 경로 병행 + 실험 시나리오 Phase 0-4 확정

- **필터 선택 정정**: `#9`에서 factor graph(iSAM2/GTSAM, MAP)를 추천했던 근거("가변적 관측치 조합을
  자연스럽게 처리")를 재검토하니 EKF도 동일하게 처리 가능하다는 것을 확인했다 — 관측 없는 프레임은
  update를 생략하고 propagation만 하면 되며, 이는 일반적인 GPS 음영구간 INS 결합과 같은 구조다.
  `beam_line_constraint_model.md` 6.1절도 원래 "MSCKF/EKF 또는 factor graph 모두 가능"으로 열어뒀다.
  구현 친숙도(표준 Kalman filter vs factor graph 라이브러리 학습곡선)를 이유로 **LC-EKF(error-state
  Kalman filter)를 1차 구현 타겟으로 확정**한다. factor graph는 스무딩·재선형화가 필요해지는 후속
  단계의 대안으로 남긴다. `beam_line_constraint_model.md` 6.1절에 반영했다.
- **OAK-D 캘리브레이션 — 두 경로 병행, Gate 0로 최종 판정**: 경로 A(우선 시도)는 Luxonis 공식
  `depthai` SDK의 `calibrate.py`로 ChArUco 보드 13~20장을 캡처해 EEPROM에 직접 flash — OAK-D 내장
  SGBM 스테레오 파이프라인과 100% 정합되는 장점이 있다. 경로 B(교차검증용)는 기존
  `h4/protocol.md` Part A.2의 OpenCV 수동 스테레오 캘리브레이션이며, 경로 A의 baseline(75mm)·초점거리와
  비교해 합리적으로 일치하는지 확인한다. 최종 판정은 기존과 동일하게 Gate 0(`check_rectification.py`,
  수직 잔차 중앙값 <1px, 수평 스케일 오차 <0.5%)로 한다 — 어느 경로를 쓰든 이 게이트를 통과하기
  전에는 다음 단계로 가지 않는다. `h4/protocol.md` Part A에 경로 A(A.1b)를 추가했다.
- **실험 시나리오 — 전체 실행 순서 확정**: Phase 0(캘리브레이션/Gate 0) → Phase 1(서베이: 원점 고정,
  광원 4개 위치 측정, haze reference target 배치) → Phase 2(Stage 0, 청명 조건 파이프라인 검증: 조도
  선형성, correspondence 안정성, 실제 disparity 재확인 — 열린 질문 1 해결) → Phase 3(haze 단계별
  촬영: clear/low/medium/high + medium에서 4→3→2 occlusion sweep + 광원 전부 off 대조군) → Phase
  4(분석: Beer-Lambert 곡선 피팅으로 단일산란 유효 경계 확정 — 열린 질문 3, correspondence 실패율
  측정 — 열린 질문 2, IMU-only 대비 LC-EKF 튜닝값 결정). GT는 clear 조건에서 바닥 체커보드 코너로
  직접 PnP 교차검증하고, haze 조건은 반복 경로 종단점 오차로 간접 검증한다(정밀 GT는 외부 트래킹
  확보 전까지 열린 문제로 남긴다).
- 출처: 이 항목(및 `#9`)은 Notion 대시보드(`3e842e9f-7cb2-8068-b933-cea7b9b2f025`)에 먼저 적혔던
  내용을 이 로그·`beam_line_constraint_model.md`·`h4/protocol.md`로 역반영한 것이다 — 다음부터는
  로컬이 정본이고 Notion은 거울이라는 원래 규칙(`AGENTS.md`)으로 되돌아간다.

## #11 · 2026-09-29 — run_007: H5 synthetic point-source P3P/PnP, IMU-only 대비 정량 검증

- 목적: `_STATUS.md` blocker(OAK-D rectification 미검증)로 실물 진행이 막힌 동안, 이 트랙의
  핵심 주장("텍스처가 완전히 소실된 조건에서도, 비공선 광원 ≥3개의 P3P/PnP + IMU 결합으로
  유계 6-DOF 상태추정")을 synthetic으로 먼저 검증한다. `h2`/`h2.1`(beam-line 프런트엔드)·
  `h3`(beam-line pose MAP)가 실물 데이터 없이 했던 것과 같은 역할이다. 사전등록은
  `experiments/h5_point_source_pose_synthetic/protocol.md`.
- 방법: `capture_plan.md`의 src_01~04 배치(near-left/near-right/far-center/mid-depth-다른높이)에서
  착안한 비공선·비공면 4점을 카메라 좌표계에 직접 배치, 1px centroid 노이즈로 투영, IMU-only
  prior(0.45m/7deg 드리프트, `h3`와 동일 스케일 — 텍스처 완전 소실 조건의 대리)와 비교했다.
  200회 Monte-Carlo × 광원수 4/3/2.
- 결과 (`experiments/h5_point_source_pose_synthetic/analysis.md`):
  - **4개**: cv2 P3P(4점 자동 모호성 해소) → IMU-only prior 0.726m/10.80deg 대비 **0.011m/0.36deg**.
    EPnP+RANSAC 교차검증도 동일값 — 두 solver 일치.
  - **3개**: `cv2`의 P3P 플래그는 내부적으로 항상 4점을 요구해 그대로 못 쓴다 — 코사인법칙
    3원 연립방정식(`beam_line_constraint_model.md`/Notion에 적은 그 수식)을 multi-start
    least-squares로 직접 풀어(closed-form 4차식 유도는 시간압박에서 대수 실수 위험이 있어
    피함) raw 후보를 얻었다. 중앙값 **후보 2개**가 나왔고, oracle(정답에 가까운 후보 선택)은
    4개 경우와 동등(0.013m/0.37deg)이지만, **잘못된 후보를 고르면 3.04m/164.6deg**(거의
    180도 뒤집힌 mirror pose)로 떨어진다 — "왜 4번째 광원이 필요한가"(`capture_plan.md`,
    `h4/protocol.md` B.1)에 대한 이 트랙 최초의 수치 근거.
  - **2개**: 200회 전부 PnP 해 없음(0% solved) — `h4/protocol.md` capture matrix가 말한
    "PnP가 깔끔하게 실패하고 beam-line/IMU-only가 넘겨받아야 하는" 경계를 그대로 재현했다.
- 한계: 산란·검출·rectification 오차를 전혀 모델링하지 않았고, `h5/protocol.md`의 "같은
  광량" 가정 때문에 색상 correspondence 강건성(열린 질문 2)과 Beer-Lambert 교차검증은 이
  결과로 답할 수 없다. 기하/모호성-해소 메커니즘의 구현 정확성 증거일 뿐, 실물 성능 주장이
  아니다(`findings.md` 기존 원칙과 동일). `_STATUS.md`의 blocker가 풀리기 전까지는 이 결과를
  "확인됨"으로 격상하지 않는다.

## #1 · 2026-08-26 — 연구 방향 결정: (B) 신호로 본다

> ⚠️ 이 항목 전체는 논문화 전까지 비공개. Notion IMMERSION 등 공유 채널에는 일반화된 표현만 반영한다.

### 결정

`_STATUS.md`의 갈림길 (A) 방해 / (B) 신호 중 **(B) 신호로 본다**를 선택.
연무를 VIO 성능 저하 요인으로 보고 정량화하는 대신, 연무가 광원을 가시화하는 현상 자체를
관측치로 쓴다 — "안개가 텍스처를 죽이는데, 그 안개 자체가 새로운 관측을 만든다"는 역설이 신규성.

### 아이디어 전개 (대화 흐름 그대로 기록)

**1단계 — 광원 하나를 landmark로.** 연무로 가시화된 점광원을 stereo로 삼각측량해
텍스처 무관한 3D point landmark로 쓴다. `VID/KakaoTalk_20260808_184749987.mp4`
(1920×1080, 59 fps, 39.77 s — 로봇 stereo cam이 아니라 별도 휴대폰 촬영본) 프레임 5장을
추출해 확인: 체커보드 타깃 옆 바닥 근처에 점광원 + 산란 shaft가 여러 시점(카메라 이동에 따른
시차 있음)에서 일관되게 관측됨 — 우연한 flare가 아니라 실제 3D 위치를 가진 광원/산란체라는
근거. 단, **이 영상은 stereo rig가 아닌 monocular 휴대폰 캡처**라 `tae1_0.db3`의
`/left,right/image_rect`에서 실제로 disparity가 잡히는지는 미확인 (`rosbags` 등 rosbag2
디코딩 라이브러리가 현재 환경에 없음 — 다음 행동 후보).

**2단계 — 광원이 ≥3개(비공선)면 매 프레임 P3P/PnP full-pose resection.**
1개일 때는 시간에 걸친 motion(parallax)으로만 관측 가능한 bearing-only(또는 잘해야 point)
문제였는데, 비공선 3점 이상이 동시에 보이면 그 프레임 하나만으로 6-DOF pose를 통째로 풀 수
있다(고전적 P3P/PnP). Star Tracker 트랙과 대구를 이룸 — 별은 광학적 무한대라 attitude만
주는 bearing-only(Wahba)인 반면, 근거리 Tyndall 광원은 range가 살아있어 **position까지
포함한 full pose**를 준다는 게 차별점. 4개 이상이면 3점 부분집합끼리 PnP를 풀어 서로
일치하는지 보는 redundancy check(GPS의 overdetermined solve와 같은 구조)도 가능해져
`/tf` 없이 쓸 수 있는 내부 일관성 검증 채널이 하나 더 생긴다.
- 열린 문제: correspondence(어느 blob이 광원 A/B/C인지) — 카탈로그 규모가 아니라 후보
  3~4개뿐이라 색 다른 LED 등으로 쉽게 해결 가능해 보임. 광원 위치를 사전 서베이해 고정
  landmark로 쓸지, SLAM처럼 같이 추정할지도 결정 필요(전자가 훨씬 쉬움 — "실내 GPS
  beacon"에 가까운 셋업).
- **지금 데이터엔 뚜렷한 광원이 1개뿐으로 보임 — 3개 이상은 다음 촬영에서 의도적으로
  배치해야 할 가능성이 높다.**

**3단계 — 산란 세기·형태 자체가 관측치.** 픽셀 위치뿐 아니라 밝기/번짐도 정보를 담는다.
1. **Photometric range**: Beer-Lambert/Koschmieder 감쇠 모델($I=I_0 e^{-\sigma d}$)로
   광원 밝기만으로 range 추정 — **stereo disparity 없이 monocular로도** 가능. 단일영상
   dehazing(dark-channel prior 등)의 depth 추정과 동일한 물리 모델이라 선행연구 기반이
   있음. 이게 성립하면 1단계의 "광원 1개는 약하다"는 우려가 크게 완화됨 — bearing +
   photometric range로 사실상 3D position이 나오므로.
2. **Halo 반경**: 같은 원리로 halo 크기도 range/농도의 두 번째 독립 채널 — (1)과 교차검증
   가능(불일치하면 $\sigma$ 추정이 틀렸다는 신호).
3. **Beam shaft 형태**: 광원이 방향성 있으면 그 궤적이 3D 선(line) 제약을 줌 — 1단계
   아이디어의 특수 사례로 재해석됨.
- 08-20 Dunik 세미나(heteroscedastic noise learning, MDM)와 직결 — $\sigma$(농도)를
  상태/파라미터로 같이 추정하면 range가 self-calibrating이 되고, `_STATUS.md`의 빠진 것
  #3("연무 농도의 정량 기록 없음")도 외부 계측 없이 우회 가능.
- 위험: Beer-Lambert 단일산란 근사는 농도가 너무 짙으면 깨짐(multiple scattering →
  diffusion approximation 필요) — 지금 데이터 농도가 근사 유효 영역인지 확인 필요.
  $I_0$를 모르면 range가 scale-ambiguous — 다음 촬영에서 알려진 스펙의 광원 고정 필요.

### 뚫으려면 먼저 답할 세 줄 — 초안 (사용자 확인 필요)

1. **무엇을 보이려는가**: Tyndall/Mie 산란으로 가시화된 (알려진 위치의) 광원의 밝기·형태를
   관측치로 써서, 텍스처가 죽은 짙은 안개 속에서도 IMU와 결합해 유계(bounded) 자세/위치
   추정을 유지할 수 있는가.
2. **성공/실패 판정**: `/tf`가 없어 절대오차는 못 잼 → 필터 자기일관성(NIS/innovation
   whiteness)이 bounded로 유지되는지, 그리고 광원이 ≥2개 동시 관측될 때 서로 다른 관측
   채널(disparity range / photometric range / halo range) 간 교차검증 일치도로 판정.
3. **Baseline**: IMU-only dead reckoning 대비 개선폭 (기존 VIO 도구와 비교할 필요 없음 —
   "안개 속에서 죽지 않는 유일한 관측치 하나만으로 얼마나 버티는가"가 실험의 핵심이라 confound가
   없는 더 깔끔한 설계).

### 다음 행동 후보

- (즉시 가능) `tae1_0.db3`의 stereo 프레임에서 광원이 disparity로 삼각측량되는지, 시야
  이탈 없이 몇 프레임이나 지속되는지 확인 — `rosbags`(pure-python rosbag2 reader) 설치
  필요.
- (다음 촬영 설계) 비공선 배치의 광원 ≥3개, 서로 구분 가능(예: 색 다른 LED), 알려진
  $I_0$/위치, 동일 경로 청명 조건 대조군, 연무 농도 참고용 정량 기록(있으면 $\sigma$
  추정 검증용) — 기존 `_STATUS.md`의 "빠진 것" 목록에 통합할 것.
