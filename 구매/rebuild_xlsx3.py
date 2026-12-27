# -*- coding: utf-8 -*-
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.load_workbook("Tyndall phenomenon_구매.xlsx")
ws = wb["광원구매"]

FONT = "Arial"
header_font = Font(name=FONT, size=10, bold=True, color="FFFFFF")
header_fill = PatternFill("solid", fgColor="1F4E78")
section_font = Font(name=FONT, size=10, bold=True)
section_fill = PatternFill("solid", fgColor="D9E1F2")
normal_font = Font(name=FONT, size=10)
estimate_font = Font(name=FONT, size=10, color="0000FF")
formula_font = Font(name=FONT, size=10, color="000000")
fill_in_fill = PatternFill("solid", fgColor="FFFF00")
normal_fill = PatternFill(fill_type=None)
link_font = Font(name=FONT, size=10, color="0563C1", underline="single")
total_font = Font(name=FONT, size=10, bold=True)
total_fill = PatternFill("solid", fgColor="F2F2F2")
thin = Side(style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
left_top = Alignment(horizontal="left", vertical="top", wrap_text=True)
center = Alignment(horizontal="center", vertical="center", wrap_text=True)

HEADER_ROW = 6

for rng in list(ws.merged_cells.ranges):
    if rng.min_row > HEADER_ROW:
        ws.unmerge_cells(str(rng))
max_row = ws.max_row + 5
for r in range(HEADER_ROW + 1, max_row + 1):
    for c in range(1, 15):
        cell = ws.cell(row=r, column=c)
        cell.value = None
        cell.font = normal_font
        cell.fill = normal_fill
        cell.border = Border()
        cell.hyperlink = None
        cell.alignment = Alignment()

rows = [
    ("SECTION", "광원 (10mm 고휘도 LED, 낱개 + 저항 방식, 4색 전부)"),
    (1, "광원", "10파이 LED 고휘도 [투명/빨강] [10R3UC02] (src_01)",
     "Vf≈2.1V, 20mA", 3, "10파이 LED 고휘도 빨강", "-", 850,
     "검색으로 실제 상품 확인함. 여분 포함 수량 3", "https://www.devicemart.co.kr/goods/view?no=2691"),
    (2, "광원", "10파이 LED [10G3HD00] 녹색 (src_02)",
     "Vf≈3.2V, 20mA", 3, "10파이 LED 녹색", "-", 850,
     "검색으로 실제 상품 확인함. 여분 포함 수량 3", "https://www.devicemart.co.kr/goods/view?no=2687"),
    (3, "광원", "10파이 LED 고휘도 [투명/파랑] [10B3UC02] (src_03)",
     "Vf≈3.2V, 20mA, 80mW", 3, "10B3UC02", "-", 850,
     "사용자가 직접 링크 확인함(2026-09-29)", "https://www.devicemart.co.kr/goods/view?no=2690"),
    (4, "광원", "10파이 LED 고휘도 [투명/백색] [010C3UC020] (src_04)",
     "Vf≈3.2V, 20mA. src_04는 다른 3개와 높이 다르게 배치(공면 퇴화 방지)",
     3, "10파이 LED 고휘도 백색", "-", 850,
     "검색으로 실제 상품 확인함. 여분 포함 수량 3", "https://www.devicemart.co.kr/goods/view?no=2689"),

    ("SECTION", "저항 · 밝기조절 (채널별, LED 4개 공용 부품)"),
    (5, "저항", "아두이노 막대저항 키트 [KIT050014] (220Ω 등, 각 50개)",
     "220Ω을 채널별 안전 하한 고정저항으로 사용", 1, "막대저항 키트 220 470 1K", "-", 4500,
     "검색으로 실제 상품 확인함. 1세트로 4채널 전부 커버",
     "https://www.devicemart.co.kr/goods/view?no=1385274"),
    (6, "밝기조절", "듀얼 가변저항 WH148 B102 1kΩ (휠/노브형) [SZH-EP119] x4",
     "채널별 1개, 220Ω과 직렬 — 총 220~1220Ω 범위에서 밝기 조절", 4, "가변저항 WH148 1K 노브", "-", 1200,
     "검색으로 실제 상품 확인함(듀얼형, 한 섹션만 사용)",
     "https://www.devicemart.co.kr/goods/view?no=1386442"),

    ("SECTION", "전원 (단일 배터리 + 채널별 개별 스위치로 재구성, 2026-09-30)"),
    (7, "전원", "AA배터리 건전지홀더 2선전원스위치형 (4구, 6V, 스위치 포함) x1",
     "4개→1개로 통합: 광원 4개를 공용 배터리 1개에서 분배. 홀더 내장 스위치는 전체 마스터 on/off로 사용, "
     "채널별 개별 on/off는 아래 슬라이드 스위치가 담당. 최대 전류 4x20mA=80mA로 4구 홀더 용량 내 여유",
     1, "AA 배터리홀더 4구 스위치", "-", 1500, "기존 4개에서 1개로 감소",
     "https://www.devicemart.co.kr/goods/view?no=3101"),
    (8, "전원", "전원분배 단자대 (입력1, 출력4) [SZH-CP005] x2",
     "배터리 (+)와 (-) 각각을 4채널로 분배 — 극이 2개라 단자대도 2개 필요(양극용 1개, 음극용 1개). "
     "660V/30A 정격이라 우리 mA 단위 전류엔 여유가 매우 큼",
     2, "전원분배 단자대 입력1 출력4", "-", 3000, "검색으로 실제 상품 확인함. 신규 추가",
     "https://www.devicemart.co.kr/goods/view?no=12533271"),
    (9, "전원", "SPDT 슬라이드 스위치 [COM-09609] x4",
     "채널(광원)별 개별 on/off 담당 — 3핀 중 2핀만 사용해 SPST처럼 배선. "
     "capture_plan.md의 4→3→2 occlusion sweep 요구사항을 충족시키는 핵심 부품",
     4, "슬라이드 스위치 소형", "-", 800, "검색으로 실제 상품 확인함. 신규 추가",
     "https://www.devicemart.co.kr/goods/view?no=15845947"),
    (10, "전원", "디맥 알카라인 AA건전지 4개입 (KC인증) x2",
     "홀더가 1개(4셀)로 줄어 필요 셀 수도 감소 — 4셀 사용 + 4셀 예비 = 8셀(2팩)",
     2, "AA 건전지 4개입", "-", 3000, "기존 5팩에서 2팩으로 감소",
     "https://www.devicemart.co.kr/goods/view?no=10843304"),

    ("SECTION", "배선 · 부자재 (장거리 배치 대응)"),
    (11, "배선", "케이블메이트 50C 스피커케이블 20M [SPO007] (2심)",
     "중앙 단자대에서 광원 4개(최대 src_03 약 3m 거리)까지 가지배선 — 2심이라 (+)(-) 한 번에 배선됨. "
     "4채널 왕복 배선 감안해 20M로 여유 확보(10M는 부족할 수 있음)",
     1, "스피커케이블 20M 2심", "-", 8000, "검색으로 실제 상품 확인함. 신규 추가",
     "https://www.devicemart.co.kr/goods/view?no=1354139"),
    (12, "배선", "절연테이프 / 열수축튜브",
     "단자대·스위치·저항·LED 접점 다수 — 배선점이 늘어나 기존보다 더 필요",
     2, "열수축튜브 세트", "절연테이프", 2000, "검증된 링크 못 찾음 — 직접 검색 필요. 배선점 증가로 수량 2로 상향", None),
]

r = HEADER_ROW + 1
for row in rows:
    if row[0] == "SECTION":
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=14)
        cell = ws.cell(row=r, column=1, value=row[1])
        cell.font = section_font
        cell.fill = section_fill
        for cidx in range(1, 15):
            ws.cell(row=r, column=cidx).fill = section_fill
            ws.cell(row=r, column=cidx).border = border
        r += 1
        continue

    no, cat, item, spec, qty, dm_kw, cz_kw, est_price, note, link = row
    values = [no, cat, item, spec, qty, dm_kw, cz_kw, est_price, None, None, None, None, link, note]
    for cidx, val in enumerate(values, start=1):
        c = ws.cell(row=r, column=cidx, value=val)
        c.font = normal_font
        c.border = border
        c.alignment = left_top if cidx in (3, 4, 14) else center

    ws.cell(row=r, column=8).font = estimate_font
    ws.cell(row=r, column=8).number_format = "#,##0"
    ic = ws.cell(row=r, column=9, value=f"=E{r}*H{r}")
    ic.font = formula_font
    ic.number_format = "#,##0"
    for cidx in (10, 11):
        ws.cell(row=r, column=cidx).fill = fill_in_fill
    lc = ws.cell(row=r, column=12, value=f"=E{r}*K{r}")
    lc.font = formula_font
    lc.number_format = "#,##0"
    ws.cell(row=r, column=11).number_format = "#,##0"
    mcell = ws.cell(row=r, column=13)
    if link:
        mcell.value = link
        mcell.font = link_font
        mcell.hyperlink = link
        mcell.fill = normal_fill
    else:
        mcell.fill = fill_in_fill
    r += 1

last_data_row = r - 1
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
tc = ws.cell(row=r, column=1, value="합계")
tc.font = total_font
tc.alignment = Alignment(horizontal="right", vertical="center")
for cidx in range(1, 15):
    ws.cell(row=r, column=cidx).fill = total_fill
    ws.cell(row=r, column=cidx).border = border
sum_i = ws.cell(row=r, column=9, value=f"=SUM(I{HEADER_ROW+1}:I{last_data_row})")
sum_i.font = total_font
sum_i.number_format = "#,##0"
sum_l = ws.cell(row=r, column=12, value=f"=SUM(L{HEADER_ROW+1}:L{last_data_row})")
sum_l.font = total_font
sum_l.number_format = "#,##0"

note_row = r + 2
notes = [
    "가정 및 미확인 사항 (2026-09-30 갱신 v3)",
    "1) 전원 구조를 '광원별 독립 배터리 4개'에서 '중앙 배터리 1개 + 단자대 분배 + 채널별 슬라이드 스위치 4개'로 "
    "재구성함 — 배터리·홀더 비용은 줄고, 개별 on/off(occlusion sweep 요구사항)는 스위치가 그대로 담당.",
    "2) 광원 간 거리가 멀어질 수 있어(src_03 약 3m) 중앙 단자대~광원 간 배선은 20M 2심 스피커케이블로 확보함 — "
    "실제 배치 거리 합이 20M를 넘으면 추가 구매 필요.",
    "3) 단자대(SZH-CP005)는 극(+/-)당 1개씩 필요해 수량을 2로 잡음 — 1개만 사면 한쪽 극만 분배됨에 주의.",
    "4) 슬라이드 스위치는 3핀(SPDT)이지만 2핀만 사용해 SPST처럼 배선 — 나머지 1핀은 미사용.",
    "5) 파란색 LED[10B3UC02] 링크는 사용자가 직접 확인함(no=2690).",
    "6) 마운트는 이번 구매에서 제외함(2026-09-30) — 핵심 전자부품만 우선 구매. 보류 목록은 "
    "research-log.md/capture_plan.md 쪽에서 별도 관리 필요.",
    "7) 가격은 검색 시점 기준 확인된 값이 있으면 그 값, 없으면 일반 시세 추정치다 — 실제 결제 전 재확인 필요(K열).",
]
for i, n in enumerate(notes):
    cell = ws.cell(row=note_row + i, column=1, value=n)
    cell.font = Font(name=FONT, size=9, bold=(i == 0), color="595959")
    ws.merge_cells(start_row=note_row + i, start_column=1, end_row=note_row + i, end_column=14)

wb.save("Tyndall phenomenon_구매.xlsx")
print("saved. last_data_row=", last_data_row, "total_row=", r)
