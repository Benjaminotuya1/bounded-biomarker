"""
Assemble the final numbered bibliography.

Each entry is fetched from Crossref by DOI, so authors, year, journal, volume,
pages and DOI come from the publisher record rather than from memory. Entries
are formatted in the Elsevier (Harvard) style used by the target journal. A
handful of sources that have no DOI (a book, two conference papers, one arXiv
preprint and one manuscript under review) are entered explicitly and flagged.

Output: results/references_final.json  ->  [{"n":1, "text":"...", "doi":...}, ...]
"""
import json, os, re, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "results")
MAILTO = "otuyabenjamin2000@gmail.com"

# DOIs in the intended citation order (order chosen so that numbering follows
# the narrative: clinical problem -> biomarker -> controllers -> theory -> data)
DOI_ORDER = [
    "10.1056/nejmoa1205158",            # Schuepbach 2013 early DBS trial
    "10.1212/wnl.0b013e31825dcdc1",     # Weaver 2012 bilateral DBS vs medical
    "10.1002/mds.10143",                # Dostrovsky 2002 mechanisms of DBS
    "10.1152/jn.00281.2015",            # Herrington 2016 mechanisms of DBS
    "10.1002/mds.10358",                # Brown 2003 oscillatory basal ganglia
    "10.1523/jneurosci.0282-08.2008",   # Kuhn 2008 STN stimulation suppresses beta
    "10.1093/brain/awx010",             # Tinkhauser 2017 adaptive DBS beta bursts
    "10.1111/j.1749-6632.2012.06650.x", # Little & Brown 2012 feedback signals
    "10.1038/s41582-019-0166-4",        # Bouthour 2019 biomarkers
    "10.1002/ana.23951",                # Little 2013 adaptive DBS
    "10.1016/j.brs.2019.02.020",        # Velisar 2019 dual threshold
    "10.1038/s41531-021-00229-z",       # Bocci 2021 eight hours
    "10.1093/brain/awaa394",            # Kehnemouyi 2021 beta bursts bradykinesia
    "10.1093/brain/awad233",            # He 2023 beta-triggered
    "10.1109/embc44109.2020.9176196",   # Petrucci 2020 burst durations
    "10.1186/s12984-017-0295-1",        # Parastarfeizabadi 2017 closed-loop devices
    "10.1109/iccps48487.2020.00018",    # Gao 2020 model-based RL controller
    "10.1109/iccps54341.2022.00014",    # Gao 2022 offline policy evaluation
    "10.1109/tnsre.2019.2952637",       # Lu 2020 RL DBS computational model
    "10.1109/ner52421.2023.10123797",   # Coventry 2023 SpikerNet
    "10.1109/cdc56724.2024.10885888",   # Steffen 2024 MPC for DBS
    "10.1109/mobilecloud66020.2025.00006",  # Ravivarapu 2025 sample-efficient RL
    "10.1145/3711896.3737397",          # Kuzmina 2025 realistic environment
    "10.1016/s0006-3495(72)86068-5",    # Wilson & Cowan 1972
    "10.1126/science.267326",           # Mackey & Glass 1977
    "10.1007/bf00199471",               # Jansen & Rit 1995
    "10.1007/s00422-003-0425-7",        # Tass 2003 coordinated reset
    "10.1016/0375-9601(92)90745-8",     # Pyragas 1992 delayed feedback
    "10.1016/j.neucom.2017.05.090",     # Mannion 2017 policy invariance MORL
    "10.1007/s00521-021-06259-1",       # Behboudian 2022 explicit shaping
    "10.1093/database/baac096",         # Delorme 2022 NEMAR
]

# Sources without a resolvable DOI. Kept deliberately short and each one is a
# named, checkable item (book / proceedings / preprint / manuscript).
MANUAL = [
    ("Ng, A.Y., Harada, D., Russell, S., 1999. Policy invariance under reward "
     "transformations: theory and application to reward shaping. In: Proceedings "
     "of the 16th International Conference on Machine Learning (ICML), pp. 143-151."),
    ("Sutton, R.S., Barto, A.G., 2018. Reinforcement Learning: An Introduction, "
     "second ed. MIT Press, Cambridge, MA."),
    ("Schulman, J., Wolski, F., Dhariwal, P., Radford, A., Klimov, O., 2017. "
     "Proximal policy optimization algorithms. arXiv:1707.06347. "
     "https://doi.org/10.48550/arXiv.1707.06347"),
    ("Harutyunyan, A., Devlin, S., Vrancx, P., Nowe, A., 2015. Expressing arbitrary "
     "reward functions as potential-based advice. In: Proceedings of the AAAI "
     "Conference on Artificial Intelligence 29, 2652-2658."),
    ("Devlin, S., Kudenko, D., 2012. Dynamic potential-based reward shaping. In: "
     "Proceedings of the 11th International Conference on Autonomous Agents and "
     "Multiagent Systems (AAMAS), pp. 433-440."),
    ("Skalse, J., Howe, N.H.R., Krasheninnikov, D., Krueger, D., 2022. Defining and "
     "characterizing reward hacking. In: Advances in Neural Information Processing "
     "Systems 35, pp. 9460-9471."),
]


def initials(given):
    parts = [p for p in re.split(r"[\s.\-]+", given.strip()) if p]
    toks = [p if (len(p) <= 3 and p.isupper()) else p[0].upper() for p in parts]
    return ".".join(toks) + "." if toks else ""


def fmt_authors(auths):
    names = []
    for a in auths or []:
        fam = a.get("family") or a.get("name") or ""
        giv = a.get("given") or ""
        if fam and giv:
            names.append(f"{fam}, {initials(giv)}")
        elif fam:
            names.append(f"{fam}")
    if not names:
        return ""
    if len(names) > 6:
        return ", ".join(names[:6]) + ", et al."
    return ", ".join(names)


def year_of(it):
    for k in ("published-print", "published-online", "issued", "created"):
        if it.get(k) and it[k].get("date-parts"):
            return it[k]["date-parts"][0][0]
    return None


KEY_ORDER = [
    "schuepbach2013", "weaver2012", "dostrovsky2002", "herrington2016",
    "brown2003", "kuhn2008", "tinkhauser2017", "little2012", "bouthour2019",
    "little2013", "velisar2019", "bocci2021", "kehnemouyi2021", "he2023",
    "petrucci2020", "parastar2017", "gao2020", "gao2022", "lu2020",
    "coventry2023", "steffen2024", "ravivarapu2025", "kuzmina2025",
    "wilson1972", "mackey1977", "jansen1995", "tass2003", "pyragas1992",
    "mannion2017", "behboudian2022", "delorme2022",
]
MANUAL_KEYS = ["ng1999", "sutton2018", "schulman2017", "harutyunyan2015",
               "devlin2012", "skalse2022"]

entries, problems = [], []
for key, doi in zip(KEY_ORDER, DOI_ORDER):
    try:
        u = f"https://api.crossref.org/works/{urllib.parse.quote(doi)}?mailto={MAILTO}"
        it = json.load(urllib.request.urlopen(u, timeout=25))["message"]
    except Exception as e:
        problems.append((doi, str(e)))
        continue
    title = (it.get("title") or [""])[0]
    title = re.sub(r"<[^>]+>", "", title).strip().rstrip(".")
    if not title.endswith(("?", "!")):
        title = title + "."
    journal = (it.get("container-title") or [""])[0]
    vol, page = it.get("volume"), it.get("page")
    art = it.get("article-number")
    yr = year_of(it)
    text = f"{fmt_authors(it.get('author'))}, {yr}. {title} {journal}"
    if vol:
        text += f" {vol}"
    if page:
        text += f", {page}"
    elif art:
        text += f", {art}"
    text += f". https://doi.org/{doi}"
    entries.append(dict(key=key, doi=doi, year=yr, title=title, journal=journal,
                        volume=vol, page=page, text=re.sub(r"\s+", " ", text).strip()))
    time.sleep(0.2)

for key, t in zip(MANUAL_KEYS, MANUAL):
    entries.append(dict(key=key, doi=None, year=None, title=None, journal=None,
                        volume=None, page=None, text=t))

refs = [dict(n=i + 1, **e) for i, e in enumerate(entries)]
json.dump(dict(references=refs, problems=problems),
          open(os.path.join(OUT, "references_final.json"), "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)

print(f"entries: {len(refs)}   problems: {len(problems)}")
for r in refs:
    print(f"[{r['n']}] {r['text'][:150]}")
for p in problems:
    print("PROBLEM", p)
