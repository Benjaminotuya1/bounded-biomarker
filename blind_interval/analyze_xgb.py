"""Flexible-learner check: does a boosted-tree model find a plateau that the
parametric fits missed, and how much of the readout does force actually explain?

Pooled across all runs, target = log10 band power, grouped cross-validation by
patient-session so that the score is a generalisation score, not a fit score.
"""

import glob
import json
import os

import numpy as np
import shap
import xgboost as xgb
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.model_selection import GroupKFold

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "results", "p3_xgb.json")

rows_force, rows_vel, rows_run, rows_site, rows_pat, rows_y, rows_ses = [], [], [], [], [], [], []
for f in sorted(glob.glob(os.path.join(ROOT, "epochs", "*.npz"))):
    d = np.load(f, allow_pickle=True)
    force = np.asarray(d["force"], dtype=float)
    beta = np.asarray(d["beta"], dtype=float)
    if force.size < 50 or beta.size < 50:
        continue
    ok = np.isfinite(force) & np.isfinite(beta) & (beta > 0)
    force, beta = force[ok], beta[ok]
    if force.size < 50:
        continue
    base = os.path.basename(f).replace(".npz", "")
    ses = base.rsplit("_run-", 1)[0]
    run = int(base.rsplit("_run-", 1)[1])
    if "site" in d.files:
        site = 0 if str(np.atleast_1d(d["site"])[0]) == "ECOG" else 1
    else:
        nm = " ".join(str(x) for x in np.atleast_1d(d["names"]))
        site = 0 if nm.upper().startswith("ECOG") else 1
    pat = ses.split("_ses")[0]
    vel = np.abs(np.gradient(force, 0.25))
    n = force.size
    rows_force.append(force)
    rows_vel.append(vel)
    rows_run.append(np.full(n, run))
    rows_site.append(np.full(n, site))
    rows_pat.append(np.full(n, pat))
    rows_y.append(np.log10(beta))
    rows_ses.append(np.full(n, ses))

F = np.concatenate(rows_force)
V = np.concatenate(rows_vel)
R = np.concatenate(rows_run)
S = np.concatenate(rows_site)
P = np.concatenate(rows_pat)
Y = np.concatenate(rows_y)
SES = np.concatenate(rows_ses)

pats = sorted(set(P))
pat_code = np.array([pats.index(p) for p in P], dtype=float)
X_full = np.column_stack([F, V, R, S, pat_code])
X_force = F.reshape(-1, 1)

gkf = GroupKFold(n_splits=5)


def cv_r2(model, X):
    scores = []
    for tr, te in gkf.split(X, Y, groups=SES):
        m = model()
        m.fit(X[tr], Y[tr])
        scores.append(r2_score(Y[te], m.predict(X[te])))
    return float(np.median(scores)), [float(s) for s in scores]


def lin():
    return LinearRegression()


def boost():
    return xgb.XGBRegressor(
        n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8,
        colsample_bytree=0.9, reg_lambda=1.0, random_state=0, n_jobs=4,
    )


r2_lin_all, _ = cv_r2(lin, X_full)
r2_xgb_all, _ = cv_r2(boost, X_full)
r2_lin_force, _ = cv_r2(lin, X_force)
r2_xgb_force, _ = cv_r2(boost, X_force)

# attribution on the full-data fit
m = boost()
m.fit(X_full, Y)
expl = shap.TreeExplainer(m)
sv = expl.shap_values(X_full[:4000])
mean_abs = np.abs(sv).mean(axis=0)
total = float(mean_abs.sum())
names = ["force", "force velocity", "run index", "site (STN vs ECoG)", "patient identity"]
shares = {nm: float(v / total) for nm, v in zip(names, mean_abs)}

# a force-only tree, to see whether any monotone-free learner recovers a plateau
m2 = boost()
m2.fit(X_force, Y)
grid = np.linspace(np.percentile(F, 1), np.percentile(F, 99), 25)
pred = m2.predict(grid.reshape(-1, 1))
# curvature of the learned dose-response: second difference relative to total drop
drop = float(pred.max() - pred.min())
d2 = np.abs(np.diff(pred, 2))
curv = float(d2.max() / drop) if drop > 0 else float("nan")

# within-session question: after removing the session offset, does a flexible
# learner explain more of the fluctuation than a straight line?
Ys = np.empty_like(Y)
Fs = np.empty_like(F)
Vs = np.empty_like(V)
for ses in set(SES):
    m_ = SES == ses
    Ys[m_] = Y[m_] - Y[m_].mean()
    Fs[m_] = F[m_] - F[m_].mean()
    Vs[m_] = V[m_] - V[m_].mean()
Xw_full = np.column_stack([Fs, Vs])
Xw_force = Fs.reshape(-1, 1)


def cv_r2_w(model, X):
    scores = []
    for tr, te in gkf.split(X, Ys, groups=SES):
        m = model()
        m.fit(X[tr], Ys[tr])
        scores.append(r2_score(Ys[te], m.predict(X[te])))
    return float(np.median(scores)), [float(s) for s in scores]


w_lin_force, _ = cv_r2_w(lin, Xw_force)
w_xgb_force, _ = cv_r2_w(boost, Xw_force)
w_lin_full, _ = cv_r2_w(lin, Xw_full)
w_xgb_full, _ = cv_r2_w(boost, Xw_full)

res = {
    "n_epochs": int(Y.size),
    "within_linear_force": w_lin_force,
    "within_xgb_force": w_xgb_force,
    "within_linear_full": w_lin_full,
    "within_xgb_full": w_xgb_full,
    "flexible_gain_within": float(w_xgb_force - w_lin_force),
    "n_sessions": int(len(set(SES))),
    "n_runs": int(len(set(zip(SES, R)))),
    "r2_linear_all": r2_lin_all,
    "r2_xgb_all": r2_xgb_all,
    "r2_linear_force_only": r2_lin_force,
    "r2_xgb_force_only": r2_xgb_force,
    "gain_from_flexible_model": float(r2_xgb_all - r2_lin_all),
    "shap_shares": shares,
    "force_shap_share": float(shares["force"]),
    "curve_curvature_ratio": curv,
    "params": {"n_estimators": 300, "max_depth": 3, "learning_rate": 0.05, "folds": 5},
}
json.dump(res, open(OUT, "w"), indent=2)
print(json.dumps(res, indent=2))
