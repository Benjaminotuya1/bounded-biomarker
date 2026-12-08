"""Draw the graphical abstract (1328 x 531 px, Elsevier minimum size)."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
R = json.load(open(os.path.join(ROOT, "results", "results.json")))
S, B = R["summary"], R["baselines"]

dr = R["dose_response"]
a = np.array([r["a"] for r in dr])
beta = np.array([r["beta_norm"] for r in dr])
bb = np.array([r["broadband_norm"] for r in dr])
a_floor = S["a_hits_noise_floor"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.linewidth": 0.8,
})

fig = plt.figure(figsize=(13.28, 5.31), dpi=100)

L, Rr, T, Bt = 0.055, 0.985, 0.855, 0.250
w_gap = 0.075
w = (Rr - L - 2 * w_gap) / 3
hs = T - Bt

ax1 = fig.add_axes([L, Bt, w, hs])
ax2 = fig.add_axes([L + w + w_gap, Bt, w, hs])
ax3 = fig.add_axes([L + 2 * (w + w_gap), Bt, w, hs])

TITLES = ["A  Band power floors, then holds",
          "B  Tissue activity keeps falling",
          "C  Memory, not learning, lifts the dose"]

# ---- A
ax1.plot(a, beta, "o-", ms=3.2, lw=1.6, color="#1f4e79")
ax1.axvspan(a_floor, 1.0, color="#e6e6e6", alpha=1.0, lw=0, zorder=0)
ax1.set_xlabel("Stimulation dose", fontsize=9)
ax1.set_ylabel("Beta power (normalised)", fontsize=9)
ax1.set_title(TITLES[0], fontsize=10, loc="left", pad=7, fontweight="bold")
ax1.text(0.71, 0.30, "17 of 26 doses\nwithin 1%", fontsize=8, ha="center",
         color="#1f4e79", fontweight="bold")
ax1.annotate("reward\nconstant", xy=(0.45, 0.06), xytext=(0.33, 0.55),
             fontsize=8, color="#555555",
             arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
ax1.set_ylim(-0.05, 1.18)
ax1.set_xlim(-0.03, 1.03)

# ---- B
ax2.semilogy(a, bb, "o-", ms=3.2, lw=1.6, color="#a6371f")
ax2.axvspan(a_floor, 1.0, color="#e6e6e6", alpha=1.0, lw=0, zorder=0)
ax2.set_xlabel("Stimulation dose", fontsize=9)
ax2.set_ylabel("Broadband power (normalised, log)", fontsize=9)
ax2.set_title(TITLES[1], fontsize=10, loc="left", pad=7, fontweight="bold")
ax2.annotate("37-fold", xy=(0.80, 0.021), xytext=(0.48, 0.055),
             fontsize=9, color="#a6371f", fontweight="bold",
             arrowprops=dict(arrowstyle="->", color="#a6371f", lw=1.0))
ax2.set_xlim(-0.03, 1.03)

# ---- C
req = np.array(B["proportional"]["per_state"])
xs = np.arange(len(req))
ax3.plot(xs, req, "o-", ms=4, lw=1.7, color="#2e7d32",
         label="feedback, no memory  (r = 1.00)")
ax3.plot(xs, np.ones_like(req), "s-", ms=4, lw=1.7, color="#8e44ad",
         label="feedback with memory  (at ceiling)")
ax3.set_xlabel("Patient (ranked by required dose)", fontsize=9)
ax3.set_ylabel("Dose delivered", fontsize=9)
ax3.set_title(TITLES[2], fontsize=10, loc="left", pad=7, fontweight="bold")
ax3.set_ylim(0.14, 1.26)
ax3.legend(fontsize=7.5, frameon=False, loc="upper center", handlelength=2.0,
           labelspacing=0.35)

for ax in (ax1, ax2, ax3):
    ax.tick_params(labelsize=8, length=3)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

# ---- footer
fig.text(L, 0.092,
         "A bounded biomarker cannot rank doses inside its plateau; "
         "a non-saturating term can.",
         fontsize=11.5, fontweight="bold", color="#111111")
fig.text(L, 0.032,
         "Delay-coupled rate model, 26 doses, 3 seeds.  "
         "Optimal dose 0.36 with the broadband penalty; deep suppression "
         "1.2% versus 33% without it.",
         fontsize=8.5, color="#555555")

out = os.path.join(ROOT, "manuscript", "Graphical_Abstract.png")
fig.savefig(out, dpi=100, facecolor="white")
plt.close(fig)
w_px, h_px = Image.open(out).size
print(f"saved {out} | {w_px} x {h_px} px")
assert w_px >= 1328 and h_px >= 531
