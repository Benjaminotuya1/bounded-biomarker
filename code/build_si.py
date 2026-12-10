"""
Build the Supplementary Material file for Paper 1.

Everything tabulated here is read from results/results.json: the supplementary
file is a view of the same numbers as the manuscript, not a second source.
"""
import json
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
RES = os.path.join(ROOT, "results")
OUT = os.path.join(ROOT, "manuscript")

D = json.load(open(os.path.join(RES, "results.json")))
S, PAR, ROWS = D["summary"], D["params"], D["dose_response"]
ROB, BASE = D["robustness"], D["baselines"]

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(5)

sec = doc.sections[0]
sec.page_width = Inches(8.27)
sec.page_height = Inches(11.69)
for e in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
    setattr(sec, e, Inches(0.9))


def head(t, lvl=1):
    h = doc.add_heading(t, level=lvl)
    h.paragraph_format.space_before = Pt(10)
    h.paragraph_format.space_after = Pt(4)
    return h


def para(t, size=10, italic=False):
    p = doc.add_paragraph()
    r = p.add_run(t)
    r.font.size = Pt(size)
    r.italic = italic
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def table(header, rows, widths=None, size=8):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(size)
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            rr = cells[i].paragraphs[0].add_run(str(v))
            rr.font.size = Pt(size)
            cells[i].paragraphs[0].alignment = (WD_ALIGN_PARAGRAPH.LEFT if i == 0
                                                else WD_ALIGN_PARAGRAPH.CENTER)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.0
    return t


# ---------------------------------------------------------------------- title
p = doc.add_paragraph()
r = p.add_run("Supplementary material")
r.bold = True
r.font.size = Pt(14)

p = doc.add_paragraph()
r = p.add_run("A reward built on a saturating biomarker cannot specify a "
              "stimulation dose: band-limited power as a control objective "
              "in closed-loop neuromodulation")
r.italic = True
r.font.size = Pt(11)

p = doc.add_paragraph()
r = p.add_run("Benjamin Goodluck Otuya, Department of Human Physiology, "
              "Ahmadu Bello University, Zaria, Nigeria")
r.font.size = Pt(9.5)

para("Description. Numerical basis of the main text: five generated tables, one per figure and per calibration claim.", size=9.5)

para("This supplement contains the complete numerical basis of the main text. "
     "Every table is generated directly from the results file produced by the "
     "simulation, so that a reader can check any reported value without "
     "re-running the code. Section S1 records how the model was calibrated and "
     "which parameter settings were rejected before the reported one was "
     "adopted.", italic=True, size=9.5)

# ------------------------------------------------------------------------- S1
head("S1. Model calibration record", 1)
para("The reported parameter set was not the first tried. Four settings were "
     "tested and rejected, and the reason for each rejection is recorded here so "
     "that the final choice is not presented as arbitrary. All four were rejected "
     "because they could not produce the object the paper needs: a rhythm whose "
     "measured power falls to a floor gradually, over a usable range of "
     "intensities, while the surrounding activity continues to change.")

para("First, high-frequency pulsatile stimulation at 130 Hz with a duty cycle of "
     "1e-4 was tried as the suppression mechanism. At an amplitude of 0.8 the "
     "rhythm was abolished abruptly between adjacent amplitude settings, leaving "
     "no graded region in which a dose-response could be measured. The "
     "representation was therefore abandoned in favour of a conductance.")

para("Second, strong self-excitation (wEE of 8 or above) was tried. The sigmoid "
     "then saturates and the network settles to a fixed point rather than "
     "oscillating, so no rhythm exists to suppress.")

para("Third, multiplicative jitter of the delayed self-excitatory term, "
     "wEE E(t-delta) (1 + rho xi), was tried. Oscillation survived only for rho "
     "below roughly 0.16, and above that value the rhythm collapsed abruptly "
     "rather than declining. The transition was too sharp to measure a plateau.")

para("Fourth, additive input noise was tried. This preserved the oscillation "
     "frequency cleanly and gave a monotone decay of beta power, but it also drove "
     "mean activity down in step with beta power, so that no pair of doses "
     "existed with equal biomarker and unequal state. The contrast in the "
     "final model is between beta power, which falls to a floor, and broadband "
     "activity, which falls by a factor of "
     f"{D['pair'][0]['sd_norm']/D['pair'][1]['sd_norm']:.0f} across the same "
     "interval; the noise variant produced a contrast of about 2.5-fold.")

para("The adopted setting uses an intensity-dependent shunt, g = 1 + Ks a, with "
     f"Ks = {PAR['K_SHUNT']}. This is the setting in which the two measured "
     "quantities separate most strongly, and it is the setting in which the "
     "relocation of the peak frequency occurs inside the usable dose range, "
     "which is the phenomenon the main text reports.")

# ------------------------------------------------------------------------- S2
head("S2. Complete dose-response (Table S1)", 1)
para("All 26 intensities, in steps of 0.04. Beta and broadband power are "
     "normalised to the unstimulated network. h is the standard deviation of the "
     "excitatory population rate, the non-saturating term in R2 of the main text, "
     "normalised to its unstimulated value; broadband power is the measured "
     "2-100 Hz total, which carries a noise floor of its own. Output is the mean "
     "excitatory activity; peak is the dominant frequency between 2 and 100 Hz "
     "for the first seed.", size=9, italic=True)
rows = []
for r in ROWS:
    rows.append([f"{r['a']:.2f}", f"{r['beta_norm']:.4f}", f"{r['beta_sd']:.4f}",
                 f"{r['broadband_norm']:.4f}", f"{r['sd_norm']:.4f}",
                 f"{r['output_norm']:.3f}", f"{r['peak_hz']:.1f}"])
table(["a", "Beta", "SD of beta", "Broadband power", "h (amplitude)",
       "Mean output", "Peak (Hz)"], rows, size=7.5)

# ------------------------------------------------------------------------- S3
head("S3. Seed-level variability (Table S2)", 1)
para("Beta power for each intensity, given as mean and standard deviation "
     "across the three simulation seeds. The standard deviation is the quantity "
     "reported as SD of beta in Table S1 and is the basis of every error statement in the main "
     "text.", size=9, italic=True)
rows = []
for r in ROWS:
    rows.append([f"{r['a']:.2f}", f"{r['beta_norm']:.4f}", f"{r['beta_sd']:.4f}"])
table(["a", "Beta mean", "Beta SD (3 seeds)"], rows, size=8)

# ------------------------------------------------------------------------- S4
head("S4. Parameter set (Table S3)", 1)
params = [
    ("Time step dt", f"{PAR['DT']*1e3:.2f} ms", "forward Euler"),
    ("Membrane time constant tau", f"{PAR['TAU_MS']:.0f} ms", "both populations"),
    ("Conduction delay delta", f"{PAR['DELAY_MS']:.0f} ms", "self-excitatory loop"),
    ("Gain K of the sigmoid", f"{PAR['K_SIG']:.0f}", "threshold nonlinearity"),
    ("Threshold theta", f"{PAR['THETA']}", "half-activation"),
    ("Constant drive P0", f"{PAR['P0']}", "background input"),
    ("Excitatory self-coupling wEE", f"{PAR['W_EE']}", "sets the limit cycle"),
    ("Excitatory to inhibitory wEI", f"{PAR['W_EI']}", ""),
    ("Inhibitory to excitatory wIE", f"{PAR['W_IE']}", ""),
    ("Inhibitory self-coupling wII", f"{PAR['W_II']}", ""),
    ("Shunt gain Ks", f"{PAR['K_SHUNT']}", "a maps to g = 1 + Ks a"),
    ("Beta band", f"{PAR['beta_band'][0]:.0f}-{PAR['beta_band'][1]:.0f} Hz", "biomarker"),
    ("Broadband", f"{PAR['total_band'][0]:.0f}-{PAR['total_band'][1]:.0f} Hz", "health variable"),
    ("Stimulation levels", f"{PAR['n_amp_points']}", "0 to 1 in steps of 0.04"),
    ("Seeds per level", f"{PAR['seeds']}", ""),
    ("Noise floor", f"{PAR['noise_frac']*100:.0f}% of baseline beta", "1/f noise, added before estimation"),
    ("Noise amplitude", f"{PAR['noise_sd']:.4f}", "absolute, in activity units"),
    ("Simulated duration", "6 s, first 1 s discarded", ""),
    ("Welch window", "8192 points, 50% overlap", f"fs = {1/PAR['DT']:.0f} Hz"),
]
table(["Parameter", "Value", "Note"], [list(x) for x in params],
      widths=[2.4, 2.0, 2.4], size=8)

# ------------------------------------------------------------------------- S5
head("S5. Sensitivity sweeps (Table S4)", 1)
para("Upper block: how much of the dose range is reward-equivalent as the "
     "tolerance for equality is varied. Lower block: where the interior optimum "
     "lies as the weight of the non-saturating term is varied.", size=9,
     italic=True)
tol = [r for r in ROB if r["kind"] == "tolerance"]
lam = [r for r in ROB if r["kind"] == "penalty_weight"]
rows = []
for r in tol:
    rows.append([f"Tolerance {r['value']*100:.1f}%", f"{r['flat_fraction']*100:.1f}%",
                 f"{round(r['flat_fraction']*PAR['n_amp_points'])}"])
for r in lam:
    rows.append([f"Weight lambda = {r['value']}", f"optimal a = {r['optimal_action']:.2f}",
                 f"{r['n_optimal']} optimal"])
table(["Condition", "Result", "Levels"], rows, size=8)

head("S6. Non-learning controllers, per patient (Table S5)", 1)
para("Dose chosen for each of the eight patient gains (0.60 to 1.40). The "
     "requirement column is the dose that reaches the recording floor for that "
     "patient, computed as the nominal threshold divided by the gain. The "
     "proportional controller follows it; the integral controller does not.", size=9,
     italic=True)
gains = [0.60 + (1.40 - 0.60) * i / 7 for i in range(8)]
rows = []
for i, g in enumerate(gains):
    req = S["a_hits_noise_floor"] / g
    prop = BASE["proportional"]["per_state"][i]
    integ = BASE["integral"]["per_state"][i]
    rows.append([f"{g:.2f}", f"{req:.3f}", f"{prop:.3f}", f"{integ:.3f}"])
table(["Patient gain", "Requirement", "Proportional", "Integral"], rows,
      widths=[1.4, 1.6, 1.6, 1.6], size=8)

para("Controllers were scored over 300 windows with a noisy beta reading "
     "(standard deviation 0.010 in normalised units). Integral action used "
     "kp = 0.02, ki = 0.002 with anti-windup; proportional action used kp = 0.05 "
     "and no memory. Both were clipped to the interval [0, 1].", italic=True,
     size=9)

path = os.path.join(OUT, "Supplementary_v2.docx")
doc.save(path)
print("saved", path)
print("rows in Table S1:", len(ROWS))
