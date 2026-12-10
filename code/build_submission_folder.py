"""Assemble the submission as a FOLDER of separate files, the way an
editorial office expects to receive it: cover letter, highlights, manuscript,
supplementary material, graphical abstract, high-resolution figures, and an
upload checklist. Nothing is merged.

Run after build_manuscript.py, build_si.py, export_pdf.py.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MS = os.path.join(ROOT, "manuscript")
SRC = os.path.join(MS, "_source")
OUT = os.path.join(MS, "Submission_Package")
FIG = os.path.join(ROOT, "figures")

# source name -> name the editorial office sees
DOCS = [
    ("Cover_Letter.docx", "01_Cover_Letter.docx"),
    ("Manuscript_v2.docx", "03_Manuscript.docx"),
    ("Supplementary_v2.docx", "04_Supplementary_Material.docx"),
]
PDFS = [
    ("Cover_Letter.pdf", "01_Cover_Letter.pdf"),
    ("Manuscript_v2.pdf", "03_Manuscript.pdf"),
    ("Supplementary_v2.pdf", "04_Supplementary_Material.pdf"),
]
FIGS = ["Fig1_dose_response.png", "Fig1_dose_response.pdf",
        "Fig2_two_states.png", "Fig2_two_states.pdf",
        "Fig3_policy.png", "Fig3_policy.pdf"]


def find(name):
    for d in (MS, SRC):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


os.makedirs(OUT, exist_ok=True)
figdir = os.path.join(OUT, "Figures")
os.makedirs(figdir, exist_ok=True)

for src_name, dst_name in DOCS:
    shutil.copy2(find(src_name), os.path.join(OUT, dst_name))
    print("docx:", dst_name)
for src_name, dst_name in PDFS:
    shutil.copy2(find(src_name), os.path.join(OUT, dst_name))
    print("pdf :", dst_name)
for f in FIGS:
    shutil.copy2(os.path.join(FIG, f), os.path.join(figdir, f))
print("figures:", len(FIGS), "files")

shutil.copy2(os.path.join(MS, "Graphical_Abstract.png"),
             os.path.join(OUT, "05_Graphical_Abstract.png"))
print("graphical abstract copied")

CHECKLIST = """SUBMISSION CHECKLIST - Journal of Neural Engineering (IOP Publishing)
Manuscript: A reward built on a saturating biomarker cannot specify a stimulation dose
Author: Benjamin Goodluck Otuya (sole author)
Article type: Paper (limit 12 000 words / 14 journal pages; this manuscript 6 980 words)

Upload order in the IOP ScholarOne portal (mc04.manuscriptcentral.com/jne-iop)
---------------------------------------------------------------------------
1. 01_Cover_Letter.docx          Item type "Cover Letter"
2. 03_Manuscript.docx            Item type "Main Document". One file:
                                 title page, structured abstract
                                 (Objective / Approach / Significance),
                                 body in IMRaD order, figures embedded,
                                 tables, declarations, references.
3. 04_Supplementary_Material.docx  Item type "Supplementary Material".
                                 IOP assigns a DOI to this file, so the
                                 required title (<=30 characters) and
                                 description (<=30 words) are printed on
                                 its first page.
4. 05_Graphical_Abstract.png     Optional at JNE; supply only if the portal
                                 offers the field. 1328 x 531 px.
5. Figures/                      Not uploaded on first submission because
                                 the figures are embedded in the manuscript.
                                 Kept for revision and production: 400 dpi
                                 PNG plus vector PDF.

No Highlights file: JNE does not use highlights, unlike Elsevier journals.

Before pressing Submit
----------------------
[ ] Structured abstract: Objective / Approach / Significance, 282 words
[ ] Six keywords entered in the portal
[ ] ORCID 0009-0005-9583-6728 entered
[ ] Affiliation: Department of Human Physiology, Ahmadu Bello University,
    Zaria, Nigeria
[ ] Data availability statement names the repository
    https://github.com/Benjaminotuya1/bounded-biomarker
[ ] Figures cited in numerical order in the text
[ ] Three suggested reviewers with institutional e-mail addresses
[ ] Read 03_Manuscript.pdf end to end

Numbers in the manuscript come from results/results.json and are checked by
analysis/verify.py (97 assertions). Do not edit numbers in the docx by hand.
"""


with open(os.path.join(OUT, "00_Submission_Checklist.txt"), "w",
          encoding="utf-8") as f:
    f.write(CHECKLIST)
print("checklist written")

print("\nSubmission_Package now:")
for root, _, files in os.walk(OUT):
    level = root.replace(OUT, "").count(os.sep)
    print("  " * level + os.path.basename(root) + "/")
    for fl in sorted(files):
        print("  " * (level + 1) + fl)
