"""Figure 4: what the flexible learner found."""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
X = json.load(open(os.path.join(ROOT, "results", "p3_xgb.json")))
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})

fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.1))

names = ["force", "force velocity", "run index", "site", "patient identity"]
vals = [X["shap_shares"]["force"], X["shap_shares"]["force velocity"],
        X["shap_shares"]["run index"], X["shap_shares"]["site (STN vs ECoG)"],
        X["shap_shares"]["patient identity"]]
vals = [v * 100 for v in vals]
y = np.arange(len(names))[::-1]
ax[0].barh(y, vals, color=["#9a9a9a" if n in ("force", "force velocity") else "#4c4c4c" for n in names],
           height=0.6)
ax[0].set_yticks(y)
ax[0].set_yticklabels(names)
ax[0].set_xlabel("mean |SHAP| (% of total)")
ax[0].set_xlim(0, 72)
ax[0].set_title("(a) attribution", loc="left")
for yi, v in zip(y, vals):
    ax[0].text(v + 1.2, yi, f"{v:.1f}%", va="center", fontsize=8)

r = [X["within_linear_force"], X["within_xgb_force"]]
ax[1].bar([0, 1], r, color=["#4c4c4c", "#b9b9b9"], width=0.55)
ax[1].axhline(0, color="black", lw=0.8)
ax[1].set_xticks([0, 1])
ax[1].set_xticklabels(["linear", "boosted tree"])
ax[1].set_ylabel("held-out R² (within session)")
ax[1].set_ylim(-0.22, 0.06)
ax[1].set_title("(b) does flexibility help?", loc="left")
ax[1].text(0, 0.010, "0.00", ha="center", fontsize=8, color="black")
ax[1].text(1, r[1] / 2, f"{r[1]:+.2f}", ha="center", fontsize=9, color="white")

fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(os.path.join(FIG, f"Fig4_flexible.{ext}"), dpi=300)
print("Fig4 written")
