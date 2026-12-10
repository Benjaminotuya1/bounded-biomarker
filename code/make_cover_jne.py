"""Cover letter addressed to the Journal of Neural Engineering (IOP).

Writes manuscript/_source/Cover_Letter.docx and its PDF. The letter states
only what the manuscript shows: a simulation without human data, three
propositions, three controllers, one design rule. Nothing here should be
read as a claim about patients.
"""
import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SRC = os.path.join(ROOT, "manuscript", "_source")
os.makedirs(SRC, exist_ok=True)
OUT = os.path.join(SRC, "Cover_Letter.docx")

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)
for s in doc.sections:
    s.top_margin = Inches(1.0)
    s.bottom_margin = Inches(1.0)
    s.left_margin = Inches(1.0)
    s.right_margin = Inches(1.0)


def para(text, space_after=8, italic=False, bold=False, size=11):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.italic = italic
    r.bold = bold
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


para("10 December 2026", space_after=14)
para("The Editor-in-Chief", space_after=0)
para("Journal of Neural Engineering", space_after=0)
para("IOP Publishing", space_after=14)
para("Dear Editor,", space_after=10)

para("Please consider the enclosed manuscript, \u201cA reward built on a saturating "
     "biomarker cannot specify a stimulation dose: band-limited power as a control "
     "objective in closed-loop neuromodulation\u201d, for publication in Journal of "
     "Neural Engineering as a Paper.")

para("Adaptive deep-brain stimulation sets amplitude from a band-limited biomarker, "
     "in practice beta-band power, and the next generation of controllers is trained "
     "on a reward that falls as that power falls. Band power cannot fall below the "
     "recording floor. We asked what that bound does to the set of doses such a "
     "controller can distinguish, and the answer is not that it blurs the choice but "
     "that it removes it. Beta power reaches the floor at 36% of the dose range, and "
     "across the remaining 65% the reward is identical while broadband activity "
     "continues to fall, by 37-fold. Inside that region 13 of 20 doses are optimal "
     "for the objective, and an agent trained on it settles at 0.70 of maximum "
     "amplitude with a third of its occupancy in deep suppression.")

para("Three propositions are proved for any reward of the form R = \u2212b(a) with b "
     "saturating, then tested in a delay-coupled two-population rate model with "
     "intensity-dependent shunting, across 26 stimulation levels. The failure is "
     "attributed to the objective rather than to the learner, and this is shown with "
     "two non-learning controllers: a memoryless proportional loop tracked each "
     "patient\u2019s requirement almost exactly (r = 1.00), whereas the same loop with "
     "integral action drove every patient to the ceiling. Memory, not intelligence, "
     "is the distinguishing variable, which is a practical statement about how such "
     "devices should be built.")

para("For the journal\u2019s readership in neuromodulation and neural control, the "
     "contribution is a design rule rather than a result about one disease: a "
     "saturating biomarker cannot be the sole objective for dose selection, and must "
     "be paired with a term that does not saturate. The same geometry applies "
     "wherever a closed-loop device is rewarded on a quantity bounded below by its "
     "own measurement noise.")

para("The work is entirely computational and claims no human data. The manuscript "
     "states the recordings that would be required to test its predictions rather "
     "than implying that they exist, and it reports the model settings that were "
     "tried and rejected before the reported one was adopted. It has not been "
     "published and is not under consideration elsewhere. The author is the sole "
     "contributor, received no funding, and has no competing interests.")

para("The simulation code, the figure scripts and the single results file from "
     "which every number in the text is generated are archived at "
     "https://github.com/Benjaminotuya1/bounded-biomarker and also accompany the "
     "submission. No number in the manuscript is typed by hand: an automated check "
     "of 97 assertions regenerates each value from that file and fails the build "
     "if the text disagrees.")

para("I would be glad to suggest reviewers with expertise in adaptive deep-brain "
     "stimulation, closed-loop control of neuromodulation, and reward design in "
     "reinforcement learning, if that would assist you.")

para("Thank you for your consideration.", space_after=14)
para("Yours sincerely,", space_after=24)
para("Benjamin Goodluck Otuya", bold=True, space_after=0)
para("Department of Human Physiology, Ahmadu Bello University, Zaria, Nigeria", space_after=0)
para("ORCID: 0009-0005-9583-6728", space_after=0)
para("Email: otuyabenjamin2000@gmail.com", space_after=0)

doc.save(OUT)
print("saved", OUT)

pdf = OUT.replace(".docx", ".pdf")
import win32com.client as win32
word = win32.Dispatch("Word.Application")
word.Visible = False
try:
    d = word.Documents.Open(OUT, ReadOnly=False)
    d.SaveAs(pdf, FileFormat=17)
    d.Close(False)
finally:
    try:
        word.Quit()
    except Exception:
        pass
print("pdf", pdf, os.path.exists(pdf))
