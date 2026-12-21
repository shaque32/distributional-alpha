#!/usr/bin/env python3
"""Check bibliographic details of the literature cited in ECONOMIST.md against Crossref metadata.

Date restriction is applied BEFORE retrieval: every query carries filter=until-pub-date:2018-12-31 and a
select= list limited to bibliographic fields (no citation counts, no abstracts, no references).
Run:  python3 -I review/economist/code/verify_refs.py   (writes review/economist/refs/crossref_checked.csv and
refs/crossref_raw.jsonl with retrieval UTC time; one request per 1.5 seconds; generic User-Agent, no contact data).
"""
import csv, json, hashlib, time, urllib.parse, urllib.request, datetime, os, ssl

OUT = "/home/user/wgs/review/economist/refs"
REFS = [
    ("aguiar_bils_2015", "Has Consumption Inequality Mirrored Income Inequality? Aguiar Bils"),
    ("bils_klenow_1998", "Using Consumer Theory to Test Competing Business Cycle Models Bils Klenow"),
    ("parker_vissing_2009", "Who Bears Aggregate Fluctuations and How? Parker Vissing-Jorgensen"),
    ("baumeister_kilian_2016", "Lower Oil Prices and the U.S. Economy: Is This Time Different? Baumeister Kilian"),
    ("rios_rull_santaeulalia_2010", "Redistributive shocks and productivity shocks Rios-Rull Santaeulalia-Llopis"),
    ("gicheva_hastings_villasboas_2010", "Investigating Income Effects in Scanner Data: Do Gasoline Prices Affect Grocery Purchases? Gicheva Hastings Villas-Boas"),
    ("edelstein_kilian_2009", "How sensitive are consumer expenditures to retail energy prices? Edelstein Kilian"),
    ("moulton_1990", "An Illustration of a Pitfall in Estimating the Effects of Aggregate Variables on Micro Units Moulton"),
    ("meyer_sullivan_2013", "Consumption and Income Inequality and the Great Recession Meyer Sullivan"),
    ("elsby_hobijn_sahin_2013", "The Decline of the U.S. Labor Share Elsby Hobijn Sahin"),
    ("sabelhaus_2013", "Is the Consumer Expenditure Survey Representative by Income? Sabelhaus Johnson Ash Swanson Garner Greenlees Henderson"),
    ("attanasio_pistaferri_2016", "Consumption Inequality Attanasio Pistaferri Journal of Economic Perspectives"),
]
SELECT = "DOI,title,author,container-title,volume,issue,page,issued,type"
ctx = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE") or os.path.expanduser("~/.ccr/ca-bundle.crt"))
rows, raw = [], []
prev = {}
if os.path.exists(f"{OUT}/crossref_raw.jsonl"):   # keep earlier successful lookups; re-query only failures
    for line in open(f"{OUT}/crossref_raw.jsonl"):
        r = json.loads(line)
        if r["status"] == "ok":
            prev[r["key"]] = r
for key, q in REFS:
    if key in prev:
        raw.append(prev[key]); items = prev[key]["items"]; t = prev[key]["utc"]; status = "ok"
        for rank, it in enumerate(items):
            rows.append(dict(key=key, rank=rank, utc=t, doi=it.get("DOI", ""), type=it.get("type", ""),
                             title=" ".join(it.get("title", [])),
                             authors="; ".join((a.get("family", "") + ", " + a.get("given", "")).strip(", ") for a in it.get("author", [])),
                             container=" ".join(it.get("container-title", [])), volume=it.get("volume", ""),
                             issue=it.get("issue", ""), page=it.get("page", ""),
                             year=(it.get("issued", {}).get("date-parts", [[None]])[0][0])))
        continue
    url = ("https://api.crossref.org/works?" + urllib.parse.urlencode({
        "query.bibliographic": q, "filter": "until-pub-date:2018-12-31", "rows": 3, "select": SELECT}))
    req = urllib.request.Request(url, headers={"User-Agent": "citation-check-bot (no contact)"})
    t = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    body, items, status = b"", [], "not tried"
    for wait in (0, 6, 20):                      # polite retry with backoff
        time.sleep(wait)
        try:
            body = urllib.request.urlopen(req, timeout=40, context=ctx).read()
            items = json.loads(body)["message"]["items"]
            status = "ok"
            break
        except Exception as e:  # logged, never guessed
            body, items, status = b"", [], "error: " + type(e).__name__ + " " + str(getattr(e, "code", ""))
    raw.append({"key": key, "url": url, "utc": t, "status": status, "sha256": hashlib.sha256(body).hexdigest(), "items": items})
    for rank, it in enumerate(items):
        rows.append(dict(key=key, rank=rank, utc=t, doi=it.get("DOI", ""), type=it.get("type", ""),
                         title=" ".join(it.get("title", [])),
                         authors="; ".join((a.get("family", "") + ", " + a.get("given", "")).strip(", ") for a in it.get("author", [])),
                         container=" ".join(it.get("container-title", [])), volume=it.get("volume", ""),
                         issue=it.get("issue", ""), page=it.get("page", ""),
                         year=(it.get("issued", {}).get("date-parts", [[None]])[0][0])))
    if not items:
        rows.append(dict(key=key, rank=-1, utc=t, doi="", type=status, title="", authors="", container="", volume="", issue="", page="", year=""))
    time.sleep(1.5)
with open(f"{OUT}/crossref_raw.jsonl", "w") as fh:
    for r in raw:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
with open(f"{OUT}/crossref_checked.csv", "w", newline="") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    wr.writeheader(); wr.writerows(rows)
for r in rows:
    print(r["key"], r["rank"], "|", r["year"], "|", r["title"][:90], "|", r["authors"][:70], "|", r["container"][:45], r["volume"], r["issue"], r["page"], "|", r["doi"])
