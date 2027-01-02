# Agency-Grade SEM & SEO Executive Dashboard — Master Prompt Kit

> [!TIP]
> **使用方法**：複製下方 **Prompt 1（SEM Dashboard）** 或 **Prompt 2（SEO Dashboard）**，將最頂部 `[填寫區]` 換成你新客戶嘅品牌名、行業、貨幣同數據檔案，直接貼俾任何 AI（Antigravity / Gemini / Claude / ChatGPT）即可一鍵生成同等級專業介面！

---

## Prompt 1：Live Google SEM Executive Dashboard（`index.html`）

```markdown
# Role
You are a Senior Performance Marketing Director and Principal Frontend Data Visualization Engineer. Build a single-file, agency-grade, password-protected **Executive Google SEM Live Dashboard** (`index.html`) for a client presentation and 24/7 online client portal.

# Client & Project Configuration (Fill In Before Running)
- **Client Brand Name**: [e.g. ABC Clinic / XYZ SaaS]
- **Industry / Core Offer**: [e.g. Dental Implants / B2B Cloud Software]
- **Prepared By (Agency / Consultant)**: [e.g. Anson Tung]
- **Currency**: [e.g. HK$ / US$ / NT$]
- **Language**: [e.g. Traditional Chinese (Hong Kong) + English KPI labels]
- **Brand Accent Colors**: Primary `[#1d63dc]`, Brand Accent `[#8b0e7b]`, Success `[#15803d]`, Danger `[#dc2626]`
- **Client Passcode**: [e.g. client2027]
- **Data Source**: [Attach CSV / JSON or specify encrypted `data.enc.json` synced hourly via Google Ads API + GA4 Data API]

# Design System & UX Requirements
1. **Executive Visual Aesthetic**:
   - Clean pearl-gray canvas (`#f4f6fa`), crisp white elevated cards (`#ffffff`, `16px` radius, subtle hairline border `#e5e9f2`, soft elevation shadow), and a 4px brand top accent bar.
   - Support **Light / Dark Mode toggle**, **Export / Print to PDF** (`window.print()` with `@media print` expanding all tabs cleanly), and **Responsive Mobile/Desktop Grid**.
   - **Zero third-party vendor name-dropping** (never display internal SEO/analytics vendor tool names on client-facing UI).
2. **Security & Browser UX**:
   - Full-screen gradient **Passcode Lock Screen** using browser-native **WebCrypto PBKDF2-SHA256 + AES-256-GCM** decryption of `data.enc.json`.
   - **Chrome Autofill Protection** on password input: use `autocomplete="new-password" readonly onfocus="this.removeAttribute('readonly');"` so browsers never autofill saved logins.
   - Share unlocked session via `sessionStorage` with `./seo.html` for seamless switching.
3. **Header & Controls**:
   - Client HD Logo (base64 embedded), Dashboard Title, "Prepared by [Name]" badge, Ads & GA4 Account ID pills, and live sync timestamp.
   - **4 Period Switcher Buttons** (`This Month MTD`, `Last 7 Days`, `Last Month Full`, `2 Months Ago`) that dynamically re-render ALL KPIs, sparklines, charts, and tables.
   - Prominent cross-link button: `📊 Open SEO & Competitor Dashboard →` (`./seo.html`).

# Required Tabs & Chart.js 4.4.4 Visualizations (11 Interactive Charts + 6 Sparklines)
Use **Chart.js 4.4.4** (`chart.umd.min.js`) with smooth hover tooltips, `tabular-nums`, and crisp legends. Never use crude static SVGs.

## Tab 1: Executive Summary & Trends (成效總覽與走勢圖)
- **Executive Context Banner**: 1-line note explaining any recent tracking or optimization milestone + Account Optimization Score pill.
- **6 KPI Cards (with ▲/▼ % or pp Change Badges vs. Baseline + Smooth Mini Sparkline Curves)**:
  1. Total Ad Spend (lower/on-budget = green) + Avg. CPC
  2. Qualified Leads / Conversions + Daily Pace
  3. Cost Per Lead (CPA) (lower = green) + CPC Cap
  4. Conversion Rate (CVR %) + Total Clicks
  5. Click-Through Rate (CTR %) + Total Impressions
  6. Search Impression Share (IS %) + Market Label
- **Chart 1 (Dual-Axis Combo Bar + Smooth Line)**: Daily Ad Spend (blue bars, left axis) vs. Daily Qualified Leads (green smooth curve, right axis, drawn on top with `order: 1`).
- **Chart 2 (Dual-Axis Smooth Area/Line Curve)**: Daily CPA (purple filled area curve) vs. Daily CVR % (teal line curve).
- **Bottom 3-Column Row**:
  - **Marketing Funnel (Horizontal Stage Bars)**: Impressions → Clicks (CTR%) → Landing Page Visits (Arrival%) → Verified Leads (CVR%).
  - **Chart 3 (Doughnut Chart with Metric Switcher)**: Device Split (`Mobile / Desktop / Tablet`) with buttons to toggle `Spend` / `Clicks` / `Conversions`.
  - **Chart 4 (Doughnut Chart)**: Spend Share across Ad Groups.

## Tab 2: Keywords & Schedule Deep Dive (關鍵字與時段分析)
- **Chart 5 (Interactive Bubble Quadrant)**: Keyword Spend (X) vs. CPA (Y), bubble radius = Leads. Color-coded into 3 datasets: Star Winners (green), Balanced (blue), High-CPA / Zero-Lead Watch Zone (red), with full keyword hover tooltip.
- **Chart 6 (Interactive Horizontal Bar with Metric Switcher)**: Top 10 Keywords with 1-click toggle for `Spend` / `Leads` / `CPA` / `Clicks`.
- **Chart 7 (24-Hour Dual-Axis Smooth Line Curve)**: Hourly Clicks vs. Hourly Conversions (`00:00–23:00`), flagging paused low-efficiency hours.
- **Chart 8 (Day-of-Week Combo Bar + Line)**: Mon–Sun Cumulative Leads (teal bars) vs. Average CPA (purple curve on top).
- **Interactive Keyword Table**: Live search input + filter chips (`All`, `Star Winners`, `High CPA`, `Zero Leads`) + Match Type, Ad Group, Quality Score, Clicks, Spend, Leads, CPA, and Status Pill.

## Tab 3: GA4 & Landing Page A/B Comparison (GA4 與落地頁 A/B 對比)
- **Head-to-Head Side-by-Side Landing Page Cards** (Winner green border, CPA, Spend, Leads, Ads CVR, GA4 Sessions, Engagement Rate, Unique Submitters).
- **Chart 9 (Grouped Bar Chart)**: Page A vs. Page B multi-metric comparison.
- **Chart 10 (Doughnut Chart)**: GA4 Traffic Channels distribution (`Paid Search`, `Organic`, `Direct`, `Referral`, etc.) + Full GA4 Channels Table.

## Tab 4: Optimization Log & Strategy (優化紀錄與策略)
- Clean vertical timeline of account restructures, negative keyword waste blocking, and tracking upgrades with date & category pills.

## Tab 5: SEO Insights (Optional Add-On)
- Clearly marked as an **Optional Add-On (Separate from Google SEM Scope)** with a CTA button linking directly to `./seo.html`.

# Output & Auto-Sync Architecture
- Output complete, self-contained `docs/index.html` (zero external build step required; hostable for free on GitHub Pages or Cloudflare Pages).
- If live hourly updates are needed, provide a Python sync script (`scripts/sync_google_ads.py`) + GitHub Actions `cron: "5 * * * *"` workflow using free Google Ads API + GA4 Data API (zero paid API token cost).
```

---

## Prompt 2：SEO & Competitor Intelligence Dashboard（`seo.html`）

```markdown
# Role
You are a Senior Search Strategy Director and Frontend Data Visualization Engineer. Build a single-file, password-protected **Executive SEO & Competitor Intelligence Dashboard** (`seo.html`) that visually proves organic growth upside against named market competitors using hard data — with zero technical SEO jargon and zero third-party tool brand name-dropping.

# Client & Competitor Configuration (Fill In Before Running)
- **Client Brand & Domain(s)**: [e.g. Brand X — brandx.com]
- **Core Commercial Offer (Include / Exclude)**: [e.g. Include: X, Y | Strictly Exclude: Z]
- **Top 3 Market Competitors**: [e.g. Rival A, Rival B, Rival C]
- **Prepared By**: [e.g. Anson Tung]
- **Currency**: [e.g. HK$ / US$]
- **Language**: [e.g. Traditional Chinese (Hong Kong) + English KPI labels]
- **Client Passcode**: [e.g. client2027]
- **Data Mode**: Static encrypted snapshot (`seo-data.enc.json`, AES-256-GCM) updated on-demand only (0 automatic API token consumption).
- **Competitor & Keyword Dataset**: [Attach JSON/CSV of domain authority, traffic, ad-value equivalent, target keywords, and competitor organic keywords]

# Strict Tone & Communication Rules
- **Executive Business Language Only**: Never use obscure SEO jargon (`canonical tags`, `XML sitemap`, `robots.txt`, `white-hat / 白帽`, `Schema markup`). Speak in terms of **efficiency, domain authority leverage, commercial search intent, guaranteed monthly deliverables, and lower cost per lead**.
- **No Tool Name-Dropping**: Refer to data sources cleanly as `"Independent Search Intelligence Database"` / `"國際權威第三方搜尋數據庫"` (never mention specific SEO tool brand names in client-facing text).
- **Scope Clarity**: Clearly badge the portal as `"Optional Add-On · Separate from Google SEM"` if SEM is the primary retainer.

# Required Tabs & Chart.js 4.4.4 Visualizations (6 Interactive Charts + 5 Sparklines)

## Tab 1: Market Overview & Multi-Dimensional Charts (市場總覽與多維圖表)
- **5 Executive KPI Cards (with ▲/▼ % Change Badges + Smooth Sparklines)**:
  1. Client Domain Authority (`DR / DA`) + delta vs. nearest rival
  2. Rivals' Combined Free Monthly Organic Traffic + `% change vs. prior snapshot`
  3. Rivals' Equivalent Monthly Ad Spend Value (in client currency) + `% change`
  4. Vetted Target Keyword Monthly Search Volume + `# of Fast-Win low-KD terms`
  5. Projected Month-6 Blended Cost Per Lead (CPA) + `▼ -XX% reduction`
- **Chart 1 (Doughnut Chart — Share of Voice)**: Free organic traffic market share across all competitors vs. Client (with % hover tooltips + 1-sentence executive insight box).
- **Chart 2 (Bubble Quadrant Chart)**: Domain Authority (X-axis) vs. Monthly Free Organic Traffic (Y-axis), bubble size = total ranked keywords. Visually exposes any rival with LOWER authority but HIGHER traffic as proof of immediate upside.
- **Chart 3 (Switchable Horizontal Bar Chart)**: All domains head-to-head with 1-click toggle chips: `Free Monthly Traffic` / `Equivalent Ad Value` / `Total Ranked Keywords` / `Domain Authority`.
- **Chart 4 (Stacked Bar Chart)**: Keyword Rank Quality — `Top 1–3 Golden Click Spots` (green) vs. `#4–100 Other Ranked Terms` (slate).
- **Full Competitor Benchmark Table**: Domain, Role pill, Authority, Total KWs, Top 1–3 KWs, Free Monthly Traffic, Equivalent Ad Value/mo, Paid SEM KWs (highlight Client rows).

## Tab 2: Target Keyword Scorecard (核心目標字核數表)
- **Chart 5 (Scatter Opportunity Matrix)**: Keyword Difficulty `KD` (X-axis: 0 easiest → 50+) vs. Monthly Search Volume (Y-axis), color-coded by Tier (`Tier 1 Fast Wins`, `Tier 2 Core`, `Tier 3 Stretch`) with keyword hover tooltips.
- **Interactive Target Scorecard Table**: Tier filter chips (`All`, `Tier 1`, `Tier 2`, `Tier 3`, `Quick Defend`) + live search box. Columns: ID, Tier Pill, Target Keyword, Monthly Volume, Color-Coded KD Badge, Top Rival (Rank & Traffic), Client Current Rank, Month 3 Goal, Month 6 Goal, Assigned Dedicated SEO Page.

## Tab 3: Live Competitor Keyword Explorer (競爭對手實時排名庫)
- Searchable, sortable table displaying ALL competitor & client organic keywords from the dataset.
- **4 Interactive Controls**:
  1. Domain Filter Dropdown (`All Domains` or individual rival/client)
  2. Business Relevance Filter (`All`, `Core Offer Match Only (Exclude Mismatches)`, `Top 1–3 Only`, `Low KD <= 15`)
  3. Sort Dropdown (`Traffic High→Low`, `Volume High→Low`, `KD Low→High`, `Rank #1→Down`, `CPC High→Low`)
  4. Live Keyword Search Input + Live Matching Count Badge.

## Tab 4: 6-Month ROI Forecast & Clear Accountability (6 個月回報走勢與保證交付)
- **Chart 6 (Dual-Axis Combo Stacked Bar + Line Curve)**: Same Paid SEM Budget Leads (blue bars) + Incremental Free SEO Leads (green stacked bars) vs. Blended CPA Reduction Curve (purple line drawn cleanly ON TOP via `order: 1`).
- **60 / 90 / 180-Day Milestone Table**: Page-1 Count, Top-5 Count, Monthly Free Visits, Blended CPA.
- **Two-Column Accountability Box**:
  - **Left (Green) — 100% Guaranteed Monthly Deliverables**: Exact number of live SEO pages/month, site health maintenance, live keyword tracker, monthly verified inquiry report.
  - **Right (Blue) — Best-Effort Ranking Targets**: Honest explanation that Google rankings cannot be artificially guaranteed for a single term, so progress is transparently audited monthly against the full keyword portfolio scorecard.

# Visual & Security Polish
- Match `index.html` design tokens, Light/Dark mode, Print/PDF, Chrome-autofill-proof passcode lock screen (`autocomplete="new-password" readonly onfocus="this.removeAttribute('readonly');"`), and top-bar link `← Back to Google SEM Dashboard` (`./index.html`).
```

---

## Prompt 3：超快套用小幫手（每次新客只需填 6 行！）

如果你已經將上面兩份 Prompt 貼咗俾 AI，之後每個新客只需加呢段開場白：

```markdown
請完全依照上述 Dashboard 架構、視覺設計系統、Chart.js 互動圖表標準、AES-256 密碼鎖同防 Chrome 自動填表規範，為以下新客戶生成雙版面（`index.html` SEM Dashboard ＋ `seo.html` SEO 競爭對手 Dashboard）：

1. 客戶名稱：[填寫]
2. 行業與核心產品（包含／必須剔除）：[填寫]
3. 貨幣與語言：[例如 HK$ / 香港繁體中文 + 英文 KPI]
4. 登入密碼：[例如 client88]
5. 主要競爭對手（3 間）：[填寫]
6. 數據附件：[貼上或上傳 Google Ads / GA4 / SEO CSV 或 JSON]
```
