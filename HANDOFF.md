# MB 博元訊息 (Multibyte Info) — Project Handoff & Context Guide

> **Purpose**: Fast-start handoff document for continuing MB 博元訊息 Google SEM, SEO/GEO, Live Dashboards, Monthly Reporting, and Invoicing in a fresh conversation with zero context loss.
> **Security Note**: Contains **zero** API keys, OAuth tokens, bank/HKID details, or raw secrets.

---

## 1. Client & Account Identifiers
- **Client**: MB 博元訊息 (`Multibyte Info Technology Ltd`)
- **Account Lead**: Anson Tung
- **Google Ads Customer ID**: `269-395-5142` (`2693955142`)
  - Core Campaign: `Search_Ad_MB_$48_Plan_2026_6_1` (Campaign ID: `23898656792`)
  - Brand Campaign (Paused in Dec): `Search-Brand-Name_2026_7_1_ TopIS` (Campaign ID: `24007012761`)
  - Shared Negative List: `2026_6_1` (ID: `12100421265`)
- **GA4 Property ID**: `257683106`
- **Core Retainer Scope**: **Google SEM only** (SEO, GEO & Dedicated Lead-Gen Site are strictly framed as **Optional Add-Ons**).
- **Product Positioning**: **HK$48 (8GB) / HK$90 (20GB) Physical HK SIM + Number Port-In (`攜號轉台`) ONLY — ZERO eSIM / travel SIM**.

---

## 2. Live Online Dashboards (GitHub Pages — Repo `atc46235-lang/mb-sem-live-dashboard`)
Both portals use **WebCrypto PBKDF2-SHA256 + AES-256-GCM** encryption (passcode: `mb48`) and Chrome-autofill protection:
1. **Live Google SEM Executive Dashboard (`docs/index.html`)**
   - URL: `https://atc46235-lang.github.io/mb-sem-live-dashboard/`
   - Auto-Sync: **GitHub Actions hourly (`cron: "5 * * * *"`)** via `scripts/sync_google_ads.py` -> `docs/data.enc.json` (100% free Google Ads API v26 + GA4 Data API, **0 paid API token cost**).
   - Features: 11 interactive Chart.js 4.4.4 visualizations, 6 KPI cards with sparklines & ▲/▼ % deltas, 4 period switchers (`MTD`, `Last 7 Days`, `Prev Month Full`, `2 Months Ago`), Light/Dark mode, PDF export, one-click link to SEO Dashboard.
2. **SEO & Competitor Intelligence Dashboard (`docs/seo.html`)**
   - URL: `https://atc46235-lang.github.io/mb-sem-live-dashboard/seo.html`
   - Update Mode: **Static encrypted snapshot (`docs/seo-data.enc.json`, Dec 30, 2026 data)** — **0 automatic API token usage**; refresh only when user explicitly requests.
   - Features: 6 interactive Chart.js charts, 5 KPI sparkline cards, 18-Keyword Target Scorecard, 264-Keyword Live Competitor Explorer (`clubsim.com.hk`, `birdie.com.hk`, `valuegb.com`, `multibyte.com`, `multi-byte.com`), 6-month ROI model, Guaranteed Deliverables vs. Best-Effort Ranking Scorecard.

---

## 3. Google Drive Deliverables & Folder IDs
1. **Dec 2026 SEM Monthly Report + Invoice Folder**: `1roo9O9G0eSkV8SV05oV8wSES7DD6UO7g` (`MB_HK48_SEM_Monthly_Report_Dec2026`)
   - `MB_HK48_SEM_Monthly_Report_Dec2026.pdf` (`1fEcmAZDh4Z497EMKuERcUQ3aQb4F0rK3`) — 10 slides (Final Closed Dec 1–31 + upgraded Dashboard screencaps)
   - `MB_HK48_SEM_Monthly_Report_Dec2026.pptx` (`1qipeV2mfjCHew58-mqUKzz-gr1QNwuSV`) — 10 slides editable
   - `MB_HK48_SEM_Monthly_Report_Dec2026_With_Cantonese_VO.pptx` (`1d2hiCMCLfrk5ygQoYz12Y_UZhCJ-rjBh`) — 10 slides with embedded Cantonese VO (Slides 1–8)
   - `MB_HK48_Dec2026_Keyword_Breakdown.pdf` (`17WUIMyzLfhpz3fDkBXR_190GXTSguH41`) — 69 active keywords, Google Ads Report Editor format (Final Dec 1–31)
   - `MB_HK48_SEM_Dec2026_Report_Cantonese_Video.mp4` (`1gWaWqfycJv_koj9gAc6D9ss_-AsZHJKW`) — 1m 54s rock-steady 1080p
   - `Invoice_SEM_2027_01_01.pdf` (`1ITLz1t4UnoCqZotPRnTaV_OMrib5lZfG`) & `.pptx` (`181GSY6LOpME-jffzPaJcMSPv3RH53tSU`) — Service Period `1 – 31 Dec, 2026`, Total Ad Spend `HK$9,172` (`$9,120` HK48 + `$52` eSender), 10% Mgt Fee `HK$917`, Total Billing `HK$10,089`
2. **SEO & GEO Client Pitch Pack Folder**: `1NFtV4j8rkjMJN5T7BxuwwmrZLQgRugir` (`MB_HK_SEO_Client_Pitch_Pack_Dec2026`)
   - `MB_HK_SEO_Growth_Proposal_Dec2026.pdf` (`1nNACCXWZcvs2fNpKSmCCqw9Hl3veC2jJ`) — 10 slides with native visual spotlight callouts (circles, frames, arrows, captions)
   - `MB_HK_SEO_Growth_Proposal_Dec2026.pptx` (`1jtQ6HN4HW6h95Bhtb4XMAixcrOOKwYJu`)
   - `MB_HK_SEO_Proposal_Cantonese_Video.mp4` (`1rmuNqF1EF45PIBOYm9-PP-x5kb1kV6gq`) — 2m 44s rock-steady 1080p
   - `MB_HK_SEO_Service_Agreement_OrderForm.xlsx` (`19v-3D2ujum_d3zHDLGjT1KmRL2I4QOJj`) & `.pdf` (`1RNI4v-B8nnODizBAyJehDVoGHw5CujyZ`)
3. **Portfolio Case Study Pack Folder**: `16TcPKr1aOMKrlpE_jbheRiMdTyBFsoCT` (`Anson_Tung_MB_SEM_Portfolio_Pack`)
4. **Nov 2026 Reference Folder (Read-Only)**: `17OldobUucdOpjIvjLSBOYIek_NUA2lo9` (contains `Invoice_SEM_2026_12_01.pptx` template)

---

## 4. Key Closed Dec 1–31, 2026 Performance Summary
- **HK$48 Campaign (`23898656792`)**: Spend `HK$9,119.96` (`0.0%` vs Nov `HK$9,119.99`), Impressions `31,537` (`+7.8%`), Clicks `3,131` (`+0.1%`), Avg CPC `HK$2.91`, CTR `9.93%`, Search IS `22.2%` (`+2.6 pp`), Conversions `99.91`, CPA `HK$91.28`, Opt. Score `100.0%`.
- **Tracking Upgrade (Dec 21, 2026)**: GTM v18 `#successMessage` backend-verified observer + Google Ads `ONE_PER_CLICK` removed cross-page & repeat-click noise (1.00x exact event/user ratio).
- **Waste Controls Live**: Shared Negative List `2026_6_1` blocks `"esim"`, `"e-sim"`, `"一卡兩號"`, `"一咭兩地"`, `"大陸電話號碼"`, `"大陸號碼"`, `"機場"`, `"iphone"`. Worst-CPA hours (`05:00` & `12:00 HKT`) paused.

---

## 5. Strict Client Tone & Delivery Standards (Must Follow!)
1. **Chat Language**: Concise Hong Kong Cantonese.
2. **Client-Facing Materials**:
   - **NEVER** mention `"Ahrefs"` by name in any client-facing slide, dashboard, Excel, or video — use `"Independent HK Search Intelligence"` / `"國際權威第三方搜尋數據庫"`.
   - **NEVER** use blunt words like `"好事"` / `"假數"` / `"fake"` — use diplomatic phrasing (`"追蹤校準後的正常調整"`, `"優化重複觸發的統計口徑"`).
   - **NEVER** use obscure SEO jargon (`canonical tags`, `XML sitemap`, `robots.txt`, `Schema`, `white-hat / 白帽`) or cheesy analogies (`租舖 / 自置物業 / 掛招牌 / 空門波`) or self-asking rhetorical questions.
   - **NEVER** include `"我係 Anson"` self-introduction in video voiceovers.
   - **Video Rendering**: Always use rock-steady `scale=1920:1080:flags=lanczos` + `-tune stillimage` + smooth `fade=t=in:st=0:d=0.30` (**NEVER** use FFmpeg `zoompan`, which causes 1–2px text jitter!).
   - **Monthly Cycle**: Client keeps the same Google Ads budget (do not add aggressive numeric target bars); always clearly separate **Guaranteed Monthly Deliverables** vs. **Best-Effort Ranking Targets**.

---

## 6. Pending / Optional Next Actions for New Conversation
- **MiniMax Cantonese TTS Upgrade**: User requested upgrading video voiceovers from free `edge-tts` to **MiniMax Speech-02 HD (Cantonese)** via FAL.ai (`FAL_KEY` not yet saved — emit `<credential-card>` for `FAL_KEY` when ready to test).
- **Cloudflare Pages Short URL**: User wants a clean short URL (e.g., `https://mb-hk.pages.dev`) connected to `atc46235-lang/mb-sem-live-dashboard` (output dir: `docs`).
- **Ahrefs API Quota**: Lite plan (`200,000 units/mo`), resets **2027-01-10 00:00 UTC**; only query on explicit user request.
- **Reusable Generator Scripts**: Backed up in `scripts/generators/` in this repo for instant reuse on Jan 2027 monthly reporting & future clients.
