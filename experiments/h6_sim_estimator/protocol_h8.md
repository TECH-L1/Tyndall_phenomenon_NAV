---
confidential: true
date: 2026-10-08
status: FROZEN 2026-10-08 before any H8 estimator output was produced (hashes in section 6)
---

# H8 — 다른 궤적(Y·Z 병진, 피치·롤 포함)에서의 일반화 사전등록

> 논문화 전까지 비공개. 외부 서비스에 이 문서의 내용을 보내지 않는다.

## 0. 목적

H6·H7은 한 궤적(T1: X 병진 0.9 m 왕복 + yaw −12°)만 썼다. 이 궤적은 병진 1축과 회전 1축만 여기하고, 한 광원이 이미지 경계 5.9 px까지 접근한다.
H8은 같은 추정기·연관 규칙·판정 기준이 새 궤적에서도 성립하는지를 사전등록 기준으로 검정한다. 답하는 질문은 "H6·H7의 결론이 궤적에 의존하는가"이다.

## 1. 궤적 (`C:/2_sim_for_Tyndall/scripts/traj_lib.py`)

모든 궤적은 20 s, 시작 5 s 정지, 이후 15 s 동안 코사인 범프(양 끝에서 속도 0)로 움직이며 시작 자세로 돌아온다. 오일러(ZYX, 우수계)이며 양의 피치는 기수 하강이다.

| 궤적 | 병진 | 회전 |
|---|---|---|
| T1 (기존) | x 0.9 m 왕복 | yaw −12° |
| T2 | y 0.40 m | yaw −8° |
| T3 | z 0.25 m | pitch +8° |
| T4 | x 0.35 m(k=1), y 0.30 m(k=2), z 0.15 m(k=3) | roll 7°(k=3), pitch 6°(k=2), yaw −8°(k=1) |

고정 전에 확인한 타당성 게이트(통과): (a) 서베이 광원의 이미지 경계 최소 여유 T2 112.6 px, T3 101.9 px, T4 70.8 px(요건 ≥ 30 px).
(b) Unreal 렌더된 광원 중심과 포즈 모델 오라클 투영의 일치(clear_all4, 프레임 20개 간격, 좌우): 중앙값 오프셋 T2 0.71 px, T3 0.74 px, T4 0.70 px, 최대 0.96 px(요건 중앙값 ≤ 2 px).
(c) T1 카메라 키가 원 빌드 식과 1.8e-15 일치. (d) 잡음 없는 스트랩다운 19.95 s 오차(중점 자세 전파): T1 0.0000 m, T2 0.0000 m, T3 0.0001 m, T4 0.0007 m.

## 2. 이전 실험과 다른 점 (전부 명시)

- **전파 방식**: 기존 `eskf.py`의 1차 전파(스텝 시작 자세로 비력 회전)는 회전하는 궤적에서 적분 편향을 낸다(T4 잡음 없는 스트랩다운 5.9 cm).
  H8은 중점 자세 전파(`eskf_mid.py`)를 쓴다. 이 변경은 T1을 포함한 모든 궤적에 적용하므로 T1 수치는 H7과 소폭 다를 수 있으며, H8 안에서의 비교만 유효하다.
- **시드**: 200~229(IMU 1000+s, 초기 섭동 2000+s, 검출 잡음 3000+s). H6(0~29), H7(100~129)과 겹치지 않는다.
- **검출기**: `detect_b.py`(최대 채널) 상수 불변. 연관 규칙: R0(기준)과 R1(피크 50 %)을 둘 다 돌린다. 추정기·잡음·평가 정의는 H7과 같다.
- T1의 렌더·검출 캐시는 기존 것(`outputs/detections_b`)을 재사용한다.

## 3. 조건

각 궤적당 gate0, clear_all4, low_all4, medium_repeat2, high_all4, medium_pair_wide, medium_pair_narrow, medium_missing3, medium_off (9개) × B0/B1/B2 × 규칙 R0·R1 × 30시드.
B0는 규칙과 무관하며 R1 행으로 한 번만 계산한다.

## 4. 가설과 판정 기준

| 가설 | 내용 | 기준 |
|---|---|---|
| H8-1 위치 한계 | R1에서 clear·low·medium(4광원)의 B1 중앙값 위치 RMSE ≤ 0.25 × B0 중앙값, 4개 궤적 12칸 | ≥ 11/12 칸 충족이면 지지 |
| H8-2a 빔 방향의 자세 보강 | medium 2광원(pair_wide, pair_narrow)에서 중앙값 자세 RMSE(B2) ≤ 0.5 × RMSE(B1), R1, 4궤적 × 2쌍 = 8칸 | ≥ 4/8 칸이면 지지 |
| H8-2b 위치 무해 | 같은 8칸에서 중앙값 위치 RMSE(B2) ≤ 1.5 × RMSE(B1) | ≥ 7/8 칸이면 지지 |
| H8-3 연관 규칙 일반화 | R1에서 medium 4조건(repeat2, pair_wide, pair_narrow, missing3) × B1·B2 × 4궤적 = 32칸의 발산 시드(위치 RMSE > 0.5 m) ≤ 2/30 | ≥ 30/32 칸이면 지지. 단 R0의 같은 32칸 발산 시드 합이 ≥ 16이어야 정보가 있다(아니면 "비정보"로 보고) |
| C0 대조군 | gate0, medium_off에서 수락된 점 갱신 | 모든 궤적·규칙·추정기에서 0건 |
| H8-4 (기술) | 궤적별 중앙값 표, high 연무 발산 수 | 기준 없음 |

- 기준을 충족하지 못하면 "미지지" 또는 "판정 불가"로 쓰고 기준을 낮추지 않는다. 판정 코드는 `pipeline/analyze_h8.py`이며 기준 수치를 코드에서 그대로 읽는다.
- 이 기준들은 H6·H7(T1) 결과를 본 뒤 설계했다. 새 궤적과 새 시드의 사전등록 검정이지만 규칙 자체가 T1에서 개발됐으므로 독립 확증은 아니다.

## 5. 해석 제한

- 합성 연무, 광원 휘도를 맞춘 대용(최대 채널 환원), 렌더에 센서 잡음 없음(검출 좌표에 0.5 px, 1° 사후 추가)은 H6b와 같다.
- 새 궤적의 진폭은 광원이 시야에 남도록 작게 잡았다. 빠르거나 큰 운동, 광원이 시야를 벗어나는 경우는 시험하지 않는다.
- 속도·가속도는 포즈의 중앙 차분(h = 1e-3 s)으로 만든 합성 IMU이다.

## 6. 고정 파일 (SHA-256)

이 표의 파일을 결과(어떤 추정기 출력이든) 열람 전에 고정했다. 배선 점검은 T1·T4의 gate0(광원 없음)을 R1로 1시드 돌려 레코드 수만 확인하고 폐기했다.
검출 캐시는 생성만 하고 내용을 열람하지 않았다(렌더 검증 (b)의 clear_all4 검출 제외).

| 파일 | SHA-256 |
|---|---|
| `pipeline/eskf.py` | 226293c291c21e988610e8ac792a7c1323f3d1d2bdd6defc1cf839a21209fa57 |
| `pipeline/eskf_mid.py` | 112da25b5ba3bdbcdcf2bf2794dda8ae91b3a9903b8ca0b77873cd3d0e79ba90 |
| `pipeline/simdata.py` | 32479f1cfa329839bba5823c908200c9444f08a1d32ee9934c813a075f9e66bd |
| `pipeline/detect_b.py` | e9bc429a4f89268983fbf9d5ff3ef0d0687758027279f82679a45396ddb782ca |
| `pipeline/run_h6b.py` | f15cf9ff5e22f1de6524771f116e0a265d45ab90500e7e23f0d03f1b539a90b2 |
| `pipeline/run_h7.py` | 9b101400e8cf2f91628f7fa80ce1c611c9716a30c0213aed741f1b7d3e926a97 |
| `pipeline/traj_kin.py` | b139721b9d2c7bc6cf280b000cdd3e36a1b78947f6e2bea52854050e7111f1b4 |
| `pipeline/traj_ctx.py` | f87c1a99e9e941e93c5a220a97c2c7b9f3d9106fe432ca91ae72c9c916caa480 |
| `pipeline/run_detect_traj.py` | a5a7dbff2ceade9776714b94d70e15cd4b6cbae031e47a8437d57b206ba94f3b |
| `pipeline/run_h8.py` | 071126993fac3caacd8973f3f459f55c69f5030739f1095b143ac0b1c5442c76 |
| `pipeline/analyze_h8.py` | 80f663361ba1bb79c9dcd09c9cc3c756771413056bbdaf8c5bec0949faf93240 |
| `C:/2_sim_for_Tyndall/scripts/traj_lib.py` | 38a57da1ced738a09ee6e3f26b361bae8c52b6591d8e97f2b00554039890365a |
| `.../scripts/build_traj_sequences.py` | aa71e33ff0c067ebf582c521e611c299394b375c28514a114d1a890bb8e4020d |
| `.../scripts/render_traj.py` | ad45a77c915b5cc9d0ac60bc03c5a210d23d8708e1f6c48ad70a360795cf1d29 |
| 검출 캐시 T2 (9개, 파일명순 연결) | 27a75d85f63ea33bc0aaa4caf8b318a5d8315e6012b31a72d72bd93928ba0f82 |
| 검출 캐시 T3 | dbc604cbf18edfa9996ba13d8afc9cd54c3e3cfcd0390e08ea9c660e3a72c591 |
| 검출 캐시 T4 | cfd4d47c28fc793e2996e5acb009e3733c4a107c9930061d9ed302869bbe7f0c |
| 검출 캐시 T1 (사용하는 9개, 경로순 연결) | 79cc955a111f69f6bc7bd6c0c3157fb251f14817251a30fb616a690a832a80a4 |


## 부록 (사후 기록 전용)

(비어 있음)
