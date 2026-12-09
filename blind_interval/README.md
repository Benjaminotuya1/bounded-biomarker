# blind-interval — what a blind readout costs

Code, numbers and figures for the manuscript *What a blind readout costs: dose resolution,
charge delivery and battery life in closed-loop neuromodulation* (Benjamin Goodluck Otuya,
Department of Human Physiology, Ahmadu Bello University, Zaria, Nigeria).

This repository is self-contained: it carries its own copy of the dose-response curve
(`results/results.json`), the reference list (`results/references_final.json`) and the
per-session fits, so the numbers in the manuscript can be regenerated from this folder alone.

## What is here

- `compute_improvements.py` — dose-resolution index, charge and battery arithmetic, human gain
  summary. Reads `results/results.json` and `results/patient_curves.json`; writes
  `results/p3_numbers.json`.
- `compute_second_plant.py` — repeats the resolution index on a Stuart–Landau normal form, the
  second plant reported in Section 3.1 and Supplementary S2; writes `results/p3_second_plant.json`.
- `analyze_force_beta.py`, `analyze_patients.py` — build the per-session fits from the public NEMAR
  dataset nm000405 (Merk et al., eLife 2022). The recordings are not redistributed here; download
  them from NEMAR with the manifest described in the manuscript.
- `analyze_xgb.py` — flexible-learner check (XGBoost + TreeSHAP) on the pooled epochs; writes
  `results/p3_xgb.json`.
- `make_figures_p3.py` — Figures 1–3. `make_fig4.py` — Figure 4, the attribution and held-out-R² panel.
- `build_p3.py` — assembles the manuscript; every number is read from `results/p3_numbers.json`.
- `verify_p3.py` — checks the manuscript against the numbers file (22 assertions).
- `make_pkg_p3.py` — builds the submission package (cover letter, highlights, supplementary
  material, graphical abstract, suggested reviewers).

## Reproduce

```
pip install numpy scipy matplotlib python-docx
python compute_improvements.py
python compute_second_plant.py
python analyze_xgb.py        # needs epochs/ built from NEMAR nm000405
python make_figures_p3.py
python make_fig4.py
python build_p3.py
python verify_p3.py
```

`build_p3.py` writes `manuscript/Paper3_Manuscript.docx`. PDF export needs Word:
`python _pdf.py manuscript/Paper3_Manuscript.docx` (Windows).

## Numbers

`results/p3_numbers.json` is the single source of truth: sigma 0.0266, floor at dose 0.36,
dose resolution 0.015 / 0.085 / 0.485, blind fraction 0.615, settled dose 0.696 vs 0.432,
61% excess current, battery life 0.62, median gain −0.060 log units per microvolt of the force
channel over 23 sessions, dose resolution 8.08 microvolts.

The dose-response curve in `results/results.json` is the ground truth of the first paper of this
series. The model that produced it is reproduced in Section 2.1 of this manuscript, so nothing here
depends on a companion repository being read.

## Related manuscripts

1. `bounded-biomarker` — the bounded-biomarker study (first of three).
2. `sim2real-audit` — the sim-to-real audit (second of three).
3. this repository — the cost of a blind readout (third of three).

## Licence

Code MIT. The human data belong to their original study (CC0) and are not relicensed here.
