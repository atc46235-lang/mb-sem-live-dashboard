import json, html
from pathlib import Path
from playwright.sync_api import sync_playwright

ART = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/08d8c977-bbdc-4a90-8c6b-c3d185bc3e5e")
RAW = json.loads((ART / "scratch" / "dec2026_keyword_breakdown_raw.json").read_text())
OUT_PDF = Path("/home/antigravity/MB_HK48_Dec2026_Keyword_Breakdown.pdf")
OUT_HTML = ART / "scratch" / "dec2026_kw_breakdown.html"

def fmt_int(v):
    return f"{int(round(float(v or 0))):,}"

def fmt_hkd(micros):
    val = float(micros or 0) / 1e6
    return f"HK${val:,.2f}"

def fmt_hkd_val(val):
    return f"HK${float(val or 0):,.2f}"

def fmt_pct(v):
    return f"{float(v or 0) * 100:.2f}%"

def fmt_conv(v):
    return f"{float(v or 0):,.2f}"

def fmt_match(text, mt):
    if mt == "EXACT":
        return f"[{text}]"
    elif mt == "PHRASE":
        return f'"{text}"'
    return text

# 1. Campaign Performance Table
camp_rows_html = ""
c_tot_clicks = c_tot_impr = c_tot_cost = c_tot_conv = 0.0
for r in RAW["campaign"]:
    c = r["campaign"]
    m = r["metrics"]
    clicks = float(m.get("clicks", 0))
    impr = float(m.get("impressions", 0))
    cost = float(m.get("costMicros", 0)) / 1e6
    conv = float(m.get("conversions", 0))
    ctr = clicks / impr if impr else 0
    cpc = cost / clicks if clicks else 0
    cpa = cost / conv if conv else 0
    cvr = conv / clicks if clicks else 0
    c_tot_clicks += clicks; c_tot_impr += impr; c_tot_cost += cost; c_tot_conv += conv
    ctype = c.get("advertisingChannelType", "SEARCH").capitalize()
    camp_rows_html += f"""
    <tr>
      <td>{html.escape(c['name'])}</td>
      <td>{html.escape(ctype)}</td>
      <td class="num">{fmt_int(clicks)}</td>
      <td class="num">{fmt_int(impr)}</td>
      <td class="num">{fmt_pct(ctr)}</td>
      <td class="num">{fmt_hkd_val(cpc)}</td>
      <td class="num">{fmt_hkd_val(cost)}</td>
      <td class="num">{fmt_conv(conv)}</td>
      <td class="num">{fmt_hkd_val(cpa) if conv > 0 else 'HK$0.00'}</td>
      <td class="num">{fmt_pct(cvr)}</td>
    </tr>"""

c_tot_ctr = c_tot_clicks / c_tot_impr if c_tot_impr else 0
c_tot_cpc = c_tot_cost / c_tot_clicks if c_tot_clicks else 0
c_tot_cpa = c_tot_cost / c_tot_conv if c_tot_conv else 0
c_tot_cvr = c_tot_conv / c_tot_clicks if c_tot_clicks else 0

# 2. Landing Pages Table
lp_rows_html = ""
lp_tot_clicks = lp_tot_impr = lp_tot_cost = lp_tot_conv = 0.0
for r in RAW["landing_pages"]:
    url = r["landingPageView"]["unexpandedFinalUrl"]
    cname = r["campaign"]["name"]
    m = r["metrics"]
    clicks = float(m.get("clicks", 0))
    impr = float(m.get("impressions", 0))
    cost = float(m.get("costMicros", 0)) / 1e6
    conv = float(m.get("conversions", 0))
    ctr = clicks / impr if impr else 0
    cpc = cost / clicks if clicks else 0
    cpa = cost / conv if conv else 0
    cvr = conv / clicks if clicks else 0
    lp_tot_clicks += clicks; lp_tot_impr += impr; lp_tot_cost += cost; lp_tot_conv += conv
    lp_rows_html += f"""
    <tr>
      <td class="url-cell">{html.escape(url)}</td>
      <td>{html.escape(cname)}</td>
      <td class="num">{fmt_int(clicks)}</td>
      <td class="num">{fmt_int(impr)}</td>
      <td class="num">{fmt_pct(ctr)}</td>
      <td class="num">{fmt_hkd_val(cpc)}</td>
      <td class="num">{fmt_hkd_val(cost)}</td>
      <td class="num">{fmt_conv(conv)}</td>
      <td class="num">{fmt_hkd_val(cpa) if conv > 0 else 'HK$0.00'}</td>
      <td class="num">{fmt_pct(cvr)}</td>
    </tr>"""

lp_tot_ctr = lp_tot_clicks / lp_tot_impr if lp_tot_impr else 0
lp_tot_cpc = lp_tot_cost / lp_tot_clicks if lp_tot_clicks else 0
lp_tot_cpa = lp_tot_cost / lp_tot_conv if lp_tot_conv else 0
lp_tot_cvr = lp_tot_conv / lp_tot_clicks if lp_tot_clicks else 0

# 3. Full Keyword Breakdown Table (ALL 69 keywords with Cost > HK$0)
kw_rows_html = ""
kw_tot_clicks = kw_tot_impr = kw_tot_cost = kw_tot_conv = 0.0
for r in RAW["keywords"]:
    kw = r["adGroupCriterion"]["keyword"]
    kw_disp = fmt_match(kw["text"], kw.get("matchType", "PHRASE"))
    ag_name = r["adGroup"]["name"]
    cname = r["campaign"]["name"]
    m = r["metrics"]
    impr = float(m.get("impressions", 0))
    clicks = float(m.get("clicks", 0))
    cost = float(m.get("costMicros", 0)) / 1e6
    conv = float(m.get("conversions", 0))
    ctr = clicks / impr if impr else 0
    cpc = cost / clicks if clicks else 0
    cpa = cost / conv if conv else 0
    cvr = conv / clicks if clicks else 0
    kw_tot_impr += impr; kw_tot_clicks += clicks; kw_tot_cost += cost; kw_tot_conv += conv
    kw_rows_html += f"""
    <tr>
      <td class="kw-cell">{html.escape(kw_disp)}</td>
      <td class="ag-cell">{html.escape(ag_name)}</td>
      <td class="num">{fmt_int(impr)}</td>
      <td class="num">{fmt_int(clicks)}</td>
      <td class="num">{fmt_pct(ctr)}</td>
      <td class="num">{fmt_hkd_val(cpc)}</td>
      <td class="num">{fmt_hkd_val(cost)}</td>
      <td class="num">{fmt_conv(conv)}</td>
      <td class="num">{fmt_hkd_val(cpa) if conv > 0 else 'HK$0.00'}</td>
      <td class="num">{fmt_pct(cvr)}</td>
    </tr>"""

kw_tot_ctr = kw_tot_clicks / kw_tot_impr if kw_tot_impr else 0
kw_tot_cpc = kw_tot_cost / kw_tot_clicks if kw_tot_clicks else 0
kw_tot_cpa = kw_tot_cost / kw_tot_conv if kw_tot_conv else 0
kw_tot_cvr = kw_tot_conv / kw_tot_clicks if kw_tot_clicks else 0

html_doc = f"""<!DOCTYPE html>
<html lang="zh-HK">
<head>
<meta charset="UTF-8">
<style>
  @page {{
    size: A4 landscape;
    margin: 12mm 11mm 12mm 11mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans CJK HK", "Noto Sans CJK TC", "Microsoft JhengHei", Arial, sans-serif;
    color: #202124;
    background: #ffffff;
    margin: 0;
    padding: 0;
    font-size: 9px;
    line-height: 1.35;
  }}
  .header {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 1.5px solid #dadce0;
    padding-bottom: 8px;
    margin-bottom: 14px;
  }}
  .header-title {{
    font-size: 16px;
    font-weight: 600;
    color: #202124;
    letter-spacing: -0.2px;
  }}
  .header-sub {{
    font-size: 9.5px;
    color: #5f6368;
    margin-top: 2px;
  }}
  .header-meta {{
    text-align: right;
    font-size: 9px;
    color: #5f6368;
    line-height: 1.5;
  }}
  .header-meta b {{ color: #202124; }}
  .section {{
    margin-bottom: 16px;
  }}
  .section-card {{
    border: 1px solid #dadce0;
    border-radius: 6px;
    overflow: hidden;
  }}
  .section-head {{
    background: #ffffff;
    padding: 8px 11px 6px 11px;
    border-bottom: 1px solid #e8eaed;
    display: flex;
    justify-content: space-between;
    align-items: baseline;
  }}
  .section-title {{
    font-size: 11px;
    font-weight: 600;
    color: #202124;
  }}
  .section-sub {{
    font-size: 8.5px;
    color: #5f6368;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
  }}
  thead th {{
    background: #f8f9fa;
    color: #3c4043;
    font-weight: 600;
    font-size: 8.3px;
    padding: 6px 7px;
    border-bottom: 1px solid #dadce0;
    text-align: left;
    white-space: nowrap;
  }}
  thead th.num {{ text-align: right; }}
  tbody td {{
    padding: 4.8px 7px;
    border-bottom: 1px solid #f1f3f4;
    font-size: 8.4px;
    color: #202124;
    vertical-align: middle;
    word-wrap: break-word;
  }}
  tbody tr:nth-child(even) {{ background: #fcfcfd; }}
  tbody td.num {{
    text-align: right;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }}
  tbody td.kw-cell {{ font-weight: 500; }}
  tbody td.ag-cell {{ color: #5f6368; font-size: 7.8px; }}
  tbody td.url-cell {{ color: #1a73e8; font-size: 8px; word-break: break-all; }}
  tfoot td {{
    padding: 6px 7px;
    background: #f8f9fa;
    border-top: 1.5px solid #dadce0;
    font-weight: 700;
    font-size: 8.5px;
    color: #202124;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }}
  tfoot td.num {{ text-align: right; }}
  .footer-note {{
    margin-top: 10px;
    font-size: 8px;
    color: #5f6368;
    display: flex;
    justify-content: space-between;
  }}
  tr {{ page-break-inside: avoid; }}
  thead {{ display: table-header-group; }}
  tfoot {{ display: table-row-group; }}
</style>
</head>
<body>
  <div class="header">
    <div>
      <div class="header-title">HK Number ($48 Plan) — Detailed Keyword Breakdown</div>
      <div class="header-sub">MB 博元訊息 (Multibyte Info) &middot; Google Ads Performance Export &middot; December 1 – December 31, 2026</div>
    </div>
    <div class="header-meta">
      <div>Customer ID: <b>269-395-5142</b> &nbsp;|&nbsp; Currency: <b>HKD</b></div>
      <div>Date Range: <b>Dec 1 – Dec 31, 2026 (Final)</b> &nbsp;|&nbsp; Generated on: <b>January 2, 2027</b></div>
    </div>
  </div>

  <!-- 1. Campaign Performance -->
  <div class="section">
    <div class="section-card">
      <div class="section-head">
        <div class="section-title">Campaign performance</div>
        <div class="section-sub">Dec 1 – Dec 31, 2026</div>
      </div>
      <table>
        <colgroup>
          <col style="width:24%">
          <col style="width:10%">
          <col style="width:7.5%">
          <col style="width:8%">
          <col style="width:7.5%">
          <col style="width:8.5%">
          <col style="width:9.5%">
          <col style="width:8.5%">
          <col style="width:9%">
          <col style="width:7.5%">
        </colgroup>
        <thead>
          <tr>
            <th>Campaign</th>
            <th>Campaign type</th>
            <th class="num">Clicks</th>
            <th class="num">Impr.</th>
            <th class="num">CTR</th>
            <th class="num">Avg. CPC</th>
            <th class="num">Cost</th>
            <th class="num">Conversions</th>
            <th class="num">Cost / conv.</th>
            <th class="num">Conv. rate</th>
          </tr>
        </thead>
        <tbody>{camp_rows_html}</tbody>
        <tfoot>
          <tr>
            <td>Total</td>
            <td></td>
            <td class="num">{fmt_int(c_tot_clicks)}</td>
            <td class="num">{fmt_int(c_tot_impr)}</td>
            <td class="num">{fmt_pct(c_tot_ctr)}</td>
            <td class="num">{fmt_hkd_val(c_tot_cpc)}</td>
            <td class="num">{fmt_hkd_val(c_tot_cost)}</td>
            <td class="num">{fmt_conv(c_tot_conv)}</td>
            <td class="num">{fmt_hkd_val(c_tot_cpa)}</td>
            <td class="num">{fmt_pct(c_tot_cvr)}</td>
          </tr>
        </tfoot>
      </table>
    </div>
  </div>

  <!-- 2. Landing Pages -->
  <div class="section">
    <div class="section-card">
      <div class="section-head">
        <div class="section-title">Landing pages</div>
        <div class="section-sub">Dec 1 – Dec 31, 2026 &middot; Sorted by Cost</div>
      </div>
      <table>
        <colgroup>
          <col style="width:30%">
          <col style="width:16%">
          <col style="width:6.5%">
          <col style="width:7%">
          <col style="width:6.5%">
          <col style="width:7%">
          <col style="width:8%">
          <col style="width:6.5%">
          <col style="width:6.5%">
          <col style="width:6%">
        </colgroup>
        <thead>
          <tr>
            <th>Landing page</th>
            <th>Campaign</th>
            <th class="num">Clicks</th>
            <th class="num">Impr.</th>
            <th class="num">CTR</th>
            <th class="num">Avg. CPC</th>
            <th class="num">Cost</th>
            <th class="num">Conversions</th>
            <th class="num">Cost / conv.</th>
            <th class="num">Conv. rate</th>
          </tr>
        </thead>
        <tbody>{lp_rows_html}</tbody>
        <tfoot>
          <tr>
            <td>Total</td>
            <td></td>
            <td class="num">{fmt_int(lp_tot_clicks)}</td>
            <td class="num">{fmt_int(lp_tot_impr)}</td>
            <td class="num">{fmt_pct(lp_tot_ctr)}</td>
            <td class="num">{fmt_hkd_val(lp_tot_cpc)}</td>
            <td class="num">{fmt_hkd_val(lp_tot_cost)}</td>
            <td class="num">{fmt_conv(lp_tot_conv)}</td>
            <td class="num">{fmt_hkd_val(lp_tot_cpa)}</td>
            <td class="num">{fmt_pct(lp_tot_cvr)}</td>
          </tr>
        </tfoot>
      </table>
    </div>
  </div>

  <!-- 3. Full Keyword Breakdown -->
  <div class="section">
    <div class="section-card">
      <div class="section-head">
        <div class="section-title">HK Number ($48 Plan) — Full Keyword Breakdown ({len(RAW['keywords'])} active keywords)</div>
        <div class="section-sub">Filter: Cost &gt; HK$0 &middot; Sorted by Cost &middot; Dec 1 – Dec 31, 2026</div>
      </div>
      <table>
        <colgroup>
          <col style="width:23%">
          <col style="width:17%">
          <col style="width:7%">
          <col style="width:6.5%">
          <col style="width:7%">
          <col style="width:7.5%">
          <col style="width:8.5%">
          <col style="width:8%">
          <col style="width:8.5%">
          <col style="width:7%">
        </colgroup>
        <thead>
          <tr>
            <th>Search keyword</th>
            <th>Ad group</th>
            <th class="num">Impr.</th>
            <th class="num">Clicks</th>
            <th class="num">CTR</th>
            <th class="num">Avg. CPC</th>
            <th class="num">Cost</th>
            <th class="num">Conversions</th>
            <th class="num">Cost / conv.</th>
            <th class="num">Conv. rate</th>
          </tr>
        </thead>
        <tbody>{kw_rows_html}</tbody>
        <tfoot>
          <tr>
            <td>Total ({len(RAW['keywords'])} keywords)</td>
            <td></td>
            <td class="num">{fmt_int(kw_tot_impr)}</td>
            <td class="num">{fmt_int(kw_tot_clicks)}</td>
            <td class="num">{fmt_pct(kw_tot_ctr)}</td>
            <td class="num">{fmt_hkd_val(kw_tot_cpc)}</td>
            <td class="num">{fmt_hkd_val(kw_tot_cost)}</td>
            <td class="num">{fmt_conv(kw_tot_conv)}</td>
            <td class="num">{fmt_hkd_val(kw_tot_cpa)}</td>
            <td class="num">{fmt_pct(kw_tot_cvr)}</td>
          </tr>
        </tfoot>
      </table>
    </div>
  </div>

  <div class="footer-note">
    <div>Source: Google Ads API v26 (CID 269-395-5142 · Campaign Search_Ad_MB_$48_Plan_2026_6_1) · Prepared by Anson Tung</div>
    <div>Note: Conversion tracking recalibrated on Dec 21, 2026 (GTM v18 + Google Ads ONE_PER_CLICK).</div>
  </div>
</body>
</html>
"""

OUT_HTML.write_text(html_doc, encoding="utf-8")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(f"file://{OUT_HTML}", wait_until="networkidle")
    page.pdf(
        path=str(OUT_PDF),
        format="A4",
        landscape=True,
        print_background=True,
        margin={"top": "11mm", "right": "10mm", "bottom": "11mm", "left": "10mm"},
    )
    browser.close()

print(f"SUCCESS! Built {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes) with {len(RAW['keywords'])} keywords.")
