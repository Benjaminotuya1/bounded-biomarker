"""Is the controller comparison an artefact of two hand-tuned gains?

The manuscript reports one proportional gain and one integral gain. A reviewer
can object that the comparison was tuned to favour memoryless control. This
script sweeps the gains on a grid and reports, for each pair, the mean dose,
the share of patients in deep suppression, and the rank correlation with the
dose each patient required.

Writes results/baseline_sweep.json.
"""
import importlib.util
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("pipe", os.path.join(HERE, "pipeline.py"))
pipe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipe)

KPS = [0.01, 0.02, 0.05, 0.10, 0.20]
KIS = [0.0, 0.001, 0.002, 0.005]

rows = []
for kp in KPS:
    for ki in KIS:
        r = pipe.eval_pid(float(pipe.floor), f"kp={kp},ki={ki}", kp=kp, ki=ki)
        rows.append(dict(kp=kp, ki=ki,
                         mean_dose=r["mean_dose"],
                         p_deep=r["p_deep"],
                         p_undertreated=r["p_undertreated"],
                         tracking=r["tracking_corr"],
                         frac_at_max=r["frac_at_max"]))
        print(f"kp={kp:4.2f} ki={ki:5.3f}  dose={r['mean_dose']:.2f}  "
              f"deep={r['p_deep']:.0%}  under={r['p_undertreated']:.0%}  "
              f"track={(r['tracking_corr'] if r['tracking_corr'] is not None else float('nan')):+.2f}")

# summarise: with zero integral action, does any proportional gain produce
# deep suppression? With integral action, does any gain avoid it?
pure_p = [r for r in rows if r["ki"] == 0.0]
with_i = [r for r in rows if r["ki"] > 0.0]
summary = dict(
    n_grid=len(rows),
    max_deep_pure_p=float(max(r["p_deep"] for r in pure_p)),
    min_deep_with_i=float(min(r["p_deep"] for r in with_i)),
    min_overall_dose=float(min(r["mean_dose"] for r in rows)),
    max_overall_dose=float(max(r["mean_dose"] for r in rows)),
)

json.dump(dict(rows=rows, summary=summary),
          open(os.path.join(HERE, "..", "results", "baseline_sweep.json"), "w"), indent=2)

print("\nsummary:")
print(f"  proportional only: highest deep-suppression rate {summary['max_deep_pure_p']:.0%}")
print(f"  with integral action: lowest deep-suppression rate {summary['min_deep_with_i']:.0%}")
print(f"  mean dose range over the grid {summary['min_overall_dose']:.2f} to {summary['max_overall_dose']:.2f}")
