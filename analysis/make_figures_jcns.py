"""Generate 4 publication-grade 300-dpi figures for Unified JCNS Submission."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RES_JSON = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "unified_jcns_results.json")
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")
os.makedirs(OUT_DIR, exist_ok=True)

R = json.load(open(RES_JSON, encoding="utf-8"))

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5, "axes.titlesize": 9.5,
    "axes.labelsize": 8.5, "axes.linewidth": 0.8, "xtick.labelsize": 8,
    "ytick.labelsize": 8, "legend.fontsize": 7.3, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300,
})
BLUE, TEAL, AMBER, RED, GREY, GREEN = "#1f4e79", "#2b8cbe", "#d95f02", "#b02418", "#7f7f7f", "#2e7d32"

# ==================================================================== Fig 1
fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.2))
dr = R["dose_resolution_curve"]
a_v = np.array(dr["a"]); b_v = np.array(dr["beta"]); h_v = np.array(dr["health"]); r_v = np.array(dr["R"])

# Panel A: Beta vs Broadband health
a0 = ax[0]
a0.axvspan(0.36, 1.0, color=RED, alpha=0.09, label="Blind zone (61.7% of range)")
a0.plot(a_v, b_v, "-o", ms=2.5, lw=1.6, color=BLUE, label="Beta power (15–30 Hz; reward)")
a0.plot(a_v, h_v, "--s", ms=2.5, lw=1.5, color=RED, label="Network amplitude (health)")
a0.axvline(0.36, color="black", lw=0.8, ls=":")
a0.annotate("Beta floor (a = 0.36)\nPeak: 23.2 → 48.8 Hz", xy=(0.36, 0.03), xytext=(0.42, 0.25),
            fontsize=7.0, color="#222222", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.7))
a0.annotate("37.3× drop\n(0.609 → 0.016)", xy=(0.82, 0.16), xytext=(0.56, 0.72),
            fontsize=7.2, color=RED, fontweight="bold", arrowprops=dict(arrowstyle="->", color=RED, lw=0.7))
a0.set_xlim(0, 1.02); a0.set_ylim(-0.02, 1.15)
a0.set_xlabel("Normalized stimulation amplitude (a)")
a0.set_ylabel("Normalized signal (rel. to baseline)")
a0.set_title("A  Biomarker saturation vs. network state", loc="left", fontweight="bold")
a0.legend(loc="lower left", fontsize=6.6, frameon=True, facecolor="white", edgecolor="none", framealpha=0.85)

# Panel B: Dose-Resolution Index R(a)
a1 = ax[1]
a1.axvspan(0.36, 1.0, color=RED, alpha=0.09)
a1.semilogy(a_v, r_v, "-o", ms=2.5, lw=1.6, color=BLUE, label="Dose-resolution index R(a)")
a1.axhline(0.05, color=RED, lw=1.0, ls="--", label="Blindness threshold (5% of range)")
a1.axvline(0.36, color="black", lw=0.8, ls=":")
a1.annotate("High precision\nR ≈ 0.010", xy=(0.16, 0.01), xytext=(0.04, 0.08),
            fontsize=7.0, color=BLUE, arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.7))
a1.annotate("Blind plateau\nR = 0.38–1.00", xy=(0.70, 0.375), xytext=(0.56, 0.085),
            fontsize=7.0, color=RED, arrowprops=dict(arrowstyle="->", color=RED, lw=0.7))
a1.set_xlim(0, 1.02); a1.set_ylim(0.005, 1.5)
a1.set_xlabel("Normalized stimulation amplitude (a)")
a1.set_ylabel("Smallest resolvable dose Δa (log scale)")
a1.set_title("B  Dose-resolution collapse above floor", loc="left", fontweight="bold")
a1.legend(loc="upper left", fontsize=7.0)

fig.tight_layout(pad=1.2)
fig.savefig(os.path.join(OUT_DIR, "Fig1_blind_zone_resolution.png"), bbox_inches="tight")
plt.close(fig)

# ==================================================================== Fig 2
fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.3))

# Panel A: Energy-penalty Pareto sweep (N=100 heterogeneous patients)
sw = R["energy_penalty_sweep"]
lams = np.array([max(r["lambda"], 0.001) for r in sw])  # plot lam=0 at 0.001 labeled "0"
deep = np.array([r["deep_supp_pct"] for r in sw])
under = np.array([r["undertreat_pct"] for r in sw])
rtrk = np.array([r["r_tracking"] for r in sw])

a0 = ax[0]
a0.axvspan(0.05, 1.5, color=GREEN, alpha=0.10, label="Safe operating band")
a0.semilogx(lams, deep, "-o", ms=3.5, lw=1.5, color=RED, label="Deep suppression (%)")
a0.semilogx(lams, under, "-s", ms=3.5, lw=1.5, color=AMBER, label="Under-treated (%)")
a0.set_xticks([0.001, 0.01, 0.1, 1.0, 5.0])
a0.set_xticklabels(["0", "0.01", "0.1", "1.0", "5.0"])
a0.set_xlabel(r"Quadratic energy penalty weight ($\lambda$)")
a0.set_ylabel("Cohort affected (%)")
a0.set_ylim(-3, 42)
a0.set_title("A  Energy-penalty Pareto curve (N = 100)", loc="left", fontweight="bold")

ax_r = a0.twinx()
ax_r.spines["top"].set_visible(False)
ax_r.semilogx(lams, rtrk, "--^", ms=3.5, lw=1.3, color=BLUE, label="Patient tracking r")
ax_r.set_ylabel("Inter-patient tracking (r)", color=BLUE)
ax_r.tick_params(axis="y", colors=BLUE)
ax_r.set_ylim(-0.25, 1.15)
a0.legend(loc="center", bbox_to_anchor=(0.48, 0.48), fontsize=6.6, frameon=True, facecolor="white", edgecolor="none", framealpha=0.85)

# Panel B: Controller comparison (N=100)
a1 = ax[1]
p2 = R["closed_loop_p2"]
reg_02 = [r for r in sw if r["lambda"] == 0.2][0]
unreg = sw[0]
twoch = R["two_channel_rl"]
pctrl = R["proportional_ctrl"]

names = ["Unreg.\nRL", "Integral\nPI", "Thresh.\nLock", "Slope\nGuard", "Prop.\n(P)", "Reg. RL\n(λ=0.2)", "Two-Ch.\nRL"]
overs = [unreg["mean_overshoot"], p2["pi"]["low"]["over"], p2["threshold"]["low"]["over"], p2["slope"]["low"]["over"], pctrl["mean_overshoot"], reg_02["mean_overshoot"], twoch["mean_overshoot"]]
cols = [RED, RED, AMBER, AMBER, TEAL, GREEN, BLUE]

x_i = np.arange(len(names))
bars = a1.bar(x_i, overs, color=cols, width=0.62)
a1.axhline(0, color="black", lw=0.8)
for bar, val in zip(bars, overs):
    ypos = val + 0.015 if val >= 0 else val - 0.035
    a1.text(bar.get_x() + bar.get_width()/2, ypos, f"{val:+.2f}", ha="center", va="bottom" if val >= 0 else "top", fontsize=7.0, fontweight="bold")
a1.set_xticks(x_i); a1.set_xticklabels(names, fontsize=6.8)
a1.set_ylim(-0.10, 0.50)
a1.set_ylabel("Mean dose overshoot (a − a*)")
a1.set_title("B  Dose overshoot across 7 controllers", loc="left", fontweight="bold")

fig.tight_layout(pad=1.2)
fig.savefig(os.path.join(OUT_DIR, "Fig2_energy_penalty_pareto.png"), bbox_inches="tight")
plt.close(fig)

# ==================================================================== Fig 3
fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.1))

# Panel A: Window sweep (geometric vs statistical latency)
ws = p2["window_sweep"]
wins = [w["window"] for w in ws]
bsd = [w["beta_sd"] * 100 for w in ws]  # in %
lat = [w["latency"] for w in ws]
ov = [w["over"] for w in ws]

a0 = ax[0]
a0.plot(wins, ov, "-o", ms=5, lw=1.6, color=RED, label="Mean overshoot (a − a*)")
a0.plot(wins, lat, "--s", ms=5, lw=1.5, color=AMBER, label="Detection latency (dose units)")
a0.set_xticks(wins); a0.set_xticklabels([f"{w:.1f} s" for w in wins])
a0.set_xlabel("Spectral estimation window length")
a0.set_ylabel("Dose error / latency (units)")
a0.set_ylim(0, 0.48)
a0.set_title("A  Lateness is geometric, not noise-limited", loc="left", fontweight="bold")

a0r = a0.twinx()
a0r.spines["top"].set_visible(False)
a0r.plot(wins, bsd, ":^", ms=5, lw=1.4, color=BLUE, label="Beta estimator SD (%)")
a0r.set_ylabel("Beta estimator SD (%)", color=BLUE)
a0r.tick_params(axis="y", colors=BLUE)
a0r.set_ylim(0, 2.4)
a0.legend(loc="lower left", fontsize=6.6, frameon=True, facecolor="white", edgecolor="none", framealpha=0.85)
a0.text(5.8, 0.08, "3× lower noise,\nlatency plateaus", ha="right", fontsize=7.0, color=BLUE)

# Panel B: Charge-limited battery life retention (%)
a1 = ax[1]
batt_names = ["PI\n(base)", "Unreg.\nRL", "Thresh.\nLock", "Slope\nGuard", "Reg. RL\n(λ=0.2)", "Two-Ch.\nRL"]
# Battery retention = mean_a_star / mean_dose * 100
m_star = p2["floor"]["mean"]
batt_vals = [
    100.0 * m_star / p2["pi"]["low"]["dose"],
    unreg["battery_retention_pct"],
    100.0 * m_star / p2["threshold"]["low"]["dose"],
    100.0 * m_star / p2["slope"]["low"]["dose"],
    reg_02["battery_retention_pct"],
    twoch["battery_retention_pct"],
]
bcols = [RED, RED, AMBER, AMBER, GREEN, BLUE]
xi = np.arange(len(batt_names))
bars = a1.bar(xi, batt_vals, color=bcols, width=0.58)
a1.axhline(100, color="black", lw=0.8, ls=":")
for bar, val in zip(bars, batt_vals):
    a1.text(bar.get_x() + bar.get_width()/2, val + 2.0, f"{val:.0f}%", ha="center", va="bottom", fontsize=7.3, fontweight="bold")
a1.set_xticks(xi); a1.set_xticklabels(batt_names, fontsize=7.0)
a1.set_ylim(0, 115)
a1.set_ylabel("Relative charge-limited battery life (%)")
a1.set_title("B  Battery life cost of blind-zone drift", loc="left", fontweight="bold")

fig.tight_layout(pad=1.2)
fig.savefig(os.path.join(OUT_DIR, "Fig3_geometric_latency.png"), bbox_inches="tight")
plt.close(fig)

# ==================================================================== Fig 4
fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.2))
cls = p2["classes"]
order = ["shunt_rate", "additive", "piecewise", "landau", "kuramoto"]
labels = ["Shunting\nE–I", "Additive\nE–I", "Piecewise\nlinear", "Stuart–\nLandau", "Kuramoto\nphase"]
bb_fl = [cls[k]["bb_at_floor"] for k in order]
bb_en = [cls[k]["bb_end"] for k in order]
a_fl = [cls[k]["a_floor"] for k in order]

# Panel A: Broadband at floor vs max dose across 5 model classes
a0 = ax[0]
xi = np.arange(len(order))
w = 0.36
b1 = a0.bar(xi - w/2, bb_fl, width=w, color=BLUE, label="Broadband at beta floor")
b2 = a0.bar(xi + w/2, bb_en, width=w, color=RED, label="Broadband at max dose (a=1)")
a0.set_xticks(xi); a0.set_xticklabels(labels, fontsize=7.2)
a0.set_ylim(0, 1.72)
a0.set_ylabel("Normalized broadband activity")
a0.set_title("A  Blind-zone signature across 5 model classes", loc="left", fontweight="bold")
a0.legend(loc="upper left", fontsize=7.0)
a0.annotate("Blind zone:\n37× collapse", xy=(0 + w/2, 0.04), xytext=(0.15, 0.95),
            fontsize=6.8, color=RED, fontweight="bold", arrowprops=dict(arrowstyle="->", color=RED, lw=0.7))
a0.annotate("Rises above\nfloor", xy=(3 + w/2, 1.50), xytext=(3.35, 1.56),
            fontsize=6.7, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.7))

# Panel B: Floor dose a_floor and structural mechanism summary
a1 = ax[1]
mcols = [RED, GREY, GREY, AMBER, TEAL]
bars = a1.barh(xi, a_fl, color=mcols, height=0.55)
verdicts = [
    "a* = 0.36 — TRUE BLIND ZONE (freq. shift)",
    "a* = 0.04 — Instant collapse (no blind zone)",
    "a* = 0.32 — Hard zero-gain cutoff",
    "a* = 0.28 — Broadband rises (no suppression)",
    "a* = 0.56 — Broadband flat (desync only)",
]
for i, (val, vtxt) in enumerate(zip(a_fl, verdicts)):
    a1.text(val + 0.02, i, vtxt, va="center", ha="left", fontsize=6.7, color="#222222",
            fontweight="bold" if i == 0 else "normal")
a1.set_yticks(xi); a1.set_yticklabels(labels, fontsize=7.2)
a1.invert_yaxis()
a1.set_xlim(0, 1.55)
a1.set_xlabel("Beta-floor dose (a*)")
a1.set_title("B  Model-class structural audit", loc="left", fontweight="bold")

fig.tight_layout(pad=1.2)
fig.savefig(os.path.join(OUT_DIR, "Fig4_model_class_audit.png"), bbox_inches="tight")
plt.close(fig)
print("All 4 JCNS figures saved to:", OUT_DIR)

