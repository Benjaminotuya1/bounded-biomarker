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
    ("Highlights.docx", "02_Highlights.docx"),
    ("Manuscript_v2.docx", "03_Manuscript.docx"),
    ("Supplementary_v2.docx", "04_Supplementary_Material.docx"),
]
PDFS = [
    ("Cover_Letter.pdf", "01_Cover_Letter.pdf"),
    ("Highlights.pdf", "02_Highlights.pdf"),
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

CHECKLIST = """SUBMISSION CHECKLIST
Manuscript: A reward built on a saturating biomarker cannot specify a stimulation dose
Author: Benjamin Goodluck Otuya (sole author)
Target: Journal of Neuroscience Methods (Elsevier)

Upload order in Editorial Manager
--------------------------------
1. 01_Cover_Letter.docx          Cover letter, item type "Cover Letter"
2. 03_Manuscript.docx            Main document, item type "Manuscript"
                                 (title page, structured abstract, body,
                                  figures embedded, tables, declarations,
                                  references - one file, as Elsevier asks)
3. 04_Supplementary_Material.docx  Item type "Supplementary Material"
                                 (five tables S1-S5)
4. 02_Highlights.docx            Only if the journal asks separately;
                                 the same five bullets also appear inside
                                 the manuscript. Maximum 85 characters each.
5. 05_Graphical_Abstract.png     Item type "Graphical Abstract"
                                 1328 x 531 px, above the Elsevier minimum
                                 of 1328 x 531 px at 300 dpi
6. Figures/                      Not normally uploaded on first submission,
                                 because the figures are embedded in the
                                 manuscript. They are supplied here so that a
                                 revision or production request is answered in
                                 one step: 400 dpi PNG plus vector PDF.

Before pressing Submit
----------------------
[ ] Repository pushed and the URL in "Data and code availability" resolves
[ ] Three suggested reviewers entered, with real e-mail addresses
[ ] ORCID 0009-0005-9583-6728 entered in the submission system
[ ] Affiliation checked: Department of Human Physiology,
    Ahmadu Bello University, Zaria, Nigeria
[ ] Read the proof PDF end to end (03_Manuscript.pdf)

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
