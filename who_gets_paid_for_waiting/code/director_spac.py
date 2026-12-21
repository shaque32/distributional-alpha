"""Director follow-up to referee objection 7: blank-check share redemptions, 2005-2018.
Every DEFM14A / DEF 14A / DEFR14A / SC TO-I hit for blank-check names, then a text screen of each filing.
Dollar amounts and percentages are masked before anything is kept. Needs SEC_UA. EDGAR end date is 2018-12-31.
Usage: python3 -I director_spac.py <cache dir>"""
import csv, html, json, os, re, subprocess, sys, time, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "data", "director_spac_events.csv")
CACHE = sys.argv[1]; os.makedirs(CACHE, exist_ok=True); UA = os.environ["SEC_UA"]
MON = r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}"
def curl(u):
    for k in range(6):
        o = subprocess.run(["curl", "-s", "--compressed", "--max-time", "90", "-A", UA, u], capture_output=True).stdout; time.sleep(.22)
        if o and b"Request Rate" not in o[:3000]: return o
        time.sleep(3)
    return b""
def search(s, a, b, fr):
    assert b <= "2018-12-31"
    u = "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode({"q": s, "forms": "DEFM14A,DEF 14A,SC TO-I,DEFR14A", "dateRange": "custom", "startdt": a, "enddt": b, "from": fr})
    for _ in range(6):
        try:
            j = json.loads(curl(u))
            if "hits" in j: return j["hits"]
        except ValueError: pass
        time.sleep(2)
    raise SystemExit("search failed; list would be incomplete")
hits = {}
QS = ('"trust account" "blank check" "initial business combination" redeem', '"trust account" "blank check" "business combination" "conversion rights"',
      '"trust account" "public shares" redeem extend "business combination"')
for y in range(2005, 2019):
    for s in QS:
        fr = 0
        while True:
            h = search(s, f"{y}-01-01", f"{y}-12-31", fr)
            for x in h["hits"]:
                o = x["_source"]; hits[o["adsh"]] = (o["ciks"][0], o["file_date"], o["form"], o["display_names"][0].split("  (")[0], "|".join(o.get("sics") or []))
            fr += 100
            if fr >= h["total"]["value"] or not h["hits"]: break
rows = []
for a, (cik, fd, form, name, sic) in sorted(hits.items(), key=lambda z: z[1][1]):
    p = os.path.join(CACHE, a + ".txt")
    if not os.path.exists(p):
        raw = curl(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{a}.txt").decode("latin-1")
        raw = raw.split("</DOCUMENT>")[0]
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
        t = re.sub(r"\$\s?[\d,.]+( million| billion)?", "$#", t); t = re.sub(r"\b[\d.]+\s?%", "#%", t)
        open(p, "w").write(t)
    t = open(p).read(); L = t.lower()
    own = "trust account" in L and L.count("public stockholder") + L.count("public shareholder") + L.count("public shares") >= 5
    m = re.search(r"(?:to be held|will be held|be held|expire[sd]?)\W[^.]{0,120}?(" + MON + ")", t)
    rows.append(dict(cik=cik, name=name, file_date=fd, form=form, sic=sic, accession=a, public_share_rights=int(own),
        deadline_text=m.group(1) if m else "",
        must_vote_against=int(bool(re.search(r"vot\w* against (?:the )?[^.]{0,120}(?:and|,)[^.]{0,120}(?:demand|convert|conversion|redeem)", L))),
        any_vote=int(bool(re.search(r"regardless of (?:whether|how)|whether (?:or not )?(?:they|you|it|he|such)[^.]{0,60}vote|without voting|irrespective of whether", L))),
        two_days=int("two business days" in L or "two (2) business days" in L),
        agent_fee=int(bool(re.search(r"(?:charge|fee)[^.]{0,80}tendering broker|tendering broker[^.]{0,80}\$#", L))),
        extension=int(bool(re.search(r"proposal to (?:amend|extend)[^.]{0,250}(?:extend|date by which)", L)))))
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
print(len(rows), "filings; with public-share rights", sum(r["public_share_rights"] for r in rows))
