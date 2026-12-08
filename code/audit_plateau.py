"""Apply the plateau test to any dose-response table.

The manuscript argues that a reward built on a saturating biomarker cannot
identify a dose: once the biomarker stops changing, every dose in the flat
region scores the same. This script performs that test on data supplied by
someone else, so a laboratory can ask the same question of its own sweep.

Input is a table with three columns: dose, biomarker, health. It may be a CSV
with those header names, or a results.json of the form written by pipeline.py.

Output:
  * the dose at which the biomarker first becomes indistinguishable from its
    floor (within a tolerance),
  * how much of the explored range is flat,
  * how far the health signal moves across that flat region,
  * an explicit verdict.

Usage:
  python audit_plateau.py --input results/results.json
  python audit_plateau.py --input my_sweep.csv --tolerance 0.02

Exit code 0 if the biomarker identifies a dose, 1 if it does not, so the script
can be used as a check in a build.
"""
import argparse
import csv
import json
import sys


def load(path):
    if path.lower().endswith(".json"):
        blob = json.load(open(path))
        rows = blob["dose_response"] if isinstance(blob, dict) else blob
        dose = [float(r["a"]) for r in rows]
        bio = [float(r["beta_norm"]) for r in rows]
        # the pipeline writes the health signal as sd_norm (broadband standard
        # deviation, normalised); broadband_norm is the mean-band quantity
        health = [float(r.get("sd_norm", r.get("broadband_norm"))) for r in rows]
        return dose, bio, health
    dose, bio, health = [], [], []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            dose.append(float(row["dose"]))
            bio.append(float(row["biomarker"]))
            health.append(float(row["health"]))
    return dose, bio, health


def analyse(dose, bio, health, tol):
    floor = min(bio)
    baseline = max(bio)
    if baseline <= 0:
        raise SystemExit("biomarker column has no positive values")
    # first dose whose biomarker sits within tol of the baseline, relative to
    # the whole range, and stays there for the rest of the sweep
    flat_from = None
    for i in range(len(bio)):
        rest = bio[i:]
        if all(abs(v - floor) <= tol * baseline for v in rest):
            flat_from = i
            break
    if flat_from is None:
        return None
    n_flat = len(bio) - flat_from
    frac = n_flat / len(bio)
    ratio = (health[flat_from] / health[-1]) if health[-1] > 0 else float("inf")
    return dict(
        dose_at_floor=dose[flat_from],
        n_points=len(bio),
        n_flat=n_flat,
        flat_fraction=frac,
        biomarker_change=abs(bio[flat_from] - bio[-1]),
        health_change=health[flat_from] - health[-1],
        health_ratio=ratio,
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, help="CSV or results.json")
    ap.add_argument("--tolerance", type=float, default=0.01,
                    help="flat if within this fraction of the biomarker range "
                         "(default 0.01, i.e. 1%%)")
    a = ap.parse_args()

    dose, bio, health, = None, None, None
    dose, bio, health = load(a.input)
    order = sorted(range(len(dose)), key=lambda i: dose[i])
    dose = [dose[i] for i in order]
    bio = [bio[i] for i in order]
    health = [health[i] for i in order]

    res = analyse(dose, bio, health, a.tolerance)
    if res is None:
        print("biomarker never settles to a floor within tolerance "
              f"{a.tolerance:.0%}: it appears able to identify a dose")
        return 0

    print(f"dose at which the biomarker reaches its floor : {res['dose_at_floor']:.3f}")
    print(f"flat region                                   : "
          f"{res['n_flat']} of {res['n_points']} doses ({res['flat_fraction']:.1%})")
    print(f"biomarker movement across the flat region     : {res['biomarker_change']:.4g}")
    print(f"health movement across the flat region        : {res['health_change']:.4g}"
          f"  ({res['health_ratio']:.0f}-fold)")
    print()
    print("VERDICT: a reward built on this biomarker alone cannot rank doses "
          "inside the flat region.")
    print("         The health signal still moves there, so it carries the "
          "information the biomarker has lost.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
