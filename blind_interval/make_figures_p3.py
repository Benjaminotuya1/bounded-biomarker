"""Figures for Paper 3.

Fig 1  dose resolution of the readout: beta against dose, and the smallest
       detectable dose change at each point.
Fig 2  charge and battery consequence of the dose error.
Fig 3  measured readout gain in 23 patient-sessions, with the artifact control.
"""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)
P1 = os.path.join(os.path.dirname(ROOT), "01_Bounded_Biomarker", "results", "results.json")

plt.rcParams.update({"font.size": 9, "axes.linewidth": 0.8,
                     "font.family": "DejaVu Sans"})


def fig1(num):
    from compute_improvements import load_curve, resolution
    r, a, b, h, sigma = load_curve()
    sd = np.array([d["beta_sd"] for d in json.load(open(P1))["dose_response"]])
    R = resolution(a, b, sigma)

    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.8), dpi=300)
    ax[0].fill_between(a, b - sd, b + sd, color="0.85", lw=0)
    ax[0].plot(a, b, "k-", lw=1.6, label="band power")
    ax[0].axvline(0.36, color="crimson", ls="--", lw=1.0)
    ax[0].axvspan(0.36, 1.0, color="crimson", alpha=0.08)
    ax[0].set_xlabel("dose (normalised current)")
    ax[0].set_ylabel("band power (norm.)")
    ax[0].text(0.40, 0.75, "blind interval", color="crimson", fontsize=8)
    ax[0].set_title("(a) readout against dose", loc="left", fontsize=9)
    ax[0].legend(frameon=False, fontsize=8, loc="upper right")

    ax[1].semilogy(a, R, "k-", lw=1.6)
    ax[1].axhline(0.05, color="0.4", ls=":", lw=1.0)
    ax[1].text(0.02, 0.06, "5% of range", fontsize=7.5, color="0.4")
    ax[1].axvline(0.36, color="crimson", ls="--", lw=1.0)
    ax[1].set_xlabel("dose (normalised current)")
    ax[1].set_ylabel("dose resolution (range units)")
    ax[1].set_title("(b) smallest resolvable dose change", loc="left", fontsize=9)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIG, f"Fig{num}_resolution.{ext}"), bbox_inches="tight")
    plt.close(fig)


def fig2(num):
    d = json.load(open(os.path.join(ROOT, "results", "p3_numbers.json")))
    fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.7), dpi=300)
    labs = ["band-power\nreward", "two-channel\nreward"]
    cur = [d["dose_high"], d["dose_low"]]
    bars = ax[0].bar(labs, cur, color=["0.35", "0.75"], width=0.55)
    ax[0].bar_label(bars, fmt="%.2f", fontsize=8)
    ax[0].set_ylabel("mean dose (norm. current)")
    ax[0].set_title("(a) settled dose", loc="left", fontsize=9)
    ax[0].set_ylim(0, 0.85)

    life = [d["life_fraction"], 1.0]
    bars = ax[1].bar(labs, life, color=["0.35", "0.75"], width=0.55)
    ax[1].bar_label(bars, fmt="%.2f", fontsize=8)
    ax[1].set_ylabel("battery life (relative)")
    ax[1].set_title("(b) battery life, charge-limited", loc="left", fontsize=9)
    ax[1].set_ylim(0, 1.15)
    ax[1].text(0, 0.30, f"−{100*d['life_shortfall']:.0f}%", ha="center",
               fontsize=10, color="white")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIG, f"Fig{num}_charge.{ext}"), bbox_inches="tight")
    plt.close(fig)


def fig3(num):
    pc = json.load(open(os.path.join(ROOT, "results", "patient_curves.json")))
    keys = list(pc)
    sl = np.array([pc[k]["models"]["linear"]["slope"] for k in keys])
    rng = np.array([pc[k]["r_hg"] for k in keys])
    order = np.argsort(sl)
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.8), dpi=300)
    x = np.arange(len(sl))
    ax[0].bar(x, sl[order], color="0.3", width=0.7)
    ax[0].axhline(np.median(sl), color="crimson", ls="--", lw=1.0)
    ax[0].text(len(sl)-1, np.median(sl) + 0.012, f"median {np.median(sl):+.3f}",
               color="crimson", fontsize=7.5, ha="right")
    ax[0].set_ylabel("gain (log band power per µV)")
    ax[0].set_xlabel("patient-session (23)")
    ax[0].set_title("(a) measured readout gain", loc="left", fontsize=9)
    ax[1].bar(x, rng[order], color="0.7", width=0.7)
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].text(len(rng)-1, 0.09, f"median {np.median(rng):+.3f}", fontsize=7.5, ha="right")
    ax[1].set_ylabel("r(force, high-gamma)")
    ax[1].set_xlabel("patient-session (sorted as left)")
    ax[1].set_title("(b) artifact control", loc="left", fontsize=9)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIG, f"Fig{num}_humangain.{ext}"), bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    fig1(1); fig2(2); fig3(3)
    print("figures written to", FIG)
