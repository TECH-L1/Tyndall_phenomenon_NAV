# 워커 산출물 (일반 작업만 위임, Tyndall 미발표 내용 미전달)

- `ci_h8.csv`, `ci_h6b.csv`, `ratio_h8.csv`, `ci_summary.md`: Codex가 만든 부트스트랩 95 % 신뢰구간(10,000회, seed 12345). 입력은 `results_h8/`, `results_b/`.
- `crosscheck_grok.csv`: Grok이 독립적으로 계산한 R1 B2/B1 자세비(seed 777). 점추정은 Codex·Claude 집계와 소수 10자리까지 일치, CI는 소수 셋째 자리 이내.
- 질감 측정(Codex): `../results_posthoc/texture_T1.csv`, `../results_h10/texture_T4.csv`, `../results_h10/texture_T4_summary.md`.
