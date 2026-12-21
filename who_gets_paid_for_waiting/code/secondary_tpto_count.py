#!/usr/bin/env python3
"""Metadata-only count of third-party tender offers (form SC TO-T originals) for non-listed REIT shares,
2001-01-01..2019-03-28, found through EDGAR full-text search by offeror name. Approximate: offeror list is
hand-picked, subject filter is name-based with a hand exclusion list; not audited document by document.
Reads no document text. Writes ../data/secondary_tpto_nonlisted_reit.csv
"""
import csv, os, re, subprocess, sys, collections, tempfile, time
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, "..", "data", "secondary_tpto_nonlisted_reit.csv")
OFFERORS = {"MacKenzie": '"MacKenzie" REIT "offer to purchase"', "CMG": '"CMG Partners" "offer to purchase"',
            "MIRELF": '"MIRELF" "offer to purchase"', "Everest": '"Everest" REIT "offer to purchase"',
            "Madison": '"Madison Liquidity" "offer to purchase"', "Comrit": '"Comrit" "shares"',
            "Sutter": '"Sutter Capital" "offer to purchase"', "Lex-Win": '"Lex-Win" "offer to purchase"',
            "Shareholder Liquidity": '"Strategic Shareholder Liquidity" "offer to purchase"', "MPF": '"MPF" REIT "offer to purchase"'}
REITISH = re.compile(r"REIT|REALTY|REAL ESTATE|PROPERTIES|PROPERTY|HEALTHCARE|HOSPITALITY|TRUST|INCOME|STORAGE|OFFICE|INDUSTRIAL", re.I)
LPISH = re.compile(r"\bL\.?P\.?\b|LIMITED PARTNERSHIP|\bLTD\b|PARTNERS\b|FUND [IVX]+\b|DEAN WITTER|\bLLC\b", re.I)
# exchange-listed or non-REIT subjects seen in the raw hits
LISTED = re.compile(r"TAUBMAN|AMERICAN REALTY INVESTORS|TRANSCONTINENTAL|INCOME OPPORTUNITY|VESTIN|RETIREMENT VILLAS|AMERICAN SPECTRUM|CONSOLIDATED CAPITAL|DREXEL|SECURED INCOME", re.I)
rows = {}
for name, q in OFFERORS.items():
    tmp = tempfile.mktemp()
    subprocess.run([sys.executable, "-I", os.path.join(here, "secondary_efts.py"), q, "--forms", "SC TO-T",
                    "--pages", "6", "--csv", tmp, "--quiet"], check=False, capture_output=True)
    if not os.path.exists(tmp): print("no result", name); continue
    for x in csv.DictReader(open(tmp)):
        if x["form"] != "SC TO-T": continue
        parts = [p.strip() for p in x["filer"].split(";")]
        subj = [p for p in parts if not re.search(r"MACKENZIE|CMG PARTNERS|MIRELF|EVEREST|MADISON|COMRIT|SUTTER|LEX-WIN|SHAREHOLDER LIQUIDITY|MPF|AIMCO", p, re.I)]
        if not subj: continue
        s = subj[0]
        if LPISH.search(s.split("(CIK")[0]) or LISTED.search(s) or not REITISH.search(s): continue
        acc = x["url"].split("/")[-2]
        rows.setdefault(acc, {"file_date": x["file_date"], "found_by_query": name, "subject": s.split("(")[0].strip(), "accession": acc, "url": x["url"].rsplit("/", 1)[0]})
    os.remove(tmp); time.sleep(1)
r = sorted(rows.values(), key=lambda d: d["file_date"])
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["file_date", "found_by_query", "subject", "accession", "url"]); w.writeheader(); w.writerows(r)
by = collections.Counter(d["file_date"][:4] for d in r)
dates = collections.Counter((d["file_date"][:4], d["file_date"]) for d in r)
subj = collections.defaultdict(set); mon = collections.defaultdict(set)
for d in r: subj[d["file_date"][:4]].add(d["subject"].upper().replace(",", "").replace(".", "").replace(" INC", ""))
print("year filings distinct_issuers distinct_dates")
for y in sorted(by): print(y, by[y], len(subj[y]), sum(1 for k in dates if k[0] == y))
print("total", len(r))
