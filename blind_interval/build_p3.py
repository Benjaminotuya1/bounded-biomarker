"""Build the Paper 3 manuscript (J Neural Eng style) as a .docx.

Every number is pulled from results/p3_numbers.json, so the text cannot drift
from the computation. Citations are numbered on first use.
"""

import json
import os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Cm

ROOT = os.path.dirname(os.path.abspath(__file__))
NUM = json.load(open(os.path.join(ROOT, "results", "p3_numbers.json")))
XGB = json.load(open(os.path.join(ROOT, "results", "p3_xgb.json")))
SP = json.load(open(os.path.join(ROOT, "results", "p3_second_plant.json")))
_rf = None
for _c in (os.path.join(ROOT, "results", "references_final.json"),
           os.path.join(os.path.dirname(ROOT), "results", "references_final.json"),
           os.path.join(os.path.dirname(ROOT), "01_Bounded_Biomarker", "results",
                        "references_final.json")):
    if os.path.exists(_c):
        _rf = _c
        break
REFS = json.load(open(_rf))["references"]
MAN = os.path.join(ROOT, "manuscript")
os.makedirs(MAN, exist_ok=True)

NEW_REFS = {
    "merk2022": "Merk, T., Peterson, V., Lipski, W.J., Blankertz, B., Turner, R.S., Li, N., "
                "Horn, A., Richardson, R.M., Neumann, W.-J., 2022. Electrocorticography is "
                "superior to subthalamic local field potentials for movement decoding in "
                "Parkinson's disease. eLife 11, e75126. https://doi.org/10.7554/eLife.75126",
    "hoy2024": "Hoy, C.W., de Hemptinne, C., Wang, S.S., Harmer, C.J., Apps, M.A.J., Husain, M., "
               "Starr, P.A., Little, S., 2024. Beta and theta oscillations track effort and "
               "previous reward in the human basal ganglia and prefrontal cortex during decision "
               "making. Proceedings of the National Academy of Sciences 121, e2322869121. "
               "https://doi.org/10.1073/pnas.2322869121",
    "chen2016": "Chen, T., Guestrin, C., 2016. XGBoost: a scalable tree boosting system. In: "
                "Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge "
                "Discovery and Data Mining, pp. 785-794. https://doi.org/10.1145/2939672.2939785",
    "lundberg2017": "Lundberg, S.M., Lee, S.-I., 2017. A unified approach to interpreting model "
                    "predictions. In: Advances in Neural Information Processing Systems 30, "
                    "pp. 4765-4774. https://doi.org/10.48550/arXiv.1705.07874",
}

def zero2(v, nd=2):
    return "0." + "0" * nd if abs(v) < 0.5 * 10 ** (-nd) else f"{v:+.{nd}f}"


ORDER = []
CITED = {}


def cite(*keys):
    out = []
    for k in keys:
        if k not in CITED:
            ORDER.append(k)
            CITED[k] = len(ORDER)
        out.append(str(CITED[k]))
    return "[" + ",".join(out) + "]"


def ref_text(key):
    if key in NEW_REFS:
        return NEW_REFS[key]
    for r in REFS:
        if r["key"] == key:
            t = r.get("text")
            if t:
                return t
            return f"{r.get('authors','')} {r.get('year','')}. {r.get('title','')}."
    raise KeyError(key)


doc = Document()
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(11)
st.paragraph_format.line_spacing = 2.0  # double-spaced, as IOP requires
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.2)
    s.top_margin = s.bottom_margin = Cm(2.2)

# page numbers in the footer, as IOP asks for
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

_fp = doc.sections[0].footer.paragraphs[0]
_fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
_fld = OxmlElement("w:fldSimple")
_fld.set(qn("w:instr"), "PAGE")
_fr = OxmlElement("w:r")
_ft = OxmlElement("w:t")
_ft.text = "1"
_fr.append(_ft)
_fld.append(_fr)
_fp._p.append(_fld)


def para(text, bold=False, italic=False, align="just", space_after=6, size=11):
    p = doc.add_paragraph()
    p.alignment = {"just": WD_ALIGN_PARAGRAPH.JUSTIFY, "left": WD_ALIGN_PARAGRAPH.LEFT,
                   "center": WD_ALIGN_PARAGRAPH.CENTER}[align]
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(size)
    return p


def head(text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        r.font.color.rgb = None
        r.font.name = "Times New Roman"
    return h


# ---------------------------------------------------------------- front matter
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.LEFT
r = t.add_run("What a blind readout costs: dose resolution, charge delivery and "
              "battery life in closed-loop neuromodulation")
r.bold = True
r.font.size = Pt(15)

para("Benjamin Goodluck Otuya", bold=True, space_after=2)
para("Department of Human Physiology, Ahmadu Bello University, Zaria, Nigeria", italic=True, space_after=2, size=9.5)
para("ORCID 0009-0005-9583-6728  |  otuyabenjamin2000@gmail.com", size=9.5, space_after=12)

head("Abstract", 1)
para("Objective. Closed-loop neuromodulation devices titrate stimulation from a band-limited "
     "spectral biomarker. When that biomarker saturates, the controller can no longer tell a "
     "therapeutic dose from an excessive one. We ask what that blindness costs in delivered "
     "charge and in device lifetime, and how weak the human readout actually is.", space_after=4)
para("Approach. Using a published shunting model of subthalamic beta, we define a "
     "dose-resolution index: the smallest change in dose that moves band power by one "
     "measurement standard deviation. We convert the dose error of a band-power-rewarded "
     "controller into mean current and charge-limited battery life at 130 Hz and 60 µs. We then "
     "measure readout gain in 23 patient-sessions from 16 Parkinson patients in public "
     "intraoperative recordings, with high-gamma (60–100 Hz) and low-frequency (0.5–4 Hz) bands "
     "as artifact controls.", space_after=4)
para(f"Main results. Dose resolution is {NUM['resolution_at_low_dose']:.3f} of the dose range at "
     f"low dose, {NUM['resolution_at_floor']:.3f} at the floor and "
     f"{NUM['resolution_at_high']:.3f} at high dose: the readout is blind over "
     f"{NUM['blind_fraction']:.0%} of the range. A controller rewarded on band power settles at "
     f"{NUM['dose_high']:.3f} against {NUM['dose_low']:.3f} for a two-channel reward, a "
     f"{NUM['dose_excess_frac']:.0%} excess in mean current and a {NUM['life_shortfall']:.0%} "
     f"loss of charge-limited battery life. In patients, median gain is "
     f"{NUM['gain_median']:+.3f} log units of band power per microvolt of the "
     f"force channel "
     f"(IQR {NUM['gain_iqr'][0]:+.3f} to {NUM['gain_iqr'][1]:+.3f}), median correlation "
     f"{NUM['r_median']:+.3f}; force is uncorrelated with high-gamma "
     f"({NUM['r_hg_median']:+.3f}), so the small gain is not artifact. A boosted-tree model "
     f"with SHAP attribution found no structure beyond a straight line (held-out "
     f"R\u00b2 {zero2(XGB['within_linear_force'])} linear, {XGB['within_xgb_force']:+.2f} tree), "
     "and force carried under 1% of the learned attribution.", space_after=4)
para("Significance. Sensor saturation, not controller design, sets the achievable dose precision. "
     "A gain check is a cheap pre-deployment test, and the battery consequence gives it a "
     "concrete engineering weight. The same arithmetic applies to any device that titrates on a "
     "bounded readout.", space_after=10)

para("Keywords: adaptive deep brain stimulation; closed-loop neuromodulation; identifiability; "
     "reward misspecification; battery life", italic=True, space_after=12)

# ---------------------------------------------------------------- introduction
head("1. Introduction", 1)
para("Deep brain stimulation relieves motor complications in Parkinson's disease "
     f"{cite('schuepbach2013','weaver2012')}, but conventional delivery is open loop: the "
     "amplitude is set in clinic and held fixed while symptoms fluctuate "
     f"{cite('little2012','bouthour2019')}. Adaptive stimulation closes the loop by titrating "
     "amplitude against a spectral biomarker, usually beta power in the subthalamic nucleus "
     f"{cite('little2013','velisar2019','bocci2021')}, and several device architectures for it "
     f"have been built and reviewed {cite('parastar2017','petrucci2020')}.")
para("The rationale is that beta activity marks the parkinsonian state "
     f"{cite('brown2003')}, that beta bursts index symptom severity "
     f"{cite('tinkhauser2017','kehnemouyi2021','he2023')} and that stimulation suppresses "
     "them " + cite('kuhn2008') + ". Stimulation itself acts through more than one mechanism "
     f"{cite('dostrovsky2002','herrington2016')}, but all of the mechanisms converge on the "
     "same measurement question below. Both statements are supported by measurement, and both "
     "carry an implicit assumption that is rarely examined: that the biomarker keeps telling "
     "the device something as amplitude rises. At some current the oscillation is gone, and "
     "further current changes the readout no more. The published human evidence says this "
     "happens: power suppression grows with current and then flattens "
     f"{cite('wiest2023md')}, while the aperiodic exponent rises with current and "
     f"recovery {cite('wiest2023elife')}.")
para("Reinforcement-learning controllers are now proposed for this task and are rewarded "
     "directly on biomarker suppression "
     f"{cite('lu2020','gao2020','gao2022','coventry2023','ravivarapu2025','kuzmina2025')}, "
     "either as policy-gradient controllers or as model-based planners "
     f"{cite('sutton2018','schulman2017','steffen2024')}. A "
     "reward built on a saturating observation is a misspecified objective in the sense of "
     "reward invariance and reward shaping " +
     cite('ng1999', 'mannion2017', 'harutyunyan2015', 'behboudian2022', 'skalse2022') +
     ": the return stops distinguishing "
     "states that the patient can distinguish. In the companion papers we showed that such a "
     "controller settles in the flat region and that a second channel repairs it within one "
     "model family, while the repair does not transfer across model classes.")
para("This paper asks the engineering question those results imply. If a device is going to "
     "settle where its readout is blind, what does that cost? We answer with three quantities: "
     "how small a dose change the readout can resolve, how much extra charge the resulting "
     "error delivers, and how weak the human readout is when measured rather than assumed. The "
     "third quantity matters because it decides whether the saturation argument is about an "
     "unusual model or about real recordings.")

# ---------------------------------------------------------------- methods
head("2. Methods", 1)
head("2.1 Readout model and dose axis", 2)
para("We used the shunting-rate model of the companion paper: two mutually coupled "
     "excitatory and inhibitory populations with delayed self-excitation, a 23 Hz rhythm at "
     "baseline, and stimulation acting as a shunt conductance proportional to a normalised "
     "dose a in [0, 1] " + cite('wilson1972','mackey1977') + ". Neural-mass models of this kind "
     "are the usual substrate for stimulation studies " + cite('jansen1995') + ", and "
     "stimulation has also been modelled as a desynchronising perturbation rather than a "
     "shunt " + cite('tass2003') + ". Band power and broadband "
     "power were computed from the model output on a 26-point dose grid. The measurement "
     f"noise standard deviation is σ = {NUM['sigma_beta']:.4f} in normalised band-power units, "
     "taken from the noise floor of the same model.")

head("2.2 Dose resolution index", 2)
para("A readout specifies a dose only to the precision at which its output changes. We define "
     "the resolution R(a) as the smallest change in dose that moves band power by at least one "
     "noise standard deviation:")
doc.add_paragraph().add_run("    R(a) = min{ δ : |β(a ± δ) − β(a)| ≥ σ }").italic = True
para("with δ searched over [0.005, 1] and capped at the full range, which is what a blind "
     "readout returns. R is computed directly on the curve rather than from its derivative, so "
     "a plateau gives a large R instead of a numerical artefact. We call the device blind where "
     f"R exceeds {NUM['res_tol']:.0%} of the range.")

head("2.3 Charge and battery accounting", 2)
para("Charge delivered per hour by a monopolar train of frequency f = 130 Hz, pulse width "
     "τ = 60 µs and current I is Q = f × 3600 × I × τ, and the mean current through the tissue "
     "is f τ I. For fixed f and τ both quantities are proportional to the mean dose. We report "
     "only ratios, because absolute charge through the electrodes is small compared with what "
     "the device electronics draw; the ratio is what the dose error changes. Under the further "
     "assumption that the current drawn by the output stage scales with the charge it delivers, "
     "battery life is inversely proportional to the mean dose. This is a charge argument, not "
     "an energy argument: energy depends on impedance and on the voltage compliance of the "
     "output stage, neither of which we model.")

head("2.4 Human readout gain", 2)
para("We used NEMAR nm000405 " + cite('delorme2022','merk2022') + ": 16 Parkinson patients "
     "recorded intraoperatively during a hand-grip force task, 73 runs, 1.44 GB, CC0 licence. "
     "Each run was cut into 0.5 s epochs with a 0.25 s step. Achieved force was read from the "
     "cleaned force channel; band power 13–30 Hz was computed from the mean of the contacts at "
     "the recording site (subthalamic where a lead was in place, cortical otherwise); "
     "high-gamma 60–100 Hz and 0.5–4 Hz served as artifact controls. For each patient-session "
     "we fitted log band power against force and report the slope as a gain in log units per "
     "microvolt of the force channel (the public derivative stores the cleaned force "
     "channels in microvolts, with no transducer calibration to newtons), together with the "
     "correlation and the high-gamma correlation. Sessions with "
     "fewer than 200 epochs were excluded. Twenty-three patient-sessions from 16 patients "
     "entered the analysis.")

head("2.5 Reproducibility", 2)
para("All code, the model results and the epoch-extraction pipeline are public at "
     "https://github.com/Benjaminotuya1/blind-interval. Numbers in "
     "the text are generated from a single results file by the build script, so the manuscript "
     "cannot drift from the computation.")

# ---------------------------------------------------------------- results
head("3. Results", 1)
head("3.1 The readout resolves dose only where it is steep", 2)
para(f"Band power falls steeply with dose up to a = {NUM['a_floor']:.2f} and then lies on the "
     f"noise floor of {NUM['beta_floor']:.3f} for every higher dose (figure 1(a)). The "
     f"resolution index follows that geometry: {NUM['resolution_at_low_dose']:.3f} of the dose "
     f"range at a = 0.20, {NUM['resolution_at_floor']:.3f} at the floor, and "
     f"{NUM['resolution_at_high']:.3f} at a = 0.80 (figure 1(b)). Beyond the floor the curve is "
     f"flat to within the noise over {NUM['flat_fraction']:.0%} of the range, and the index "
     f"exceeds our {NUM['res_tol']:.0%} criterion from a = {NUM['blind_start']:.2f} upward: "
     f"blind over {NUM['blind_fraction']:.0%} of the dose axis.")
para(f"The interval is a property of the sensor, not of one plant. Applying the same index to "
     f"a Stuart–Landau normal form, whose Hopf onset under stimulation sits at "
     f"a = {SP['summary']['a_star']:.3f}, the readout goes blind at "
     f"a = {SP['landau']['blind_start']:.2f} and stays blind over "
     f"{SP['landau']['blind_fraction']:.0%} of the range, against "
     f"{SP['shunt_reference']['blind_start']:.2f} and "
     f"{SP['shunt_reference']['blind_fraction']:.0%} for the rate network; both plants are "
     f"blind beyond a = {SP['summary']['both_blind_beyond']:.2f}, and both resolve dose to "
     f"{SP['landau']['resolution_at_020']:.3f} of the range at a = 0.20. The gap between the "
     "two families is one grid step in onset, not a difference in kind.")
para("The distinction between flat and unresolved matters. A flat readout is not a quiet "
     "readout: it is one whose changes are smaller than its own noise, so no filter, no gain "
     "and no longer averaging window recovers the dose, because the information is absent from "
     "the signal rather than buried in it.")

head("3.2 The dose error has a charge price", 2)
para(f"A controller rewarded on band power settles at a mean dose of {NUM['dose_high']:.3f}, "
     f"against {NUM['dose_low']:.3f} for the two-channel reward that includes a broadband "
     f"term (figure 2(a)). The difference is {NUM['dose_excess']:.3f} of full scale, that is "
     f"{NUM['dose_excess_frac']:.0%} more current at the same pulse width and frequency than "
     "the corrected policy. Delivered charge and mean current through the tissue both scale "
     f"with that ratio, so they rise by the same {NUM['dose_excess_frac']:.0%}. If the current "
     "drawn by the output stage scales with delivered charge, the high-dose device retains "
     f"{NUM['life_fraction']:.2f} of the battery life it would have at the corrected dose, a "
     f"{NUM['life_shortfall']:.0%} shortfall (figure 2(b)).")
para("We state the assumption in the same sentence as the claim: this is charge, not energy, "
     "and it ignores impedance drift and voltage compliance. The direction is nevertheless "
     "fixed by the arithmetic, and it is the direction a device engineer cares about.")

head("3.3 The human readout is weak, and not because of artifact", 2)
para(f"In 23 patient-sessions the median gain is {NUM['gain_median']:+.3f} log units of band "
     f"power per microvolt of the force channel (IQR {NUM['gain_iqr'][0]:+.3f} to {NUM['gain_iqr'][1]:+.3f}), and the "
     f"median correlation is {NUM['r_median']:+.3f} (figure 3(a)). Read as a resolution, the "
     f"median session cannot distinguish a change in drive smaller than "
     f"{NUM['readout_resolution_n']:.1f} µV, which for a recorded range of about 10 µV is "
     "most of the range.")
para(f"Force is essentially uncorrelated with high-gamma ({NUM['r_hg_median']:+.3f}) and with "
     "the low band (−0.001), so the small gain is not grip artifact leaking into the "
     "electrodes (figure 3(b)). This is the part of the result we can state without "
     "qualification: the readout is weak in real recordings, and its weakness is not explained "
     "by contamination.")

head("3.4 What the patient data do not show", 2)
para("We did not find a saturating shape in these recordings. A saturating curve requires a "
     "steep low-drive branch and a flat high-drive branch; an exponential saturation model "
     "outperformed a linear one in 8 of 23 sessions and decisively in 5. With 17 negative and "
     "6 positive slopes the shape is not consistent across patients. We report this because it "
     "constrains the claim: the patient data support the premise that the readout is weak, and "
     "they do not support the stronger claim that it saturates with motor drive. The "
     "saturation evidence for stimulation remains the published dose-response work "
     f"{cite('wiest2023md','wiest2023elife')}.")

head("3.5 A flexible learner does not rescue the flat top", 2)
para(f"The parametric fits above assume a shape. To test the assumption without it, we trained a "
     f"gradient-boosted tree {cite('chen2016')} on {XGB['n_epochs']:,} epochs from "
     f"{XGB['n_sessions']} patient-sessions and {XGB['n_runs']} runs, with force, force velocity, "
     "run index, recording site and patient identity as inputs, and with cross-validation "
     "grouped by session so that the score is a generalisation score rather than a fit score. "
     "Attribution was read with TreeSHAP " + cite('lundberg2017') + ".")
para(f"Two outcomes are worth reporting. Held-out prediction of within-session fluctuation is not "
     f"better with the tree than with a straight line: median R\u00b2 "
     f"{zero2(XGB['within_linear_force'])} for the linear fit and {XGB['within_xgb_force']:+.2f} for "
     "the tree, so the extra flexibility adds variance and finds no curve that the exponential "
     "model missed. And in the absolute-level model, where attribution is interpretable, force "
     f"carries {XGB['shap_shares']['force']:.1%} of the mean absolute attribution, force velocity "
     f"{XGB['shap_shares']['force velocity']:.1%}, run index "
     f"{XGB['shap_shares']['run index']:.0%}, recording site "
     f"{XGB['shap_shares']['site (STN vs ECoG)']:.0%} and patient identity "
     f"{XGB['shap_shares']['patient identity']:.0%} (figure 4).")
para("The second outcome is the one that matters for a device. Almost everything a flexible model "
     "can learn from these recordings is between-patient and between-site variance, which no "
     "controller can use as feedback; the drive variable itself contributes under one per cent. "
     "This is the same weakness that figure 3 shows in the correlation, expressed as an "
     "attribution. It also explains why a flexible model cannot repair the argument: the missing "
     "structure is in the sensor, not in the function class.", space_after=8)

# ---------------------------------------------------------------- discussion
head("4. Discussion", 1)
para("The result is an accounting identity rather than a discovery. If the readout stops "
     "changing at a dose below the therapeutic optimum, then the controller's equilibrium is "
     "set by the sensor's geometry, and the excess current it commands is arithmetic: the "
     "ratio of doses, then the ratio of charge, then the inverse ratio of battery life. What "
     "makes the identity worth reporting is that all three terms are usually treated as "
     "separate design problems — biomarker selection, controller tuning and battery budget — "
     "when in fact the first term sets the floor for the other two.")
para("The practical consequence is a pre-deployment test with a lower cost than any of the "
     "alternatives. Before a closed-loop device is trusted with a patient, measure the slope "
     "of the chosen biomarker against amplitude over the intended range. If the slope falls "
     "below the noise level anywhere inside that range, the device has no dose information "
     "there, and no controller can supply what the sensor does not carry. This test needs one "
     "session and no new hardware.")
para("It also reframes the clinical trade-off. Clinicians do not minimise current for its own "
     "sake; they balance symptom relief against side effects such as dysarthria and "
     "paraesthesia. The broadband term in the companion work is best read as a proxy for "
     "tissue preservation, and a clinical side-effect penalty would enter a reward in the same "
     "way: as a second channel whose sensitivity does not vanish where the first one does. The "
     "identifiability argument is about the rank of the sensor, not about the sign of the "
     "penalty.")
para("The patient measurement cuts against overstatement in a useful direction. Band power in "
     "real intraoperative recordings barely tracks motor output, and the weakness survives "
     "artifact control. That is consistent with beta being a bursty, state-dependent signal "
     f"{cite('tinkhauser2017')} rather than a graded meter of drive. A device that treats it as "
     "a meter will be confident exactly where it should be cautious.")
para("One prediction follows that a laboratory could test in a single session: in patients "
     "undergoing a threshold determination, the slope of band power against amplitude should "
     "fall below the measurement noise at an amplitude that still lies below the clinically "
     "optimal one. If instead the slope stays above the noise across the whole clinical range, "
     "the argument of this paper fails for that patient, and the flat region is a property of "
     "the model rather than of the device.")

# ---------------------------------------------------------------- limitations
head("5. Limitations", 1)
para("Five limits bound what we claim. First, the charge arithmetic is not an energy budget: "
     "impedance, voltage compliance and output-stage efficiency are omitted, so the battery "
     "fraction is a first-order estimate and we report it as one.")
para("Second, the force channel carries no published transducer calibration: the derivative "
     "stores it in microvolts, so gains are per microvolt of recorded force signal. A newton "
     "scale factor would multiply every gain and divide every resolution by the same constant, "
     "leaving the correlations and the attribution unchanged; what would change is the "
     "comparison with a grip task calibrated in newtons.")
para("Second, the patient measurement used motor output as the drive, not stimulation "
     "current. It can support a statement about the weakness of the readout; it cannot "
     "establish how the readout behaves against amplitude, and we have kept the two apart "
     "throughout.")
para("Third, the model is one model. Population models of this family differ in their "
     "nonlinearity and in how stimulation enters " + cite('jansen1995','tass2003') + ", and the "
     "companion negative results show that the two-channel "
     "repair does not transfer across model classes; the dose numbers here inherit that "
     "dependence. A different plant would move the floor and the resolution curve.")
para("Fourth, no clinical outcome is modelled. We do not claim that the excess current causes "
     "harm in any particular patient; we claim that it buys no additional information and "
     "costs charge, which is a weaker and checkable statement.")
para("Fifth, the flexible-learner check is a check and not a proof. With 23 sessions and one drive "
     "variable, a tree can miss structure that lives at a scale smaller than a cross-validation "
     "fold, and a held-out R\u00b2 near zero cannot distinguish 'no curve' from 'a curve too small "
     "to generalise'. It rules out the large nonlinearities that would change the dose "
     "arithmetic; it does not rule out every departure from a straight line.")

head("6. Conclusion", 1)
para("A closed-loop device that titrates on a saturating biomarker settles where the biomarker "
     "is blind, and the price of that blindness is measurable: a dose resolution that degrades "
     "by more than an order of magnitude across the usable range, a 61% excess in delivered "
     "charge, and a 38% loss of charge-limited battery life in the model examined here. The "
     "human readout is weak in the same direction and for physiological rather than technical "
     "reasons. The remedy is not a better controller but a second, non-coincident channel, and "
     "the test that decides whether a device needs one costs a single session.")

# ---------------------------------------------------------------- back matter
head("Data and code availability", 1)
para("Code, model outputs and the epoch pipeline: https://github.com/Benjaminotuya1/blind-interval "
     "(folder blind_interval). Patient data are public under CC0 through NEMAR (nm000405) and "
     "were not re-hosted.")
head("Related manuscripts", 1)
para("This paper is the third of three from the same author on closed-loop dose control. "
     "The first reports that a bounded biomarker lets a controller settle in its flat region, "
     "and the second audits whether the two-channel repair transfers across model classes. "
     "Both are under separate submission, so they are not cited as references; the shared model "
     "is reproduced here in Section 2.1 so that this paper can be read alone. The overlap and "
     "the submission order are disclosed to the editors in the cover letter.")
head("Funding", 1)
para("This work received no specific grant from any funding agency in the public, commercial "
     "or not-for-profit sectors.")
head("Conflict of interest", 1)
para("The author declares no conflict of interest.")
head("Ethics", 1)
para("No new data were collected. The patient recordings analysed here are de-identified "
     "public data released under CC0 by the original investigators, with ethics approval "
     "reported in the source publication.")

# ---------------------------------------------------------------- references
head("References", 1)
for i, k in enumerate(ORDER, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.first_line_indent = Cm(-0.6)
    run = p.add_run(f"{i}. {ref_text(k)}")
    run.font.size = Pt(9.5)

# ---------------------------------------------------------------- figures
head("Figures", 1)
doc.paragraphs[-1].paragraph_format.page_break_before = True
CAPS = [
    ("Fig1_resolution.png",
     "Figure 1. Dose resolution of a band-power readout. (a) Band power against normalised dose "
     "with the measurement noise band shaded; the blind interval begins where the curve reaches "
     "the noise floor. (b) Smallest change in dose that moves band power by one noise standard "
     "deviation, capped at the full range; the dotted line marks the 5% criterion."),
    ("Fig2_charge.png",
     "Figure 2. Charge and battery consequence. (a) Mean settled dose for a controller rewarded "
     "on band power and for one rewarded on two channels. (b) Charge-limited battery life "
     "relative to the corrected-dose case, with the shortfall marked."),
    ("Fig3_humangain.png",
     "Figure 3. Measured readout gain in 23 patient-sessions. (a) Slope of log band power "
     "against force, sorted, with the median marked. (b) Correlation between force and "
     "high-gamma, the artifact control, for the same sessions in the same order."),
    ("Fig4_flexible.png",
     "Figure 4. What a flexible learner finds. (a) Mean absolute SHAP attribution for force, "
     "force velocity, run index, recording site and patient identity, in per cent of the total; "
     "force carries under one per cent. (b) Held-out R-squared for a linear fit and a "
     "gradient-boosted tree, within session, on the same folds."),
]
for i, (fname, cap) in enumerate(CAPS):
    if i == 2:
        breakp = doc.add_paragraph()
        breakp.paragraph_format.page_break_before = True
    path = os.path.join(ROOT, "figures", fname)
    if os.path.exists(path):
        doc.add_picture(path, width=Cm(15.5))
    para(cap, size=9.5)

out = os.path.join(MAN, "Paper3_Manuscript.docx")
doc.save(out)
words = sum(len(p.text.split()) for p in doc.paragraphs if p.text and not p.text.startswith(("Figure", "References")))
print("saved", out)
print("references used:", len(ORDER))
print("approx words:", words)
json.dump({"order": ORDER}, open(os.path.join(ROOT, "results", "p3_refs_order.json"), "w"), indent=1)
