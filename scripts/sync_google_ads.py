import base64
import calendar
import hashlib
import json
import os
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from google.auth.transport.requests import Request
from google.oauth2 import service_account

CID = os.environ.get("GOOGLE_ADS_CUSTOMER_ID", "2693955142")
CAMP_ID = os.environ.get("GOOGLE_ADS_CAMPAIGN_ID", "23898656792")
GA4_PROPERTY_ID = os.environ.get("GA4_PROPERTY_ID", "257683106")
API_VERSION = os.environ.get("GOOGLE_ADS_API_VERSION", "v26")
HKT = timezone(timedelta(hours=8))

PBKDF2_ITERATIONS = 310_000
REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = REPO_ROOT / "docs" / "data.enc.json"
LEGACY_PLAIN_PATH = REPO_ROOT / "docs" / "data.json"

OPTIMIZATION_LOG = [
    {
        "date": "2026-12-22",
        "tag": "Waste Control",
        "title": "Shared Negative List Hygiene (eSIM & Dual-Number Blocked)",
        "detail": "Verified & added Phrase negatives (\"esim\", \"e-sim\", \"一卡兩號\", \"一咭兩地\") to Shared Negative List 2026_6_1 to eliminate non-target search clicks and protect HK$48 physical SIM budget.",
    },
    {
        "date": "2026-12-21",
        "tag": "GTM v18",
        "title": "100% Backend-Verified Lead Tracking (#successMessage)",
        "detail": "Replaced click trigger (which fired on invalid captcha & FAQ clicks) with a read-only #successMessage observer — fires form_submit_hk_number_hkd48_a_b ONLY after backend API returns code=0.",
    },
    {
        "date": "2026-12-20",
        "tag": "Ads Ops",
        "title": "Conversion Counting, Assets & Ad Schedule",
        "detail": "Set form conversion counting to ONE_PER_CLICK, launched HKD Price Asset + 6 Callouts, restricted GTM to hkNumber- pages (removing 43% cross-page noise), and paused worst-CPA hours (05:00 & 12:00 HKT).",
    },
    {
        "date": "2026-12-19",
        "tag": "Structure",
        "title": "4-Group Intent Restructure & Keyword Expansion",
        "detail": "Launched 3 Exact Match Ad Groups (HK SIM, Senior/Budget, Competitor Switch) with 19 new HK keywords, paused low-QS/high-CPA terms & weak RSA #3, added 10 negatives, extended campaign to Mar 31, 2027.",
    },
]

DAYS_ORDER = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]


def month_bounds(year: int, month: int):
    last_day = calendar.monthrange(year, month)[1]
    return datetime(year, month, 1).date(), datetime(year, month, last_day).date()


def shift_month(year: int, month: int, delta: int):
    total = year * 12 + (month - 1) + delta
    return total // 12, (total % 12) + 1


def get_ads_headers():
    raw = os.environ["GOOGLE_ADS_SERVICE_ACCOUNT_JSON"]
    sa_info = json.loads(raw)
    creds = service_account.Credentials.from_service_account_info(
        sa_info, scopes=["https://www.googleapis.com/auth/adwords"]
    )
    creds.refresh(Request())
    return {
        "Authorization": f"Bearer {creds.token}",
        "Content-Type": "application/json",
    }


def get_ga4_headers():
    cid = os.environ.get("GOOGLE_OAUTH_CLIENT_ID", "").strip()
    csec = os.environ.get("GOOGLE_OAUTH_CLIENT_SECRET", "").strip()
    rtok = os.environ.get("GOOGLE_OAUTH_REFRESH_TOKEN", "").strip()
    if not (cid and csec and rtok):
        return None
    resp = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "client_id": cid,
            "client_secret": csec,
            "refresh_token": rtok,
            "grant_type": "refresh_token",
        },
        timeout=20,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"OAuth token refresh failed ({resp.status_code}): {resp.text[:200]}")
    return {
        "Authorization": f"Bearer {resp.json()['access_token']}",
        "Content-Type": "application/json",
    }


def run_query(headers, sql: str):
    url = f"https://googleads.googleapis.com/{API_VERSION}/customers/{CID}/googleAds:searchStream"
    resp = requests.post(url, headers=headers, json={"query": sql}, timeout=45)
    if resp.status_code != 200:
        raise RuntimeError(f"Google Ads API {resp.status_code}: {resp.text[:400]}")
    rows = []
    for chunk in resp.json():
        rows.extend(chunk.get("results", []))
    return rows


def run_ga4_report(headers, body: dict):
    url = f"https://analyticsdata.googleapis.com/v1beta/properties/{GA4_PROPERTY_ID}:runReport"
    resp = requests.post(url, headers=headers, json=body, timeout=30)
    if resp.status_code != 200:
        raise RuntimeError(f"GA4 Data API {resp.status_code}: {resp.text[:300]}")
    return resp.json().get("rows", [])


def aggregate_metrics(rows):
    imp = sum(int(r["metrics"].get("impressions", 0)) for r in rows)
    clk = sum(int(r["metrics"].get("clicks", 0)) for r in rows)
    cost = sum(int(r["metrics"].get("costMicros", 0)) / 1e6 for r in rows)
    conv = sum(float(r["metrics"].get("conversions", 0)) for r in rows)
    sis_vals = [
        float(r["metrics"]["searchImpressionShare"])
        for r in rows
        if r["metrics"].get("searchImpressionShare") is not None
    ]
    sis = (sum(sis_vals) / len(sis_vals) * 100.0) if sis_vals else 0.0
    return {
        "impressions": imp,
        "clicks": clk,
        "cost": round(cost, 2),
        "conversions": round(conv, 2),
        "ctr": round(clk / imp * 100.0, 2) if imp else 0.0,
        "cpc": round(cost / clk, 2) if clk else 0.0,
        "cvr": round(conv / clk * 100.0, 2) if clk else 0.0,
        "cpa": round(cost / conv, 2) if conv else 0.0,
        "search_is": round(sis, 2),
    }


def fetch_ga4_period(ga4_headers, d1, d2):
    if not ga4_headers:
        return None
    s1, s2 = d1.isoformat(), d2.isoformat()
    hk_filter = {
        "filter": {
            "fieldName": "pagePath",
            "stringFilter": {"matchType": "CONTAINS", "value": "hkNumber-"},
        }
    }

    # 1. Landing Page A vs B sessions & engagement
    page_rows = run_ga4_report(
        ga4_headers,
        {
            "dateRanges": [{"startDate": s1, "endDate": s2}],
            "dimensions": [{"name": "pagePath"}],
            "metrics": [
                {"name": "sessions"},
                {"name": "totalUsers"},
                {"name": "engagedSessions"},
                {"name": "engagementRate"},
                {"name": "averageSessionDuration"},
            ],
            "dimensionFilter": hk_filter,
        },
    )

    # 2. Form submit events & unique submitters per hkNumber- page
    form_page_rows = run_ga4_report(
        ga4_headers,
        {
            "dateRanges": [{"startDate": s1, "endDate": s2}],
            "dimensions": [{"name": "pagePath"}],
            "metrics": [{"name": "eventCount"}, {"name": "totalUsers"}],
            "dimensionFilter": {
                "andGroup": {
                    "expressions": [
                        hk_filter,
                        {
                            "filter": {
                                "fieldName": "eventName",
                                "stringFilter": {
                                    "matchType": "EXACT",
                                    "value": "form_submit_hk_number_hkd48_a_b",
                                },
                            }
                        },
                    ]
                }
            },
        },
    )
    form_by_path = {
        r["dimensionValues"][0]["value"]: {
            "events": int(r["metricValues"][0]["value"]),
            "users": int(r["metricValues"][1]["value"]),
        }
        for r in form_page_rows
    }

    by_var = {}
    for r in page_rows:
        path = r["dimensionValues"][0]["value"]
        if "hkNumber-A" not in path and "hkNumber-B" not in path:
            continue
        sess = int(r["metricValues"][0]["value"])
        users = int(r["metricValues"][1]["value"])
        eng_sess = int(r["metricValues"][2]["value"])
        avg_dur = float(r["metricValues"][4]["value"])
        f = form_by_path.get(path, {"events": 0, "users": 0})
        variant = "Page A" if "hkNumber-A" in path else "Page B"
        agg = by_var.setdefault(
            variant,
            {
                "variant": variant,
                "path": path,
                "_top_sess": -1,
                "sessions": 0,
                "users": 0,
                "engaged_sessions": 0,
                "_dur_weighted": 0.0,
                "form_events": 0,
                "form_users": 0,
            },
        )
        if sess > agg["_top_sess"]:
            agg["path"] = path
            agg["_top_sess"] = sess
        agg["sessions"] += sess
        agg["users"] += users
        agg["engaged_sessions"] += eng_sess
        agg["_dur_weighted"] += avg_dur * sess
        agg["form_events"] += f["events"]
        agg["form_users"] += f["users"]

    pages = []
    for variant in sorted(by_var):
        agg = by_var[variant]
        sess = agg["sessions"]
        pages.append(
            {
                "variant": variant,
                "path": agg["path"],
                "sessions": sess,
                "users": agg["users"],
                "engaged_sessions": agg["engaged_sessions"],
                "engagement_rate": round(agg["engaged_sessions"] / sess * 100.0, 1) if sess else 0.0,
                "avg_duration": round(agg["_dur_weighted"] / sess, 1) if sess else 0.0,
                "form_events": agg["form_events"],
                "form_users": agg["form_users"],
                "unique_cvr": round(agg["form_users"] / sess * 100.0, 2) if sess else 0.0,
            }
        )

    # 3. All-channel attribution on hkNumber- landing pages
    ch_rows = run_ga4_report(
        ga4_headers,
        {
            "dateRanges": [{"startDate": s1, "endDate": s2}],
            "dimensions": [{"name": "sessionDefaultChannelGroup"}],
            "metrics": [
                {"name": "sessions"},
                {"name": "engagedSessions"},
                {"name": "engagementRate"},
                {"name": "averageSessionDuration"},
            ],
            "dimensionFilter": hk_filter,
        },
    )
    ch_form_rows = run_ga4_report(
        ga4_headers,
        {
            "dateRanges": [{"startDate": s1, "endDate": s2}],
            "dimensions": [{"name": "sessionDefaultChannelGroup"}],
            "metrics": [{"name": "eventCount"}, {"name": "totalUsers"}],
            "dimensionFilter": {
                "andGroup": {
                    "expressions": [
                        hk_filter,
                        {
                            "filter": {
                                "fieldName": "eventName",
                                "stringFilter": {
                                    "matchType": "EXACT",
                                    "value": "form_submit_hk_number_hkd48_a_b",
                                },
                            }
                        },
                    ]
                }
            },
        },
    )
    ch_form_map = {
        r["dimensionValues"][0]["value"]: {
            "events": int(r["metricValues"][0]["value"]),
            "users": int(r["metricValues"][1]["value"]),
        }
        for r in ch_form_rows
    }

    channels = []
    for r in ch_rows:
        ch = r["dimensionValues"][0]["value"]
        sess = int(r["metricValues"][0]["value"])
        eng_sess = int(r["metricValues"][1]["value"])
        eng_rate = round(float(r["metricValues"][2]["value"]) * 100.0, 1)
        avg_dur = round(float(r["metricValues"][3]["value"]), 1)
        f = ch_form_map.get(ch, {"events": 0, "users": 0})
        channels.append(
            {
                "channel": ch,
                "sessions": sess,
                "engaged_sessions": eng_sess,
                "engagement_rate": eng_rate,
                "avg_duration": avg_dur,
                "form_users": f["users"],
                "form_events": f["events"],
                "unique_cvr": round(f["users"] / sess * 100.0, 2) if sess else 0.0,
            }
        )
    channels.sort(key=lambda x: x["sessions"], reverse=True)

    return {
        "property_id": GA4_PROPERTY_ID,
        "pages": pages,
        "channels": channels,
    }


def fetch_period(ads_headers, ga4_headers, d1, d2, days_in_month, label, range_label):
    s1, s2 = d1.isoformat(), d2.isoformat()
    tot = run_query(
        ads_headers,
        f"""
        SELECT metrics.impressions, metrics.clicks, metrics.cost_micros,
               metrics.conversions, metrics.search_impression_share
        FROM campaign
        WHERE campaign.id = {CAMP_ID} AND segments.date BETWEEN '{s1}' AND '{s2}'
        """,
    )
    daily = run_query(
        ads_headers,
        f"""
        SELECT segments.date, metrics.impressions, metrics.clicks,
               metrics.cost_micros, metrics.conversions
        FROM campaign
        WHERE campaign.id = {CAMP_ID} AND segments.date BETWEEN '{s1}' AND '{s2}'
        ORDER BY segments.date ASC
        """,
    )
    ags = run_query(
        ads_headers,
        f"""
        SELECT ad_group.name, ad_group.status, metrics.impressions, metrics.clicks,
               metrics.cost_micros, metrics.conversions
        FROM ad_group
        WHERE campaign.id = {CAMP_ID}
          AND segments.date BETWEEN '{s1}' AND '{s2}'
          AND ad_group.status = 'ENABLED'
        ORDER BY metrics.cost_micros DESC
        """,
    )
    kws = run_query(
        ads_headers,
        f"""
        SELECT ad_group.name, ad_group_criterion.keyword.text,
               ad_group_criterion.keyword.match_type,
               ad_group_criterion.quality_info.quality_score,
               metrics.impressions, metrics.clicks, metrics.cost_micros, metrics.conversions
        FROM keyword_view
        WHERE campaign.id = {CAMP_ID}
          AND segments.date BETWEEN '{s1}' AND '{s2}'
          AND metrics.clicks > 0
        ORDER BY metrics.cost_micros DESC
        LIMIT 15
        """,
    )
    devs = run_query(
        ads_headers,
        f"""
        SELECT segments.device, metrics.impressions, metrics.clicks,
               metrics.cost_micros, metrics.conversions
        FROM campaign
        WHERE campaign.id = {CAMP_ID} AND segments.date BETWEEN '{s1}' AND '{s2}'
        """,
    )
    lp_rows = run_query(
        ads_headers,
        f"""
        SELECT ad_group_ad.ad.final_urls, metrics.impressions, metrics.clicks,
               metrics.cost_micros, metrics.conversions
        FROM ad_group_ad
        WHERE campaign.id = {CAMP_ID}
          AND segments.date BETWEEN '{s1}' AND '{s2}'
          AND metrics.impressions > 0
        """,
    )
    lp_agg = defaultdict(lambda: {"impressions": 0, "clicks": 0, "cost": 0.0, "conversions": 0.0})
    for r in lp_rows:
        urls = r.get("adGroupAd", {}).get("ad", {}).get("finalUrls", [])
        url = urls[0] if urls else ""
        variant = "Page A" if "hkNumber-A" in url else ("Page B" if "hkNumber-B" in url else "Other")
        if variant == "Other":
            continue
        lp_agg[variant]["impressions"] += int(r["metrics"].get("impressions", 0))
        lp_agg[variant]["clicks"] += int(r["metrics"].get("clicks", 0))
        lp_agg[variant]["cost"] += int(r["metrics"].get("costMicros", 0)) / 1e6
        lp_agg[variant]["conversions"] += float(r["metrics"].get("conversions", 0))

    ads_pages = []
    for var in ["Page A", "Page B"]:
        v = lp_agg.get(var)
        if not v:
            continue
        ads_pages.append(
            {
                "variant": var,
                "clicks": v["clicks"],
                "cost": round(v["cost"], 2),
                "conversions": round(v["conversions"], 2),
                "cvr": round(v["conversions"] / v["clicks"] * 100.0, 2) if v["clicks"] else 0.0,
                "cpa": round(v["cost"] / v["conversions"], 2) if v["conversions"] else 0.0,
            }
        )

    days_elapsed = (d2 - d1).days + 1
    return {
        "label": label,
        "range": range_label,
        "days_elapsed": days_elapsed,
        "days_in_month": days_in_month,
        "summary": aggregate_metrics(tot),
        "daily": [
            {
                "date": r["segments"]["date"],
                "cost": round(int(r["metrics"].get("costMicros", 0)) / 1e6, 2),
                "clicks": int(r["metrics"].get("clicks", 0)),
                "impressions": int(r["metrics"].get("impressions", 0)),
                "conversions": round(float(r["metrics"].get("conversions", 0)), 2),
            }
            for r in daily
        ],
        "ad_groups": [
            {
                "name": r["adGroup"]["name"],
                "impressions": int(r["metrics"].get("impressions", 0)),
                "clicks": int(r["metrics"].get("clicks", 0)),
                "cost": round(int(r["metrics"].get("costMicros", 0)) / 1e6, 2),
                "conversions": round(float(r["metrics"].get("conversions", 0)), 2),
            }
            for r in ags
        ],
        "keywords": [
            {
                "text": r["adGroupCriterion"]["keyword"]["text"],
                "match": r["adGroupCriterion"]["keyword"]["matchType"],
                "ad_group": r["adGroup"]["name"],
                "qs": r["adGroupCriterion"].get("qualityInfo", {}).get("qualityScore"),
                "clicks": int(r["metrics"].get("clicks", 0)),
                "cost": round(int(r["metrics"].get("costMicros", 0)) / 1e6, 2),
                "conversions": round(float(r["metrics"].get("conversions", 0)), 2),
            }
            for r in kws
        ],
        "devices": [
            {
                "device": r["segments"]["device"],
                "clicks": int(r["metrics"].get("clicks", 0)),
                "cost": round(int(r["metrics"].get("costMicros", 0)) / 1e6, 2),
                "conversions": round(float(r["metrics"].get("conversions", 0)), 2),
            }
            for r in devs
        ],
        "ads_pages": ads_pages,
        "ga4": fetch_ga4_period(ga4_headers, d1, d2),
    }


def fetch_heatmap(ads_headers, today):
    d1 = today - timedelta(days=59)
    rows = run_query(
        ads_headers,
        f"""
        SELECT segments.day_of_week, segments.hour, metrics.clicks,
               metrics.cost_micros, metrics.conversions
        FROM campaign
        WHERE campaign.id = {CAMP_ID}
          AND segments.date BETWEEN '{d1.isoformat()}' AND '{today.isoformat()}'
        """,
    )
    grid = defaultdict(lambda: {"clicks": 0, "cost": 0.0, "conversions": 0.0})
    by_hour = defaultdict(lambda: {"clicks": 0, "cost": 0.0, "conversions": 0.0})
    for r in rows:
        day = r["segments"]["dayOfWeek"]
        hr = int(r["segments"]["hour"])
        clk = int(r["metrics"].get("clicks", 0))
        cost = int(r["metrics"].get("costMicros", 0)) / 1e6
        conv = float(r["metrics"].get("conversions", 0))
        grid[(day, hr)]["clicks"] += clk
        grid[(day, hr)]["cost"] += cost
        grid[(day, hr)]["conversions"] += conv
        by_hour[hr]["clicks"] += clk
        by_hour[hr]["cost"] += cost
        by_hour[hr]["conversions"] += conv

    cells = []
    for di, day in enumerate(DAYS_ORDER):
        for hr in range(24):
            g = grid[(day, hr)]
            cpa = round(g["cost"] / g["conversions"], 1) if g["conversions"] > 0 else None
            cells.append(
                {
                    "d": di,
                    "h": hr,
                    "clicks": g["clicks"],
                    "cost": round(g["cost"], 1),
                    "conv": round(g["conversions"], 1),
                    "cpa": cpa,
                }
            )
    hours_summary = []
    for hr in range(24):
        h = by_hour[hr]
        hours_summary.append(
            {
                "h": hr,
                "clicks": h["clicks"],
                "cost": round(h["cost"], 1),
                "conv": round(h["conversions"], 1),
                "cpa": round(h["cost"] / h["conversions"], 1) if h["conversions"] > 0 else None,
            }
        )
    return {
        "range": f"Last 60 Days ({d1.isoformat()} to {today.isoformat()}) · HKT",
        "paused_hours": [5, 12],
        "cells": cells,
        "hours": hours_summary,
    }


def fetch_summary_only(headers, d1, d2):
    rows = run_query(
        headers,
        f"""
        SELECT metrics.impressions, metrics.clicks, metrics.cost_micros,
               metrics.conversions, metrics.search_impression_share
        FROM campaign
        WHERE campaign.id = {CAMP_ID}
          AND segments.date BETWEEN '{d1.isoformat()}' AND '{d2.isoformat()}'
        """,
    )
    return aggregate_metrics(rows)


def encrypt_payload(payload: dict, passcode: str) -> dict:
    salt = os.urandom(16)
    iv = os.urandom(12)
    key = hashlib.pbkdf2_hmac(
        "sha256",
        passcode.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
        dklen=32,
    )
    plaintext = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ciphertext = AESGCM(key).encrypt(iv, plaintext, None)
    return {
        "v": 1,
        "kdf": "PBKDF2-SHA256",
        "iter": PBKDF2_ITERATIONS,
        "alg": "AES-256-GCM",
        "salt": base64.b64encode(salt).decode("ascii"),
        "iv": base64.b64encode(iv).decode("ascii"),
        "ct": base64.b64encode(ciphertext).decode("ascii"),
    }


def decrypt_existing_payload(passcode: str):
    if not OUT_PATH.exists():
        return None
    try:
        enc = json.loads(OUT_PATH.read_text(encoding="utf-8"))
        salt = base64.b64decode(enc["salt"])
        iv = base64.b64decode(enc["iv"])
        ct = base64.b64decode(enc["ct"])
        key = hashlib.pbkdf2_hmac(
            "sha256",
            passcode.encode("utf-8"),
            salt,
            int(enc.get("iter", PBKDF2_ITERATIONS)),
            dklen=32,
        )
        plain = AESGCM(key).decrypt(iv, ct, None)
        return json.loads(plain.decode("utf-8"))
    except Exception:
        return None


def load_seo_block(prev_payload):
    seed_path = os.environ.get("SEO_SEED_PATH", "").strip()
    if seed_path and Path(seed_path).exists():
        raw = json.loads(Path(seed_path).read_text(encoding="utf-8"))
        # Filter out eSIM / overseas travel SIM terms to stay 100% aligned with HK physical SIM product
        bad_terms = ("esim", "e sim", "e-sim", "大陸", "澳門", "新加坡", "日本", "台灣", "漫遊", "旅遊")
        raw["opportunities"] = [
            o for o in raw.get("opportunities", [])
            if not any(b in o.get("keyword", "").lower() for b in bad_terms)
        ]
        return raw
    if prev_payload and prev_payload.get("seo"):
        return prev_payload["seo"]
    return None


def load_logo_b64(prev_payload):
    seed_path = os.environ.get("LOGO_SEED_PATH", "").strip()
    if seed_path and Path(seed_path).exists():
        return Path(seed_path).read_text(encoding="utf-8").strip()
    if prev_payload and prev_payload.get("client_logo"):
        return prev_payload["client_logo"]
    return None


def write_encrypted_output(payload: dict, passcode: str):
    encrypted = encrypt_payload(payload, passcode)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(encrypted, f, indent=2)
    if LEGACY_PLAIN_PATH.exists():
        LEGACY_PLAIN_PATH.unlink()
    print(f"Synced & encrypted live Google Ads + GA4 data -> {OUT_PATH} ({payload['updated_at']})")


def main():
    passcode = os.environ.get("DASHBOARD_PASSCODE", "").strip()
    if not passcode:
        raise RuntimeError("DASHBOARD_PASSCODE environment variable is required to encrypt output.")

    prev_payload = decrypt_existing_payload(passcode)
    ads_headers = get_ads_headers()
    ga4_headers = get_ga4_headers()
    now_hkt = datetime.now(HKT)
    today = now_hkt.date()

    camp_rows = run_query(
        ads_headers,
        f"""
        SELECT campaign.name, campaign_budget.amount_micros, campaign.end_date_time
        FROM campaign WHERE campaign.id = {CAMP_ID}
        """,
    )
    camp_name = camp_rows[0]["campaign"]["name"] if camp_rows else f"Campaign {CAMP_ID}"
    daily_budget = (
        round(int(camp_rows[0].get("campaignBudget", {}).get("amountMicros", 300000000)) / 1e6, 2)
        if camp_rows
        else 300.0
    )

    cur_m_start, cur_m_end = month_bounds(today.year, today.month)
    cur_mtd_days = (today - cur_m_start).days + 1
    cur_m_total_days = (cur_m_end - cur_m_start).days + 1

    prev_y, prev_m = shift_month(today.year, today.month, -1)
    prev_m_start, prev_m_end = month_bounds(prev_y, prev_m)
    prev_mtd_day = min(today.day, prev_m_end.day)
    prev_mtd_end = datetime(prev_y, prev_m, prev_mtd_day).date()

    prev2_y, prev2_m = shift_month(today.year, today.month, -2)
    prev2_m_start, prev2_m_end = month_bounds(prev2_y, prev2_m)

    l7_start = today - timedelta(days=6)
    p7_end = l7_start - timedelta(days=1)
    p7_start = p7_end - timedelta(days=6)

    cur_m_abbr = today.strftime("%b")
    prev_m_abbr = prev_m_start.strftime("%b %Y")
    prev2_m_abbr = prev2_m_start.strftime("%b %Y")

    periods = {
        "mtd": fetch_period(
            ads_headers,
            ga4_headers,
            cur_m_start,
            today,
            cur_m_total_days,
            f"{cur_m_abbr} 1–{today.day} (MTD)",
            f"{cur_m_start.isoformat()} to {today.isoformat()} ({cur_mtd_days} days)",
        ),
        "last_7d": fetch_period(
            ads_headers,
            ga4_headers,
            l7_start,
            today,
            7,
            "Last 7 Days",
            f"{l7_start.isoformat()} to {today.isoformat()} (7 days)",
        ),
        "prev_month": fetch_period(
            ads_headers,
            ga4_headers,
            prev_m_start,
            prev_m_end,
            (prev_m_end - prev_m_start).days + 1,
            f"{prev_m_abbr} Full",
            f"{prev_m_start.isoformat()} to {prev_m_end.isoformat()} ({(prev_m_end - prev_m_start).days + 1} days)",
        ),
        "prev2_month": fetch_period(
            ads_headers,
            ga4_headers,
            prev2_m_start,
            prev2_m_end,
            (prev2_m_end - prev2_m_start).days + 1,
            f"{prev2_m_abbr} Full",
            f"{prev2_m_start.isoformat()} to {prev2_m_end.isoformat()} ({(prev2_m_end - prev2_m_start).days + 1} days)",
        ),
    }

    baselines = {
        "mtd": fetch_summary_only(ads_headers, prev_m_start, prev_mtd_end),
        "last_7d": fetch_summary_only(ads_headers, p7_start, p7_end),
        "prev_month": periods["prev2_month"]["summary"],
        "prev2_month": None,
    }
    compare_labels = {
        "mtd": f"vs {prev_m_start.strftime('%b')} 1–{prev_mtd_day}",
        "last_7d": "vs Prev 7d",
        "prev_month": f"vs {prev2_m_abbr}",
        "prev2_month": "Baseline Month",
    }

    payload = {
        "updated_at": now_hkt.strftime("%Y-%m-%d %H:%M HKT"),
        "client_name": "MB 博元訊息 · Multibyte Info",
        "prepared_by": "Anson Tung",
        "client_logo": load_logo_b64(prev_payload),
        "account_id": f"{CID[:3]}-{CID[3:6]}-{CID[6:]}",
        "ga4_property_id": GA4_PROPERTY_ID,
        "campaign": camp_name,
        "daily_budget": daily_budget,
        "compare_labels": compare_labels,
        "baselines": baselines,
        "periods": periods,
        "heatmap": fetch_heatmap(ads_headers, today),
        "optimizations": OPTIMIZATION_LOG,
        "seo": load_seo_block(prev_payload),
    }
    write_encrypted_output(payload, passcode)


if __name__ == "__main__":
    main()
