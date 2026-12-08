"""
Paper 1 primary pipeline.

Model: two-population excitatory/inhibitory rate network with a delayed
self-excitatory loop, generating a 23 Hz rhythm. High-frequency stimulation acts
as an intensity-dependent shunting conductance on both populations.

Two output variables are tracked:
    beta      band-limited power, 15-30 Hz        <- the biomarker used as reward
    broadband total power, 2-60 Hz (= variance)   <- whether activity survives

The paper's claim is that the first variable saturates while the second does not,
so a reward built on the first cannot distinguish therapeutic desynchronisation
from terminal suppression.

All numbers in the manuscript are produced here.
"""
import json
import os
import numpy as np
from scipy.signal import welch
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "results")
os.makedirs(OUT, exist_ok=True)

DT, TAU, DELTA = 1e-4, 10e-3, 40e-3
W_EE, W_EI, W_IE, W_II = 6.0, 4.0, 6.0, 2.0
THETA, KSIG, P0 = 0.5, 4.0, 0.3
FS = 1.0 / DT
K_SHUNT = 1.2                 # stimulation intensity a maps to shunt s = K*a
BETA_LO, BETA_HI = 15.0, 30.0
TOT_LO, TOT_HI = 2.0, 60.0
T_END, BURN = 6.0, 1.0
NOISE_FRAC = 0.03             # amplifier noise floor as a fraction of baseline beta


def sig(x):
    return 1.0 / (1.0 + np.exp(-KSIG * (x - THETA)))


def simulate(s_leak, t_end=T_END, seed=0):
    n = int(t_end / DT)
    dn = int(DELTA / DT)
    E = np.zeros(n); I = np.zeros(n)
    rng = np.random.default_rng(seed)
    E[:dn] = 0.1 + 1e-4 * rng.standard_normal(dn)
    I[0] = 0.1
    gl = 1.0 + s_leak
    for k in range(dn, n):
        inp = W_EE * E[k - dn] - W_EI * I[k - 1] + P0
        E[k] = E[k - 1] + DT / TAU * (-gl * E[k - 1] + (1 - E[k - 1]) * sig(inp))
        I[k] = I[k - 1] + DT / TAU * (-gl * I[k - 1]
                                      + (1 - I[k - 1]) * sig(W_IE * E[k - 1] - W_II * I[k - 1]))
    return E[int(BURN / DT):]


def pink(n, rng):
    w = rng.standard_normal(n)
    f = np.fft.rfftfreq(n)
    f[0] = f[1]
    x = np.fft.irfft(np.fft.rfft(w) / np.sqrt(f), n)
    return x / x.std()


def spectrum(x):
    f, p = welch(x, fs=FS, nperseg=8192, noverlap=4096)
    return f, p


def powers(f, p):
    mb = (f >= BETA_LO) & (f <= BETA_HI)
    mt = (f >= TOT_LO) & (f <= TOT_HI)
    return p[mb].sum(), p[mt].sum()


# --------------------------------------------------------------- amplitude grid
A = np.round(np.arange(0.0, 1.0001, 0.04), 3)
SEEDS = 3
n_len = None
RAW = {}

for a in A:
    for s in range(SEEDS):
        E = simulate(K_SHUNT * a, seed=s)
        RAW[(float(a), s)] = E
        n_len = len(E)

E0 = RAW[(0.0, 0)]
b0, t0 = powers(*spectrum(E0))
sd0 = E0.std()

rng = np.random.default_rng(12345)
pn = pink(n_len, rng)
bn_unit, _ = powers(*spectrum(pn))
NOISE_SD = float(np.sqrt(NOISE_FRAC * b0 / bn_unit))

def _peak_hz(E):
    f, p = spectrum(E)
    m = (f >= 2) & (f <= 100)
    return f[m][np.argmax(p[m])]


rows = []
for a in A:
    bb, tt, ss, mm = [], [], [], []
    for s in range(SEEDS):
        E = RAW[(float(a), s)]
        noise = pink(len(E), np.random.default_rng(900 + s)) * NOISE_SD
        b_obs, t_obs = powers(*spectrum(E + noise))
        bb.append(b_obs); tt.append(t_obs)
        ss.append(E.std()); mm.append(E.mean())
    rows.append(dict(a=float(a), s=float(K_SHUNT * a),
                     beta_norm=float(np.mean(bb) / b0),
                     beta_sd=float(np.std(bb) / b0),
                     broadband_norm=float(np.mean(tt) / t0),
                     sd_norm=float(np.mean(ss) / sd0),
                     output=float(np.mean(mm)),
                     output_norm=float(np.mean(mm) / E0.mean()),
                     peak_hz=float(_peak_hz(RAW[(float(a), 0)]))))


beta_norm = np.array([r["beta_norm"] for r in rows])
sd_norm = np.array([r["sd_norm"] for r in rows])
out_norm = np.array([r["output_norm"] for r in rows])

floor = NOISE_FRAC
a_hits_floor = float(A[np.argmax(beta_norm <= floor * 1.10)])

# amplitude at which the clean oscillation itself is gone
clean_floor = None
for i, a in enumerate(A):
    cb, _ = powers(*spectrum(RAW[(float(a), 0)]))
    if cb / b0 < 0.05:
        clean_floor = float(a)
        break

# --------------------------------------------- equal-biomarker, unequal state
idx_t = int(np.argmax(beta_norm <= floor * 1.10))
idx_o = int(len(A) - 1)
pair = []
for tag, idx in (("relocated", idx_t), ("suppressed", idx_o)):
    E = RAW[(float(A[idx]), 0)]
    noise = pink(len(E), np.random.default_rng(4242)) * NOISE_SD
    b_obs, t_obs = powers(*spectrum(E + noise))
    pair.append(dict(tag=tag, a=float(A[idx]), s=float(K_SHUNT * A[idx]),
                     beta_norm=float(b_obs / b0),
                     broadband_norm=float(t_obs / t0),
                     sd_norm=float(E.std() / sd0),
                     output_norm=float(E.mean() / E0.mean())))

d_beta = abs(pair[0]["beta_norm"] - pair[1]["beta_norm"])
d_broad = abs(pair[0]["sd_norm"] - pair[1]["sd_norm"])

# --------------------------------------------------------- separability (AUC)
N_REP = 80
SAMP = {"beta": ([], []), "broadband": ([], [])}
for rep in range(N_REP):
    for cls, idx in ((0, idx_t), (1, idx_o)):
        E = simulate(K_SHUNT * A[idx], seed=300 + rep, t_end=4.0)
        noise = pink(len(E), np.random.default_rng(6000 + rep)) * NOISE_SD
        b_obs, t_obs = powers(*spectrum(E + noise))
        SAMP["beta"][cls].append(b_obs)
        SAMP["broadband"][cls].append(t_obs)

auc = {}
for m in SAMP:
    y = np.array([0] * N_REP + [1] * N_REP)
    x = np.array(SAMP[m][0] + SAMP[m][1])
    raw = float(roc_auc_score(y, x))
    auc[m] = dict(raw=raw, separable=float(max(raw, 1 - raw)),
                  direction="higher in relocated" if raw < 0.5 else "higher in suppressed")

# ------------------------------------------------------------ reward geometry
r1 = -beta_norm
amax1 = float(r1.max())
tol = 0.01
flat_set = A[r1 >= amax1 - tol]
flat_fraction = float(len(flat_set) / len(A))
flat_sd_span = float(np.max(sd_norm[r1 >= amax1 - tol]) - np.min(sd_norm[r1 >= amax1 - tol]))

LAMBDA = 0.60
r2 = -beta_norm + LAMBDA * sd_norm
amax2 = float(r2.max())
best2 = A[r2 >= amax2 - 1e-9]
interior = bool(len(best2) <= 3 and best2.min() < A.max() * 0.95)

# --------------------------------------------------------------- RL experiment
N_STATE, N_ACT = 8, 20
ACT = np.linspace(0.0, 1.0, N_ACT)
GAMMA = np.linspace(0.60, 1.40, N_STATE)     # inter-subject gain variability
A_grid, B_grid = A, beta_norm


def curve(gain):
    seff = K_SHUNT * ACT * gain
    s_grid = K_SHUNT * A
    b = np.interp(seff, s_grid, beta_norm)
    sd = np.interp(seff, s_grid, sd_norm)
    o = np.interp(seff, s_grid, out_norm)
    return b, sd, o


DR = [curve(g) for g in GAMMA]
DR_NOM = curve(1.0)          # nominal patient, gain = 1


def reward(kind, k, j):
    b, sd, o = DR[k][0][j], DR[k][1][j], DR[k][2][j]
    if kind == "beta":
        return -b
    return -b + LAMBDA * sd


def q_learn(kind, episodes=6000, eps0=0.95, eps_min=0.02, seed=0):
    """Tabular Q-learning; Q initialised below the worst attainable reward so
    that unvisited arms are not mistaken for good ones."""
    rng = np.random.default_rng(seed)
    Q = np.full((N_STATE, N_ACT), -1.5)
    Na = np.zeros((N_STATE, N_ACT))
    for ep in range(episodes):
        eps = max(eps_min, eps0 * (1 - ep / episodes))
        st = rng.integers(N_STATE)
        ac = rng.integers(N_ACT) if rng.random() < eps else int(np.argmax(Q[st]))
        r = reward(kind, st, ac)
        Na[st, ac] += 1
        Q[st, ac] += (r - Q[st, ac]) / Na[st, ac]   # exact sample mean of the reward
    return Q, np.argmax(Q, axis=1)


TEMP = 0.02                 # Boltzmann temperature for the realised dose distribution
DESTRUCTIVE = 0.25          # sd_norm below this counts as deep suppression


def boltzmann(Q):
    Z = (Q / TEMP).max(axis=1, keepdims=True)
    W = np.exp((Q / TEMP) - Z)
    return W / W.sum(axis=1, keepdims=True)


def policy_stats(kind, seeds=8):
    pols, qs = [], []
    for sd in range(seeds):
        Q, pol = q_learn(kind, seed=sd)
        pols.append(pol); qs.append(Q)
    pols = np.array(pols)
    amps = ACT[pols]

    # tie structure of the reward landscape for the nominal patient
    b_nom, sd_nom, _ = DR_NOM
    vals = np.array([(-b_nom[j] if kind == "beta" else -b_nom[j] + LAMBDA * sd_nom[j])
                     for j in range(N_ACT)])
    vmax = vals.max()
    TIE_TOL = 5e-3
    n_tied = int((vals >= vmax - TIE_TOL).sum())

    # does the learned dose track the patient's requirement?
    from scipy.stats import spearmanr
    ideal = a_hits_floor / np.array(GAMMA)
    track = float(spearmanr(amps.mean(axis=0), ideal).statistic)
    frac_at_max = float(np.mean(amps >= ACT.max() - 1e-9))

    # realised dose distribution under a Boltzmann policy
    P = boltzmann(np.mean(qs, axis=0))          # (N_STATE, N_ACT)
    margin = P.mean(axis=0)                     # marginal over the action grid
    sd_by_act = np.array([np.mean([DR[k][1][j] for k in range(N_STATE)]) for j in range(N_ACT)])
    p_destructive = float(margin[sd_by_act < DESTRUCTIVE].sum())
    mean_dose = float((margin * ACT).sum())
    dose_entropy = float(-(margin[margin > 0] * np.log(margin[margin > 0])).sum())

    return dict(amps_mean=[float(x) for x in amps.mean(axis=0)],
                unique_actions=int(len(np.unique(pols))),
                state_spread=float(np.mean(amps.max(axis=1) - amps.min(axis=1))),
                mean_amp_greedy=float(amps.mean()),
                n_tied_optimal=n_tied,
                mean_dose_boltzmann=mean_dose,
                dose_entropy=dose_entropy,
                p_deep_suppression=p_destructive,
                tracking_corr=track,
                frac_at_max=frac_at_max,
                exp_dose=[float(x) for x in (P * ACT).sum(axis=1)],
                policy=pols[0].astype(int).tolist(),
                margin=[float(x) for x in margin])


pol = {"beta": policy_stats("beta"), "constrained": policy_stats("constrained")}


# ------------------------------------------------------------------- baselines
# Two non-learning controllers, to test whether the plateau is a property of the
# learner or of the objective. Both are given the same dose-response table.
def eval_constant(a_const):
    """One fixed dose for every patient."""
    b = np.array([float(np.interp(K_SHUNT * a_const * g, K_SHUNT * A, beta_norm))
                  for g in GAMMA])
    s = np.array([float(np.interp(K_SHUNT * a_const * g, K_SHUNT * A, sd_norm))
                  for g in GAMMA])
    return dict(name="fixed", mean_dose=float(a_const),
                sd_mean=float(s.mean()),
                p_deep=float(np.mean(s < DESTRUCTIVE)),
                p_undertreated=float(np.mean(b > 1.5 * floor)),
                frac_at_max=float(a_const >= ACT.max() - 1e-9),
                tracking_corr=None)


def pid_control(gain, target, kp=0.05, ki=0.0, kd=0.0, steps=300, noise_sd=0.010, seed=0):
    """Regulate the measured biomarker to `target` by feedback. The controller
    sees a noisy beta reading and nothing else, which is what a bedside
    closed-loop device sees. Integral action is frozen while the dose is
    saturated (anti-windup), the standard safeguard."""
    rng2 = np.random.default_rng(seed)
    a, integ, prev = 0.0, 0.0, 0.0
    for _ in range(steps):
        b_true = float(np.interp(K_SHUNT * a * gain, K_SHUNT * A, beta_norm))
        e = (b_true + rng2.normal(0, noise_sd)) - target
        if not ((a >= 1.0 and e > 0) or (a <= 0.0 and e < 0)):
            integ += e
        a = float(np.clip(a + kp * e + ki * integ + kd * (e - prev), 0.0, 1.0))
        prev = e
    return a


def eval_pid(target, label, seeds=8, kp=0.05, ki=0.0, kd=0.0):
    final, deep, under = [], [], []
    for k, g_ in enumerate(GAMMA):
        doses = [pid_control(g_, target, kp=kp, ki=ki, kd=kd,
                             seed=100 + s + 100 * k) for s in range(seeds)]
        a = float(np.mean(doses))
        final.append(a)
        s = float(np.interp(K_SHUNT * a * g_, K_SHUNT * A, sd_norm))
        b = float(np.interp(K_SHUNT * a * g_, K_SHUNT * A, beta_norm))
        deep.append(s < DESTRUCTIVE)
        under.append(b > 1.5 * floor)
    from scipy.stats import spearmanr
    ideal = a_hits_floor / GAMMA
    tr = float(spearmanr(final, ideal).statistic)
    return dict(name=label, mean_dose=float(np.mean(final)),
                sd_mean=float(np.mean([float(np.interp(K_SHUNT * a * g_, K_SHUNT * A, sd_norm))
                                       for a, g_ in zip(final, GAMMA)])),
                p_deep=float(np.mean(deep)), p_undertreated=float(np.mean(under)),
                frac_at_max=float(np.mean(np.array(final) >= ACT.max() - 1e-6)),
                tracking_corr=tr, per_state=[float(x) for x in final])


j_fix = int(np.argmin(np.abs(ACT - a_hits_floor)))
base = dict(
    fixed=eval_constant(float(ACT[j_fix])),
    proportional=eval_pid(float(floor), "proportional", kp=0.05, ki=0.0, kd=0.0),
    integral=eval_pid(float(floor), "integral", kp=0.02, ki=0.002, kd=0.0),
)
base["fixed"]["dose_name"] = "best fixed dose for the nominal patient"

# ------------------------------------------------------------ sensitivity checks
robust = []
for tol_v in (0.005, 0.01, 0.02, 0.05):
    r = -beta_norm
    n_flat = int((r >= r.max() - tol_v).sum())
    robust.append(dict(kind="tolerance", value=tol_v,
                       flat_fraction=float(n_flat / len(A))))

for lam in (0.10, 0.30, 0.60, 0.90):
    r = -beta_norm + lam * sd_norm
    best = A[r >= r.max() - 5e-3]
    robust.append(dict(kind="penalty_weight", value=lam,
                       optimal_action=float(best.min()),
                       n_optimal=int(len(best)),
                       interior=bool(len(best) <= 3)))

# ------------------------------------------------- is the choice biologically free?
# at the flat optimum, how much biological state varies while reward does not
cost_of_free_choice = dict(
    beta_change=float(d_beta),
    broadband_change=float(d_broad),
    output_change=float(abs(pair[0]["output_norm"] - pair[1]["output_norm"])),
    ratio_broadband_to_beta=float(d_broad / max(d_beta, 1e-12)),
)

res = dict(
    params=dict(DT=DT, TAU_MS=TAU * 1e3, DELAY_MS=DELTA * 1e3, W_EE=W_EE, W_EI=W_EI,
                W_IE=W_IE, W_II=W_II, THETA=THETA, K_SIG=KSIG, P0=P0,
                K_SHUNT=K_SHUNT, noise_sd=NOISE_SD, noise_frac=NOISE_FRAC,
                beta_band=[BETA_LO, BETA_HI], total_band=[TOT_LO, TOT_HI],
                n_amp_points=len(A), seeds=SEEDS),
    dose_response=rows,
    summary=dict(baseline_beta=b0, floor_beta=float(floor),
                 a_hits_noise_floor=a_hits_floor,
                 a_oscillation_gone=clean_floor,
                 flat_set=[float(x) for x in flat_set],
                 flat_fraction=flat_fraction,
                 flat_set_sd_span=flat_sd_span,
                 auc=auc,
                 d_beta=d_beta, d_broadband=d_broad,
                 lambda_used=LAMBDA,
                 interior_optimum_under_constrained=interior,
                 best_action_constrained=[float(x) for x in best2],
                 max_action=float(A.max())),
    pair=pair,
    policies=pol,
    cost=cost_of_free_choice,
    robustness=robust,
    baselines=base,
)

with open(os.path.join(OUT, "results.json"), "w") as fh:
    json.dump(res, fh, indent=2)

# traces for the figures, so that plotted panels and reported numbers share one source
E_t = RAW[(float(A[idx_t]), 0)]
E_o = RAW[(float(A[idx_o]), 0)]
f0, p0 = spectrum(E0)
ft, pt = spectrum(E_t)
fo, po = spectrum(E_o)
# observed (noise-included) spectra, matching the numbers used everywhere else
n0 = pink(len(E0), np.random.default_rng(4242)) * NOISE_SD
nt = pink(len(E_t), np.random.default_rng(4242)) * NOISE_SD
no = pink(len(E_o), np.random.default_rng(4242)) * NOISE_SD
_, p0o = spectrum(E0 + n0)
_, pto = spectrum(E_t + nt)
_, poo = spectrum(E_o + no)
np.savez(os.path.join(OUT, "traces.npz"),
         a_t=A[idx_t], a_o=A[idx_o],
         e0=E0[:4000], e_t=E_t[:4000], e_o=E_o[:4000],
         f=f0[:300], psd0=p0[:300], psd_t=pt[:300], psd_o=po[:300],
         psd0_obs=p0o[:300], psd_t_obs=pto[:300], psd_o_obs=poo[:300])

print(json.dumps(res["summary"], indent=2))
print("\npolicies:")
for k, v in pol.items():
    print(" ", k, {kk: v[kk] for kk in ("unique_actions", "state_spread",
                                        "mean_amp_greedy", "n_tied_optimal",
                                        "mean_dose_boltzmann", "dose_entropy",
                                        "p_deep_suppression", "tracking_corr",
                                        "frac_at_max")})
print("\npair:", json.dumps(pair, indent=2))
print("\ncost:", json.dumps(cost_of_free_choice, indent=2))
print("\ndose response (a, beta, sd, out):")
for r in rows:
    print(f"  {r['a']:.2f}  {r['beta_norm']:.4f}  {r['sd_norm']:.4f}  {r['output_norm']:.3f}")
