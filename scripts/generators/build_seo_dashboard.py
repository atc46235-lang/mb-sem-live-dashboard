import json, sys
from pathlib import Path

sys.path.insert(0, "/home/antigravity/atc46235-lang/mb-sem-live-dashboard/scripts")
import sync_google_ads as sga

ART = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/08d8c977-bbdc-4a90-8c6b-c3d185bc3e5e")
SCR = ART / "scratch"
DOCS = Path("/home/antigravity/atc46235-lang/mb-sem-live-dashboard/docs")

raw = json.loads((SCR / "ahrefs_fresh_dec30.json").read_text(encoding="utf-8"))
logo_b64 = (SCR / "mb_logo_b64.txt").read_text(encoding="utf-8").strip()

USD_TO_HKD = 7.8

# Build domain comparison array
dom_meta = [
    ("clubsim.com.hk", "Club SIM", "Rival #1", "#2563eb"),
    ("birdie.com.hk", "Birdie 自由鳥", "Rival #2", "#0284c7"),
    ("valuegb.com", "ValueGB", "Rival #3", "#0d9488"),
    ("multi-byte.com", "MB Mall (multi-byte.com)", "Client", "#8b0e7b"),
    ("multibyte.com", "MB Official (multibyte.com)", "Client", "#a21caf"),
]

domains = []
for key, label, role, color in dom_meta:
    info = raw["domains"].get(key, {})
    domains.append({
        "domain": key,
        "label": label,
        "role": role,
        "color": color,
        "dr": float(info.get("dr", 0)),
        "org_keywords": int(info.get("org_keywords", 0)),
        "org_keywords_1_3": int(info.get("org_keywords_1_3", 0)),
        "org_keywords_4_plus": max(0, int(info.get("org_keywords", 0)) - int(info.get("org_keywords_1_3", 0))),
        "org_traffic": int(info.get("org_traffic", 0)),
        "org_value_hkd": int(round(float(info.get("org_cost_usd", 0)) * USD_TO_HKD)),
        "paid_keywords": int(info.get("paid_keywords", 0)),
    })

# 18 Vetted Target Keywords
targets_18 = [
    {"id": "T1-01", "tier": "Tier 1", "kw": "攜號轉台", "vol": 450, "kd": 1, "rival": "Birdie #1 (47/mo)", "mb_now": ">#100", "m3": "Top 8 (Page 1)", "m6": "Top 3 (Page 1)", "hub": "Port-In Pillar Hub (M1)"},
    {"id": "T1-02", "tier": "Tier 1", "kw": "帶號碼轉台", "vol": 100, "kd": 1, "rival": "Birdie #1 (12/mo)", "mb_now": ">#100", "m3": "Top 5 (Page 1)", "m6": "Top 3 (Page 1)", "hub": "Port-In Pillar Hub (M1)"},
    {"id": "T1-03", "tier": "Tier 1", "kw": "自選電話號碼上台", "vol": 60, "kd": 1, "rival": "Birdie #1 (22/mo)", "mb_now": ">#100", "m3": "Top 5 (Page 1)", "m6": "Top 3 (Page 1)", "hub": "New HK Number Hub (M1)"},
    {"id": "T1-04", "tier": "Tier 1", "kw": "最平手機月費計劃", "vol": 500, "kd": 5, "rival": "Club SIM #10 (11/mo)", "mb_now": ">#100", "m3": "Top 8 (Page 1)", "m6": "Top 3-5 (Page 1)", "hub": "HK$48 Plan Hub (M1)"},
    {"id": "T1-05", "tier": "Tier 1", "kw": "上網 plan", "vol": 500, "kd": 14, "rival": "Club SIM #1 (20/mo)", "mb_now": ">#100", "m3": "Top 10 (Page 1)", "m6": "Top 5 (Page 1)", "hub": "HK$48/90 Data Comparison"},
    {"id": "T1-06", "tier": "Tier 1", "kw": "電話月費計劃", "vol": 200, "kd": 7, "rival": "Club SIM #1 (12/mo)", "mb_now": ">#100", "m3": "Top 8 (Page 1)", "m6": "Top 3-5 (Page 1)", "hub": "HK$48 Plan Hub (M1)"},
    {"id": "T1-07", "tier": "Tier 1", "kw": "月費計劃", "vol": 200, "kd": 8, "rival": "Club SIM #1 (16/mo)", "mb_now": ">#100", "m3": "Top 10 (Page 1)", "m6": "Top 5 (Page 1)", "hub": "HK$48 Plan Hub (M1)"},
    {"id": "T1-08", "tier": "Tier 1", "kw": "電話 plan", "vol": 600, "kd": 9, "rival": "Club SIM #1 (33/mo)", "mb_now": ">#100", "m3": "Top 8 (Page 1)", "m6": "Top 3-5 (Page 1)", "hub": "HK$48 Plan Hub (M1)"},
    {"id": "T1-09", "tier": "Tier 1", "kw": "電話月費", "vol": 150, "kd": 10, "rival": "Club SIM #1 (8/mo)", "mb_now": ">#100", "m3": "Top 8 (Page 1)", "m6": "Top 3-5 (Page 1)", "hub": "HK$48 Plan Hub (M1)"},
    {"id": "T1-10", "tier": "Tier 1", "kw": "上台月費", "vol": 100, "kd": 11, "rival": "Club SIM #1 (9/mo)", "mb_now": ">#100", "m3": "Top 8 (Page 1)", "m6": "Top 3-5 (Page 1)", "hub": "New HK Number Hub (M1)"},
    {"id": "T2-11", "tier": "Tier 2", "kw": "4g plan", "vol": 150, "kd": 13, "rival": "Club SIM #2 (56/mo)", "mb_now": ">#100", "m3": "Top 10 (Page 1)", "m6": "Top 3-5 (Page 1)", "hub": "4G Plan Comparison (M2)"},
    {"id": "T2-12", "tier": "Tier 2", "kw": "最平月費計劃", "vol": 150, "kd": 15, "rival": "Club SIM #1 (10/mo)", "mb_now": ">#100", "m3": "Top 10 (Page 1)", "m6": "Top 5 (Page 1)", "hub": "HK$48 Plan Hub (M1-M2)"},
    {"id": "T2-13", "tier": "Tier 2", "kw": "mobile plan", "vol": 100, "kd": 15, "rival": "Club SIM #5 (12/mo)", "mb_now": ">#100", "m3": "Top 12 (P1-P2)", "m6": "Top 5-8 (Page 1)", "hub": "Bilingual HK Plan Hub (M2)"},
    {"id": "T2-14", "tier": "Tier 2", "kw": "手機轉台", "vol": 200, "kd": 12, "rival": "Birdie #1 (24/mo)", "mb_now": ">#100", "m3": "Top 10 (Page 1)", "m6": "Top 5 (Page 1)", "hub": "Port-In Pillar Hub (M1-M2)"},
    {"id": "T2-15", "tier": "Tier 2", "kw": "轉台", "vol": 500, "kd": 13, "rival": "Birdie #1 (47/mo)", "mb_now": ">#100", "m3": "Top 10 (Page 1)", "m6": "Top 5 (Page 1)", "hub": "Port-In Pillar Hub (M2-M3)"},
    {"id": "T3-16", "tier": "Tier 3", "kw": "本地數據卡", "vol": 250, "kd": 30, "rival": "Club SIM #1 (20/mo)", "mb_now": ">#100", "m3": "Top 15 (Page 2)", "m6": "Top 8-10 (Page 1)", "hub": "Physical SIM Guide (M2-M3)"},
    {"id": "T3-17", "tier": "Tier 3", "kw": "香港電話卡", "vol": 600, "kd": 45, "rival": "Club SIM #1 (19/mo)", "mb_now": ">#100", "m3": "Top 20 (Page 2)", "m6": "Top 8-10 (Page 1)", "hub": "Physical SIM Guide (M3-M6)"},
    {"id": "DEF-18", "tier": "Quick Defend", "kw": "實名登記", "vol": 350, "kd": 13, "rival": "Club SIM #1 (7/mo)", "mb_now": "#11 (P2)", "m3": "Top 5 (M1-M2!)", "m6": "Top 3 (Page 1)", "hub": "Existing Page + HK$48 CTA"},
]

# Flatten all 264 live Ahrefs competitor keywords with relevance tag
exclude_terms = ("esim", "e sim", "e-sim", "大陸", "澳門", "日本", "台灣", "韓國", "泰國", "英國", "歐洲", "漫遊", "旅遊", "roaming", "travel", "china", "japan", "taiwan", "korea", "airport", "機場")
all_kws = []
for dom_key, label, role, color in dom_meta:
    for r in raw["organic_keywords"].get(dom_key, []):
        kw_txt = str(r.get("keyword") or "")
        low = kw_txt.lower()
        is_excluded = any(b in low for b in exclude_terms)
        cpc_cents = r.get("cpc")
        cpc_hkd = round((float(cpc_cents) / 100.0) * USD_TO_HKD, 2) if cpc_cents is not None else 0.0
        all_kws.append({
            "domain": dom_key,
            "brand": label,
            "role": role,
            "kw": kw_txt,
            "vol": int(r.get("volume") or 0),
            "kd": int(r.get("keyword_difficulty") or 0) if r.get("keyword_difficulty") is not None else 0,
            "pos": int(r.get("best_position") or 0),
            "traffic": int(r.get("sum_traffic") or 0),
            "cpc_hkd": cpc_hkd,
            "is_physical_hk": not is_excluded,
        })

payload = {
    "meta": {
        "client": "MB 博元訊息 (Multibyte Info)",
        "prepared_by": "Anson Tung",
        "data_source": "Independent HK Search Intelligence",
        "updated_at": "2026-12-30 (Refreshed Dec 31 HKT)",
        "scope_note": "Optional Add-On Service — Separate from Current Google SEM Retainer",
        "logo_b64": logo_b64,
    },
    "kpis": {
        "mb_dr": 36,
        "mb_dr_delta": "+3 vs ValueGB (DR 33)",
        "rivals_traffic": 14920,
        "rivals_traffic_prev": 12139,
        "rivals_traffic_pct": "+22.9%",
        "rivals_value_hkd": 27760,
        "rivals_value_prev": 24330,
        "rivals_value_pct": "+14.1%",
        "mb_traffic": 42,
        "targets_vol": 5160,
        "targets_fast_wins": 10,
        "targets_avg_kd": 6.7,
        "m6_cpa": 42,
        "m6_cpa_pct": "-38%",
        "annual_savings_hkd": 33000,
    },
    "domains": domains,
    "targets_18": targets_18,
    "competitor_keywords": all_kws,
    "roi_series": {
        "labels": ["Baseline (SEM Only)", "Month 1", "Month 2", "Month 3", "Month 4", "Month 5", "Month 6"],
        "sem_leads": [151, 156, 158, 165, 165, 165, 165],
        "seo_leads": [0, 3, 12, 22, 34, 46, 56],
        "blended_cpa": [62, 58, 54, 50, 47, 44, 42],
    },
}

enc = sga.encrypt_payload(payload, "mb48")
(DOCS / "seo-data.enc.json").write_text(json.dumps(enc, separators=(",", ":")), encoding="utf-8")
print(f"Encrypted SEO payload -> {DOCS / 'seo-data.enc.json'} ({(DOCS / 'seo-data.enc.json').stat().st_size:,} bytes, {len(all_kws)} competitor KWs)")
