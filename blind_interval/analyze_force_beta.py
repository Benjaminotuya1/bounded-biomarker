"""Band power as a function of achieved grip force, per run.

For every run in nm000405: chop the continuous recording into 0.5 s epochs
(step 0.25 s), measure achieved force from the cleaned force channel, and
measure band power in three bands from the mean STN contact signal:

    beta        13-30 Hz   the readout that devices use
    high-gamma  60-100 Hz  artifact control: tracks grip artifact
    low          0-4  Hz   artifact control: tracks drift and motion

Saves one .npz per run with per-epoch force and log power.
"""

import glob
import json
import os

import numpy as np
from scipy.signal import welch

ROOT = os.path.dirname(os.path.abspath(__file__))
M405 = os.path.join(ROOT, "probe", "m405")
OUT = os.path.join(ROOT, "epochs")
os.makedirs(OUT, exist_ok=True)

BANDS = {"beta": (13, 30), "hg": (60, 100), "low": (0.5, 4)}
W = 500
STEP = 250


def channel_names(tsv):
    names = []
    with open(tsv, encoding="utf-8", errors="replace") as fh:
        header = fh.readline()
        for line in fh:
            if line.strip():
                names.append(line.split("\t")[0])
    return names


def band_power(sig, fs, nperseg=W):
    f, P = welch(sig, fs=fs, nperseg=nperseg, noverlap=nperseg // 2)
    out = {}
    for k, (lo, hi) in BANDS.items():
        m = (f >= lo) & (f <= hi)
        out[k] = float(np.trapezoid(P[m], f[m])) if m.any() else np.nan
    return out


def process_run(eeg_path):
    tsv = eeg_path.replace("_desc-1kHz_ieeg.eeg", "_channels.tsv")
    if not os.path.exists(tsv):
        return None
    names = channel_names(tsv)
    n = len(names)
    fs = 1000.0
    x = np.fromfile(eeg_path, dtype="<f4")
    if x.size % n:
        return None
    x = x.reshape(-1, n)

    # many intraoperative runs carry ECoG only, before the lead is inserted;
    # analyse whichever site is present and record it
    site = "STN" if any(c.startswith("STN") for c in names) else "ECOG"
    idx = [i for i, c in enumerate(names) if c.startswith(site)][:4]
    if not idx:
        return None
    fcols = [i for i, c in enumerate(names) if c.endswith("_CLEAN")]
    if not fcols:
        return None
    # prefer the force channel on the same side as the contacts
    side = "RIGHT" if "RIGHT" in names[idx[0]] else "LEFT"
    fidx = next((i for i in fcols if side in names[i]), fcols[0])

    sig = x[:, idx].mean(axis=1)
    force = x[:, fidx] / 1e6   # cleaned channel is force in N scaled by 1e6

    fvals, bvals, hvals, lvals = [], [], [], []
    for i in range(0, len(force) - W, STEP):
        seg = sig[i:i + W]
        if not np.isfinite(seg).all():
            continue
        fvals.append(float(force[i:i + W].mean()))
        p = band_power(seg - seg.mean(), fs)
        bvals.append(np.log(max(p["beta"], 1e-30)))
        hvals.append(np.log(max(p["hg"], 1e-30)))
        lvals.append(np.log(max(p["low"], 1e-30)))

    return {
        "sid": os.path.basename(eeg_path).split("_")[0],
        "ses": os.path.basename(eeg_path).split("_")[1],
        "run": os.path.basename(eeg_path).split("run-")[1].split("_")[0],
        "names": names,
        "force": np.array(fvals),
        "beta": np.array(bvals),
        "hg": np.array(hvals),
        "low": np.array(lvals),
    }


def main():
    runs = sorted(glob.glob(os.path.join(M405, "sub-*", "ses-*", "ieeg", "*_ieeg.eeg")))
    print(f"{len(runs)} runs found")
    for path in runs:
        sid = os.path.basename(path).split("_")[0]
        ses = os.path.basename(path).split("_")[1]
        run = os.path.basename(path).split("run-")[1].split("_")[0]
        key = f"{sid}_{ses}_run-{run}"
        npz = os.path.join(OUT, key + ".npz")
        if os.path.exists(npz):
            continue
        try:
            r = process_run(path)
        except Exception as exc:
            print("FAIL", key, exc, flush=True)
            continue
        if r is None:
            print("SKIP", key, "no STN or no force channel", flush=True)
            continue
        site = "STN" if any(str(n).startswith("STN") for n in r["names"]) else "ECOG"
        np.savez_compressed(
            npz,
            force=r["force"], beta=r["beta"], hg=r["hg"], low=r["low"],
            names=np.array(r["names"], dtype=object), site=np.array([site]),
        )
        print(key, len(r["force"]), "epochs", flush=True)


if __name__ == "__main__":
    main()


