---
confidential: true
date: 2026-10-01
---

# Unreal 시뮬레이션 구성

프로젝트 정본과 모든 시뮬 산출물은 **`C:/2_sim_for_Tyndall/`**에 둔다.
실행법·모델 한계·검증 순서는 `C:/2_sim_for_Tyndall/README.md` 참조.
볼트에 프로젝트/데이터 사본을 만들지 않는다. 외부 공유하지 않는다.

기준 문서:

- `30_연구/Tyndall phenomenon/experiments/h4_point_source_pnp_feasibility/capture_plan.md`
- `30_연구/Tyndall phenomenon/experiments/h5_point_source_pose_synthetic/analysis.md`
- `30_연구/Tyndall phenomenon/beam_line_constraint_model.md`

Unreal 5.8.2에서 조건별 맵 16개, 좌우 카메라 시퀀스 32개를 구성한다.
4색 비공면 점광원·비평행 spotlight·연무·체커보드·contrast bar를 포함한다.
20Hz stereo, 100Hz 합성 IMU, 20초 GT를 제공한다. 실측 calibration이 아니라
정의된 가상 센서다. 광원 감소 실험은 광원 off 방식의 ablation이다.

이 단계는 렌더/센서 데이터 구성이며 영상 검출·PnP 후보 선택·LC-EKF의 성능 검증을
완료한 것은 아니다. Unreal fog 파라미터를 실측 소광계수로 간주하지 않는다.
실물 OAK-D rectification blocker와 `_STATUS.md`의 실물 다음 행동은 유지한다.

## 2026-10-02 작업 정리 / 재부팅 후 재개

### 완료한 구성

- 프로젝트 정본: `C:/2_sim_for_Tyndall/TyndallSim.uproject`. 현재 에디터 로그 버전은 Unreal 5.8.3.
- 시작 맵: `/Game/Tyndall/Maps/LegacyLabTyndall`. 시작 카메라와 보조광을 구성해 초기 암흑 화면을 개선했다.
- 시작 화면 연무 농도 0.055, spotlight volumetric scattering intensity 4.5로 조정했다. 값은 `C:/2_sim_for_Tyndall/config/startup_appearance.json`에 기록했다.
- 실험장 원본 위치: `C:/3_legaacy/26.03.24. 연무환경시뮬레이터데이터전달/26.03.24. 연무환경시뮬레이터데이터전달`.
- 원본 CombinedScene.glb의 실험장 모델을 가져와 431개 mesh actor로 배경을 구성했다. 원본은 수정하지 않았다.
- PCGTest.zip에서 필요한 원본 재질과 의존 에셋 49개만 복원했다. 8K 벽, 4K 타일/바닥/금속 등을 포함하며 16개 재질을 410개 슬롯에 적용했다. 일부 cloth 재질은 GLB 재질이 남아 있다.
- Lumen 간접광/반사, DX12 SM6를 설정했다. 보조광은 intensity 8, 그림자 활성화로 조정했다.
- 검토 렌더: `C:/2_sim_for_Tyndall/outputs/legacy_lab_preview/overview/000000.png` (1280×800, 4프레임 미리보기).
- 구성/복원 기록: 프로젝트의 `config/legacy_lab_background.json`, `config/original_materials.json`, `config/material_restoration.json`, `config/tile_material_audit.json`.

### 남은 범위와 검증 한계

- 실제 실험장 배경/재질은 시작 맵과 미리보기에 적용했다. 기존 조건별 16개 실험 맵 전체의 배경 이관은 아직 완료하지 않았다.
- 합성 센서/렌더 구성과 미리보기 확인 단계다. 영상 검출, PnP, LC-EKF 성능 검증 완료를 의미하지 않는다.
- 실물 OAK-D rectification blocker 및 `_STATUS.md`의 실물 다음 행동은 유지한다.

### 현재 미해결: 파일 메뉴 표시 오류

- 사용자 증상: 상단 `파일` 메뉴를 클릭하면 세부 메뉴 목록 대신 에디터/뷰포트 화면이 겹쳐 표시된다. 카메라가 모델에 가려지는 문제가 아니라 메뉴 팝업 UI 표시 오류다.
- 증상 이미지: `C:/2_sim_for_Tyndall/ERROR/14c3eff9955213e7cb83bfa34227c0b4.png`.
- 확인 로그: `C:/2_sim_for_Tyndall/Saved/Logs/TyndallSim.log`. DX12 SM6, NVIDIA 616.56 사용 기록을 확인했다. 확인 범위에서 GPU crash/DeviceRemoved/fatal 기록 없이 정상 종료했다.
- DX12/드라이버/Windows 팝업 합성 경로가 의심되나 원인은 확정하지 않았다. 과거 Epic의 유사한 Slate 메뉴 이슈는 현재 버전의 원인 증명이 아니다.
- 비교 실행 파일 작성 완료: `C:/2_sim_for_Tyndall/Open_Editor_DX11_Test.cmd`. 해당 실행에서만 `-d3d11`을 사용한다. 기존 프로젝트의 DX12 SM6 설정은 유지했다.
- DX11 메뉴 정상 여부는 아직 사용자 확인 전이다. DX11에서는 Lumen 등 조명 품질이 달라질 수 있으므로 메뉴 진단용으로 사용한다.
- 시스템 레지스트리/MPO/그래픽 드라이버 설정은 변경하지 않았다.

### 재부팅 후 첫 확인 순서

1. 일반 실행으로 프로젝트를 열고 `파일` 메뉴가 정상으로 돌아왔는지 확인한다.
2. 계속 깨지면 에디터를 종료한 뒤 `C:/2_sim_for_Tyndall/Open_Editor_DX11_Test.cmd`로 실행해 같은 메뉴를 확인한다.
3. 일반 DX12 실행과 DX11 실행의 결과를 비교해 UI 오류 원인을 좁힌다. 정상 여부 확인 전에는 해결 완료로 기록하지 않는다.
4. 메뉴 표시 문제가 정리되면 실제 실험장 배경을 조건별 실험 맵에도 적용하고 필요한 시뮬 검증을 진행한다.

참고: https://issues.unrealengine.com/issue/UE-110464 (과거 메뉴 표시 이슈), https://nvidia.custhelp.com/app/answers/detail/a_id/5157/ (MPO 설명).
모든 미발표 내용과 산출물은 로컬 비공개로 유지한다.

## 시뮬레이터 구성 색인 (2026-10-14 정리)

- 설정 파일: `C:/2_sim_for_Tyndall/config/experiment.json`(배치 L1), `experiment_layout2.json`(배치 L2), `env_maps.json`·`env_maps2.json`(환경 맵), `Layouts/`.
- 궤적 T1–T4는 H8, T5(큰 진폭: x 0.40·y 0.60·z 0.15 m, roll 20°)와 T6(T4 범위, 범프 주파수 3배)는 H17에서 사용한다. 정의와 결과는 `experiments/h6_sim_estimator/analysis.md` 5m절.
- 배치 L2의 2광원 구성(pair_a, pair_b)과 해석은 `experiments/h6_sim_estimator/실험보고서_점빔관측_종합.md`와 `pipeline/hand_check/hand_riccati.py` 출력을 따른다.
- 그림·영상 산출물: `C:/2_sim_for_Tyndall/outputs/plots/`(PNG 11개), `outputs/videos/`. 볼트에는 복사하지 않는다.
