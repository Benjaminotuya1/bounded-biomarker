# blind_interval — what a blind readout costs

Code and numbers for the manuscript *What a blind readout costs: dose resolution, charge
delivery and battery life in closed-loop neuromodulation* (Benjamin Goodluck Otuya).

## What is here

- `compute_improvements.py` — dose-resolution index, charge and battery arithmetic, human gain summary.
  Reads the dose-response curve from `../results/results.json` (Paper 1 of this repository) and the
  per-session fits in `results/patient_curves.json`. Writes `results/p3_numbers.json`.
- `analyze_force_beta.py`, `analyze_patients.py` — build the per-session fits from the public NEMAR
  dataset nm000405 (Merk et al., eLife 2022). The raw recordings are not redistributed here; download
  them from NEMAR with the manifest described in the manuscript.
- `analyze_xgb.py` — flexible-learner check (XGBoost + TreeSHAP) on the pooled epochs.
- `make_figures_p3.py` — Figures 1-3.
- `build_p3.py` — assembles the manuscript; every number is read from `results/p3_numbers.json`.
- `verify_p3.py` — checks the manuscript against the numbers file (19 assertions).

## Reproduce

```
pip install numpy scipy matplotlib python-docx
python compute_improvements.py
python analyze_xgb.py        # needs epochs/ built from NEMAR nm000405
python make_figures_p3.py
python build_p3.py
python verify_p3.py
```

## Numbers

`results/p3_numbers.json` is the single source of truth: sigma 0.0266, floor at dose 0.36,
dose resolution 0.015 / 0.085 / 0.485, blind fraction 0.615, settled dose 0.696 vs 0.432,
61% excess current, battery life 0.62, median gain -0.060 log units per newton over 23 sessions.

## Licence

Code MIT. The human data belong to their original study (CC0) and are not relicensed here.
