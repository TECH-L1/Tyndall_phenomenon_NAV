---
confidential: true
date: 2026-10-13
status: FROZEN 2026-10-13 before any H18 estimator output was produced (the smoke test printed record counts only)
---

# H18 — 광원 배치 L2에서 빔 4개 사용 (사전등록)

> 논문화 전까지 비공개. 외부 서비스에 이 문서의 내용을 보내지 않는다.

## 0. 목적

현행 배치에서 쓸 수 있는 빔은 2–3개뿐이었다(src_03은 빔 축이 시선과 2.9°라 투영이 짧고, src_04는 이웃 빔 간섭). 빔이 영상에서 충분히 길게 투영되고 서로 겹치지 않게 광원 배치를 다시 짜면 광원 4개에서도 빔 이득이 나오는지, 광원 수를 늘릴수록 이득이 느는지를 본다.

## 1. 설계

- 배치 L2(`config/experiment_layout2.json`, 오프라인 스크린 `pipeline/design_layout.py`·`design_layout_climb.py`): 광원 4개의 위치와 빔 축을 T1–T6의 카메라 포즈 전 구간(1 s 간격 126프레임)에서 (i) 광원이 경계에서 ≥ 40 px, (ii) 1 m 빔 선분의 영상 길이 ≥ 60 px이고 빔이 영상 안쪽으로 향함, (iii) 다른 광원 코어가 130 px 안에 없고 다른 빔의 처음 100 px에서 70 px 이상 떨어짐, (iv) 빔이 바닥·벽에 닿기 전 1.5 m 자유 주행하고 다른 광원에서 0.25 m 이상 떨어짐을 만족하도록 무작위 탐색 + 언덕 오르기로 골랐다. 현행 배치는 이 기준에서 0점이었다. 선택한 L2는 전 프레임을 통과한다(여유 80.7 px).
- 맵 7개(`L2_clear_all4`, `L2_low_all4`, `L2_medium_all4`, `L2_medium_tri`(src_01–03), `L2_medium_pair_a`(src_01–02), `L2_medium_pair_b`(src_03–04), `L2_medium_off`), 궤적 T1–T4, 좌우 렌더. 안개·빔 세기(1500)·스포트라이트 원뿔은 현행과 같다.
- 타당성 게이트(결과 열람 전): 광원-경계 최소 여유 T1 87.5, T2 128.7, T3 112.0, T4 92.2 px, 렌더된 광원 중심과 포즈 모델의 오프셋 중앙값 0.72, 0.72, 0.70, 0.72 px, clear_all4 광원 미검출 0/3200(궤적마다). 영상 미리보기에서 빔 4개가 서로 다른 방향으로 뻗는 것을 확인했다.
- 입력: 실측 ADIS16448 IMU 잡음, 맞춘 Q, σ_px 1 px, 빔 각도 σ 3°, 규칙 R1, 시드 1300–1329. 추정기·검출기는 H8~H17과 같고 광원 지도와 run 정의만 L2로 바뀐다(`layout_ctx.py`).
- 총 1,800회. H8~H17을 본 뒤 설계했다(탐색적 확증).

## 2. 가설과 판정 기준

발산 = 위치 RMSE > 0.5 m(10–20 s). 중앙값은 30시드.

| 가설 | 내용 | 기준 |
|---|---|---|
| H18-0 빔 사용 가능성 | L2_medium_all4에서 광원이 "사용 가능"(검출된 코어의 ≥ 90 %가 모델 선분 ≥ 15 px, ≥ 80 %가 방향각을 제공, 모델 대비 각도 오차 중앙값 ≤ 5°) | 사용 가능한 광원이 ≥ 3개인 궤적이 ≥ 3/4 |
| H18-1 위치 한계 | B1/B0 위치비 ≤ 0.25 (clear·low·medium_all4 × T1–T4, 12칸) | ≥ 11/12칸 |
| H18-2 4광원 빔 이득 | B2/B1 자세비 ≤ 0.5 (L2_medium_all4 × T1–T4) | ≥ 3/4 |
| H18-3 빔이 많을수록 해롭지 않음 | 4광원 자세비 중앙값(4칸) ≤ 2광원(pair_a·pair_b, 8칸) 자세비 중앙값 | 충족이면 지지 |
| H18-4 무해 | R1 발산 ≤ 3/30 (all4·tri·pair_a·pair_b × T1–T4 × B1·B2, 32칸) ≥ 30칸이고 B2/B1 위치비 ≤ 1.5가 16쌍 중 ≥ 14 | 둘 다 충족이면 지지 |
| C0 대조군 | L2_medium_off에서 수락된 점·각도 갱신 | 0건 |
| 기술 | 칸별 중앙값 표, 3광원 자세비, 발산 수, 현행 배치의 H15R 값과의 비교 | 기준 없음 |

기준을 충족하지 못하면 "미지지"로 쓰고 기준을 낮추지 않는다. 판정 코드는 `pipeline/analyze_h18.py`이다.

## 3. 해석 제한

- L2는 오프라인 기하 스크린(투영 길이, 광원·빔 분리)으로 고른 배치이다. 스크린은 실제 이웃 후광·간섭을 모델링하지 않으며 검출 결과(H18-0)가 이를 판정한다.
- 현행 배치와 L2는 광원 위치·빔 방향이 모두 다르므로 차이의 원인을 한 요인(빔 길이, 분리, 광원 높이)으로 분해할 수 없다.
- 현행 배치 값(H15R)은 시드·조건이 달라 쌍비교가 아니다.
- 시뮬레이션이며 렌더 안개는 질감을 지우지 않는다. 실측 IMU 잡음의 단위는 생성 스크립트에서 역산했다.

## 4. 고정 파일 (SHA-256, 2026-10-13)

| 파일 | SHA-256 |
|---|---|
| `pipeline/run_h18.py` | b68c9a59494bbcde788d9db6721422860e48c448136140b5eb93f03b72f2e2e1 |
| `pipeline/analyze_h18.py` | 62b483334ad590d6e3bbe29f4062315c784d2a56d42857a219f68e4dbc14262e |
| `pipeline/layout_ctx.py` | 9aed2914218b4e8f68b2e6062d8a29ed74a1cbd6af9522a67531c567e0ba167b |
| `pipeline/design_layout.py` | 3f58738c3d157da548bde319ec3e6210e8d7ff1107d2a02834d449714cd7c2e8 |
| `pipeline/design_layout_climb.py` | a12d0ab874606f545febe39056b420ad26f484f3b28ba9c2af9cd0895e69d192 |
| `C:/2_sim_for_Tyndall/config/experiment_layout2.json` | b5ae639fe025cfbceb09d5075d9622b512b56ea0fef53581e3c024b269a07600 |
| `C:/2_sim_for_Tyndall/scripts/build_scene_layout2.py` | 4162d418c17c999fef35a5dadb0ac0cd4c4caa40f36633cf3312267f314320b2 |
| `pipeline/run_imu_realnoise.py` | dcdadff1e50589c97c08dafb3fe617b38f36f5541c385c0141565827c3bdc1f5 |
