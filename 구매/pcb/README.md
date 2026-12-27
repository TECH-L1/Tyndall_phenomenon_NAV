# Tyndall h4 광원 드라이버 보드

`tyndall_h4_led_driver.kicad_pcb` — KiCad 10.0, DRC 0 위반(`drc_report3.json`),
미연결 0. `build_pcb.py`(pcbnew 스크립트)로 생성 — 재생성하려면 그 스크립트를
다시 실행하면 됨(수작업 배치가 아니라 코드로 정의돼 있어 재현 가능).

## 회로 구조

LED 자체는 보드에 없음 — 배터리·스위치·저항·밝기조절만 보드에 올리고,
J_RED/J_GRN/J_BLU/J_WHT 2핀 출력 단자에서 긴 2심 케이블로 멀리 떨어진
실제 LED까지 배선한다(광원 간 거리를 자유롭게 벌리려는 요구사항).

채널 4개(RED/GRN/BLU/WHT) 각각 동일 구조:

```
BATT+(6V) --[SW: 슬라이드 스위치, 개별 on/off]--[R: 220Ω 고정]--[RV: 1kΩ 가변저항, 와이퍼 출력]--> J_xxx pin1 (LED+)
BATT-                                                                                      --> J_xxx pin2 (LED-, 공통 GND)
```

- 스위치는 SPDT 3핀 중 2핀만 사용(pad2=common→BATT+, pad1=throw→저항). 나머지 1핀(pad3)은 미사용 —
  `capture_plan.md`의 채널별 개별 on/off(occlusion sweep) 요구사항을 이 스위치가 담당한다.
- 가변저항은 3핀 중 pad1(저항 쪽)과 pad2(와이퍼, 출력)만 사용해 **레오스탯**으로 배선 — pad3은
  플로팅. 고정 220Ω과 직렬이라 총 저항 220~1220Ω 범위, 220Ω 밑으로는 못 내려가 소손 위험 없음.
- BATT_POS/GND 두 버스는 뒷면(B.Cu)으로 배선하고 각 채널 신호(SW→R→RV→J)는 앞면(F.Cu)에 둬서
  레이어를 분리했다 — 단면(1층)으로는 4채널 병렬 배선이 서로 교차해 DRC를 통과시킬 수 없었다.
  **즉 이 보드는 최소 2층 PCB가 필요하다.**

## 아직 검증 안 된 것 (기판 발주 전에 확인)

- **풋프린트는 일반형(placeholder)이다.** 스위치(`SW_Slide_SPDT_Straight_CK_OS102011MS2Q`),
  가변저항(`Potentiometer_Alps_RK09K_Single_Horizontal`), 저항(`R_Axial_DIN0207...P10.16mm`),
  단자대(`TerminalBlock_Phoenix_MKDS-1,5-2...P5.00mm`) 전부 devicemart에서 실제로 산 부품의
  정확한 치수 데이터시트를 대조한 게 아니라 KiCad 표준 라이브러리에서 기능적으로 가장 가까운
  것을 골랐다. 특히 슬라이드 스위치의 실제 핀 배치(어느 핀이 common인지)는 구매한 실물
  데이터시트로 재확인 필요 — 틀리면 스위치가 on/off로 안 동작할 수 있다.
- **보드 크기는 100×100mm로 압축했다**(2026-09-30, 최초 120×130mm 초안에서 축소). 저항↔가변저항
  간격을 좁혔을 때 courtyard 겹침이 나서(가변저항 몸체가 생각보다 큼) 그 구간만 다시 벌려
  DRC 0 위반을 유지했다.
- **가변저항이 듀얼(6핀) 실물이라 보드의 3핀 풋프린트와 안 맞는다.** 시트에서 산 부품은
  WH148 듀얼형(SZH-EP119, 6핀)인데 여기 설계는 단일 3핀 기준이다 — 실제 조립 시 6핀 중
  한쪽 섹션(3핀)만 배선하고 나머지는 두면 되지만, 보드 풋프린트 자체를 듀얼형으로 다시
  맞출지는 결정 필요.

## 파일

| 파일 | 내용 |
|---|---|
| `build_pcb.py` | 보드 생성 스크립트 (pcbnew, 재현 가능) |
| `tyndall_h4_led_driver.kicad_pcb` | 생성된 보드 |
| `tyndall_h4_led_driver.kicad_pro` | 최소 프로젝트 파일 (KiCad에서 열 때 필요) |
| `tyndall_h4_led_driver.png` | 상판 3D 렌더 미리보기 |
| `drc_report3.json` | 최종 DRC 결과 (0 위반) |
