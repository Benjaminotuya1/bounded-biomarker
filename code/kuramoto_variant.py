"""Second model, family two: a Kuramoto population rather than a rate model.

200 phase oscillators with a spread of natural frequencies near 20 Hz, global
coupling, and stimulation modelled as phase noise (desynchronisation) whose
strength rises with dose. Everything else follows the paper: 26 doses, 3 seeds,
6 s, Welch 8192 at fs = 10 kHz, beta 15-30 Hz, health = standard deviation of
the measured signal, normalised to the zero-dose value.

The question is whether band power hits a floor while the health signal keeps
falling, as it does in the paper's rate model.
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, HERE)
import pipeline as pipe                      # spectral settings only

FS = 10000.0
DT = 1.0 / FS
T = 4.0
N = 200
A = np.linspace(0.0, 1.0, 26)
SEEDS = 3
NOISE_FRAC = 0.03


def simulate(a, seed):
    rng = np.random.default_rng(seed)
    n = int(T * FS)
    omega = 2 * np.pi * rng.normal(22.0, 2.5, N)          # rad/s
    theta = rng.uniform(0, 2 * np.pi, N)
    K = 2 * np.pi * 12.0                                   # coupling, rad/s
    # stimulation: stronger phase diffusion, i.e. weaker mutual entrainment
    sigma = 2 * np.pi * (2.0 + 30.0 * a)                   # rad / sqrt(s)
    out = np.empty(n)
    sqrt_dt = np.sqrt(DT)
    for t in range(n):
        z = np.exp(1j * theta)
        mean = z.mean()
        drift = omega + K * np.abs(mean) * np.sin(np.angle(mean) - theta)
        theta = theta + drift * DT + sigma * sqrt_dt * rng.normal(0, 1, N)
        out[t] = np.real(mean)
    return out - out.mean()


def measure(fn):
    raw = {(float(a), s): fn(a, s) for a in A for s in range(SEEDS)}
    b0, _ = pipe.powers(*pipe.spectrum(raw[(0.0, 0)]))
    sd0 = raw[(0.0, 0)].std()
    pn = pipe.pink(len(raw[(0.0, 0)]), np.random.default_rng(12345))
    bn, _ = pipe.powers(*pipe.spectrum(pn))
    noise_sd = float(np.sqrt(NOISE_FRAC * b0 / bn))

    grid = []
    for a in A:
        bb, ss = [], []
        for s in range(SEEDS):
            E = raw[(float(a), s)]
            noise = pipe.pink(len(E), np.random.default_rng(900 + s)) * noise_sd
            b_obs, _ = pipe.powers(*pipe.spectrum(E + noise))
            bb.append(b_obs)
            ss.append(E.std())
        grid.append(dict(a=float(a), beta=float(np.mean(bb) / b0),
                         bb=float(np.mean(ss) / sd0)))
    beta = np.array([g["beta"] for g in grid])
    bbv = np.array([g["bb"] for g in grid])
    floor = NOISE_FRAC
    i_f = int(np.argmax(beta <= 1.15 * floor)) if np.any(beta <= 1.15 * floor) else len(beta) - 1
    return dict(grid=grid, a_pair=[float(A[i_f]), float(A[-1])],
                beta_pair=[float(beta[i_f]), float(beta[-1])],
                bb_pair=[float(bbv[i_f]), float(bbv[-1]),
                         ], ratio=float(abs(bbv[i_f] - bbv[-1]) / max(abs(beta[i_f] - beta[-1]), 1e-12)))


if __name__ == "__main__":
    r = measure(simulate)
    print(f"kuramoto  a={r['a_pair'][0]:.2f}/{r['a_pair'][1]:.2f}  "
          f"beta {r['beta_pair'][0]:.3f}->{r['beta_pair'][1]:.3f}  "
          f"bb {r['bb_pair'][0]:.3f}->{r['bb_pair'][1]:.3f}  ratio {r['ratio']:.0f}")
    json.dump(r, open(os.path.join(HERE, "..", "results", "kuramoto.json"), "w"), indent=2)
