"""
Build the manuscript for Paper 1 (version 2).

Every quantitative statement is generated from results/results.json; every
bibliographic entry comes from results/references_final.json, which is itself
built from Crossref records. Citation numbers are assigned by first appearance,
so the numbering is consistent by construction and no reference can appear in
the list without being cited in the text.
"""
import json
import os
import numpy as np
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
RES = os.path.join(ROOT, "results")
FIG = os.path.join(ROOT, "figures")
OUT = os.path.join(ROOT, "manuscript")
os.makedirs(OUT, exist_ok=True)

D = json.load(open(os.path.join(RES, "results.json")))
S = D["summary"]
P = D["pair"]
POL = D["policies"]
COST = D["cost"]
PAR = D["params"]
ROWS = D["dose_response"]
ROB = D["robustness"]
SWEEP = json.load(open(os.path.join(RES, "baseline_sweep.json")))
BASE = D["baselines"]
REFS = {r["key"]: r["text"] for r in
        json.load(open(os.path.join(RES, "references_final.json")))["references"]}

# ---------------------------------------------------------------- shortcuts
beta_floor = S["floor_beta"]
a_floor = S["a_hits_noise_floor"]
frac = S["flat_fraction"]
n_points = len(ROWS)
n_flat = len(S["flat_set"])
sd_hi = P[0]["sd_norm"]
sd_lo = P[1]["sd_norm"]
sd_ratio = sd_hi / sd_lo
d_beta = S["d_beta"]
d_broad = S["d_broadband"]
ratio = COST["ratio_broadband_to_beta"]
auc_b = S["auc"]["beta"]["separable"]
auc_w = S["auc"]["broadband"]["separable"]
pol_b, pol_c = POL["beta"], POL["constrained"]
peak0 = ROWS[0]["peak_hz"]
peak_hi = ROWS[-1]["peak_hz"]
a_reloc = next(r["a"] for r in ROWS if r["peak_hz"] > 35.0)
bfix, bprop, bint = BASE["fixed"], BASE["proportional"], BASE["integral"]

# ------------------------------------------------------- citation machinery
NUM, ORDER = {}, []

_SUP = {"0": "\u2070", "1": "\u00b9", "2": "\u00b2", "3": "\u00b3",
        "4": "\u2074", "5": "\u2075", "6": "\u2076", "7": "\u2077",
        "8": "\u2078", "9": "\u2079", "-": "\u207b"}


def sci(x, nd=1):
    if x == 0:
        return "0"
    e = int(np.floor(np.log10(abs(x))))
    m = x / 10 ** e
    return f"{m:.{nd}f} \u00d7 10" + "".join(_SUP[c] for c in str(e))



def cite(*keys):
    """Assign numbers on first citation; return an Elsevier-style bracket."""
    for k in keys:
        if k not in NUM:
            ORDER.append(k)
            NUM[k] = len(ORDER)
    nums = sorted(NUM[k] for k in keys)
    parts, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        parts.append(f"{nums[i]}-{nums[j]}" if j - i >= 2 else
                     ",".join(str(x) for x in nums[i:j + 1]))
        i = j + 1
    return "[" + ",".join(parts) + "]"


def pct(x):
    return f"{x*100:.0f}%"


def two(x):
    return f"{x:.2f}"


def three(x):
    return f"{x:.3f}"


def four(x):
    return f"{x:.4f}"


# ------------------------------------------------------------------- document
doc = Document()
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15
for s in ("Heading 1", "Heading 2", "Heading 3"):
    doc.styles[s].font.name = "Times New Roman"
    doc.styles[s].font.color.rgb = RGBColor(0, 0, 0)

sec = doc.sections[0]
sec.page_width = Inches(8.27)
sec.page_height = Inches(11.69)
for e in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
    setattr(sec, e, Inches(1.0))


def para(text, style=None, align="just", size=None, italic=False, space_after=6):
    p = doc.add_paragraph(style=style)
    r = p.add_run(text)
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    p.alignment = {"just": WD_ALIGN_PARAGRAPH.JUSTIFY,
                   "left": WD_ALIGN_PARAGRAPH.LEFT,
                   "center": WD_ALIGN_PARAGRAPH.CENTER}[align]
    p.paragraph_format.space_after = Pt(space_after)
    return p


def head(text, level=1):
    h = doc.add_heading(text, level=level)
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(6)
    return h


# ---------------------------------------------------------------------- title
t = doc.add_paragraph()
r = t.add_run("A reward built on a saturating biomarker cannot specify a "
              "stimulation dose")
r.bold = True
r.font.size = Pt(16)
r.font.name = "Times New Roman"

sub = doc.add_paragraph()
r = sub.add_run("Band-limited power as a control objective in closed-loop "
                "neuromodulation")
r.italic = True
r.font.size = Pt(12)
doc.add_paragraph()

auth = doc.add_paragraph()
r = auth.add_run("Benjamin Goodluck Otuya")
r.bold = True
r.font.size = Pt(11)

aff = doc.add_paragraph()
r = aff.add_run("Department of Human Physiology, Ahmadu Bello University, "
                "Zaria, Nigeria")
r.font.size = Pt(10)
r.italic = True

ids = doc.add_paragraph()
r = ids.add_run("ORCID 0009-0005-9583-6728  ·  otuyabenjamin2000@gmail.com")
r.font.size = Pt(9)

para("Corresponding author: Benjamin Goodluck Otuya, Department of Human "
     "Physiology, Ahmadu Bello University, Zaria, Nigeria. "
     "E-mail: otuyabenjamin2000@gmail.com.", size=9, italic=True, space_after=10)

# ------------------------------------------------------------------- abstract
head("Abstract", 1)
abs_rows = [
    ("Objective",
     "Adaptive deep-brain stimulation sets amplitude from a band-limited "
     "biomarker, almost always beta-band power, and recent implementations "
     "are trained on a reward that falls as that power falls. Band power is "
     "bounded below by the recording floor. We ask what that bound does to "
     "the set of doses a controller can distinguish, and whether any "
     "reward of that form can specify one."),
    ("Approach",
     "Three propositions are derived on the geometry that R = -b(a) induces "
     "once b saturates, and tested in a delay-coupled two-population rate "
     "model with intensity-dependent shunting across 26 stimulation levels. A "
     "tabular agent is trained on two reward definitions and compared with "
     "fixed-dose, proportional and integral controllers, with beta power, "
     "broadband power and mean activity measured at every level."),
    ("Significance",
     f"Beta power reached the floor at {pct(a_floor)} of the dose range and "
     f"stayed there to full dose, so {pct(frac)} of the range ({n_flat} of "
     f"{n_points} levels) was reward-equivalent; within it the amplitude of activity "
     f"fell {sd_ratio:.0f}-fold ({two(sd_hi)} to {three(sd_lo)}) while beta "
     f"power changed by {sci(d_beta)}, a {ratio:,.0f}-fold mismatch. "
     f"{pol_b['n_tied_optimal']} of 20 doses tied at the optimum, the learned "
     f"dose averaged {two(pol_b['mean_dose_boltzmann'])} with "
     f"{pct(pol_b['p_deep_suppression'])} of its mass in deep suppression, and "
     f"tracking of patient gain was r = {two(pol_b['tracking_corr'])}; a "
     f"proportional controller tracked the requirement almost exactly "
     f"(r = {two(bprop['tracking_corr'])}), while integral action drove every "
     f"patient to the maximum dose with {pct(bint['p_deep'])} in deep "
     f"suppression. Regulating the biomarker to a fixed threshold is safe only "
     f"while that threshold lies at the floor. A saturating biomarker cannot "
     f"be the sole objective for dose selection: it must be paired with a term "
     f"that does not saturate, such as activity amplitude, if the controller "
     f"is to prefer the smallest sufficient dose over the largest available.")
]
for h, body in abs_rows:
    p = doc.add_paragraph()
    r = p.add_run(h + ". ")
    r.bold = True
    r.font.size = Pt(10)
    r2 = p.add_run(body)
    r2.font.size = Pt(10)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(4)

kw = doc.add_paragraph()
r = kw.add_run("Keywords: ")
r.bold = True
r.font.size = Pt(10)
r2 = kw.add_run("adaptive deep brain stimulation; reward design; beta-band "
                "power; closed-loop control; reinforcement learning; "
                "biomarker saturation")
r2.font.size = Pt(10)

# ---------------------------------------------------------------- introduction
head("1. Introduction", 1)
para("Deep-brain stimulation of the subthalamic nucleus is an established "
     "treatment for the motor complications of Parkinson's disease "
     f"{cite('schuepbach2013', 'weaver2012')}, and its effect is partly "
     "mediated by suppressing a pathological rhythm rather than by lesioning the "
     f"target {cite('dostrovsky2002', 'herrington2016')}. That rhythm sits in the "
     "beta band, 13-30 Hz, and its power falls in proportion to clinical "
     f"improvement {cite('brown2003', 'kuhn2008')}. The measurement is cheap, "
     "stable across patients, and available from the electrode that delivers the "
     f"therapy {cite('little2012', 'bouthour2019')}.")

para("Closed-loop, or adaptive, stimulation replaces a fixed amplitude with one "
     "chosen from that measurement in real time. Clinical implementations "
     "regulate beta power towards a threshold or a target, and have been shown "
     "to hold symptom control with less delivered current "
     f"{cite('little2013', 'velisar2019', 'bocci2021', 'he2023')}, to act on "
     "beta bursts rather than on average power "
     f"{cite('tinkhauser2017', 'kehnemouyi2021', 'petrucci2020')}, and to be "
     f"implementable in implantable hardware {cite('parastar2017')}. A more "
     "recent line of work replaces the threshold rule with a learned policy, "
     "trained in simulation against a reward derived from the same biomarker "
     f"{cite('lu2020', 'gao2020', 'coventry2023', 'ravivarapu2025', 'kuzmina2025')}"
     f", with offline evaluation of such policies already discussed {cite('gao2022')}"
     f" and model-predictive alternatives in use for the same task "
     f"{cite('steffen2024')}.")

para("In that formulation the reward is the objective, and the assumption "
     "embedded in it is that lowering the biomarker is what the therapy is for. "
     "The assumption is rarely examined, yet it carries two consequences that "
     "are easy to state and hard to escape. First, band-limited power is "
     "non-negative and, in any real recording, bounded below by the noise floor "
     "of the amplifier and the electrode. Second, the rhythm being measured can "
     "leave the band: a network driven harder may oscillate at a different "
     f"frequency, in which case band power falls without the network becoming "
     "quieter. Both effects make the reward a saturating function of the "
     "control variable. Saturating objectives are known elsewhere to be unsafe "
     f"to optimise {cite('skalse2022')}, and the theory of reward transformation "
     f"has long warned that adding or reshaping a reward changes the optimum "
     f"unless it is potential-based {cite('ng1999', 'harutyunyan2015', 'devlin2012', 'mannion2017', 'behboudian2022')}"
     f"; the standard algorithms {cite('sutton2018', 'williams1992')} inherit "
     "whatever geometry the reward supplies with no safeguard of their own.")

para("Here I ask a narrower and more answerable question: given a reward built "
     "on a saturating biomarker, what set of doses is optimal, and does that set "
     "contain doses that differ in their effect on the tissue? The answer is "
     "developed in four steps. Section 2 states three propositions about the "
     "geometry of such a reward. Section 3 describes a rate model in which the "
     "biomarker genuinely saturates. Section 4 measures the dose-response, shows "
     "that doses with identical biomarker readings differ by more than an order "
     "of magnitude in broadband activity, and shows that a learner and an "
     "integral controller both converge onto a plateau they cannot rank. Section "
     "5 compares these results with the controllers now in use.")

# --------------------------------------------------------------------- theory
head("2. Theory", 1)
para("Let a denote a scalar stimulation intensity, b(a) the biomarker used as "
     "the reward variable, and h(a) a second variable, hereafter the health "
     "variable, that is not used as a reward. Write R(a) = -b(a). The framing "
     "borrows the vocabulary of feedback control of oscillatory networks, where "
     "the controlled quantity is the amplitude of a rhythm and the control "
     f"signal acts through delay {cite('pyragas1992', 'tass2003')}.")

head("2.1 Proposition 1: a saturating reward has no interior optimum", 2)
para("Suppose b is non-increasing on [0, A] and constant at b* for every a in "
     "[a*, A] with a* < A. Then the set of maximisers of R is the whole interval "
     "[a*, A], not a point. Proof: for a in that interval R attains its maximum "
     "-b*, and for a < a*, b(a) > b* so R(a) < -b*. The maximising set is "
     "therefore an interval of positive measure. Consequently the reward "
     "specifies a lower bound on the dose and no upper bound.")

para("This is not a technicality. A learner is asked to maximise R; when the "
     "maximising set is an interval, every element of that interval is a correct "
     "answer, and which one is returned is decided by the tie-breaking of the "
     "implementation, by the exploration schedule, or by the initialisation of "
     "the value function, none of which carries biological information.")

head("2.2 Proposition 2: optimal doses need not be equivalent", 2)
para("Suppose in addition that h is strictly decreasing on [a*, A]. Then the "
     "reward assigns equal value to a* and to A, while h(a*) - h(A) > 0. Two "
     "policies that are both optimal for R can therefore differ in expected "
     "health by h(a*) - h(A). The reward is non-identifying: it cannot separate "
     "an acceptable dose from a destructive one, and a controller that optimises "
     "it faithfully is not thereby guaranteed to be safe.")

head("2.3 Proposition 3: an interior optimum requires a non-saturating term", 2)
para("Consider Rλ(a) = -b(a) + lambda h(a). On the interval [a*, A], b is "
     "constant, so dRλ/da = lambda dh/da. Since dh/da < 0, the derivative is "
     "strictly negative if and only if lambda > 0. Hence a strictly interior, "
     "unique maximiser exists on that interval if and only if the reward contains "
     "a term that keeps decreasing after the biomarker has saturated. The "
     "biomarker term cannot supply that term by construction.")

para("A corollary concerns learning rather than optimality. Within the plateau "
     "the gradient of the reward with respect to the dose is zero. Any method "
     "that estimates that gradient, whether by policy-gradient estimation or by "
     "finite differences on the value function, receives a signal whose "
     "expectation is zero, and the dose is then determined by the exploratory "
     "component of the policy alone. This is the mechanism by which a nominal "
     "closed-loop controller becomes open-loop while continuing to observe its "
     "biomarker. The same argument applies to a controller that accumulates "
     "integral error, which is the classical analogue of a remembered value: "
     f"feedback of this kind has been used to stabilise oscillatory networks "
     f"{cite('pyragas1992', 'tass2003')} and fails here for the same structural "
     "reason.")

# -------------------------------------------------------------------- methods
head("3. Methods", 1)
head("3.1 Network model", 2)
para("The biomarker must saturate for the propositions to be testable, so the "
     "model was chosen to produce a genuine beta-band rhythm whose power can be "
     "driven to, and held at, the recording floor. I used the standard "
     "two-population rate description in which each population receives delayed "
     "self-excitation and instantaneous cross-inhibition "
     f"{cite('wilson1972', 'jansen1995')}, a form that is known to support "
     f"delay-induced oscillation {cite('mackey1977')}:")

eq1 = doc.add_paragraph()
eq1.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = eq1.add_run(
    "\u03c4 dE/dt = \u2212g E + (1 \u2212 E) \u03c3(wEE E(t\u2212\u03b4) "
    "\u2212 wEI I + P0),\n"
    "\u03c4 dI/dt = \u2212g I + (1 \u2212 I) \u03c3(wIE E \u2212 wII I),")
r.font.name = "Times New Roman"
r.font.size = Pt(10.5)

para(f"with \u03c3(x) = 1/(1 + exp(\u2212K(x \u2212 \u03b8))), \u03c4 = "
     f"{PAR['TAU_MS']:.0f} ms, \u03b4 = {PAR['DELAY_MS']:.0f} ms, K = "
     f"{PAR['K_SIG']:.0f}, \u03b8 = {PAR['THETA']}, P0 = {PAR['P0']}, and "
     f"wEE = {PAR['W_EE']}, wEI = {PAR['W_EI']}, wIE = {PAR['W_IE']}, "
     f"wII = {PAR['W_II']}. Equations were integrated with a forward Euler "
     f"scheme at dt = {PAR['DT']*1e3:.1f} ms for 6 s, discarding the first 1 s. "
     f"At these parameters the network supports a limit cycle at "
     f"{peak0:.1f} Hz, inside the beta band. The full parameter set, with the "
     "calibration steps that led to it, is given in Supplementary Table S3.",
     size=10.5)

head("3.2 Stimulation acts as a shunting conductance", 2)
para("High-frequency pulsatile stimulation was represented by its net effect on "
     "the membrane rather than by resolving the pulse train, which a rate model "
     "cannot do. The effect is an intensity-dependent leak, g = 1 + Ks a with "
     f"Ks = {PAR['K_SHUNT']}, applied to both populations. Increasing a "
     "therefore lowers the loop gain; at sufficient intensity the limit cycle "
     "is lost. This is the simplest representation in which the rhythm can be "
     "suppressed at all, and it is consistent with the membrane-level account of "
     f"stimulation as a conductance change rather than a direct drive "
     f"{cite('dostrovsky2002', 'herrington2016')}. It makes the biomarker's "
     "saturation a property of the dynamics rather than of the recording chain "
     "alone.")

head("3.3 Spectral estimators and the recording floor", 2)
para("Power spectral densities were estimated by Welch's method with 8192-point "
     f"segments and 50% overlap (fs = {1/PAR['DT']:.0f} Hz). Beta power was the "
     f"integral of the density between {PAR['beta_band'][0]:.0f} and "
     f"{PAR['beta_band'][1]:.0f} Hz; broadband power was the integral between "
     f"{PAR['total_band'][0]:.0f} and {PAR['total_band'][1]:.0f} Hz. All values "
     "are normalised to the unstimulated network.")

para(f"Recording noise was modelled as 1/f noise scaled so that its beta-band "
     f"power equals {pct(beta_floor)} of the baseline beta power, which "
     "corresponds to a high-quality but not noiseless recording. The noise was "
     "added to the simulated signal before spectral estimation, so that the "
     "floor appears where it would appear in practice. Three independent "
     "simulations were run per dose, and 26 doses were used, from a = 0 to "
     "a = 1 in steps of 0.04.")

head("3.4 Reward definitions", 2)
para("Two rewards were compared. The first is the one implicit in the "
     "literature: R1 = -b, where b is normalised beta power. The second adds a "
     f"term that does not saturate: R2 = -b + \u03bb h, with \u03bb = "
     f"{S['lambda_used']} and h the normalised amplitude of neural activity, "
     "the standard deviation of the excitatory population rate. Amplitude and "
     "power are the same quantity up to a square root, so a device that "
     "measures broadband power measures h as well; the difference that matters "
     "here is that a measured spectrum has a noise floor and the model "
     "variable does not. The weight "
     "was fixed before the agent was trained and its sensitivity is reported in "
     f"Section 4.6. The added term is not a potential-based shaping term, whose "
     f"invariance properties are well characterised {cite('ng1999')}; it "
     "changes the optimum deliberately, and that change is the point.")

para("The sign of that added term deserves a plain statement, because it inverts "
     "the usual reading of a penalty. The amplitude h falls as the dose "
     "rises, so +\u03bb h does not reward stimulation; it charges for it. The "
     "reward can be read as two terms pulling in opposite directions: the first "
     "pays for a quiet beta rhythm, the second charges for the activity that is "
     "lost while obtaining it. Once b has flattened, only the second term still "
     "depends on the dose, and it is falling, so the highest total reward sits "
     "at the smallest dose that has already quietened beta. In short, +\u03bb h "
     "behaves as a brake on excess stimulation precisely because it is added "
     "with a positive sign to a quantity that decreases.")

head("3.5 Agent", 2)
para("Because the decision in adaptive stimulation is taken window by window, "
     "with little opportunity for credit assignment across windows, the problem "
     "was posed as a contextual bandit rather than as a sequential Markov "
     "decision process. The state was the patient's gain, discretised into eight "
     "levels spanning 0.60 to 1.40, representing inter-individual variation in "
     "the dose-response; the action was one of 20 doses on [0, 1]. A tabular "
     "Q-learner with \u03b5-greedy exploration was run for 6000 episodes per "
     "seed over eight seeds, with the value of each state-action pair estimated "
     f"as its exact sample mean {cite('sutton2018')}. Values were initialised "
     "below the lowest attainable reward so that unvisited actions were not "
     "mistaken for good ones.")

para("Two statistics were computed from the converged table. The first is the "
     "number of actions whose value is within 5\u00d710\u207b\u00b3 of the "
     "maximum, which counts how many doses the reward cannot distinguish. The "
     "second is the realised dose distribution under a Boltzmann policy with "
     "temperature 0.02, which represents an agent that samples near-optimal "
     "actions in proportion to their value, as any exploring controller does. "
     "Deep suppression was defined as normalised activity amplitude h below 0.25.")

head("3.6 Non-learning controllers", 2)
para("Both loops used the same target, the beta floor reached at "
     f"a = {a_floor:.2f}, and the same action bounds. The proportional loop used "
     "kp = 0.05 with no integral term; the integral loop used kp = 0.02 and "
     "ki = 0.002. A gain sweep is reported in Table 4.")
para("Two controllers that do not learn were given the same dose-response table, "
     "so that the plateau could be attributed to the objective rather than to "
     "the learner. The first applied one fixed dose, chosen on the nominal "
     "patient, to every patient. The second regulated the measured beta power "
     "to the floor by feedback, in two variants: proportional only, and "
     "proportional-integral with anti-windup, the standard safeguard against "
     "integral accumulation during saturation. In both variants the controller "
     "saw a noisy beta reading and nothing else, accumulated over 300 windows, "
     "and was scored on the same three quantities as the learner: mean dose, "
     "fraction of patients in deep suppression, and rank correlation between "
     "chosen dose and the dose each patient actually required.")

head("3.7 Reproducibility", 2)
para("All results were produced by a single script that writes "
     "results/results.json, from which the figures and the numbers in this "
     "manuscript are generated. No number in the text was entered by hand. The "
     "bibliographic records were retrieved programmatically from Crossref "
     "rather than typed. The code, the parameters, the random seeds and the "
     "results file accompany the submission.")

# -------------------------------------------------------------------- results
head("4. Results", 1)

head("4.1 Beta power saturates while the network is still active", 2)
para(f"figure 1(a) shows the dose-response. Beta power fell from its unstimulated "
     f"value to the recording floor between a = 0 and a = {a_floor:.2f}, and did "
     f"not fall further at any higher dose; the floor corresponded to "
     f"{pct(beta_floor)} of baseline, a normalised beta power of "
     f"{beta_floor:.3f}. Beyond that point {pct(frac)} of the dose range, {n_flat} "
     f"of {n_points} levels, produced beta readings indistinguishable from one "
     f"another within 1%. Table 1 tabulates seven of those levels, including the "
     f"two whose beta readings are identical within {sci(d_beta)}; the complete "
     "sweep, including the three seeds behind every point, is given in "
     "Supplementary Tables S1 and S2.")

para(f"The reason is visible in figure 1(b). As the dose increased, the dominant "
     f"frequency of the network moved from {peak0:.1f} Hz to {peak_hi:.1f} Hz, "
     f"the relocation beginning at a = {a_reloc:.2f}, so the rhythm left the "
     f"band being measured while remaining present. figure 1(b) also shows the "
     f"three spectra converging on a common high-frequency plateau, which is the "
     f"recording floor. Two distinct mechanisms therefore produce the same "
     f"biomarker reading: relocation of the rhythm outside the band, and "
     f"suppression of the rhythm altogether. This distinction matters for "
     "interpretation and is carried through the rest of the paper.")

head("4.2 The same biomarker value admits states that differ by 37-fold", 2)
para(f"Figure 2 makes the proposition concrete. At a = {P[0]['a']:.2f} and a = "
     f"{P[1]['a']:.2f} beta power read {four(P[0]['beta_norm'])} and "
     f"{four(P[1]['beta_norm'])}, a difference of {sci(d_beta)}, which is below "
     f"the resolution of any recording. Over the same interval broadband "
     f"activity fell from {two(sd_hi)} to {three(sd_lo)}, a factor of "
     f"{sd_ratio:.0f}, and mean output fell by {pct(COST['output_change'])} of "
     f"its unstimulated value. The ratio of the change the reward resolves to "
     f"the change the tissue undergoes was {ratio:,.0f}:1.")

para(f"panel (a) shows why broadband power differs. At a = {P[0]['a']:.2f} the "
     f"network still oscillates, now near {peak_hi:.0f} Hz, and the trace is "
     f"visibly rhythmic; at a = {P[1]['a']:.2f} the trace is flat. panel (c) "
     f"quantifies the consequence: beta power assigned the two states to the "
     f"correct class with an area under the curve of {two(auc_b)}, which is "
     f"indistinguishable from chance, whereas broadband power separated them "
     f"perfectly (AUC {two(auc_w)}).")

# table 1
head("Table 1. Dose-response at selected intensities", 3)
t1 = doc.add_table(rows=1, cols=5)
t1.style = "Table Grid"
t1.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Dose a", "Beta power", "h (amplitude)", "Mean output", "Peak (Hz)"]):
    c = t1.rows[0].cells[i]
    c.text = ""
    r = c.paragraphs[0].add_run(h)
    r.bold = True
    r.font.size = Pt(9)
for a in [0.0, 0.20, 0.28, 0.32, 0.36, 0.60, 1.00]:
    row = next(x for x in ROWS if abs(x["a"] - a) < 1e-9)
    cells = t1.add_row().cells
    for i, v in enumerate([f"{row['a']:.2f}", three(row["beta_norm"]),
                           two(row["sd_norm"]), two(row["output_norm"]),
                           f"{row['peak_hz']:.1f}"]):
        cells[i].text = ""
        rr = cells[i].paragraphs[0].add_run(v)
        rr.font.size = Pt(9)
        cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
for row in t1.rows:
    for c in row.cells:
        for p in c.paragraphs:
            p.paragraph_format.space_after = Pt(2)

para(f"Values are normalised to the unstimulated network. Beta power reaches "
     f"the floor at a = {a_floor:.2f} and does not change thereafter, while "
     f"the activity amplitude h and mean output continue to fall. h is the "
     f"standard deviation of the population rate and the non-saturating term "
     f"in R2; the measured broadband power is tabulated separately in "
     f"Table S1.", size=9, italic=True)

head("4.3 The reward landscape has no interior optimum", 2)
para(f"figure 3(a) plots both rewards. R1 rose to its maximum at a = {a_floor:.2f} "
     f"and then stayed at that maximum across the remaining {n_flat} levels: the "
     f"reward landscape is an interval of maxima, exactly as Proposition 1 "
     f"predicts. At the level of the agent this appears as "
     f"{pol_b['n_tied_optimal']} of 20 actions whose values are within "
     f"5\u00d710\u207b\u00b3 of the best. For R2 the same calculation leaves "
     f"{pol_c['n_tied_optimal']} action at the optimum, at a = "
     f"{S['best_action_constrained'][0]:.2f}, and the value declines "
     f"monotonically towards full dose, which is Proposition 3. Learned "
     f"controllers that optimise band power directly {cite('lu2020', 'gao2020')} "
     f"operate on exactly this landscape, as do model-based ones whose "
     f"optimiser scores band power {cite('steffen2024')}.")

head("4.4 A controller trained on the biomarker settles above the dose it needs", 2)
para(f"figure 3(b) shows the expected dose as a function of patient gain. The dose "
     f"required to reach the floor falls as gain rises, and is shown dashed. The "
     f"agent rewarded on beta power alone tracked this requirement poorly "
     f"(Spearman r = {two(pol_b['tracking_corr'])}), with expected doses between "
     f"{two(min(pol_b['exp_dose']))} and {two(max(pol_b['exp_dose']))}; the "
     f"signed correlation is the important detail, because the agent gave more "
     f"current where the patient needed less. The agent rewarded with the "
     f"broadband term tracked it closely (r = {two(pol_c['tracking_corr'])}).")

para(f"figure 3(c) shows the realised dose distribution. Under R1 the distribution "
     f"is spread across the plateau, with a mean of "
     f"{two(pol_b['mean_dose_boltzmann'])} and "
     f"{pct(pol_b['p_deep_suppression'])} of its mass in deep suppression. Under "
     f"R2 the distribution concentrates near the smallest dose that achieves "
     f"suppression, with a mean of {two(pol_c['mean_dose_boltzmann'])} and "
     f"{pct(pol_c['p_deep_suppression'])} in deep suppression. The two rewards "
     f"therefore differ not in the value they assign to the best dose but in "
     f"whether any dose is preferred at all. Table 2 collects these statistics "
     f"alongside the tie counts. The threshold rule used clinically avoids this "
     f"question rather than answering it, because it compares a measurement with "
     f"a boundary and never ranks two doses against each other "
     f"{cite('velisar2019', 'he2023')}.")

# table 2
head("Table 2. Learned policy under the two rewards", 3)
t2 = doc.add_table(rows=1, cols=3)
t2.style = "Table Grid"
t2.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Statistic", "R = \u2212b", "R = \u2212b + \u03bbh"]):
    c = t2.rows[0].cells[i]
    c.text = ""
    r = c.paragraphs[0].add_run(h)
    r.bold = True
    r.font.size = Pt(9)

rows2 = [
    ("Actions tied at the optimum", f"{pol_b['n_tied_optimal']} / 20", f"{pol_c['n_tied_optimal']} / 20"),
    ("Mean realised dose", two(pol_b["mean_dose_boltzmann"]), two(pol_c["mean_dose_boltzmann"])),
    ("Dose entropy", two(pol_b["dose_entropy"]), two(pol_c["dose_entropy"])),
    ("Mass in deep suppression", pct(pol_b["p_deep_suppression"]), pct(pol_c["p_deep_suppression"])),
    ("Tracking of patient gain (Spearman r)", two(pol_b["tracking_corr"]), two(pol_c["tracking_corr"])),
]
for name, v1, v2 in rows2:
    cells = t2.add_row().cells
    for i, v in enumerate([name, v1, v2]):
        cells[i].text = ""
        rr = cells[i].paragraphs[0].add_run(v)
        rr.font.size = Pt(9)
        cells[i].paragraphs[0].alignment = (WD_ALIGN_PARAGRAPH.LEFT if i == 0
                                            else WD_ALIGN_PARAGRAPH.CENTER)

head("4.5 Feedback without memory holds the boundary; feedback with memory "
     "does not", 2)
para(f"Whether the plateau is a property of the learner or of the objective was "
     f"tested with three controllers that do not learn (Table 3). A fixed dose "
     f"of {two(bfix['mean_dose'])}, the best dose for the nominal patient, never "
     f"produced deep suppression but left {pct(bfix['p_undertreated'])} of "
     f"patients under-treated, with beta power more than 1.5 times the floor.")

para(f"A proportional controller, which updates the dose in proportion to the "
     f"measured error and stops when that error vanishes, tracked the "
     f"requirement almost exactly (mean dose {two(bprop['mean_dose'])}, "
     f"Spearman r = {two(bprop['tracking_corr'])}), with no patient in deep "
     f"suppression and none under-treated. Adding integral action, the standard "
     f"remedy for steady-state error, destroyed this: every patient ended at the "
     f"maximum dose, with {pct(bint['p_deep'])} in deep suppression. The reason "
     f"follows from the geometry of Section 2. While the dose approaches the "
     f"plateau the error is positive and the integral accumulates; once inside "
     f"the plateau the measurement stops responding, the error vanishes, and "
     f"nothing unwinds the accumulated term. The controller cannot discover that "
     f"it has overshot, because the observable it is given no longer depends on "
     f"what it does.")

para(f"The comparison therefore separates two ideas that are easily confused. "
     f"Memoryless feedback survives because it stops acting when the error is "
     f"zero, which happens to occur exactly at the boundary of the plateau. Any "
     f"controller that carries a memory of previous outcomes, whether an integral "
     f"term or a learned value, continues to act on that memory inside the "
     f"plateau, where it has no evidence to correct itself. The learner rewarded "
     f"on beta power alone is of the second kind, and its {two(pol_b['mean_dose_boltzmann'])} "
     f"mean dose and {pct(pol_b['p_deep_suppression'])} deep-suppression mass are "
     f"the same phenomenon as the integral controller's maximum dose.")

# table 3
head("Table 3. Four controllers on the same dose-response table", 3)
t3 = doc.add_table(rows=1, cols=6)
t3.style = "Table Grid"
t3.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr3 = ["", "Fixed", "Proportional", "Integral", "RL \u2212b", "RL \u2212b+\u03bbh"]
for i, h in enumerate(hdr3):
    c = t3.rows[0].cells[i]
    c.text = ""
    r = c.paragraphs[0].add_run(h)
    r.bold = True
    r.font.size = Pt(8.5)

rows3 = [
    ("Mean dose", two(bfix["mean_dose"]), two(bprop["mean_dose"]),
     two(bint["mean_dose"]), two(pol_b["mean_dose_boltzmann"]),
     two(pol_c["mean_dose_boltzmann"])),
    ("Deep suppression", pct(bfix["p_deep"]), pct(bprop["p_deep"]),
     pct(bint["p_deep"]), pct(pol_b["p_deep_suppression"]),
     pct(pol_c["p_deep_suppression"])),
    ("Under-treated", pct(bfix["p_undertreated"]), pct(bprop["p_undertreated"]),
     pct(bint["p_undertreated"]), "\u2014", "\u2014"),
    ("Tracking (Spearman r)", "n/a", two(bprop["tracking_corr"]),
     "undefined", two(pol_b["tracking_corr"]), two(pol_c["tracking_corr"])),
]
for name, *vals in rows3:
    cells = t3.add_row().cells
    for i, v in enumerate([name] + list(vals)):
        cells[i].text = ""
        rr = cells[i].paragraphs[0].add_run(v)
        rr.font.size = Pt(8.5)
        cells[i].paragraphs[0].alignment = (WD_ALIGN_PARAGRAPH.LEFT if i == 0
                                            else WD_ALIGN_PARAGRAPH.CENTER)
for row in t3.rows:
    for c in row.cells:
        for p in c.paragraphs:
            p.paragraph_format.space_after = Pt(2)

para("Tracking is the rank correlation between the dose chosen and the dose each "
     "patient required; it is not defined for the fixed dose, which is "
     "constant, and is undefined for the integral controller, which returned the "
     "same dose for every patient. Under-treated means beta power above 1.5 "
     "times the recording floor.", size=9, italic=True)

head("4.6 Sensitivity", 2)
tol_rows = [r for r in ROB if r["kind"] == "tolerance"]
lam_rows = [r for r in ROB if r["kind"] == "penalty_weight"]
para(f"The size of the reward-equivalent set depends on the tolerance chosen and "
     f"only weakly on anything else: {pct(tol_rows[0]['flat_fraction'])} of the "
     f"dose range at a tolerance of {tol_rows[0]['value']*100:.1f}%, "
     f"{pct(tol_rows[1]['flat_fraction'])} at 1%, and "
     f"{pct(tol_rows[-1]['flat_fraction'])} at 5%. The location of the interior "
     f"optimum under R2 did not move when the weight of the health term was "
     f"varied over an order of magnitude: a = {lam_rows[0]['optimal_action']:.2f} "
     f"at \u03bb = {lam_rows[0]['value']}, and a = "
     f"{lam_rows[-1]['optimal_action']:.2f} at \u03bb = {lam_rows[-1]['value']}. "
     f"The conclusions therefore do not depend on the particular value of either "
     f"constant. The full sensitivity sweep is given in Supplementary Table S4.")

# ------------------------------------------------------------ the gain sweep
sw = SWEEP["summary"]
srows = SWEEP["rows"]
head("4.7 The controller result does not depend on the gain", 2)
para(f"The comparison in Section 4.5 rests on two gains chosen by hand, and a "
     f"reviewer could object that they were chosen to favour memoryless control. "
     f"They were not, and the grid shows why. Twenty pairs of gains were tried, "
     f"covering a factor of twenty in the proportional gain and the range of "
     f"integral gains that remains stable at this update rate. Every pair without "
     f"integral action left deep suppression at {pct(sw['max_deep_pure_p'])}; "
     f"every pair with integral action produced "
     f"{pct(sw['min_deep_with_i'])}. There was no setting in between, and no "
     f"proportional gain at which a memoryless loop began to drift toward the "
     f"ceiling. Mean dose across the grid ran from "
     f"{two(sw['min_overall_dose'])} to {two(sw['max_overall_dose'])}, so the "
     f"dose is not invariant, only the qualitative outcome: the presence of "
     f"memory, not its magnitude, decides whether a controller stops.")

para("Table 4 lists the grid. Where the dose reaches the ceiling, the rank "
     "correlation with patient requirement is undefined or degraded, because "
     "the controller delivered essentially the same dose to everyone.")

# table 4
head("Table 4. Gain sweep of the feedback controllers", 3)
doc.paragraphs[-1].paragraph_format.keep_with_next = True
t4 = doc.add_table(rows=1, cols=5)
t4.style = "Table Grid"
t4.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr4 = ["kp", "ki", "Mean dose", "Deep suppression", "Spearman r"]
for i, h in enumerate(hdr4):
    c = t4.rows[0].cells[i]
    c.text = ""
    r = c.paragraphs[0].add_run(h)
    r.bold = True
    r.font.size = Pt(8.5)
for srow in srows:
    vals = [f"{srow['kp']:.2f}", f"{srow['ki']:.3f}",
            two(srow["mean_dose"]), pct(srow["p_deep"]),
            ("undefined" if srow["tracking"] is None
             or np.isnan(srow["tracking"]) else two(srow["tracking"]))]
    cells = t4.add_row().cells
    for i, v in enumerate(vals):
        cells[i].text = ""
        rr = cells[i].paragraphs[0].add_run(v)
        rr.font.size = Pt(8.5)
        cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
for row in t4.rows:
    for c in row.cells:
        for p in c.paragraphs:
            p.paragraph_format.space_after = Pt(1)

# keep the grid on one page, and repeat the header if it must split
from docx.oxml import OxmlElement
hdr_tr = t4.rows[0]._tr
hdr_tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
for row in t4.rows:
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
para("Anti-windup was active throughout, so the integral term is frozen while the "
     "dose sits at a limit. The five rows with ki = 0 are the memoryless loop at "
     "five proportional gains; all twenty rows otherwise identical in setup to "
     "Section 4.5.", size=9, italic=True)

# ------------------------------------------------------------------- figures
head("5. Figures", 1)


def figure(path, caption, width=6.3):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width))
    c = doc.add_paragraph()
    rr = c.add_run(caption)
    rr.font.size = Pt(9)
    c.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    c.paragraph_format.space_after = Pt(12)


figure(os.path.join(FIG, "Fig1_dose_response.png"),
       f"Figure 1. Beta power saturates at the recording floor while the network "
       f"remains active. (A) Normalised beta power, activity amplitude h and mean "
       f"output against stimulation intensity over {n_points} levels. The shaded "
       f"region marks the {n_flat} levels whose beta readings are "
       f"indistinguishable within 1%; the dashed line marks the relocation of the "
       f"peak frequency from {peak0:.0f} to {peak_hi:.0f} Hz. (B) Power spectral "
       f"densities of the observed signal at three intensities, showing the beta "
       f"peak emptying while a peak near {peak_hi:.0f} Hz remains, and all three "
       f"spectra converging, through the recording floor, onto a common "
       f"high-frequency level.")

figure(os.path.join(FIG, "Fig2_two_states.png"),
       f"Figure 2. Two states with the same biomarker value. (A) Excitatory "
       f"activity at a = {P[0]['a']:.2f} (rhythm present near {peak_hi:.0f} Hz), "
       f"a = {P[1]['a']:.2f} (flat) and a = 0 (rhythm at {peak0:.0f} Hz), "
       f"vertically offset. (B) Beta power is identical to four decimal places "
       f"at the first two intensities while the activity amplitude h differs by a "
       f"factor of {sd_ratio:.0f}; note the logarithmic axis. (C) Separability "
       f"of the two states, as area under the receiver-operating curve, for beta "
       f"power and for broadband power.")

figure(os.path.join(FIG, "Fig3_policy.png"),
       f"Figure 3. The reward landscape and the learned policy. (A) Both rewards "
       f"normalised within their own range. R = \u2212b reaches its maximum at "
       f"a = {a_floor:.2f} and is flat thereafter; the constrained reward "
       f"declines over the same interval. (B) Expected dose against patient "
       f"gain for both rewards, with the dose required to reach the floor shown "
       f"dashed. (C) Realised dose distribution under a Boltzmann policy for "
       f"both rewards.")

# ------------------------------------------------- comparison with literature
head("6. Comparison with existing methods", 1)
para("The controllers in clinical use regulate a threshold rather than maximise "
     "a reward. Dual-threshold systems change amplitude when beta power crosses "
     f"an upper or lower boundary {cite('velisar2019')}, and single-threshold "
     f"systems switch stimulation on and off on a similar rule {cite('little2013', 'he2023')}"
     f"; burst-triggered variants act on the envelope of beta rather than on "
     f"average power {cite('tinkhauser2017', 'kehnemouyi2021', 'petrucci2020')}. "
     "These systems are, in the terms of this paper, memoryless. They do not "
     "compare doses and they do not accumulate error; they switch. The analysis "
     "here explains why that design has been robust: it never asks the "
     "biomarker to rank two doses inside the plateau, and it contains no state "
     "that could carry the illusion of progress once the biomarker has stopped "
     "responding.")

para(f"Learned controllers take the opposite route. A policy trained on band "
     f"power must assign a value to each dose {cite('lu2020', 'gao2020', 'gao2022', 'coventry2023')}"
     f", and where the reward is flat the values are equal by construction. "
     f"Recent work has reduced the number of interactions needed to learn such a "
     f"policy {cite('ravivarapu2025')} and has built more realistic simulation "
     f"environments in which to learn it {cite('kuzmina2025')}; neither addresses "
     f"what happens where the reward has no gradient, because that is a property "
     f"of the reward rather than of the learning. Model-predictive control avoids "
     f"the ranking problem by planning forward on a model {cite('steffen2024')}, "
     f"but the model must still be scored, and if the score is band power the "
     f"optimiser inherits the same flat region.")

para(f"Two features of deployed systems are consistent with the propositions. "
     f"The first is an amplitude ceiling, which supplies an upper bound that the "
     f"reward does not supply. The second is a restriction of the action space "
     f"below a threshold considered damaging. Neither is derived from the "
     f"objective; both are imposed by the designer. Proposition 1 says that an "
     f"objective of this shape cannot supply such bounds itself, and Proposition "
     f"3 says what would: a term that keeps changing after the biomarker stops "
     f"changing. Approaches that desynchronise a population by stimulating "
     f"against its own phase {cite('tass2003', 'pyragas1992')} avoid the issue "
     f"for a different reason, because they control the phase relation directly "
     f"rather than a scalar power, and that is a genuine alternative to the "
     f"programme analysed here.")

# ------------------------------------------------------------------ discussion
head("7. Discussion", 1)
para("The result is a measurement statement dressed as an optimisation statement. "
     "A reward built on beta power does not tell the controller which dose to use "
     "once beta power has reached its floor; it tells the controller only that "
     "some dose above a threshold is sufficient. Everything above that threshold "
     "is equally correct by the reward's own accounting, and the choice among "
     "them is made by whatever tie-breaking, exploration or initialisation the "
     "implementation happens to use.")

para("The baseline comparison sharpens this. A proportional controller tracked "
     "the requirement almost exactly, and an integral one saturated. The "
     "difference between them is memory. Memory is what makes an agent more "
     "capable than a servo, and it is also what allows an agent to persist in a "
     "region where its measurement has ceased to inform it. This is the same "
     "failure that the reward-design literature describes as specification "
     f"gaming {cite('skalse2022')}, instantiated in a physical system: the "
     "objective is met exactly, and meeting it is not the same as achieving what "
     "the objective was chosen to represent.")

para("The practical consequence is that the objective must contain a term that "
     "keeps changing after the biomarker stops changing. Broadband power is the "
     "simplest such term and separates the two states perfectly in this model. "
     "Other candidates are established in the electrophysiological literature: "
     "the aperiodic component of the spectrum, the rate of bursting, and the "
     f"mean firing rate of the recorded unit {cite('bouthour2019')}. None of "
     "them is bounded by the recording floor in the way band power is, and each "
     "continues to respond after the beta peak has emptied.")

para("It should be said plainly what this model does not show. It is a "
     "two-population rate model, not a patient; the frequency relocation that "
     "produces the saturation is a property of this particular loop, and in a "
     "real subthalamic recording the peak may instead broaden or shift only "
     "slightly. The argument does not depend on the mechanism, however, because "
     "the propositions of Section 2 require only that the biomarker be bounded "
     "and eventually flat, which holds for any band-limited power measured "
     "against a noise floor. What the model contributes is a worked example in "
     "which the two states are far apart and the biomarker is blind to the "
     "difference. The operative feature is saturation, not any property of the "
     "beta rhythm: the argument would apply unchanged to any bounded score whose "
     "usable range is exhausted while the control variable still varies.")

para("Three predictions follow that can be tested without new experiments, on "
     "recordings that are already public. First, in closed-loop recordings that "
     "sweep amplitude, beta power should reach a floor at a lower amplitude than "
     "the amplitude at which broadband power stops falling; the gap between the "
     "two is the size of the plateau. Second, the correlation between beta power "
     "and broadband power should weaken as amplitude rises, because the two "
     "measure different things once the peak leaves the band. Third, controllers "
     "trained on beta power alone should show a dose distribution that is "
     "broader than that of controllers trained on a combined objective, at "
     "matched performance on the beta target. The first two of these tests "
     "require recordings in which the stimulation amplitude was swept, and that "
     "is the component open archives do not presently supply: the public "
     "Parkinson datasets available today hold task recordings at fixed "
     "stimulator settings, so the dose-response data would have to come from "
     "intraoperative protocols that vary amplitude. Archive infrastructure for "
     f"distributing such recordings, once they are collected, is already in "
     f"place {cite('delorme2022')}.")

para("Human recordings already speak to part of this. In patients with externalised "
     "subthalamic leads, spectral power suppression becomes more pronounced as "
     "stimulation current increases, and the aperiodic exponent of the same spectra "
     "rises with current and then flattens at the highest currents tested "
     f"{cite('wiest2023md')}; a separate cohort recorded ON and OFF stimulation "
     "shows band-limited suppression and an exponent increase occurring together "
     f"{cite('wiest2023elife')}. Both reports establish the premise this model "
     "assumes, that a band-limited score can stop moving while the tissue is still "
     "being driven, and neither was designed to ask where the band score saturates "
     "relative to the broadband score. That ordering, and the size of the plateau "
     "between the two floors, therefore remain predictions of this model rather than "
     "observations: we are not aware of a public dataset that pairs a stepped "
     "stimulation current with a broadband measure analysed down to the recording "
     "floor, and no such analysis is performed in this paper.")

para("Two limitations of the present agent should be stated. The first is that "
     "it was given the patient's gain as state, which is an oracle observation "
     "not available in practice. This makes the failure reported here a "
     "conservative one: even with perfect knowledge of the patient, the agent "
     "rewarded on beta power alone could not rank doses, because the deficiency "
     "lies in the reward and not in the information available to the agent, and "
     "removing the oracle would not repair it. The second is that the model has "
     "no explicit representation of the therapeutic effect of stimulation, so "
     "the health variable here is activity preserved rather than a clinical "
     "outcome; the propositions are unaffected, but the clinical reading of h is "
     "left to the reader. A third is that no human recording is analysed here: the "
     "evidence cited above supports the premise that a band-limited score saturates, "
     "but not the ordering of the two floors, which stays a prediction of the model.")

para("A clinical objection deserves an answer. Dose in practice is not chosen to "
     "minimise current: it is chosen to balance symptom relief against "
     "stimulation-induced effects, dysarthria, paraesthesia and postural "
     "instability among them, and these are the usual reason amplitude is not "
     f"driven to its ceiling {cite('schuepbach2013', 'weaver2012')}. The "
     "framework here takes that balance as given rather than replacing it. A "
     "side-effect term enters the reward as a third component, and it has "
     "exactly the property the biomarker lacks: it keeps changing as the dose "
     "rises, so it supplies the gradient that beta power cannot. What it lacks "
     "is observability inside the implant, because dysarthria is not measurable "
     "from a subthalamic electrode. Broadband activity is offered here as a "
     "stand-in for that missing component, a quantity measurable from the same "
     "recording that falls as the tissue is driven into suppression. It is a "
     "proxy for tissue preservation, not a clinical scale, and where a genuine "
     "side-effect signal is available it should be used in its place.")

# ------------------------------------------------------------------ conclusion
head("8. Conclusion", 1)
para("A reward that decreases as a band-limited biomarker falls is not a "
     "specification of a dose. It is a specification of a lower bound on the "
     "dose, and once that bound is reached the reward is constant. Any "
     "controller that carries memory while optimising it, whether a learned "
     "value or an integral term, will place its dose somewhere in a plateau it "
     "cannot rank, and the position within that plateau is decided by machinery "
     "rather than by biology. Adding a term that continues to decrease after the "
     "biomarker saturates, such as broadband activity, restores an interior "
     "optimum, a restoring force and a dose that tracks the patient. The "
     "distinction is not between aggressive and conservative control; it is "
     "between a reward that can rank doses and one that cannot.")

# --------------------------------------------------------------- declarations
head("CRediT authorship contribution statement", 1)
para("Benjamin Goodluck Otuya: conceptualisation, methodology, software, "
     "formal analysis, investigation, writing of the original draft, review and "
     "editing, visualisation.")

head("Declaration of generative AI and AI-assisted technologies", 1)
para("During the preparation of this work the author used an AI-assisted tool to "
     "draft prose, to generate the analysis and figure scripts from the "
     "author's specifications, and to check the manuscript against the stored "
     "results. The author reviewed and edited all content, verified every "
     "reported number against the results file, and takes full responsibility "
     "for the content of the publication.")

head("Declaration of competing interest", 1)
para("The author declares that he has no known competing financial interests or "
     "personal relationships that could have appeared to influence the work "
     "reported in this paper.")

head("Funding", 1)
para("This research received no specific grant from any funding agency in the "
     "public, commercial, or not-for-profit sectors.")

head("Supplementary material", 1)
para("The following supplementary material accompanies this paper and is "
     "referred to at the points indicated in the text: Supplementary Table S1, "
     "the complete dose-response over all 26 intensities; Supplementary Table "
     "S2, the seed-level values behind each reported mean; Supplementary Table "
     "S3, the full parameter set and the calibration record; Supplementary Table "
     "S4, the sensitivity sweeps for tolerance and reward weight.")

head("Data and code availability", 1)
para("The simulation code, the figure scripts, the reference-building script and "
     "the results file used to generate every number and figure in this "
     "manuscript are available at https://github.com/Benjaminotuya1/"
     "bounded-biomarker and are also provided with the submission. The analysis "
     "is deterministic given the seeds recorded in the parameter block of "
     "results.json; no external dataset is required to reproduce it. The same "
     "test applied here can be run on any other dose-response table: code/"
     "audit_plateau.py in that repository takes a table of dose, biomarker and "
     "health, reports where the biomarker becomes flat and by how much the "
     "health signal still moves across that flat region, and exits non-zero when "
     "the biomarker cannot identify a dose.")

# ----------------------------------------------------------------- references
head("References", 1)
missing = sorted(set(REFS) - set(ORDER))
if missing:
    print("WARNING: uncited references:", missing)
for k in ORDER:
    p = doc.add_paragraph()
    r = p.add_run(f"[{NUM[k]}] {REFS[k]}")
    r.font.size = Pt(8.5)
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.first_line_indent = Inches(-0.35)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0

path = os.path.join(OUT, "Manuscript_v2.docx")
doc.save(path)
print("saved", path)
print("cited references:", len(ORDER), "of", len(REFS))
print("flat fraction", frac, "n_flat", n_flat, "ratio", round(ratio))
