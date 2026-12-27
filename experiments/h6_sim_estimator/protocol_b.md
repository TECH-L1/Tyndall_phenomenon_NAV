---
confidential: true
date: 2026-10-07
status: FROZEN before any H6b estimator output was produced
---

# H6b — 개정 사전등록 (H6a 결과를 본 뒤에 쓴 것임을 명시)

> 논문화 전까지 비공개. 외부 서비스에 이 문서의 내용을 보내지 않는다.

## 0. 왜 개정하는가 (H6a에서 드러난 입력 결함 두 가지)

H6a(`protocol.md`)의 결과는 `results/h6_summary.md`에 그대로 두었다. 결과를 본 뒤 두 가지 입력 결함을 확인했다.

1. **`medium_all4` 맵이 오염됐다.** 맵 파일 수정 시각이 2026-10-01 22:59(시작 화면 설정 스크립트가 같은 맵을 수정)이며,
   같은 조건의 `medium_repeat2~5`(수정 시각 11:11, 서로 최대 1 DN 차이)보다 평균 휘도가 낮다(16.1 대 19.9).
   빌드 스크립트가 끝에 이 시작 화면 설정을 다시 실행하므로 재빌드해도 같은 오염이 생긴다.
2. **광원 색에 따른 휘도 불균형.** 시뮬레이터의 빨강·파랑 방출체는 휘도 변환(0.299R+0.587G+0.114B)에서 어두워져
   `clear`·`low`에서 4개 중 2개만 검출됐다(검출 매칭 800/1600). 실물은 휘도를 맞춘 LED를 쓰므로 이 불균형은 장비 한계가
   아니라 시뮬레이터의 색 선택 때문이다.

## 1. H6b의 변경점 (이것 외에는 H6a와 같다)

- 영상 환원: 휘도 대신 **픽셀별 최대 채널**(`pipeline/detect_b.py`). 검출기 상수, 추정기, 잡음, 시드, 평가 정의는 전부 동일.
  휘도가 맞는 광원의 대용이며, 실제 흑백 센서와 같다고 주장하지 않는다.
- 이 조건의 '중간 연무, 광원 4개'는 오염된 `medium_all4` 대신 **`medium_repeat2`** 를 쓴다(나머지 반복은 결정론 점검용).
- 결과 폴더: `results_b/`, 검출 캐시: `C:/2_sim_for_Tyndall/outputs/detections_b/`.
- 조건: gate0, clear_all4, low_all4, medium_repeat2, high_all4, medium_missing1~4, medium_pair_wide, medium_pair_narrow, medium_off
  (12개) × B0/B1/B2 × 30 시드.

## 2. 가설과 판정 기준

H6a의 H6-1, H6-2, H6-3, C0과 문턱을 전부 그대로 적용한다. `medium_all4`를 `medium_repeat2`로 읽는다.
기준을 바꾸지 않는다. H6a와 H6b 결과를 둘 다 보고하며, H6b는 H6a를 본 뒤에 설계했으므로
**탐색적 확증**이라고 쓴다(독립 확증이 아니다).

## 3. 고정 파일 (SHA-256)

| 파일 | SHA-256 |
|---|---|
| `pipeline/detect_b.py` | e9bc429a4f89268983fbf9d5ff3ef0d0687758027279f82679a45396ddb782ca |
| `pipeline/run_detect_b.py` | ab0219afe65e2f3fe7b8b59b740eba7280f64861116b5aea35be8b6283cc37a2 |
| `pipeline/run_h6b.py` | f15cf9ff5e22f1de6524771f116e0a265d45ab90500e7e23f0d03f1b539a90b2 |
| `pipeline/analyze_h6.py` (H6a 집계, H6b에도 `--b` 없이 같은 규칙) | c65aef273245ff59eb71ea4aa05dd1e9d109692a7c8bf56e97d299c67094a303 |

H6b 검출 캐시는 내용을 열람하지 않은 상태에서 이 문서를 고정했다.

## 부록 (사후 기록 전용)

- `pipeline/analyze_h6b.py`(H6b 집계; `analyze_h6.py`에서 결과 폴더와 `medium_all4`→`medium_repeat2` 치환, 결정론 절 삭제) SHA-256 = `5f0122c1c01ef788837c580aa8be7a196398a21a776e0f83867ad656571f217f`. 기준 계산 코드는 변경 없음. 추정기 출력 생성 전에 기록함.
