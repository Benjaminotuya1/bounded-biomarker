"""Build the four manuscript figures from results/results.json + traces.npz."""
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(FIG, exist_ok=True)

d = json.load(open(os.path.join(RES, "results.json")))
tr = np.load(os.path.join(RES, "traces.npz"))
rows = d["dose_response"]
A = np.array([r["a"] for r in rows])
B = np.array([r["beta_norm"] for r in rows])
S = np.array([r["sd_norm"] for r in rows])
O = np.array([r["output_norm"] for r in rows])

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.linewidth": 0.8,
    "xtick.direction": "out", "ytick.direction": "out",
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.dpi": 150, "savefig.dpi": 400, "savefig.bbox": "tight",
})

C_BETA, C_SD, C_OUT = "#1f4e79", "#2e8b57", "#b8860b"
a_flat = d["summary"]["flat_set"][0]
a_osc = d["summary"]["a_oscillation_gone"]

# ---------------------------------------------------------------- figure 1
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={"width_ratios": [1.15, 1]})

ax[0].axvspan(a_flat, A.max(), color="0.90", zorder=0)
ax[0].axvline(0.28, ls="--", lw=0.8, color="0.35")
ax[0].annotate("peak 23 $\\rightarrow$ 48 Hz", xy=(0.28, 1.02), xytext=(0.31, 1.07),
               fontsize=6.2, color="0.25", va="bottom")
ax[0].plot(A, B, "-o", ms=2.6, color=C_BETA, label=r"$\beta$ power (reward variable)")
ax[0].plot(A, S, "-s", ms=2.4, color=C_SD, label="broadband activity")
ax[0].plot(A, O, "-^", ms=2.4, color=C_OUT, label="mean output")
ax[0].axhline(d["summary"]["floor_beta"], ls=":", lw=0.8, color=C_BETA)
ax[0].text(0.44, 0.10, "recording floor", fontsize=6.5, color=C_BETA)
ax[0].text(0.66, 0.86, "reward-equivalent\nregion", ha="center", fontsize=6.5, color="0.35")
ax[0].set_xlabel("stimulation intensity $a$ (normalised)")
ax[0].set_ylabel("normalised value")
ax[0].set_ylim(0, 1.15)
ax[0].set_xlim(-0.02, 1.02)
ax[0].legend(frameon=False, fontsize=6.5, loc="lower left", handlelength=1.6)
ax[0].set_title("A   dose–response", loc="left", fontsize=8, fontweight="bold")

f = tr["f"]; p0 = tr["psd0_obs"]; pt = tr["psd_t_obs"]; po = tr["psd_o_obs"]
ax[1].semilogy(f, p0, lw=1.2, color="0.55", label="a=0.00")
ax[1].semilogy(f, pt, lw=1.2, color=C_SD, label=f"a={float(tr['a_t']):.2f} (relocated)")
ax[1].semilogy(f, po, lw=1.2, color="#a02020", label=f"a={float(tr['a_o']):.2f} (suppressed)")
ax[1].axvspan(15, 30, color=C_BETA, alpha=0.10, lw=0)
ax[1].set_xlim(0, 60)
ax[1].set_ylim(1e-9, 1e-2)
ax[1].set_xlabel("frequency (Hz)")
ax[1].set_ylabel("power spectral density")
ax[1].legend(frameon=False, fontsize=6.2, loc="lower left")
ax[1].set_title("B   spectra", loc="left", fontsize=8, fontweight="bold")
fig.savefig(os.path.join(FIG, "Fig1_dose_response.png"))
fig.savefig(os.path.join(FIG, "Fig1_dose_response.pdf"))
plt.close(fig)

# ---------------------------------------------------------------- figure 2
fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.7), gridspec_kw={"width_ratios": [1.5, 0.85, 0.85]})
t = np.arange(tr["e0"].size) * 0.1
ax[0].plot(t, tr["e_t"] + 0.55, lw=0.9, color=C_SD)
ax[0].plot(t, tr["e_o"] - 0.30, lw=0.9, color="#a02020")
ax[0].plot(t, tr["e0"] - 1.20, lw=0.9, color="0.55")
ax[0].text(6, 0.86, "a=%.2f  (%d Hz)" % (float(tr["a_t"]), 48), fontsize=6.3, color=C_SD)
ax[0].text(6, -0.12, "a=%.2f  (flat)" % float(tr["a_o"]), fontsize=6.3, color="#a02020")
ax[0].text(6, -0.88, "a=0.00  (23 Hz)", fontsize=6.3, color="0.45")
ax[0].set_ylim(-1.45, 1.02)
ax[0].set_yticks([]); ax[0].set_xlabel("time (ms)")
ax[0].set_ylabel("excitatory activity (offset)")
ax[0].set_title("A   activity", loc="left", fontsize=8, fontweight="bold")

pp = d["pair"]
x = np.arange(2); w = 0.34
ax[1].bar(x - w / 2, [pp[0]["beta_norm"], pp[1]["beta_norm"]], w, color=C_BETA, label=r"$\beta$")
ax[1].bar(x + w / 2, [pp[0]["sd_norm"], pp[1]["sd_norm"]], w, color=C_SD, label="broadband")
ax[1].set_xticks(x); ax[1].set_xticklabels(["relocated", "suppressed"], fontsize=7)
ax[1].set_yscale("log")
ax[1].set_ylim(0.012, 1.6)
ax[1].axhline(d["summary"]["floor_beta"], ls=":", lw=0.8, color=C_BETA)
ax[1].text(-0.16, pp[0]["beta_norm"] * 1.15, f"{pp[0]['beta_norm']:.3f}",
           fontsize=6, ha="center", color=C_BETA, va="bottom")
ax[1].text(1.16, pp[1]["beta_norm"] * 1.15, f"{pp[1]['beta_norm']:.3f}",
           fontsize=6, ha="center", color=C_BETA, va="bottom")
ax[1].text(0.16, pp[0]["sd_norm"] * 1.10, f"{pp[0]['sd_norm']:.2f}",
           fontsize=6, ha="center", color=C_SD, va="bottom")
ax[1].text(1.16, pp[1]["sd_norm"] * 1.15, f"{pp[1]['sd_norm']:.3f}",
           fontsize=6, ha="center", color=C_SD, va="bottom")
ax[1].legend(frameon=False, fontsize=6.0, ncol=2, loc="upper center",
             bbox_to_anchor=(0.5, 1.20))
ax[1].set_ylabel("normalised value")
ax[1].set_title("B   equal $\\beta$", loc="left", fontsize=8, fontweight="bold")

auc = d["summary"]["auc"]
labels = [r"$\beta$", "broadband"]
vals = [auc["beta"]["separable"], auc["broadband"]["separable"]]
bars = ax[2].bar([0, 1], vals, 0.55, color=["#4a7ea8", "#2e8b57"])
ax[2].axhline(0.5, ls="--", lw=0.8, color="0.3")
ax[2].text(1.52, 0.515, "chance", fontsize=6, color="0.3", ha="right", va="bottom")
for b, v in zip(bars, vals):
    ax[2].text(b.get_x() + b.get_width() / 2, v + 0.03, f"{v:.2f}", ha="center", fontsize=7)
ax[2].set_xticks([0, 1]); ax[2].set_xticklabels(labels)
ax[2].set_xlim(-0.55, 1.55)
ax[2].set_ylim(0, 1.2); ax[2].set_ylabel("separability (AUC)")
ax[2].set_title("C   discrimination", loc="left", fontsize=8, fontweight="bold")
fig.savefig(os.path.join(FIG, "Fig2_two_states.png"))
fig.savefig(os.path.join(FIG, "Fig2_two_states.pdf"))
plt.close(fig)

# ---------------------------------------------------------------- figure 3
fig, ax = plt.subplots(1, 3, figsize=(7.6, 2.7), layout="constrained")
r1 = -B
r1n = (r1 - r1.min()) / (r1.max() - r1.min())
lam = d["summary"]["lambda_used"]
r2 = -B + lam * S
r2n = (r2 - r2.min()) / (r2.max() - r2.min())
ax[0].axvspan(a_flat, A.max(), color="0.90", lw=0, zorder=0)
ax[0].plot(A, r1n, lw=1.3, color=C_BETA, label=r"reward $=-\beta$")
ax[0].plot(A, r2n, lw=1.3, color=C_SD, label=r"reward $=-\beta+\lambda$ broadband")
ax[0].set_xlabel("stimulation intensity $a$")
ax[0].set_ylabel("reward (within-scale)")
ax[0].legend(frameon=False, fontsize=6.0, loc="lower right")
ax[0].set_title("A   reward landscape", loc="left", fontsize=8, fontweight="bold")

ACT = np.linspace(0, 1, len(d["policies"]["beta"]["margin"]))
G = np.linspace(0.60, 1.40, 8)
ideal = d["summary"]["a_hits_noise_floor"] / G
ax[1].plot(G, ideal, "--", lw=1.1, color="0.4", label="required dose")
ax[1].plot(G, d["policies"]["beta"]["exp_dose"], "-o", ms=3.2, color=C_BETA, label=r"$-\beta$")
ax[1].plot(G, d["policies"]["constrained"]["exp_dose"], "-s", ms=3.2, color=C_SD,
           label=r"$-\beta+\lambda$")
ax[1].set_xlabel("patient gain")
ax[1].set_ylabel("expected dose $E[a]$")
ax[1].legend(frameon=False, fontsize=6.0, loc="upper right")
ax[1].set_title("B   learned policy", loc="left", fontsize=8, fontweight="bold")

m1 = np.array(d["policies"]["beta"]["margin"])
m2 = np.array(d["policies"]["constrained"]["margin"])
ax[2].bar(ACT - 0.02, m1, 0.04, color=C_BETA, label=r"$-\beta$")
ax[2].bar(ACT + 0.02, m2, 0.04, color=C_SD, label=r"$-\beta+\lambda$")
ax[2].set_xlabel("dose $a$"); ax[2].set_ylabel("probability")
ax[2].legend(frameon=False, fontsize=6.2, loc="upper left")
ax[2].set_title("C   realised dose", loc="left", fontsize=8, fontweight="bold")
fig.savefig(os.path.join(FIG, "Fig3_policy.png"))
fig.savefig(os.path.join(FIG, "Fig3_policy.pdf"))
plt.close(fig)

print("figures written to", FIG)
