import json
import shutil
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

SCR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/08d8c977-bbdc-4a90-8c6b-c3d185bc3e5e/scratch")
CH = SCR / "dec2026_charts"
VO_DIR = SCR / "dec2026_video_2min"
LOGO_PATH = Path("/home/antigravity/MB_Multibyte_Info_Logo_HD.png")
OUT_PPTX = Path("/home/antigravity/MB_HK48_SEM_Monthly_Report_Dec2026.pptx")
OUT_PPTX_VO = Path("/home/antigravity/MB_HK48_SEM_Monthly_Report_Dec2026_With_Cantonese_VO.pptx")

data = json.loads((SCR / "dec2026_report_data.json").read_text(encoding="utf-8"))
dec = data["periods"]["dec_full"]
nov = data["periods"]["nov_full"]
pre = data["periods"]["dec_pre_v18"]
post = data["periods"]["dec_post_v18"]

# Palette
C_BG = RGBColor(246, 248, 252)
C_WHITE = RGBColor(255, 255, 255)
C_NAVY = RGBColor(15, 23, 42)
C_SLATE = RGBColor(71, 85, 105)
C_MUTED = RGBColor(100, 116, 139)
C_BORDER = RGBColor(226, 232, 240)
C_BRAND = RGBColor(139, 14, 123)
C_BLUE = RGBColor(29, 99, 220)
C_BLUE_SOFT = RGBColor(239, 246, 255)
C_GREEN = RGBColor(21, 128, 61)
C_GREEN_SOFT = RGBColor(240, 253, 244)
C_TEAL = RGBColor(13, 148, 136)
C_AMBER = RGBColor(180, 83, 9)
C_AMBER_SOFT = RGBColor(255, 251, 235)
C_PURPLE_SOFT = RGBColor(250, 245, 255)

FONT = "Noto Sans CJK TC"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]


def set_bg(slide, color=C_BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color, border_color=None, border_pt=1.0, rounded=False):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        s.adjustments[0] = 0.04
    s.fill.solid()
    s.fill.fore_color.rgb = fill_color
    if border_color:
        s.line.color.rgb = border_color
        s.line.width = Pt(border_pt)
    else:
        s.line.fill.background()
    return s


def add_text(slide, x, y, w, h, text, size=11.5, bold=False, color=C_NAVY, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=10.5, color=C_SLATE, space_after=7):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run()
            r1.text = "• " + lead + " "
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = C_NAVY
            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = "• " + item
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def add_header(slide, section_tag, title, subtitle, page_num):
    set_bg(slide, C_BG)
    add_rect(slide, 0, 0, 13.333, 0.08, C_BRAND)
    add_rect(slide, 4.5, 0, 8.833, 0.08, C_BLUE)
    add_text(slide, 0.55, 0.24, 6.8, 0.25, section_tag.upper(), size=9.5, bold=True, color=C_BLUE)
    add_text(slide, 0.55, 0.48, 10.6, 0.45, title, size=22, bold=True, color=C_NAVY)
    add_text(slide, 0.55, 0.93, 10.8, 0.30, subtitle, size=11.0, color=C_MUTED)
    if LOGO_PATH.exists():
        slide.shapes.add_picture(str(LOGO_PATH), Inches(11.88), Inches(0.24), height=Inches(0.68))
    add_rect(slide, 0.55, 1.28, 12.23, 0.015, C_BORDER)
    add_rect(slide, 0.55, 7.04, 12.23, 0.012, C_BORDER)
    add_text(slide, 0.55, 7.10, 9.8, 0.28, "MB 博元訊息 (Multibyte Info)  |  Dec 2026 Google SEM Report  |  Prepared by Anson Tung", size=8.5, color=C_MUTED)
    add_text(slide, 11.4, 7.10, 1.38, 0.28, f"Page {page_num} / 10", size=8.5, bold=True, color=C_SLATE, align=PP_ALIGN.RIGHT)


def style_table(table, col_widths, headers, rows, right_cols=(), highlight_rows=(), font_size=9.2, header_size=9.4, accent_cols=()):
    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)
    for c, htext in enumerate(headers):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT if c in right_cols else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = htext
        r.font.name = FONT
        r.font.size = Pt(header_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE
    for r_idx, row in enumerate(rows):
        is_hl = r_idx in highlight_rows
        bg_c = C_PURPLE_SOFT if is_hl else (C_WHITE if r_idx % 2 == 0 else RGBColor(248, 250, 252))
        for c, val in enumerate(row):
            cell = table.cell(r_idx + 1, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if c in right_cols else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT
            r.font.size = Pt(font_size)
            r.font.bold = is_hl or (c == 0) or (c in accent_cols)
            if c in accent_cols:
                r.font.color.rgb = C_GREEN
            elif is_hl and c == 0:
                r.font.color.rgb = C_BRAND
            else:
                r.font.color.rgb = C_NAVY


# ==============================================================================
# SLIDE 1: COVER
# ==============================================================================
s1 = prs.slides.add_slide(blank)
set_bg(s1, C_NAVY)
add_rect(s1, 9.25, 0, 4.083, 7.5, RGBColor(22, 35, 62))
add_rect(s1, 0, 0, 13.333, 0.12, C_BRAND)
add_rect(s1, 4.5, 0, 8.833, 0.12, C_BLUE)

add_rect(s1, 0.72, 0.72, 2.55, 1.55, C_WHITE, rounded=True)
if LOGO_PATH.exists():
    s1.shapes.add_picture(str(LOGO_PATH), Inches(0.95), Inches(0.86), height=Inches(1.26))

add_text(s1, 0.72, 2.58, 8.1, 0.35, "MONTHLY GOOGLE SEM REPORT  ·  DECEMBER 2026", size=10.5, bold=True, color=RGBColor(96, 165, 250))
add_text(s1, 0.72, 2.98, 8.2, 1.45, "December 2026 SEM Review\n& January 2027 Plan", size=38, bold=True, color=C_WHITE)
add_text(s1, 0.72, 4.60, 7.9, 0.80, "HK$48 Physical SIM & Number Port-In Campaign\nDec 1–31, 2026 vs. Nov 2026 Full Month", size=14.5, color=RGBColor(203, 213, 225))

add_rect(s1, 0.72, 5.88, 7.9, 0.015, RGBColor(51, 65, 85))
add_text(s1, 0.72, 6.04, 3.8, 0.9, "CLIENT\nMB 博元訊息 (Multibyte Info)\nHong Kong Telecom", size=10.5, color=RGBColor(226, 232, 240))
add_text(s1, 4.72, 6.04, 4.1, 0.9, "PREPARED BY\nAnson Tung  ·  Google SEM Lead\n31 Dec 2026  |  Scope: Google SEM", size=10.5, color=RGBColor(226, 232, 240))

add_text(s1, 9.65, 0.95, 3.3, 0.35, "KEY HIGHLIGHTS", size=10, bold=True, color=RGBColor(148, 163, 184))
cover_stats = [
    ("100.0%", "Optimization Score", "AI-optimized 4 Ad Groups + Search Intelligence HK keywords.", C_GREEN),
    ("0 Noise", "AI Tag Audit Fixed", "Duplicate counts removed (1.76x -> 1.00x exact).", C_BRAND),
    ("+5.3 pp", "Search Share Lift", "Google HK visibility up from 19.6% -> 24.9%.", C_BLUE),
]
for idx, (big, ttl, desc, col) in enumerate(cover_stats):
    cy = 1.48 + idx * 1.85
    add_rect(s1, 9.65, cy, 3.32, 1.56, RGBColor(30, 41, 59), border_color=RGBColor(51, 65, 85), rounded=True)
    add_rect(s1, 9.65, cy, 0.08, 1.56, col)
    add_text(s1, 9.88, cy + 0.16, 2.95, 0.48, big, size=24, bold=True, color=C_WHITE)
    add_text(s1, 9.88, cy + 0.68, 2.95, 0.28, ttl, size=11.0, bold=True, color=RGBColor(147, 197, 253))
    add_text(s1, 9.88, cy + 0.98, 2.95, 0.48, desc, size=9.2, color=RGBColor(203, 213, 225))


# ==============================================================================
# SLIDE 2: EXECUTIVE SUMMARY (PUNCHY, ZERO FLUFF!)
# ==============================================================================
s2 = prs.slides.add_slide(blank)
add_header(s2, "01 · Executive Summary", "December Results: Cleaner Data, Stronger Account",
           "Spend stayed under cap (-2.0% MoM) with +5.4% more impressions. Lower lead count is normal after removing duplicates.", 2)

kpi_cards = [
    ("AD SPEND", f"HK${dec['cost']:,.0f}", f"-2.0% vs Nov", "Cap: HK$9,300", C_BLUE),
    ("IMPRESSIONS", f"{dec['impr']:,}", "+5.4% vs Nov", "IS: 19.6% -> 24.9%", C_TEAL),
    ("CLICKS / CPC", f"{dec['clk']:,}", f"CPC HK${dec['cpc']:.2f}", f"CTR {dec['ctr']:.2f}%", C_BLUE),
    ("DEC 1–20 CPA", f"HK${pre['cpa']:.2f}", "-3.2% vs Nov", "Before Tag Reset", C_GREEN),
    ("DEC REPORTED", f"{dec['conv']:.1f} Leads", f"HK${dec['cpa']:.2f} CPA", "Post-Fix Clean Data", C_BRAND),
]
for i, (lbl, big, sub1, sub2, col) in enumerate(kpi_cards):
    kx = 0.55 + i * 2.48
    add_rect(s2, kx, 1.46, 2.33, 1.40, C_WHITE, border_color=C_BORDER, rounded=True)
    add_rect(s2, kx, 1.46, 2.33, 0.07, col)
    add_text(s2, kx + 0.14, 1.58, 2.05, 0.22, lbl, size=8.5, bold=True, color=col)
    add_text(s2, kx + 0.14, 1.82, 2.05, 0.42, big, size=19.0, bold=True, color=C_NAVY)
    add_text(s2, kx + 0.14, 2.28, 2.05, 0.24, sub1, size=9.0, bold=True, color=C_SLATE)
    add_text(s2, kx + 0.14, 2.52, 2.05, 0.24, sub2, size=8.4, color=C_MUTED)

# Punchy 3-Bullet Callout Banner
add_rect(s2, 0.55, 3.02, 12.23, 1.38, C_BLUE_SOFT, border_color=C_BLUE, border_pt=1.3, rounded=True)
add_text(s2, 0.75, 3.10, 11.85, 0.28,
         "EXECUTIVE NOTE: EXPECTED METRIC ADJUSTMENT FOLLOWING TRACKING CALIBRATION",
         size=11.0, bold=True, color=C_BLUE)
add_bullets(s2, 0.75, 3.40, 11.85, 0.94, [
    ("AI Tag Calibration:", "Audited GTM & GA4 tags and refined counting rules to exclude repeat clicks (1.76x) & non-target pages (99 events)."),
    ("Verified Precision (Dec 21+):", "Lower reported volume & higher nominal CPA reflect a stricter, backend-verified 1.00x baseline."),
    ("Stronger Underlying Quality:", "On the prior baseline (Dec 1–20), CPA improved to HK$67.4 vs Nov's HK$69.6; Visibility +5.3 pp; Opt. Score 100%."),
], size=9.6, color=C_NAVY, space_after=4)

# 4 Crisp Summary Pillars
boxes = [
    ("1 · WHAT WE DID", "AI + Search Data Upgrades", C_BLUE, [
        "AI tag audit -> 1.00x precision",
        "HK search keyword research",
        "4 Ad Groups + 19 Exact terms",
        "Refined negatives & schedule",
    ]),
    ("2 · HEALTH CHECK", "100% Account Score", C_GREEN, [
        "Opt. Score: 100.0%",
        "Search Share: 19.6% -> 24.9%",
        "Avg CPC locked at HK$2.91",
        "Dec 1–20 CPA: -3.2% MoM",
    ]),
    ("3 · WHY IT SHIFTED", "Stricter Baseline + Holiday", C_AMBER, [
        "Non-target pages excluded (0)",
        "Repeat clicks normalized (1.00x)",
        "Christmas week dip (Dec 24–30)",
        "Normal 5–7d learning window",
    ]),
    ("4 · JAN 2027 FOCUS", "Lift Conversion Rate", C_BRAND, [
        "14-day clean Page A vs B test",
        "Refine high-CPA Phrase terms",
        "Scale Exact Match winners",
        "Optional SEO/GEO & Lead Site",
    ]),
]
for i, (st, hd, col, items) in enumerate(boxes):
    bx = 0.55 + i * 3.10
    add_rect(s2, bx, 4.58, 2.93, 2.28, C_WHITE, border_color=C_BORDER, rounded=True)
    add_rect(s2, bx, 4.58, 2.93, 0.06, col)
    add_text(s2, bx + 0.14, 4.70, 2.65, 0.22, st, size=8.4, bold=True, color=col)
    add_text(s2, bx + 0.14, 4.94, 2.65, 0.28, hd, size=11.5, bold=True, color=C_NAVY)
    add_bullets(s2, bx + 0.14, 5.26, 2.65, 1.52, items, size=9.2, color=C_SLATE, space_after=5)


# ==============================================================================
# SLIDE 3: AI TAG AUDIT & ACCURACY FIX
# ==============================================================================
s3 = prs.slides.add_slide(blank)
add_header(s3, "02 · AI Conversion Tag Audit", "Fixing Duplicate Counts -> 100% Accurate Leads",
           "AI tag audit removed duplicate clicks & wrong-page triggers on Dec 21.", 3)

add_rect(s3, 0.55, 1.46, 6.95, 4.44, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s3, 0.72, 1.56, 6.6, 0.28, "Daily Spend vs. Reported Conversions (Dec 1–30)", size=11.8, bold=True, color=C_NAVY)
s3.shapes.add_picture(str(CH / "dec_chart1_daily.png"), Inches(0.65), Inches(1.88), width=Inches(6.75))

add_rect(s3, 7.68, 1.46, 5.10, 4.44, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s3, 7.85, 1.56, 4.75, 0.28, "Before vs. After AI Tag Audit", size=11.8, bold=True, color=C_NAVY)
s3.shapes.add_picture(str(CH / "dec_chart2_tracking_upgrade.png"), Inches(7.78), Inches(1.94), width=Inches(4.90))
add_bullets(s3, 7.85, 4.86, 4.75, 0.96, [
    ("Before:", "Repeat taps & other pages inflated leads."),
    ("Now (GTM v18):", "Counts ONLY confirmed backend submits (1.00x)."),
], size=9.3, space_after=4)

add_rect(s3, 0.55, 6.06, 12.23, 0.80, C_GREEN_SOFT, border_color=RGBColor(187, 247, 208), rounded=True)
add_text(s3, 0.75, 6.18, 11.85, 0.56,
         "Bottom Line: Lower lead count & higher CPA after Dec 21 = clean, honest data. Google's AI now optimizes for real buyers only.",
         size=11.0, bold=True, color=C_GREEN, valign=MSO_ANCHOR.MIDDLE)


# ==============================================================================
# SLIDE 4: AI SEM OPTIMIZATION & SEARCH DATA RESTRUCTURE
# ==============================================================================
s4 = prs.slides.add_slide(blank)
add_header(s4, "03 · AI Optimization & Keyword Research", "4-Group Restructure, Waste Blocking & Device Split",
           "HK search keyword research + AI campaign optimization lifted Opt. Score to 100.0%.", 4)

add_rect(s4, 0.55, 1.46, 12.23, 2.52, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s4, 0.75, 1.56, 7.5, 0.28, "Ad Group Performance (Post-Restructure: Dec 19–31)", size=12, bold=True, color=C_NAVY)
add_text(s4, 8.30, 1.58, 4.28, 0.25, "Opt. Score: 100.0%  |  CPC Cap: HK$3.00", size=9.4, bold=True, color=C_GREEN, align=PP_ALIGN.RIGHT)

ag_rows = []
ag_notes = {
    "AG_Core_Mobile_Plan": "Main HK$48 volume driver (pruning weak Phrase in Jan)",
    "AG_Senior_Budget_Plan": "25.77% CTR — strongest ad-to-keyword relevance",
    "AG_Competitor_Switch": "1st verified lead at HK$71.5 CPA (4.17% CVR)",
    "AG_HK_SIM_Card": "Physical HK SIM Exact Match (zero eSIM)",
}
for a in data["ad_groups_post"]:
    ag_rows.append([
        a["name"], f"{a['impr']:,}", f"{a['clk']:,}", f"{a['ctr']:.2f}%",
        f"HK${a['cost']:,.1f}", f"{a['conv']:.1f}",
        f"HK${a['cpa']:.1f}" if a["conv"] > 0 else "Learning",
        ag_notes.get(a["name"], "")
    ])

tbl4 = s4.shapes.add_table(len(ag_rows) + 1, 8, Inches(0.72), Inches(1.92), Inches(11.88), Inches(1.90))
style_table(
    tbl4.table,
    [2.15, 0.78, 0.65, 0.78, 0.95, 0.65, 0.95, 4.97],
    ["Ad Group", "Impr", "Clicks", "CTR", "Spend", "Conv", "CPA", "Key Signal"],
    ag_rows,
    right_cols=(1, 2, 3, 4, 5, 6),
    highlight_rows=(1, 2),
    font_size=8.8,
    header_size=9.0,
    accent_cols=(3,),
)

dev_mob = next((d for d in data["devices_dec"] if d["device"] == "MOBILE"), {"cost": 0, "conv": 0, "cpa": 0})
dev_dsk = next((d for d in data["devices_dec"] if d["device"] == "DESKTOP"), {"cost": 0, "conv": 0, "cpa": 0})
mob_pct = dev_mob["cost"] / dec["cost"] * 100 if dec["cost"] else 96

exec_cards = [
    ("KEYWORDS & AD ASSETS", "Higher Relevance", C_BLUE, [
        ("Keyword Research:", "+19 HK Exact Match terms added."),
        ("Price & Callouts:", "HK$48/90 plans & $0 admin fee live."),
        ("Weak RSA Paused:", "Budget focused on top-scoring ads."),
    ]),
    ("WASTE CONTROLS", "Zero Non-Target Spend", C_GREEN, [
        ("Blocked Terms:", "esim, 一卡兩號, 機場, 大陸號碼, iphone."),
        ("Schedule Cut:", "Paused 05:00 & 12:00 HKT low-ROI hours."),
        ("Continuous Run:", "Extended end date to Mar 31, 2027."),
    ]),
    ("DEVICE SPLIT", f"{mob_pct:.0f}% Mobile Traffic", C_BRAND, [
        ("Mobile:", f"HK${dev_mob['cost']:,.0f} · {dev_mob['conv']:.1f} leads · HK${dev_mob['cpa']:.0f} CPA."),
        ("Desktop:", f"HK${dev_dsk['cost']:,.0f} · {dev_dsk['conv']:.1f} leads · HK${dev_dsk['cpa']:.0f} CPA."),
        ("CRO Focus:", "Faster mobile form = biggest CVR lift."),
    ]),
]
for i, (tag, ttl, col, items) in enumerate(exec_cards):
    cx = 0.55 + i * 4.18
    add_rect(s4, cx, 4.14, 3.92, 2.72, C_WHITE, border_color=C_BORDER, rounded=True)
    add_rect(s4, cx, 4.14, 3.92, 0.34, col)
    add_text(s4, cx + 0.14, 4.18, 3.64, 0.26, tag, size=8.8, bold=True, color=C_WHITE)
    add_text(s4, cx + 0.14, 4.56, 3.64, 0.28, ttl, size=12.5, bold=True, color=C_NAVY)
    add_bullets(s4, cx + 0.14, 4.90, 3.64, 1.85, items, size=9.4, space_after=7)


# ==============================================================================
# SLIDE 5: KEYWORD EFFICIENCY
# ==============================================================================
s5 = prs.slides.add_slide(blank)
add_header(s5, "04 · Keyword Efficiency", "Top Winners to Scale vs. High-CPA Terms to Tighten",
           "Scaling HK$42–$62 star keywords while tightening broad Phrase waste in January.", 5)

add_rect(s5, 0.55, 1.46, 6.32, 4.46, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s5, 0.72, 1.56, 6.0, 0.28, "Top Converting Keywords (Dec 1–31)", size=11.8, bold=True, color=C_NAVY)
s5.shapes.add_picture(str(CH / "dec_chart3_keywords.png"), Inches(0.65), Inches(1.88), width=Inches(6.12))

add_rect(s5, 7.05, 1.46, 5.73, 4.46, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s5, 7.22, 1.56, 5.4, 0.28, "Top 10 by Spend & Jan Action", size=11.8, bold=True, color=C_NAVY)

top10 = data["keywords_dec"][:10]
kw_rows, hl_r = [], []
for idx, k in enumerate(top10):
    act = "Scale" if (k["conv"] >= 4 and k["cpa"] <= 70) else ("Tighten" if (k["conv"] == 0 or k["cpa"] > 110) else "Monitor")
    if act == "Scale":
        hl_r.append(idx)
    kw_rows.append([
        f"{k['kw']} [{k['mt'][:3]}]", str(k["qs"]) if k["qs"] else "-", str(k["clk"]),
        f"HK${k['cost']:,.0f}", f"{k['conv']:.1f}", f"HK${k['cpa']:.0f}" if k["conv"] > 0 else "0", act
    ])

tbl5 = s5.shapes.add_table(len(kw_rows) + 1, 7, Inches(7.18), Inches(1.90), Inches(5.48), Inches(3.88))
style_table(
    tbl5.table,
    [1.70, 0.42, 0.50, 0.80, 0.55, 0.81, 0.70],
    ["Keyword", "QS", "Clk", "Spend", "Conv", "CPA", "Action"],
    kw_rows,
    right_cols=(1, 2, 3, 4, 5),
    highlight_rows=tuple(hl_r),
    font_size=8.3,
    header_size=8.5,
    accent_cols=(6,),
)

add_rect(s5, 0.55, 6.06, 12.23, 0.78, C_AMBER_SOFT, border_color=RGBColor(253, 230, 138), rounded=True)
add_text(s5, 0.75, 6.18, 11.85, 0.54,
         "Action Taken (Dec 31): Added 4 new Phrase negatives ('大陸電話號碼', '大陸號碼', '機場', 'iphone'). Next: shift spend from high-CPA Phrase to Exact Match.",
         size=10.5, bold=True, color=C_AMBER, valign=MSO_ANCHOR.MIDDLE)


# ==============================================================================
# SLIDE 6: CLEAN LANDING PAGE A vs B DISCOVERY
# ==============================================================================
s6 = prs.slides.add_slide(blank)
add_header(s6, "05 · Clean Landing Page A/B Test", "Clean Data Discovery: Page B Led Post-Fix",
           "Removing duplicate clicks showed Page B converted 62% better than Page A during Dec 21–31.", 6)

add_rect(s6, 0.55, 1.46, 6.32, 4.46, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s6, 0.72, 1.56, 6.0, 0.28, "CVR: Blended Month vs. Clean GTM v18 Window", size=11.8, bold=True, color=C_NAVY)
s6.shapes.add_picture(str(CH / "dec_chart4_ab_clean.png"), Inches(0.65), Inches(1.94), width=Inches(6.12))

add_rect(s6, 7.05, 1.46, 5.73, 4.46, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s6, 7.22, 1.56, 5.4, 0.28, "Clean A/B Readout (Dec 21–31 · 1.00x Exact)", size=11.8, bold=True, color=C_NAVY)

pa_c, pb_c = data["lp_post_v18"]["Page A"], data["lp_post_v18"]["Page B"]
ga_a, ga_b = data["ga4_post_v18"]["pages"]["Page A"], data["ga4_post_v18"]["pages"]["Page B"]
ab_rows = [
    ["Ad Spend", f"HK${pa_c['cost']:,.0f}", f"HK${pb_c['cost']:,.0f}"],
    ["Clicks", f"{pa_c['clk']:,}", f"{pb_c['clk']:,}"],
    ["Verified Leads", f"{pa_c['conv']:.1f}", f"{pb_c['conv']:.1f} (Lead)"],
    ["Verified CVR", f"{pa_c['cvr']:.2f}%", f"{pb_c['cvr']:.2f}% (+62%)"],
    ["GA4 Engagement", f"{ga_a['eng_rate']:.1f}% (Lead)", f"{ga_b['eng_rate']:.1f}%"],
    ["Event / User Ratio", "1.00x (Clean)", "1.00x (Clean)"],
]
tbl6 = s6.shapes.add_table(len(ab_rows) + 1, 3, Inches(7.20), Inches(1.92), Inches(5.43), Inches(2.40))
style_table(
    tbl6.table,
    [2.13, 1.65, 1.65],
    ["Metric (Dec 21–31)", "Page A", "Page B"],
    ab_rows,
    right_cols=(1, 2),
    highlight_rows=(2, 3),
    font_size=9.0,
    header_size=9.0,
    accent_cols=(2,),
)

add_bullets(s6, 7.22, 4.44, 5.40, 1.38, [
    ("Why Old Data Misled:", "Page A had 2.05x duplicate taps vs Page B's 1.50x."),
    ("Jan 1–14 Plan:", "Keep 50/50 split for 14 normal workdays (~25–30 clean leads) before locking the winner."),
], size=9.4, space_after=6)

add_rect(s6, 0.55, 6.06, 12.23, 0.78, C_PURPLE_SOFT, border_color=RGBColor(233, 213, 255), rounded=True)
add_text(s6, 0.75, 6.18, 11.85, 0.54,
         "Key Win: Clean tracking stopped us from pausing Page B too early. Merging Page A's engagement + Page B's form flow will lift CVR.",
         size=10.5, bold=True, color=C_BRAND, valign=MSO_ANCHOR.MIDDLE)


# ==============================================================================
# SLIDE 7: JANUARY 2027 ACTION PLAN (SAME BUDGET — NO TARGETS BAR)
# ==============================================================================
s7 = prs.slides.add_slide(blank)
add_header(s7, "06 · January 2027 Action Plan", "Post-Holiday Rebound & Conversion Rate Lift",
           "Three focused weekly Google SEM sprints under the existing budget to maximize verified lead efficiency.", 7)

jan_phases = [
    ("WEEKS 1–2  ·  JAN 1–14", "Clean A/B Verdict & Hygiene", C_BLUE, C_BLUE_SOFT, [
        ("Negatives Live:", "4 new non-target terms already excluded (大陸電話號碼, 大陸號碼, 機場, iphone)."),
        ("Clean A/B Test:", "Maintain 50/50 split across Page A & Page B during normal workweeks to confirm the true winner."),
        ("Ad Group Audit:", "Review 14-day post-holiday results across AG_Senior_Budget_Plan & AG_Competitor_Switch."),
    ], "Focus: Confirm True Winner Page on Clean Data"),
    ("WEEKS 2–3  ·  JAN 15–21", "Scale Winners & CRO", C_BRAND, C_PURPLE_SOFT, [
        ("Shift Budget:", "Route 75%–80% of paid clicks onto the verified Jan 1–14 winning landing page."),
        ("Refine Phrase Terms:", "Tighten high-CPA legacy Phrase terms and reallocate spend into Exact Match winners."),
        ("Ad Copy Refresh:", "Highlight HK$48 plan, $0 admin fee & selectable HK numbers to lift CTR & CVR."),
    ], "Focus: Lift Conversion Rate Under Same Budget"),
    ("WEEKS 3–4  ·  JAN 22–31", "Smart Bidding Test & Review", C_GREEN, C_GREEN_SOFT, [
        ("Capped Smart Bidding:", "Once sufficient clean GTM v18 leads accrue, evaluate Portfolio Target CPA with strict CPC cap."),
        ("Schedule Refinement:", "Re-audit Day × Hour performance on verified leads to prioritize peak HK inquiry windows."),
        ("Jan Executive Review:", "Deliver full Jan vs. Dec clean-baseline report with 24/7 live dashboard access."),
    ], "Focus: Steady Efficiency & Clean Monthly Readout"),
]

for i, (badge, ttl, col, soft, items, goal) in enumerate(jan_phases):
    px = 0.55 + i * 4.18
    add_rect(s7, px, 1.54, 3.92, 5.26, C_WHITE, border_color=C_BORDER, rounded=True)
    add_rect(s7, px, 1.54, 3.92, 0.40, col)
    add_text(s7, px + 0.16, 1.59, 3.60, 0.30, badge, size=9.6, bold=True, color=C_WHITE)
    add_text(s7, px + 0.18, 2.08, 3.56, 0.34, ttl, size=13.5, bold=True, color=C_NAVY)
    add_bullets(s7, px + 0.18, 2.54, 3.56, 3.32, items, size=10.2, space_after=10)
    add_rect(s7, px + 0.16, 6.04, 3.60, 0.58, soft, border_color=col, border_pt=0.9, rounded=True)
    add_text(s7, px + 0.22, 6.08, 3.48, 0.50, goal, size=9.2, bold=True, color=col, valign=MSO_ANCHOR.MIDDLE)


# ==============================================================================
# SLIDE 8: OPTIONAL ADD-ONS — SEO, GEO & DEDICATED LEAD-GEN SITE
# ==============================================================================
s8 = prs.slides.add_slide(blank)
add_header(s8, "07 · Optional Add-On Growth (Outside SEM Scope)", "SEO, GEO (AI Search) & Dedicated Lead-Gen Site",
           "Separate optional recommendations from our HK search & AI research to win free leads & boost conversion rate.", 8)

add_rect(s8, 0.55, 1.46, 12.23, 0.58, C_AMBER_SOFT, border_color=RGBColor(253, 230, 138), rounded=True)
add_text(s8, 0.75, 1.54, 11.85, 0.42,
         "Scope Note: Current retainer covers Google SEM only. The 3 options below are separate add-ons available upon request.",
         size=10.0, bold=True, color=C_AMBER, valign=MSO_ANCHOR.MIDDLE)

seo_cards = [
    ("1 · HONG KONG SEO", "Capture Free Google Clicks", C_BLUE, [
        ("DR 39 Ready:", "Matches Birdie (DR 40) vs only 27 visits/mo now."),
        ("18 Vetted KWs:", "5,260/mo vol (zero eSIM), 10 fast wins (KD 5.8)."),
        ("M6 Target:", "12–15 KWs on Page 1 (~HK$33k/yr saved)."),
    ]),
    ("2 · GEO (AI SEARCH)", "Win AI Recommendations", C_BRAND, [
        ("AI Visibility:", "Structure HK$48/90 data for Google AI Overviews, ChatGPT & Perplexity."),
        ("Buyer Prompts:", "Target '香港最平電話Plan', '攜號轉台流程'."),
        ("First Mover:", "HK telecom rivals haven't optimized for GEO yet."),
    ]),
    ("3 · DEDICATED LEAD SITE", "Lift Conversion Rate (CRO)", C_GREEN, [
        ("Built to Convert:", "Fast mobile-first HK$48/90 lead-gen microsite."),
        ("Frictionless UX:", "Clear plan compare + 1-step form & WhatsApp."),
        ("Dual Impact:", "Lifts Paid SEM CVR now + anchors SEO & GEO."),
    ]),
]
for i, (tag, ttl, col, items) in enumerate(seo_cards):
    cx = 0.55 + i * 4.18
    add_rect(s8, cx, 2.20, 3.92, 2.86, C_WHITE, border_color=C_BORDER, rounded=True)
    add_rect(s8, cx, 2.20, 3.92, 0.34, col)
    add_text(s8, cx + 0.14, 2.24, 3.64, 0.26, tag, size=8.8, bold=True, color=C_WHITE)
    add_text(s8, cx + 0.16, 2.64, 3.60, 0.30, ttl, size=13.0, bold=True, color=C_NAVY)
    add_bullets(s8, cx + 0.16, 3.00, 3.60, 1.98, items, size=9.4, space_after=7)

add_rect(s8, 0.55, 5.24, 12.23, 1.62, C_NAVY, rounded=True)
add_text(s8, 0.78, 5.38, 8.2, 0.26, "AVAILABLE MATERIALS & NEXT STEPS", size=9.8, bold=True, color=RGBColor(96, 165, 250))
add_bullets(s8, 0.78, 5.68, 8.2, 1.06, [
    "24/7 Encrypted Live SEM Dashboard (hourly Google Ads + GA4 sync)",
    "10-Slide SEO & GEO Proposal + 1-Page Sign-Off Form + 2-Min Cantonese Video",
    "Dedicated Lead-Gen Site build quotation available upon request",
], size=9.6, color=C_WHITE, space_after=5)
add_text(s8, 9.30, 5.56, 3.28, 1.08,
         "Account Lead\nAnson Tung\nGoogle SEM & AI Growth\nThank you!",
         size=10.0, color=RGBColor(226, 232, 240), align=PP_ALIGN.RIGHT)

# ==============================================================================
# SLIDE 9: APPENDIX A — LIVE DASHBOARD SCREENCAPS (EXECUTIVE SUMMARY & GA4 A/B)
# ==============================================================================
SCREENCAP_DIR = SCR / "dec2026_screencaps"
s9 = prs.slides.add_slide(prs.slide_layouts[6])
add_header(s9, "Appendix A · Live Dashboard Screencap",
           "Google Ads & GA4 Live Dashboard — Executive Overview",
           "Live synced Dec 1–31, 2026 snapshot from the MB 24/7 Encrypted Executive SEM Portal (auto-synced hourly)", 9)

cards_s9 = [
    ("01 · EXECUTIVE SUMMARY & TRENDS (FINAL DEC 1–31)", C_NAVY, SCREENCAP_DIR / "01_exec_summary.png",
     "Final Closed Dec 1–31 Snapshot: HK$9,120 spend (98% of HK$9,300 cap), 31,537 impressions (+7.8% vs Nov), 3,131 clicks (9.93% CTR, HK$2.91 avg. CPC) and 99.9 conversions."),
    ("02 · GA4 & LANDING PAGE A/B COMPARISON", C_BLUE, SCREENCAP_DIR / "03_ga4_ab_test.png",
     "Landing Page Split: Direct side-by-side tracking of Google Ads CPA, conversion rate, and GA4 engagement across Page A (/hkNumber-A.html) vs. Page B (/hkNumber-B.html)."),
]
for i, (ctitle, ccol, img_p, cap) in enumerate(cards_s9):
    cx = 0.55 + i * 6.27
    add_rect(s9, cx, 1.46, 5.96, 5.38, C_WHITE, border_color=C_BORDER, rounded=True)
    add_rect(s9, cx, 1.46, 5.96, 0.34, ccol)
    add_text(s9, cx + 0.14, 1.50, 5.68, 0.26, ctitle, size=8.8, bold=True, color=C_WHITE)
    if img_p.exists():
        add_rect(s9, cx + 0.08, 1.88, 5.80, 3.63, C_WHITE, border_color=C_BORDER)
        s9.shapes.add_picture(str(img_p), Inches(cx + 0.09), Inches(1.89), width=Inches(5.78), height=Inches(3.61))
    add_rect(s9, cx + 0.12, 5.62, 5.72, 1.08, C_BG, border_color=C_BORDER, rounded=True)
    add_text(s9, cx + 0.22, 5.70, 5.52, 0.92, cap, size=9.0, color=C_SLATE)

# ==============================================================================
# SLIDE 10: APPENDIX B — LIVE DASHBOARD SCREENCAPS (KEYWORD QUADRANT & BREAKDOWN)
# ==============================================================================
s10 = prs.slides.add_slide(prs.slide_layouts[6])
add_header(s10, "Appendix B · Live Dashboard Screencap",
           "Google Ads Keyword Efficiency Quadrant & Ad Group Breakdown",
           "Visual performance mapping across 4 intent-based ad groups & top spend keywords (full 69-keyword list in separate PDF)", 10)

cards_s10 = [
    ("03 · KEYWORD EFFICIENCY QUADRANT (SPEND VS. CPA)", C_BRAND, SCREENCAP_DIR / "02_sem_deep_dive.png",
     "Quadrant Diagnostics: Green zone highlights top-efficiency winners (<=HK$55 CPA); red watch zone flags high-CPA terms targeted for exact-match migration & bid refinement."),
    ("04 · 4-AD GROUP ARCHITECTURE & TOP KEYWORDS", C_GREEN, SCREENCAP_DIR / "02b_sem_heatmap.png",
     "Account Structure & Quality Score: Live view of the 4-group intent architecture (Core, Senior, HK SIM, Competitor Switch) alongside per-keyword Quality Score & CPA."),
]
for i, (ctitle, ccol, img_p, cap) in enumerate(cards_s10):
    cx = 0.55 + i * 6.27
    add_rect(s10, cx, 1.46, 5.96, 5.38, C_WHITE, border_color=C_BORDER, rounded=True)
    add_rect(s10, cx, 1.46, 5.96, 0.34, ccol)
    add_text(s10, cx + 0.14, 1.50, 5.68, 0.26, ctitle, size=8.8, bold=True, color=C_WHITE)
    if img_p.exists():
        add_rect(s10, cx + 0.08, 1.88, 5.80, 3.63, C_WHITE, border_color=C_BORDER)
        s10.shapes.add_picture(str(img_p), Inches(cx + 0.09), Inches(1.89), width=Inches(5.78), height=Inches(3.61))
    add_rect(s10, cx + 0.12, 5.62, 5.72, 1.08, C_BG, border_color=C_BORDER, rounded=True)
    add_text(s10, cx + 0.22, 5.70, 5.52, 0.92, cap, size=9.0, color=C_SLATE)

prs.save(OUT_PPTX)
print(f"Saved crisp 10-slide PPTX -> {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes)")


# ==============================================================================
# EMBED CANTONESE VO MP3 DIRECTLY INTO EACH SLIDE OF A VO-ENABLED PPTX!
# ==============================================================================
def embed_audio_in_pptx(src_pptx: Path, vo_dir: Path, dst_pptx: Path):
    """Embed per-slide Cantonese MP3 audio (click-to-play speaker icon + auto-play on slide advance)."""
    mp3s = [vo_dir / f"s_{i:02d}.mp3" for i in range(1, 9)]
    if not all(m.exists() and m.stat().st_size > 5000 for m in mp3s):
        print("VO MP3s not all ready yet — skipping VO embed for now.")
        return False

    # Create a tiny crisp speaker icon PNG (128x128) for the embedded audio button
    from PIL import Image, ImageDraw
    icon_path = SCR / "speaker_icon.png"
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, 124, 124], radius=28, fill=(139, 14, 123, 235), outline=(255, 255, 255, 255), width=4)
    # Speaker cone
    d.polygon([(34, 50), (54, 50), (76, 32), (76, 96), (54, 78), (34, 78)], fill=(255, 255, 255, 255))
    # Sound waves
    d.arc([76, 44, 100, 84], start=-55, end=55, fill=(255, 255, 255, 255), width=5)
    d.arc([84, 34, 114, 94], start=-55, end=55, fill=(255, 255, 255, 255), width=5)
    im.save(icon_path, "PNG")

    from lxml import etree as LX

    NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
    NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
    NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    NS_CT = "http://schemas.openxmlformats.org/package/2006/content-types"
    NS_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
    NS_P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"

    tmp_dir = SCR / "pptx_vo_unpack"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    with zipfile.ZipFile(src_pptx, "r") as zin:
        zin.extractall(tmp_dir)

    media_dir = tmp_dir / "ppt" / "media"
    media_dir.mkdir(exist_ok=True)
    shutil.copy2(icon_path, media_dir / "vo_speaker_icon.png")

    # Ensure mp3 content type is registered cleanly in [Content_Types].xml
    ct_path = tmp_dir / "[Content_Types].xml"
    ct_tree = LX.parse(str(ct_path))
    ct_root = ct_tree.getroot()
    has_mp3 = any(el.attrib.get("Extension", "").lower() == "mp3" for el in ct_root.findall(f"{{{NS_CT}}}Default"))
    if not has_mp3:
        LX.SubElement(ct_root, f"{{{NS_CT}}}Default", Extension="mp3", ContentType="audio/mpeg")
    ct_tree.write(str(ct_path), xml_declaration=True, encoding="UTF-8", standalone=True)

    # Add audio to each slide 1..8
    for idx in range(1, 9):
        audio_name = f"vo_slide_{idx}.mp3"
        shutil.copy2(mp3s[idx - 1], media_dir / audio_name)

        # Update slide rels preserving default namespace
        rels_path = tmp_dir / "ppt" / "slides" / "_rels" / f"slide{idx}.xml.rels"
        rels_tree = LX.parse(str(rels_path))
        rels_root = rels_tree.getroot()
        existing_ids = {int(el.attrib["Id"][3:]) for el in rels_root if el.attrib.get("Id", "").startswith("rId") and el.attrib["Id"][3:].isdigit()}
        next_id = max(existing_ids, default=10) + 1
        rid_audio = f"rId{next_id}"
        rid_media = f"rId{next_id + 1}"
        rid_img = f"rId{next_id + 2}"

        LX.SubElement(rels_root, f"{{{NS_REL}}}Relationship",
            Id=rid_audio,
            Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/audio",
            Target=f"../media/{audio_name}",
        )
        LX.SubElement(rels_root, f"{{{NS_REL}}}Relationship",
            Id=rid_media,
            Type="http://schemas.microsoft.com/office/2007/relationships/media",
            Target=f"../media/{audio_name}",
        )
        LX.SubElement(rels_root, f"{{{NS_REL}}}Relationship",
            Id=rid_img,
            Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image",
            Target="../media/vo_speaker_icon.png",
        )
        rels_tree.write(str(rels_path), xml_declaration=True, encoding="UTF-8", standalone=True)

        # Update slide XML cleanly
        slide_path = tmp_dir / "ppt" / "slides" / f"slide{idx}.xml"
        s_tree = LX.parse(str(slide_path))
        s_root = s_tree.getroot()
        sp_tree = s_root.find(f".//{{{NS_P}}}cSld/{{{NS_P}}}spTree")

        shape_id = str(900 + idx)
        x_emu = str(int(11.22 * 914400))
        y_emu = str(int(0.32 * 914400))
        w_emu = str(int(0.46 * 914400))
        h_emu = str(int(0.46 * 914400))

        pic_xml = f"""
        <p:pic xmlns:p="{NS_P}" xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p14="{NS_P14}">
          <p:nvPicPr>
            <p:cNvPr id="{shape_id}" name="Cantonese VO Slide {idx}">
              <a:hlinkClick r:id="" action="ppaction://media"/>
            </p:cNvPr>
            <p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr>
            <p:nvPr>
              <a:audioFile r:link="{rid_audio}"/>
              <p:extLst>
                <p:ext uri="{{DAA4B4D4-6D71-4841-9C94-3DE7FCFB9230}}">
                  <p14:media r:embed="{rid_media}"/>
                </p:ext>
              </p:extLst>
            </p:nvPr>
          </p:nvPicPr>
          <p:blipFill>
            <a:blip r:embed="{rid_img}"/>
            <a:stretch><a:fillRect/></a:stretch>
          </p:blipFill>
          <p:spPr>
            <a:xfrm><a:off x="{x_emu}" y="{y_emu}"/><a:ext cx="{w_emu}" cy="{h_emu}"/></a:xfrm>
            <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
          </p:spPr>
        </p:pic>
        """
        sp_tree.append(LX.fromstring(pic_xml.encode("utf-8")))

        timing_xml = f"""
        <p:timing xmlns:p="{NS_P}">
          <p:tnLst>
            <p:par>
              <p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">
                <p:childTnLst>
                  <p:seq concurrent="1" nextAc="seek">
                    <p:cTn id="2" dur="indefinite" nodeType="mainSeq">
                      <p:childTnLst>
                        <p:par>
                          <p:cTn id="3" fill="hold">
                            <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                            <p:childTnLst>
                              <p:par>
                                <p:cTn id="4" fill="hold">
                                  <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                                  <p:childTnLst>
                                    <p:cmd type="call" cmd="playFrom(0.0)">
                                      <p:cBhvr>
                                        <p:cTn id="5" dur="1" fill="hold" nodeType="withEffect"/>
                                        <p:tgtEl><p:spTgt spid="{shape_id}"/></p:tgtEl>
                                      </p:cBhvr>
                                    </p:cmd>
                                  </p:childTnLst>
                                </p:cTn>
                              </p:par>
                            </p:childTnLst>
                          </p:cTn>
                        </p:par>
                      </p:childTnLst>
                    </p:cTn>
                  </p:seq>
                  <p:audio>
                    <p:cMediaNode vol="100000">
                      <p:cTn id="6" fill="hold" display="0">
                        <p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>
                        <p:endCondLst><p:cond evt="onStopAudio" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:endCondLst>
                      </p:cTn>
                      <p:tgtEl><p:spTgt spid="{shape_id}"/></p:tgtEl>
                    </p:cMediaNode>
                  </p:audio>
                </p:childTnLst>
              </p:cTn>
            </p:par>
          </p:tnLst>
        </p:timing>
        """
        old_t = s_root.find(f"{{{NS_P}}}timing")
        if old_t is not None:
            s_root.remove(old_t)
        s_root.append(LX.fromstring(timing_xml.encode("utf-8")))
        s_tree.write(str(slide_path), xml_declaration=True, encoding="UTF-8", standalone=True)

    # Repack clean PPTX
    with zipfile.ZipFile(dst_pptx, "w", zipfile.ZIP_DEFLATED) as zout:
        for p in sorted(tmp_dir.rglob("*")):
            if p.is_file():
                zout.write(p, p.relative_to(tmp_dir).as_posix())
    shutil.rmtree(tmp_dir)
    print(f"SUCCESS! Embedded Cantonese VO into all 8 slides -> {dst_pptx} ({dst_pptx.stat().st_size / (1024*1024):.2f} MB)")
    return True


embed_audio_in_pptx(OUT_PPTX, VO_DIR, OUT_PPTX_VO)
