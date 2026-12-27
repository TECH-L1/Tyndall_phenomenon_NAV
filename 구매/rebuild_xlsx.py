# -*- coding: utf-8 -*-
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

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
note_font = Font(name=FONT, size=8, italic=True, color="808080")
thin = Side(style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
center = Alignment(horizontal="center", vertical="center", wrap_text=True)
left_top = Alignment(horizontal="left", vertical="top", wrap_text=True)

HEADER_ROW = 6

# ---- clear everything from row 7 down (old item rows + old notes) ----
max_row = ws.max_row + 5
# unmerge any leftover merges below header FIRST (values are read-only on MergedCell)
for rng in list(ws.merged_cells.ranges):
    if rng.min_row > HEADER_ROW:
        ws.unmerge_cells(str(rng))
for r in range(HEADER_ROW + 1, max_row + 1):
    for c in range(1, 15):
        cell = ws.cell(row=r, column=c)
        cell.value = None
        cell.font = normal_font
        cell.fill = normal_fill
        cell.border = Border()
        cell.hyperlink = None
        cell.alignment = Alignment()

# row, kind, ...
# item tuple: (no, cat, item, spec, qty, dm_kw, cz_kw, est_price, note, link)
rows = [
    ("SECTION", "광원 (10mm 고휘도 LED, 낱개 + 저항 방식 — 모듈형 대신 채택)"),
    (1, "광원", "10파이 LED 고휘도 [투명/빨강] [10R3UC02] (src_01)",
     "Vf≈2.1V, 20mA. 5V 공급 기준 저항 약 150Ω 권장(막대저항 키트의 220Ω으로 대체 가능, 밝기는 다소 낮아짐)",
     3, "10파이 LED 고휘도 빨강", "-", 850, "검색으로 실제 상품 확인함. 여분 포함 수량 3",
     "https://www.devicemart.co.kr/goods/view?no=2691"),
    (2, "광원", "10파이 LED [10G3HD00] 녹색 (src_02)",
     "Vf≈3.2V, 20mA. 5V 공급 기준 저항 약 90Ω 권장(220Ω 대체 시 더 어두움)",
     3, "10파이 LED 녹색", "-", 850, "검색으로 실제 상품 확인함. 여분 포함 수량 3",
     "https://www.devicemart.co.kr/goods/view?no=2687"),
    (3, "광원", "10파이 LED 고휘도 [투명/파랑] [10B3UC02] (src_03)",
     "Vf≈3.2V, 20mA, 80mW. 상품명/코드는 검색으로 확인했으나 정확한 goods/view 링크를 못 찾음 — "
     "devicemart 검색창에 '10B3UC02' 입력해 직접 확인 필요",
     3, "10B3UC02", "-", 850, "링크 미확인 — 코드로 직접 검색", None),
    (4, "광원", "10파이 LED 고휘도 [투명/백색] [010C3UC020] (src_04)",
     "Vf≈3.2V, 20mA. src_04는 나머지 3개와 다른 높이에 배치(공면 퇴화 방지)",
     3, "10파이 LED 고휘도 백색", "-", 850, "검색으로 실제 상품 확인함. 여분 포함 수량 3",
     "https://www.devicemart.co.kr/goods/view?no=2689"),

    ("SECTION", "저항 (전류 제한, LED 4색 공용)"),
    (5, "저항", "아두이노 막대저항 키트 [KIT050014] (220Ω/470Ω/1K/4.7K/10K, 각 50개)",
     "220Ω 사용 시 Red 약 13mA, Green/Blue/White 약 8mA로 목표 20mA보다 어둡게 구동됨(안전 방향 — 소손 위험 없음). "
     "더 밝게 하려면 100~150Ω 저항을 별도 구매 필요",
     1, "막대저항 키트 220 470 1K", "-", 4500, "검색으로 실제 상품 확인함. 1세트로 4색 전부 커버",
     "https://www.devicemart.co.kr/goods/view?no=1385274"),

    ("SECTION", "전원 · 스위치 (광원별 독립 on/off 필수 — USB 방식으로 변경)"),
    (6, "전원", "USB 전원 케이블 (2선/제작용, 스위치 ON/OFF) [BB183] x4",
     "AA 배터리(3V) 대신 채택 — Green/Blue/White(Vf≈3.2V)는 2xAA로 전압 여유가 부족해 방전 시 꺼질 위험이 있음. "
     "USB 5V는 여유 있고, 케이블 자체에 인라인 스위치가 있어 광원별 개별 on/off가 됨(capture_plan.md 4→3→2 occlusion sweep 요구사항)",
     4, "USB 전원 케이블 스위치 제작용", "USB 전원 스위치 케이블", 3500, "검색으로 실제 상품 확인함. 광원 1개당 1개, 반대쪽 2선을 저항+LED에 직결",
     "https://www.devicemart.co.kr/goods/view?no=10913989"),
    (7, "전원", "HDTOP USB 5포트 DC 5V 6.5A 멀티어댑터 [HT-5V65]",
     "광원 4개(+예비 1포트)를 한 콘센트에서 동시에 공급 — 포트별 전류는 충분(6.5A/5포트), "
     "개별 on/off는 각 USB 스위치케이블이 담당",
     1, "USB 멀티어댑터 5포트 5V", "USB 멀티 충전기 5포트", 15000, "검색으로 실제 상품 확인함",
     "https://www.devicemart.co.kr/goods/view?no=12235828"),

    ("SECTION", "배선 · 부자재"),
    (8, "배선", "절연테이프 / 열수축튜브",
     "USB 케이블 2선-저항-LED 접점 절연·고정(솔더링 또는 압착 후 마감)",
     1, "열수축튜브 세트", "절연테이프", 2000, "검증된 링크 못 찾음 — 직접 검색 필요", None),

    ("SECTION", "마운트 · 거치대 (비공선·비공면 배치용)"),
    (9, "마운트", "맥세이프 미니 스마트폰 삼각대",
     "src_01/src_02 근거리 좌우 배치용 — capture_plan.md: 근거리 1.5m 깊이, 좌우로 벌림. "
     "실제로는 스마트폰 대신 LED+저항 뭉치를 마운트 헤드에 고정(케이블타이 등 추가 고정 필요)",
     2, "미니 삼각대", "맥세이프 미니 삼각대", 12000, "검색으로 실제 상품 확인함",
     "https://www.compuzone.co.kr/product/product_detail.htm?ProductNo=1216585"),
    (10, "마운트", "지손 LED 링라이트 JS-501 조명거치대 (높이조절)",
     "src_04를 나머지 3개와 다른 높이에 배치 — 공면(coplanar) 퇴화 방지(protocol.md B.1). "
     "링라이트 본체 대신 거치대만 사용, 헤드에 LED 고정",
     1, "높이조절 촬영스탠드", "링라이트 조명거치대", 25000, "검색으로 실제 상품 확인함",
     "https://m.compuzone.co.kr/product/product_detail.htm?ProductNo=848397"),
    (11, "마운트", "이지마운트 클램프형 높이조절 스탠드 [EZ SCM-01]",
     "src_03 원거리(3m 깊이) 배치 — 삼각대 놓기 어려운 위치에 구조물 고정용",
     1, "클램프 거치대 높이조절", "이지마운트 클램프 스탠드", 18000, "검색으로 실제 상품 확인함",
     "https://m.compuzone.co.kr/product/product_detail.htm?ProductNo=1198986"),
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
    "가정 및 미확인 사항 (2026-09-29 갱신)",
    "1) 전원 방식을 AA 배터리에서 USB(5V)로 변경함 — 2xAA(3V)는 Green/Blue/White LED의 Vf(약 3.2V)보다 낮아 "
    "방전 시 점등이 불안정해질 수 있어 재설계함.",
    "2) 저항값 220Ω(막대저항 키트)은 소손 방지를 우선한 보수적 값이며, 목표 20mA보다 어둡게 구동된다. "
    "안개 산란 가시성이 부족하면 100~150Ω으로 교체 검토.",
    "3) 파란색 LED[10B3UC02]는 상품명/스펙은 검색으로 확인했으나 정확한 상품 페이지 링크를 찾지 못했다 — "
    "지어내지 않고 코드로 직접 검색하도록 남겨둠.",
    "4) 마운트 3종(삼각대/링라이트 거치대/클램프 스탠드)은 본래 카메라·조명용 제품이라 LED 고정에는 "
    "케이블타이 등 추가 고정具가 필요할 수 있다.",
    "5) 가격은 검색 시점(2026-09-29) 기준 확인된 값이 있으면 그 값, 없으면 일반 시세 추정치다 — "
    "실제 결제 전 사이트에서 재확인 필요(K열).",
]
for i, n in enumerate(notes):
    cell = ws.cell(row=note_row + i, column=1, value=n)
    cell.font = Font(name=FONT, size=9, bold=(i == 0), color="595959")
    ws.merge_cells(start_row=note_row + i, start_column=1, end_row=note_row + i, end_column=14)

wb.save("Tyndall phenomenon_구매.xlsx")
print("saved. last_data_row=", last_data_row, "total_row=", r)
