"""Live verification of every reference of the manuscript (round-2 audit).

For each reference, in citation order:
  * DOI references: the DOI must resolve (doi.org handle API) and the live Crossref record is compared with the cached
    record used by the builder (title, container, year, volume, issue, pages / article number, authors);
  * arXiv identifiers are checked against the arXiv API (title, authors, first version date);
  * proceedings without DOIs (PMLR, ICLR on OpenReview, NeurIPS) are checked against the official pages / dblp.
Results go to render/ref_verification.json. No personal data is sent (generic user agent, no e-mail).

usage: python -I -X utf8 verify_refs.py <manuscript_dir>
"""
import json, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

MS = Path(sys.argv[1]); SRC = MS / "source"
sys.path.insert(0, str(SRC))
import refs_db as R  # noqa: E402

UA = {"User-Agent": "reference-check/1.0 (manuscript metadata verification)"}


def get(url, accept=None, tries=3):
    h = dict(UA)
    if accept:
        h["Accept"] = accept
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=40) as r:
                return r.status, r.geturl(), r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return e.code, url, ""
            err = e
        except Exception as e:  # network hiccup
            err = e
        time.sleep(2 + 3 * k)
    return None, url, repr(err)


text = chr(10).join(l for l in (SRC / "manuscript_source.md").read_text(encoding="utf-8").splitlines() if not l.startswith("%%"))
order = []
for m in re.finditer(r"\[@([^\]]+)\]", text):
    for k in re.split(r";\s*@?", m.group(1)):
        k = k.strip().lstrip("@")
        if k and k not in order:
            order.append(k)
print(len(order), "references in citation order")

norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", (s or "")).lower())
out = []
for n, key in enumerate(order, 1):
    v = R.REFS[key]
    rec = dict(n=n, key=key, formatted=R.fmt(key), checks=[], problems=[])
    if isinstance(v, str):
        doi = v
        st, _, body = get("https://doi.org/api/handles/" + urllib.parse.quote(doi, safe="/"))
        ok = st == 200 and json.loads(body).get("responseCode") == 1
        rec["checks"].append(f"DOI resolves: {ok}")
        if not ok:
            rec["problems"].append("DOI does not resolve")
        st, _, body = get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
        if st == 200:
            live = json.loads(body)["message"]; cache = R.load(doi)
            for f in ("title", "container-title"):
                a, b = (live.get(f) or [""])[0], (cache.get(f) or [""])[0]
                if norm(a) != norm(b):
                    rec["problems"].append(f"{f} differs: live={a!r} cache={b!r}")
            for f in ("volume", "issue", "page", "article-number"):
                if (live.get(f) or "") != (cache.get(f) or ""):
                    rec["problems"].append(f"{f} differs: live={live.get(f)!r} cache={cache.get(f)!r}")
            la = [(a.get("family"), a.get("given")) for a in live.get("author", [])]
            ca = [(a.get("family"), a.get("given")) for a in cache.get("author", [])]
            if la != ca:
                rec["problems"].append(f"authors differ: live={la} cache={ca}")
            yrs = {k: live[k]["date-parts"][0][0] for k in ("published-print", "published-online", "issued") if live.get(k)}
            rec["checks"].append(f"Crossref live: {len(la)} authors, years {yrs}, vol {live.get('volume')}, "
                                 f"issue {live.get('issue')}, pages {live.get('page') or live.get('article-number')}, type {live.get('type')}")
            rec["n_authors"] = len(la); rec["authors_live"] = la
        else:
            rec["problems"].append(f"Crossref record not retrieved ({st})")
    else:
        rec["checks"].append("manual entry (no Crossref DOI)")
    out.append(rec)
    time.sleep(0.4)

# ------------------------------------------------------------------ arXiv identifiers
arx = {"mamun2026": "2608.30467", "vangala2026": "2609.37848", "xiao2021": "2006.09994", "wang2021tent": "2006.10726",
       "tibshirani2019": "1904.06019"}
st, _, body = get("http://export.arxiv.org/api/query?id_list=" + ",".join(arx.values()) + "&max_results=10")
ns = {"a": "http://www.w3.org/2005/Atom"}
arxiv = {}
if st == 200:
    for e in ET.fromstring(body).findall("a:entry", ns):
        aid = e.find("a:id", ns).text.rsplit("/", 1)[-1]
        arxiv[re.sub(r"v\d+$", "", aid)] = dict(version=aid, title=" ".join(e.find("a:title", ns).text.split()),
                                                published=e.find("a:published", ns).text[:10], updated=e.find("a:updated", ns).text[:10],
                                                authors=[a.find("a:name", ns).text for a in e.findall("a:author", ns)])
else:
    arxiv["error"] = f"arXiv API status {st}"

# ------------------------------------------------------------------ proceedings without DOIs, and page ranges
def page_has(url, *needles):
    st, final, body = get(url)
    return dict(url=url, status=st, final=final, found={n: (n.lower() in body.lower()) for n in needles})

extra = {
    "cohen2020_pmlr": page_has("https://proceedings.mlr.press/v121/cohen20a.html", "On the limits of cross-domain generalization", "136-155"),
    "podkopaev2021_pmlr": page_has("https://proceedings.mlr.press/v161/podkopaev21a.html", "Distribution-free uncertainty quantification for classification under label shift", "844-853"),
    "cohen2022_pmlr": page_has("https://proceedings.mlr.press/v172/cohen22a.html", "TorchXRayVision", "231-249"),
}
dblp = {}
for key, q in (("liu2021swin", "Swin Transformer Hierarchical Vision Transformer using Shifted Windows"),
               ("liu2022convnext", "A ConvNet for the 2020s"),
               ("tibshirani2019", "Conformal Prediction Under Covariate Shift"),
               ("xiao2021", "Noise or Signal The Role of Image Backgrounds in Object Recognition"),
               ("wang2021tent", "Tent Fully Test-Time Adaptation by Entropy Minimization")):
    st, _, body = get("https://dblp.org/search/publ/api?format=json&h=10&q=" + urllib.parse.quote(q))
    hits = []
    if st == 200:
        for h in json.loads(body).get("result", {}).get("hits", {}).get("hit", []):
            i = h["info"]
            hits.append(dict(title=i.get("title"), venue=i.get("venue"), year=i.get("year"), pages=i.get("pages"),
                             doi=i.get("doi"), ee=i.get("ee"), type=i.get("type")))
    dblp[key] = hits
    time.sleep(1.0)
json.dump(dict(references=out, arxiv=arxiv, proceedings=extra, dblp=dblp),
          open(MS / "render" / "ref_verification.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for r in out:
    flag = "OK " if not r["problems"] else "!! "
    print(f"{flag}[{r['n']}] {r['key']}: " + "; ".join(r["checks"]) + ("" if not r["problems"] else " | " + " | ".join(r["problems"])))
print("arXiv:", json.dumps(arxiv, indent=1, ensure_ascii=False))
print("PMLR:", json.dumps(extra, indent=1))
for k, v in dblp.items():
    print("dblp", k, json.dumps(v, ensure_ascii=False)[:900])
