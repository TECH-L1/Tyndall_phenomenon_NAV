---
confidential: true
date: 2026-10-08
status: FROZEN 2026-10-08 before any H11 estimator output was produced (the smoke test printed record counts only)
---

# H11 — 빔 기하 연관 규칙 R3 (사전등록)

> 논문화 전까지 비공개. 외부 서비스에 이 문서의 내용을 보내지 않는다(워커 미사용).

## 0. 목적

H7~H10에서 연관 규칙 R1(약한 후보 제거)은 빔이 중간 밝기일 때 발산을 없앴으나 빔이 밝거나(4500) 안개가 짙으면 몸통의 국소 극대가 코어에 맞먹어 실패했다.
R3은 빔의 **기하**를 쓴다. 빔은 광원에서 한 방향으로 뻗으므로 몸통의 가짜 극대는 진짜 코어의 하류에 있고 코어는 상류 끝이다.

## 1. 규칙 (연관 단계만 바뀐다. 추정기·검출기·잡음·평가는 H8~H10과 같다)

- **R1**: H7과 같음(게이트 후보 중 최대 피크의 50 % 미만 제거).
- **R3a**: 광원 i의 게이트 후보 중, 다른 후보 j의 **하류**에 있는 후보 k를 제거한다. d = c_k − c_j, u = 필터 예측의 빔 영상 방향(광원에서 멀어지는 쪽)일 때
  4 px ≤ d·u ≤ 100 px 이고 |d × u| ≤ 10 px이면 k는 j의 하류이다. 예측된 빔 투영 길이(1 m 구간)가 15 px 미만이거나 구간 끝이 카메라 뒤면 이 규칙을 쓰지 않는다.
- **R3b**: R1을 먼저 적용한 뒤 R3a를 적용한다(주 규칙).
- 상수 TAU = 10 px, S_MIN = 4 px, S_MAX = 100 px는 `pipeline/run_h11.py` 상단에 있으며 결과를 보고 바꾸지 않는다. 단위 시험: H7 진단에서 관측한 가짜 극대 두 개(코어에서 11.8, 18.3 px 하류, 빔 선에서 0.3 px)는 제거되고 코어와 빔 선 밖 후보는 유지된다.

## 2. 데이터와 시드

- 궤적 T4(H10 격자), T1~T4(H8 medium 조건). 시드 500~529(IMU 1000+s, 초기 2000+s, 검출 잡음 3000+s, 지도 오차 5000+s). H6~H10과 겹치지 않는다. 모든 규칙을 같은 시드로 돌려 짝지어 비교한다.
- 검출 캐시는 H8·H10과 같다. R3은 이 캐시를 이미 본 뒤에 설계했으므로 독립 확증이 아니라 새 시드에 대한 사전등록 검정이다.

## 3. 가설과 판정 기준

usable(추정기, 셀, 규칙) = 셀의 위치 RMSE 중앙값 ≤ 0.25 × T4 B0 중앙값(이번 시드) 이고 발산 시드(위치 RMSE > 0.5 m) ≤ 3/30. 셀은 B1과 B2가 모두 usable이면 usable이다.

| 가설 | 내용 | 기준 |
|---|---|---|
| H11-1 | R1이 실패하던 안개 ≤ 0.25의 7셀(env_f020_i4500, env_f040_i4500, env_f080_i1500, env_f080_i4500, high_all4, env_f120_i4500, env_f0250_i1500)에서 R3b가 usable | ≥ 5/7셀이면 지지. 전제: 같은 시드에서 R1이 usable인 셀이 ≤ 2개(아니면 "전제 미재현"으로 보고) |
| H11-2a | R1이 usable이던 10셀(env_f010_i0500, low_all4, env_f010_i4500, env_f020_i0500, env_f020_i1500, env_f040_i0500, medium_repeat2, env_f080_i0500, env_f120_i0500, env_f0250_i4500)에서 R3b가 usable | ≥ 9/10셀이면 지지. 셀별 R3b/R1 중앙값 비의 최대값도 보고 |
| H11-2b | H8 medium 조건(4궤적 × medium_repeat2, pair_wide, pair_narrow, missing3 = 16칸 × B1·B2)에서 R3b 발산 ≤ 2/30 | 32쌍 중 ≥ 30쌍이면 지지. R3b/R1 중앙값 비의 최대값 보고 |
| C0 대조군 | gate0, medium_off에서 수락된 점 갱신 | 모든 규칙에서 0건 |
| H11-3 (기술) | 빔 축 서베이 오차(무작위 기울기 σ 0, 1, 2°)에서 env_f040_i4500, env_f080_i1500, high_all4의 발산·자세 | 기준 없음, R1·R3a·R3b 비교 |
| 기술 | 안개 0.5, 1.0 극단 셀 4개 | 기준 없음 |

- 기준을 충족하지 못하면 "미지지"로 쓰고 기준을 낮추지 않는다. 판정 코드는 `pipeline/analyze_h11.py`이다.

## 4. 해석 제한

- 시뮬레이션의 빔은 엔진의 스포트라이트 원뿔(안쪽 1.5°, 바깥 4°)이며 실제 안개의 빔 기하와 다를 수 있다. 규칙은 빔 축의 서베이 정확도에 의존한다(H11-3이 관찰).
- 빔이 카메라 쪽으로 곧장 오는 광원에서는 투영 길이가 짧아 규칙이 꺼진다.

## 5. 고정 파일 (SHA-256, 2026-10-08)

| 파일 | SHA-256 |
|---|---|
| `pipeline/run_h11.py` | 97816ea6acd38a0ff6fed4c3de2fe514b6dc78f23fcde08e4b1636e3d1d4794e |
| `pipeline/analyze_h11.py` | 9ba022f8aa09cd60fe3d24ae87dd959c5ad61f8cefe0a0e034a849933bc0ef04 |
| `pipeline/run_h10.py` | 391048b4afab1380b8e30a90dd8fab3bb99afa6724acc93b56f5ce651e1d9cf5 |
| `pipeline/run_h9.py` | 5f387460f6440f28a288199f0e421b542b9d7525357bab86bb896e519e79c2da |
| `pipeline/run_h7.py` | 9b101400e8cf2f91628f7fa80ce1c611c9716a30c0213aed741f1b7d3e926a97 |
| `pipeline/run_h6b.py` | f15cf9ff5e22f1de6524771f116e0a265d45ab90500e7e23f0d03f1b539a90b2 |
| `pipeline/eskf.py` | 226293c291c21e988610e8ac792a7c1323f3d1d2bdd6defc1cf839a21209fa57 |
| `pipeline/eskf_mid.py` | 112da25b5ba3bdbcdcf2bf2794dda8ae91b3a9903b8ca0b77873cd3d0e79ba90 |
| `pipeline/simdata.py` | 32479f1cfa329839bba5823c908200c9444f08a1d32ee9934c813a075f9e66bd |
| `pipeline/detect_b.py` | e9bc429a4f89268983fbf9d5ff3ef0d0687758027279f82679a45396ddb782ca |
| `pipeline/traj_kin.py` | b139721b9d2c7bc6cf280b000cdd3e36a1b78947f6e2bea52854050e7111f1b4 |
| `pipeline/traj_ctx.py` | f87c1a99e9e941e93c5a220a97c2c7b9f3d9106fe432ca91ae72c9c916caa480 |
| H8·H10 검출 캐시 | protocol_h8.md §6, protocol_h10.md §5와 동일 |

## 부록 (사후 기록 전용)

(비어 있음)

- (2026-10-08, 집계 전) 실험 3종은 끝났고 집계 스크립트가 `python -I`에서 `run_h11`을 못 찾아 `ModuleNotFoundError`로 멈췄다. 판정 기준·계산 코드는 그대로 두고 `sys.path` 삽입 한 줄만 추가한
  `pipeline/analyze_h11.py`(SHA-256 `2384bee30562cd7111b0feea0305ae8214d91a873e40b3b7568c88ecb0b3ecae`)로 집계한다. 이 변경은 어떤 H11 결과 요약도 열람하기 전에 했다(실행 로그에는 오류 메시지만 있었다).
