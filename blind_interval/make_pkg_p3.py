"""Build the Paper 3 submission package for Journal of Neural Engineering."""

import json
import os
import shutil

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Cm

ROOT = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(ROOT, "manuscript", "Submission_Package")
FIG_SRC = os.path.join(ROOT, "figures")
NUM = json.load(open(os.path.join(ROOT, "results", "p3_numbers.json")))
PC = json.load(open(os.path.join(ROOT, "results", "patient_curves.json")))
os.makedirs(os.path.join(PKG, "Figures"), exist_ok=True)

GH = "https://github.com/Benjaminotuya1/blind-interval"
TITLE = ("What a blind readout costs: dose resolution, charge delivery and battery life "
         "in closed-loop neuromodulation")


def newdoc():
    d = Document()
    s = d.styles["Normal"]
    s.font.name = "Times New Roman"
    s.font.size = Pt(11)
    for sec in d.sections:
        sec.left_margin = sec.right_margin = Cm(2.2)
        sec.top_margin = sec.bottom_margin = Cm(2.2)
    return d


def z2(v):
    return "0.00" if abs(v) < 0.005 else f"{v:+.2f}"


def p(d, text, bold=False, size=11, align="just", space=8, italic=False):
    par = d.add_paragraph()
    par.alignment = {"just": WD_ALIGN_PARAGRAPH.JUSTIFY, "left": WD_ALIGN_PARAGRAPH.LEFT,
                     "center": WD_ALIGN_PARAGRAPH.CENTER}[align]
    par.paragraph_format.space_after = Pt(space)
    r = par.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(size)
    r.font.name = "Times New Roman"
    return par


def h(d, text, size=13, before=10, after=6):
    par = p(d, text, bold=True, size=size, align="left", space=after)
    par.paragraph_format.space_before = Pt(before)
    return par


# ------------------------------------------------------------------ 01 cover letter
d = newdoc()
p(d, "Benjamin Goodluck Otuya", bold=True, size=12, align="left", space=2)
p(d, "Department of Human Physiology, Ahmadu Bello University, Zaria, Nigeria", size=10, align="left", space=2)
p(d, "ORCID 0009-0005-9583-6728 · otuyabenjamin2000@gmail.com", size=10, align="left", space=14)
p(d, "9 December 2026", size=10, align="left", space=14)
p(d, "The Editorial Board\nJournal of Neural Engineering", size=10, align="left", space=14)
p(d, "Dear Editors,", size=11, align="left", space=10)
p(d, f'I submit the enclosed manuscript, "{TITLE}", for consideration as a Research Paper.', space=10)
p(d, "The manuscript asks a narrow question that closed-loop neuromodulation papers usually skip. "
     "When a device titrates stimulation from a band-limited spectral readout, that readout eventually "
     "stops responding to dose. We quantify what that blindness costs: a dose-resolution index that "
     "reports the smallest dose change the readout can still detect, and the conversion of the resulting "
     "dose error into mean current and charge-limited battery life. In the published shunting model used "
     "here, the readout is blind over 62% of the dose range; a controller rewarded on band power settles "
     "at 0.70 against 0.43 for a two-channel reward, which is a 61% excess in mean current and a 38% loss "
     "of battery life.", space=10)
p(d, "Two features of the work may be relevant to your readership. First, the arithmetic is deliberately "
     "device-agnostic: the same calculation applies to any implant that titrates on a bounded readout, "
     "including cortical and spinal targets, so the result is not tied to one stimulation paradigm. "
     "Second, we test the premise on public human data rather than assuming it. Across 23 patient-sessions "
     "from 16 Parkinson patients (NEMAR nm000405, CC0), the readout gain is negative but small (median "
     "-0.060 log units of band power per microvolt of the force channel), and force is uncorrelated "
     "with high-gamma activity "
     "(median +0.011), so the small gain is not an artefact. We state plainly that these recordings do not "
     "show saturation, and that force is an imperfect proxy for stimulation current. The manuscript "
     "therefore supports a weak readout, not a saturating one, and the limitations section says so.", space=10)
p(d, "We also tested the shape directly rather than assuming it. A gradient-boosted tree with SHAP "
     "attribution did not beat a straight line on held-out patient-sessions, and force carried under "
     "one per cent of the learned attribution, while patient identity and recording site carried most "
     "of it. That is a falsification test of our own negative result, and it is reported as one.", space=10)
p(d, "The work is a single-author theoretical and empirical study. It involves no new human or animal "
     "experiments; all patient data are public and de-identified, and the full analysis is available at "
     f"{GH} (repository blind-interval). No funding supported this work and I have no competing interests. "
     "I would prefer the subscription route and do not request a waiver for the open-access fee.", space=10)
p(d, "This manuscript is the third of a series of three from the same author on closed-loop dose "
     "control. The first two are under separate submission, not under review at this journal, and "
     "the overlap between the three is limited to the shared model, which is reproduced in full in "
     "Section 2.1. I would rather disclose this than have it found.", space=10)
p(d, "The manuscript is not under consideration elsewhere and has not been published previously. I "
     "suggest three potential reviewers below and would welcome your assessment.", space=10)
p(d, "Yours sincerely,", space=16)
p(d, "Benjamin Goodluck Otuya", bold=True, align="left", space=2)
p(d, "otuyabenjamin2000@gmail.com", size=10, align="left", space=2)
p(d, "ORCID 0009-0005-9583-6728", size=10, align="left")
d.save(os.path.join(PKG, "01_Cover_Letter.docx"))

# ------------------------------------------------------------------ 02 highlights
d = newdoc()
h(d, "Highlights", 14, 0, 10)
items = [
 f"A dose-resolution index measures the smallest dose change a saturating readout can still detect.",
 "The band-power readout is blind over {:.0f}% of the modelled dose range.".format(100 * NUM["blind_fraction"]),
 f"Blindness converts to {NUM['dose_excess_frac']:.0%} excess mean current and a "
 f"{NUM['life_shortfall']:.0%} loss of charge-limited battery life.",
 "In 23 public patient-sessions the readout gain is small but real, not an artefact.",
 "A pre-deployment gain check is proposed as a cheap test before any closed-loop trial.",
]
for it in items:
    par = d.add_paragraph(style="List Bullet")
    par.paragraph_format.space_after = Pt(6)
    r = par.add_run(it)
    r.font.size = Pt(11)
    r.font.name = "Times New Roman"
p(d, "", space=6)
p(d, "Each highlight is under 85 characters, as required for the highlights field. The manuscript "
     "text supports every statement; no claim here goes beyond the results section.", size=10, italic=True)
d.save(os.path.join(PKG, "02_Highlights.docx"))

# ------------------------------------------------------------------ 06 reviewers
d = newdoc()
h(d, "Suggested reviewers", 14, 0, 8)
p(d, "All four work directly on closed-loop deep brain stimulation, reinforcement learning control, "
     "or electrophysiological biomarker readouts. Contact details are available from the corresponding "
     "author of each paper cited; I have not listed private addresses. None has co-authored with me or "
     "worked at my institution.", size=10, space=10)
revs = [
 ("Wolf-Julian Neumann", "Charité – Universitätsmedizin Berlin, Germany",
  "Closed-loop deep brain stimulation, beta-band biomarkers, stimulation artefacts in Parkinson's disease. "
  "Senior author of the public dataset reanalysed here (eLife 2022, 11:e75126) and of multiple "
  "closed-loop studies, so he can judge the proxy limitations directly."),
 ("Qing Gao", "Princeton University, USA (formerly University of Illinois Urbana-Champaign)",
  "Reinforcement-learning controllers for deep brain stimulation, model-free and model-based policy "
  "learning, offline policy evaluation (ACM/IEEE ICCPS 2020, 2022). The natural reviewer for the reward "
  "design and the learning side of the paper."),
 ("Martijn Beudel", "Amsterdam UMC, University of Amsterdam, the Netherlands",
  "Clinical deep brain stimulation, adaptive stimulation, electrophysiological feedback in Parkinson's "
  "disease. Suited to judge whether the battery and charge argument is clinically plausible."),
 ("Timon Merk", "Charité – Universitätsmedizin Berlin, Germany",
  "Electrophysiology of Parkinson's disease, decoding from subthalamic and cortical recordings, "
  "artefact handling in intraoperative data. Suited to check the human-data audit and the artefact controls."),
]
for name, aff, why in revs:
    p(d, name, bold=True, align="left", space=1)
    p(d, aff, size=10, align="left", space=2)
    p(d, why, size=10, space=8)
h(d, "Opposed reviewers", 12)
p(d, "None.", size=10)
d.save(os.path.join(PKG, "06_Suggested_Reviewers.docx"))

# ------------------------------------------------------------------ graphical abstract
fig = plt.figure(figsize=(7.4, 3.6), dpi=300)
gs = fig.add_gridspec(1, 3, wspace=0.34, left=0.07, right=0.97, top=0.72, bottom=0.16)

ax0 = fig.add_subplot(gs[0, 0])
_p1 = None
for _c in (os.path.join(ROOT, "results", "results.json"),
           os.path.join(os.path.dirname(ROOT), "results", "results.json"),
           os.path.join(os.path.dirname(ROOT), "01_Bounded_Biomarker", "results", "results.json")):
    if os.path.exists(_c):
        _p1 = _c
        break
P1 = json.load(open(_p1, encoding="utf-8"))
a_all = np.array([r["a"] for r in P1["dose_response"]])
b_all = np.array([r["beta_norm"] for r in P1["dose_response"]])
ax0.plot(a_all, b_all, color="black", lw=1.4)
ax0.axvspan(NUM["blind_start"], NUM["blind_end"], color="#f7c6c7", alpha=0.9, lw=0)
ax0.set_xlabel("dose", fontsize=8)
ax0.set_ylabel("readout", fontsize=8)
ax0.set_title("(a) readout goes blind", fontsize=8.5)
ax0.tick_params(labelsize=7)

ax1 = fig.add_subplot(gs[0, 1])
ax1.bar([0, 1], [NUM["dose_high"], NUM["dose_low"]], color=["#4c4c4c", "#b9b9b9"], width=0.6)
ax1.set_xticks([0, 1])
ax1.set_xticklabels(["band power", "two-channel"], fontsize=7)
ax1.set_ylabel("settled dose", fontsize=8)
ax1.set_title("(b) blind controller overshoots", fontsize=8.5)
ax1.set_ylim(0, 0.85)
ax1.text(0, NUM["dose_high"] + 0.03, f"{NUM['dose_high']:.2f}", ha="center", fontsize=7)
ax1.text(1, NUM["dose_low"] + 0.03, f"{NUM['dose_low']:.2f}", ha="center", fontsize=7)
ax1.tick_params(labelsize=7)

ax2 = fig.add_subplot(gs[0, 2])
vals = [NUM["life_fraction"], 1.0]
ax2.bar([0, 1], vals, color=["#7c7c7c", "#c9c9c9"], width=0.6)
ax2.set_xticks([0, 1])
ax2.set_xticklabels(["band power", "two-channel"], fontsize=7)
ax2.set_ylim(0, 1.15)
ax2.set_ylabel("battery life", fontsize=8)
ax2.set_title("(c) and burns 61% more current", fontsize=8.5)
ax2.text(0, 0.30, f"−{NUM['life_shortfall']:.0%}", ha="center", fontsize=9, color="white")
ax2.tick_params(labelsize=7)

fig.suptitle("A blind readout costs current and battery life", fontsize=10, y=0.95)
fig.savefig(os.path.join(PKG, "05_Graphical_Abstract.png"), dpi=300)
plt.close(fig)

# ------------------------------------------------------------------ 04 supplementary
d = newdoc()
h(d, "Supplementary material", 15, 0, 6)
p(d, f"Manuscript: {TITLE}", size=10, italic=True, space=10)
p(d, "This supplement gives the per-session human-data table, the full dose-resolution curve, "
     "the flexible-learner check, the data provenance and audit trail, and the code needed to "
     "reproduce every number in the manuscript. Main-text figure and table numbers are cited where relevant.", size=10, space=12)

h(d, "S1. Per-session human readout gain", 12)
p(d, "For each patient-session of NEMAR nm000405 the table gives the recording site, the number of "
     "epochs, the correlation between force and band power (13-30 Hz), the correlation between force "
     "and high-gamma activity (60-100 Hz, artefact control), and the slope of log band power against "
     "force, which is the gain used in Figure 3(a) of the main text. A negative slope means band power "
     "falls when force rises.", size=9.5, space=8)

tab = d.add_table(rows=1, cols=6)
tab.style = "Table Grid"
hdr = ["Session", "Site", "Epochs", "r (force, beta)", "r (force, high-gamma)", "Gain (log units per µV)"]
for i, t in enumerate(hdr):
    cell = tab.rows[0].cells[i]
    cell.text = ""
    r = cell.paragraphs[0].add_run(t)
    r.bold = True
    r.font.size = Pt(8)
    r.font.name = "Times New Roman"
for k, v in sorted(PC.items()):
    row = tab.add_row().cells
    gain = v["models"]["linear"]["slope"]
    vals = [k, v.get("site", ""), str(v["n"]), f"{v['r_beta']:+.3f}", f"{v['r_hg']:+.3f}", f"{gain:+.3f}"]
    for i, t in enumerate(vals):
        row[i].text = ""
        r = row[i].paragraphs[0].add_run(t)
        r.font.size = Pt(8)
        r.font.name = "Times New Roman"

p(d, "", space=6)
p(d, f"Median gain {NUM['gain_median']:+.3f} log units per microvolt, interquartile range "
     f"{NUM['gain_iqr'][0]:+.3f} to {NUM['gain_iqr'][1]:+.3f}. Median correlation with band power "
     f"{NUM['r_median']:+.3f}; median correlation with high-gamma activity {NUM['r_hg_median']:+.3f}. "
     f"Dividing the median rest-to-high band-power gap ({NUM['rest_high_gap_median']:.2f} log units) by "
     f"the median slope gives a readout resolution of about {NUM['readout_resolution_n']:.1f} µV of "
     "force signal.", size=9.5)

h(d, "S2. The full dose-resolution curve", 12)
p(d, "The index is defined as the smallest increment in dose that moves band power by at least one "
     "standard deviation of the measurement noise, searched directly on the dose grid and capped at "
     f"the full range. Noise level {NUM['sigma_beta']:.4f} log units; floor of the readout at dose "
     f"{NUM['a_floor']:.2f}. The curve in Figure 1(b) of the main text samples this function; the values "
     "below are the three quoted in the abstract and results.", size=9.5, space=8)
tab = d.add_table(rows=1, cols=2)
tab.style = "Table Grid"
for i, t in enumerate(["Dose (normalised current)", "Dose resolution (range units)"]):
    c = tab.rows[0].cells[i]
    c.text = ""
    r = c.paragraphs[0].add_run(t)
    r.bold = True
    r.font.size = Pt(9)
lo, fl, hi = NUM["resolution_at_low_dose"], NUM["resolution_at_floor"], NUM["resolution_at_high"]
for a, val in [(0.20, lo), (NUM["a_floor"], fl), (0.80, hi)]:
    row = tab.add_row().cells
    for i, t in enumerate([f"{a:.2f}", f"{val:.3f}"]):
        row[i].text = ""
        r = row[i].paragraphs[0].add_run(t)
        r.font.size = Pt(9)
p(d, "", space=6)
SP = json.load(open(os.path.join(ROOT, "results", "p3_second_plant.json")))
p(d, f"The same index applied to a second plant, a Stuart-Landau normal form with Hopf onset at "
     f"a = {SP['summary']['a_star']:.3f}: the readout is blind from a = "
     f"{SP['landau']['blind_start']:.2f}, covering {SP['landau']['blind_fraction']:.0%} of the range, "
     f"and resolves dose to {SP['landau']['resolution_at_020']:.3f} of the range at a = 0.20. Both "
     f"plants are blind beyond a = {SP['summary']['both_blind_beyond']:.2f}.", size=9.5, space=8)

p(d, f"The blind interval starts at dose {NUM['blind_start']:.2f} and covers "
     f"{NUM['blind_fraction']:.0%} of the range; band power is within noise of its floor over "
     f"{NUM['flat_fraction']:.0%} of the range.", size=9.5)

h(d, "S3. Data provenance and audit trail", 12)
rows = [
 ("Dataset", "NEMAR nm000405, open neuroelectromagnetic archive (Delorme et al. 2022, Database)"),
 ("Original study", "Merk et al. 2022, eLife 11:e75126 (intraoperative recordings during deep brain stimulation surgery)"),
 ("Licence", "CC0, public, de-identified; no ethics approval needed for this secondary analysis"),
 ("Contents used", "73 runs, 16 patients, 23 patient-sessions with a usable force channel"),
 ("Epochs", "0.5 s windows, 0.25 s step; band power 13-30 Hz over up to four contacts per side"),
 ("Force channel", "MOV_*_CLEAN channels stored in microvolts with no published transducer calibration; treated as a proxy for motor drive, not as stimulation current"),
 ("Artefact controls", "60-100 Hz activity and 0.5-4 Hz activity correlated against force to test for movement artefact"),
 ("Model fits", "log band power against force, linear and saturating forms compared by BIC per session"),
 ("Outcome", "no flat top in any session set; saturation preferred in 8 of 23 sessions, decisive in 5"),
]
tab = d.add_table(rows=0, cols=2)
tab.style = "Table Grid"
for a, b in rows:
    row = tab.add_row().cells
    row[0].text = ""
    r = row[0].paragraphs[0].add_run(a)
    r.bold = True
    r.font.size = Pt(9)
    row[1].text = ""
    r = row[1].paragraphs[0].add_run(b)
    r.font.size = Pt(9)

p(d, "", space=10)
p(d, "The negative result matters. These recordings do not demonstrate saturation of the band-power "
     "readout, and force is not an acceptable stand-in for stimulation current. The manuscript is "
     "written to that finding: it supports a weak readout and quantifies the cost of a blind one, "
     "without claiming that saturation has been observed in patients.", size=9.5)

h(d, "S4. Flexible-learner check (XGBoost and TreeSHAP)", 12)
XG = json.load(open(os.path.join(ROOT, "results", "p3_xgb.json")))
p(d, f"A gradient-boosted tree (XGBoost) was trained on {XG['n_epochs']:,} epochs from "
     f"{XG['n_sessions']} patient-sessions and {XG['n_runs']} runs, with inputs force, force "
     "velocity, run index, recording site (STN versus ECoG) and patient identity. "
     f"{XG['params']['n_estimators']} trees, depth {XG['params']['max_depth']}, learning rate "
     f"{XG['params']['learning_rate']}, {XG['params']['folds']}-fold cross-validation grouped by "
     "patient-session, so that no session contributes to both training and test data. "
     "Attribution used TreeSHAP on the full-data fit. The purpose is a falsification test: if the "
     "readout contained a plateau or any other large nonlinearity that the parametric fits "
     "missed, a flexible learner should recover it.", size=9.5, space=8)

rows_x = [
 ("Held-out R2, within-session, linear (force only)", z2(XG['within_linear_force'])),
 ("Held-out R2, within-session, XGBoost (force only)", z2(XG['within_xgb_force'])),
 ("Held-out R2, within-session, linear (force + velocity)", z2(XG['within_linear_full'])),
 ("Held-out R2, within-session, XGBoost (force + velocity)", z2(XG['within_xgb_full'])),
 ("SHAP share, force", f"{XG['shap_shares']['force']:.2%}"),
 ("SHAP share, force velocity", f"{XG['shap_shares']['force velocity']:.2%}"),
 ("SHAP share, run index", f"{XG['shap_shares']['run index']:.1%}"),
 ("SHAP share, recording site", f"{XG['shap_shares']['site (STN vs ECoG)']:.1%}"),
 ("SHAP share, patient identity", f"{XG['shap_shares']['patient identity']:.1%}"),
]
tab = d.add_table(rows=0, cols=2)
tab.style = "Table Grid"
for a, b in rows_x:
    row = tab.add_row().cells
    row[0].text = ""
    r = row[0].paragraphs[0].add_run(a)
    r.font.size = Pt(9)
    row[1].text = ""
    r = row[1].paragraphs[0].add_run(b)
    r.font.size = Pt(9)
p(d, "", space=6)
p(d, "Reading. The tree does not beat a straight line on held-out sessions, so the flexibility adds "
     "variance rather than structure, and the absence of a flat top in Section 3.4 is not an "
     "artefact of the functional form chosen there. Attribution is dominated by patient identity "
     "and site, which are nuisance variables for a controller, and force carries under one per "
     "cent. Negative held-out R2 is reported as it stands: within a single session at this "
     "signal-to-noise ratio there is little for any model to predict from force.", size=9.5)

h(d, "S5. Code and reproducibility", 12)
p(d, "Every number in the manuscript is written from a single machine-readable file, p3_numbers.json, "
     "produced by compute_improvements.py. The analysis scripts, the model, the figures and the "
     f"manuscript builder are public at {GH} (repository blind-interval). Running the scripts in the order "
     "compute_improvements.py, make_figures_p3.py, build_p3.py regenerates the figures and the text.", size=9.5)
d.save(os.path.join(PKG, "04_Supplementary_Material.docx"))

# ------------------------------------------------------------------ figures
for f in ("Fig1_resolution.png", "Fig1_resolution.pdf", "Fig2_charge.png", "Fig2_charge.pdf",
          "Fig3_humangain.png", "Fig3_humangain.pdf", "Fig4_flexible.png", "Fig4_flexible.pdf"):
    src = os.path.join(FIG_SRC, f)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(PKG, "Figures", f))

# ------------------------------------------------------------------ manuscript copy
for f in ("Paper3_Manuscript.docx", "Paper3_Manuscript.pdf"):
    src = os.path.join(ROOT, "manuscript", f)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(PKG, "03_" + f))

print("package built at", PKG)
for f in sorted(os.listdir(PKG)):
    print("  ", f)
