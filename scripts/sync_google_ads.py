import base64
import calendar
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from google.auth.transport.requests import Request
from google.oauth2 import service_account

CID = os.environ.get("GOOGLE_ADS_CUSTOMER_ID", "2693955142")
CAMP_ID = os.environ.get("GOOGLE_ADS_CAMPAIGN_ID", "23898656792")
API_VERSION = os.environ.get("GOOGLE_ADS_API_VERSION", "v26")
HKT = timezone(timedelta(hours=8))

PBKDF2_ITERATIONS = 310_000
OUT_PATH = Path(__file__).resolve().parent.parent / "docs" / "data.enc.json"
LEGACY_PLAIN_PATH = Path(__file__).resolve().parent.parent / "docs" / "data.json"



def month_bounds(year: int, month: int):
    last_day = calendar.monthrange(year, month)[1]
    return datetime(year, month, 1).date(), datetime(year, month, last_day).date()


def shift_month(year: int, month: int, delta: int):
    total = year * 12 + (month - 1) + delta
    return total // 12, (total % 12) + 1


def get_headers():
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


def run_query(headers, sql: str):
    url = f"https://googleads.googleapis.com/{API_VERSION}/customers/{CID}/googleAds:searchStream"
    resp = requests.post(url, headers=headers, json={"query": sql}, timeout=45)
    if resp.status_code != 200:
        raise RuntimeError(f"Google Ads API {resp.status_code}: {resp.text[:400]}")
    rows = []
    for chunk in resp.json():
        rows.extend(chunk.get("results", []))
    return rows


def aggregate_metrics(rows):
    imp = sum(int(r["metrics"].get("impressions", 0)) for r in rows)
    clk = sum(int(r["metrics"].get("clicks", 0)) for r in rows)
    cost = sum(int(r["metrics"].get("costMicros", 0)) for r in rows) / 1e6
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


def fetch_period(headers, d1, d2, days_in_month, label, range_label):
    s1, s2 = d1.isoformat(), d2.isoformat()
    tot = run_query(
        headers,
        f"""
        SELECT metrics.impressions, metrics.clicks, metrics.cost_micros,
               metrics.conversions, metrics.search_impression_share
        FROM campaign
        WHERE campaign.id = {CAMP_ID} AND segments.date BETWEEN '{s1}' AND '{s2}'
        """,
    )
    daily = run_query(
        headers,
        f"""
        SELECT segments.date, metrics.impressions, metrics.clicks,
               metrics.cost_micros, metrics.conversions
        FROM campaign
        WHERE campaign.id = {CAMP_ID} AND segments.date BETWEEN '{s1}' AND '{s2}'
        ORDER BY segments.date ASC
        """,
    )
    ags = run_query(
        headers,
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
        headers,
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
        headers,
        f"""
        SELECT segments.device, metrics.impressions, metrics.clicks,
               metrics.cost_micros, metrics.conversions
        FROM campaign
        WHERE campaign.id = {CAMP_ID} AND segments.date BETWEEN '{s1}' AND '{s2}'
        """,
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


def main():
    headers = get_headers()
    now_hkt = datetime.now(HKT)
    today = now_hkt.date()

    # Campaign metadata (daily budget & name)
    camp_rows = run_query(
        headers,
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

    # Dynamic date windows (HKT)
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
            headers,
            cur_m_start,
            today,
            cur_m_total_days,
            f"{cur_m_abbr} 1–{today.day} (MTD)",
            f"{cur_m_start.isoformat()} to {today.isoformat()} ({cur_mtd_days} days)",
        ),
        "last_7d": fetch_period(
            headers,
            l7_start,
            today,
            7,
            "Last 7 Days",
            f"{l7_start.isoformat()} to {today.isoformat()} (7 days)",
        ),
        "prev_month": fetch_period(
            headers,
            prev_m_start,
            prev_m_end,
            (prev_m_end - prev_m_start).days + 1,
            f"{prev_m_abbr} Full",
            f"{prev_m_start.isoformat()} to {prev_m_end.isoformat()} ({(prev_m_end - prev_m_start).days + 1} days)",
        ),
        "prev2_month": fetch_period(
            headers,
            prev2_m_start,
            prev2_m_end,
            (prev2_m_end - prev2_m_start).days + 1,
            f"{prev2_m_abbr} Full",
            f"{prev2_m_start.isoformat()} to {prev2_m_end.isoformat()} ({(prev2_m_end - prev2_m_start).days + 1} days)",
        ),
    }

    baselines = {
        "mtd": fetch_summary_only(headers, prev_m_start, prev_mtd_end),
        "last_7d": fetch_summary_only(headers, p7_start, p7_end),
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
        "account_id": f"{CID[:3]}-{CID[3:6]}-{CID[6:]}",
        "campaign": camp_name,
        "daily_budget": daily_budget,
        "compare_labels": compare_labels,
        "baselines": baselines,
        "periods": periods,
    }
    write_encrypted_output(payload)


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


def write_encrypted_output(payload: dict):
    passcode = os.environ.get("DASHBOARD_PASSCODE", "").strip()
    if not passcode:
        raise RuntimeError("DASHBOARD_PASSCODE environment variable is required to encrypt output.")
    encrypted = encrypt_payload(payload, passcode)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(encrypted, f, indent=2)
    if LEGACY_PLAIN_PATH.exists():
        LEGACY_PLAIN_PATH.unlink()
    print(f"Synced & encrypted live Google Ads data -> {OUT_PATH} ({payload['updated_at']})")


if __name__ == "__main__":
    main()

