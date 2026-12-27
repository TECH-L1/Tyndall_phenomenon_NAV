---
confidential: true
date: 2026-10-13
status: FROZEN 2026-10-13 before any H15R estimator output was produced (the smoke test printed record counts only)
---

# H15R — 실측 IMU 잡음과 맞춘 Q에서 핵심 주장·H15 재확인 (사전등록)

> 논문화 전까지 비공개. 외부 서비스에 이 문서의 내용을 보내지 않는다.

## 0. 목적

사후 시험(research-log #41)에서 실측 ADIS16448 계열 잡음은 기존 필터 설정(Q)을 그대로 둔 채 점 관측의 절대 정밀도를 거의 바꾸지 않았고 빔 이득을 2.2–9.7배로 소폭 줄였다. 이 결과는 사전등록이 아니었고 필터 Q는 기존 모델 값이었다. H15R은 (A) 실측 잡음에 Q를 맞춘 필터에서 핵심 주장(H8-1, H8-2, H8-3)이 유지되는지, (B) 같은 필터에서 높은 안개 실패와 가정 점 잡음 σ_px의 효과(H15)가 재현되는지를 새 사전등록 기준으로 본다.

## 1. 설계

- 입력 잡음: `noise_gyro_4Hr_100Hz.mat`(deg/s로 해석), `noise_acc_4Hr_100Hz.mat`(g로 해석). 축마다 겹치지 않는 2,000샘플 블록을 시드로 뽑는다(`run_imu_realnoise.py`, 해시 아래). 기존 상수 바이어스 + 백색 잡음은 쓰지 않는다. 단위 해석은 `AVanalysis.m`에서 역산한 것이며 파일에는 표기가 없다.
- 맞춘 Q: 자이로 7.3×10⁻⁴ rad/s/√Hz, 가속도 3.6×10⁻³ m/s²/√Hz (샘플당 표준편차 7.31×10⁻³ rad/s, 0.0363 m/s²에 √0.01 s를 곱한 값). 바이어스 랜덤워크(1×10⁻⁵, 1×10⁻⁴), 초기 분포(P0), ZUPT, 게이트, 가정 점 잡음 1 px(파트 A)는 기존 값 그대로. 바이어스 랜덤워크는 실측 계열에서 추정하지 않았다(미조정 값).
- 파트 A: 궤적 T1–T4, 시드 200–229, R1. 조건 clear_all4, low_all4, medium_repeat2, medium_pair_wide, medium_pair_narrow, medium_missing3. 추정기 B0(medium_repeat2에서 1회), B1, B2. Q = 기존(old) 대 맞춘(matched). 추가로 matched Q에서 R0를 medium 4개 구성(repeat2, pair_wide, pair_narrow, missing3)에 실행한다.
- 파트 B: 궤적 T1–T4, 시드 900–929(H15와 같은 시드 번호, 잡음 블록은 실측 계열에서 새로 뽑음), matched Q, R1. 조건 low_all4, medium_repeat2, medium_pair_narrow, high_all4. 추정기 B1, B2(B0는 1회). σ_px = 1, 2, 3 px. 빔 각도 σ 3°, 검출 잡음 0.5 px·1° 등은 H15와 같다.
- H8~H15와 사후 시험(#41)을 본 뒤 설계했다(탐색적 확증).

## 2. 가설과 판정 기준

발산 = 위치 RMSE > 0.5 m(10–20 s). 중앙값은 30시드.

**파트 A (matched Q)**

| 가설 | 내용 | 기준 |
|---|---|---|
| HR-0 전제 | old Q·실측 잡음에서 B0 위치 중앙값이 4개 궤적 모두 ≥ 1.5 m | 아니면 "전제 미재현" |
| HR-1 | B1/B0 위치비 ≤ 0.25 (clear·low·medium_repeat2 × 4 궤적 12칸) | ≥ 11칸이면 지지 |
| HR-2a | B2/B1 자세비 ≤ 0.5 (pair_wide·pair_narrow × 4 궤적 8칸) | ≥ 4칸이면 지지 |
| HR-2b | B2/B1 위치비 ≤ 1.5 (같은 8칸) | ≥ 7칸이면 지지 |
| HR-3 | R1 발산 ≤ 2/30 (medium 4구성 × 4 궤적 × B1·B2 = 32칸) | ≥ 30칸이면 지지, R0 발산 합 ≥ 16이면 문제 재현 |
| HR-4 | matched/old 중앙값 비 ≤ 1.1 (B1, clear·low·medium_repeat2 × 4 궤적 12칸), 위치와 자세 각각 | 둘 다 ≥ 10칸이면 지지 |

**파트 B (matched Q, H15와 같은 기준)**

| 가설 | 내용 | 기준 |
|---|---|---|
| HRB-0 전제 | σ 1 px 높은 안개에서 발산 > 3/30인 셀(4 궤적 × B1·B2) | ≥ 6/8 |
| HRB-1 | σ 3 px 높은 안개 8개 셀 모두 발산 ≤ 3/30 | 충족이면 지지 |
| HRB-2a | low·medium_repeat2 16개 셀 모두에서 σ 3 px 위치 중앙값이 σ 1 px의 1.5배 이하이고 발산 ≤ 3/30 | 16/16이면 지지 |
| HRB-2b | 같은 16개 셀에서 σ 3 px 자세 중앙값이 σ 1 px의 1.1배 이하인 셀 | ≥ 14이면 지지 |
| HRB-3 | 설정 F(높은 안개만 σ 3 px)가 HRB-1 충족 | 지지 |
| HRB-4 | medium_pair_narrow에서 σ 3 px일 때 B2/B1 자세비 ≤ 0.5인 궤적 | ≥ 3/4이면 지지 |
| 기술 | σ 2 px의 발산, 셀별 중앙값 표, H15(기존 잡음)와의 차이 | 기준 없음 |

기준을 충족하지 못하면 "미지지"로 쓰고 기준을 낮추지 않는다. 판정 코드는 `pipeline/analyze_h15r.py`이다.

## 3. 해석 제한

- 필터 Q는 백색 잡음 밀도만 실측 값으로 맞췄다. 바이어스 랜덤워크·초기 바이어스 분포는 실측 계열에서 추정하지 않았다.
- 실측 잡음 계열은 단일 축 4 h 한 벌이며 블록을 시드로 뽑는다. 시드 간 블록은 서로 독립이지만 같은 센서 계열이다. 영상은 같은 렌더를 공유한다.
- 단위(deg/s, g)는 생성 스크립트에서 역산했다.
- 이 시험은 시뮬레이션이며 실물 IMU 데이터가 아니다. 렌더 안개는 질감을 지울 만큼 짙지 않았다.

## 4. 고정 파일 (SHA-256, 2026-10-13)

| 파일 | SHA-256 |
|---|---|
| `pipeline/run_h15r.py` | 389558c01a17c914b0d5b07937d3dd40348d5ca2235809aac1a26e0e0940dd3a |
| `pipeline/analyze_h15r.py` | f5324cb9af26327e0d759cc15ef6114cd2e739969b1c23813dd1407235455208 |
| `pipeline/run_imu_realnoise.py` | dcdadff1e50589c97c08dafb3fe617b38f36f5541c385c0141565827c3bdc1f5 |
