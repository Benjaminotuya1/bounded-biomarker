"""Do the paper's two facts survive a different model?

For each model the same procedure is applied: sweep 26 doses with 3 seeds,
estimate band and broadband power with the paper's exact spectral settings,
find the first dose whose beta reading sits at the noise floor, and compare
that dose with full dose. Two numbers are reported for the pair:

    d_beta    difference in beta power   (should be ~0 if the pair is tied)
    d_bb      difference in broadband    (how much tissue state still changes)
    ratio     d_bb / d_beta

The reference model is imported from pipeline.py, so its row must reproduce
the paper bit for bit; if it does not, the comparison is void.
"""
import importlib.util
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

spec = importlib.util.spec_from_file_location("pipe", os.path.join(HERE, "pipeline.py"))
pipe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipe)          # runs the paper's pipeline, as published

DT, TAU, FS = pipe.DT, pipe.TAU, pipe.FS
A, SEEDS = pipe.A, pipe.SEEDS
T_END, BURN = pipe.T_END, pipe.BURN
K = pipe.K_SHUNT


def sig(x):
    return 1.0 / (1.0 + np.exp(-4.0 * (x - 0.5)))


def sim_additive(a, seed=0):
    n, dn = int(T_END / DT), int(40e-3 / DT)
    E, I = np.zeros(n), np.zeros(n)
    rng = np.random.default_rng(seed)
    E[:dn] = 0.1 + 1e-4 * rng.standard_normal(dn)
    I[0] = 0.1
    amp = 3.2 * a
    for k in range(dn, n):
        inp = 6.0 * E[k - dn] - 4.0 * I[k - 1] + 0.3 + amp
        E[k] = E[k - 1] + DT / TAU * (-E[k - 1] + (1 - E[k - 1]) * sig(inp))
        I[k] = I[k - 1] + DT / TAU * (-I[k - 1]
                                      + (1 - I[k - 1]) * sig(6.0 * E[k - 1] - 2.0 * I[k - 1]))
    return E[int(BURN / DT):]


def sim_landau(a, seed=0):
    n = int(T_END / DT)
    rng = np.random.default_rng(seed)
    mu, g, w0, c = 1.0, 2.4, 2 * np.pi * 23.0, 2 * np.pi * 27.0
    z = 0.05 + 0.05j
    nn = 3e-3
    tr = np.empty(n, dtype=complex)
    for k in range(n):
        lin = (mu - g * a) + 1j * (w0 + c * a)
        z = z + DT * (-(abs(z) ** 2) * z + lin * z
                      + nn * (rng.standard_normal() + 1j * rng.standard_normal()))
        tr[k] = z
    return 1.0 + 0.5 * np.real(tr[int(BURN / DT):])


def sim_piecewise(a, seed=0):
    """Threshold-linear activation, 30 ms delay, shunting stimulation."""
    n, dn = int(T_END / DT), int(30e-3 / DT)
    E, I = np.zeros(n), np.zeros(n)
    rng = np.random.default_rng(seed)
    E[:dn] = 0.15 + 1e-4 * rng.standard_normal(dn)
    I[0] = 0.1
    gl = 1.0 + K * a

    def piece(x):
        return np.clip((x - 0.35) / 0.25, 0, 1)

    for k in range(dn, n):
        inp = 8.0 * E[k - dn] - 5.0 * I[k - 1] + 0.55
        E[k] = E[k - 1] + DT / TAU * (-gl * E[k - 1] + (1 - E[k - 1]) * piece(inp))
        I[k] = I[k - 1] + DT / TAU * (-gl * I[k - 1]
                                      + (1 - I[k - 1]) * piece(5.5 * E[k - 1] - 2.0 * I[k - 1]))
    return E[int(BURN / DT):]


MODELS = {
    "shunt_rate": (pipe.simulate, "delay-coupled rate network, shunting stimulation (the paper)"),
    "additive": (sim_additive, "same network, stimulation as additive current"),
    "piecewise": (sim_piecewise, "threshold-linear activation, 30 ms delay"),
    "landau": (sim_landau, "Stuart-Landau normal form, Hopf onset at a = 0.417"),
}


def measure(fn):
    raw = {(float(a), s): fn(K * a, seed=s) for a in A for s in range(SEEDS)}
    n_len = len(raw[(0.0, 0)])
    b0, t0 = pipe.powers(*pipe.spectrum(raw[(0.0, 0)]))
    sd0 = raw[(0.0, 0)].std()

    pn = pipe.pink(n_len, np.random.default_rng(12345))
    bn_unit, _ = pipe.powers(*pipe.spectrum(pn))
    noise_sd = float(np.sqrt(pipe.NOISE_FRAC * b0 / bn_unit))

    grid = []
    for a in A:
        bb, tt, ss, pk = [], [], [], []
        for s in range(SEEDS):
            E = raw[(float(a), s)]
            noise = pipe.pink(len(E), np.random.default_rng(900 + s)) * noise_sd
            f, p = pipe.spectrum(E + noise)
            b_obs, t_obs = pipe.powers(f, p)
            bb.append(b_obs); tt.append(t_obs)
            # the paper's health variable is the standard deviation of the clean
            # model output, not the total spectral power (pipeline.py, sd_norm)
            ss.append(E.std())
            f2, p2 = pipe.spectrum(E)
            m = (f2 >= 2) & (f2 <= 100)
            pk.append(f2[m][np.argmax(p2[m])])
        grid.append(dict(a=float(a), beta=float(np.mean(bb) / b0),
                         bb=float(np.mean(ss) / sd0), peak=float(np.mean(pk))))

    beta = np.array([g["beta"] for g in grid])
    bbv = np.array([g["bb"] for g in grid])
    floor = 0.03                       # 3% of baseline, the paper's criterion

    cand = np.where(beta <= 1.15 * floor)[0]
    i_f = int(cand[0]) if len(cand) else len(beta) - 1
    for i in range(i_f, len(beta) - 1):          # require it to stay flat
        if beta[i + 1] > 1.15 * floor:
            i_f = i + 1
    i_f = min(i_f, len(beta) - 2)
    while beta[i_f] > 1.15 * floor and i_f < len(beta) - 2:
        i_f += 1

    d_beta = abs(beta[-1] - beta[i_f])
    d_bb = abs(bbv[i_f] - bbv[-1])
    return dict(grid=grid, a_pair=[float(A[i_f]), 1.0],
                beta_pair=[float(beta[i_f]), float(beta[-1])],
                bb_pair=[float(bbv[i_f]), float(bbv[-1])],
                d_beta=float(d_beta), d_bb=float(d_bb),
                ratio=float(d_bb / max(d_beta, 1e-12)),
                peak_pair=[float(grid[i_f]["peak"]), float(grid[-1]["peak"])])


def main():
    out = {}
    for name, (fn, note) in MODELS.items():
        r = measure(fn)
        r["note"] = note
        out[name] = r
        print(f"{name:11s} pair a={r['a_pair'][0]:.2f}/{r['a_pair'][1]:.2f}  "
              f"beta {r['beta_pair'][0]:.3f}->{r['beta_pair'][1]:.3f}  "
              f"bb {r['bb_pair'][0]:.3f}->{r['bb_pair'][1]:.3f}  "
              f"ratio {r['ratio']:.0f}  peak {r['peak_pair'][0]:.0f}->{r['peak_pair'][1]:.0f} Hz")
    json.dump(out, open(os.path.join(HERE, "..", "results", "variants.json"), "w"), indent=2)
    print("saved results/variants.json")


if __name__ == "__main__":
    main()
