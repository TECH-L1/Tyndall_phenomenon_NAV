---
confidential: true
date: 2026-10-13
status: FINAL — 제출 직전(제출 판단은 사용자 결정, 공개 충돌). 제출하면 초록 텍스트가 ION 프로그램 페이지에 공개된다.
type: submission-final
renamed_from: PLANS27_초록_초안.md (2026-10-12)
---

# PLANS 2027 초록 최종 (산란매질 빔관측, Tyndall 트랙)

> ⚠️ **공개 주의.** 이 초록은 트랙의 핵심 아이디어(산란으로 드러난 빔 몸통을 항법 관측으로 쓰는 것)를 그대로 담는다.
> 제출은 "논문화 전까지 발표 금지" 지침과 충돌하므로 사용자가 결정한다. 합격하면 초록 텍스트가 ION 프로그램 페이지에 공개된다. 이 파일은 로컬에만 둔다.
> 양식은 `30_연구/PLANS2027_매칭품질_필터정확도/20_제출물/07_AMP_입력본.md`와 같다: 초록 500–2,500단어, 텍스트만, 수식·기호 없음. 마감 2026-10-16.
> 이 파일의 구성: 1 제목, 2 이름표 버전 초록, 2b 단일 문단 버전, 3 what is new, 4 세션, 5 점검, 6 국문 번역(검토용), Appendix 결과 표. 붙여 넣기용 텍스트는 `제출용_텍스트_2026-10-11.txt`. 이전 버전(백업)은 `_archive/` 폴더에 있다.

## 양식 항목과 입력값

| AMP 항목 | 입력값 | 상태 |
|---|---|---|
| Title | 아래 1 | 최종(사용자 확인 대기) |
| Authors | 사용자 | 입력 대기 |
| Abstract text | 아래 2(이름표 버전, 약 596단어) 또는 2b(단일 문단 버전, 약 588단어), 영문 ASCII | 최종(사용자 확정) |
| What is new and/or innovative | 아래 3 (약 285단어) | 최종, 길이 제한은 양식에서 확인 |
| Session choices | 아래 4 | 첫째·둘째 권고, 셋째는 세션 목록 필요 |
| 공개 동의 | 제출 시 사용자가 체크 | 사용자 |

## 1. Title

Stereo-Inertial Navigation with Surveyed Light Sources and Scattered Beams in Scattering Media

## 2. Abstract text (영문, 16차: 사용자 압축안 반영 — 핵심만, 연구의 의의 문단 추가; 이전판은 _archive/PLANS_초록_최종_백업_2026-10-13_사용자압축안반영전.md)

Objectives. Fog and other scattering media suppress the surface features on which visual-inertial navigation (VIN) relies, but they also scatter part of a beam's light toward the camera, which reveals the spatial path of the beam in the image. We use this optical effect to ask whether surveyed light sources and the image direction of scattered beams, without surface texture features, can correct the position and attitude (pose) error of a stereo-inertial system, and under which limiting conditions the approach works.

Methodology. In a simulator we configured four surveyed light sources and a stereo-inertial rig with a 75 millimeter baseline, and evaluated navigation performance on four trajectories at several fog densities. Three estimators that share one error-state extended Kalman filter were compared: inertial data only; inertial data plus the pixel coordinates of the light sources; and both plus the image direction of each beam shaft. No texture features were used, and detections were associated with surveyed sources only by the filter prediction and a chi-square gate. The inertial noise was drawn from a measured 4-hour record of an ADIS16448-class MEMS unit, and the filter's process noise was matched to it. We ran 30 random seeds per condition, report the median root-mean-square error (RMSE) over the last 10 seconds, and call a run divergent if its position RMSE exceeds 0.5 meters.

Results (preliminary, simulation only). Adding the source points reduced the position RMSE from 1.9 to 2.0 meters (inertial only) to 0.002 to 0.023 meters (0.1 to 1.2 percent), with the source positions and camera model assumed exact. In medium fog with only two sources visible, adding the beam direction reduced the attitude RMSE further by a factor of 1.9 to 6.6, and by a factor of 1.8 to 6.0 on a trajectory with rotation of up to 15 degrees per second. With four well-separated sources the beam added no gain (a factor of 0.9 to 1.0), and a 1-pixel shift of the detected source center weakened the gain while a 2-pixel shift reversed it. An association rule that rejects weak maxima along a beam shaft reduced divergent runs from 78 of 960 to no more than 1 of 30 per condition. In high fog, light spread shifted the detected centers by a median of 2.3 pixels, and 6 of the 8 combinations of trajectory and estimator diverged in 4 to 14 of 30 runs; raising the assumed measurement noise from 1 to 3 pixels removed the divergence but increased the medium-fog attitude error by up to 1.4 times. No texture-based baseline was evaluated.

Conclusions. Within a limited simulation range, surveyed light sources and the image direction of scattered beams can serve as an observation model that reduces inertial drift where texture features are hard to extract. The contributions are a method that uses the beam direction as a line constraint, an association rule that prevents the wrong associations that scattered beams cause, and a map of the conditions under which the approach works and fails. If detection noise and bias follow the fog level, we expect the operating range to extend to denser fog, which remains to be verified; a systematic center shift cannot be removed by increasing the noise alone.

Significance. Where fog or smoke makes surface features unreliable, this study provides simulation evidence on whether surveyed light sources and their scattered beams can serve as navigation cues. By quantifying when the beam helps, when it adds nothing, and how sensitive it is to shifts of the detected source center, it identifies the conditions that a real-world validation and a system design should check first.

## 2b. Abstract text, 단일 문단 버전 (대안, 이름표 없는 한 덩어리)

이름표(Objectives 등) 없이 한 문단으로 이어 쓴 같은 내용이다. 숫자와 주장은 2절과 같다.

Fog and other scattering media suppress the surface features on which visual-inertial navigation (VIN) relies, but they also scatter part of a beam's light toward the camera, which reveals the spatial path of the beam in the image. We use this optical effect to ask whether surveyed light sources and the image direction of scattered beams, without surface texture features, can correct the position and attitude (pose) error of a stereo-inertial system, and under which limiting conditions the approach works. In a simulator we configured four surveyed light sources and a stereo-inertial rig with a 75 millimeter baseline, and evaluated navigation performance on four trajectories at several fog densities. Three estimators that share one error-state extended Kalman filter were compared: inertial data only; inertial data plus the pixel coordinates of the light sources; and both plus the image direction of each beam shaft. No texture features were used, and detections were associated with surveyed sources only by the filter prediction and a chi-square gate. The inertial noise was drawn from a measured 4-hour record of an ADIS16448-class MEMS unit, and the filter's process noise was matched to it. We ran 30 random seeds per condition, report the median root-mean-square error (RMSE) over the last 10 seconds, and call a run divergent if its position RMSE exceeds 0.5 meters. Adding the source points reduced the position RMSE from 1.9 to 2.0 meters (inertial only) to 0.002 to 0.023 meters (0.1 to 1.2 percent), with the source positions and camera model assumed exact. In medium fog with only two sources visible, adding the beam direction reduced the attitude RMSE further by a factor of 1.9 to 6.6, and by a factor of 1.8 to 6.0 on a trajectory with rotation of up to 15 degrees per second. With four well-separated sources the beam added no gain (a factor of 0.9 to 1.0), and a 1-pixel shift of the detected source center weakened the gain while a 2-pixel shift reversed it. An association rule that rejects weak maxima along a beam shaft reduced divergent runs from 78 of 960 to no more than 1 of 30 per condition. In high fog, light spread shifted the detected centers by a median of 2.3 pixels, and 6 of the 8 combinations of trajectory and estimator diverged in 4 to 14 of 30 runs; raising the assumed measurement noise from 1 to 3 pixels removed the divergence but increased the medium-fog attitude error by up to 1.4 times. No texture-based baseline was evaluated. Within a limited simulation range, surveyed light sources and the image direction of scattered beams can serve as an observation model that reduces inertial drift where texture features are hard to extract. The contributions are a method that uses the beam direction as a line constraint, an association rule that prevents the wrong associations that scattered beams cause, and a map of the conditions under which the approach works and fails. If detection noise and bias follow the fog level, we expect the operating range to extend to denser fog, which remains to be verified; a systematic center shift cannot be removed by increasing the noise alone. Where fog or smoke makes surface features unreliable, this study provides simulation evidence on whether surveyed light sources and their scattered beams can serve as navigation cues. By quantifying when the beam helps, when it adds nothing, and how sensitive it is to shifts of the detected source center, it identifies the conditions that a real-world validation and a system design should check first.

### 입력 전 확인

- 단어 수: 이름표 버전 약 596단어, 단일 문단 버전 약 588단어(범위 500–2,500), what-is-new 약 285단어.
- 개정 이력(최신 순, 각 단계의 직전판은 `_archive/`에 보관):
  - **16차(2026-10-13, 제목 A안)**: 제목에서 "fog"와 "A Simulation Study"를 뺐다. 영문 "Stereo-Inertial Navigation with Surveyed Light Sources and Scattered Beams in Scattering Media", 국문 "산란 매질에서 측량된 광원과 산란 빔을 이용한 스테레오-관성 항법". 시뮬레이션 한정은 초록 본문(방법론 "In a simulator", 결과 라벨 "simulation only", 결론 "limited simulation range")이 말한다. 수중 확장은 시험하지 않았으므로 제목·초록 어디에도 주장하지 않는다. 백업: _archive/PLANS_초록_최종_백업_2026-10-13_제목A안변경전.md
  - **15차(2026-10-13, 사용자 압축안)**: 사용자가 준 4문단(목적·방법론·결과·결론)을 기준으로 줄였다. 사용자 문장에서 사실과 어긋난 곳만 고쳤다: "수 센티미터"→0.002–0.023 m(0.1–1.2 %), "검출 오차 2 px 이상"→1 px 약화·2 px 역전, "3 px로 효과적으로 억제"→발산은 없어졌으나 중간 안개 자세 오차 최대 1.4배, "입증되었다"→"보였다". 연관 규칙 수치(960회 중 78회→30회 중 1회 이하), 실측 잡음 출처, 질감 기준선 미평가는 필수로 남겼다. 빔 축·위치 오차 허용치와 배치 L2 세부 수치는 초록에서 뺐다(보고서에 있음).
  - **13차(2026-10-13, 목적·방법 문장 환원)**: 목적(Objectives)과 방법(Methodology)을 사용자 PPT ver1.3의 문장으로 되돌렸다. v1.3에 없던 실측 잡음·공정 잡음 정합 문장을 방법에 더하고 발산 기준을 "위치 RMSE"로 고쳤다. 결과·결론은 12차를 유지했다. 백업: _archive/PLANS_초록_최종_백업_2026-10-13_v1.3문장반영전.md\n  - **12차(2026-10-13, 압축·문체 통일·중복 축소·전수검사)**: 목적(배경·질문)·방법(구성·지표)·결과(수치)·결론(해석, 수치 반복 없음)의 역할을 분리하고 중복을 제거했다. 방법 끝의 "추가 시험" 문장, 결과의 "점 기하가 약한 조건" 해석(결론에만 둠), 3절·6.2의 질감 단서(결과 문단에 있음)를 뺐다. 결론의 높은 안개 전망은 긍정적 어조에 "추후 검증이 필요하다"와 체계적 편향 단서를 붙였고, 광원 4개의 위치 RMSE에 "정확히 안다고 가정" 전제를 붙였다. 3절·6.2는 결과 수치를 빼고 기존 연구와의 차별점(요소 조합, 새로운 세 요소)에 집중했으며 "첫 연구" 문장은 "우리가 찾은 범위에서는 결합한 연구가 없다"로 약화하고 빔 방향의 출처를 "검출된 광원 주위 산란광 줄기, 정확도는 안개로 치우치는 검출 중심에 의존"으로 정확히 썼다. 수치는 변경 없음. 직전판 `PLANS_초록_최종_백업_2026-10-13_전수검사전.md`, `…_중복축소전.md`, `…_압축개정전.md`.
  - **11차(2026-10-13, 주 결론을 실측 IMU 잡음 + 맞춘 Q 기준으로 전환)**: 기준을 기존 잡음 모델(상수 바이어스 + 백색 잡음, H8)에서 실측 ADIS16448 잡음 + 맞춘 Q(H15R)로 바꿨다. 관성 단독 1.9–2.0 m·0.92–0.94°, 점 0.002–0.023 m(관성 단독의 0.1–1.2 %), 빔 이득 1.9–6.6배, R0 발산 78/960 → R1 ≤ 1/30. 서베이 허용(H19), 중심 이동(H16), 높은 안개(H15R part B), 큰·빠른 운동(H17), 배치 L2(H18)도 실측 잡음 값이다. 높은 안개의 "자세 2.4–2.7°"는 재측정하지 않아 뺐고 발산 정의를 "위치 RMSE > 0.5 m"로 명시했다. 기존 잡음 기준 수치(0.41–0.49 m, 0.4–4.5 %, 2.4–10배, 130/960)는 초록에서 뺐고 `experiments/h6_sim_estimator/_archive_2026-10-13_기존잡음기준/`와 `verify_abstract_legacy_original_noise.py`에 보관했다. 직전판 `PLANS_초록_최종_백업_2026-10-13_실측잡음기준전환전.md`.
  - **10차(2026-10-12, 사용자 확정 4단락)**: 목적·방법·결과·결론 4단락으로 정리하고 "의의와 계획" 단락을 뺐다. 직전판 `PLANS_초록_최종_백업_2026-10-12_사용자초록반영전.md`.
- 수치의 출처(2026-10-13 기준): `results_h15r/`(H15R), `results_h16/`, `results_h17/`, `results_h18/`, `results_h9r/`(H19), `results_posthoc/highfog_diag.md`. 발산(위치 RMSE > 0.5 m)의 정의는 H6b의 사후 집계에서 왔고 이후 사전등록 문서에 고정했다.
- **원고의 약속**: 10차 개정에서 초록의 "의의와 계획" 단락을 뺐으므로 초록 안의 약속은 없다. 후속 과제(고안개 대응, 코리도 검출기, 질감 기준선, 실물 검증)는 `제출후_계획.md`에 있다.
- 후속 시험이 앞선 결과를 본 뒤 설계되었다는 점은 결과 문단("결과 확인 후 설계한 후속 시험")에 남겼다. 사전등록 여부와 충족하지 못한 기준의 보고는 3절(what is new)에 있다.
- 점 + EKF로 3개 미만 광원에서도 추정하는 선행(Liang 외, IPIN 2019, 변조 LED 식별 사용)이 있으므로 초록은 점광원 자체를 새롭다고 쓰지 않았다.

## 3. Describe what is new and/or innovative

We construct a line observation from the image direction of a fog-revealed beam in air, tie it to a surveyed world beam axis, and fuse it with inertial data in a filter. The work we found does not combine these elements. Visible light positioning with a camera and an inertial sensor is established, but it uses source points only and relies on modulation to identify each source. Beams made visible by scattering have been used as markers underwater, where the intersections of laser beams give a docking pose, but without inertial fusion in the work we read. Known approach lights have been used to estimate aircraft position at landing, but as points. Underwater docking work matches LED arrays by geometry and re-associates beacons by Mahalanobis gating on the predicted pose in an extended Kalman filter, without scattered beams or inertial data, so association by filter prediction is not new here.

Relative to this work, three elements are new in combination. First, the beam direction is a line observation taken from the beam shaft, the scattered-light streak around each detected source, and tied to a surveyed beam axis; its accuracy depends on the detected source center, which fog biases. Second, we identify the association failure specific to scattered beams, in which weak maxima along a beam shaft enter the gate, and a rule that rejects them. Third, the study maps where the approach works and where it fails (survey accuracy, detection-center bias, fog density, and source geometry), with pre-registered criteria and the unmet ones reported.

The novelty statement rests on a literature check limited to abstracts and search results, and the full text of one underwater-docking paper was not read. The evidence is from simulation only.

## 4. Session choices

| 순위 | 세션 | 이유 |
|---|---|---|
| First | Multisensor Integrated Systems and Sensor Fusion Technologies | 기여가 필터 관측 모델·연관 규칙·동작 조건 지도이고, 시뮬레이션 한정 연구가 방법론으로 읽히기 쉽다(목록 13번) |
| Second | Vision, Radar and Lidar-Based Navigation Systems | 영상 관측과 저가시 환경의 데이터 연관, 시각 단서의 새로움(목록 24번) |
| Third | Navigation Using Environmental Features | 사전 측량된 광원과 안개 속 산란 빔을 환경 특징(랜드마크)으로 쓴다. 대안: Resilient Inertial Navigation Systems and Alternative Sensors |

## 5. 미확정·제출 전 점검

1. **공개 여부(사용자 결정).** 초록 제출은 아이디어 공개이다. 제출하지 않을 경우 이 초안은 로컬 기록으로 남긴다.
2. **선행 점검(2026-10-08, 초록 수준, 본문 미확인)**: Semantic Scholar의 전체 초록으로 확인했다. (a) Liang, Lin, Liu, IPIN 2019, DOI 10.1109/IPIN.2019.8911760: 롤링셔터 카메라와 IMU의 EKF 밀결합 가시광 측위, 동시 관측 LED 최소 수를 3개에서 1개로 완화, LED 식별은 VLC 변조. (b) Zhang 외, Optics Letters 47(11):2919, 2022, DOI 10.1364/OL.456544: 수중에서 레이저 다이오드 4개의 빔이 물의 산란으로 보이고 빔의 **교점(wing-light)** 을 AUV 거리·자세 추정의 마커로 사용, 빔 전파 방향과 출력은 패턴 설계 변수, 10 m에서 상대 거리 오차 3.35 %. 초록에는 관성 융합과 빔 방향을 직선 관측으로 쓰는 내용이 없다. (c) 접근등 위치로 착륙 시 항공기 위치를 추정하는 방법(검색 요약), (d) 터널·광산의 레이저 유도(산란광 촬영, 특허·ISARC 수준). 출판사 본문은 CAPTCHA로 막혀 있어 읽지 못했고 우회하지 않았다. Zhang 2022를 인용한 17편 중 제목상 수중 광학 도킹·통신 계열(리뷰 2편 포함)이 있으나 초록을 확인한 빔 방향 직선 관측 + 관성 융합 연구는 없었다. 따라서 "안개로 드러난 빔 방향을 직선 관측으로 관성과 융합한 연구가 없다"는 문장은 제한된 검색에 대한 진술로만 쓴다. 제출 전에 사용자가 기관 접속으로 (b)의 본문(관측량이 교점뿐인지)을 확인하는 것이 남아 있다.
2b. **수치 대조(2026-10-13)**: `pipeline/verify_abstract.py`가 초록의 수치를 실측 잡음 기준 결과 파일(H15R, H16, H17, H18, H19, 높은 안개 진단)에서 재계산해 41/41 일치를 확인했다. 기존 잡음 기준으로 쓴 이전 판의 검사(89개)는 `verify_abstract_legacy_original_noise.py`에 보관했다. 관성 단독 위치·자세 오차는 실측 잡음 + 맞춘 Q 기준(1.9–2.0 m, 0.92–0.94°)이다.
3. **실물 검증 부재.** 실물 Gate 0은 미통과이며, 합성 결과만으로 항법 성능을 주장하지 않았다.
4. **저자·소속·공개 동의·제출**은 사용자가 직접 한다.
5. 영문·국문 초안의 학술 문체 검토와 단어 수 점검은 16차(2026-10-14)에서 재점검하였다.

## 6. 국문 번역 (검토용, AMP에 입력하지 않음)

### 6.0 제목 (영문 1의 번역)

산란 매질에서 측량된 광원과 산란 빔을 이용한 스테레오-관성 항법

### 6.1 초록 (영문 2의 번역, 16차: 압축·문체 통일)

**목적 및 핵심 주장.** 안개와 같은 산란 매질은 시각-관성 항법(Visual-Inertial Navigation, VIN)에 필요한 표면 특징점 추출을 방해하지만, 동시에 빛의 일부를 산란시켜 빔의 공간적 경로를 시각적으로 드러낸다. 본 연구는 이러한 광학적 현상을 역이용하여, 표면 질감 특징점 없이 사전 측량된 광원(surveyed light sources)과 산란 빔의 방향 단서만으로 스테레오-관성 시스템의 위치 및 자세 오차(pose error)를 보정할 수 있는지 확인하고 이 접근법이 유효하게 동작하는 한계 조건을 검증한다.

**방법.** 본 연구는 시뮬레이터 상에 사전 측량된 광원 4개와 baseline 75 mm의 스테레오-관성 리그를 구성하고, 다양한 궤적과 안개 밀도 조건에서 항법 성능을 평가했다. 단일 오차 상태 확장 칼만 필터(error-state extended Kalman filter)를 기반으로 하여 관성 데이터 단독, 광원 픽셀 좌표 융합, 빔 영상 방향 융합의 세 가지 추정기를 비교 분석했다. 표면 질감 특징점은 사용하지 않았고 예측값과 카이제곱 게이트(chi-square gate) 기반의 데이터 연관 규칙만을 적용하였으며, ADIS16448 계열 MEMS 센서의 4시간 실측 잡음을 반영해 조건당 30회의 반복 시뮬레이션에서 마지막 10 s 구간 RMSE의 중앙값을 보고하며, 위치 RMSE가 0.5 m를 초과하면 발산(divergence)으로 판정했다.

**결과(예비, 시뮬레이션 한정).** 광원 좌표를 융합하면 위치 RMSE가 관성 단독(1.9–2.0 m) 대비 0.002–0.023 m(0.1–1.2 %)로 줄었고, 광원이 2개만 보이는 중간 안개에서 빔 방향을 추가하면 자세 RMSE가 1.9–6.6배 추가로 감소했다(최대 15°/s의 빠른 궤적에서는 1.8–6.0배). 다만 광원 4개가 충분히 분리된 배치에서는 빔이 이득을 더하지 못했고(0.9–1.0배), 검출 중심이 1 px 이동하면 이득이 약해지고 2 px에서는 역전되었다. 빔 몸통을 따라 나타나는 약한 극대를 배제하는 연관 규칙은 발산을 960회 중 78회에서 조건당 30회 중 1회 이하로 줄였다. 높은 안개에서는 빛 번짐으로 검출 중심이 중앙값 2.3 px 이동하여 8개 조합 중 6개에서 30회 중 4–14회가 발산했고, 측정 잡음 가정을 1 px에서 3 px로 높이자 발산은 없어졌으나 중간 안개의 자세 오차가 최대 1.4배 늘었다. 질감 기반 기준선은 평가하지 않았다.

**결론.** 제한된 시뮬레이션 범위 안에서, 사전 측량된 광원과 산란 빔의 방향 정보는 특징점 추출이 어려운 조건에서도 관성 드리프트를 줄이는 관측 모델이 될 수 있음을 보였다. 본 연구의 기여는 빔 방향을 직선 제약(line constraint)으로 활용하는 방법론, 산란 빔으로 인한 오연관 방지 규칙, 그리고 접근이 동작하는 조건과 실패하는 조건을 구분한 지도이다. 검출 잡음과 편향이 안개 수준을 따르면 동작 범위를 더 짙은 안개까지 넓힐 수 있을 것으로 기대하나 이는 검증이 필요하며, 체계적인 중심 이동은 잡음 증가만으로 제거되지 않는다.

**연구의 의의.** 안개·연기로 표면 특징점을 신뢰하기 어려운 환경에서, 사전 측량된 광원과 그 산란 빔이 항법 단서가 될 수 있는지 판단할 근거를 시뮬레이션으로 제시한다. 빔이 도움이 되는 조건, 이득이 없는 조건, 검출 중심 이동에 대한 민감도를 정량화하여, 이후 실측 검증과 시스템 설계에서 먼저 확인할 조건을 알려 준다.

### 6.1b 단일 문단 버전의 번역 (의미 단위 문단)

안개와 같은 산란 매질은 시각-관성 항법(Visual-Inertial Navigation, VIN)에 필요한 표면 특징점 추출을 방해하지만, 동시에 빛의 일부를 산란시켜 빔의 공간적 경로를 시각적으로 드러낸다. 본 연구는 이러한 광학적 현상을 역이용하여, 표면 질감 특징점 없이 사전 측량된 광원(surveyed light sources)과 산란 빔의 방향 단서만으로 스테레오-관성 시스템의 위치 및 자세 오차(pose error)를 보정할 수 있는지 확인하고 이 접근법이 유효하게 동작하는 한계 조건을 검증한다.

본 연구는 시뮬레이터 상에 사전 측량된 광원 4개와 baseline 75 mm의 스테레오-관성 리그를 구성하고, 다양한 궤적과 안개 밀도 조건에서 항법 성능을 평가했다. 단일 오차 상태 확장 칼만 필터(error-state extended Kalman filter)를 기반으로 하여 관성 데이터 단독, 광원 픽셀 좌표 융합, 빔 영상 방향 융합의 세 가지 추정기를 비교 분석했다. 표면 질감 특징점은 사용하지 않았고 예측값과 카이제곱 게이트(chi-square gate) 기반의 데이터 연관 규칙만을 적용하였으며, ADIS16448 계열 MEMS 센서의 4시간 실측 잡음을 반영해 조건당 30회의 반복 시뮬레이션에서 마지막 10 s 구간 RMSE의 중앙값을 보고하며, 위치 RMSE가 0.5 m를 초과하면 발산(divergence)으로 판정했다.

광원 좌표를 융합하면 위치 RMSE가 관성 단독(1.9–2.0 m) 대비 0.002–0.023 m(0.1–1.2 %)로 줄었고, 광원이 2개만 보이는 중간 안개에서 빔 방향을 추가하면 자세 RMSE가 1.9–6.6배 추가로 감소했다(최대 15°/s의 빠른 궤적에서는 1.8–6.0배). 다만 광원 4개가 충분히 분리된 배치에서는 빔이 이득을 더하지 못했고(0.9–1.0배), 검출 중심이 1 px 이동하면 이득이 약해지고 2 px에서는 역전되었다. 빔 몸통을 따라 나타나는 약한 극대를 배제하는 연관 규칙은 발산을 960회 중 78회에서 조건당 30회 중 1회 이하로 줄였다. 높은 안개에서는 빛 번짐으로 검출 중심이 중앙값 2.3 px 이동하여 8개 조합 중 6개에서 30회 중 4–14회가 발산했고, 측정 잡음 가정을 1 px에서 3 px로 높이자 발산은 없어졌으나 중간 안개의 자세 오차가 최대 1.4배 늘었다. 질감 기반 기준선은 평가하지 않았다.

제한된 시뮬레이션 범위 안에서, 사전 측량된 광원과 산란 빔의 방향 정보는 특징점 추출이 어려운 조건에서도 관성 드리프트를 줄이는 관측 모델이 될 수 있음을 보였다. 본 연구의 기여는 빔 방향을 직선 제약(line constraint)으로 활용하는 방법론, 산란 빔으로 인한 오연관 방지 규칙, 그리고 접근이 동작하는 조건과 실패하는 조건을 구분한 지도이다. 검출 잡음과 편향이 안개 수준을 따르면 동작 범위를 더 짙은 안개까지 넓힐 수 있을 것으로 기대하나 이는 검증이 필요하며, 체계적인 중심 이동은 잡음 증가만으로 제거되지 않는다.

안개·연기로 표면 특징점을 신뢰하기 어려운 환경에서, 사전 측량된 광원과 그 산란 빔이 항법 단서가 될 수 있는지 판단할 근거를 시뮬레이션으로 제시한다. 빔이 도움이 되는 조건, 이득이 없는 조건, 검출 중심 이동에 대한 민감도를 정량화하여, 이후 실측 검증과 시스템 설계에서 먼저 확인할 조건을 알려 준다.

### 6.2 새로운 점 (영문 3절 번역, 7차: 기존 연구와의 차별점 중심, 결과 수치 반복 제거)

본 연구는 공기 중에서 안개로 드러난 빔의 영상 방향을 사전에 측량된 세계 좌표 빔 축에 대응시켜 직선 관측(line observation)으로 구성하고, 이를 필터에서 관성 데이터와 융합한다. 우리가 찾은 범위에서는 이 요소들을 함께 다룬 연구가 없다. 카메라와 관성 센서를 쓰는 가시광 측위(visible light positioning)는 확립되어 있으나 광원 점만 사용하며 변조(modulation)로 각 광원을 식별한다. 산란으로 보이는 빔을 마커로 쓴 연구가 수중에서 있었으며 레이저 빔의 교점으로 도킹 자세를 추정하는데, 우리가 읽은 범위에서는 관성 융합이 없다. 알려진 접근등(approach light)으로 착륙 시 항공기 위치를 추정한 연구는 광원을 점으로 사용한다. 수중 도킹 연구는 LED 배열을 기하로 짝짓고 확장 칼만 필터의 예측 자세에 대한 마할라노비스 게이팅(Mahalanobis gating)으로 광원을 다시 연관시키지만 산란 빔도 관성 데이터도 사용하지 않으므로, 필터 예측에 의한 연관 자체는 새롭지 않다.

이 연구와 비교하면 조합으로서 새로운 점은 세 가지이다. 첫째, 빔 방향을 검출된 광원 주위의 산란광 줄기인 빔 몸통에서 얻어 측량된 빔 축에 연결한 직선 관측으로 사용하며, 방향 정확도는 안개로 치우치는 검출 중심에 의존한다. 둘째, 산란 빔에 특유한 연관 실패, 즉 빔 몸통 위의 약한 극대가 게이트에 들어오는 현상을 규명하고 이를 배제하는 규칙을 제시한다. 셋째, 접근이 동작하는 영역과 실패하는 영역(측량 정확도, 검출 중심 편향, 안개 밀도, 광원 기하)을 사전등록 기준으로 구분한 지도를 제시하며 충족하지 못한 기준도 보고한다.

새로움 주장은 초록과 검색 결과로 한정한 문헌 확인에 근거하며 수중 도킹 논문 한 편의 본문은 읽지 못하였다. 근거는 시뮬레이션뿐이다.

### 6.3 용어 설명표

부록 A0으로 옮겼다.

## Appendix. 결과 표 (근거 파일에서 생성, 2026-10-11)


> **2026-10-13 구성 변경.** 초록의 주 결론은 실측 ADIS16448 IMU 잡음 + 맞춘 Q 기준이다(A9–A13). A1–A8은 기존 IMU 잡음 모델(상수 바이어스 + 백색 잡음, 현행 광원 배치) 기준의 사전등록 결과(H8–H15)이며 **보관용**이다. 초록에는 쓰지 않는다. 같은 문서의 이전 상태는 `experiments/h6_sim_estimator/_archive_2026-10-13_기존잡음기준/`에 있다.

초록에 담지 않은 세부 결과의 표이다. 중앙값은 시드 30개, 위치는 m, 자세는 도(°), 발산은 위치 RMSE > 0.5 m인 시드 수(/30)이다. 비공개이며 원고 작성의 재료로 쓴다. 각 표의 원본은 `experiments/h6_sim_estimator/results_*` 아래에 있다.

### A0. 용어 의미표 (초록을 읽을 때)

초록과 국문 번역에 쓴 용어의 뜻과 이 연구에서의 역할이다.

| 용어 | 영문 | 뜻 | 이 초록에서의 역할 |
|---|---|---|---|
| 시각-관성 항법 | visual-inertial navigation (VIN) | 카메라 영상과 관성 센서를 함께 써서 위치·자세를 추정하는 항법. | 초록이 다루는 문제의 배경이다. 안개에서는 영상 특징이 약해진다. |
| 산란 매질 | scattering medium | 안개·연기·박무처럼 빛을 사방으로 흩뜨리는 매질. | 영상 대비를 낮추는 동시에 맑은 공기에서 보이지 않던 빔의 경로를 드러낸다. |
| 측량된 광원 | surveyed light source | 위치와 빔 축 방향을 미리 재서 지도에 기록한 광원. | 필터가 영상 관측을 예측하는 기준점이다. |
| 표면 질감 특징점 | surface texture feature | 바닥·벽면의 무늬에서 뽑는 영상 특징점. | 이 연구는 사용하지 않는다. 안개에서는 약해질 수 있다. |
| 오차 상태 확장 칼만 필터 | error-state extended Kalman filter | 상태 자체 대신 추정값의 작은 오차를 필터로 갱신하는 확장 칼만 필터. | 세 추정기가 공유하는 융합 틀이다. |
| 카이제곱 게이트 | chi-square gate | 예측과 검출의 차이가 통계적으로 허용 범위 안일 때만 관측으로 받아들이는 검사. | 연관 후보를 걸러 내지만 필터가 이미 틀리면 올바른 검출도 버린다. |
| 직선 제약 | line constraint | 빔이 영상에서 이루는 직선의 방향만 알려 주고 그 위의 위치는 알려 주지 않는 관측. | 빔 방향 관측이 자세를 보강하는 방식이다. |
| 관성 드리프트 | inertial drift | 자이로스코프·가속도계 오차를 적분하면서 시간에 따라 쌓이는 위치·자세 오차. | 광원 관측이 줄이려는 대상이다. |
| 측정 잡음 가정 | assumed measurement noise | 필터가 검출 위치에 있다고 가정하는 오차의 크기(여기서는 1 px, 높인 시험은 3 px). | 실제 검출 오차보다 작으면 필터가 올바른 검출을 기각한다. |
| 중심 이동 | center shift | 안개 때문에 검출한 광원 중심이 실제 위치에서 벗어나는 정도. 높은 안개에서 중앙값 2.3 px. | 높은 안개 실패와 빔 방향 이득 약화의 원인이다. |
| 자세 RMSE | attitude RMSE | 롤·피치·요를 합친 회전 오차의 RMSE. | 빔 방향 이득(광원 2개, 중간 안개 1.9–6.6배)을 재는 지표이다. |
| 기선 | baseline | 스테레오 카메라 두 대 사이의 거리. 여기서는 75 mm. | 거리가 멀수록 두 영상의 시차가 커서 깊이 정보가 정확해진다. |
| 스테레오-관성 리그 | stereo-inertial rig | 카메라 두 대를 일정한 간격으로 고정한 장치. | 같은 광원을 왼쪽·오른쪽 영상에서 따로 관측한다. |
| 연관 | association | 영상에서 검출한 밝은 점 하나를 지도에 있는 어느 광원인지 짝짓는 일. | 필터 예측 위치 근처의 검출을 광원에 연결한다. |
| 오연관 | wrong association | 영상의 밝은 점을 엉뚱한 광원에 짝짓는 것. 예: 빔 몸통 위의 약한 밝은 점을 광원 자체로 착각한다. | 높은 안개 발산의 직접 원인이다. |
| 게이트 | gate | 필터가 예측한 위치 주변의 허용 범위. 범위 밖의 검출은 버린다. | 틀린 검출을 막지만, 필터가 이미 틀리면 올바른 검출도 버린다. |
| 사전등록 | pre-registration | 결과를 보기 전에 가설, 판정 기준, 사용할 코드(해시)를 먼저 기록해 두고 그 기준대로 평가하는 방법. | 결과를 본 뒤 기준을 바꾸는 것을 막아 우연을 발견으로 착각하지 않게 한다. 기준에 못 미친 결과도 그대로 보고한다. |
| 발산 | divergence | 위치 RMSE가 0.5 m를 넘어 추정이 실패한 상태. | 실패 여부를 세는 기준이다. |
| 빔 몸통 | beam shaft | 광원에서 뻗어 나가는 빛줄기 전체. 광원 자체(코어)와 구분한다. | 영상 방향 관측의 대상이다. |
| 이득 | gain | 개선된 정도. 예: 빔을 더했을 때 자세 오차가 줄어든 정도. | 광원 2개, 중간 안개에서 1.9–6.6배가 자세 이득이다. |
| 동작 범위 | operating envelope | 결과가 성립하는 조건의 범위. | 서베이 정확도, 안개 밀도, 빔 밝기 등으로 정한다. |
| 난수 시드 | seed | 난수 생성의 초기값. 시드 30개는 잡음 조건을 달리한 30번의 반복이다. | 중앙값과 발산 횟수를 세는 단위이다. |
| 제곱평균제곱근 오차 | RMSE | 오차를 제곱해 평균한 뒤 제곱근을 취한 값. | 마지막 10 s 구간의 위치·자세 오차를 요약한다. |
| 편향 | bias | 잡음처럼 무작위로 흔들리지 않고 한쪽으로 치우치는 체계적 오차. | 안개로 광원 중심이 한쪽으로 이동하는 현상은 편향일 수 있다. 잡음을 키우는 것으로는 편향이 사라지지 않는다. |
| MEMS 센서 | MEMS unit | 미세 가공으로 만든 소형 자이로스코프·가속도계. 이 연구의 관성 잡음은 ADIS16448 계열 센서의 4시간 측정 기록을 쓴다. | 합성 IMU의 잡음 모델이다. |
| 위치·자세 오차 | pose error | 위치 오차와 자세(방향) 오차를 함께 가리키는 말. | 항법 성능의 지표이다. |

### A0b. 참고문헌 (3절 "what is new"의 선행 연구)

초록 본문에는 인용을 넣지 않는다(AMP 초록은 텍스트만). 아래는 3절의 선행 연구 진술이 근거로 삼은 문헌이다. 서지 정보는 Crossref(DOI)로 확인했다(2026-10-12). 읽은 범위는 열 "확인한 범위"에 적었다.

| # | 서지 | 3절에서 맡는 진술 | 확인한 범위 |
|---|---|---|---|
| [1] | Q. Liang, J. Lin, M. Liu, "Towards Robust Visible Light Positioning Under LED Shortage by Visual-inertial Fusion," 2019 International Conference on Indoor Positioning and Indoor Navigation (IPIN), Sep. 2019, pp. 1-8. DOI 10.1109/IPIN.2019.8911760 | 카메라와 관성 센서를 쓰는 가시광 측위는 확립되어 있으나 광원 점만 쓰고 변조로 식별한다. | 초록(Semantic Scholar) |
| [2] | Y. Zhang, X. Wang, P. Lei, S. Wang, Y. Yang, L. Sun, Y. Zhou, "Smart vector-inspired optical vision guiding method for autonomous underwater vehicle docking and formation," Optics Letters, vol. 47, no. 11, p. 2919, Jun. 2022. DOI 10.1364/OL.456544 | 산란으로 보이는 레이저 빔의 교점을 물속 도킹 자세 추정의 마커로 썼으며, 관성 융합은 초록에 없다. | 초록만. 본문 미확인(사용자 기관 접속 필요, 요청 중) |
| [3] | Z. Wang, X. Zhou, Y. Yang, Z. Hu, Q. Wei, C. Fan, Q. Zheng, Z. Wang, Z. Liao, "Robust Underwater Docking Visual Guidance and Positioning Method Based on a Cage-Type Dual-Layer Guiding Light Array," Sensors, vol. 25, no. 20, art. 6333, Oct. 2025. DOI 10.3390/s25206333 | LED 배열을 기하로 짝짓고 확장 칼만 필터 예측 자세의 마할라노비스 게이팅으로 재연관한다. 필터 예측에 의한 연관은 새롭지 않다. | 방법 절까지 읽음(공개 접근 PDF) |
| [4] | `[TBD — 확인 필요]` 접근등 위치로 착륙 시 항공기 위치를 추정한 연구 | 알려진 접근등을 점으로 사용한다. | 검색 요약만. 서지 미확정 |
| [5] | `[TBD — 확인 필요]` 터널·광산의 레이저 유도(산란광 촬영) | 3절에는 직접 인용하지 않았고 선행 점검 기록에만 있다. | 검색 요약만. 서지 미확정 |

[4]와 [5]는 서지가 확정되지 않아 제출 전 문헌 확인 목록에 남아 있다(`제출후_계획.md`의 선행 본문 확인 항목).

### A1. (보관: 기존 잡음 기준) 핵심 구조: 추정기 × 안개 단계 (H8, 규칙 R1, 시드 200–229, 광원 4개)

B0 = 관성만, B1 = 광원 점, B2 = 점 + 빔 방향. 관성만의 결과는 안개와 무관하므로 궤적마다 한 값이다. `high`의 B1·B2는 연구 설정(가정 점 잡음 1 px)이다.

| 궤적 | 안개 | B0 위치 / 자세 | B1 위치 / 자세 / 발산 | B2 위치 / 자세 / 발산 |
|---|---|---|---|---|
| T1 | clear 0 | 0.487 / 0.72 | 0.005 / 0.22 / 0 | 0.005 / 0.22 / 0 |
| T1 | low 0.01 | 0.487 / 0.72 | 0.012 / 0.54 / 0 | 0.012 / 0.53 / 0 |
| T1 | medium 0.04 | 0.487 / 0.72 | 0.022 / 0.91 / 1 | 0.015 / 0.64 / 1 |
| T1 | high 0.12 | 0.487 / 0.72 | 0.418 / 2.57 / 14 | 0.105 / 1.92 / 10 |
| T2 | clear 0 | 0.459 / 0.72 | 0.003 / 0.13 / 1 | 0.003 / 0.13 / 1 |
| T2 | low 0.01 | 0.459 / 0.72 | 0.011 / 0.30 / 1 | 0.011 / 0.30 / 1 |
| T2 | medium 0.04 | 0.459 / 0.72 | 0.017 / 0.58 / 0 | 0.013 / 0.42 / 1 |
| T2 | high 0.12 | 0.459 / 0.72 | 0.161 / 2.95 / 2 | 0.065 / 1.79 / 0 |
| T3 | clear 0 | 0.409 / 0.71 | 0.002 / 0.12 / 1 | 0.002 / 0.12 / 1 |
| T3 | low 0.01 | 0.409 / 0.71 | 0.009 / 0.37 / 1 | 0.009 / 0.37 / 1 |
| T3 | medium 0.04 | 0.409 / 0.71 | 0.015 / 0.50 / 0 | 0.013 / 0.42 / 0 |
| T3 | high 0.12 | 0.409 / 0.71 | 0.242 / 2.63 / 11 | 0.092 / 1.61 / 9 |
| T4 | clear 0 | 0.460 / 0.72 | 0.002 / 0.12 / 1 | 0.002 / 0.12 / 1 |
| T4 | low 0.01 | 0.460 / 0.72 | 0.005 / 0.16 / 0 | 0.005 / 0.15 / 0 |
| T4 | medium 0.04 | 0.460 / 0.72 | 0.014 / 0.57 / 1 | 0.011 / 0.44 / 2 |
| T4 | high 0.12 | 0.460 / 0.72 | 2.359 / 2.47 / 20 | 1.308 / 1.13 / 18 |

### A2. (보관: 기존 잡음 기준) 광원 수와 빔 이득 (H8, 중간 안개 0.04, 규칙 R1)

| 궤적 | 조건 | 켠 광원 | B1 위치 / 자세 | B2 위치 / 자세 | B2/B1 자세비 |
|---|---|---|---|---|---|
| T1 | medium_repeat2 | 4개 | 0.022 / 0.91 | 0.015 / 0.64 | 0.70 |
| T1 | medium_pair_wide | 2개 (광원 1·4) | 0.019 / 0.64 | 0.025 / 0.25 | 0.39 |
| T1 | medium_pair_narrow | 2개 (광원 1·2) | 0.023 / 0.84 | 0.007 / 0.33 | 0.39 |
| T2 | medium_repeat2 | 4개 | 0.017 / 0.58 | 0.013 / 0.42 | 0.73 |
| T2 | medium_pair_wide | 2개 (광원 1·4) | 0.032 / 0.69 | 0.035 / 0.12 | 0.18 |
| T2 | medium_pair_narrow | 2개 (광원 1·2) | 0.065 / 2.12 | 0.016 / 0.60 | 0.29 |
| T3 | medium_repeat2 | 4개 | 0.015 / 0.50 | 0.013 / 0.42 | 0.84 |
| T3 | medium_pair_wide | 2개 (광원 1·4) | 0.070 / 2.21 | 0.031 / 0.65 | 0.29 |
| T3 | medium_pair_narrow | 2개 (광원 1·2) | 0.082 / 2.52 | 0.007 / 0.25 | 0.10 |
| T4 | medium_repeat2 | 4개 | 0.014 / 0.57 | 0.011 / 0.44 | 0.77 |
| T4 | medium_pair_wide | 2개 (광원 1·4) | 0.023 / 0.79 | 0.021 / 0.33 | 0.42 |
| T4 | medium_pair_narrow | 2개 (광원 1·2) | 0.048 / 1.67 | 0.009 / 0.32 | 0.19 |

2개 쌍의 점+빔 자세가 4개보다 낮은 칸은 8칸 중 6칸이다. 원인은 광원 수가 아니라 4개 장면의 빔 검출 간섭으로 추정한다(진단 A8 참고).

### A3. (보관: 기존 잡음 기준) 서베이·보정 오차 민감도 (H9, 시드 300–329, T1·T4)

"유지" = (a) medium 4광원 B1 위치 ≤ 0.25 × B0, (b) pair_narrow B2/B1 자세 ≤ 0.5, (c) 발산 ≤ 3/30. 각 칸은 "abc 플래그 : ra, rb, 최대 발산".

| factor | level | T1 (a,b,c : ra, rb, div) | T4 (a,b,c : ra, rb, div) | holds |
|---|---|---|---|---|
| src_pos | 0.005 | 111 : 0.059, 0.466, 0 | 111 : 0.055, 0.247, 3 | yes |
| src_pos | 0.01 | 111 : 0.122, 0.478, 3 | 110 : 0.111, 0.321, 6 | NO |
| src_pos | 0.02 | 111 : 0.195, 0.471, 3 | 110 : 0.246, 0.375, 8 | NO |
| src_pos | 0.05 | 011 : 0.331, 0.233, 3 | 010 : 0.341, 0.208, 7 | NO |
| src_axis | 0.5 | 111 : 0.052, 0.487, 0 | 111 : 0.031, 0.209, 1 | yes |
| src_axis | 1.0 | 101 : 0.052, 0.653, 0 | 111 : 0.031, 0.300, 1 | NO |
| src_axis | 2.0 | 101 : 0.052, 1.187, 0 | 101 : 0.031, 0.635, 2 | NO |
| src_axis | 5.0 | 101 : 0.052, 1.986, 0 | 101 : 0.031, 1.139, 2 | NO |
| baseline | 0.01 | 111 : 0.051, 0.287, 0 | 111 : 0.032, 0.185, 1 | yes |
| baseline | 0.02 | 111 : 0.051, 0.224, 0 | 111 : 0.033, 0.168, 1 | yes |
| baseline | 0.05 | 111 : 0.050, 0.147, 0 | 111 : 0.033, 0.125, 1 | yes |
| baseline | 0.1 | 111 : 0.060, 0.046, 1 | 111 : 0.035, 0.092, 1 | yes |
| focal | 0.01 | 111 : 0.041, 0.379, 0 | 111 : 0.046, 0.187, 0 | yes |
| focal | 0.02 | 111 : 0.051, 0.397, 0 | 111 : 0.073, 0.179, 1 | yes |
| focal | 0.05 | 101 : 0.129, 0.777, 0 | 110 : 0.171, 0.283, 4 | NO |
| rect_v | 1.0 | 111 : 0.053, 0.417, 0 | 111 : 0.030, 0.198, 1 | yes |
| rect_v | 2.0 | 111 : 0.052, 0.422, 1 | 111 : 0.033, 0.191, 1 | yes |
| rect_v | 5.0 | 111 : 0.077, 0.285, 1 | 110 : 0.032, 0.240, 4 | NO |
| rect_v | 25.0 | 111 : 0.040, 0.317, 0 | 111 : 0.032, 0.217, 1 | yes |
| rect_s | 0.005 | 111 : 0.056, 0.241, 0 | 111 : 0.028, 0.241, 1 | yes |
| rect_s | 0.01 | 111 : 0.061, 0.097, 0 | 111 : 0.029, 0.282, 1 | yes |
| rect_s | 0.027 | 111 : 0.081, 0.048, 1 | 111 : 0.046, 0.333, 1 | yes |

### A4. (보관: 기존 잡음 기준) 안개 × 빔 밝기 격자 (H10, T4, 시드 400–429)

| fog | intensity | run | B1 pos/att | B2 pos/att | att ratio B2/B1 | div B1/B2 | usable B1/B2 |
|---|---|---|---|---|---|---|---|
| 0.01 | 500 | env_f010_i0500 | 0.004 / 0.07 | 0.004 / 0.07 | 1.033 | 0/0 | 1/1 |
| 0.01 | 1500 | low_all4 | 0.005 / 0.16 | 0.005 / 0.16 | 1.013 | 0/0 | 1/1 |
| 0.01 | 4500 | env_f010_i4500 | 0.007 / 0.30 | 0.007 / 0.29 | 0.995 | 0/0 | 1/1 |
| 0.02 | 500 | env_f020_i0500 | 0.006 / 0.19 | 0.006 / 0.19 | 0.995 | 0/0 | 1/1 |
| 0.02 | 1500 | env_f020_i1500 | 0.009 / 0.39 | 0.010 / 0.40 | 1.025 | 0/0 | 1/1 |
| 0.02 | 4500 | env_f020_i4500 | 0.058 / 2.07 | 0.012 / 0.59 | 0.283 | 12/14 | 0/0 |
| 0.04 | 500 | env_f040_i0500 | 0.007 / 0.28 | 0.008 / 0.31 | 1.113 | 0/0 | 1/1 |
| 0.04 | 1500 | medium_repeat2 | 0.015 / 0.59 | 0.011 / 0.44 | 0.740 | 1/0 | 1/1 |
| 0.04 | 4500 | env_f040_i4500 | 1.586 / 2.63 | 0.354 / 1.05 | 0.398 | 17/15 | 0/0 |
| 0.08 | 500 | env_f080_i0500 | 0.011 / 0.50 | 0.011 / 0.45 | 0.913 | 0/0 | 1/1 |
| 0.08 | 1500 | env_f080_i1500 | 1.624 / 2.84 | 0.012 / 0.58 | 0.205 | 17/13 | 0/0 |
| 0.08 | 4500 | env_f080_i4500 | 0.022 / 0.82 | 0.011 / 0.44 | 0.533 | 7/5 | 0/0 |
| 0.12 | 500 | env_f120_i0500 | 0.015 / 0.58 | 0.010 / 0.44 | 0.758 | 1/0 | 1/1 |
| 0.12 | 1500 | high_all4 | 1.523 / 2.64 | 0.356 / 1.07 | 0.404 | 17/15 | 0/0 |
| 0.12 | 4500 | env_f120_i4500 | 0.031 / 1.09 | 0.013 / 0.51 | 0.465 | 6/5 | 0/0 |
| 0.25 | 1500 | env_f0250_i1500 | 0.023 / 0.88 | 0.011 / 0.43 | 0.493 | 7/5 | 0/0 |
| 0.25 | 4500 | env_f0250_i4500 | 0.039 / 1.66 | 0.017 / 0.76 | 0.459 | 0/0 | 1/1 |
| 0.5 | 1500 | env_f0500_i1500 | 0.738 / 1.57 | 1.869 / 1.43 | 0.910 | 16/20 | 0/0 |
| 0.5 | 4500 | env_f0500_i4500 | 0.419 / 2.43 | 0.060 / 0.73 | 0.300 | 14/6 | 0/0 |
| 1.0 | 1500 | env_f1000_i1500 | 0.189 / 1.86 | 0.241 / 0.87 | 0.469 | 10/10 | 0/0 |
| 1.0 | 4500 | env_f1000_i4500 | 0.208 / 1.71 | 0.886 / 0.83 | 0.482 | 11/24 | 0/0 |

질감 측정(광원 끈 T4 렌더, 체커보드 바닥 위 코너 추적):

| run | fog | corners_f100 | corners_f300 | tracks_started | median_survival_frames | mean_survival_frames | frac_alive_at_399 | mean_gray | gray_std |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gate0 | 0.000000 | 140 | 265 | 140 | 121.500000 | 142.071429 | 0.314286 | 15.326472 | 15.769318 |
| medium_off | 0.040000 | 141 | 270 | 141 | 120.000000 | 137.673759 | 0.297872 | 15.236787 | 15.673469 |
| envoff_f0250 | 0.250000 | 142 | 273 | 142 | 122.000000 | 142.126761 | 0.309859 | 14.844148 | 15.228036 |
| envoff_f0500 | 0.500000 | 144 | 267 | 144 | 122.500000 | 142.680556 | 0.305556 | 14.406152 | 14.701751 |
| envoff_f1000 | 1.000000 | 140 | 272 | 140 | 120.500000 | 137.007143 | 0.292857 | 13.614248 | 13.692111 |

### A5. (보관: 기존 잡음 기준) 빔 기하 연관 규칙 R3 (H11, T4, 시드 500–529)

| cell | div B1/B2 R1 | div B1/B2 R3a | div B1/B2 R3b | usable R1 / R3a / R3b | att B1/B2 R3b |
|---|---|---|---|---|---|
| env_f020_i4500 | 14/17 | 5/5 | 5/5 | 0 / 0 / 0 | 0.61/0.43 |
| env_f040_i4500 | 20/15 | 11/5 | 11/5 | 0 / 0 / 0 | 0.81/0.48 |
| env_f080_i1500 | 18/16 | 8/3 | 8/3 | 0 / 0 / 0 | 0.67/0.46 |
| env_f080_i4500 | 14/13 | 0/1 | 0/1 | 0 / 1 / 1 | 0.84/0.43 |
| high_all4 | 20/15 | 11/5 | 11/5 | 0 / 0 / 0 | 0.81/0.48 |
| env_f120_i4500 | 9/8 | 5/3 | 5/3 | 0 / 0 / 0 | 1.05/0.52 |
| env_f0250_i1500 | 14/15 | 0/1 | 0/1 | 0 / 1 / 1 | 0.84/0.43 |

### A6. (보관: 기존 잡음 기준) 서베이 오차를 필터 불확실성으로 다루기 (H12, 시드 600–629, T1·T4)

F0 = 서베이를 정확하다고 가정, F1 = consider, F2 = 지도 상태 추정, F3 = 지도 상태 추정 + 일반 사전값 2 cm·2°. 칸의 숫자는 "플래그 abc B2/B1 자세비, 최대 발산"이다.

| factor | level | F0 | F1 | F2 | F3 |
|---|---|---|---|---|---|
| none | 0.0 | yes T1 111 0.41,1 / T4 111 0.21,3 | NO T1 101 0.64,0 / T4 111 0.50,1 | NO T1 101 0.51,0 / T4 111 0.47,1 | NO T1 011 0.43,0 / T4 101 0.74,0 |
| src_pos | 0.01 | NO T1 101 0.54,2 / T4 110 0.35,5 | NO T1 101 0.57,1 / T4 111 0.27,2 | yes T1 111 0.28,0 / T4 111 0.35,1 | NO T1 001 0.53,0 / T4 101 0.73,0 |
| src_pos | 0.02 | NO T1 111 0.47,3 / T4 110 0.44,7 | yes T1 111 0.46,3 / T4 111 0.26,1 | NO T1 011 0.20,0 / T4 111 0.44,0 | NO T1 011 0.45,0 / T4 101 0.82,0 |
| src_pos | 0.05 | NO T1 111 0.27,2 / T4 010 0.31,10 | yes T1 111 0.30,0 / T4 111 0.29,0 | yes T1 111 0.23,0 / T4 111 0.33,0 | NO T1 011 0.46,0 / T4 101 0.67,0 |
| src_axis | 1.0 | NO T1 101 0.68,1 / T4 111 0.33,3 | NO T1 101 0.85,0 / T4 101 0.83,1 | NO T1 101 0.60,0 / T4 101 0.74,1 | NO T1 011 0.44,0 / T4 101 0.79,0 |
| src_axis | 2.0 | NO T1 101 1.31,1 / T4 101 0.60,3 | NO T1 101 0.94,1 / T4 101 0.89,1 | NO T1 101 0.66,0 / T4 101 0.92,1 | NO T1 011 0.46,0 / T4 101 0.90,0 |
| src_axis | 5.0 | NO T1 101 1.80,1 / T4 101 1.02,3 | NO T1 101 1.06,1 / T4 101 0.93,1 | NO T1 101 0.64,0 / T4 101 0.95,1 | NO T1 001 0.56,0 / T4 101 1.13,0 |

### A7. (보관: 기존 잡음 기준) 코어 중심 편향 (H13, T1, 시드 700–729)

| offset px | M0 | M1 |
|---|---|---|
| 0 | yes 111 0.40 | yes 111 0.47 |
| 1 | NO 101 0.75; 101 0.60 | NO 101 0.86; 111 0.43 |
| 2 | NO 101 1.09; 101 0.83 | NO 101 0.78; 111 0.41 |
| 3 | NO 101 1.37; 101 1.07 | NO 101 0.78; 111 0.43 |
| 5 | NO 101 1.85; 101 1.42 | NO 101 0.78; 111 0.46 |

### A7b. (보관: 기존 잡음 기준) 가정 점 잡음 σ_px (H15, 시드 900–929, T1–T4)

높은 안개의 발산한 시드 수(σ 1 / 2 / 3 px):

| trajectory | B1 | B2 |
|---|---|---|
| T1 | 13 / 1 / 0 | 11 / 0 / 0 |
| T2 | 0 / 0 / 0 | 0 / 0 / 0 |
| T3 | 7 / 2 / 1 | 7 / 4 / 0 |
| T4 | 17 / 5 / 0 | 18 / 4 / 0 |

위치 중앙값 [m] / 자세 중앙값 [°] (σ 1 px, σ 3 px):

| trajectory | run | est | sigma 1 | sigma 3 |
|---|---|---|---|---|
| T1 | low_all4 | B1 | 0.012 / 0.538 | 0.012 / 0.519 |
| T1 | low_all4 | B2 | 0.012 / 0.534 | 0.011 / 0.485 |
| T1 | medium_repeat2 | B1 | 0.022 / 0.893 | 0.025 / 1.014 |
| T1 | medium_repeat2 | B2 | 0.015 / 0.637 | 0.012 / 0.425 |
| T1 | medium_pair_narrow | B1 | 0.023 / 0.871 | 0.016 / 0.554 |
| T1 | medium_pair_narrow | B2 | 0.007 / 0.340 | 0.007 / 0.261 |
| T1 | high_all4 | B1 | 0.253 / 2.724 | 0.044 / 1.564 |
| T1 | high_all4 | B2 | 0.282 / 2.135 | 0.024 / 0.767 |
| T2 | low_all4 | B1 | 0.011 / 0.302 | 0.010 / 0.264 |
| T2 | low_all4 | B2 | 0.011 / 0.301 | 0.010 / 0.267 |
| T2 | medium_repeat2 | B1 | 0.018 / 0.586 | 0.016 / 0.617 |
| T2 | medium_repeat2 | B2 | 0.014 / 0.422 | 0.011 / 0.443 |
| T2 | medium_pair_narrow | B1 | 0.068 / 2.219 | 0.037 / 1.227 |
| T2 | medium_pair_narrow | B2 | 0.016 / 0.626 | 0.014 / 0.524 |
| T2 | high_all4 | B1 | 0.165 / 2.857 | 0.030 / 1.187 |
| T2 | high_all4 | B2 | 0.068 / 1.868 | 0.026 / 0.993 |
| T3 | low_all4 | B1 | 0.009 / 0.369 | 0.009 / 0.371 |
| T3 | low_all4 | B2 | 0.009 / 0.369 | 0.009 / 0.371 |
| T3 | medium_repeat2 | B1 | 0.015 / 0.488 | 0.023 / 0.923 |
| T3 | medium_repeat2 | B2 | 0.013 / 0.410 | 0.014 / 0.664 |
| T3 | medium_pair_narrow | B1 | 0.080 / 2.455 | 0.052 / 1.580 |
| T3 | medium_pair_narrow | B2 | 0.007 / 0.246 | 0.013 / 0.343 |
| T3 | high_all4 | B1 | 0.124 / 2.463 | 0.034 / 1.403 |
| T3 | high_all4 | B2 | 0.098 / 2.016 | 0.024 / 1.094 |
| T4 | low_all4 | B1 | 0.005 / 0.154 | 0.005 / 0.120 |
| T4 | low_all4 | B2 | 0.005 / 0.155 | 0.005 / 0.122 |
| T4 | medium_repeat2 | B1 | 0.015 / 0.588 | 0.008 / 0.396 |
| T4 | medium_repeat2 | B2 | 0.011 / 0.431 | 0.008 / 0.326 |
| T4 | medium_pair_narrow | B1 | 0.048 / 1.679 | 0.028 / 0.977 |
| T4 | medium_pair_narrow | B2 | 0.009 / 0.337 | 0.007 / 0.251 |
| T4 | high_all4 | B1 | 1.306 / 2.142 | 0.016 / 0.801 |
| T4 | high_all4 | B2 | 1.305 / 1.985 | 0.012 / 0.611 |

### A8. (보관: 기존 잡음 기준) 사후 진단 (사전등록 아님)

높은 안개 실패의 원인(`results_posthoc/highfog_diag.md`):

#### A. Detection level (T4)
| run | core detected | median center offset px | p95 offset px | fragmented cores | wrong-peak cores | mean peak of true core |
|---|---|---|---|---|---|---|
| medium_repeat2 | 100 % | 1.12 | 3.71 | 31.1 % | 0.8 % | 136 |
| high_all4 | 100 % | 2.30 | 6.99 | 37.8 % | 28.9 % | 149 |

#### B. Estimator timeline (T4, high_all4, rule R1, seeds 200-229)

##### B1: divergent 20 of 30
| group | n | accepted point updates per frame, frames 0-19 | wrong-associated updates in frames 0-19 | attitude error at frame 20 [deg] | attitude error at frame 100 [deg] | first frame with position error > 0.5 m | accepted per frame after that | accepted per frame, frames 200-399 |
|---|---|---|---|---|---|---|---|---|
| divergent | 20 | 5.62 | 49.50 | 2.70 | 2.79 | 207.00 | 0.02 | 0.02 |
| not divergent | 10 | 5.47 | 0.00 | 0.94 | 0.94 | n/a | n/a | 5.00 |

##### B2: divergent 18 of 30
| group | n | accepted point updates per frame, frames 0-19 | wrong-associated updates in frames 0-19 | attitude error at frame 20 [deg] | attitude error at frame 100 [deg] | first frame with position error > 0.5 m | accepted per frame after that | accepted per frame, frames 200-399 |
|---|---|---|---|---|---|---|---|---|
| divergent | 18 | 5.67 | 50.50 | 2.41 | 2.58 | 207.00 | 0.02 | 0.03 |
| not divergent | 12 | 5.38 | 0.00 | 0.68 | 0.72 | n/a | n/a | 5.00 |
#### A2. How often the strongest nearby blob outshines the true core (R1 would discard the true core if that blob is inside the gate)
| run | true core is not the strongest blob within 40 px | a blob within 40 px has >= 2x the true core peak | median peak ratio (strongest nearby / true core), those cases |
|---|---|---|---|
| medium_repeat2 | 0.8 % | 0.0 % | 1.03 |
| high_all4 | 28.9 % | 0.0 % | 1.15 |
#### C. Counterfactual: only the true core blobs are given to the filter (association is trivially correct; fog center bias and core shape remain). T4, high_all4, R1, seeds 200-229
| estimator | detections given | divergent of 30 | median position RMSE [m] | median attitude RMSE [deg] |
|---|---|---|---|---|
| B1 | all blobs (as in the study) | 20 | 2.359 | 2.465 |
| B1 | true core blobs only | 11 | 0.020 | 0.767 |
| B2 | all blobs (as in the study) | 18 | 1.308 | 1.125 |
| B2 | true core blobs only | 6 | 0.012 | 0.499 |
#### D. Counterfactual 2: true core blobs only, and the filter measurement noise for points raised from 1.0 px. T4, high_all4, R1, seeds 200-229
| estimator | assumed point noise [px] | divergent of 30 | median position RMSE [m] | median attitude RMSE [deg] |
|---|---|---|---|---|
| B1 | 1 | 11 | 0.020 | 0.767 |
| B1 | 2 | 0 | 0.014 | 0.877 |
| B1 | 3 | 0 | 0.015 | 0.800 |
| B1 | 5 | 0 | 0.015 | 0.675 |
| B2 | 1 | 6 | 0.012 | 0.499 |
| B2 | 2 | 0 | 0.010 | 0.690 |
| B2 | 3 | 0 | 0.011 | 0.611 |
| B2 | 5 | 0 | 0.010 | 0.462 |
#### E. Counterfactual 3: all blobs as in the study (association errors possible), only the assumed point noise changed. T4, high_all4, R1, seeds 200-229
| estimator | assumed point noise [px] | divergent of 30 | median position RMSE [m] | median attitude RMSE [deg] |
|---|---|---|---|---|
| B1 | 1 | 20 | 2.359 | 2.465 |
| B1 | 2 | 11 | 0.014 | 0.895 |
| B1 | 3 | 0 | 0.016 | 0.815 |
| B1 | 5 | 0 | 0.015 | 0.677 |
| B2 | 1 | 18 | 1.308 | 1.125 |
| B2 | 2 | 11 | 0.011 | 0.708 |
| B2 | 3 | 0 | 0.012 | 0.628 |
| B2 | 5 | 0 | 0.011 | 0.465 |

가정 점 잡음 대조(새 시드 800–829, 비사전등록, 광원 4개, R1):

| traj | run | est | sigma_px | divergent of 30 | median pos RMSE [m] | median att RMSE [deg] |
|---|---|---|---|---|---|---|
| T1 | high_all4 | B1 | 1 | 17 | 0.757 | 2.758 |
| T1 | high_all4 | B1 | 3 | 0 | 0.045 | 1.574 |
| T1 | high_all4 | B2 | 1 | 15 | 0.472 | 2.182 |
| T1 | high_all4 | B2 | 3 | 0 | 0.024 | 0.773 |
| T1 | medium_repeat2 | B1 | 1 | 0 | 0.022 | 0.894 |
| T1 | medium_repeat2 | B1 | 3 | 0 | 0.025 | 1.010 |
| T1 | medium_repeat2 | B2 | 1 | 0 | 0.015 | 0.655 |
| T1 | medium_repeat2 | B2 | 3 | 0 | 0.011 | 0.423 |
| T2 | high_all4 | B1 | 1 | 1 | 0.146 | 2.868 |
| T2 | high_all4 | B1 | 3 | 0 | 0.030 | 1.190 |
| T2 | high_all4 | B2 | 1 | 0 | 0.060 | 1.858 |
| T2 | high_all4 | B2 | 3 | 0 | 0.026 | 0.995 |
| T2 | medium_repeat2 | B1 | 1 | 0 | 0.018 | 0.582 |
| T2 | medium_repeat2 | B1 | 3 | 0 | 0.016 | 0.616 |
| T2 | medium_repeat2 | B2 | 1 | 0 | 0.013 | 0.431 |
| T2 | medium_repeat2 | B2 | 3 | 0 | 0.011 | 0.443 |
| T3 | high_all4 | B1 | 1 | 11 | 0.124 | 2.345 |
| T3 | high_all4 | B1 | 3 | 0 | 0.034 | 1.403 |
| T3 | high_all4 | B2 | 1 | 10 | 0.136 | 1.728 |
| T3 | high_all4 | B2 | 3 | 0 | 0.024 | 1.106 |
| T3 | medium_repeat2 | B1 | 1 | 0 | 0.014 | 0.475 |
| T3 | medium_repeat2 | B1 | 3 | 0 | 0.023 | 0.917 |
| T3 | medium_repeat2 | B2 | 1 | 0 | 0.013 | 0.430 |
| T3 | medium_repeat2 | B2 | 3 | 0 | 0.014 | 0.663 |
| T4 | high_all4 | B1 | 1 | 21 | 2.299 | 2.514 |
| T4 | high_all4 | B1 | 3 | 0 | 0.016 | 0.812 |
| T4 | high_all4 | B2 | 1 | 14 | 0.019 | 1.028 |
| T4 | high_all4 | B2 | 3 | 0 | 0.012 | 0.626 |
| T4 | medium_repeat2 | B1 | 1 | 0 | 0.015 | 0.584 |
| T4 | medium_repeat2 | B1 | 3 | 0 | 0.008 | 0.403 |
| T4 | medium_repeat2 | B2 | 1 | 0 | 0.010 | 0.433 |
| T4 | medium_repeat2 | B2 | 3 | 0 | 0.008 | 0.330 |

빔 사용 진단(`results_posthoc/beam_usage.txt`, 광원 4개 장면): src_04의 검출 빔 각도가 T2–T4에서 모델과 중앙값 76–97° 어긋나고, src_03 빔은 투영 길이 15 px 이상인 비율이 1–25 %이다. 파일 원문을 참고한다.

### A9. 실측 잡음 + 맞춘 Q: 핵심 주장 재확인과 σ_px 스윕 (H15R, 시드 200–229 / 900–929)

근거 파일: `experiments/h6_sim_estimator/results_h15r/h15r_summary.md`


##### HR-0 premise: inertial-only position median >= 1.5 m on all 4 trajectories with the old Q
- B0 old Q: [2.022, 2.077, 2.124, 2.026] -> REPLICATED

##### inertial-only (B0) old Q vs matched Q: position [m] / attitude [deg]
- T1: old 2.022 / 0.968; matched 1.950 / 0.927
- T2: old 2.077 / 0.965; matched 1.969 / 0.924
- T3: old 2.124 / 0.977; matched 1.880 / 0.931
- T4: old 2.026 / 0.983; matched 2.012 / 0.944

##### HR-1 position bound with matched Q: B1/B0 position ratio <= 0.25 in at least 11 of 12 cells (clear, low, medium_repeat2 x 4 trajectories)
- T1 clear_all4: B0 1.950, B1 0.0055, ratio 0.0028 -> PASS
- T1 low_all4: B0 1.950, B1 0.0121, ratio 0.0062 -> PASS
- T1 medium_repeat2: B0 1.950, B1 0.0232, ratio 0.0119 -> PASS
- T2 clear_all4: B0 1.969, B1 0.0034, ratio 0.0017 -> PASS
- T2 low_all4: B0 1.969, B1 0.0100, ratio 0.0051 -> PASS
- T2 medium_repeat2: B0 1.969, B1 0.0161, ratio 0.0082 -> PASS
- T3 clear_all4: B0 1.880, B1 0.0033, ratio 0.0018 -> PASS
- T3 low_all4: B0 1.880, B1 0.0121, ratio 0.0065 -> PASS
- T3 medium_repeat2: B0 1.880, B1 0.0194, ratio 0.0103 -> PASS
- T4 clear_all4: B0 2.012, B1 0.0025, ratio 0.0012 -> PASS
- T4 low_all4: B0 2.012, B1 0.0072, ratio 0.0036 -> PASS
- T4 medium_repeat2: B0 2.012, B1 0.0113, ratio 0.0056 -> PASS
- cells passed 12/12 -> SUPPORTED

##### HR-2 beam gain with matched Q (medium_pair_wide, medium_pair_narrow x 4 trajectories): (a) att B2/B1 <= 0.5 in >= 4 of 8; (b) pos B2/B1 <= 1.5 in >= 7 of 8
- T1 medium_pair_wide: att B1 0.661 B2 0.273 (ratio 0.413); pos B1 0.0203 B2 0.0236 (ratio 1.163)
- T1 medium_pair_narrow: att B1 0.898 B2 0.467 (ratio 0.520); pos B1 0.0231 B2 0.0090 (ratio 0.390)
- T2 medium_pair_wide: att B1 0.699 B2 0.178 (ratio 0.255); pos B1 0.0308 B2 0.0346 (ratio 1.125)
- T2 medium_pair_narrow: att B1 2.114 B2 0.865 (ratio 0.409); pos B1 0.0646 B2 0.0235 (ratio 0.364)
- T3 medium_pair_wide: att B1 1.818 B2 0.652 (ratio 0.358); pos B1 0.0600 B2 0.0340 (ratio 0.567)
- T3 medium_pair_narrow: att B1 2.551 B2 0.386 (ratio 0.151); pos B1 0.0828 B2 0.0112 (ratio 0.135)
- T4 medium_pair_wide: att B1 0.750 B2 0.286 (ratio 0.381); pos B1 0.0215 B2 0.0224 (ratio 1.043)
- T4 medium_pair_narrow: att B1 1.878 B2 0.453 (ratio 0.241); pos B1 0.0521 B2 0.0113 (ratio 0.218)
- (a) 7/8 -> SUPPORTED; (b) 8/8 -> SUPPORTED

##### HR-3 association rule with matched Q: R1 divergent <= 2/30 in at least 30 of 32 medium cells; R0 divergent total >= 16
- R1 cells with <= 2/30: 32/32 (max 1) -> SUPPORTED; R0 divergent total 78 -> problem replicates

##### HR-4 matched Q does not degrade: matched/old median ratio <= 1.1 in at least 10 of 12 cells (B1 in clear, low, medium_repeat2 x 4 trajectories), for position and for attitude
- position: 10/12 (ratio 0.55-1.12); attitude: 9/12 (ratio 0.83-1.21) -> NOT SUPPORTED

##### descriptive: medians matched Q [pos m / att deg]
- T1 clear_all4 B1: old 0.0063 / 0.247; matched 0.0055 / 0.222
- T1 low_all4 B1: old 0.0124 / 0.557; matched 0.0121 / 0.535
- T1 medium_repeat2 B1: old 0.0225 / 0.926; matched 0.0232 / 0.943
- T1 medium_repeat2 B2: old 0.0156 / 0.679; matched 0.0157 / 0.689
- T1 medium_pair_narrow B1: old 0.0237 / 1.002; matched 0.0231 / 0.898
- T1 medium_pair_narrow B2: old 0.0087 / 0.356; matched 0.0090 / 0.467
- T2 clear_all4 B1: old 0.0058 / 0.174; matched 0.0034 / 0.153
- T2 low_all4 B1: old 0.0122 / 0.315; matched 0.0100 / 0.279
- T2 medium_repeat2 B1: old 0.0177 / 0.606; matched 0.0161 / 0.536
- T2 medium_repeat2 B2: old 0.0138 / 0.454; matched 0.0137 / 0.443
- T2 medium_pair_narrow B1: old 0.0664 / 2.106; matched 0.0646 / 2.114
- T2 medium_pair_narrow B2: old 0.0172 / 0.618; matched 0.0235 / 0.865
- T3 clear_all4 B1: old 0.0054 / 0.166; matched 0.0033 / 0.147
- T3 low_all4 B1: old 0.0110 / 0.375; matched 0.0121 / 0.429
- T3 medium_repeat2 B1: old 0.0174 / 0.547; matched 0.0194 / 0.662
- T3 medium_repeat2 B2: old 0.0161 / 0.459; matched 0.0168 / 0.530
- T3 medium_pair_narrow B1: old 0.0851 / 2.581; matched 0.0828 / 2.551
- T3 medium_pair_narrow B2: old 0.0100 / 0.265; matched 0.0112 / 0.386
- T4 clear_all4 B1: old 0.0045 / 0.166; matched 0.0025 / 0.138
- T4 low_all4 B1: old 0.0069 / 0.194; matched 0.0072 / 0.228
- T4 medium_repeat2 B1: old 0.0150 / 0.577; matched 0.0113 / 0.482
- T4 medium_repeat2 B2: old 0.0114 / 0.450; matched 0.0088 / 0.382
- T4 medium_pair_narrow B1: old 0.0447 / 1.554; matched 0.0521 / 1.878
- T4 medium_pair_narrow B2: old 0.0097 / 0.333; matched 0.0113 / 0.453


# H15R part B: sigma_px sweep under measured noise with matched Q (seeds 900-929)

##### HRB-0 premise: sigma 1 px high-fog cells with > 3/30 divergent: 6/8 -> REPLICATED (needs >= 6)

##### divergent seeds in high fog (sigma 1 / 2 / 3 px)
| trajectory | B1 | B2 |
|---|---|---|
| T1 | 4 / 0 / 0 | 10 / 0 / 0 |
| T2 | 0 / 0 / 0 | 0 / 0 / 0 |
| T3 | 8 / 2 / 0 | 4 / 3 / 0 |
| T4 | 13 / 4 / 0 | 14 / 3 / 0 |

##### HRB-1 sigma 3 px, high-fog divergent <= 3/30 in all 8 cells: max 0 -> SUPPORTED

##### HRB-2a low/medium 16 cells: position sigma3/sigma1 <= 1.5 and divergent <= 3/30: 16/16 (position ratio 0.59-1.28) -> SUPPORTED
##### HRB-2b attitude sigma3/sigma1 <= 1.1 in >= 14 of 16 cells: 13/16 (ratio 0.66-1.44) -> NOT SUPPORTED
   cells above 1.1: [('T2', 'medium_repeat2', 'B1', 1.16), ('T3', 'medium_repeat2', 'B1', 1.44), ('T3', 'medium_repeat2', 'B2', 1.29)]
##### HRB-3 fog-matched setting F meets HRB-1 (by construction for low/medium): SUPPORTED
##### HRB-4 medium_pair_narrow B2/B1 attitude ratio <= 0.5 under sigma 3 px in >= 3 of 4 trajectories: sigma1 [0.59, 0.43, 0.16, 0.22]; sigma3 [1.08, 0.62, 0.33, 0.32] -> NOT SUPPORTED

##### sigma 2 px (descriptive)
- max divergent in high fog at 2 px: 4/30

##### medians (position m / attitude deg), sigma 1 px and sigma 3 px, matched Q
| trajectory | run | est | sigma 1 | sigma 3 |
|---|---|---|---|---|
| T1 | low_all4 | B1 | 0.012 / 0.546 | 0.012 / 0.546 |
| T1 | low_all4 | B2 | 0.012 / 0.542 | 0.011 / 0.508 |
| T1 | medium_repeat2 | B1 | 0.023 / 0.953 | 0.024 / 1.046 |
| T1 | medium_repeat2 | B2 | 0.016 / 0.679 | 0.009 / 0.451 |
| T1 | medium_pair_narrow | B1 | 0.020 / 0.787 | 0.011 / 0.366 |
| T1 | medium_pair_narrow | B2 | 0.009 / 0.465 | 0.008 / 0.397 |
| T1 | high_all4 | B1 | 0.068 / 2.699 | 0.041 / 1.631 |
| T1 | high_all4 | B2 | 0.323 / 2.071 | 0.020 / 0.822 |
| T2 | low_all4 | B1 | 0.011 / 0.282 | 0.010 / 0.268 |
| T2 | low_all4 | B2 | 0.011 / 0.287 | 0.011 / 0.266 |
| T2 | medium_repeat2 | B1 | 0.017 / 0.540 | 0.014 / 0.625 |
| T2 | medium_repeat2 | B2 | 0.014 / 0.439 | 0.009 / 0.456 |
| T2 | medium_pair_narrow | B1 | 0.064 / 2.080 | 0.035 / 1.146 |
| T2 | medium_pair_narrow | B2 | 0.024 / 0.884 | 0.020 / 0.715 |
| T2 | high_all4 | B1 | 0.103 / 2.551 | 0.026 / 1.225 |
| T2 | high_all4 | B2 | 0.075 / 2.120 | 0.023 / 1.036 |
| T3 | low_all4 | B1 | 0.012 / 0.441 | 0.011 / 0.409 |
| T3 | low_all4 | B2 | 0.012 / 0.441 | 0.011 / 0.410 |
| T3 | medium_repeat2 | B1 | 0.020 / 0.668 | 0.026 / 0.962 |
| T3 | medium_repeat2 | B2 | 0.017 / 0.529 | 0.016 / 0.685 |
| T3 | medium_pair_narrow | B1 | 0.080 / 2.449 | 0.051 / 1.499 |
| T3 | medium_pair_narrow | B2 | 0.012 / 0.387 | 0.016 / 0.491 |
| T3 | high_all4 | B1 | 0.132 / 2.598 | 0.037 / 1.435 |
| T3 | high_all4 | B2 | 0.087 / 2.271 | 0.026 / 1.129 |
| T4 | low_all4 | B1 | 0.007 / 0.227 | 0.006 / 0.178 |
| T4 | low_all4 | B2 | 0.007 / 0.226 | 0.006 / 0.166 |
| T4 | medium_repeat2 | B1 | 0.011 / 0.493 | 0.009 / 0.484 |
| T4 | medium_repeat2 | B2 | 0.009 / 0.365 | 0.008 / 0.367 |
| T4 | medium_pair_narrow | B1 | 0.053 / 1.899 | 0.029 / 1.031 |
| T4 | medium_pair_narrow | B2 | 0.011 / 0.427 | 0.009 / 0.327 |
| T4 | high_all4 | B1 | 0.380 / 2.332 | 0.020 / 0.979 |
| T4 | high_all4 | B2 | 0.356 / 1.776 | 0.010 / 0.711 |

### A10. 실측 잡음: 중심 오프셋·빔 방향 원점·시간 중앙값 (H16, 시드 1100–1129)

근거 파일: `experiments/h6_sim_estimator/results_h16/h16_summary.md`


##### Part 1: beam gain, medium_pair_wide and medium_pair_narrow x 4 trajectories (8 cells). ratio = median attitude RMSE of B2 / of B1

| trajectory | run | B1 att | B2-A ratio | B2-S1 ratio | B2-S4 ratio | B2-S14 ratio |
|---|---|---|---|---|---|---|
| T1 | medium_pair_wide | 0.620 | 0.416 | 0.437 | 0.450 | 0.453 |
| T1 | medium_pair_narrow | 0.808 | 0.568 | 0.691 | 0.541 | 0.661 |
| T2 | medium_pair_wide | 0.663 | 0.248 | 0.260 | 0.236 | 0.247 |
| T2 | medium_pair_narrow | 1.998 | 0.442 | 0.484 | 0.451 | 0.492 |
| T3 | medium_pair_wide | 1.910 | 0.344 | 0.371 | 0.349 | 0.375 |
| T3 | medium_pair_narrow | 2.403 | 0.154 | 0.150 | 0.156 | 0.155 |
| T4 | medium_pair_wide | 0.816 | 0.350 | 0.383 | 0.337 | 0.366 |
| T4 | medium_pair_narrow | 1.888 | 0.238 | 0.260 | 0.243 | 0.260 |

- H16-0 baseline A ratio <= 0.5 in 7/8 cells (needs >= 4) -> PREMISE REPLICATED
- H16-1 S1: ratio lower than A in 1/8 cells (needs >= 6), median of ratio_S1/ratio_A = 1.086 (needs <= 0.90) -> NOT SUPPORTED
- H16-2 S4: ratio lower than A in 3/8 cells (needs >= 6), median of ratio_S4/ratio_A = 1.014 (needs <= 0.90) -> NOT SUPPORTED
- H16-3 S14: ratio lower than A in 1/8 cells (needs >= 6), median of ratio_S14/ratio_A = 1.090 (needs <= 0.90) -> NOT SUPPORTED
- H16-4 A: position ratio B2/B1 <= 1.5 in 8/8 cells (needs >= 7; max 1.20) -> SUPPORTED
- H16-4 S1: position ratio B2/B1 <= 1.5 in 8/8 cells (needs >= 7; max 1.17) -> SUPPORTED
- H16-4 S4: position ratio B2/B1 <= 1.5 in 8/8 cells (needs >= 7; max 1.19) -> SUPPORTED
- H16-4 S14: position ratio B2/B1 <= 1.5 in 8/8 cells (needs >= 7; max 1.15) -> SUPPORTED

##### Part 2: centre-offset robustness, T1 (offset applied to the detected centre, which feeds the point measurement and, for A and S4, the beam origin)

### medium_pair_narrow: median attitude RMSE [deg]: B1, then B2 per setting; ratio B2/B1 in brackets
| offset | B1 | B2-A | B2-S1 | B2-S4 | B2-S14 |
|---|---|---|---|---|---|
| none 0 px | 0.808 | 0.459 [0.57] | 0.558 [0.69] | 0.438 [0.54] | 0.535 [0.66] |
| u 1 px | 0.874 | 0.767 [0.88] | 0.889 [1.02] | 0.756 [0.87] | 0.875 [1.00] |
| u 2 px | 0.936 | 1.143 [1.22] | 1.264 [1.35] | 1.138 [1.22] | 1.255 [1.34] |
| u 5 px | 1.162 | 2.312 [1.99] | 2.423 [2.09] | 2.316 [1.99] | 2.428 [2.09] |
| v 2 px | 0.970 | 1.134 [1.17] | 1.224 [1.26] | 1.091 [1.12] | 1.183 [1.22] |
| v 5 px | 1.237 | 2.424 [1.96] | 2.493 [2.02] | 2.376 [1.92] | 2.444 [1.98] |

### medium_repeat2: median attitude RMSE [deg]: B1, then B2 per setting; ratio B2/B1 in brackets
| offset | B1 | B2-A | B2-S1 | B2-S4 | B2-S14 |
|---|---|---|---|---|---|
| none 0 px | 0.929 | 0.684 [0.74] | 0.661 [0.71] | 0.686 [0.74] | 0.662 [0.71] |
| u 1 px | 0.749 | 0.453 [0.60] | 0.453 [0.60] | 0.449 [0.60] | 0.448 [0.60] |
| u 2 px | 0.586 | 0.445 [0.76] | 0.513 [0.88] | 0.432 [0.74] | 0.509 [0.87] |
| u 5 px | 0.443 | 2.572 [5.81] | 2.760 [6.23] | 2.583 [5.83] | 2.775 [6.26] |
| v 2 px | 1.035 | 0.748 [0.72] | 0.701 [0.68] | 0.749 [0.72] | 0.706 [0.68] |
| v 5 px | 1.338 | 1.140 [0.85] | 1.086 [0.81] | 1.147 [0.86] | 1.080 [0.81] |

- premise (descriptive): A ratio at 2 px: horizontal 1.22, vertical 1.17
- H16-5 S1 ratio <= 0.5 at 2 px horizontal and vertical: 1.35, 1.26 -> NOT SUPPORTED
- H16-6 S1 attitude at 0 px <= 1.1 x A: 0.558 vs 0.459 (ratio 1.22) -> NOT SUPPORTED
- H16-7 S1 gain does not reverse at 5 px (B2/B1 <= 1.0 horizontal and vertical): 2.09, 2.02 -> NOT SUPPORTED

##### Part 3: harm check, 4-source and 3-source medium fog (medium_repeat2, medium_missing3 x 4 trajectories = 8 cells), B2

- A: divergent per cell [0, 0, 0, 0, 0, 0, 0, 0] (max 0)
- S1: divergent per cell [0, 0, 0, 0, 0, 0, 0, 0] (max 0)
- S4: divergent per cell [0, 0, 0, 0, 0, 0, 0, 0] (max 0)
- S14: divergent per cell [0, 0, 0, 0, 0, 0, 0, 0] (max 0)
- H16-8 S1: divergent <= 3/30 in 8/8 cells (needs >= 7); median att and pos ratio to A <= 1.1 in 5/8 cells (needs >= 7; att 0.88-1.18, pos 0.86-1.23) -> NOT SUPPORTED
- H16-9 S4: divergent <= 3/30 in 8/8 cells (needs >= 7); median att and pos ratio to A <= 1.1 in 8/8 cells (needs >= 7; att 0.99-1.01, pos 0.99-1.02) -> SUPPORTED
- H16-10 S14: divergent <= 3/30 in 8/8 cells (needs >= 7); median att and pos ratio to A <= 1.1 in 5/8 cells (needs >= 7; att 0.87-1.15, pos 0.86-1.23) -> NOT SUPPORTED

| trajectory | run | B1 att | B2-A att | B2-S1 att | B2-S4 att | B2-S14 att |
|---|---|---|---|---|---|---|
| T1 | medium_repeat2 | 0.929 | 0.684 | 0.661 | 0.686 | 0.662 |
| T1 | medium_missing3 | 1.538 | 0.531 | 0.559 | 0.532 | 0.561 |
| T2 | medium_repeat2 | 0.523 | 0.451 | 0.454 | 0.458 | 0.460 |
| T2 | medium_missing3 | 1.310 | 0.467 | 0.464 | 0.464 | 0.456 |
| T3 | medium_repeat2 | 0.641 | 0.535 | 0.468 | 0.534 | 0.467 |
| T3 | medium_missing3 | 2.607 | 0.449 | 0.485 | 0.450 | 0.489 |
| T4 | medium_repeat2 | 0.499 | 0.380 | 0.449 | 0.375 | 0.435 |
| T4 | medium_missing3 | 1.551 | 0.482 | 0.532 | 0.481 | 0.529 |

##### Part 4 (descriptive): high fog, divergent seeds of 30 per trajectory T1/T2/T3/T4

- sigma_px 1 px, B1: [7, 0, 5, 14]
- sigma_px 1 px, B2-A: [9, 0, 3, 11]
- sigma_px 1 px, B2-S1: [8, 1, 8, 13]
- sigma_px 1 px, B2-S4: [9, 1, 3, 11]
- sigma_px 1 px, B2-S14: [8, 0, 8, 13]
- sigma_px 3 px, B1: [0, 0, 2, 0]
- sigma_px 3 px, B2-A: [0, 0, 3, 0]
- sigma_px 3 px, B2-S1: [0, 0, 1, 0]
- sigma_px 3 px, B2-S4: [0, 0, 2, 0]
- sigma_px 3 px, B2-S14: [0, 0, 1, 0]

### A11. 실측 잡음: 큰 진폭(T5)·빠른 운동(T6) (H17, 시드 1200–1229)

근거 파일: `experiments/h6_sim_estimator/results_h17/h17_summary.md`


##### inertial-only (B0) per trajectory: position [m] / attitude [deg]
- T5: 1.635 / 0.981
- T6: 1.595 / 0.967

##### H17-1 position bound: B1/B0 position ratio <= 0.25 in at least 5 of 6 cells (clear, low, medium_repeat2 x T5, T6)
- T5 clear_all4: B0 1.635, B1 0.0025, ratio 0.0015 -> PASS
- T5 low_all4: B0 1.635, B1 0.0060, ratio 0.0037 -> PASS
- T5 medium_repeat2: B0 1.635, B1 0.0136, ratio 0.0083 -> PASS
- T6 clear_all4: B0 1.595, B1 0.0027, ratio 0.0017 -> PASS
- T6 low_all4: B0 1.595, B1 0.0055, ratio 0.0034 -> PASS
- T6 medium_repeat2: B0 1.595, B1 0.0066, ratio 0.0041 -> PASS
- cells passed 6/6 -> SUPPORTED

##### H17-2 beam gain (medium_pair_wide, medium_pair_narrow x T5, T6 = 4 cells): (a) att B2/B1 <= 0.5 in >= 2 of 4; (b) pos B2/B1 <= 1.5 in >= 3 of 4
- T5 medium_pair_wide: att B1 0.434 B2 0.242 (ratio 0.557); pos B1 0.0213 B2 0.0198 (ratio 0.932)
- T5 medium_pair_narrow: att B1 0.709 B2 0.277 (ratio 0.390); pos B1 0.0214 B2 0.0083 (ratio 0.388)
- T6 medium_pair_wide: att B1 1.009 B2 0.338 (ratio 0.335); pos B1 0.0267 B2 0.0207 (ratio 0.774)
- T6 medium_pair_narrow: att B1 1.424 B2 0.236 (ratio 0.166); pos B1 0.0420 B2 0.0062 (ratio 0.148)
- (a) 3/4 -> SUPPORTED; (b) 4/4 -> SUPPORTED

##### H17-3 R1 divergent <= 2/30 in at least 15 of 16 medium cells: 16/16 (max 1) -> SUPPORTED; R0 divergent total 60 (problem present)

##### H17-4 gain does not depend on motion: median of the 4 B2/B1 attitude ratios (T5, T6 pairs) <= 0.5, and in each of the 4 cells attitude B2 <= 1.0 deg
- median ratio 0.363; B2 attitude <= 1.0 deg in 4/4 cells -> SUPPORTED

##### C0 control: accepted point and angle updates with sources off (medium_off)
- total accepted updates 0 -> PASS

##### descriptive: medians [pos m / att deg]
| trajectory | run | B1 | B2 | divergent B1 / B2 |
|---|---|---|---|---|
| T5 | clear_all4 | 0.0025 / 0.125 | 0.0025 / 0.122 | 0 / 0 |
| T5 | low_all4 | 0.0060 / 0.150 | 0.0060 / 0.153 | 0 / 0 |
| T5 | medium_repeat2 | 0.0136 / 0.515 | 0.0112 / 0.429 | 0 / 0 |
| T5 | medium_pair_wide | 0.0213 / 0.434 | 0.0198 / 0.242 | 0 / 0 |
| T5 | medium_pair_narrow | 0.0214 / 0.709 | 0.0083 / 0.277 | 1 / 1 |
| T5 | medium_missing3 | 0.0377 / 1.345 | 0.0096 / 0.435 | 0 / 0 |
| T6 | clear_all4 | 0.0027 / 0.147 | 0.0026 / 0.146 | 0 / 0 |
| T6 | low_all4 | 0.0055 / 0.187 | 0.0053 / 0.184 | 0 / 0 |
| T6 | medium_repeat2 | 0.0066 / 0.493 | 0.0059 / 0.431 | 0 / 0 |
| T6 | medium_pair_wide | 0.0267 / 1.009 | 0.0207 / 0.338 | 0 / 0 |
| T6 | medium_pair_narrow | 0.0420 / 1.424 | 0.0062 / 0.236 | 0 / 1 |
| T6 | medium_missing3 | 0.0433 / 1.500 | 0.0081 / 0.444 | 0 / 0 |

### A12. 실측 잡음: 광원 배치 L2 (H18, 시드 1300–1329)

근거 파일: `experiments/h6_sim_estimator/results_h18/h18_summary.md`


##### H18-0 usable beams per trajectory (L2_medium_all4): a source counts as usable if >= 90 % of detected cores have a model segment >= 15 px, >= 80 % deliver a shaft direction, and the median angle error vs the model at the true pose is <= 5 deg
- T1 src_01: cores 800, length>=15px 100 %, shaft 57 %, angle error median 0.4 deg -> not usable
- T1 src_02: cores 794, length>=15px 100 %, shaft 92 %, angle error median 0.2 deg -> usable
- T1 src_03: cores 800, length>=15px 100 %, shaft 75 %, angle error median 0.4 deg -> not usable
- T1 src_04: cores 780, length>=15px 100 %, shaft 50 %, angle error median 0.4 deg -> not usable
  => usable beams on T1: 1
- T2 src_01: cores 800, length>=15px 100 %, shaft 40 %, angle error median 0.7 deg -> not usable
- T2 src_02: cores 798, length>=15px 100 %, shaft 65 %, angle error median 0.3 deg -> not usable
- T2 src_03: cores 800, length>=15px 100 %, shaft 48 %, angle error median 0.5 deg -> not usable
- T2 src_04: cores 688, length>=15px 100 %, shaft 41 %, angle error median 0.2 deg -> not usable
  => usable beams on T2: 0
- T3 src_01: cores 800, length>=15px 100 %, shaft 55 %, angle error median 0.7 deg -> not usable
- T3 src_02: cores 800, length>=15px 100 %, shaft 62 %, angle error median 0.2 deg -> not usable
- T3 src_03: cores 800, length>=15px 100 %, shaft 72 %, angle error median 0.5 deg -> not usable
- T3 src_04: cores 764, length>=15px 100 %, shaft 54 %, angle error median 0.2 deg -> not usable
  => usable beams on T3: 0
- T4 src_01: cores 800, length>=15px 100 %, shaft 36 %, angle error median 0.7 deg -> not usable
- T4 src_02: cores 800, length>=15px 100 %, shaft 83 %, angle error median 0.2 deg -> usable
- T4 src_03: cores 798, length>=15px 100 %, shaft 71 %, angle error median 0.5 deg -> not usable
- T4 src_04: cores 782, length>=15px 100 %, shaft 58 %, angle error median 0.2 deg -> not usable
  => usable beams on T4: 1
- H18-0: >= 3 usable beams on 0/4 trajectories (needs >= 3) -> NOT SUPPORTED

##### H18-1 position bound: B1/B0 <= 0.25 in at least 11 of 12 cells (clear, low, medium_all4 x 4 trajectories)
- T1 L2_clear_all4: B0 1.792, B1 0.0033, ratio 0.0018 -> PASS
- T1 L2_low_all4: B0 1.792, B1 0.0040, ratio 0.0022 -> PASS
- T1 L2_medium_all4: B0 1.792, B1 0.0057, ratio 0.0032 -> PASS
- T2 L2_clear_all4: B0 1.835, B1 0.0051, ratio 0.0028 -> PASS
- T2 L2_low_all4: B0 1.835, B1 0.0094, ratio 0.0051 -> PASS
- T2 L2_medium_all4: B0 1.835, B1 0.0153, ratio 0.0083 -> PASS
- T3 L2_clear_all4: B0 1.922, B1 0.0050, ratio 0.0026 -> PASS
- T3 L2_low_all4: B0 1.922, B1 0.0062, ratio 0.0032 -> PASS
- T3 L2_medium_all4: B0 1.922, B1 0.0103, ratio 0.0054 -> PASS
- T4 L2_clear_all4: B0 1.831, B1 0.0039, ratio 0.0021 -> PASS
- T4 L2_low_all4: B0 1.831, B1 0.0050, ratio 0.0027 -> PASS
- T4 L2_medium_all4: B0 1.831, B1 0.0080, ratio 0.0044 -> PASS
- cells passed 12/12 -> SUPPORTED

##### H18-2 beam gain with 4 sources: att B2/B1 <= 0.5 (L2_medium_all4 x 4 trajectories), needs >= 3 of 4
- T1: att B1 0.126 B2 0.121 (ratio 0.958); pos B1 0.0057 B2 0.0054
- T2: att B1 0.309 B2 0.294 (ratio 0.953); pos B1 0.0153 B2 0.0147
- T3: att B1 0.141 B2 0.159 (ratio 1.122); pos B1 0.0103 B2 0.0094
- T4: att B1 0.156 B2 0.151 (ratio 0.963); pos B1 0.0080 B2 0.0077
- 0/4 -> NOT SUPPORTED

##### H18-3 more beams do not hurt: median att ratio B2/B1 over L2_medium_all4 (4 cells) <= median over L2_medium_pair_a and L2_medium_pair_b (8 cells)
- 2 sources: [0.78, 0.277, 0.894, 0.296, 0.881, 0.643, 1.228, 0.577] (median 0.711); 3 sources: [1.221, 1.046, 1.12, 1.128] (median 1.124); 4 sources: [0.958, 0.953, 1.122, 0.963] (median 0.961)
- -> NOT SUPPORTED

##### H18-4 harm: R1 divergent <= 3/30 in at least 30 of 32 medium cells (all4, tri, pair_a, pair_b x 4 trajectories x B1, B2), and pos B2/B1 <= 1.5 in at least 14 of 16 B2/B1 pairs
- divergent <= 3/30 in 32/32 cells (max 2); position ratio <= 1.5 in 16/16 (max 1.22) -> SUPPORTED

##### C0 control: accepted updates with sources off (L2_medium_off)
- total accepted updates 0 -> PASS

##### descriptive: medians [pos m / att deg] and divergent seeds
| trajectory | run | B1 | B2 | divergent B1 / B2 |
|---|---|---|---|---|
| T1 | L2_clear_all4 | 0.0033 / 0.101 | 0.0032 / 0.100 | 0 / 0 |
| T1 | L2_low_all4 | 0.0040 / 0.114 | 0.0037 / 0.116 | 0 / 0 |
| T1 | L2_medium_all4 | 0.0057 / 0.126 | 0.0054 / 0.121 | 0 / 0 |
| T1 | L2_medium_tri | 0.0051 / 0.137 | 0.0051 / 0.168 | 0 / 0 |
| T1 | L2_medium_pair_a | 0.0111 / 0.341 | 0.0099 / 0.266 | 0 / 0 |
| T1 | L2_medium_pair_b | 0.0687 / 1.463 | 0.0193 / 0.406 | 0 / 0 |
| T2 | L2_clear_all4 | 0.0051 / 0.128 | 0.0047 / 0.129 | 0 / 0 |
| T2 | L2_low_all4 | 0.0094 / 0.224 | 0.0094 / 0.224 | 0 / 0 |
| T2 | L2_medium_all4 | 0.0153 / 0.309 | 0.0147 / 0.294 | 0 / 0 |
| T2 | L2_medium_tri | 0.0093 / 0.136 | 0.0090 / 0.142 | 0 / 0 |
| T2 | L2_medium_pair_a | 0.0208 / 0.475 | 0.0205 / 0.425 | 0 / 0 |
| T2 | L2_medium_pair_b | 0.1071 / 1.750 | 0.0353 / 0.519 | 0 / 0 |
| T3 | L2_clear_all4 | 0.0050 / 0.117 | 0.0049 / 0.116 | 0 / 0 |
| T3 | L2_low_all4 | 0.0062 / 0.116 | 0.0063 / 0.120 | 0 / 0 |
| T3 | L2_medium_all4 | 0.0103 / 0.141 | 0.0094 / 0.159 | 0 / 0 |
| T3 | L2_medium_tri | 0.0097 / 0.121 | 0.0086 / 0.136 | 0 / 0 |
| T3 | L2_medium_pair_a | 0.0184 / 0.384 | 0.0170 / 0.338 | 0 / 0 |
| T3 | L2_medium_pair_b | 0.0477 / 0.806 | 0.0241 / 0.518 | 1 / 1 |
| T4 | L2_clear_all4 | 0.0039 / 0.120 | 0.0040 / 0.119 | 0 / 0 |
| T4 | L2_low_all4 | 0.0050 / 0.130 | 0.0047 / 0.126 | 0 / 0 |
| T4 | L2_medium_all4 | 0.0080 / 0.156 | 0.0077 / 0.151 | 2 / 0 |
| T4 | L2_medium_tri | 0.0070 / 0.105 | 0.0064 / 0.119 | 0 / 0 |
| T4 | L2_medium_pair_a | 0.0154 / 0.335 | 0.0188 / 0.412 | 0 / 0 |
| T4 | L2_medium_pair_b | 0.0402 / 0.741 | 0.0169 / 0.428 | 0 / 1 |

### A13. 실측 잡음: 서베이·보정 오차 민감도 (H19, 시드 1400–1429)

근거 파일: `experiments/h6_sim_estimator/results_h9r/h9r_summary.md`

##### Nominal (no perturbation): holds = True; detail {'T1': (True, True, True, 0.0157767525230853, 0.5047484370552208, 1), 'T4': (True, True, True, 0.007832699464132429, 0.25744508303388336, 1)}

##### Per setting: (a) pos B1/B0 <= 0.25 at medium_repeat2; (b) att B2/B1 <= 0.6 at pair_narrow; (c) max divergent seeds <= 3 -- values per trajectory (ratio_a, ratio_b, max_div)
| factor | level | T1 (a,b,c : ra, rb, div) | T4 (a,b,c : ra, rb, div) | holds |
|---|---|---|---|---|
| src_pos | 0.005 | 101 : 0.020, 0.695, 1 | 111 : 0.016, 0.337, 1 | NO |
| src_pos | 0.01 | 101 : 0.032, 0.791, 0 | 111 : 0.034, 0.462, 1 | NO |
| src_pos | 0.02 | 111 : 0.037, 0.567, 0 | 111 : 0.061, 0.473, 3 | yes |
| src_pos | 0.05 | 111 : 0.064, 0.448, 1 | 110 : 0.099, 0.315, 4 | NO |
| src_axis | 0.5 | 111 : 0.016, 0.544, 1 | 111 : 0.008, 0.273, 1 | yes |
| src_axis | 1.0 | 101 : 0.016, 0.738, 1 | 111 : 0.008, 0.359, 1 | NO |
| src_axis | 2.0 | 101 : 0.016, 1.302, 1 | 101 : 0.008, 0.724, 1 | NO |
| src_axis | 5.0 | 101 : 0.016, 1.828, 1 | 101 : 0.008, 0.870, 1 | NO |
| baseline | 0.01 | 111 : 0.016, 0.391, 1 | 111 : 0.008, 0.221, 1 | yes |
| baseline | 0.02 | 111 : 0.016, 0.303, 1 | 111 : 0.008, 0.192, 1 | yes |
| baseline | 0.05 | 111 : 0.015, 0.200, 1 | 111 : 0.008, 0.136, 1 | yes |
| baseline | 0.1 | 111 : 0.017, 0.079, 1 | 111 : 0.009, 0.089, 0 | yes |
| focal | 0.01 | 111 : 0.014, 0.469, 1 | 111 : 0.011, 0.246, 1 | yes |
| focal | 0.02 | 111 : 0.016, 0.501, 1 | 111 : 0.020, 0.241, 1 | yes |
| focal | 0.05 | 101 : 0.036, 0.860, 1 | 111 : 0.050, 0.308, 1 | NO |
| rect_v | 1.0 | 111 : 0.016, 0.565, 1 | 111 : 0.008, 0.268, 0 | yes |
| rect_v | 2.0 | 111 : 0.015, 0.596, 1 | 111 : 0.009, 0.282, 1 | yes |
| rect_v | 5.0 | 101 : 0.013, 0.660, 1 | 111 : 0.008, 0.187, 1 | NO |
| rect_v | 25.0 | 101 : 0.012, 0.641, 1 | 111 : 0.009, 0.161, 1 | NO |
| rect_s | 0.005 | 111 : 0.016, 0.240, 1 | 111 : 0.008, 0.339, 1 | yes |
| rect_s | 0.01 | 111 : 0.017, 0.125, 1 | 111 : 0.008, 0.498, 1 | yes |
| rect_s | 0.027 | 111 : 0.021, 0.060, 1 | 111 : 0.013, 0.389, 0 | yes |

##### H9-1: realistic survey/calibration errors (src_pos 0.01 m, src_axis 1 deg, baseline 1 %, focal 1 %, rect_v 2 px, rect_s 0.5 %) each hold
- {'src_pos': False, 'src_axis': False, 'baseline': True, 'focal': True, 'rect_v': True, 'rect_s': True} -> NOT SUPPORTED

##### H9-2 (descriptive): tolerance = largest level L such that every level <= L holds
- src_pos: none (smallest level already fails)
- src_axis: 0.5
- baseline: 0.1
- focal: 0.02
- rect_v: 2.0
- rect_s: 0.027
- Gate-0 magnitudes of the old rig: rect_v 25 px holds = False; rect_s 2.7 % holds = True

