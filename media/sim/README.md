# 시뮬레이션 영상

Unreal로 렌더링한 안개 속 광원 장면에 검출·추정 결과를 겹쳐 그린 영상이다.
실물 카메라로 촬영한 영상이 아니다. 화면은 보기 쉽도록 밝기를 높였다(배율은 영상 안에 표시).

| 파일 | 내용 |
|---|---|
| [fog_compare_T4_gain6.mp4](fog_compare_T4_gain6.mp4) | 같은 궤적(T4)의 안개 농도 비교: 없음, 낮음, 중간, 높음 |
| [clear_all4_stereo_overlay.mp4](clear_all4_stereo_overlay.mp4) | 안개 없음, 광원 4개, 스테레오 검출 |
| [low_all4_stereo_overlay.mp4](low_all4_stereo_overlay.mp4) | 낮은 안개, 광원 4개, 스테레오 검출 |
| [medium_repeat2_stereo_overlay.mp4](medium_repeat2_stereo_overlay.mp4) | 중간 안개, 광원 4개, 스테레오 검출 |
| [high_all4_stereo_overlay.mp4](high_all4_stereo_overlay.mp4) | 높은 안개, 광원 4개, 스테레오 검출 |
| [medium_pair_narrow_stereo_overlay.mp4](medium_pair_narrow_stereo_overlay.mp4) | 중간 안개, 광원 2개, 스테레오 검출 |
| [v2_low_all4_T4.mp4](v2_low_all4_T4.mp4) | T4 궤적, 낮은 안개: 검출한 빔 방향과 모델 방향의 각도 차 |
| [v2_medium_repeat2_T4.mp4](v2_medium_repeat2_T4.mp4) | T4 궤적, 중간 안개: 위와 같음 |
| [v2_high_all4_T4.mp4](v2_high_all4_T4.mp4) | T4 궤적, 높은 안개: 위와 같음 |
| [highfog_T4_first_seconds.mp4](highfog_T4_first_seconds.mp4) | 높은 안개 초반: 잘못된 연관이 생긴 시드(202)와 거의 없는 시드(201) 비교 |
| [medium_seed5_errors_overlay.mp4](medium_seed5_errors_overlay.mp4) | 중간 안개, 시드 5: 추정기별 위치 오차 |
| [T4_medium_2_close_sources_real_imu_noise_seed200_estimators_vs_truth.mp4](T4_medium_2_close_sources_real_imu_noise_seed200_estimators_vs_truth.mp4) | 가까운 광원 2개와 실측 IMU 잡음, 시드 200: 추정 궤적과 참값 |

추정기 비교 영상은 시드 하나의 예시다. 여러 시드의 결과는
[종합 보고서](../../experiments/h6_sim_estimator/실험보고서_점빔관측_종합.md)를 본다.

원본(MPEG-4 Part 2, 약 68 MB)을 브라우저 재생용 H.264(CRF 21)로 변환한 사본이며, 해상도와 프레임 수는 원본과 같다.

`preview_*.webp` 두 개는 저장소 첫 화면에서 자동 재생되도록 만든 미리보기다. 위 표의
`fog_compare_T4_gain6.mp4`와 `T4_medium_2_close_sources_real_imu_noise_seed200_estimators_vs_truth.mp4`를
2배속, 10 fps로 줄였다.
