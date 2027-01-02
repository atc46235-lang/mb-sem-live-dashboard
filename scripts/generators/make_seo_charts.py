import json
import math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# Configure CJK-safe corporate font stack
plt.rcParams["font.sans-serif"] = ["Noto Sans CJK TC", "Noto Sans CJK HK", "Noto Sans CJK SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/08d8c977-bbdc-4a90-8c6b-c3d185bc3e5e/scratch")
seo = json.loads((OUT / "seo_snapshot.json").read_text(encoding="utf-8"))
bad = ("esim", "e sim", "e-sim", "大陸", "澳門", "新加坡", "日本", "台灣", "漫遊", "旅遊")
opps = [o for o in seo["opportunities"] if not any(b in o["keyword"].lower() for b in bad)]

# ==========================================
# CHART 1: 2x2 Competitive Market Position
# ==========================================
fig, ax = plt.subplots(figsize=(6.4, 4.3), dpi=300)
fig.patch.set_facecolor("#FFFFFF")
ax.set_facecolor("#F8FAFC")

# Quadrant lines
ax.axvline(37.5, color="#CBD5E1", linestyle="--", linewidth=1.1, zorder=1)
ax.axhline(2000, color="#CBD5E1", linestyle="--", linewidth=1.1, zorder=1)

# Shaded Opportunity Quadrant (bottom-right) & Leader Quadrant (top-right)
ax.add_patch(patches.Rectangle((35.0, 2000), 15.0, 7800, facecolor="#DCFCE7", alpha=0.35, zorder=0))
ax.add_patch(patches.Rectangle((35.0, -450), 15.0, 2450, facecolor="#FEF3C7", alpha=0.38, zorder=0))

ax.text(49.4, 9500, "MARKET LEADERS\n(High Authority + Traffic)", ha="right", va="top", fontsize=8.5, fontweight="bold", color="#15803D", parse_math=False)
ax.text(49.4, 1750, "UNTAPPED AUTHORITY\n(Multibyte Position)", ha="right", va="top", fontsize=8.5, fontweight="bold", color="#B45309", parse_math=False)
ax.text(29.6, 9500, "Niche Content", ha="left", va="top", fontsize=8, color="#64748B", parse_math=False)

pts = [
    ("Club SIM (#1)", 46.0, 7779, "#1D63DC", 540, (-16, 0), "right"),
    ("Birdie 自由鳥 (#2)", 40.0, 6369, "#0284C7", 460, (14, 0), "left"),
    ("ValueGB (#3)", 33.0, 772, "#0D9488", 230, (0, 18), "center"),
    ("Multibyte (#4 Now)", 36.0, 42, "#8B0E7B", 340, (14, 2), "left"),
]
for name, dr, tr, col, sz, (dx, dy), ha in pts:
    ax.scatter([dr], [tr], s=sz, color=col, alpha=0.88, edgecolors="#FFFFFF", linewidths=2.2, zorder=4)
    ax.annotate(
        f"{name}\nDR {dr:.0f} | {tr:,}/mo",
        xy=(dr, tr),
        xytext=(dx, dy),
        textcoords="offset points",
        ha=ha,
        va="center",
        fontsize=8.5,
        fontweight="bold" if "Multibyte" in name else "semibold",
        color="#0F172A",
        zorder=5,
    )

# Growth arrow from Multibyte straight up to 1,500-2,400 target
ax.annotate(
    "",
    xy=(36.0, 2950),
    xytext=(36.0, 560),
    arrowprops=dict(arrowstyle="-|>", color="#15803D", lw=2.4, ls="--", mutation_scale=16),
    zorder=3,
)
ax.text(36.6, 1580, "90-180 Day\nSEO Climb", fontsize=8.5, fontweight="bold", color="#15803D", ha="left", va="center", parse_math=False)

ax.set_xlim(29, 50)
ax.set_ylim(-450, 9800)
ax.set_xlabel("Domain Authority (Domain Rating (Authority) · Dec 30, 2026)", fontsize=9.2, fontweight="bold", color="#334155", labelpad=6)
ax.set_ylabel("Monthly HK Organic Traffic (Visits)", fontsize=9.5, fontweight="bold", color="#334155", labelpad=6)
ax.tick_params(colors="#475569", labelsize=8.5)
for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
for sp in ["bottom", "left"]:
    ax.spines[sp].set_color("#CBD5E1")
plt.tight_layout()
plt.savefig(OUT / "seo_chart1_position.png", dpi=300)
plt.close()

# ==========================================
# CHART 2: Vetted HK Keyword Opportunity Map (Search Intelligence HK Dec 30, 2026)
# ==========================================
fig, ax = plt.subplots(figsize=(6.4, 4.3), dpi=300)
fig.patch.set_facecolor("#FFFFFF")
ax.set_facecolor("#F8FAFC")

ax.add_patch(patches.Rectangle((-2, 0), 19.5, 760, facecolor="#DCFCE7", alpha=0.45, zorder=0))
ax.axvline(17.5, color="#15803D", linestyle="--", linewidth=1.2, alpha=0.65, zorder=1)
ax.text(0.3, 738, "FAST-WIN ZONE\n(KD 1-15: Page 1 in 60-180d)", ha="left", va="top", fontsize=8.0, fontweight="bold", color="#15803D", parse_math=False)

# Strictly vetted non-brand HK physical-SIM / monthly plan / port-in keywords (Search Intelligence HK 2026-12-30)
vetted_pts = [
    ("電話plan", 9, 600, (11, 5, "left")),
    ("香港電話卡", 45, 600, (-12, 4, "right")),
    ("最平手機月費計劃", 5, 500, (10, 14, "left")),
    ("轉台", 13, 500, (11, 4, "left")),
    ("攜號轉台", 1, 450, (10, -14, "left")),
    ("本地數據卡", 30, 250, (10, 2, "left")),
    ("電話月費計劃", 7, 200, (0, 20, "center")),
    ("手機轉台", 12, 200, (11, 2, "left")),
    ("4g plan", 13, 150, (11, -12, "left")),
    ("帶號碼轉台", 1, 100, (9, -8, "left")),
]

for kw, kd, vol, (dx, dy, ha) in vetted_pts:
    col = "#15803D" if kd <= 15 else "#B45309"
    sz = max(95, vol * 0.68)
    ax.scatter([kd], [vol], s=sz, color=col, alpha=0.84, edgecolors="#FFFFFF", linewidths=1.8, zorder=4)
    ax.annotate(
        f"{kw} ({vol}/mo)",
        xy=(kd, vol),
        xytext=(dx, dy),
        textcoords="offset points",
        ha=ha,
        va="center",
        fontsize=8.0,
        fontweight="bold",
        color="#0F172A",
        zorder=5,
    )

ax.set_xlim(-2, 56)
ax.set_ylim(20, 760)
ax.set_xlabel("Keyword Difficulty (KD: 0 = Easiest  ->  55 = Hardest)", fontsize=9.5, fontweight="bold", color="#334155", labelpad=6)
ax.set_ylabel("Monthly Hong Kong Search Volume", fontsize=9.5, fontweight="bold", color="#334155", labelpad=6)
ax.tick_params(colors="#475569", labelsize=8.5)
for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
for sp in ["bottom", "left"]:
    ax.spines[sp].set_color("#CBD5E1")
plt.tight_layout()
plt.savefig(OUT / "seo_chart2_opps.png", dpi=300)
plt.close()

# ==========================================
# CHART 3: 6-Month Blended Leads & CPA Impact
# ==========================================
fig, ax1 = plt.subplots(figsize=(6.3, 4.1), dpi=300)
fig.patch.set_facecolor("#FFFFFF")
ax1.set_facecolor("#F8FAFC")

months = ["Baseline\n(SEM Only)", "Month 1", "Month 2", "Month 3", "Month 4", "Month 5", "Month 6"]
x = np.arange(len(months))
sem_leads = np.array([150, 155, 160, 165, 165, 165, 165])
seo_leads = np.array([1, 4, 12, 22, 34, 46, 56])
sem_budget = 9300.0
blended_cpa = sem_budget / (sem_leads + seo_leads)

w = 0.52
b1 = ax1.bar(x, sem_leads, width=w, color="#1D63DC", alpha=0.85, label="Paid SEM Leads (Same HK$9.3k Budget)", zorder=3)
b2 = ax1.bar(x, seo_leads, width=w, bottom=sem_leads, color="#15803D", alpha=0.90, label="Incremental Free SEO Leads", zorder=3)

ax1.set_ylabel("Monthly Qualified Leads", fontsize=9.5, fontweight="bold", color="#1E293B")
ax1.set_ylim(0, 275)
ax1.set_xticks(x)
ax1.set_xticklabels(months, fontsize=8.2, color="#334155")
ax1.grid(axis="y", color="#E2E8F0", linestyle="-", linewidth=0.8, zorder=0)

ax2 = ax1.twinx()
ax2.plot(x, blended_cpa, color="#8B0E7B", marker="o", linewidth=2.6, markersize=6.5, label="Blended Ad CPA (HK$)", zorder=5)
ax2.set_ylabel("Blended Ad Cost / Lead (HK$)", fontsize=9.5, fontweight="bold", color="#8B0E7B")
ax2.set_ylim(26, 78)

pill = dict(facecolor="#FFFFFF", edgecolor="#E9D5FF", boxstyle="round,pad=0.2", alpha=0.95)
for i, (tot, cpa) in enumerate(zip(sem_leads + seo_leads, blended_cpa)):
    if seo_leads[i] >= 10:
        ax1.text(i, sem_leads[i] + seo_leads[i] / 2, f"+{seo_leads[i]}", ha="center", va="center", color="#FFFFFF", fontsize=7.8, fontweight="bold", zorder=6)
    if i <= 1:
        ax2.text(i, cpa + 2.3, f"HK${cpa:.0f}", ha="center", va="bottom", color="#8B0E7B", fontsize=7.8, fontweight="bold", bbox=pill, parse_math=False, zorder=7)
    else:
        ax2.text(i, cpa - 2.6, f"HK${cpa:.0f}", ha="center", va="top", color="#8B0E7B", fontsize=7.8, fontweight="bold", bbox=pill, parse_math=False, zorder=7)

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=7.6, frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0")

for sp in ["top"]:
    ax1.spines[sp].set_visible(False)
    ax2.spines[sp].set_visible(False)
ax1.spines["left"].set_color("#CBD5E1")
ax1.spines["bottom"].set_color("#CBD5E1")
ax2.spines["right"].set_color("#CBD5E1")
plt.tight_layout()
plt.savefig(OUT / "seo_chart3_roi.png", dpi=300)
plt.close()

print("All 3 high-res SEO proposal charts generated successfully!")
