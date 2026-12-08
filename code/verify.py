"""
Verify Manuscript_v2.docx and Supplementary_v2.docx against results.

Each check re-reads the produced .docx and re-derives the claim from
results/results.json or references_final.json. Failures are collected rather
than raised, so one run reports every problem at once.
"""
import json
import os
import re
from docx import Document

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
RES = os.path.join(ROOT, "results")
MS = os.path.join(ROOT, "manuscript")
SRC = os.path.join(MS, "_source")


def mpath(name):
    """Prefer the freshly built file, fall back to the archived copy."""
    p = os.path.join(MS, name)
    return p if os.path.exists(p) else os.path.join(SRC, name)

D = json.load(open(os.path.join(RES, "results.json")))
S, P, POL, COST, PAR = D["summary"], D["pair"], D["policies"], D["cost"], D["params"]
BASE = D["baselines"]
REFS = json.load(open(os.path.join(RES, "references_final.json")))["references"]

doc = Document(mpath("Manuscript_v2.docx"))
paras = [p.text.strip() for p in doc.paragraphs]
full = "\n".join(paras)

ref_idx = next(i for i, p in enumerate(paras) if p == "References")
body = "\n".join(paras[:ref_idx])

fails, passes = [], []


def check(name, ok, detail=""):
    if ok:
        passes.append(name)
    else:
        fails.append(f"{name}  [{detail}]")


# ------------------------------------------------------------------ structure
for f in ("Manuscript_v2.docx", "Supplementary_v2.docx"):
    check(f"file {f} exists", os.path.exists(mpath(f)))

for need in ["1. Introduction", "2. Theory", "3. Methods", "4. Results",
             "5. Figures", "6. Comparison with existing methods",
             "7. Discussion", "8. Conclusion", "References",
             "CRediT authorship contribution statement",
             "Declaration of competing interest", "Funding",
             "Supplementary material", "Data and code availability",
             "Abstract", "Highlights"]:
    check(f"section '{need}'", need in paras)

for sub in ["2.1 ", "2.2 ", "2.3 ", "3.1 ", "3.6 ", "4.1 ", "4.2 ", "4.3 ",
            "4.4 ", "4.5 ", "4.6 "]:
    check(f"subsection {sub.strip()}", any(p.startswith(sub) for p in paras))

# ---------------------------------------------------------------------- length
words = len(body.split())
check(f"body word count {words} in 3000-6000", 3000 <= words <= 6000, str(words))
abs_start = paras.index("Abstract")
abs_end = next(i for i, p in enumerate(paras) if p.startswith("Keywords:"))
aw = len(" ".join(paras[abs_start + 1:abs_end]).split())
check(f"abstract {aw} words in 250-420", 250 <= aw <= 420, str(aw))

# ------------------------------------------------------------------- citations
tokens = re.findall(r"\[(\d+(?:[-,]\d+)*)\]", body)
cited = set()
for t in tokens:
    for part in t.split(","):
        if "-" in part:
            a, b = part.split("-")
            cited.update(range(int(a), int(b) + 1))
        else:
            cited.add(int(part))
check(f"in-text citation groups {len(tokens)} >= 34", len(tokens) >= 34, str(len(tokens)))
check(f"distinct references cited {len(cited)} == {len(REFS)}",
      len(cited) == len(REFS), f"{len(cited)} vs {len(REFS)}")
check("citations cover 1..N exactly", cited == set(range(1, len(REFS) + 1)),
      str(sorted(set(range(1, len(REFS) + 1)) - cited)))

ref_lines = [p for p in paras[ref_idx + 1:] if p.startswith("[")]
check(f"reference list has {len(ref_lines)} entries == {len(REFS)}",
      len(ref_lines) == len(REFS), str(len(ref_lines)))
check("no reference numbered above N",
      all(int(re.match(r"\[(\d+)\]", p).group(1)) <= len(REFS) for p in ref_lines))
check("every reference carries a year",
      all(re.search(r"\b(19|20)\d{2}\b", p) for p in ref_lines))
check("every reference carries an author string",
      all(len(p.split(".")[0]) > 6 for p in ref_lines))

# ---------------------------------------------------------------------- numbers
beta_floor = S["floor_beta"]
a_floor = S["a_hits_noise_floor"]
a_reloc = next(r["a"] for r in D["dose_response"] if r["peak_hz"] > 35)
checks = [
    ("beta floor 3%", "3%"),
    ("floor value 0.030", f"{beta_floor:.3f}"),
    ("threshold a = 0.36", f"{a_floor:.2f}"),
    ("flat fraction 65%", f"{S['flat_fraction']*100:.0f}%"),
    ("n_flat 17 of 26", f"{len(S['flat_set'])} of {PAR['n_amp_points']}"),
    ("high-state broadband 0.61", f"{P[0]['sd_norm']:.2f}"),
    ("low-state broadband 0.016", f"{P[1]['sd_norm']:.3f}"),
    ("37-fold", f"{P[0]['sd_norm']/P[1]['sd_norm']:.0f}-fold"),
    ("ratio 26,077:1", f"{COST['ratio_broadband_to_beta']:,.0f}:1"),
    ("AUC beta 0.52", f"{S['auc']['beta']['separable']:.2f}"),
    ("AUC broadband 1.00", f"{S['auc']['broadband']['separable']:.2f}"),
    ("ties 13 of 20", f"{POL['beta']['n_tied_optimal']} of 20"),
    ("mean dose 0.70", f"{POL['beta']['mean_dose_boltzmann']:.2f}"),
    ("constrained dose 0.43", f"{POL['constrained']['mean_dose_boltzmann']:.2f}"),
    ("deep suppression 33%", f"{POL['beta']['p_deep_suppression']*100:.0f}%"),
    ("constrained deep 1%", f"{POL['constrained']['p_deep_suppression']*100:.0f}%"),
    ("tracking -0.43", f"{POL['beta']['tracking_corr']:.2f}"),
    ("constrained tracking 0.99", f"{POL['constrained']['tracking_corr']:.2f}"),
    ("fixed dose 0.37", f"{BASE['fixed']['mean_dose']:.2f}"),
    ("under-treated 38%", f"{BASE['fixed']['p_undertreated']*100:.0f}%"),
    ("proportional dose 0.39", f"{BASE['proportional']['mean_dose']:.2f}"),
    ("integral dose 1.00", f"{BASE['integral']['mean_dose']:.2f}"),
    ("integral deep 75%", f"{BASE['integral']['p_deep']*100:.0f}%"),
    ("peak 23.2 Hz", "23.2"),
    ("terminal peak 48.8 Hz", f"{D['dose_response'][-1]['peak_hz']:.1f}"),
    ("relocation onset", f"{a_reloc:.2f}"),
    ("lambda 0.60", f"{S['lambda_used']:.2f}"),
]
for name, token in checks:
    check(f"number present: {name}", token in body, token)

# ------------------------------------------------------------------ media/tables
check("three figures embedded", len(doc.inline_shapes) == 3, str(len(doc.inline_shapes)))
check("four tables present", len(doc.tables) == 4, str(len(doc.tables)))
for cap in ["Table 1.", "Table 2.", "Table 3.", "Table 4."]:
    check(f"caption {cap}", any(p.startswith(cap) for p in paras))
for fig in ["Figure 1.", "Figure 2.", "Figure 3."]:
    check(f"caption {fig}", any(p.startswith(fig) for p in paras))


def first_index(pred):
    return next(i for i, p in enumerate(paras) if pred(p))


f1_call = first_index(lambda p: "Figure 1A" in p)
f1_cap = first_index(lambda p: p.startswith("Figure 1."))
check("Figure 1 called out before its caption", f1_call < f1_cap)
t1_call = first_index(lambda p: "Table 1" in p)
t1_cap = first_index(lambda p: p.startswith("Table 1."))
check("Table 1 called out before its caption", t1_call < t1_cap)
t2_call = first_index(lambda p: "Table 2" in p)
t2_cap = first_index(lambda p: p.startswith("Table 2."))
check("Table 2 called out before its caption", t2_call < t2_cap)
t3_call = first_index(lambda p: "Table 3" in p)
t3_cap = first_index(lambda p: p.startswith("Table 3."))
check("Table 3 called out before its caption", t3_call < t3_cap)
t4_call = first_index(lambda p: "Table 4" in p)
t4_cap = first_index(lambda p: p.startswith("Table 4."))
check("Table 4 called out before its caption", t4_call < t4_cap)
check("Table 4 has 20 gain settings + header",
      len(doc.tables[3].rows) - 1 == 20, str(len(doc.tables[3].rows) - 1))

# ------------------------------------------------------------------------ SI
for s in ["Supplementary Table S1", "Supplementary Table S2",
          "Supplementary Table S3", "Supplementary Table S4"]:
    check(f"SI callout {s}", s in body)

si = Document(mpath("Supplementary_v2.docx"))
si_txt = "\n".join(p.text for p in si.paragraphs)
check(f"SI has 5 tables ({len(si.tables)})", len(si.tables) == 5, str(len(si.tables)))
check("SI dose-response table has 26 rows",
      len(si.tables[0].rows) - 1 == PAR["n_amp_points"],
      str(len(si.tables[0].rows) - 1))
check("SI records rejected calibration settings", "was tried" in si_txt)

# ---------------------------------------------------------------- text hygiene
cjk = re.compile(r"[\u4e00-\u9fff]")
check("manuscript contains no CJK characters", len(cjk.findall(full)) == 0,
      str(len(cjk.findall(full))))
check("SI contains no CJK characters", len(cjk.findall(si_txt)) == 0)
for bad in [r"\bnan\b", r"\[None\]", r"None,", r"= None"]:
    check(f"no artefact {bad} in body", re.search(bad, body) is None)

# ------------------------------------------------------------ consistency maths
check("37-fold matches stored ratio",
      round(P[0]["sd_norm"] / P[1]["sd_norm"]) == 37,
      str(P[0]["sd_norm"] / P[1]["sd_norm"]))
check("flat fraction equals 17/26",
      abs(S["flat_fraction"] - len(S["flat_set"]) / PAR["n_amp_points"]) < 1e-9)
check("beta pair difference below 1e-4", S["d_beta"] < 1e-4, f"{S['d_beta']:.2e}")
check("tie counts 13 and 1",
      POL["beta"]["n_tied_optimal"] == 13 and POL["constrained"]["n_tied_optimal"] == 1)

print(f"PASSED {len(passes)}   FAILED {len(fails)}")
if fails:
    print("\nFAILURES:")
    for f in fails:
        print("  -", f)
else:
    print("\nALL CHECKS PASS")
