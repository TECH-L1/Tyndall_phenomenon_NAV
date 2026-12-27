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
note_font = Font(name=FONT, size=8, italic=True, color="808080")
thin = Side(style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
center = Alignment(horizontal="center", vertical="center", wrap_text=True)
left_top = Alignment(horizontal="left", vertical="top", wrap_text=True)

HEADER_ROW = 6

# ---- clear everything from row 7 down ----
max_row = ws.max_row + 5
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

# (no, cat, item, spec, qty, dm_kw, cz_kw, est_price, note, link)
rows = [
    ("SECTION", "광원 (10mm 고휘도 LED, 낱개 + 저항 방식)"),
    (1, "광원", "10파이 LED 고휘도 [투명/빨강] [10R3UC02] (src_01)",
     "Vf≈2.1V, 20mA. 6V 공급 기준 저항 약 195Ω 권장(220Ω 저항 키트로 충분)",
     3, "10파이 LED 고휘도 빨강", "-", 850, "검색으로 실제 상품 확인함. 여분 포함 수량 3",
     "https://www.devicemart.co.kr/goods/view?no=2691"),
    (2, "광원", "10파이 LED [10G3HD00] 녹색 (src_02)",
     "Vf≈3.2V, 20mA. 6V 공급 기준 저항 약 140Ω 권장(220Ω 저항 키트로 충분)",
     3, "10파이 LED 녹색", "-", 850, "검색으로 실제 상품 확인함. 여분 포함 수량 3",
     "https://www.devicemart.co.kr/goods/view?no=2687"),
    (3, "광원", "10파이 LED 고휘도 [투명/파랑] [10B3UC02] (src_03)",
     "Vf≈3.2V, 20mA, 80mW. 사용자가 직접 링크 확인함",
     3, "10B3UC02", "-", 850, "사용자가 직접 확인함(2026-09-29)",
     "https://www.devicemart.co.kr/goods/view?no=2690"),
    (4, "광원", "10파이 LED 고휘도 [투명/백색] [010C3UC020] (src_04)",
     "Vf≈3.2V, 20mA. src_04는 나머지 3개와 다른 높이에 배치(공면 퇴화 방지)",
     3, "10파이 LED 고휘도 백색", "-", 850, "검색으로 실제 상품 확인함. 여분 포함 수량 3",
     "https://www.devicemart.co.kr/goods/view?no=2689"),

    ("SECTION", "저항 · 밝기조절 (전류 제한 + 가변, LED 4색 공용)"),
    (5, "저항", "아두이노 막대저항 키트 [KIT050014] (220Ω/470Ω/1K/4.7K/10K, 각 50개)",
     "220Ω을 안전 하한선 고정저항으로 사용 — 이 값 아래로는 절대 안 내려가서 소손 위험 없음",
     1, "막대저항 키트 220 470 1K", "-", 4500, "검색으로 실제 상품 확인함. 1세트로 4색 전부 커버",
     "https://www.devicemart.co.kr/goods/view?no=1385274"),
    (6, "밝기조절", "듀얼 가변저항 WH148 B102 1kΩ (휠/노브형) [SZH-EP119] x4",
     "고정 220Ω과 직렬 추가 — 총 저항 220~1220Ω 범위에서 휠로 밝기 조절(최대=현재와 동일 밝기, "
     "최소=더 어둡게). 듀얼(6핀) 제품이지만 한쪽 섹션(3핀)만 배선하면 광원 1개당 1개로 충분",
     4, "가변저항 WH148 1K 노브", "-", 1200, "검색으로 실제 상품 확인함(듀얼형, 한 섹션만 사용)",
     "https://www.devicemart.co.kr/goods/view?no=1386442"),

    ("SECTION", "전원 · 스위치 (광원별 독립 on/off, 건전지 방식)"),
    (7, "전원", "AA배터리 건전지홀더 2선전원스위치형 (4구, 6V, 스위치 포함)",
     "4셀 직렬 6V — Green/Blue/White(Vf≈3.2V)도 여유 확보. 광원마다 독립 홀더라 개별 on/off 가능, "
     "거리 제약 없어 src_03(3m) 연장케이블도 불필요. 셀 수 4구 확인함(2026-09-30, 사용자 확인)",
     4, "AA 배터리홀더 4구 스위치", "-", 1500, "검색+사용자 확인. 셀 4구=1세트, 수량 4는 광원 개수만큼",
     "https://www.devicemart.co.kr/goods/view?no=3101"),
    (8, "전원", "디맥 알카라인 AA건전지 4개입 (KC인증)",
     "광원 4개 x 4셀 = 16셀 필요 + 예비. 4개입 팩 5개면 20셀 확보(예비 4셀)",
     5, "AA 건전지 4개입", "-", 3000, "검색으로 실제 상품 확인함",
     "https://www.devicemart.co.kr/goods/view?no=10843304"),

    ("SECTION", "배선 · 부자재"),
    (9, "배선", "절연테이프 / 열수축튜브",
     "배터리홀더-저항-가변저항-LED 접점 절연·고정(솔더링 또는 압착 후 마감)",
     1, "열수축튜브 세트", "절연테이프", 2000, "검증된 링크 못 찾음 — 직접 검색 필요", None),

    ("SECTION", "마운트 · 거치대 (비공선·비공면 배치용)"),
    (10, "마운트", "맥세이프 미니 스마트폰 삼각대",
     "src_01/src_02 근거리 좌우 배치용 — capture_plan.md: 근거리 1.5m 깊이, 좌우로 벌림. "
     "실제로는 스마트폰 대신 LED+저항 뭉치를 마운트 헤드에 고정(케이블타이 등 추가 고정 필요)",
     2, "미니 삼각대", "맥세이프 미니 삼각대", 12000, "검색으로 실제 상품 확인함",
     "https://www.compuzone.co.kr/product/product_detail.htm?ProductNo=1216585"),
    (11, "마운트", "지손 LED 링라이트 JS-501 조명거치대 (높이조절)",
     "src_04를 나머지 3개와 다른 높이에 배치 — 공면(coplanar) 퇴화 방지(protocol.md B.1). "
     "링라이트 본체 대신 거치대만 사용, 헤드에 LED 고정",
     1, "높이조절 촬영스탠드", "링라이트 조명거치대", 25000, "검색으로 실제 상품 확인함",
     "https://m.compuzone.co.kr/product/product_detail.htm?ProductNo=848397"),
    (12, "마운트", "이지마운트 클램프형 높이조절 스탠드 [EZ SCM-01]",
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
    "가정 및 미확인 사항 (2026-09-30 갱신)",
    "1) 전원은 AA배터리(4구/6V) 방식 — Green/Blue/White Vf(약 3.2V)보다 여유 있게 220Ω 기준 약 12.7mA 구동.",
    "2) 밝기조절용 가변저항(WH148 1kΩ)을 220Ω과 직렬 추가 — 최대밝기(220Ω)~최소밝기(1220Ω) 범위, "
    "220Ω 밑으로는 못 내려가 소손 위험 없음. 듀얼(6핀) 제품이라 한쪽 섹션(3핀)만 배선하면 됨.",
    "3) 파란색 LED[10B3UC02] 링크는 사용자가 직접 확인함(no=2690).",
    "4) 마운트 3종(삼각대/링라이트 거치대/클램프 스탠드)은 본래 카메라·조명용 제품이라 LED 고정에는 "
    "케이블타이 등 추가 고정구가 필요할 수 있다.",
    "5) 가격은 검색 시점 기준 확인된 값이 있으면 그 값, 없으면 일반 시세 추정치다 — "
    "실제 결제 전 사이트에서 재확인 필요(K열).",
]
for i, n in enumerate(notes):
    cell = ws.cell(row=note_row + i, column=1, value=n)
    cell.font = Font(name=FONT, size=9, bold=(i == 0), color="595959")
    ws.merge_cells(start_row=note_row + i, start_column=1, end_row=note_row + i, end_column=14)

wb.save("Tyndall phenomenon_구매.xlsx")
print("saved. last_data_row=", last_data_row, "total_row=", r)
