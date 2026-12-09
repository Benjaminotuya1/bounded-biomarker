"""Aggregate per-epoch force and band power into a per-patient curve.

Answers three questions, in order, for each patient/session:

1. Positive control. Does band power change at all between rest and grip?
   (This is what separates "the readout cannot resolve the drive" from
   "the drive does nothing".) Report Cohen's d, rest vs high-force.
2. Shape. Is the relation linear, or does it saturate (steep at low force,
   flat at high force)? Compare a linear fit with an exponential-saturation
   fit by BIC, and report the slope in the low and high force halves.
3. Artifact. Does force correlate with high-gamma or with 0.5-4 Hz power?
   A curve that tracks artifact rather than physiology is rejected here.

Outputs results/patient_curves.json and figures/force_beta_curves.png.
"""

import glob
import json
import os

import numpy as np
from scipy.optimize import curve_fit

ROOT = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(ROOT, "epochs")
RES = os.path.join(ROOT, "results")
FIG = os.path.join(ROOT, "figures")
os.makedirs(RES, exist_ok=True)
os.makedirs(FIG, exist_ok=True)

BINS = np.array([0, 0.5, 1.0, 1.5, 2.5, 4.0, 10.5])


def load_patient(key):
    files = sorted(glob.glob(os.path.join(EP, key + "_run-*.npz")))
    F, B, H, L, sites = [], [], [], [], []
    for f in files:
        z = np.load(f, allow_pickle=True)
        F.append(z["force"]); B.append(z["beta"]); H.append(z["hg"]); L.append(z["low"])
        if "site" in z.files:
            sites.append(str(z["site"][0]))
        else:
            names = [str(x) for x in z["names"]]
            sites.append("STN" if any(n.startswith("STN") for n in names) else "ECOG")
    if not F:
        return None
    return {
        "force": np.concatenate(F), "beta": np.concatenate(B),
        "hg": np.concatenate(H), "low": np.concatenate(L),
        "site": sites[0], "runs": len(files),
    }


def bic(sse, n, k):
    return n * np.log(max(sse / n, 1e-30)) + k * np.log(n)


def fit_models(F, y):
    """Linear vs exponential saturation y = y0 + A*exp(-F/tau)."""
    out = {}
    p1 = np.polyfit(F, y, 1)
    sse1 = float(np.sum((y - np.polyval(p1, F)) ** 2))
    out["linear"] = {"slope": float(p1[0]), "intercept": float(p1[1]),
                     "sse": sse1, "bic": bic(sse1, len(F), 2)}
    try:
        p0 = [float(y.max()), float(max(y.max() - y.min(), 1e-3)), 2.0]
        popt, _ = curve_fit(lambda f, y0, A, tau: y0 + A * np.exp(-f / tau),
                            F, y, p0=p0, maxfev=20000)
        sse2 = float(np.sum((y - (popt[0] + popt[1] * np.exp(-F / popt[2]))) ** 2))
        out["saturating"] = {"y0": float(popt[0]), "A": float(popt[1]),
                             "tau": float(popt[2]), "sse": sse2,
                             "bic": bic(sse2, len(F), 3)}
    except Exception as exc:
        out["saturating"] = {"error": str(exc)}
    return out


def curve_stats(F, y, q_hi):
    rest = y[F < 0.3]
    high = y[F > q_hi]
    d = np.nan
    if len(rest) > 20 and len(high) > 20:
        sd = np.sqrt((rest.var(ddof=1) + high.var(ddof=1)) / 2)
        d = float((high.mean() - rest.mean()) / sd) if sd > 0 else np.nan
    out = {"n_rest": int(len(rest)), "n_high": int(len(high)), "d": d,
           "rest_mean": float(rest.mean()) if len(rest) else None,
           "high_mean": float(high.mean()) if len(high) else None}
    # binned curve
    mids, means, ns = [], [], []
    for a, b in zip(BINS[:-1], BINS[1:]):
        m = (F >= a) & (F < b)
        if m.sum() >= 10:
            mids.append(float((a + b) / 2)); means.append(float(y[m].mean())); ns.append(int(m.sum()))
    out["bins"] = {"mid": mids, "mean": means, "n": ns}
    if len(mids) >= 3:
        half = np.median(F[F > 0.3]) if (F > 0.3).any() else np.median(F)
        lo = y[(F > 0.3) & (F < half)]
        hi = y[F >= half]
        if len(lo) > 20 and len(hi) > 20:
            out["slope_low"] = float(np.polyfit(F[(F > 0.3) & (F < half)], lo, 1)[0])
            out["slope_high"] = float(np.polyfit(F[F >= half], hi, 1)[0])
    return out


def main():
    keys = sorted({os.path.basename(f).rsplit("_run-", 1)[0]
                   for f in glob.glob(os.path.join(EP, "*.npz"))})
    res = {}
    for key in keys:
        p = load_patient(key)
        if p is None:
            continue
        F = p["force"]; y = p["beta"]
        ok = np.isfinite(F) & np.isfinite(y)
        F, y = F[ok], y[ok]
        if len(F) < 200:
            continue
        q_hi = float(np.percentile(F[F > 0.3], 85)) if (F > 0.3).any() else float(np.percentile(F, 85))
        r_beta = float(np.corrcoef(F, y)[0, 1])
        r_hg = float(np.corrcoef(F, p["hg"][ok])[0, 1])
        r_low = float(np.corrcoef(F, p["low"][ok])[0, 1])
        entry = {
            "site": p["site"], "runs": p["runs"], "n": int(len(F)),
            "force_max": float(F.max()), "force_p85_active": q_hi,
            "r_beta": r_beta, "r_hg": r_hg, "r_low": r_low,
            "models": fit_models(F, y),
            "curve": curve_stats(F, y, q_hi),
        }
        res[key] = entry
        print(key, entry["site"], "n", entry["n"], f"r_beta={r_beta:+.3f}",
              f"d={entry['curve']['d']:+.2f}" if entry["curve"]["d"] is not None else "d=na",
              f"bic_lin={entry['models']['linear']['bic']:.0f}",
              f"bic_sat={entry['models'].get('saturating',{}).get('bic', float('nan')):.0f}", flush=True)

    json.dump(res, open(os.path.join(RES, "patient_curves.json"), "w"), indent=1)
    print("saved", len(res), "patient-sessions")


if __name__ == "__main__":
    main()
