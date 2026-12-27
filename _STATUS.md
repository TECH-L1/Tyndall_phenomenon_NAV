---
track: Tyndall 현상
status: 보류
priority: P2
next_action: "보류 중(2026-10-18부터, 재개 시점 미정). 재개하면 OAK-D 실물로 h4 프로토콜 Part A(캘리브레이션 + 정적 특징점 rectification 검증 게이트, Gate 0)를 수행한 뒤 광원 4개를 배치해 Part B~C를 촬영한다 (상세: experiments/h4_point_source_pnp_feasibility/protocol.md, capture_plan.md)"
blocker: "tae1_0.db3의 stereo rectification이 검증 실패 상태(수직 ~25px, 수평 스케일 ~2.7% 오차, research-log.md #7) — 새 캘리브레이션 없이는 disparity 기반 주장 불가"
deliverable: 실험
notion_page_id: "3e842e9f-7cb2-8068-b933-cea7b9b2f025"
confidential: false
public_note: "산란으로 드러난 광원과 빔을 항법 관측으로 쓸 수 있는지 합성·시뮬레이션으로 확인한다"
---

## 한 줄

**2026-10-18부터 보류.** 합성 검증(H1~H5)과 Unreal 시뮬레이션(H6~H19)까지 마쳤고, 실물 검증은 Gate 0(OAK-D 재캘리브레이션과
rectification 검증)에서 멈춰 있다. 이 레포는 H1~H19, 시뮬레이션 영상(`media/sim/`),
초록 초안(`paper/`)을 담는다. `research-log.md`는 #13(2026-10-02)까지만 있으며, 이후 문서가 인용하는 #14부터의
기록은 포함하지 않는다.

## 현재 상태 (2026-12-27 기준)

| 항목 | 상태 | 근거 |
|---|---|---|
| 기존 rosbag으로 빔 라인 검출(H1) | 판정 불가 — 이 bag에는 분리 가능한 빔 중심선이 없음 | `experiments/h1_beam_line_feasibility/analysis.md` |
| 빔 중심선 front end(H2, H2.1) | 합성에서 지지 | `experiments/h2*/analysis.md` |
| 빔 라인 자세 갱신(H3) | 합성에서 지지 | `experiments/h3_pose_update_synthetic/analysis.md` |
| 점광원 P3P/PnP 자세(H5) | 합성에서 지지 (4광원 0.011 m/0.36°, 3광원 거울해 위험, 2광원 해 없음) | `experiments/h5_point_source_pose_synthetic/analysis.md` |
| 점·빔 방향 ESKF(H6~H19) | 시뮬레이션에서 맑음~중간 안개는 지지, 높은 안개는 기본 설정에서 실패 | `experiments/h6_sim_estimator/실험보고서_점빔관측_종합.md` |
| 실물 점광원 PnP(h4) | 미착수 — Gate 0 미통과 | `experiments/h4_point_source_pnp_feasibility/protocol.md` |

## 데이터

기존 rosbag `tae1_0.db3`(rosbag2, 3.40 GB)는 크기 때문에 이 레포에 넣지 않는다. 2026-08-20에 확인한 내용:

| 토픽 | 개수 | 비고 |
|---|---:|---|
| `/left/image_rect` | 1,658 | 20.0 Hz · 이미 rectified |
| `/right/image_rect` | 1,658 | 20.0 Hz · 이미 rectified |
| `/vectornav/imu` | 8,290 | 100.1 Hz |
| `/tf_static` | 1 | extrinsic |
| `/tf` | **0** | **기준 궤적 없음** |

전체 길이 **82.85초** 단일 시퀀스. 장면은 실내 인공 연무 + UGV, 체커보드 바닥,
캘리브레이션 타깃, 그리고 연무로 가시화된 광선(`image.png`).

이 bag의 `image_rect`는 정적 배경 대응점 검사에서 수직 ~25 px, 수평 스케일 ~2.7 %의 정렬 오차를 보였다
(`research-log.md` #7). 그래서 이 bag은 연무 열화의 대조군으로만 쓰고, disparity 기반 주장에는 쓰지 않는다.

## 빠진 것 — 수집 설계의 공백

1. **기준 궤적 없음** (`/tf` 0개) — 절대 오차 평가가 원리적으로 불가능
2. **동일 경로 청명 조건 대조군 없음** — "얼마나 나빠지는가"의 분모가 없음
3. 연무 농도의 정량 기록 없음

새 촬영 계획(`experiments/h4_point_source_pnp_feasibility/`)은 청명 대조군과 연무 기준 타깃을 포함한다.
기준 궤적은 clear 조건의 바닥 체커보드 PnP와 반복 경로 종단점 오차로 간접 확인하며, 정밀 GT는 열린 문제로
남아 있다(`research-log.md` #10).

단, **기준 궤적 없이도 필터 일관성(NIS·innovation 백색성)은 잴 수 있다** — 정답이 필요 없는 지표다.
산란 매질에서 비전 측정잡음 `R`이 이분산적으로 변하는 것을 데이터로 식별하는 문제와 연결된다
(참고: Kost et al., IEEE TAC 2026, `github.com/IDM-UWB`).

## 갈림길 — 연무를 방해로 볼 것인가 신호로 볼 것인가

- **(A) 방해** — 성능 저하 정량화 + `R` 식별. 도구가 갖춰져 있고 기준 궤적 없이도 평가 가능. 신규성 중간
- **(B) 신호** — 가시화된 광원·광선을 항법 관측치로 사용. 안개에서 제일 먼저 약해지는 것이 표면 텍스처인데,
  산란으로 드러난 광원·광선은 안개가 있어야 보인다. 대신 검증 부담이 크고 데이터가 더 필요하다

**2026-08-26 결정: (B) 신호로 본다.** 경위는 `research-log.md` #1.

## 이후 결정 (`research-log.md` #6~#13)

- **#6→#7 (2026-09-24~27):** 기존 bag에서 보인 광원 disparity는 rectification 결함으로 설명됐다. 판정을 철회하고,
  모든 disparity 기반 작업 앞에 Gate 0(정적 특징점 수직 잔차 중앙값 < 1 px, 수평 스케일 오차 < 0.5 %)을 두었다.
- **#8 (2026-09-27):** 주 클레임을 비공선 점광원 ≥3개의 P3P/PnP로 바꾸고, 빔 라인은 광원이 3개 미만일 때의 대체 경로로 둔다.
- **#10 (2026-10-01):** 1차 추정기는 loosely-coupled error-state EKF. 캘리브레이션은 경로 A(Luxonis `calibrate.py`,
  EEPROM)와 경로 B(OpenCV, 교차검증)를 병행하고 Gate 0로 최종 판정한다.
- **#11 (2026-09-29):** H5 합성 결과 — 4번째 광원이 3광원 거울해를 막는다는 수치 근거.
- **#12 (2026-09-30):** OAK-D 스테레오 쌍(OV9282)이 흑백이라 색상 ID를 버리고 permutation-PnP를 기본 대응으로 쓴다.
- **#13 (2026-10-02):** 컬러 글로벌 셔터 카메라는 permutation 실패율을 실측한 뒤 검토한다.

## 세 줄 — 무엇을, 어떻게 판정하고, 무엇과 비교하는가

1. **보이려는 것:** 텍스처가 약해지는 연무 속에서, 산란으로 드러난 측량 광원을 IMU와 결합해 유계(bounded)
   자세·위치 추정을 유지할 수 있는가.
2. **판정:** Gate 0 통과 후 연무 단계(clear/low/medium/high)와 광원 수(4/3/2)별 ATE/RPE, 그리고 대응 실패율
   (낮은 재투영 오차를 내는 잘못된 배정 포함)을 따로 보고한다 (`h4/protocol.md` F절).
3. **비교 대상:** IMU 단독 추측항법. 가능하면 빔 라인 + IMU 경로와도 비교해 두 경로가 상호 보완적인지 본다.
