# bounded-biomarker

Reproducible computational models, closed-loop control benchmarks, and figure-generation code for:

> **Biomarker Saturation, Energy-Penalty Tradeoffs, and Model-Class Dependence in Closed-Loop Neuromodulation**  
> Benjamin Goodluck Otuya — Department of Human Physiology, Ahmadu Bello University, Zaria, Nigeria

## Overview

Adaptive deep brain stimulation (aDBS) and reinforcement-learning (RL) neuromodulation controllers typically adjust stimulation amplitude from a single band-limited spectral biomarker such as subthalamic beta power (15–30 Hz). Because band-limited power is bounded below by amplifier and neural noise floors, high stimulation doses can enter a flat readout plateau where distinct physiological states produce indistinguishable biomarker readings.

### Key Quantitative Findings

| Quantity | Value |
|---|---|
| Biomarker floor dose (*a*\*) in shunting E–I network | 0.36 (peak frequency shifts 23.2 → 48.8 Hz) |
| Readout blind zone (*R*(*a*) > 0.05) | 61.7% of stimulation dose range |
| Unmonitored broadband amplitude drop across blind zone | 37.3-fold (0.609 → 0.016) |
| Unregularized RL / PI / Watchdog / Threshold Lock overshoot | +0.30 to +0.43 dose units (34–89% deep suppression; 41–52% battery retention) |
| Window-length sweep (1.5 → 6.0 s, *n* = 30) | 3× lower estimator noise, latency plateaus (0.17–0.18 units → geometric) |
| Energy-penalty safe operating band (*R* = −*b*(*a*) − λ*a*², *N* = 100) | λ ∈ [0.05, 1.50] (0% deep suppression, 0% under-treatment, *r* = 0.97–0.98) |
| Over-regularization failure (λ = 5.0) | 17.0% low-coupling patients under-treated, tracking collapses (*r* = −0.10) |
| Five-model-class structural audit | Canonical blind-zone signature appears in 1 of 5 model classes |

## Repository Structure

```
analysis/
  run_unified_rl_dbs.py     # Dose-resolution index, N=100 energy-penalty Pareto sweep,
                            # 7-controller comparison, and 5-model-class summary
  make_figures_jcns.py      # Generates publication-ready 300-dpi Figures 1–4
  pipeline.py               # Primary shunting delay-coupled E–I rate model
  variants.py               # Structural model-class variants
  kuramoto_variant.py       # Coupled Kuramoto phase-oscillator network
results/
  unified_jcns_results.json # Complete aggregate statistics reported in the manuscript
  results.json              # Primary dose-response grid
figures/
  Fig1_blind_zone_resolution.png
  Fig2_energy_penalty_pareto.png
  Fig3_geometric_latency.png
  Fig4_model_class_audit.png
```

## Reproducibility

```bash
pip install numpy scipy matplotlib
python analysis/run_unified_rl_dbs.py
python analysis/make_figures_jcns.py
```

All stochastic draws use fixed random seeds (`20261215`) for deterministic reproduction.

## License

MIT License.
