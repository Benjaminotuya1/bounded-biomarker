"""All numbers for Paper 3, computed from existing results.

Three quantities, each traceable to a file:

1. Dose resolution of a band-power readout, R(a) = sigma_beta / |dBeta/da|,
   from the Paper 1 dose-response curve. Blind interval = where R exceeds a
   stated fraction of the full dose range.
2. Charge and battery consequence of the controller's dose error, from the
   Paper 1 policy results and a 130 Hz, 60 us pulse train.
3. Measured readout gain in 16 patients, from results/patient_curves.json.

Output: results/p3_numbers.json (single source of truth for the manuscript).
"""

import json
import os

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
_p1 = None
for _c in (os.path.join(ROOT, "results", "results.json"),
           os.path.join(os.path.dirname(ROOT), "results", "results.json"),
           os.path.join(os.path.dirname(ROOT), "01_Bounded_Biomarker", "results", "results.json")):
    if os.path.exists(_c):
        _p1 = _c
        break
P1 = _p1
OUT = os.path.join(ROOT, "results")
os.makedirs(OUT, exist_ok=True)

RES_TOL = 0.05          # dose resolution threshold, as a fraction of the dose range
HZ = 130.0
PULSE_US = 60.0


def load_curve():
    r = json.load(open(P1))
    dr = r["dose_response"]
    a = np.array([d["a"] for d in dr])
    b = np.array([d["beta_norm"] for d in dr])
    h = np.array([d["broadband_norm"] for d in dr])
    sigma = float(dr[0]["beta_sd"])
    return r, a, b, h, sigma


def resolution(a, b, sigma):
    """Smallest dose change that moves band power by at least one noise SD.

    Measured directly on the curve rather than from its derivative: for each
    dose, search the smallest step in either direction that produces a change
    the sensor could see. Capped at the full range, which is what a blind
    readout returns.
    """
    steps = np.arange(0.005, 1.0, 0.005)
    R = np.full(len(a), 1.0)
    for i, ai in enumerate(a):
        best = 1.0
        for s in steps:
            up = ai + s
            dn = ai - s
            moved = False
            if up <= a[-1]:
                moved |= abs(np.interp(up, a, b) - b[i]) >= sigma
            if dn >= a[0]:
                moved |= abs(np.interp(dn, a, b) - b[i]) >= sigma
            if moved:
                best = float(s)
                break
        R[i] = best
    return R


def main():
    r, a, b, h, sigma = load_curve()
    R = resolution(a, b, sigma)

    # blind interval: contiguous span where the readout cannot resolve RES_TOL
    blind = R > RES_TOL
    idx = np.where(blind)[0]
    a_blind_start = float(a[idx[0]]) if idx.size else float("nan")
    a_blind_end = float(a[idx[-1]]) if idx.size else float("nan")
    blind_frac = float(blind.sum()) / len(a)

    # where the curve is flat to within the noise over a 0.05 step
    flat = np.zeros(len(a), bool)
    for i in range(len(a) - 5):
        if abs(b[i + 5] - b[i]) < sigma:
            flat[i:i + 6] = True
    a_flat_start = float(a[np.where(flat)[0][0]]) if flat.any() else float("nan")
    flat_frac = float(flat.sum()) / len(a)

    # charge arithmetic
    d_hi = float(r["policies"]["beta"]["mean_dose_boltzmann"])
    d_lo = float(r["policies"]["constrained"]["mean_dose_boltzmann"])
    i_hi = d_hi
    i_lo = d_lo
    q_per_hour_hi = HZ * 3600 * (i_hi * PULSE_US * 1e-6) * 1e3   # mA*h
    q_per_hour_lo = HZ * 3600 * (i_lo * PULSE_US * 1e-6) * 1e3
    current_ratio = i_hi / i_lo
    life_ratio = 1.0 / current_ratio

    # measured gain in patients
    pc = json.load(open(os.path.join(ROOT, "results", "patient_curves.json")))
    slopes = np.array([v["models"]["linear"]["slope"] for v in pc.values()])
    slopes = slopes[np.isfinite(slopes)]
    rbeta = np.array([v["r_beta"] for v in pc.values()])
    rhg = np.array([v["r_hg"] for v in pc.values()])
    # within-session spread of log beta at rest, as a noise proxy
    gaps = []
    for v in pc.values():
        if v["curve"]["rest_mean"] is not None and v["curve"]["n_rest"] > 50:
            gaps.append(abs(v["curve"]["high_mean"] - v["curve"]["rest_mean"]))
    gaps = np.array(gaps)

    out = {
        "sigma_beta": sigma,
        "a_floor": float(r["summary"]["a_hits_noise_floor"]),
        "beta_floor": float(r["summary"]["floor_beta"]),
        "res_tol": RES_TOL,
        "blind_start": a_blind_start,
        "blind_end": a_blind_end,
        "blind_fraction": blind_frac,
        "flat_start": a_flat_start,
        "flat_fraction": flat_frac,
        "resolution_at_low_dose": float(np.interp(0.20, a, R)),
        "resolution_at_floor": float(np.interp(0.40, a, R)),
        "resolution_at_high": float(np.interp(0.80, a, R)),
        "lambda": float(r["summary"]["lambda_used"]),
        "dose_high": d_hi,
        "dose_low": d_lo,
        "dose_excess": d_hi - d_lo,
        "dose_excess_frac": (d_hi - d_lo) / d_lo,
        "charge_per_hour_high": q_per_hour_hi,
        "charge_per_hour_low": q_per_hour_lo,
        "charge_excess_frac": (q_per_hour_hi - q_per_hour_lo) / q_per_hour_lo,
        "life_fraction": life_ratio,
        "life_shortfall": 1.0 - life_ratio,
        "current_ratio": current_ratio,
        "hz": HZ,
        "pulse_us": PULSE_US,
        "n_sessions": int(len(pc)),
        "gain_median": float(np.median(slopes)),
        "gain_iqr": [float(np.percentile(slopes, 25)), float(np.percentile(slopes, 75))],
        "r_median": float(np.median(rbeta)),
        "r_hg_median": float(np.median(rhg)),
        "rest_high_gap_median": float(np.median(gaps)),
        "readout_resolution_n": float(abs(np.median(gaps) / np.median(slopes))) if np.median(slopes) else float("nan"),
    }
    json.dump(out, open(os.path.join(OUT, "p3_numbers.json"), "w"), indent=1)
    for k, v in out.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()

