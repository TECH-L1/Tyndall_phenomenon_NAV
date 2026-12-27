# -*- coding: utf-8 -*-
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = openpyxl.load_workbook("Tyndall phenomenon_구매.xlsx")
if "Sheet1" in wb.sheetnames:
    ws = wb["Sheet1"]
    ws.title = "광원구매"
else:
    ws = wb["광원구매"]

FONT = "Arial"
title_font = Font(name=FONT, size=14, bold=True)
legend_font = Font(name=FONT, size=9, italic=True, color="595959")
header_font = Font(name=FONT, size=10, bold=True, color="FFFFFF")
header_fill = PatternFill("solid", fgColor="1F4E78")
section_font = Font(name=FONT, size=10, bold=True)
section_fill = PatternFill("solid", fgColor="D9E1F2")
normal_font = Font(name=FONT, size=10)
estimate_font = Font(name=FONT, size=10, color="0000FF")
formula_font = Font(name=FONT, size=10, color="000000")
fill_in_fill = PatternFill("solid", fgColor="FFFF00")
total_font = Font(name=FONT, size=10, bold=True)
total_fill = PatternFill("solid", fgColor="F2F2F2")
thin = Side(style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical="top")
center = Alignment(horizontal="center", vertical="center", wrap_text=True)
left_top = Alignment(horizontal="left", vertical="top", wrap_text=True)

ws.sheet_view.showGridLines = False

ws["A1"] = "Tyndall phenomenon — 광원(Point-source) 조합 구매 계획"
ws["A1"].font = title_font

ws["A2"] = ("h4_point_source_pnp_feasibility 프로토콜(capture_plan.md) 기준. devicemart.co.kr / compuzone.co.kr "
            "두 곳에서 조합 구매. 브라우저 실시간 접속이 안 돼 '예상단가'는 일반 시세 추정치이며 실제 확인 전 값이다 — "
            "노란 칸이 실제 구매 시 채워 넣을 곳이다.")
ws["A2"].font = legend_font
ws["A2"].alignment = wrap
ws.merge_cells("A2:N2")
ws.row_dimensions[2].height = 32

ws["A4"] = "범례"
ws["A4"].font = Font(name=FONT, size=9, bold=True)
ws["B4"] = "파란 글씨 = 추정치(미확인)"
ws["B4"].font = Font(name=FONT, size=9, color="0000FF")
ws["D4"] = "노란 칸 = 실제 구매 시 채움"
ws["D4"].font = Font(name=FONT, size=9)
ws["D4"].fill = fill_in_fill
ws["G4"] = "검정 글씨 = 수식(자동계산)"
ws["G4"].font = Font(name=FONT, size=9)

HEADER_ROW = 6
headers = ["No.", "분류", "품목명(권장)", "스펙/선정 근거", "수량",
           "devicemart 검색어", "compuzone 검색어",
           "예상단가(원)", "예상소계(원)",
           "실구매처", "실단가(원)", "실소계(원)", "구매링크", "비고"]
widths = [4, 10, 26, 44, 6, 22, 22, 11, 11, 12, 10, 11, 20, 26]
for i, (h, w) in enumerate(zip(headers, widths), start=1):
    col = get_column_letter(i)
    ws.column_dimensions[col].width = w
    c = ws.cell(row=HEADER_ROW, column=i, value=h)
    c.font = header_font
    c.fill = header_fill
    c.alignment = center
    c.border = border

# ---- data rows ----
# (section, item, spec, qty, devicemart_kw, compuzone_kw, est_price, note)
rows = [
    ("SECTION", "광원 (LED 모듈)", None, None, None, None, None, None),
    (1, "광원", "고휘도 적색 LED 모듈 (Red, src_01)",
     "저항 내장형 5–10mm 고휘도 확산형(디퓨즈드) LED 모듈, 3–6V 구동, 시야각 100°+ 권장 — "
     "넓은 시야각이어야 여러 카메라 위치에서 산란 가시성이 확보됨(point_source_map.yaml src_01 색상 ID)",
     2, "LED 모듈 적색 고휘도", "LED 모듈 5mm 레드", 800, "여분 1개 포함 수량 2"),
    (2, "광원", "고휘도 녹색 LED 모듈 (Green, src_02)",
     "위와 동일 스펙, 색상만 Green — src_02 색상 ID",
     2, "LED 모듈 녹색 고휘도", "LED 모듈 그린", 800, "여분 1개 포함 수량 2"),
    (3, "광원", "고휘도 청색 LED 모듈 (Blue, src_03)",
     "위와 동일 스펙, 색상만 Blue — src_03 색상 ID. 청색은 산란(레일리/미) 효율이 높아 "
     "안개 속 시인성이 상대적으로 좋을 것으로 예상되나 전력 소모가 더 큼",
     2, "LED 모듈 파랑 고휘도", "LED 모듈 블루", 900, "여분 1개 포함 수량 2"),
    (4, "광원", "고휘도 백색 LED 모듈 (White, src_04)",
     "위와 동일 스펙, 색상만 White — src_04, 다른 3개와 높이를 다르게 배치해 공면(coplanar) 퇴화 방지",
     2, "LED 모듈 백색 고휘도", "LED 모듈 화이트", 800, "여분 1개 포함 수량 2"),

    ("SECTION", "전원 · 스위치 (광원별 독립 on/off 필수)", None, None, None, None, None, None),
    (5, "전원", "AA 배터리홀더 2구 (스위치 내장형) x4",
     "광원 4개를 개별로 켜고 끌 수 있어야 함(capture_plan.md 4→3→2 occlusion sweep 요구사항) — "
     "낱개 스위치 내장형 홀더로 단순화, LED 모듈 3–6V 요구전압과 매칭(AA 2구 = 3V)",
     4, "배터리홀더 스위치 AA 2구", "건전지홀더 스위치형", 1200, "광원 1개당 1개"),
    (6, "전원", "예비 AA 건전지 (4개입 x 다수)",
     "4개 광원 x 장시간 촬영(clear~high haze 4단계 x 반복) 대비 예비분",
     3, "AA 건전지 4입", "건전지 AA 4구", 3000, "4개입 팩 3개"),

    ("SECTION", "배선 · 부자재", None, None, None, None, None, None),
    (7, "배선", "점퍼케이블 (M-F, 브레드보드용) 세트",
     "LED 모듈 3핀 헤더 ↔ 배터리홀더 리드선 연결용, 극성 반대로 연결 시 손상 방지 위해 미리 검전 필요",
     1, "점퍼케이블 세트 MF", "점퍼와이어 세트", 3000, "20cm 40핀 세트 1개면 충분"),
    (8, "배선", "절연테이프 / 열수축튜브",
     "야외·비공개 산란챔버 환경에서 리드선 접점 절연·고정",
     1, "열수축튜브 세트", "절연테이프", 2000, "소량 세트"),

    ("SECTION", "마운트 · 거치대 (비공선·비공면 배치용)", None, None, None, None, None, None),
    (9, "마운트", "미니 탁상 삼각대 (낮은 높이, 볼헤드형)",
     "src_01/src_02 근거리 좌우 배치용 — capture_plan.md: 근거리 1.5m 깊이, 좌우로 벌림",
     2, "미니 탁상 삼각대", "미니 삼각대 볼헤드", 8000, "src_01, src_02용 2개"),
    (10, "마운트", "높이 조절형 촬영 스탠드 (최대 1m+)",
     "src_04를 나머지 3개와 다른 높이에 배치 — 공면(coplanar) 퇴화 방지(protocol.md B.1)",
     1, "높이조절 촬영스탠드", "카메라 스탠드 높이조절", 15000, "src_04 전용"),
    (11, "마운트", "구조물 고정 클램프 거치대",
     "src_03 원거리(3m 깊이) 배치 — 삼각대 놓기 어려운 위치에 구조물 고정용",
     1, "클램프 거치대 스마트폰", "클램프 거치대", 6000, "src_03 전용"),
]

r = HEADER_ROW + 1
section_rows = []
for row in rows:
    if row[0] == "SECTION":
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=14)
        cell = ws.cell(row=r, column=1, value=row[1])
        cell.font = section_font
        cell.fill = section_fill
        for cidx in range(1, 15):
            ws.cell(row=r, column=cidx).fill = section_fill
            ws.cell(row=r, column=cidx).border = border
        section_rows.append(r)
        r += 1
        continue

    no, cat, item, spec, qty, dm_kw, cz_kw, est_price, note = row
    values = [no, cat, item, spec, qty, dm_kw, cz_kw, est_price, None, None, None, None, None, note]
    for cidx, val in enumerate(values, start=1):
        c = ws.cell(row=r, column=cidx, value=val)
        c.font = normal_font
        c.border = border
        c.alignment = left_top if cidx in (3, 4, 14) else center

    # 예상단가 (H) — estimate, blue
    ws.cell(row=r, column=8).font = estimate_font
    # 예상소계 (I) — formula
    ic = ws.cell(row=r, column=9, value=f"=E{r}*H{r}")
    ic.font = formula_font
    ic.number_format = "#,##0"
    ws.cell(row=r, column=8).number_format = "#,##0"

    # 실구매처(J), 실단가(K), 구매링크(M) — user fill-in, yellow
    for cidx in (10, 11, 13):
        cc = ws.cell(row=r, column=cidx)
        cc.fill = fill_in_fill
    # 실소계 (L) — formula, blank until K filled (will show 0 until then)
    lc = ws.cell(row=r, column=12, value=f"=E{r}*K{r}")
    lc.font = formula_font
    lc.number_format = "#,##0"
    ws.cell(row=r, column=11).number_format = "#,##0"

    r += 1

# ---- total row ----
last_data_row = r - 1
first_item_row = HEADER_ROW + 2  # first row after first SECTION header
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

# ---- notes / assumptions block ----
note_row = r + 2
notes = [
    "가정 및 미확인 사항 (2026-09-28 작성)",
    "1) 예상단가는 devicemart/compuzone 실시간 접속 불가 상태에서 일반 국내 전자부품 시세로 추정한 값이다. 실제 확인 전.",
    "2) LED 모듈 구동전압은 3–6V 가정 — 실제 구매 제품 스펙시트에서 재확인 필요.",
    "3) 시야각(빔각) 100°+ 권장은 '여러 카메라 각도에서 산란 가시성 확보'라는 설계 요구사항에서 역산한 값이며, "
    "특정 제품 스펙을 인용한 것이 아니다.",
    "4) 마운트 높이·배치 구체값은 capture_plan.md의 상대 배치 원칙(근거리 좌우/원거리 깊이/높이 다름)을 따르되, "
    "실제 실험 공간 치수에 맞춰 조정 필요.",
]
for i, n in enumerate(notes):
    cell = ws.cell(row=note_row + i, column=1, value=n)
    cell.font = Font(name=FONT, size=9, bold=(i == 0), color="595959")
    ws.merge_cells(start_row=note_row + i, start_column=1, end_row=note_row + i, end_column=14)

ws.freeze_panes = "A7"

wb.save("Tyndall phenomenon_구매.xlsx")
print("saved. last_data_row=", last_data_row, "total_row=", r)
