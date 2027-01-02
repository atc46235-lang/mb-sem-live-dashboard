import json
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

SCRATCH = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/08d8c977-bbdc-4a90-8c6b-c3d185bc3e5e/scratch")
LOGO_PATH = Path("/home/antigravity/MB_Multibyte_Info_Logo_HD.png")
OUT_PPTX = Path("/home/antigravity/MB_HK_SEO_Growth_Proposal_Dec2026.pptx")

seo = json.loads((SCRATCH / "seo_snapshot.json").read_text(encoding="utf-8"))
bad = ("esim", "e sim", "e-sim", "大陸", "澳門", "新加坡", "日本", "台灣", "漫遊", "旅遊")
opps = [o for o in seo["opportunities"] if not any(b in o["keyword"].lower() for b in bad)]

# Palette (Corporate Pearl + Deep Navy + MB Purple + Cobalt + Emerald)
C_BG = RGBColor(246, 248, 252)
C_WHITE = RGBColor(255, 255, 255)
C_NAVY = RGBColor(15, 23, 42)
C_SLATE = RGBColor(71, 85, 105)
C_MUTED = RGBColor(100, 116, 139)
C_BORDER = RGBColor(226, 232, 240)
C_BRAND = RGBColor(139, 14, 123)     # MB signature purple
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
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color, border_color=None, border_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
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


def add_text(slide, x, y, w, h, text, size=12, bold=False, color=C_NAVY, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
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


def add_bullets(slide, x, y, w, h, items, size=11.5, color=C_SLATE, space_after=6):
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
    # Top brand accent bar
    add_rect(slide, 0, 0, 13.333, 0.08, C_BRAND)
    add_rect(slide, 4.5, 0, 8.833, 0.08, C_BLUE)
    # Section tag pill
    add_text(slide, 0.55, 0.24, 5.5, 0.25, section_tag.upper(), size=9.5, bold=True, color=C_BLUE)
    add_text(slide, 0.55, 0.48, 10.6, 0.45, title, size=22, bold=True, color=C_NAVY)
    add_text(slide, 0.55, 0.93, 10.8, 0.32, subtitle, size=11.5, color=C_MUTED)
    # Mini MB logo top right
    if LOGO_PATH.exists():
        slide.shapes.add_picture(str(LOGO_PATH), Inches(11.88), Inches(0.24), height=Inches(0.68))
    # Subtle divider
    add_rect(slide, 0.55, 1.28, 12.23, 0.015, C_BORDER)
    # Footer
    add_rect(slide, 0.55, 7.04, 12.23, 0.012, C_BORDER)
    add_text(slide, 0.55, 7.10, 9.5, 0.28, "MB 博元訊息 (Multibyte Info)  |  Optional Hong Kong SEO Growth Proposal  |  Prepared by Anson Tung", size=8.5, color=C_MUTED)
    add_text(slide, 11.4, 7.10, 1.38, 0.28, f"Page {page_num} / 10", size=8.5, bold=True, color=C_SLATE, align=PP_ALIGN.RIGHT)


def style_table(table, col_widths, headers, rows, right_cols=(), highlight_rows=(), font_size=9.3, header_size=9.5, accent_cols=()):
    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)
    # Header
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
    # Data rows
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
# SLIDE 1: COVER SLIDE
# ==============================================================================
s1 = prs.slides.add_slide(blank)
set_bg(s1, C_NAVY)
# Right accent panel
add_rect(s1, 9.25, 0, 4.083, 7.5, RGBColor(22, 35, 62))
add_rect(s1, 0, 0, 13.333, 0.12, C_BRAND)
add_rect(s1, 4.5, 0, 8.833, 0.12, C_BLUE)

# Client HD Logo inside clean white badge
add_rect(s1, 0.72, 0.72, 2.55, 1.55, C_WHITE, rounded=True)
if LOGO_PATH.exists():
    s1.shapes.add_picture(str(LOGO_PATH), Inches(0.95), Inches(0.86), height=Inches(1.26))

add_text(s1, 0.72, 2.58, 8.1, 0.35, "OPTIONAL ADD-ON SERVICE PROPOSAL  ·  HONG KONG SEARCH GROWTH", size=10.5, bold=True, color=RGBColor(96, 165, 250))
add_text(s1, 0.72, 2.98, 8.2, 1.45, "Hong Kong SEO & GEO\nGrowth Proposal", size=38, bold=True, color=C_WHITE)
add_text(s1, 0.72, 4.62, 7.9, 0.9, "Capturing Free Google HK & AI Search (GEO) Leads for HK$48/HK$90\nPhysical SIM Plans & Number Port-In — Complementing Google SEM", size=14.5, color=RGBColor(203, 213, 225))

# Cover metadata bar
add_rect(s1, 0.72, 5.88, 7.9, 0.015, RGBColor(51, 65, 85))
add_text(s1, 0.72, 6.04, 3.8, 0.9, "PREPARED FOR\nMB 博元訊息 (Multibyte Info)\nHong Kong Telecom Division", size=10.5, color=RGBColor(226, 232, 240))
add_text(s1, 4.72, 6.04, 4.1, 0.9, "PREPARED BY\nAnson Tung  ·  Digital Growth Strategy\n31 December 2026  |  HK Search Intelligence Refresh", size=10.5, color=RGBColor(226, 232, 240))

# Right panel: 3 headline proof points (Fresh Dec 30, 2026 Search Intelligence HK)
add_text(s1, 9.65, 0.95, 3.3, 0.35, "KEY OPPORTUNITY (DEC 30)", size=10, bold=True, color=RGBColor(148, 163, 184))
cover_stats = [
    ("DR 36", "Existing Domain Authority", "multi-byte.com beats ValueGB (DR 33) — strong launchpad for fast Google HK rankings.", C_BRAND),
    ("14,920 / mo", "Rivals' Free HK Traffic", "Club SIM, Birdie & ValueGB earn ~HK$27,760/mo in free Google HK search clicks (+23% vs mid-Dec!).", C_BLUE),
    ("~HK$33k+ / yr", "Ad-Spend Savings Upside", "Capturing 10% of rivals' organic traffic (~1,500 visits/mo) builds a permanent zero-CPC lead engine.", C_GREEN),
]
for idx, (big, ttl, desc, col) in enumerate(cover_stats):
    cy = 1.52 + idx * 1.78
    add_rect(s1, 9.62, cy, 3.22, 1.54, RGBColor(30, 46, 78), border_color=RGBColor(51, 74, 114), rounded=True)
    add_rect(s1, 9.62, cy + 0.14, 0.08, 1.26, col)
    add_text(s1, 9.84, cy + 0.12, 2.85, 0.42, big, size=22, bold=True, color=C_WHITE)
    add_text(s1, 9.84, cy + 0.56, 2.85, 0.28, ttl, size=10.5, bold=True, color=RGBColor(191, 219, 254))
    add_text(s1, 9.84, cy + 0.84, 2.85, 0.62, desc, size=8.8, color=RGBColor(203, 213, 225))


# ==============================================================================
# SLIDE 2: EXECUTIVE SUMMARY — WHY SEO & GEO NOW?
# ==============================================================================
s2 = prs.slides.add_slide(blank)
add_header(s2, "01 · Executive Summary", "Why Add SEO & GEO Now? Turning Authority into Free Leads",
           "Rivals' free HK search traffic jumped to 14,920/mo in late December — capturing 10% builds a permanent zero-CPC lead engine.", 2)

# 3 Hero Business Case Cards
cards2 = [
    ("01 · UNTAPPED ASSET", "DR 36 Authority Ready", "multi-byte.com holds Domain Rating 36 (exceeding ValueGB's DR 33), yet ranks for only 4 HK organic keywords (42 combined visits/mo across both MB domains).", C_BRAND, C_PURPLE_SOFT),
    ("02 · GROWING GAP", "14,920 Free Rival Visits/mo", "Club SIM (7,779), Birdie (6,369) & ValueGB (772) now capture 14,920 free HK clicks/mo worth ~HK$27,760/mo in equivalent Google Ads value (Dec 30 HK Data).", C_BLUE, C_BLUE_SOFT),
    ("03 · SEO + GEO + CRO", "Free Leads + Higher CVR", "Launching a dedicated HK$48/HK$90 SEO & GEO conversion hub wins free Google & AI search answers while lifting Paid SEM conversion rate.", C_GREEN, C_GREEN_SOFT),
]
for i, (tag, big, desc, col, soft) in enumerate(cards2):
    cx = 0.55 + i * 4.18
    add_rect(s2, cx, 1.52, 3.92, 2.28, C_WHITE, border_color=C_BORDER, rounded=True)
    add_rect(s2, cx, 1.52, 3.92, 0.08, col)
    add_text(s2, cx + 0.2, 1.72, 3.5, 0.25, tag, size=9, bold=True, color=col)
    add_text(s2, cx + 0.2, 1.98, 3.5, 0.42, big, size=18.5, bold=True, color=C_NAVY)
    add_text(s2, cx + 0.2, 2.48, 3.5, 1.18, desc, size=10.5, color=C_SLATE)

# Bottom Split: How SEM & SEO/GEO Work Together + Scope Clarity
add_rect(s2, 0.55, 4.02, 7.65, 2.75, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s2, 0.78, 4.18, 7.1, 0.34, "How Google SEM + SEO + GEO Multiply ROI Together", size=14, bold=True, color=C_NAVY)
add_bullets(s2, 0.78, 4.58, 7.15, 2.05, [
    ("Immediate + Compounding Growth:", "Google SEM captures urgent buyers today; SEO & GEO build permanent Google Page-1 & AI search citations that keep generating leads with zero click cost."),
    ("Search Data + Ads Keyword Precision:", "Live Google Ads & HK search data show exact converting terms (攜號轉台, HK$48 月費, 最平電話Plan) — zero guesswork."),
    ("GEO (AI Search First-Mover):", "Structuring HK$48/HK$90 comparison & FAQ schema positions MB inside Google AI Overviews, ChatGPT & Perplexity before HK rivals catch up."),
    ("100% Verified Tracking Live:", "GTM v18 (#successMessage backend verification) & GA4 are already live to measure every free organic & AI-referred inquiry accurately."),
], size=10.0, space_after=5)

add_rect(s2, 8.42, 4.02, 4.36, 2.75, C_AMBER_SOFT, border_color=RGBColor(253, 230, 138), rounded=True)
add_text(s2, 8.65, 4.18, 3.9, 0.34, "Clear Scope & Product Alignment", size=13.5, bold=True, color=C_AMBER)
add_bullets(s2, 8.65, 4.58, 3.9, 2.05, [
    ("Separate Optional Service:", "SEO, GEO & dedicated lead-site work are outside our current Google SEM retainer and offered as optional add-ons."),
    ("100% Physical SIM Focus:", "Strictly targets HK$48/HK$90 physical SIM plans, selectable HK numbers & 攜號轉台 (zero eSIM or travel SIM waste)."),
    ("Full Executive Transparency:", "Monthly rank & traffic progress integrates directly into your encrypted MB Live Dashboard."),
], size=10.0, color=C_NAVY, space_after=6)


# ==============================================================================
# SLIDE 3: COMPETITIVE BENCHMARK & MARKET POSITION (DEC 30 SEARCH DATA REFRESH)
# ==============================================================================
s3 = prs.slides.add_slide(blank)
add_header(s3, "02 · Competitive Intelligence (Search Intelligence HK · Dec 30, 2026)", "Market Position vs. Hong Kong Telecom Rivals",
           "Rivals surged to 14,920 free HK visits/mo — Multibyte already beats ValueGB in DR (36 vs 33) and only needs dedicated HK pages.", 3)

# Left chart card
add_rect(s3, 0.55, 1.48, 6.22, 4.45, C_WHITE, border_color=C_BORDER, rounded=True)
s3.shapes.add_picture(str(SCRATCH / "seo_chart1_position.png"), Inches(0.65), Inches(1.58), width=Inches(6.02))

# Right table card
add_rect(s3, 6.95, 1.48, 5.83, 4.45, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s3, 7.15, 1.62, 5.4, 0.32, "HK Organic Share-of-Voice (HK Search Data: 30 Dec 2026)", size=13, bold=True, color=C_NAVY)

tbl3_shape = s3.shapes.add_table(6, 5, Inches(7.15), Inches(2.04), Inches(5.43), Inches(2.65))
style_table(
    tbl3_shape.table,
    [1.68, 0.65, 0.92, 1.05, 1.13],
    ["Brand / Domain", "DR", "HK KWs", "Free Visits", "Value / mo"],
    [
        ["Club SIM (#1)", "46", "510", "7,779", "HK$11,000"],
        ["Birdie 自由鳥 (#2)", "40", "546", "6,369", "HK$15,170"],
        ["ValueGB (#3)", "33", "90", "772", "HK$1,590"],
        ["MB Official (Client)", "30", "41", "25", "HK$33"],
        ["MB Mall (Client)", "36", "4", "17", "HK$18"],
    ],
    right_cols=(1, 2, 3, 4),
    highlight_rows=(3, 4),
)

add_text(s3, 7.15, 4.82, 5.43, 0.98,
         "Key Diagnostic Finding (Updated Dec 30):\nValueGB ranks #3 with 772 free monthly visits (18x MB's traffic) despite having LOWER domain authority (DR 33) than multi-byte.com (DR 36). Multibyte has no authority bottleneck — it simply lacks dedicated HK SEO & GEO landing hubs.",
         size=9.7, color=C_SLATE)

# Bottom executive takeaway bar
add_rect(s3, 0.55, 6.08, 12.23, 0.78, C_BLUE_SOFT, border_color=RGBColor(191, 219, 254), rounded=True)
add_text(s3, 0.75, 6.18, 11.85, 0.6,
         "Strategic Verdict: Rivals' free HK traffic expanded +23% in late December (12,139 -> 14,920/mo). Launching focused HK physical-SIM & port-in hubs gives Multibyte a clear 90-to-180-day path to overtake ValueGB (#3).",
         size=10.6, bold=True, color=C_NAVY)


# ==============================================================================
# SLIDE 4: COMPETITOR KEYWORD AUDIT & COMMERCIAL FILTERING METHODOLOGY
# ==============================================================================
s4 = prs.slides.add_slide(blank)
add_header(s4, "03 · Competitor Keyword Audit (Search Intelligence HK · Dec 30)", "Competitor Traffic Audit & Strict Keyword Filtering",
           "We audited 220+ live top organic traffic terms from Club SIM, Birdie & ValueGB to isolate high-converting HK$48/HK$90 plan targets.", 4)

# Left bubble chart
add_rect(s4, 0.55, 1.48, 6.22, 4.45, C_WHITE, border_color=C_BORDER, rounded=True)
s4.shapes.add_picture(str(SCRATCH / "seo_chart2_opps.png"), Inches(0.65), Inches(1.58), width=Inches(6.02))

# Right commercial filtering & audit methodology card
add_rect(s4, 6.95, 1.48, 5.83, 4.45, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s4, 7.15, 1.60, 5.45, 0.30, "Commercial Filtering Discipline (Why Only 18 Selected)", size=13, bold=True, color=C_NAVY)

add_rect(s4, 7.15, 1.98, 5.43, 1.56, C_GREEN_SOFT, border_color=RGBColor(187, 247, 208), rounded=True)
add_text(s4, 7.30, 2.05, 5.15, 0.24, "INCLUDED: 18 High-Intent Commercial Targets (5,160 searches/mo)", size=9.6, bold=True, color=C_GREEN)
add_bullets(s4, 7.30, 2.31, 5.15, 1.18, [
    ("Direct Product Fit:", "HK$48 (8GB+2GB CN/MO) & HK$90 (20GB) physical SIM postpaid plans, HK$0 admin fee, selectable new HK numbers & 攜號轉台."),
    ("Easier Competition (Dec 30):", "Key terms got EVEN easier — '轉台' dropped to KD 13, '手機轉台' to KD 12 & '香港電話卡' from KD 54 -> KD 45!"),
    ("Proven Domain Trust:", "multibyte.com already ranks #1 for 電話卡實名登記查詢 & #11 for 實名登記 on Google HK."),
], size=8.8, color=C_NAVY, space_after=3)

add_rect(s4, 7.15, 3.66, 5.43, 2.12, RGBColor(254, 242, 242), border_color=RGBColor(254, 202, 202), rounded=True)
add_text(s4, 7.30, 3.74, 5.15, 0.24, "EXCLUDED: High-Volume Mismatches Filtered to Protect ROI", size=9.6, bold=True, color=RGBColor(185, 28, 28))
add_bullets(s4, 7.30, 4.00, 5.15, 1.72, [
    ("eSIM Queries (e.g. e sim, 1,900/mo):", "MB provides physical SIM only — ranking for eSIM brings bounces, not sign-ups."),
    ("Overseas Travel SIMs (大陸/澳門/日本/台灣卡):", "One-off tourist buyers yield low LTV vs recurring monthly HK postpaid subscribers."),
    ("Contract / Pricing Mismatch (無合約轉台, 養號碼):", "Avoids unqualified $33/yr prepaid hunters misaligned with HK$48 postpaid contract."),
    ("Rival Brand Terms (Club SIM, Birdie, SoSIM):", "Navigational brand traffic converts poorly organically (handled via Paid SEM instead)."),
], size=8.8, color=C_SLATE, space_after=3)

# Bottom callout
add_rect(s4, 0.55, 6.08, 12.23, 0.78, C_BLUE_SOFT, border_color=RGBColor(191, 219, 254), rounded=True)
add_text(s4, 0.75, 6.18, 11.85, 0.6,
         "Evaluation Verdict: Rather than chasing vanity traffic, our 18 vetted targets focus 100% on Hong Kong buyers actively comparing monthly mobile plans, new HK numbers & number port-in — where Multibyte's HK$48 offer has a decisive price advantage.",
         size=10.5, bold=True, color=C_NAVY)


# ==============================================================================
# SLIDE 5: TARGET SEO KEYWORD MASTER LIST — PART 1 (TIER 1 FAST WINS)
# ==============================================================================
s5 = prs.slides.add_slide(blank)
add_header(s5, "04 · Target Keyword Master List (Part 1 of 2)", "Tier-1 Fast-Win Target Keywords & Ranking Goals (KD 1-14)",
           "10 highest-ROI, lowest-competition HK keywords (2,860 searches/mo) prioritized for Page-1 entry in Months 2-3 & Top 3-5 by Month 6.", 5)

add_rect(s5, 0.55, 1.46, 12.23, 4.58, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s5, 0.75, 1.56, 8.2, 0.28, "Tier-1 Priority Keywords (HK Search Data Verified: 30 Dec 2026)", size=12.5, bold=True, color=C_NAVY)
add_text(s5, 8.80, 1.58, 3.78, 0.26, "Subtotal: 2,860 searches/mo  |  Avg KD: 6.7", size=9.8, bold=True, color=C_GREEN, align=PP_ALIGN.RIGHT)

t1_rows = [
    ["1", "攜號轉台", "450", "1", "Birdie #1 (47/mo)", ">#100", "Top 8 (Page 1)", "Top 3 (Page 1)", "Port-In Pillar Hub (M1)"],
    ["2", "帶號碼轉台", "100", "1", "Birdie #1 (12/mo)", ">#100", "Top 5 (Page 1)", "Top 3 (Page 1)", "Port-In Pillar Hub (M1)"],
    ["3", "自選電話號碼上台", "60", "1", "Birdie #1 (22/mo)", ">#100", "Top 5 (Page 1)", "Top 3 (Page 1)", "New HK Number Hub (M1)"],
    ["4", "最平手機月費計劃", "500", "5", "Club SIM #10 (11/mo)", ">#100", "Top 8 (Page 1)", "Top 3-5 (Page 1)", "HK$48 Plan Hub (M1)"],
    ["5", "上網plan", "500", "14", "Club SIM #1 (20/mo)", ">#100", "Top 10 (Page 1)", "Top 5 (Page 1)", "HK$48/90 Data Comparison"],
    ["6", "電話月費計劃", "200", "7", "Club SIM #1 (12/mo)", ">#100", "Top 8 (Page 1)", "Top 3-5 (Page 1)", "HK$48 Plan Hub (M1)"],
    ["7", "月費計劃", "200", "8", "Club SIM #1 (16/mo)", ">#100", "Top 10 (Page 1)", "Top 5 (Page 1)", "HK$48 Plan Hub (M1)"],
    ["8", "電話plan", "600", "9", "Club SIM #1 (33/mo)", ">#100", "Top 8 (Page 1)", "Top 3-5 (Page 1)", "HK$48 Plan Hub (M1)"],
    ["9", "電話月費", "150", "10", "Club SIM #1 (8/mo)", ">#100", "Top 8 (Page 1)", "Top 3-5 (Page 1)", "HK$48 Plan Hub (M1)"],
    ["10", "上台月費", "100", "11", "Club SIM #1 (9/mo)", ">#100", "Top 8 (Page 1)", "Top 3-5 (Page 1)", "New HK Number Hub (M1)"],
]

tbl5_shape = s5.shapes.add_table(len(t1_rows) + 1, 9, Inches(0.72), Inches(1.92), Inches(11.88), Inches(3.96))
style_table(
    tbl5_shape.table,
    [0.38, 1.72, 0.72, 0.48, 1.82, 0.80, 1.56, 1.56, 2.84],
    ["#", "Target HK Keyword", "Vol/mo", "KD", "Top Rival (Traffic)", "MB Now", "Month 3 Goal", "Month 6 Goal", "Assigned Landing Hub"],
    t1_rows,
    right_cols=(0, 2, 3, 5),
    highlight_rows=(0, 3, 7),
    font_size=8.6,
    header_size=8.8,
    accent_cols=(7,),
)

add_rect(s5, 0.55, 6.16, 12.23, 0.74, C_GREEN_SOFT, border_color=RGBColor(187, 247, 208), rounded=True)
add_text(s5, 0.75, 6.26, 11.85, 0.54,
         "Why Tier-1 Moves Fast: All 10 terms have low KD (avg 6.7) while multi-byte.com holds DR 36 authority. '最平手機月費計劃' (500/mo, KD 5) sees Club SIM at #10, and '自選電話號碼上台' (KD 1) matches MB's selectable HK number USP.",
         size=10.2, bold=True, color=C_GREEN)


# ==============================================================================
# SLIDE 6: TARGET KEYWORD LIST PART 2 + RANKING MILESTONE SCORECARD
# ==============================================================================
s6 = prs.slides.add_slide(blank)
add_header(s6, "05 · Target Keyword List (Part 2) & Ranking SLA", "Tier-2/3 Targets & Objective Ranking Progress Scorecard",
           "Completing our 18-keyword tracked portfolio (5,160 searches/mo) with transparent 60 / 90 / 180-day ranking milestones.", 6)

# Top table card: Tier 2 (5 terms) + Tier 3 (3 terms)
add_rect(s6, 0.55, 1.44, 12.23, 3.36, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s6, 0.75, 1.53, 8.0, 0.26, "Tier-2 Core Growth (KD 12-15) & Tier-3 Stretch / Quick-Defend Targets", size=12, bold=True, color=C_NAVY)
add_text(s6, 8.65, 1.55, 3.93, 0.24, "Full Portfolio: 18 Tracked KWs  |  5,160 searches/mo", size=9.4, bold=True, color=C_BRAND, align=PP_ALIGN.RIGHT)

t2_rows = [
    ["T2-11", "4g plan", "150", "13", "Club SIM #2 (56/mo)", ">#100", "Top 10 (Page 1)", "Top 3-5 (Page 1)", "4G Plan Comparison (M2)"],
    ["T2-12", "最平月費計劃", "150", "15", "Club SIM #1 (10/mo)", ">#100", "Top 10 (Page 1)", "Top 5 (Page 1)", "HK$48 Plan Hub (M1-M2)"],
    ["T2-13", "mobile plan", "100", "15", "Club SIM #5 (12/mo)", ">#100", "Top 12 (P1-P2)", "Top 5-8 (Page 1)", "Bilingual HK Plan Hub (M2)"],
    ["T2-14", "手機轉台", "200", "12", "Birdie #1 (24/mo)", ">#100", "Top 10 (Page 1)", "Top 5 (Page 1)", "Port-In Pillar Hub (M1-M2)"],
    ["T2-15", "轉台", "500", "13", "Birdie #1 (47/mo)", ">#100", "Top 10 (Page 1)", "Top 5 (Page 1)", "Port-In Pillar Hub (M2-M3)"],
    ["T3-16", "本地數據卡", "250", "30", "Club SIM #1 (20/mo)", ">#100", "Top 15 (Page 2)", "Top 8-10 (Page 1)", "Physical SIM Guide (M2-M3)"],
    ["T3-17", "香港電話卡", "600", "45", "Club SIM #1 (19/mo)", ">#100", "Top 20 (Page 2)", "Top 8-10 (Page 1)", "Physical SIM Guide (M3-M6)"],
    ["DEF-18", "實名登記", "350", "13", "Club SIM #1 (7/mo)", "#11 (P2)", "Top 5 (M1-M2!)", "Top 3 (Page 1)", "Existing Page + HK$48 CTA"],
]

tbl6_shape = s6.shapes.add_table(len(t2_rows) + 1, 9, Inches(0.72), Inches(1.86), Inches(11.88), Inches(2.84))
style_table(
    tbl6_shape.table,
    [0.68, 1.56, 0.70, 0.48, 1.82, 0.84, 1.50, 1.50, 2.80],
    ["Tier", "Target HK Keyword", "Vol/mo", "KD", "Top Rival (Traffic)", "MB Now", "Month 3 Goal", "Month 6 Goal", "Assigned SEO Page"],
    t2_rows,
    right_cols=(2, 3, 5),
    highlight_rows=(0, 4, 7),
    font_size=8.3,
    header_size=8.5,
    accent_cols=(7,),
)

# Bottom 3 Milestone Accountability Cards
milestones = [
    ("MONTH 1-2  ·  DAY 60 CHECKPOINT", "Indexing & First Page-1 Entries", C_BLUE, C_BLUE_SOFT,
     "• 100% of 18 target keywords indexed on Google HK.\n• Quick lift: '實名登記' #11 -> Page 1 Top 5.\n• 3-5 Tier-1 terms enter Page 1 (Top 10); 10+ in Top 20."),
    ("MONTH 3  ·  DAY 90 CHECKPOINT", "~50% Portfolio on Google HK Page 1", C_BRAND, C_PURPLE_SOFT,
     "• 8-10 of 18 target keywords on Page 1 (Top 10).\n• At least 3+ Tier-1 keywords breaking into Top 5.\n• 14+ tracked terms inside Top 20 (Page 1-2)."),
    ("MONTH 6  ·  DAY 180 GOAL", "65%-80% Page-1 Penetration & Top-5 Share", C_GREEN, C_GREEN_SOFT,
     "• 12-15 of 18 target keywords on Page 1 (Top 10).\n• 6-8 core Tier-1/2 terms ranked in Top 3-5 click zone.\n• Verified monthly via Google Search Console + HK Rank Tracker."),
]
for i, (tag, ttl, col, soft, body) in enumerate(milestones):
    mx = 0.55 + i * 4.18
    add_rect(s6, mx, 4.92, 3.92, 1.58, C_WHITE, border_color=col, border_pt=1.2, rounded=True)
    add_rect(s6, mx, 4.92, 3.92, 0.32, col)
    add_text(s6, mx + 0.14, 4.96, 3.64, 0.24, tag, size=8.6, bold=True, color=C_WHITE)
    add_text(s6, mx + 0.14, 5.28, 3.64, 0.26, ttl, size=10.5, bold=True, color=C_NAVY)
    add_text(s6, mx + 0.14, 5.56, 3.64, 0.88, body, size=8.6, color=C_SLATE)

add_text(s6, 0.55, 6.58, 12.23, 0.40,
         "Accountability & Governance Note: Because no agency can guarantee a fixed #1 spot on a single keyword under Google's rules, project progress is evaluated transparently each month against this 18-keyword Scorecard (Page-1 Count, Top-5 Count, Google Search Impressions & Verified Free Inquiries).",
         size=8.6, color=C_MUTED)


# ==============================================================================
# SLIDE 7: PLAIN-ENGLISH EXECUTION STRATEGY (WHY WE CAN WIN & HOW WE DO IT)
# ==============================================================================
s7 = prs.slides.add_slide(blank)
add_header(s7, "06 · Our Execution Strategy", "How We Turn MB's Authority into Free Customers",
           "Four focused execution steps tailored for Multibyte's HK$48 & HK$90 physical SIM plans.", 7)

pillars = [
    ("STEP 01 · WEBSITE BASICS", "Make the Website Easy for Google to Read", C_BLUE, [
        ("Clean Up Storefront Basics:", "Fix page titles, headings, and mobile loading speed on multi-byte.com and mall.multi-byte.com so Google reads every plan clearly."),
        ("Stand Out in Search Results:", "Display HK$48 / HK$90 pricing and common customer Q&As directly in Google HK search previews to attract more clicks."),
        ("Live Rank Dashboard:", "Connect Google's official search data into your 24/7 Executive Dashboard so you can track all 18 keywords anytime."),
    ]),
    ("STEP 02 · FILL THE CONTENT GAP", "Build Dedicated Pages for Each Customer Search", C_BRAND, [
        ("Close the Exact Gap:", "Rivals win free traffic simply because they have dedicated pages for each topic — MB currently does not."),
        ("Use Our Proven Sales Layout:", "Build focused pages for our 18 target terms (攜號轉台, 最平手機月費, 自選香港號碼, 4G Plan) using the exact layout already proven to convert in Google Ads."),
        ("100% Clear Offer:", "Highlight Physical HK SIM, HK$48 (8GB) / HK$90 (20GB) + 2GB CN/MO, 1,500 mins & $0 admin fee — zero eSIM confusion."),
    ]),
    ("STEP 03 · PROVEN BUYER DATA", "Use Google Ads Insights to Drive Real Inquiries", C_TEAL, [
        ("Target Buyers, Not Browsers:", "Because we already manage your Google Ads, we know which exact HK search terms bring real inquiries — we build SEO pages around those winners first."),
        ("Lower Paid Ad Costs Too:", "Stronger, more relevant plan pages improve Google Ads quality and help strengthen ad performance over time."),
        ("Count Real Inquiries Only:", "Every free inquiry from Google Search is tracked with the exact same strict verification as your paid ads."),
    ]),
    ("STEP 04 · LEVERAGE BRAND TRUST", "Channel MB's Existing Strength (DR 36 & #1 Page)", C_GREEN, [
        ("Fast-Track with Existing Trust:", "MB already holds strong domain trust (DR 36) and ranks #1 for '實名登記'. We link these trusted pages directly into the new HK$48 pages so Google boosts them faster."),
        ("Answer Real HK Questions:", "Publish practical customer guides (轉台流程, 實名登記, 實體SIM卡對比) to capture both Google Search and AI answer summaries."),
        ("100% Official Google Standards:", "Every page is built cleanly for real customers under Google's official guidelines — safe and sustainable for MB's brand."),
    ]),
]

for idx, (tag, ttl, col, bullets) in enumerate(pillars):
    row = idx // 2
    c = idx % 2
    px = 0.55 + c * 6.22
    py = 1.50 + row * 2.72
    add_rect(s7, px, py, 5.98, 2.50, C_WHITE, border_color=C_BORDER, rounded=True)
    add_rect(s7, px, py, 0.10, 2.50, col)
    add_text(s7, px + 0.25, py + 0.14, 3.2, 0.24, tag, size=9, bold=True, color=col)
    add_text(s7, px + 0.25, py + 0.38, 5.5, 0.34, ttl, size=14, bold=True, color=C_NAVY)
    add_bullets(s7, px + 0.25, py + 0.78, 5.55, 1.62, bullets, size=9.6, space_after=5)


# ==============================================================================
# SLIDE 8: 90-DAY ACTION PLAN & MONTHLY DELIVERABLES (PLAIN BUSINESS LANGUAGE)
# ==============================================================================
s8 = prs.slides.add_slide(blank)
add_header(s8, "07 · 90-Day Action Plan", "What Gets Built Each Month (Clear 90-Day Plan)",
           "Aligned with your monthly reporting cycle — every month delivers visible new customer pages and measurable ranking progress.", 8)

phases = [
    ("MONTH 1  ·  FOUNDATION", "Site Tune-Up & First 2 Core Pages", C_BLUE, C_BLUE_SOFT, [
        ("Website Health Tune-Up:", "Clean up page titles, mobile speed, and Google indexing across multi-byte.com & mall.multi-byte.com."),
        ("18-Keyword Live Tracker:", "Add the 18-keyword ranking scorecard directly into your existing MB Executive Dashboard."),
        ("Fastest Quick Win (#11 -> Top 5):", "Upgrade your existing '實名登記' page (#11) and add a clear HK$48 offer banner for immediate traffic."),
        ("Launch First 2 Core Pages:", "Publish dedicated HK pages for '攜號轉台 / 帶號碼轉台' (low competition) & '最平手機月費計劃'."),
    ], "Deliverable: Site Tune-Up + Live Tracker + 2 New Pages"),
    ("MONTH 2  ·  EXPANSION", "3 More Plan Pages & Trust Linking", C_BRAND, C_PURPLE_SOFT, [
        ("Launch 3 Growth Pages:", "Publish '自選全新香港號碼上台', 'HK$48/90 4G上網Plan比較' & '香港本地實體SIM卡指南'."),
        ("Connect Brand Authority:", "Link your trusted homepage (DR 36) and #1 '實名登記' page directly into all 5 new HK$48 pages."),
        ("Richer Google Previews:", "Add clear HK$48/90 plan pricing & FAQ highlights so MB stands out visually on Google HK."),
        ("Day-60 Progress Check:", "Verify all new pages are live on Google HK with the first 3-5 target terms reaching Page 1."),
    ], "Deliverable: 3 New Plan Pages + Trust Links + Day-60 Check"),
    ("MONTH 3  ·  ACCELERATION", "Top-5 Push & Inquiry Optimization", C_GREEN, C_GREEN_SOFT, [
        ("Push Near-Winners to Top 5:", "Strengthen pages ranking #6-#15 so they break into the Top 3-5 positions where most buyers click."),
        ("Turn Free Clicks into Leads:", "Refine call-to-action buttons and inquiry form flow based on real visitor behavior."),
        ("Competitor Watch:", "Re-check Birdie, Club SIM & ValueGB to protect MB's Page-1 gains and spot new openings."),
        ("Day-90 Executive Review:", "Review 8-10+ Page-1 keywords, verified free inquiries & overall cost-per-lead savings vs. plan."),
    ], "Deliverable: Top-5 Push + Day-90 Executive Review"),
]

for i, (badge, ttl, col, soft, items, deliv) in enumerate(phases):
    px = 0.55 + i * 4.18
    add_rect(s8, px, 1.52, 3.92, 5.25, C_WHITE, border_color=C_BORDER, rounded=True)
    add_rect(s8, px, 1.52, 3.92, 0.42, col)
    add_text(s8, px + 0.16, 1.58, 3.6, 0.30, badge, size=10, bold=True, color=C_WHITE)
    add_text(s8, px + 0.18, 2.08, 3.56, 0.38, ttl, size=13.5, bold=True, color=C_NAVY)
    add_bullets(s8, px + 0.18, 2.54, 3.56, 3.32, items, size=9.6, space_after=6)
    add_rect(s8, px + 0.16, 6.02, 3.60, 0.58, soft, border_color=col, border_pt=0.8, rounded=True)
    add_text(s8, px + 0.24, 6.08, 3.44, 0.46, deliv, size=8.9, bold=True, color=col, valign=MSO_ANCHOR.MIDDLE)


# ==============================================================================
# SLIDE 9: COMMERCIAL ROI MODEL & MEASURABLE KPIs
# ==============================================================================
s9 = prs.slides.add_slide(blank)
add_header(s9, "08 · Commercial Value & Monthly Review", "Projected 6-Month Lead Ramp-Up & Lower Cost Per Lead",
           "How free inquiries from the 18 target keywords stack on top of your existing Google Ads budget to lower your average customer cost.", 9)

# Left chart
add_rect(s9, 0.55, 1.48, 6.32, 4.48, C_WHITE, border_color=C_BORDER, rounded=True)
s9.shapes.add_picture(str(SCRATCH / "seo_chart3_roi.png"), Inches(0.66), Inches(1.60), width=Inches(6.10))

# Right KPI targets & review cadence
add_rect(s9, 7.05, 1.48, 5.73, 4.48, C_WHITE, border_color=C_BORDER, rounded=True)
add_text(s9, 7.25, 1.62, 5.3, 0.32, "Measurable Milestone Targets (60 / 90 / 180 Days)", size=13, bold=True, color=C_NAVY)

tbl9_shape = s9.shapes.add_table(5, 4, Inches(7.22), Inches(2.04), Inches(5.38), Inches(2.25))
style_table(
    tbl9_shape.table,
    [1.75, 1.15, 1.22, 1.26],
    ["KPI Metric", "Month 2", "Month 3", "Month 6"],
    [
        ["18 Targets on Page 1", "3-5 KWs", "8-10 KWs", "12-15 KWs"],
        ["18 Targets in Top 5", "1-2 KWs", "3+ KWs", "6-8 KWs"],
        ["Free HK Visits / mo", "120-200", "350-550", "1,100-1,500+"],
        ["Blended Ad CPA*", "HK$54", "HK$50", "HK$42 (-38%)"],
    ],
    right_cols=(1, 2, 3),
    highlight_rows=(3,),
    accent_cols=(3,),
)

add_text(s9, 7.25, 4.40, 5.35, 1.42,
         "How We Review Progress Every Month:\n• Live Dashboard View: Track all 18 keywords' Google HK rankings side-by-side with your Paid SEM & inquiry numbers.\n• Monthly Executive Report: Delivered on your existing monthly cycle (Work Completed -> Ranking Gains -> Verified Free Inquiries -> Next Month Focus).\n* Blended Ad CPA = Same HK$9,300 Ad Spend / (Paid + Free SEO Inquiries).",
         size=9.2, color=C_SLATE)

add_rect(s9, 0.55, 6.10, 12.23, 0.75, C_PURPLE_SOFT, border_color=RGBColor(233, 213, 255), rounded=True)
add_text(s9, 0.75, 6.20, 11.85, 0.55,
         "Long-Term Business Value: By Month 6, ~50 free inquiries/month saves ~HK$2,750/month (~HK$33,000/year) in equivalent ad spend — while building a permanent digital asset owned by MB 博元訊息.",
         size=10.6, bold=True, color=C_BRAND)


# ==============================================================================
# SLIDE 10: OPTIONAL INVESTMENT TIERS & NEXT STEPS
# ==============================================================================
s10 = prs.slides.add_slide(blank)
add_header(s10, "09 · Optional Investment Packages & Kickoff", "Flexible SEO Add-On Options (Separate from Google SEM)",
           "Choose a one-time setup sprint or an ongoing monthly growth plan tied directly to our 18-Keyword Ranking Scorecard.", 10)

tiers = [
    ("OPTION A · ONE-OFF SPRINT", "SEO Foundation Setup", "HK$12,000 - $15,000", "One-Time Project (4 Weeks)", C_SLATE, C_WHITE, False, [
        "Website Health Tune-Up & Setup Guide",
        "Live 18-Keyword Dashboard Rank Tracker",
        "HK$48 / HK$90 Plan Page & Search Preview Upgrade",
        "2 Core High-Intent Pages (攜號轉台 + 最平月費計劃)",
        "Quick Win Upgrade on Existing '實名登記' (#11 -> Top 5)",
    ]),
    ("OPTION B · RECOMMENDED", "HK SEO Growth Retainer", "HK$8,800 - $12,000 / mo", "Recommended: 6-Month Plan", C_BLUE, C_BLUE_SOFT, True, [
        "Everything in SEO Foundation Setup Included",
        "Full Execution for All 18 Target HK Keywords",
        "3-4 New Customer-Facing SEO Pages per Month",
        "Brand Trust Linking (Leveraging DR 36 Authority)",
        "Monthly 60/90/180-Day Rank & Inquiry Review",
    ]),
    ("OPTION C · INTEGRATED", "Full Search Domination", "Custom Bundle Quote", "Unified Google SEM + SEO", C_BRAND, C_WHITE, False, [
        "Unified Google SEM + HK SEO Management",
        "Bi-Weekly Landing Page & Conversion Optimization",
        "Expanded 30+ HK Keywords & AI Search Visibility",
        "All-in-One Executive Dashboard (SEM + GA4 + SEO)",
        "Dedicated Monthly Boardroom Review with Anson Tung",
    ]),
]

for i, (tag, name, price, term, col, bg_c, is_rec, feats) in enumerate(tiers):
    tx = 0.55 + i * 4.18
    add_rect(s10, tx, 1.50, 3.92, 4.18, bg_c, border_color=col if is_rec else C_BORDER, border_pt=2.0 if is_rec else 1.0, rounded=True)
    add_rect(s10, tx, 1.50, 3.92, 0.36, col)
    add_text(s10, tx + 0.16, 1.54, 3.6, 0.28, tag, size=9.2, bold=True, color=C_WHITE)
    add_text(s10, tx + 0.18, 1.98, 3.56, 0.34, name, size=14.5, bold=True, color=C_NAVY)
    add_text(s10, tx + 0.18, 2.36, 3.56, 0.38, price, size=17, bold=True, color=col)
    add_text(s10, tx + 0.18, 2.74, 3.56, 0.25, term, size=9.5, color=C_MUTED)
    add_rect(s10, tx + 0.18, 3.04, 3.56, 0.012, C_BORDER)
    add_bullets(s10, tx + 0.18, 3.16, 3.56, 2.38, feats, size=9.6, color=C_NAVY if is_rec else C_SLATE, space_after=6)

# Next Steps & Deliverable Guarantee Bar
add_rect(s10, 0.55, 5.86, 12.23, 1.02, C_NAVY, rounded=True)
add_text(s10, 0.78, 5.94, 8.5, 0.26, "CLEAR ACCOUNTABILITY: GUARANTEED DELIVERABLES VS. RANKING TARGETS", size=9.6, bold=True, color=RGBColor(96, 165, 250))
add_text(s10, 0.78, 6.22, 8.5, 0.58,
         "100% Guaranteed Monthly: 3-4 live SEO pages, site tune-up, 18-KW live dashboard & monthly inquiry report.\nBest-Effort Target: Google HK rankings (60/90/180-day Scorecard) — transparent monthly tracking, 5-day kickoff.",
         size=9.4, bold=True, color=C_WHITE)
add_text(s10, 9.40, 5.98, 3.18, 0.80,
         "Contact & Proposal Lead\nAnson Tung\nDigital Performance & Search Strategy",
         size=9.8, color=RGBColor(226, 232, 240), align=PP_ALIGN.RIGHT)

# ==============================================================================
# VISUAL SPOTLIGHT ANNOTATIONS (CIRCLES, FRAMES, ARROWS, UNDERLINES & CAPTIONS)
# Native editable PowerPoint shapes — appear cleanly in PPTX, PDF, and Video!
# ==============================================================================
C_SPOT_RED = RGBColor(225, 29, 72)      # Crisp coral-red spotlight
C_SPOT_GREEN = RGBColor(5, 150, 105)    # Emerald highlight
C_SPOT_AMBER = RGBColor(217, 119, 6)    # Warm amber highlight


def add_callout_oval(slide, x, y, w, h, color=C_SPOT_RED, width_pt=2.6):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.background()
    s.line.color.rgb = color
    s.line.width = Pt(width_pt)
    return s


def add_callout_box(slide, x, y, w, h, color=C_SPOT_RED, width_pt=2.4):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.08
    s.fill.background()
    s.line.color.rgb = color
    s.line.width = Pt(width_pt)
    return s


def add_callout_underline(slide, x, y, w, color=C_SPOT_RED, h=0.055):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    return s


def add_callout_badge(slide, x, y, w, h, text, bg=C_SPOT_RED, text_color=C_WHITE, size=8.4):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.35
    s.fill.solid()
    s.fill.fore_color.rgb = bg
    s.line.color.rgb = C_WHITE
    s.line.width = Pt(1.0)
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = text_color
    return s


def add_callout_arrow(slide, x, y, w, h, direction="right", color=C_SPOT_RED):
    shape_map = {
        "right": MSO_SHAPE.RIGHT_ARROW,
        "left": MSO_SHAPE.LEFT_ARROW,
        "down": MSO_SHAPE.DOWN_ARROW,
        "up": MSO_SHAPE.UP_ARROW,
    }
    s = slide.shapes.add_shape(shape_map[direction], Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    return s


# --- Slide 1 (Cover): Frame DR 36 & ~HK$33k+/yr + side arrow badge on 14,920/mo ---
s1 = prs.slides[0]
add_callout_box(s1, 9.56, 1.50, 3.28, 1.55, C_SPOT_RED, 2.5)
add_callout_badge(s1, 6.45, 3.82, 2.62, 0.42, "重點：對手月取 14,920 免費客", C_SPOT_RED, size=8.6)
add_callout_arrow(s1, 9.12, 3.92, 0.36, 0.22, "right", C_SPOT_RED)
add_callout_box(s1, 9.56, 5.06, 3.28, 1.55, C_SPOT_GREEN, 2.5)

# --- Slide 2 (Executive Summary): Underline DR 36, Circle ONLY 14,920 + side badges ---
s2 = prs.slides[1]
add_callout_underline(s2, 0.78, 2.40, 2.85, C_SPOT_RED, 0.055)
add_callout_badge(s2, 2.55, 1.66, 1.72, 0.30, "核心優勢：底子夠強", C_SPOT_RED, size=8.1)
add_callout_oval(s2, 4.86, 1.98, 1.15, 0.42, C_SPOT_RED, 2.5)
add_callout_badge(s2, 6.52, 1.66, 1.92, 0.30, "高回報缺口：免費流量", C_SPOT_AMBER, size=8.1)

# --- Slide 3 (Market Position vs Rivals): Circle ValueGB vs MB gap + badge in clean whitespace ---
s3 = prs.slides[2]
add_callout_oval(s3, 1.62, 4.22, 1.92, 0.94, C_SPOT_RED, 2.8)
add_callout_badge(s3, 3.68, 3.48, 2.75, 0.44, "↙ ValueGB DR 較低但多 18 倍免費客", C_SPOT_RED, size=8.3)
add_callout_box(s3, 7.20, 4.18, 5.42, 0.46, C_SPOT_RED, 2.4)
add_callout_badge(s3, 10.42, 5.42, 2.18, 0.34, "↑ DR 36 已有，只差專頁", C_SPOT_RED, size=8.2)

# --- Slide 4 (Keyword Audit & Filtering): Frame Fast-Win Zone + zero-overlap badges ---
s4 = prs.slides[3]
add_callout_box(s4, 1.24, 1.74, 1.88, 3.30, C_SPOT_GREEN, 2.6)
add_callout_badge(s4, 3.22, 2.72, 2.38, 0.40, "← 低難度快見效區（KD 1-15）", C_SPOT_GREEN, size=8.3)
add_callout_underline(s4, 7.34, 3.94, 3.55, C_SPOT_RED, 0.05)
add_callout_badge(s4, 10.30, 5.36, 2.20, 0.34, "✕ 剔除 eSIM / 旅遊無效流量", C_SPOT_RED, size=8.0)

# --- Slide 5 (Tier-1 Fast-Win Keywords): Exact row-aligned frames + badge in clean gap ---
s5 = prs.slides[4]
add_callout_box(s5, 0.70, 2.34, 11.92, 1.04, C_SPOT_RED, 2.5)
add_callout_badge(s5, 6.22, 1.52, 2.72, 0.32, "★ 頭 3 字難度僅 KD 1：最快見效", C_SPOT_RED, size=8.1)
add_callout_box(s5, 0.70, 3.40, 4.28, 0.35, C_SPOT_GREEN, 2.2)
add_callout_box(s5, 0.70, 4.80, 4.28, 0.35, C_SPOT_GREEN, 2.2)

# --- Slide 6 (Tier-2/3 & Scorecard): Clean gap badge + exact DEF-18 box + Month 6 box ---
s6 = prs.slides[5]
add_callout_box(s6, 0.70, 4.33, 11.92, 0.37, C_SPOT_RED, 2.4)
add_callout_badge(s6, 6.68, 1.50, 2.48, 0.32, "★ 最快突破：實名登記 #11→頭5", C_SPOT_RED, size=7.9)
add_callout_box(s6, 8.91, 4.92, 3.92, 1.58, C_SPOT_GREEN, 2.8)
add_callout_badge(s6, 10.55, 4.66, 2.18, 0.30, "★ 6 個月白紙黑字核數目標", C_SPOT_GREEN, size=8.0)

# --- Slide 7 (Execution Strategy): Step spotlight badges & underlines on all 4 cards ---
s7 = prs.slides[6]
s7_tags = [
    (3.98, 1.62, "① 執靚基礎，Google 睇得明", C_BLUE),
    (10.20, 1.62, "② 補齊高轉化專頁吸客", C_BRAND),
    (3.98, 4.34, "③ 用廣告數據只攻真買家字", C_TEAL),
    (10.20, 4.34, "④ 善用 DR 36 & #1 頁加速", C_GREEN),
]
for bx, by, btxt, bcol in s7_tags:
    add_callout_badge(s7, bx, by, 2.40, 0.32, btxt, bcol, size=8.1)
add_callout_underline(s7, 0.80, 2.22, 4.10, C_SPOT_RED, 0.045)
add_callout_underline(s7, 7.02, 2.22, 4.35, C_SPOT_RED, 0.045)

# --- Slide 8 (90-Day Action Plan): Place Cantonese pills cleanly in open card whitespace (y=5.48) ---
s8 = prs.slides[7]
add_callout_badge(s8, 0.72, 5.52, 2.38, 0.32, "M1 重點：執基礎 + 出頭 2 頁", C_SPOT_AMBER, size=8.0)
add_callout_badge(s8, 4.90, 5.52, 2.38, 0.32, "M2 重點：加多 3 頁 + 導權重", C_SPOT_AMBER, size=8.0)
add_callout_badge(s8, 9.08, 5.52, 2.38, 0.32, "M3 重點：衝頭 5 + 交成績單", C_SPOT_RED, size=8.0)
add_callout_box(s8, 9.05, 6.00, 3.64, 0.62, C_SPOT_RED, 2.4)

# --- Slide 9 (ROI & Lower Cost Per Lead): Circle Month 6 HK$42 accurately + Frame Month 6 Column ---
s9 = prs.slides[8]
add_callout_oval(s9, 5.42, 3.96, 0.90, 0.64, C_SPOT_RED, 2.8)
add_callout_badge(s9, 2.85, 4.78, 2.45, 0.38, "M6 拉勻獲客成本跌 38%", C_SPOT_RED, size=8.4)
add_callout_arrow(s9, 5.34, 4.86, 0.28, 0.20, "right", C_SPOT_RED)
add_callout_box(s9, 11.34, 2.04, 1.28, 2.26, C_SPOT_GREEN, 2.6)

# --- Slide 10 (Investment Options): Highlight Recommended Option B Price + Badge ---
s10 = prs.slides[9]
add_callout_box(s10, 4.86, 2.34, 3.62, 0.44, C_SPOT_RED, 2.6)
add_callout_badge(s10, 6.05, 1.18, 2.60, 0.34, "★ 最具性價比：包晒 18 個目標字", C_SPOT_RED, size=8.4)

prs.save(OUT_PPTX)
print(f"Saved 10-slide annotated SEO Proposal PPTX -> {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes)")
