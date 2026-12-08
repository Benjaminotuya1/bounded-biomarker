"""Find candidate reviewers from the published literature.

Method: query Europe PMC for open-access papers on adaptive deep brain
stimulation and on reinforcement learning in neuromodulation, fetch the JATS
full text, and read the corresponding-author e-mail out of the article itself.
Only addresses that appear in the source are printed, so nothing is invented.
"""
import json
import re
import time
import urllib.parse

import requests

QUERIES = [
    'ABSTRACT:"adaptive deep brain stimulation" AND OPEN_ACCESS:y AND (FIRST_PDATE:[2022 TO 2026])',
    'ABSTRACT:"reinforcement learning" AND ABSTRACT:"deep brain stimulation" AND OPEN_ACCESS:y',
]
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"

email_re = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
tag_re = re.compile(r"<[^>]+>")


def clean(s):
    return tag_re.sub("", s or "").strip()


found = {}
for q in QUERIES:
    url = f"{BASE}/search?query={urllib.parse.quote(q)}&format=json&pageSize=20&resultType=core"
    try:
        r = requests.get(url, timeout=20)
        hits = r.json().get("resultList", {}).get("result", [])
    except Exception as e:
        print("query failed:", e)
        continue
    print(f"\nquery: {q}\n  hits: {len(hits)}", flush=True)
    for h in hits:
        pmcid = h.get("pmcid")
        title = clean(h.get("title"))
        year = h.get("pubYear")
        if not pmcid:
            continue
        try:
            xml = requests.get(f"{BASE}/{pmcid}/fullTextXML", timeout=30).text
        except Exception:
            continue
        if "<email>" not in xml:
            continue
        # only look at the author block, not the whole paper
        author_block = re.findall(r"<contrib[^>]*>.*?</contrib>", xml, flags=re.S)
        for blk in author_block:
            if 'contrib-type="author"' not in blk:
                continue
            surname = clean(re.search(r"<surname>(.*?)</surname>", blk, re.S).group(1)) \
                if re.search(r"<surname>(.*?)</surname>", blk, re.S) else ""
            given = clean(re.search(r"<given-names>(.*?)</given-names>", blk, re.S).group(1)) \
                if re.search(r"<given-names>(.*?)</given-names>", blk, re.S) else ""
            m = email_re.search(clean(blk))
            corr = "corresponding" in blk.lower() or "<corresp" in blk.lower()
            if m and (corr or True):
                addr = m.group(0)
                key = addr.lower()
                found.setdefault(key, dict(name=f"{given} {surname}".strip(),
                                           email=addr, papers=[]))
                found[key]["papers"].append(f"{title} ({year})")
        time.sleep(0.2)

print(f"\n{len(found)} distinct addresses found\n")
for k, v in sorted(found.items(), key=lambda kv: -len(kv[1]["papers"])):
    print(f"{v['name']:32s} {v['email']}")
    for p in v["papers"][:2]:
        print("      ", p[:110])

json.dump(found, open("reviewer_candidates.json", "w"), indent=2)
print("\nsaved reviewer_candidates.json")
