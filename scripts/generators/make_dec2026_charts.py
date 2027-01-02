import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK TC", "Noto Sans CJK HK", "Noto Sans CJK SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

SCR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/08d8c977-bbdc-4a90-8c6b-c3d185bc3e5e/scratch")
OUT = SCR / "dec2026_charts"
OUT.mkdir(parents=True, exist_ok=True)

data = json.loads((SCR / "dec2026_report_data.json").read_text(encoding="utf-8"))

# ==============================================================================
# CHART 1: Daily Spend, Conversions & Search Impression Share (Dec 1-30 Full Days)
# ==============================================================================
daily = [d for d in data["daily_dec"] if d["date"] <= "2026-12-30"]
days = [d["date"][-2:] for d in daily]
x = np.arange(len(daily))
costs = [d["cost"] for d in daily]
convs = [d["conv"] for d in daily]
sis = [d["is"] for d in daily]

fig, ax1 = plt.subplots(figsize=(7.6, 3.8), dpi=300)
fig.patch.set_facecolor("#FFFFFF")
ax1.set_facecolor("#F8FAFC")

# Shade Post-GTM v18 clean zone (Dec 21-30 = indices 20..29)
ax1.axvspan(19.5, 29.5, color="#F0FDF4", alpha=0.85, zorder=0)
# Shade HK Christmas holiday window (Dec 24-26 = indices 23..25)
ax1.axvspan(22.5, 25.5, color="#FEF3C7", alpha=0.55, zorder=0)

bars = ax1.bar(x, costs, width=0.62, color=["#93C5FD" if i < 20 else "#1D63DC" for i in range(len(x))], alpha=0.85, label="Daily Spend (HK$)", zorder=2)
ax1.set_ylabel("Daily Ad Spend (HK$)", fontsize=9, fontweight="bold", color="#1E3A8A")
ax1.set_ylim(0, 440)
ax1.set_xticks(x[::2])
ax1.set_xticklabels([f"Dec {days[i]}" for i in range(0, len(days), 2)], fontsize=7.5, color="#475569")
ax1.grid(axis="y", color="#E2E8F0", linewidth=0.7, zorder=0)

ax2 = ax1.twinx()
ax2.plot(x, convs, color="#8B0E7B", marker="o", linewidth=2.2, markersize=4.8, label="Reported Conversions", zorder=5)
ax2.set_ylabel("Daily Conversions", fontsize=9, fontweight="bold", color="#8B0E7B")
ax2.set_ylim(-0.5, 14.5)

# Vertical milestone markers
ax1.axvline(18.5, color="#0284C7", linestyle="--", linewidth=1.2, zorder=4)
ax1.axvline(19.5, color="#15803D", linestyle="--", linewidth=1.5, zorder=4)

ax1.text(9.5, 418, "Dec 1-20: Legacy Trigger (HK$67.40 CPA | Incl. Noise)", ha="center", va="top", fontsize=7.8, fontweight="bold", color="#475569",
         bbox=dict(facecolor="#FFFFFF", edgecolor="#CBD5E1", boxstyle="round,pad=0.22", alpha=0.92), parse_math=False, zorder=6)
ax1.text(24.5, 418, "Dec 21-30: GTM v18 Clean (0 Noise)\n+ Christmas Holiday Dip", ha="center", va="top", fontsize=7.5, fontweight="bold", color="#15803D",
         bbox=dict(facecolor="#FFFFFF", edgecolor="#BBF7D0", boxstyle="round,pad=0.22", alpha=0.95), parse_math=False, zorder=6)

l1, lb1 = ax1.get_legend_handles_labels()
l2, lb2 = ax2.get_legend_handles_labels()
ax1.legend(l1 + l2, lb1 + lb2, loc="lower left", fontsize=7.5, frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0")

for sp in ["top"]:
    ax1.spines[sp].set_visible(False)
    ax2.spines[sp].set_visible(False)
ax1.spines["left"].set_color("#CBD5E1")
ax1.spines["bottom"].set_color("#CBD5E1")
ax2.spines["right"].set_color("#CBD5E1")
plt.tight_layout()
plt.savefig(OUT / "dec_chart1_daily.png", dpi=300)
plt.close()

# ==============================================================================
# CHART 2: Tracking Quality Upgrade — Legacy (Dec 1-20) vs GTM v18 (Dec 21-31)
# ==============================================================================
fig, axes = plt.subplots(1, 3, figsize=(6.2, 3.6), dpi=300)
fig.patch.set_facecolor("#FFFFFF")

metrics_cfg = [
    ("Cross-Page Noise\n(Non-HK$48 Pages)", [99, 0], ["#DC2626", "#15803D"], ["99\nevents", "0\n(100% Clean)"]),
    ("Duplicate Tap Ratio\n(Events / User)", [1.76, 1.00], ["#D97706", "#15803D"], ["1.76x\nInflated", "1.00x\nExact 1:1"]),
    ("Search Impr. Share\n(Google HK Visibility)", [19.6, 24.9], ["#94A3B8", "#1D63DC"], ["19.6%\n(Nov)", "24.9%\n(+5.3 pp)"]),
]

for ax, (title, vals, cols, lbls) in zip(axes, metrics_cfg):
    ax.set_facecolor("#F8FAFC")
    bx = [0, 1]
    bars = ax.bar(bx, vals, width=0.56, color=cols, alpha=0.9, zorder=3)
    ax.set_xticks(bx)
    ax.set_xticklabels(["Before", "After\nGTM v18"], fontsize=7.8, fontweight="bold", color="#334155")
    ax.set_title(title, fontsize=8.3, fontweight="bold", color="#0F172A", pad=8)
    ymax = max(vals) * 1.38 if max(vals) > 0 else 10
    ax.set_ylim(0, ymax)
    ax.set_yticks([])
    for sp in ["top", "right", "left"]:
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color("#CBD5E1")
    for b, lbl, col in zip(bars, lbls, cols):
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + ymax * 0.04, lbl, ha="center", va="bottom",
                fontsize=7.8, fontweight="bold", color=col, parse_math=False)

plt.tight_layout(w_pad=1.2)
plt.savefig(OUT / "dec_chart2_tracking_upgrade.png", dpi=300)
plt.close()

# ==============================================================================
# CHART 3: Top Converting Keywords (Dec 1-31) — Horizontal Efficiency Bars
# ==============================================================================
kws = [k for k in data["keywords_dec"] if k["conv"] > 0][:8]
kws = sorted(kws, key=lambda k: k["conv"], reverse=False)

fig, ax = plt.subplots(figsize=(6.3, 4.1), dpi=300)
fig.patch.set_facecolor("#FFFFFF")
ax.set_facecolor("#F8FAFC")

y = np.arange(len(kws))
labels = [f"{k['kw']} [{k['mt'][:3]}]" for k in kws]
vals = [k["conv"] for k in kws]
cpas = [k["cpa"] for k in kws]
cols = ["#15803D" if c <= 65 else ("#1D63DC" if c <= 95 else "#D97706") for c in cpas]

bars = ax.barh(y, vals, height=0.62, color=cols, alpha=0.88, zorder=3)
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=8.5, fontweight="bold", color="#0F172A")
ax.set_xlabel("Reported Conversions (Dec 1-31, 2026)", fontsize=9, fontweight="bold", color="#334155")
ax.set_xlim(0, max(vals) * 1.48)
ax.grid(axis="x", color="#E2E8F0", linewidth=0.7, zorder=0)

for b, v, cpa in zip(bars, vals, cpas):
    ax.text(v + 0.35, b.get_y() + b.get_height() / 2, f"{v:.1f} leads  (HK${cpa:.0f} CPA)",
            ha="left", va="center", fontsize=8.0, fontweight="bold", color="#1E293B", parse_math=False)

# Legend patches
p1 = patches.Patch(color="#15803D", label="Star Winner (<=HK$65)")
p2 = patches.Patch(color="#1D63DC", label="Core (HK$66-95)")
p3 = patches.Patch(color="#D97706", label="Optimize (>HK$95)")
ax.legend(handles=[p1, p2, p3], loc="lower right", fontsize=7.5, frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0")

for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
ax.spines["left"].set_color("#CBD5E1")
ax.spines["bottom"].set_color("#CBD5E1")
plt.tight_layout()
plt.savefig(OUT / "dec_chart3_keywords.png", dpi=300)
plt.close()

# ==============================================================================
# CHART 4: Landing Page A vs Page B — Legacy Month vs Clean Post-GTM v18
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 3.8), dpi=300)
fig.patch.set_facecolor("#FFFFFF")

# Left: Dec 1-31 Blended (incl. legacy noise)
ax1.set_facecolor("#F8FAFC")
pa_full, pb_full = data["lp_dec"]["Page A"], data["lp_dec"]["Page B"]
b1 = ax1.bar([0, 1], [pa_full["cvr"], pb_full["cvr"]], width=0.5, color=["#1D63DC", "#94A3B8"], alpha=0.88, zorder=3)
ax1.set_title("Dec 1-31 Blended CVR\n(Incl. Legacy Noise Before Dec 21)", fontsize=8.5, fontweight="bold", color="#334155", pad=8)
ax1.set_xticks([0, 1])
ax1.set_xticklabels(["Page A\n(2.05x dup)", "Page B\n(1.50x dup)"], fontsize=8.2, fontweight="bold", color="#334155")
ax1.set_ylim(0, 6.2)
ax1.set_ylabel("Click-to-Lead CVR (%)", fontsize=8.5, fontweight="bold", color="#334155")
ax1.grid(axis="y", color="#E2E8F0", linewidth=0.7, zorder=0)
for b, val, cpa in zip(b1, [pa_full["cvr"], pb_full["cvr"]], [pa_full["cpa"], pb_full["cpa"]]):
    ax1.text(b.get_x() + b.get_width() / 2, val + 0.18, f"{val:.2f}%\n(HK${cpa:.0f})", ha="center", va="bottom", fontsize=8, fontweight="bold", color="#0F172A", parse_math=False)

# Right: Dec 21-31 100% Backend-Verified Clean Window
ax2.set_facecolor("#F0FDF4")
pa_c, pb_c = data["lp_post_v18"]["Page A"], data["lp_post_v18"]["Page B"]
b2 = ax2.bar([0, 1], [pa_c["cvr"], pb_c["cvr"]], width=0.5, color=["#94A3B8", "#15803D"], alpha=0.92, zorder=3)
ax2.set_title("Dec 21-31 Clean CVR\n(100% Verified GTM v18 · 1.00x)", fontsize=8.5, fontweight="bold", color="#15803D", pad=8)
ax2.set_xticks([0, 1])
ax2.set_xticklabels(["Page A\n(3.5 leads)", "Page B\n(6.2 leads)"], fontsize=8.2, fontweight="bold", color="#334155")
ax2.set_ylim(0, 2.0)
ax2.grid(axis="y", color="#DCFCE7", linewidth=0.7, zorder=0)
for b, val, cpa in zip(b2, [pa_c["cvr"], pb_c["cvr"]], [pa_c["cpa"], pb_c["cpa"]]):
    ax2.text(b.get_x() + b.get_width() / 2, val + 0.06, f"{val:.2f}%\n(HK${cpa:.0f})", ha="center", va="bottom", fontsize=8, fontweight="bold", color="#0F172A", parse_math=False)

for ax in (ax1, ax2):
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")

plt.tight_layout(w_pad=1.4)
plt.savefig(OUT / "dec_chart4_ab_clean.png", dpi=300)
plt.close()

print("All 4 December 2026 SEM report charts generated successfully!")
