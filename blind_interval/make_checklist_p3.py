"""Checklist face sheet and the blind_interval repository folder."""

import os
import shutil

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Cm

ROOT = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(ROOT, "manuscript", "Submission_Package")
REPO = os.path.join(os.path.dirname(ROOT), "01_Bounded_Biomarker", "repo_bounded_biomarker")


def newdoc():
    d = Document()
    s = d.styles["Normal"]
    s.font.name = "Times New Roman"
    s.font.size = Pt(11)
    for sec in d.sections:
        sec.left_margin = sec.right_margin = Cm(2.2)
        sec.top_margin = sec.bottom_margin = Cm(2.2)
    return d


d = newdoc()
t = d.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.LEFT
r = t.add_run("Submission checklist — Journal of Neural Engineering")
r.bold = True
r.font.size = Pt(14)

para = d.add_paragraph()
para.paragraph_format.space_after = Pt(10)
r = para.add_run("Benjamin Goodluck Otuya · single author · Research Paper · hybrid journal, "
                 "subscription route requested (no APC).")
r.font.size = Pt(10)

rows = [
 ("Manuscript file", "03_Paper3_Manuscript.docx (+ PDF for reading)", "Single column, double spaced, Times New Roman 11 pt, page numbers in footer, 12 pages."),
 ("Title and authors", "Page 1", "Title, one author, affiliation, ORCID, corresponding e-mail."),
 ("Abstract", "Page 1", "Structured as Objective / Approach / Main results / Significance, under 300 words, no citations."),
 ("Keywords", "Page 1", "Six terms, including adaptive deep brain stimulation and dose resolution."),
 ("Main text", "Pages 1-8", "1 Introduction, 2 Methods, 3 Results, 4 Discussion, 5 Limitations, 6 Conclusion."),
 ("References", "Pages 9-10", "25 entries, IOP numbered style, every entry carries a resolvable DOI or arXiv DOI."),
 ("Figures", "Figures/ folder and pages 11-12", "Fig 1, 2, 3 as 300 dpi PNG with vector PDF; legends inside the manuscript."),
 ("Tables", "None in main text", "All tabular material is in the supplement to keep the main text short."),
 ("Supplementary", "04_Supplementary_Material.docx", "S1 per-session table, S2 resolution values, S3 data provenance, S4 code."),
 ("Graphical abstract", "05_Graphical_Abstract.png", "Three panels, readable at 8 cm width."),
 ("Highlights", "02_Highlights.docx", "Five bullets, each under 85 characters. Optional for IOP; included for the submission form."),
 ("Cover letter", "01_Cover_Letter.docx", "States novelty, the negative human-data finding, funding and conflict status."),
 ("Suggested reviewers", "06_Suggested_Reviewers.docx", "Four names with affiliations and reasons; no private contact details."),
 ("Data availability", "Manuscript, Data and code section", "Public CC0 dataset cited; analysis at github.com/Benjaminotuya1/bounded-biomarker (blind_interval)."),
 ("Ethics", "Manuscript, Ethics statement", "Secondary analysis of public de-identified data; no new human or animal work."),
 ("Funding and conflict", "Manuscript", "No funding, no competing interests."),
 ("ORCID", "Entered in the submission system", "0009-0005-9583-6728."),
 ("Colour figures", "Free in the online version", "No colour charge requested; figures also readable in greyscale."),
]
tab = d.add_table(rows=1, cols=3)
tab.style = "Table Grid"
hdr = ["Item", "Where", "Status and note"]
for i, h in enumerate(hdr):
    c = tab.rows[0].cells[i]
    c.text = ""
    r = c.paragraphs[0].add_run(h)
    r.bold = True
    r.font.size = Pt(9)
for a, b, c in rows:
    row = tab.add_row().cells
    for i, txt in enumerate((a, b, c)):
        row[i].text = ""
        r = row[i].paragraphs[0].add_run(txt)
        r.font.size = Pt(9)
        if i == 0:
            r.bold = True

p2 = d.add_paragraph()
p2.paragraph_format.space_before = Pt(10)
r = p2.add_run("Before pressing submit: enter ORCID in the system, confirm the subscription route so no APC "
               "is charged, and check that the repository link resolves (folder blind_interval must be public).")
r.font.size = Pt(9.5)
d.save(os.path.join(PKG, "00_Submission_Checklist.docx"))

# ---------------------------------------------------------------- repo folder
BI = os.path.join(REPO, "blind_interval")
os.makedirs(os.path.join(BI, "figures"), exist_ok=True)
os.makedirs(os.path.join(BI, "results"), exist_ok=True)
for f in ("compute_improvements.py", "analyze_force_beta.py", "analyze_patients.py",
          "make_figures_p3.py", "build_p3.py", "verify_p3.py", "make_pkg_p3.py"):
    src = os.path.join(ROOT, f)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(BI, f))
for f in ("p3_numbers.json", "patient_curves.json", "p3_refs_order.json"):
    src = os.path.join(ROOT, "results", f)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(BI, "results", f))
for f in os.listdir(os.path.join(ROOT, "figures")):
    shutil.copy2(os.path.join(ROOT, "figures", f), os.path.join(BI, "figures", f))

readme = """# blind_interval — what a blind readout costs

Code and numbers for the manuscript *What a blind readout costs: dose resolution, charge
delivery and battery life in closed-loop neuromodulation* (Benjamin Goodluck Otuya).

## What is here

- `compute_improvements.py` — dose-resolution index, charge and battery arithmetic, human gain summary.
  Reads the dose-response curve from `../results/results.json` (Paper 1 of this repository) and the
  per-session fits in `results/patient_curves.json`. Writes `results/p3_numbers.json`.
- `analyze_force_beta.py`, `analyze_patients.py` — build the per-session fits from the public NEMAR
  dataset nm000405 (Merk et al., eLife 2022). The raw recordings are not redistributed here; download
  them from NEMAR with the manifest described in the manuscript.
- `make_figures_p3.py` — Figures 1-3.
- `build_p3.py` — assembles the manuscript; every number is read from `results/p3_numbers.json`.
- `verify_p3.py` — checks the manuscript against the numbers file (19 assertions).

## Reproduce

```
pip install numpy scipy matplotlib python-docx
python compute_improvements.py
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
"""
open(os.path.join(BI, "README.md"), "w", encoding="utf-8").write(readme)
open(os.path.join(BI, "requirements.txt"), "w", encoding="utf-8").write(
    "numpy\nscipy\nmatplotlib\npython-docx\n")
print("checklist + repo folder ready")
print(os.listdir(BI))
