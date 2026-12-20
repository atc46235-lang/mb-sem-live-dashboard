# Automated Live Google SEM Dashboard

Automated white-label client reporting dashboard powered by **Google Ads API v26**, **GitHub Actions (hourly sync)**, **AES-256-GCM encryption**, and **GitHub Pages**.

## Architecture
- `scripts/sync_google_ads.py` — Fetches live Google Ads API v26 performance data (`MTD`, `Last 7 Days`, `Previous Full Month`, `2 Months Ago`) in `Asia/Hong_Kong` timezone and encrypts it with **AES-256-GCM + PBKDF2-SHA256 (310,000 iterations)** to `docs/data.enc.json`.
- `.github/workflows/sync-dashboard.yml` — Runs automatically every hour (`cron: "5 * * * *"`) and supports manual runs via `workflow_dispatch`.
- `docs/index.html` — Zero-dependency responsive client dashboard that decrypts `docs/data.enc.json` locally in the browser using Web Crypto API after passcode entry.

## Security
- Google Ads Service Account credentials (`GOOGLE_ADS_SERVICE_ACCOUNT_JSON`) and the client passcode (`DASHBOARD_PASSCODE`) are stored strictly in GitHub Actions encrypted repository secrets (never committed to git).
- Only AES-256-GCM encrypted ciphertext (`docs/data.enc.json`) is committed to the repository; no plaintext campaign metrics are stored.
- `docs/robots.txt` and `<meta name="robots" content="noindex, nofollow" />` prevent search engine indexing.
