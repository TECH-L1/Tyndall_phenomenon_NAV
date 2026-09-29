---
track: Tyndall 현상
status: 주력
priority: P2
next_action: "OAK-D 실물로 h4 프로토콜 Part A(캘리브레이션 + 정적 특징점 rectification 검증 게이트) 수행 후, 광원 3~4개 배치해 Part B~C 촬영 (상세: experiments/h4_point_source_pnp_feasibility/protocol.md, research-log.md #6~#8)"
blocker: "tae1_0.db3의 stereo rectification이 검증 실패 상태(수직 ~25px, 수평 스케일 ~2.7% 오차, research-log.md #7) — 새 캘리브레이션 없이는 disparity 기반 주장 불가"
deliverable: 실험
notion_page_id: "3e842e9f-7cb2-8068-b933-cea7b9b2f025"
confidential: true
public_note: "로컬 데이터에서 후보 관측치의 실현가능성을 확인한다 (세부는 논문화 전까지 비공개)"
---

## 한 줄

⚠️ 논문화 전까지 비공개 — 연구 질문 초안과 전체 논의는 `research-log.md` #1 참고
(2026-08-26에 방향(B) 확정, 세 줄 초안 작성 완료 — 사용자 확인 대기).

## 가진 것

- 데이터: `D:\07_datasets\Tyndall phenomenon`
  - `metadata.yaml`, `tae1_0.db3` (rosbag2), `VID/`
- 이 폴더: `README.md`(데이터셋 경로 한 줄), `image.png`

## 데이터 실측 (2026-08-20 확인)

`tae1_0.db3` (rosbag2, 3.40 GB) 안에 실제로 들어있는 것:

| 토픽 | 개수 | 비고 |
|---|---:|---|
| `/left/image_rect` | 1,658 | 20.0 Hz · 이미 rectified |
| `/right/image_rect` | 1,658 | 20.0 Hz · 이미 rectified |
| `/vectornav/imu` | 8,290 | 100.1 Hz |
| `/tf_static` | 1 | extrinsic |
| `/tf` | **0** | **기준 궤적 없음** |

전체 길이 **82.85초** 단일 시퀀스. 장면은 실내 인공 연무 + UGV, 체커보드 바닥,
캘리브레이션 타깃, 그리고 연무로 가시화된 광선(`image.png`).

**stereo + IMU 구성이라 VIO 도구(OpenVINS/MSCKF/UVARC)는 이미 다른 트랙에서 확보돼 있다.**

## 빠진 것 — 수집 설계의 공백이다

1. **기준 궤적 없음** (`/tf` 0개) — 절대 오차 평가가 원리적으로 불가능
2. **동일 경로 청명 조건 대조군 없음** — "얼마나 나빠지는가"의 분모가 없음
3. 연무 농도의 정량 기록 없음

아래 세 줄 중 2번(성공 판정)·3번(baseline)이 안 채워지는 진짜 이유가 이것이다.
다음 촬영 때 위 3개를 확보해야 한다.

단, **기준 궤적 없이도 필터 일관성(NIS·innovation 백색성)은 잴 수 있다** — 정답이 필요 없는
지표다. 2026-08-20 Dunik 세미나(비관측계 MDM, Kost et al. IEEE TAC 2026 + `github.com/IDM-UWB`)가
여기 직접 붙는다: 산란 매질에서 비전 측정잡음 `R`이 이분산적으로 변하는 것을 데이터로 식별하는 문제.

## 갈림길 — 연무를 방해로 볼 것인가 신호로 볼 것인가

- **(A) 방해** — 성능 저하 정량화 + `R` 식별. 도구가 갖춰져 있고 기준 궤적 없이도 평가 가능. 신규성 중간
- **(B) 신호** — 가시화된 광선을 항법에 사용. 산란 매질에서 collimated beam은 경로 전체가 보이는
  3D 직선이 되므로 stereo 삼각측량으로 표면 텍스처와 무관한 선 랜드마크가 됨.
  안개에서 제일 먼저 죽는 것이 텍스처인데 이것은 안개가 있어야 보인다 — 이 역설이 신규성.
  대신 검증 부담이 크고 데이터가 더 필요하다

**2026-08-26 결정: (B) 신호로 본다를 선택.** 상세 논의·아이디어 전개는 `research-log.md` #1
(비공개 — 논문화 전까지 로컬에만 유지).

## 뚫으려면 먼저 답할 세 줄

1. 이 데이터로 **무엇을 보이려는가**
2. **성공/실패를 무엇으로 판정**하는가?
3. **비교 대상(baseline)** 은 무엇인가?

→ 세 줄 모두 초안 작성 완료 (2026-08-26, `research-log.md` #1). 문구 확정은 사용자 확인
대기 중이며, 다음 행동은 `research-log.md` #1의 "다음 행동 후보" 참고.
