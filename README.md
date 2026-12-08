# bounded-biomarker

Code and results for: **A reward built on a saturating biomarker cannot specify
a stimulation dose.** Benjamin Goodluck Otuya, Department of Human Physiology,
Ahmadu Bello University, Zaria, Nigeria.

This repository contains the full pipeline behind every number and figure in
the manuscript. Nothing in the paper is entered by hand: the simulation writes
`results/results.json`, the figures and tables are drawn from that file, and a
verification script re-reads the built manuscript and fails if any number
disagrees with the stored result.

## What the code does

1. `code/pipeline.py` integrates a delay-coupled two-population rate model
   (excitatory and inhibitory pools, 40 ms delay) under shunting stimulation,
2. `code/pipeline.py` sweeps 26 stimulation doses with 3 seeds each, estimates
   beta-band (15-30 Hz) and broadband (2-60 Hz) power by Welch's method, trains
   a tabular Q-learning agent on the resulting table, and evaluates three
   non-learning controllers for comparison.
3. `code/figure.py` redraws the manuscript figures from `results/`.
4. `code/verify.py` checks the built manuscript against `results/` (94
   assertions: counts, number strings, citation numbering, callout order).

## Quick start

```bash
pip install -r requirements.txt
python code/pipeline.py      # ~8 min on one CPU core; writes results/results.json
python code/figure.py        # writes figures/
python code/verify.py        # checks the manuscript against the results
```

## Headline numbers (from results/results.json)

| Quantity | Value |
|---|---|
| Peak frequency, unstimulated | 23.2 Hz |
| Dose at which beta reaches the floor | 0.36 |
| Dose levels indistinguishable within 1% | 17 of 26 (65%) |
| Broadband activity, dose 0.36 vs 1.00 | 0.61 -> 0.016 (37-fold) |
| Beta power, dose 0.36 vs 1.00 | 0.0315 vs 0.0315 |
| Ratio of tissue change to reward change | 26,077:1 |
| Deep suppression, reward -beta | 33% |
| Deep suppression, reward -beta + 0.6h | 1.2% |
| Memoryless feedback, rank correlation with demand | 1.00 |
| Feedback with integral action, patients at ceiling | 75% |

## What is not here

No claim in this repository has been tested on human recordings. The model is
a rate model, not a patient. The dose-response plateau is a property of this
loop; the propositions in the paper need only that the biomarker be bounded and
eventually flat.

## License

MIT for the code. The results file is released under CC BY 4.0.

## Citation

See `CITATION.cff`.
