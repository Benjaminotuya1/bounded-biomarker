"""Second plant: does the blind interval survive a different model family?

The first plant is a delay-coupled rate network with shunting stimulation. The
second is the Stuart-Landau normal form, whose Hopf onset under stimulation sits
at a = 0.417 (recorded in the companion variants file). Amplitude squared falls
linearly to that onset and is zero beyond it.

Both curves are put on the same normalisation (peak 1.0257, floor 0.030) so that
only the shape differs, then the same resolution index and the same noise level
are applied.
"""

import json
import os

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
NUM = json.load(open(os.path.join(ROOT, "results", "p3_numbers.json")))
_var = None
for _c in (os.path.join(os.path.dirname(ROOT), "results", "variants.json"),
           os.path.join(os.path.dirname(ROOT), "01_Bounded_Biomarker", "results", "variants.json")):
    if os.path.exists(_c):
        _var = _c
        break
VAR = json.load(open(_var))

A_STAR = 0.417
PEAK, FLOOR, SIG, TOL = 1.0257, NUM["beta_floor"], NUM["sigma_beta"], NUM["res_tol"]
grid = np.linspace(0, 1, 201)


def beta_landau(a):
    amp2 = np.clip(1.0 - a / A_STAR, 0.0, None)
    return FLOOR + (PEAK - FLOOR) * amp2


def beta_shunt(a):
    # the paper's curve, reconstructed from its own dose-response file
    res = json.load(open(os.path.join(
        os.path.dirname(ROOT), "01_Bounded_Biomarker", "results", "results.json")))
    aa = np.array([r["a"] for r in res["dose_response"]])
    bb = np.array([r["beta_norm"] for r in res["dose_response"]])
    return np.interp(a, aa, bb)


def resolution(curve, a):
    """Smallest d in [0.005, 1] that moves the curve by >= sigma, else full range."""
    for d in np.arange(0.005, 1.0005, 0.005):
        lo = curve(np.array([a - d]))[0]
        hi = curve(np.array([a + d]))[0]
        if max(abs(lo - curve(np.array([a]))[0]), abs(hi - curve(np.array([a]))[0])) >= SIG:
            return float(d)
    return 1.0


out = {}
for name, curve in (("landau", beta_landau),):
    vals = np.array([resolution(curve, a) for a in grid])
    blind = grid[vals >= TOL]
    start = float(blind.min()) if blind.size else 1.0
    out[name] = {
        "blind_start": start,
        "blind_fraction": float(1.0 - start),
        "resolution_at_020": resolution(curve, 0.20),
        "resolution_at_floor": resolution(curve, 0.40),
        "resolution_at_080": resolution(curve, 0.80),
        "beta_at_020": float(curve(np.array([0.20]))[0]),
        "beta_at_050": float(curve(np.array([0.50]))[0]),
    }

out["shunt_reference"] = {
    "blind_start": NUM["blind_start"],
    "blind_fraction": NUM["blind_fraction"],
    "resolution_at_020": NUM["resolution_at_low_dose"],
    "resolution_at_080": NUM["resolution_at_high"],
}
gap = abs(out["shunt_reference"]["blind_fraction"] - out["landau"]["blind_fraction"])
both = (min(out["shunt_reference"]["blind_start"], out["landau"]["blind_start"]),
        max(out["shunt_reference"]["blind_start"], out["landau"]["blind_start"]))
out["summary"] = {
    "a_star": A_STAR,
    "blind_start_range": [float(both[0]), float(both[1])],
    "fraction_gap": float(gap),
    "both_blind_beyond": float(both[1]),
}
json.dump(out, open(os.path.join(ROOT, "results", "p3_second_plant.json"), "w"), indent=2)
print(json.dumps(out, indent=2))
