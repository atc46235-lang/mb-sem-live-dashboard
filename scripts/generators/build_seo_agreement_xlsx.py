from pathlib import Path
import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

OUT_XLSX = Path("/home/antigravity/MB_HK_SEO_Service_Agreement_OrderForm.xlsx")
LOGO_PATH = Path("/home/antigravity/MB_Multibyte_Info_Logo_HD.png")

wb = openpyxl.Workbook()

# Palette
C_NAVY = "0F172A"
C_BRAND = "8B0E7B"
C_BLUE = "1D63DC"
C_BLUE_SOFT = "EFF6FF"
C_GREEN = "15803D"
C_GREEN_SOFT = "F0FDF4"
C_PURPLE_SOFT = "FAF5FF"
C_AMBER_SOFT = "FFFBEB"
C_AMBER = "B45309"
C_SLATE = "334155"
C_MUTED = "64748B"
C_LIGHT = "F8FAFC"
C_BORDER = "CBD5E1"
C_WHITE = "FFFFFF"

FONT_NAME = "Arial"

thin_side = Side(style="thin", color=C_BORDER)
med_navy = Side(style="medium", color=C_NAVY)
med_blue = Side(style="medium", color=C_BLUE)
border_cell = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
border_bottom = Border(bottom=Side(style="thin", color=C_NAVY))

fill_navy = PatternFill("solid", fgColor=C_NAVY)
fill_brand = PatternFill("solid", fgColor=C_BRAND)
fill_blue = PatternFill("solid", fgColor=C_BLUE)
fill_blue_soft = PatternFill("solid", fgColor=C_BLUE_SOFT)
fill_green_soft = PatternFill("solid", fgColor=C_GREEN_SOFT)
fill_purple_soft = PatternFill("solid", fgColor=C_PURPLE_SOFT)
fill_amber_soft = PatternFill("solid", fgColor=C_AMBER_SOFT)
fill_light = PatternFill("solid", fgColor=C_LIGHT)
fill_white = PatternFill("solid", fgColor=C_WHITE)

def style_range(ws, cell_range, font=None, fill=None, border=None, alignment=None, num_format=None):
    for row in ws[cell_range]:
        for cell in row:
            if font: cell.font = font
            if fill: cell.fill = fill
            if border: cell.border = border
            if alignment: cell.alignment = alignment
            if num_format: cell.number_format = num_format

def sec_header(ws, row_idx, max_col, title, fill=fill_navy):
    ws.merge_cells(start_row=row_idx, start_column=1, end_row=row_idx, end_column=max_col)
    c = ws.cell(row=row_idx, column=1, value=title)
    c.font = Font(name=FONT_NAME, size=10.5, bold=True, color=C_WHITE)
    c.fill = fill
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row_idx].height = 24

# ==============================================================================
# SHEET 1: 1_Service_Agreement_SignOff (Executive 1-Page Order & Sign-Off)
# ==============================================================================
ws1 = wb.active
ws1.title = "1_Service_Agreement_SignOff"
ws1.views.sheetView[0].showGridLines = False

col_widths_1 = {1: 5, 2: 24, 3: 34, 4: 15, 5: 15, 6: 13, 7: 16}
for col_i, w in col_widths_1.items():
    ws1.column_dimensions[get_column_letter(col_i)].width = w

# Top Title Banner
ws1.merge_cells("A1:E1")
ws1["A1"] = "HONG KONG SEO GROWTH SERVICE AGREEMENT & ORDER FORM"
ws1["A1"].font = Font(name=FONT_NAME, size=15, bold=True, color=C_WHITE)
ws1["A1"].fill = fill_navy
ws1["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws1.merge_cells("F1:G2")
ws1["F1"].fill = fill_white
ws1["F1"].border = border_cell

ws1.merge_cells("A2:E2")
ws1["A2"] = "Optional Add-On Service (Strictly Separate from Current Google SEM Retainer)  |  Ref: MB-SEO-2026-01"
ws1["A2"].font = Font(name=FONT_NAME, size=9.5, bold=True, color="E2E8F0")
ws1["A2"].fill = fill_brand
ws1["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws1.row_dimensions[1].height = 30
ws1.row_dimensions[2].height = 22

if LOGO_PATH.exists():
    img = XLImage(str(LOGO_PATH))
    img.height = 58
    img.width = int(58 * (766 / 568))
    ws1.add_image(img, "F1")

# Party Information Grid
ws1.row_dimensions[3].height = 8
meta_rows = [
    ("Client (Party A):", "MB 博元訊息 (Multibyte Info Technology Limited)", "Proposal Date:", "22 December 2026"),
    ("Target Domains:", "multi-byte.com  /  mall.multi-byte.com  /  multibyte.com", "Service Provider:", "Anson Tung (Digital Search Strategy)"),
    ("Product Focus:", "HK$48 & HK$90 Physical SIM Plans & Number Port-In (攜號轉台)", "Service Boundary:", "Optional SEO Add-On (Excl. SEM & eSIM)"),
]
for i, (l1, v1, l2, v2) in enumerate(meta_rows, start=4):
    ws1.row_dimensions[i].height = 24
    ws1.merge_cells(start_row=i, start_column=1, end_row=i, end_column=2)
    ws1.merge_cells(start_row=i, start_column=3, end_row=i, end_column=4)
    ws1.merge_cells(start_row=i, start_column=6, end_row=i, end_column=7)
    ws1.cell(i, 1, l1).font = Font(name=FONT_NAME, size=9.5, bold=True, color=C_SLATE)
    ws1.cell(i, 3, v1).font = Font(name=FONT_NAME, size=9.5, bold=(i == 4), color=C_NAVY)
    ws1.cell(i, 5, l2).font = Font(name=FONT_NAME, size=9.5, bold=True, color=C_SLATE)
    ws1.cell(i, 6, v2).font = Font(name=FONT_NAME, size=9.5, bold=(i == 5), color=C_NAVY)
    for col_i in range(1, 8):
        c = ws1.cell(i, col_i)
        c.fill = fill_light if col_i in (1, 2, 5) else fill_white
        c.border = border_cell
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1 if col_i in (1, 3, 5, 6) else 0)

ws1.row_dimensions[7].height = 10

# SECTION 1: PACKAGE SELECTION & PRICING
sec_header(ws1, 8, 7, "1. SERVICE PACKAGE SELECTION, DURATION & FEE SCHEDULE  (Tick One Option Below)")

headers_1 = ["Tick", "Service Option", "Core Deliverables Included", "Duration", "Unit Fee (HKD)", "Months", "Total Fee (HKD)"]
ws1.row_dimensions[9].height = 24
for col_i, h in enumerate(headers_1, start=1):
    c = ws1.cell(9, col_i, h)
    c.font = Font(name=FONT_NAME, size=9.2, bold=True, color=C_NAVY)
    c.fill = fill_blue_soft
    c.border = border_cell
    c.alignment = Alignment(horizontal="center" if col_i in (1, 4, 5, 6, 7) else "left", vertical="center", wrap_text=True)

pkg_rows = [
    ("[  ]", "Option A: SEO Foundation Setup\n(One-Off Sprint)", "Technical SEO Audit + GSC & 18-KW Live Dashboard Setup + On-Page/Schema for HK$48/90 Pages + 2 Tier-1 Hubs + '實名登記' Quick Lift", "4 Weeks", 15000, 1, "=E10*F10"),
    ("[✓]", "Option B: HK SEO Growth Retainer\n(RECOMMENDED)", "Full Foundation Included + 18-Keyword Target Execution + 3-4 HK SEO Pages/mo + DR 39 Internal Linking + Monthly Rank & ROI Audit", "6 Months", 10000, 6, "=E11*F11"),
    ("[  ]", "Option C: Full Search Domination\n(Unified SEM + SEO Bundle)", "Unified Google SEM + HK SEO Strategy + Bi-Weekly CRO & A/B Testing + 30+ HK KWs Coverage + Monthly Boardroom Review", "6 Months", "Custom Quote", 6, "Upon Approval"),
]
for idx, rdata in enumerate(pkg_rows, start=10):
    ws1.row_dimensions[idx].height = 50
    is_rec = (idx == 11)
    bg = fill_green_soft if is_rec else fill_white
    for col_i, val in enumerate(rdata, start=1):
        c = ws1.cell(idx, col_i, val)
        c.fill = bg
        c.border = border_cell
        is_input = (col_i in (5, 6) and isinstance(val, (int, float)))
        c.font = Font(
            name=FONT_NAME,
            size=9.2 if col_i != 3 else 8.8,
            bold=(col_i in (1, 2, 7) or is_rec),
            color=C_BLUE if is_input else (C_GREEN if (is_rec and col_i in (1, 7)) else C_NAVY),
        )
        c.alignment = Alignment(
            horizontal="center" if col_i in (1, 4, 6) else ("right" if col_i in (5, 7) else "left"),
            vertical="center",
            wrap_text=True,
        )
        if col_i in (5, 7) and (isinstance(val, (int, float)) or (isinstance(val, str) and val.startswith("="))):
            c.number_format = '"HK$"#,##0'

# Confirmed Order Fee Summary Bar (editable blue input linked to Option B by default)
ws1.row_dimensions[13].height = 26
ws1.merge_cells("A13:C13")
ws1["A13"] = "Confirmed Agreed Fee Summary (Blue cells editable — defaults to Option B):"
ws1["A13"].font = Font(name=FONT_NAME, size=9.2, bold=True, color=C_NAVY)
ws1["A13"].fill = fill_amber_soft
ws1["A13"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)

ws1["D13"] = "Monthly / Unit:"
ws1["D13"].font = Font(name=FONT_NAME, size=9, bold=True, color=C_SLATE)
ws1["D13"].fill = fill_amber_soft
ws1["D13"].alignment = Alignment(horizontal="right", vertical="center")

ws1["E13"] = "=E11"
ws1["E13"].font = Font(name=FONT_NAME, size=10, bold=True, color=C_BLUE)
ws1["E13"].fill = fill_white
ws1["E13"].number_format = '"HK$"#,##0'
ws1["E13"].alignment = Alignment(horizontal="right", vertical="center")

ws1["F13"] = "=F11"
ws1["F13"].font = Font(name=FONT_NAME, size=10, bold=True, color=C_BLUE)
ws1["F13"].fill = fill_white
ws1["F13"].number_format = '0" mos"'
ws1["F13"].alignment = Alignment(horizontal="center", vertical="center")

ws1["G13"] = "=E13*F13"
ws1["G13"].font = Font(name=FONT_NAME, size=10.5, bold=True, color=C_BRAND)
ws1["G13"].fill = fill_purple_soft
ws1["G13"].number_format = '"HK$"#,##0'
ws1["G13"].alignment = Alignment(horizontal="right", vertical="center")

for col_i in range(1, 8):
    ws1.cell(13, col_i).border = border_cell

ws1.merge_cells("A14:G14")
ws1["A14"] = "Payment Terms: Option A — 50% deposit upon signing, 50% upon handover.  |  Option B — Billed monthly in advance (Net 14 days; range HK$8,800–$12,000/mo subject to final volume).  |  Kickoff within 5 working days of signing + GSC/CMS access."
ws1["A14"].font = Font(name=FONT_NAME, size=8.5, italic=True, color=C_MUTED)
ws1["A14"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
ws1.row_dimensions[14].height = 26

ws1.row_dimensions[15].height = 8

# SECTION 2: TARGET KEYWORD SUMMARY & RANKING MILESTONES (Formula-Linked to Sheet 2!)
sec_header(ws1, 16, 7, "2. TARGET KEYWORD PORTFOLIO & MEASURABLE RANKING MILESTONES (Linked to Sheet 2)", fill=fill_blue)

# KPI Summary Strip linked to Sheet 2
ws1.row_dimensions[17].height = 26
ws1.merge_cells("A17:B17")
ws1["A17"] = "Total Tracked HK Target Keywords:"
ws1["C17"] = "=COUNTA('2_Target_Keywords_KPI'!C5:C22)"
ws1["D17"] = "Total HK Vol/mo:"
ws1["E17"] = "=SUM('2_Target_Keywords_KPI'!D5:D22)"
ws1["F17"] = "Tier-1 Fast Wins:"
ws1["G17"] = '=COUNTIF(\'2_Target_Keywords_KPI\'!B5:B22,"Tier 1*")'

for col_i in range(1, 8):
    c = ws1.cell(17, col_i)
    c.border = border_cell
    if col_i in (1, 2, 4, 6):
        c.fill = fill_light
        c.font = Font(name=FONT_NAME, size=9, bold=True, color=C_SLATE)
        c.alignment = Alignment(horizontal="right" if col_i in (4, 6) else "left", vertical="center", indent=1 if col_i == 1 else 0)
    else:
        c.fill = fill_green_soft
        c.font = Font(name=FONT_NAME, size=10.5, bold=True, color=C_GREEN)
        c.alignment = Alignment(horizontal="center", vertical="center")
ws1["C17"].number_format = '0" Keywords"'
ws1["E17"].number_format = '#,##0" / mo"'
ws1["G17"].number_format = '0" KWs (KD 1-11)"'

# Milestone Scorecard Table
ws1.row_dimensions[18].height = 24
m_heads = ["Stage", "Checkpoint Timeline", "Target Ranking Milestones (Google HK)", "Page-1 Target", "Top-5 Target", "Est. Free Visits", "Verification Source"]
for col_i, h in enumerate(m_heads, start=1):
    c = ws1.cell(18, col_i, h)
    c.font = Font(name=FONT_NAME, size=8.8, bold=True, color=C_NAVY)
    c.fill = fill_blue_soft
    c.border = border_cell
    c.alignment = Alignment(horizontal="center" if col_i not in (2, 3) else "left", vertical="center", wrap_text=True)

m_rows = [
    ("M1-M2", "Day 60 Checkpoint\n(Foundation & Indexing)", "100% of 18 target keywords indexed; quick lift on existing '實名登記' (#11 -> Top 5); first Tier-1 port-in & budget plan terms enter Page 1", "3–5 KWs\n(17%–28%)", "1–2 KWs", "120–200 / mo", "GSC + HK Rank Tracker\n(Live Dashboard)"),
    ("M3", "Day 90 Checkpoint\n(~50% Page-1 Milestone)", "Half of tracked HK keyword portfolio on Google HK Page 1 (Top 10), incl. 攜號轉台, 最平手機月費計劃 & 電話plan; 14+ KWs inside Top 20", "8–10 KWs\n(44%–56%)", "3+ KWs", "350–550 / mo", "GSC + HK Rank Tracker\n+ GA4 / GTM v18"),
    ("M6", "Day 180 Goal\n(Full Commercial Scale)", "65%–80% of 18 target keywords on Google HK Page 1 (Top 10), with 6–8 core Tier-1/2 terms ranked in Top 3–5 prime click zone (~45–60 free leads/mo)", "12–15 KWs\n(67%–83%)", "6–8 KWs", "1,100–1,500+ / mo", "Monthly Executive\nScorecard + GTM v18"),
]
for idx, rdata in enumerate(m_rows, start=19):
    ws1.row_dimensions[idx].height = 52
    is_m6 = (idx == 21)
    for col_i, val in enumerate(rdata, start=1):
        c = ws1.cell(idx, col_i, val)
        c.fill = fill_green_soft if is_m6 else fill_white
        c.border = border_cell
        c.font = Font(name=FONT_NAME, size=8.7, bold=(col_i in (1, 4, 5) or is_m6), color=C_GREEN if (col_i in (4, 5) or is_m6) else C_NAVY)
        c.alignment = Alignment(horizontal="center" if col_i not in (2, 3) else "left", vertical="center", wrap_text=True)

# Top Priority Target Keywords Preview Strip (so boss sees exact core keywords on Page 1!)
ws1.row_dimensions[22].height = 42
ws1.merge_cells("A22:G22")
ws1["A22"] = (
    "Core Target Keywords Included (Full 18-Keyword Table in Sheet 2):   "
    "Tier 1 (KD 1–11 -> Top 3–5 by M6): 攜號轉台 (450/mo), 電話plan (600/mo), 最平手機月費計劃 (500/mo), 上網plan (500/mo), 電話月費計劃 (200/mo), 月費計劃 (200/mo), 電話月費 (150/mo), 上台月費 (100/mo), 帶號碼轉台 (100/mo), 自選電話號碼上台 (60/mo)  |  "
    "Tier 2/3 (Page 1 by M6): 轉台 (500/mo), 手機轉台 (200/mo), 4g plan (150/mo), 最平月費計劃 (150/mo), mobile plan (100/mo), 本地數據卡 (350/mo), 香港電話卡 (600/mo), 實名登記 (現#11 -> Top 3)."
)
ws1["A22"].font = Font(name=FONT_NAME, size=8.3, color=C_NAVY)
ws1["A22"].fill = fill_purple_soft
ws1["A22"].border = border_cell
ws1["A22"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)

ws1.row_dimensions[23].height = 8

# SECTION 3: KEY TERMS, CLIENT PREREQUISITES & GOVERNANCE
sec_header(ws1, 24, 7, "3. KEY SERVICE TERMS, EXCLUSIONS & PERFORMANCE GOVERNANCE", fill=fill_navy)
terms = [
    ("Scope Separation:", "This SEO engagement is strictly separate from the existing Google SEM retainer. Paid ad spend (Google Ads) is billed separately by Google."),
    ("Product Alignment:", "All SEO content strictly targets HK$48 & HK$90 Hong Kong physical SIM postpaid plans, selectable HK numbers & 攜號轉台 (excludes eSIM, overseas travel SIMs & no-contract prepaid terms)."),
    ("Client Prerequisites:", "Client to provide Google Search Console (GSC) access, CMS / HTML publishing coordination (or timely upload of approved SEO pages), and brand review within 3–5 working days."),
    ("Ethical SEO Governance:", "100% white-hat, Google-compliant practices only. Because Google's search algorithm does not allow guaranteed #1 spots on individual terms, progress is objectively evaluated monthly via GSC & HK Rank Tracker against the 18-Keyword Portfolio Scorecard above."),
]
for idx, (k, v) in enumerate(terms, start=25):
    ws1.row_dimensions[idx].height = 24 if idx != 28 else 30
    ws1.merge_cells(start_row=idx, start_column=1, end_row=idx, end_column=2)
    ws1.merge_cells(start_row=idx, start_column=3, end_row=idx, end_column=7)
    ws1.cell(idx, 1, k).font = Font(name=FONT_NAME, size=8.8, bold=True, color=C_SLATE)
    ws1.cell(idx, 3, v).font = Font(name=FONT_NAME, size=8.6, color=C_NAVY)
    for col_i in range(1, 8):
        c = ws1.cell(idx, col_i)
        c.fill = fill_light if col_i <= 2 else fill_white
        c.border = border_cell
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1 if col_i in (1, 3) else 0)

ws1.row_dimensions[29].height = 10

# SECTION 4: AUTHORIZED SIGNATURES
sec_header(ws1, 30, 7, "4. AUTHORIZATION & SIGN-OFF  (Sign & Return to Kick Off Within 5 Working Days)", fill=fill_brand)

ws1.merge_cells("A31:C31")
ws1.merge_cells("E31:G31")
ws1["A31"] = "FOR AND ON BEHALF OF CLIENT (PARTY A)"
ws1["E31"] = "FOR AND ON BEHALF OF SERVICE PROVIDER (PARTY B)"
ws1["A31"].font = Font(name=FONT_NAME, size=9, bold=True, color=C_NAVY)
ws1["E31"].font = Font(name=FONT_NAME, size=9, bold=True, color=C_NAVY)
ws1["A31"].fill = fill_blue_soft
ws1["E31"].fill = fill_blue_soft
ws1["A31"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws1["E31"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws1.row_dimensions[31].height = 20

ws1.merge_cells("A32:C32")
ws1.merge_cells("E32:G32")
ws1["A32"] = "MB 博元訊息 (Multibyte Info Technology Limited)"
ws1["E32"] = "Anson Tung — Digital Performance & Search Strategy"
ws1["A32"].font = Font(name=FONT_NAME, size=9.5, bold=True, color=C_BRAND)
ws1["E32"].font = Font(name=FONT_NAME, size=9.5, bold=True, color=C_BRAND)
ws1["A32"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws1["E32"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws1.row_dimensions[32].height = 20

# Signature space
ws1.merge_cells("A33:C34")
ws1.merge_cells("E33:G34")
ws1["A33"] = "Authorized Signature & Company Chop:"
ws1["E33"] = "Authorized Signature:"
ws1["A33"].font = Font(name=FONT_NAME, size=8.5, color=C_MUTED)
ws1["E33"].font = Font(name=FONT_NAME, size=8.5, color=C_MUTED)
ws1["A33"].alignment = Alignment(horizontal="left", vertical="top", indent=1)
ws1["E33"].alignment = Alignment(horizontal="left", vertical="top", indent=1)
ws1.row_dimensions[33].height = 24
ws1.row_dimensions[34].height = 24

sig_fields = [
    ("Name & Title:", "Name & Title:  Anson Tung (Lead Strategist)"),
    ("Date:", "Date:  ___________________________"),
]
for offset, (left_txt, right_txt) in enumerate(sig_fields, start=35):
    ws1.row_dimensions[offset].height = 21
    ws1.merge_cells(start_row=offset, start_column=1, end_row=offset, end_column=3)
    ws1.merge_cells(start_row=offset, start_column=5, end_row=offset, end_column=7)
    ws1.cell(offset, 1, left_txt).font = Font(name=FONT_NAME, size=9, color=C_NAVY)
    ws1.cell(offset, 5, right_txt).font = Font(name=FONT_NAME, size=9, color=C_NAVY)
    ws1.cell(offset, 1).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws1.cell(offset, 5).alignment = Alignment(horizontal="left", vertical="center", indent=1)

# Clean box borders around signature panels
for r in range(31, 37):
    for c_i in (1, 2, 3, 5, 6, 7):
        ws1.cell(r, c_i).border = border_cell

# Print setup: Fit neatly on 1 A4 Portrait page!
ws1.page_setup.orientation = ws1.ORIENTATION_PORTRAIT
ws1.page_setup.paperSize = ws1.PAPERSIZE_A4
ws1.sheet_properties.pageSetUpPr.fitToPage = True
ws1.page_setup.fitToWidth = 1
ws1.page_setup.fitToHeight = 1
ws1.page_margins.left = 0.35
ws1.page_margins.right = 0.35
ws1.page_margins.top = 0.35
ws1.page_margins.bottom = 0.35

# ==============================================================================
# SHEET 2: 2_Target_Keywords_KPI (Full 18-Keyword Target & Monthly Tracker)
# ==============================================================================
ws2 = wb.create_sheet("2_Target_Keywords_KPI")
ws2.views.sheetView[0].showGridLines = True

ws2.merge_cells("A1:N1")
ws2["A1"] = "ANNEX A: 18 TARGET HONG KONG SEO KEYWORDS & MONTHLY RANK TRACKER (HK SEARCH DATA VERIFIED)"
ws2["A1"].font = Font(name=FONT_NAME, size=13, bold=True, color=C_WHITE)
ws2["A1"].fill = fill_navy
ws2["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws2.row_dimensions[1].height = 28

ws2.merge_cells("A2:N2")
ws2["A2"] = "Client: MB 博元訊息 (Multibyte Info)  |  Product: HK$48 & HK$90 Physical SIM Plans & 攜號轉台 (Zero eSIM / Zero Travel SIM)  |  Baseline Audited: Dec 2026"
ws2["A2"].font = Font(name=FONT_NAME, size=9.2, bold=True, color=C_BRAND)
ws2["A2"].fill = fill_purple_soft
ws2["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws2.row_dimensions[2].height = 20
ws2.row_dimensions[3].height = 8

kw_headers = [
    "ID", "Priority Tier", "Target HK Keyword", "HK Vol/mo", "KD", "Top Rival Benchmark",
    "MB Now", "Month 3 Target (Day 90)", "Month 6 Target (Day 180)", "Assigned SEO Landing Hub",
    "M1 Rank", "M2 Rank", "M3 Rank", "M6 Rank"
]
col_w2 = [6, 18, 20, 11, 7, 20, 10, 18, 18, 26, 9, 9, 9, 9]
for idx, (h, w) in enumerate(zip(kw_headers, col_w2), start=1):
    ws2.column_dimensions[get_column_letter(idx)].width = w
    c = ws2.cell(4, idx, h)
    c.font = Font(name=FONT_NAME, size=9, bold=True, color=C_WHITE)
    c.fill = fill_blue if idx <= 10 else fill_brand
    c.border = border_cell
    c.alignment = Alignment(horizontal="center" if idx in (1, 4, 5, 7, 11, 12, 13, 14) else "left", vertical="center", wrap_text=True)
ws2.row_dimensions[4].height = 26

kw_data = [
    ("KW-01", "Tier 1 · Fast Win", "攜號轉台", 450, 1, "Birdie #1 (47/mo)", ">#100", "Top 8 (Page 1)", "Top 3 (Page 1)", "Port-In Pillar Hub (M1)"),
    ("KW-02", "Tier 1 · Fast Win", "帶號碼轉台", 100, 1, "Birdie #1 (12/mo)", ">#100", "Top 5 (Page 1)", "Top 3 (Page 1)", "Port-In Pillar Hub (M1)"),
    ("KW-03", "Tier 1 · Fast Win", "自選電話號碼上台", 60, 1, "Birdie #1 (21/mo)", ">#100", "Top 5 (Page 1)", "Top 3 (Page 1)", "New HK Number Hub (M1)"),
    ("KW-04", "Tier 1 · Fast Win", "最平手機月費計劃", 500, 5, "Club SIM #10 (11/mo)", ">#100", "Top 8 (Page 1)", "Top 3-5 (Page 1)", "HK$48 Plan Hub (M1)"),
    ("KW-05", "Tier 1 · Fast Win", "上網plan", 500, 5, "Club SIM #1 (14/mo)", ">#100", "Top 10 (Page 1)", "Top 5 (Page 1)", "HK$48/90 Data Comparison"),
    ("KW-06", "Tier 1 · Fast Win", "電話月費計劃", 200, 7, "Club SIM #1 (12/mo)", ">#100", "Top 8 (Page 1)", "Top 3-5 (Page 1)", "HK$48 Plan Hub (M1)"),
    ("KW-07", "Tier 1 · Fast Win", "月費計劃", 200, 8, "Club SIM #1 (16/mo)", ">#100", "Top 10 (Page 1)", "Top 5 (Page 1)", "HK$48 Plan Hub (M1)"),
    ("KW-08", "Tier 1 · Fast Win", "電話plan", 600, 9, "Club SIM #1 (33/mo)", ">#100", "Top 8 (Page 1)", "Top 3-5 (Page 1)", "HK$48 Plan Hub (M1)"),
    ("KW-09", "Tier 1 · Fast Win", "電話月費", 150, 10, "Club SIM #1 (8/mo)", ">#100", "Top 8 (Page 1)", "Top 3-5 (Page 1)", "HK$48 Plan Hub (M1)"),
    ("KW-10", "Tier 1 · Fast Win", "上台月費", 100, 11, "Club SIM #1 (8/mo)", ">#100", "Top 8 (Page 1)", "Top 3-5 (Page 1)", "New HK Number Hub (M1)"),
    ("KW-11", "Tier 2 · Core Growth", "4g plan", 150, 13, "Club SIM #2 (56/mo)", ">#100", "Top 10 (Page 1)", "Top 3-5 (Page 1)", "4G Plan Comparison (M2)"),
    ("KW-12", "Tier 2 · Core Growth", "最平月費計劃", 150, 15, "Club SIM #1 (11/mo)", ">#100", "Top 10 (Page 1)", "Top 5 (Page 1)", "HK$48 Plan Hub (M1-M2)"),
    ("KW-13", "Tier 2 · Core Growth", "mobile plan", 100, 15, "Club SIM #5 (12/mo)", ">#100", "Top 12 (P1-P2)", "Top 5-8 (Page 1)", "Bilingual HK Plan Hub (M2)"),
    ("KW-14", "Tier 2 · Core Growth", "手機轉台", 200, 16, "Birdie #1 (25/mo)", ">#100", "Top 10 (Page 1)", "Top 5 (Page 1)", "Port-In Pillar Hub (M1-M2)"),
    ("KW-15", "Tier 2 · Core Growth", "轉台", 500, 17, "Birdie #1 (47/mo)", ">#100", "Top 12 (P1-P2)", "Top 5-8 (Page 1)", "Port-In Pillar Hub (M2-M3)"),
    ("KW-16", "Tier 3 · Stretch", "本地數據卡", 350, 30, "Club SIM #1 (26/mo)", ">#100", "Top 15 (Page 2)", "Top 8-10 (Page 1)", "Physical SIM Guide (M2-M3)"),
    ("KW-17", "Tier 3 · Stretch", "香港電話卡", 600, 54, "Club SIM #8 (22/mo)", ">#100", "Top 20 (Page 2)", "Top 8-10 (Page 1)", "Physical SIM Guide (M3-M6)"),
    ("KW-18", "Tier 3 · Quick Defend", "實名登記", 350, 13, "Club SIM #1 (7/mo)", "#11 (P2)", "Top 5 (M1-M2!)", "Top 3 (Page 1)", "Existing Page + HK$48 CTA"),
]

for r_i, row in enumerate(kw_data, start=5):
    ws2.row_dimensions[r_i].height = 22
    is_t1 = row[1].startswith("Tier 1")
    bg = fill_white if r_i % 2 == 1 else fill_light
    for c_i, val in enumerate(row, start=1):
        c = ws2.cell(r_i, c_i, val)
        c.fill = fill_green_soft if c_i == 9 else (fill_purple_soft if (row[0] == "KW-18" and c_i <= 10) else bg)
        c.border = border_cell
        c.font = Font(
            name=FONT_NAME,
            size=9,
            bold=(c_i in (1, 3, 9) or row[0] == "KW-18"),
            color=C_GREEN if c_i == 9 else (C_BRAND if (c_i == 2 and is_t1) else C_NAVY),
        )
        c.alignment = Alignment(horizontal="center" if c_i in (1, 4, 5, 7) else "left", vertical="center")
        if c_i == 4:
            c.number_format = "#,##0"
    for track_c in range(11, 15):
        tc = ws2.cell(r_i, track_c, "")
        tc.fill = fill_amber_soft
        tc.border = border_cell
        tc.alignment = Alignment(horizontal="center", vertical="center")

# Totals Row (Row 23) with dynamic formulas
ws2.row_dimensions[23].height = 24
ws2.merge_cells("A23:B23")
ws2["A23"] = "PORTFOLIO TOTAL / AVG"
ws2["C23"] = '=COUNTA(C5:C22)&" Target Keywords"'
ws2["D23"] = "=SUM(D5:D22)"
ws2["E23"] = "=AVERAGE(E5:E22)"
ws2.merge_cells("F23:J23")
ws2["F23"] = "Target Milestone: 8-10 KWs on Page 1 by Month 3  |  12-15 KWs (67%-83%) on Page 1 & 6-8 KWs in Top 3-5 by Month 6"
ws2["K23"] = '=COUNTIF(K5:K22,"<=10")'
ws2["L23"] = '=COUNTIF(L5:L22,"<=10")'
ws2["M23"] = '=COUNTIF(M5:M22,"<=10")'
ws2["N23"] = '=COUNTIF(N5:N22,"<=10")'

for col_i in range(1, 15):
    c = ws2.cell(23, col_i)
    c.fill = fill_navy
    c.font = Font(name=FONT_NAME, size=9, bold=True, color=C_WHITE)
    c.border = border_cell
    c.alignment = Alignment(horizontal="center" if col_i in (4, 5, 11, 12, 13, 14) else "left", vertical="center", indent=1 if col_i in (1, 6) else 0)
ws2["D23"].number_format = "#,##0"
ws2["E23"].number_format = "0.0"
for col_i in range(11, 15):
    ws2.cell(23, col_i).number_format = '0" P1"'

ws2.page_setup.orientation = ws2.ORIENTATION_LANDSCAPE
ws2.page_setup.paperSize = ws2.PAPERSIZE_A4
ws2.sheet_properties.pageSetUpPr.fitToPage = True
ws2.page_setup.fitToWidth = 1
ws2.page_setup.fitToHeight = 1

# ==============================================================================
# SHEET 3: 3_Monthly_Deliverables (6-Month Execution & Sign-Off Schedule)
# ==============================================================================
ws3 = wb.create_sheet("3_Monthly_Deliverables")
ws3.views.sheetView[0].showGridLines = True

ws3.merge_cells("A1:F1")
ws3["A1"] = "ANNEX B: 6-MONTH SEO EXECUTION & DELIVERABLE SIGN-OFF SCHEDULE"
ws3["A1"].font = Font(name=FONT_NAME, size=13, bold=True, color=C_WHITE)
ws3["A1"].fill = fill_navy
ws3["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws3.row_dimensions[1].height = 28
ws3.row_dimensions[2].height = 8

d_heads = ["Month", "Workstream", "Concrete Deliverable", "Owner", "Verification Proof", "Status"]
d_widths = [12, 22, 46, 16, 28, 14]
for idx, (h, w) in enumerate(zip(d_heads, d_widths), start=1):
    ws3.column_dimensions[get_column_letter(idx)].width = w
    c = ws3.cell(3, idx, h)
    c.font = Font(name=FONT_NAME, size=9.2, bold=True, color=C_WHITE)
    c.fill = fill_blue
    c.border = border_cell
    c.alignment = Alignment(horizontal="center" if idx in (1, 4, 6) else "left", vertical="center")
ws3.row_dimensions[3].height = 24

delivs = [
    ("Month 1", "Technical Foundation", "Full Technical SEO Audit (multi-byte.com & multibyte.com) + Meta/Canonical/Speed Fix Guide", "Anson Tung", "PDF Audit + Fix Checklist", "Pending"),
    ("Month 1", "Tracking & Dashboard", "Connect Google Search Console & 18-KW HK Rank Tracker to MB Encrypted Live Dashboard", "Anson Tung", "Live SEO Tab Updated", "Pending"),
    ("Month 1", "Quick-Win Optimization", "Optimize existing '實名登記' page (#11 -> Top 5 push) + embed HK$48 Plan conversion banner", "Anson + Client", "Live URL + Rank Movement", "Pending"),
    ("Month 1", "Tier-1 Content Launch", "Publish Pillar Hub 1 ('攜號轉台 / 帶號碼轉台 HK$48 攻略') & Hub 2 ('最平手機月費計劃 / 電話Plan')", "Anson + Client", "2 Live Indexed URLs", "Pending"),
    ("Month 2", "Tier-2 Content Launch", "Publish Hubs 3–5 ('自選全新香港號碼上台', 'HK$48/90 4G上網Plan比較', '香港本地實體SIM卡指南')", "Anson + Client", "3 Live Indexed URLs", "Pending"),
    ("Month 2", "Authority & Schema", "Deploy DR 39 Internal Link Matrix + Product/Offer/FAQ Schema across all HK$48 conversion hubs", "Anson Tung", "Rich Results Test Passed", "Pending"),
    ("Month 2", "Day-60 Checkpoint", "Month-2 Executive Report: Verify 100% indexing & first 3–5 Tier-1 terms on Page 1 (Top 10)", "Anson Tung", "Monthly Scorecard Report", "Pending"),
    ("Month 3", "Rank Acceleration & CRO", "Optimize pages at #6–#15 into Top 3–5; refine Page A form CTAs using GA4 + GTM v18 organic data", "Anson Tung", "GTM v18 Organic Lead Log", "Pending"),
    ("Month 3", "Day-90 Executive Review", "90-Day Commercial Review: Score 8–10+ Page-1 KWs, free visits & blended CPA impact vs plan", "Anson Tung", "Boardroom Review Deck", "Pending"),
    ("Months 4–6", "Scale & Competitor Defense", "Publish 3–4 monthly HK comparison/FAQ hubs, refresh top performers & re-scan Birdie/Club SIM monthly", "Anson Tung", "12–15 Page-1 KWs by M6", "Pending"),
]
for r_i, row in enumerate(delivs, start=4):
    ws3.row_dimensions[r_i].height = 28
    bg = fill_white if r_i % 2 == 0 else fill_light
    for c_i, val in enumerate(row, start=1):
        c = ws3.cell(r_i, c_i, val)
        c.fill = fill_amber_soft if c_i == 6 else bg
        c.border = border_cell
        c.font = Font(name=FONT_NAME, size=9, bold=(c_i in (1, 2)), color=C_AMBER if c_i == 6 else C_NAVY)
        c.alignment = Alignment(horizontal="center" if c_i in (1, 4, 6) else "left", vertical="center", wrap_text=True)

ws3.page_setup.orientation = ws3.ORIENTATION_LANDSCAPE
ws3.page_setup.paperSize = ws3.PAPERSIZE_A4
ws3.sheet_properties.pageSetUpPr.fitToPage = True
ws3.page_setup.fitToWidth = 1
ws3.page_setup.fitToHeight = 1

wb.save(OUT_XLSX)
print(f"Saved Excel Service Agreement -> {OUT_XLSX} ({OUT_XLSX.stat().st_size:,} bytes)")
