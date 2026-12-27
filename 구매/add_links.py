# -*- coding: utf-8 -*-
import openpyxl
from openpyxl.styles import Font, PatternFill

FONT = "Arial"
normal_fill = PatternFill(fill_type=None)
fill_in_fill = PatternFill("solid", fgColor="FFFF00")
link_font = Font(name=FONT, size=10, color="0563C1", underline="single")
note_font = Font(name=FONT, size=8, italic=True, color="808080")

wb = openpyxl.load_workbook("Tyndall phenomenon_구매.xlsx")
ws = wb["광원구매"]

# row -> (link, is_category_link)
links = {
    8:  ("https://www.devicemart.co.kr/goods/catalog?code=000500010006", True),   # LED 모듈 카테고리 (Red)
    9:  ("https://www.devicemart.co.kr/goods/catalog?code=000500010006", True),   # (Green)
    10: ("https://www.devicemart.co.kr/goods/catalog?code=000500010006", True),   # (Blue)
    11: ("https://www.devicemart.co.kr/goods/catalog?code=000500010006", True),   # (White)
    13: ("https://www.devicemart.co.kr/goods/view?no=10889237", False),           # AA 배터리홀더 스위치 내장 [ND725]
    14: ("https://www.devicemart.co.kr/goods/view?no=10843304", False),           # 디맥 알카라인 AA건전지 4개
    19: ("https://www.compuzone.co.kr/product/product_detail.htm?ProductNo=1216585", False),  # 맥세이프 미니 스마트폰 삼각대
    20: ("https://m.compuzone.co.kr/product/product_detail.htm?ProductNo=848397", False),     # LED 링라이트 조명거치대(높이조절)
    21: ("https://m.compuzone.co.kr/product/product_detail.htm?ProductNo=1198986", False),    # 이지마운트 클램프형 높이조절 스탠드
}

for row, (url, is_category) in links.items():
    cell = ws.cell(row=row, column=13, value=url)
    cell.font = link_font
    cell.hyperlink = url
    cell.fill = normal_fill
    if is_category:
        n = ws.cell(row=row, column=14).value or ""
        ws.cell(row=row, column=14, value=(n + " / 카테고리 링크 — 정확한 색상·SKU는 목록에서 직접 선택").strip(" /"))
        ws.cell(row=row, column=14).font = Font(name=FONT, size=9)

# rows 16(jumper cable), 17(insulation) — no verified link found, leave yellow + note
for row in (16, 17):
    ws.cell(row=row, column=13).fill = fill_in_fill
    n = ws.cell(row=row, column=14).value or ""
    ws.cell(row=row, column=14, value=(n + " / 검증된 링크 못 찾음 — 직접 검색 필요").strip(" /"))
    ws.cell(row=row, column=14).font = Font(name=FONT, size=9)

# add a dated provenance note
note_row = ws.max_row + 2
c = ws.cell(row=note_row, column=1,
            value="링크 출처 (2026-09-29): 브라우저 실시간 접속 불가 상태에서 WebSearch로 devicemart.co.kr / "
                  "compuzone.co.kr 도메인 한정 검색해 확인한 결과다. 파란 밑줄 링크는 실제 존재를 검색으로 확인한 "
                  "페이지이며, 그중 카테고리 링크는 정확한 색상/SKU를 사용자가 직접 골라야 한다. 가격·재고는 "
                  "이 검색으로 확인되지 않아 여전히 실단가(K열) 확인이 필요하다.")
c.font = note_font
ws.merge_cells(start_row=note_row, start_column=1, end_row=note_row, end_column=14)
ws.row_dimensions[note_row].height = 30

wb.save("Tyndall phenomenon_구매.xlsx")
print("done")
