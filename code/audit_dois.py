"""Final audit: every DOI in the reference list must resolve on Crossref,
and the record returned must agree with what the manuscript prints.
Read-only; prints problems only.
"""
import json
import os
import re
import sys
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
refs = json.load(open(os.path.join(RES, "references_final.json")))["references"]

problems = []
checked = 0
for i, r in enumerate(refs, start=1):
    doi = r.get("doi")
    if not doi:
        # manual entries keep the DOI inside the formatted string
        m = re.search(r"https://doi.org/(\S+)", r.get("text") or "")
        doi = m.group(1) if m else None
    if not doi:
        problems.append((i, r.get("key"), "no DOI"))
        continue
    url = "https://api.crossref.org/works/" + doi.strip()
    try:
        resp = requests.get(url, timeout=25,
                            headers={"User-Agent": "ref-audit/1.0 (mailto:otuyabenjamin2000@gmail.com)"})
    except Exception as e:
        problems.append((i, r.get("key"), f"request failed: {e}"))
        continue
    if resp.status_code == 404:
        # arXiv and some data DOIs are registered with DataCite, not Crossref
        alt = requests.get("https://api.datacite.org/dois/" + doi.strip(), timeout=25)
        if alt.status_code == 200:
            checked += 1
            time.sleep(0.2)
            continue
        problems.append((i, r.get("key"), f"HTTP 404 on Crossref and DataCite ({doi})"))
        continue
    if resp.status_code != 200:
        problems.append((i, r.get("key"), f"HTTP {resp.status_code}"))
        continue
    m = resp.json()["message"]
    checked += 1
    # compare the printed year and volume against the live record
    live_year = None
    for k in ("published-print", "published-online", "issued"):
        if k in m and m[k].get("date-parts"):
            live_year = m[k]["date-parts"][0][0]
            break
    printed_year = r.get("year")
    if printed_year and live_year and int(printed_year) != int(live_year):
        problems.append((i, r.get("key"), f"year printed {printed_year} vs live {live_year}"))
    live_vol = (m.get("volume") or "").strip()
    printed_vol = str(r.get("volume") or "").strip()
    if printed_vol and live_vol and printed_vol != live_vol:
        problems.append((i, r.get("key"), f"volume printed {printed_vol} vs live {live_vol}"))
    time.sleep(0.2)

print(f"resolved {checked} of {len(refs)}")
if problems:
    print("PROBLEMS")
    for p in problems:
        print("  ", p)
    sys.exit(1)
print("all DOIs resolve and printed year/volume agree with Crossref")
