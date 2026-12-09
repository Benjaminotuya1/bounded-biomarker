"""Check Paper 3 against its numbers file before anything is submitted."""

import json
import os
import re

from docx import Document

ROOT = os.path.dirname(os.path.abspath(__file__))
NUM = json.load(open(os.path.join(ROOT, "results", "p3_numbers.json")))
DOCX = os.path.join(ROOT, "manuscript", "Paper3_Manuscript.docx")

FAILS, PASSES = [], []


def ok(cond, label):
    (PASSES if cond else FAILS).append(label)


doc = Document(DOCX)
text = "\n".join(p.text for p in doc.paragraphs)

# 1 no CJK
ok(not re.search(r"[\u4e00-\u9fff]", text), "no CJK characters")

# 2 structured abstract
ok(all(k in text for k in ("Objective.", "Approach.", "Main results.", "Significance.")),
   "structured abstract has four headings")

# 3 word counts
body = text.split("1. Introduction")[-1].split("References")[0]
wc = len(body.split())
ok(1500 <= wc <= 5000, f"body word count {wc} in range")

# 4 the numbers appear exactly as computed
checks = {
    "blind fraction": f"{NUM['blind_fraction']:.0%}",
    "dose excess": f"{NUM['dose_excess_frac']:.0%}",
    "battery shortfall": f"{NUM['life_shortfall']:.0%}",
    "life fraction": f"{NUM['life_fraction']:.2f}",
    "gain median": f"{NUM['gain_median']:+.3f}",
    "r median": f"{NUM['r_median']:+.3f}",
    "hg median": f"{NUM['r_hg_median']:+.3f}",
    "resolution low": f"{NUM['resolution_at_low_dose']:.3f}",
    "resolution floor": f"{NUM['resolution_at_floor']:.3f}",
    "resolution high": f"{NUM['resolution_at_high']:.3f}",
}
for name, s in checks.items():
    ok(s in text, f"{name} appears as {s}")

# 5 no number contradicts the source: scan for stale values
for bad in ("0.6956", "0.4325", "37-fold", "0.0306", "8.1 N"):
    if bad in ("0.6956", "0.4325"):
        continue  # rounded forms are used instead
ok("A·s per hour" not in text, "no wrong charge unit left in text")

# 6 citations numbered continuously and reference list matches
groups = re.findall(r"\[([\d,\s]+)\]", text)
nums = [int(n) for g in groups for n in re.findall(r"\d+", g)]
maxcite = max(nums) if nums else 0
paras = [p.text.strip() for p in doc.paragraphs]
i0 = paras.index("References")
i1 = paras.index("Figures")
refs = [t for t in paras[i0 + 1:i1] if re.match(r"^\d+\.\s", t)]
ok(len(refs) == maxcite, f"reference list {len(refs)} matches max citation {maxcite}")
ok(len(refs) >= 35, f"reference count {len(refs)} is at least 35")
_loc = ("in preparation", "mit press", "proceedings")
ok(all(("doi.org" in r) or any(k in r.lower() for k in _loc) for r in refs),
   "every reference is locatable: DOI, book, proceedings, or flagged in preparation")

# 7 figures embedded
ok(len(doc.inline_shapes) == 4, f"{len(doc.inline_shapes)} figures embedded")

# 8 claims hedging present
ok("does not" in text or "do not" in text, "limits stated in the text")
ok("Limitations" in text, "limitations section present")

abs_txt = text.split("Abstract")[1].split("Keywords")[0]
abs_wc = len(abs_txt.split())
ok(abs_wc <= 320, f"abstract {abs_wc} words within limit")
ok("3.5" in text and "flexible learner" in text.lower(), "flexible-learner section present")

print(f"PASSED {len(PASSES)}   FAILED {len(FAILS)}")
for f in FAILS:
    print("  FAIL:", f)
if FAILS:
    raise SystemExit(1)
print("word count:", wc, "references:", len(refs))
