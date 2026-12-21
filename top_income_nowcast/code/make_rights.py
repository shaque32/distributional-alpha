#!/usr/bin/env python3
"""Generate logs/SOURCE_AND_RIGHTS_TREASURY.md from logs/url_attempts.tsv and data/_wayback_earliest.json.
Run: python3 -I code/make_rights.py <study_root>
All counts and tables are computed; prose is static.
"""
import sys, json, re, collections, os

root = sys.argv[1]
tsv = os.path.join(root, "logs/url_attempts.tsv")
wb = json.load(open(os.path.join(root, "data/_wayback_earliest.json")))

# ---- parse the log (records start with a timestamp; other lines continue the previous record)
recs = []
for line in open(tsv, encoding="utf-8").read().split("\n")[1:]:
    if not line.strip():
        continue
    if re.match(r"\d{4}-\d\d-\d\dT", line):
        recs.append(line.split("\t"))
    else:
        recs[-1].append(line)


def f(r, i):
    return r[i] if len(r) > i else ""


def cat(r):
    u = f(r, 1)
    out = f(r, 5) if len(r) >= 6 else ""
    blob = "\t".join(r)
    if "archive.org/wayback/available" in u:
        return "wayback"
    if "/mts/vol-" in u:
        return "volume"
    if "rights_page" in blob:
        return "rights"
    if "context_fetch" in blob:
        return "context"
    if "prior-month" in blob:
        return "prior"
    m = re.search(r"/mts/mts(\d\d)(\d\d)\.pdf", u)
    if m:
        yy = int(m.group(2))
        if "saved_pdf" in blob and "system/files" in u and yy != 0 or (yy == 0 and "saved_pdf" in blob):
            return "monthly_ok"
        if "404" in f(r, 2) and "system/files" in u:
            return "monthly_404"
        return "probe"
    return "other"


groups = collections.defaultdict(list)
for r in recs:
    groups[cat(r)].append(r)

L = []
w = L.append
w("# Source and rights log: Treasury (Monthly Treasury Statement, Table 4)")
w("")
w("Compiled by the Treasury researcher agent, 2026-12-21. Study root: top_income_nowcast. No terms were accepted, no account was created, nothing was paid, no login, API key, paywall or technical access control was met or bypassed. Only direct HTTPS GETs of public files, with a descriptive User-Agent and a pause between requests, were made. TLS verification was never disabled.")
w("")
w("## 1. Seal compliance")
w("")
w("Instruction (verbatim): \"Do not fetch or open anything for months dated 2019 or later, nor any file published on/after 2019-03-29. Stop at September 2018.\"")
w("")
w("- Fetch scripts (`code/fetch_mts.sh`, `code/fetch_prior_month.sh`) refuse any year above 2018. The latest statement fetched is September 2018 (`mts0918.pdf`), and the latest month in the CSV is September 2018.")
w("- The Internet Archive availability API was queried for the 42 target files. Capture timestamps at or after 20190329 were discarded by the script and never opened (%d such API responses; outcome `wayback_availability_discarded_seal`). Only the timestamp metadata of those responses passed through the script; no archived content from 2019 or later was fetched." % sum(1 for r in groups['wayback'] if 'discarded_seal' in "\t".join(r)))
w("- A pattern search of `logs/url_attempts.tsv` for file names or dates in 2019 or later found nothing.")
w("- Context documents fetched are all dated 2018 or earlier (IRS and Treasury releases, one CRFB review of 2009-10-20). The IRS Florence release (IR-2018-187) is dated 2018-09-15; its text mentions a 2019 deadline (January 31, 2019), which is the content of a 2018 document, not a 2019 dated item.")
w("- Pages deliberately NOT opened because they list post-2018 items: Fiscal Service MTS index pages (`fiscaldata.treasury.gov`, the `previous` MTS index, release calendars) and the IRS 'Tax Relief in Disaster Situations' index.")
w("")
w("## 2. Incidental exposure register")
w("")
w("The study directive (logs/directive.md) bars prices, returns, consensus, Kalshi, live orders, payment and new accounts, and asks that accidental exposure be registered. None of the items below was used, stored, or allowed to influence a value.")
w("")
w("| Item | What was seen | Handling |")
w("|---|---|---|")
w("| Motley Fool and Fox Business article pages (fetched through the web-fetch tool for release dates only) | Live-ticker boilerplate in the tool output: stock index levels, crypto and stock prices, as of the fetch date | Not used. Only the article date, time and wording about release timing were taken. Nothing stored beyond a short citation string in the CSV evidence column. |")
w("| Web search result titles and URLs | A few items dated after the seal, e.g. a page titled with a May 2026 date, a FRASER 2026 blog title, and fiscaldata.treasury.gov release-calendar and MTS 'previous' index URLs | Seen as titles/URLs only; never opened, fetched or used. |")
w("| IRS Florence release (IR-2018-187) | Mentions a deadline in January 2019 | Document is dated 2018-09-15 (inside the window); used only to note the Sept 17, 2018 estimated-payment relief. |")
w("| Prices, returns, consensus, Kalshi, orders, payments, accounts | None sought or received | none |")
w("")
w("## 3. Rights analysis")
w("")
w("| Question | Finding | Evidence |")
w("|---|---|---|")
w("| Copyright status | The Monthly Treasury Statement is a work of the U.S. Government prepared by Treasury (Bureau of the Fiscal Service); works of the U.S. Government are not subject to copyright in the United States (17 U.S.C. section 105). | Statute (general knowledge; not a quote from a Treasury page). The retrieved Treasury policy pages (section 6) are privacy and legal notices and make no copyright claim over the MTS. |")
w("| Retrieval | Public, no login, no API key, no paywall, no click-through terms met. Plain HTTPS GET of `fiscal.treasury.gov/system/files/files/reports-statements/mts/` files. | Section 5 log: HTTP 200 application/pdf. |")
w("| Automation | No restriction found. The Fiscal Service robots.txt, read through the web-fetch tool, did not disallow `/files/` or `/system/files/`. Fetching was gentle: about %d non-API requests in total, a 0.5 s pause between requests, a descriptive User-Agent (`research-retrieval/1.0`), no parallelism. | robots.txt read (not saved to disk, and not recorded in the TSV: see section 4 caveat); scripts in `code/`. |" % (len(recs) - len(groups['wayback'])))
w("| AI processing | No term found that forbids processing public government documents with automated or AI tools. The Treasury and Fiscal Service pages retrieved are a privacy policy and legal notices; none addresses machine processing. Absence of a stated prohibition is not an affirmative grant; the copyright point above is the stronger basis. | Section 6 pages: `sources/raw/rights/`. |")
w("| Storage | Raw PDFs stored locally under `sources/raw/` (about 750 MB including other researchers' files), hashed in `sources/raw/MANIFEST.sha256`. Storage of a U.S. Government work is not restricted by copyright. The CSV stores extracted numbers and short citation strings, not reproduced pages. | `sources/raw/`, `MANIFEST.sha256`. |")
w("| Bound-volume scans (FY1980 to FY1998) | Hosted by the Fiscal Service on the same site, PDFs created 2020; same U.S. Government work status. Pages were read visually and transcribed by hand; OCR text layer used only for page finding. | Section 5, volume group. |")
w("| FRASER (St. Louis Fed) | Terms of use, robots and several pages returned HTTP/2 INTERNAL_ERROR so the terms could not be read. No FRASER data was used anywhere. | Section 6 log rows. |")
w("| Internet Archive | Used only through the public availability API for capture-date metadata (public-by evidence). Archived content was not downloaded. Terms page fetched (`archive.org/about/terms.php`). | Section 5 and the Wayback table (section 7). |")
w("| News articles (Reuters via Fox Business/NBC, AP via CSMonitor, Bond Buyer, Motley Fool, NPR) | Read for publication date and timing wording only. Not stored beyond short citation strings in the CSV evidence column. No quoted passage longer than a few words. Third-party copyright applies to these articles; they are used as dated evidence, not redistributed. | CSV `release_evidence`. |")
w("| CRFB document | `Final_Monthly_Treasury_Statement_FY_2009_10-18-09.pdf` used only for the 2009-10-20 date; third-party document, stored locally as source evidence only. | Context group. |")
w("")
w("Conclusion: no legal or contractual obstacle to retrieval, automated extraction, AI-assisted processing, or local storage of the Treasury files was found. Residual uncertainty: the Treasury/Fiscal Service terms were found only as privacy and legal-notice pages; a reader who wants certainty on machine-processing terms should have counsel check them.")
w("")
w("## 4. Source inventory")
w("")
w("| Group | Count | Location | Use |")
w("|---|---|---|---|")
w("| Monthly statements, June and September 1998 to 2018 (original hosted PDFs) | %d | `sources/raw/mts/` | Primary values 1998 to 2018, one PDF per month |" % len(groups['monthly_ok']))
w("| Prior-month statements, May and August 1998 to 2018 | %d | `sources/raw/mts_prior_month/` | Vintage check only (FYTD difference against the original earlier-month statement); not used for values |" % len(groups['prior']))
w("| Bound-volume scans FY1980 to FY1998 | %d | `sources/raw/mts_vol/` | 1985 to 1997 monthly-issue pages (visual transcription); 1980 to 1984 (Table III layout); vol-27 (FY1998) cross-check only |" % len(groups['volume']))
w("| Context documents (IRS/Treasury releases, news, CRFB) | %d fetched | `sources/raw/context/` | Release dates and disaster/deadline context |" % len(groups['context']))
w("| Rights pages | %d fetched | `sources/raw/rights/` | Section 6 |" % len(groups['rights']))
w("| Wayback availability API responses | %d | not saved (metadata only) | Public-by evidence |" % len(groups['wayback']))
w("")
w("Two early probes were discarded and not hashed: an HTML landing page returned for a PDF URL, and UNT web-archive wrapper pages returned for IRS Publication 505 (deleted; the safe-harbor percentage phase-in is therefore unverified and labelled so in the trace).")
w("")
w("Caveat on completeness of the URL log: pages read through the web-fetch and web-search tools (rather than curl) are only partly present in `logs/url_attempts.tsv`. Present: Fox Business, Bond Buyer, NPR, Treasury press releases, IRS pages. Not present as TSV rows: the Motley Fool and NBC News (Reuters) and Christian Science Monitor (AP) articles, and the Fiscal Service robots.txt, which were read through the web tools; their publisher, headline and date are recorded in the CSV `release_evidence` column, but exact URLs were not preserved in the log. The web searches used for discovery (queries on MTS release dates, Treasury budget-results statements, IRS disaster relief postponements, Fiscal Service and Treasury privacy and legal pages, and 2012 to 2014 deficit news) are likewise not logged verbatim.")
w("")
w("## 5. URL attempt log (complete file: `logs/url_attempts.tsv`)")
w("")
w("The TSV has one row per fetch attempt: UTC time, URL, HTTP code, content type, bytes, outcome, note. Totals: %d rows (%d Wayback API, %d other)." % (len(recs), len(groups['wayback']), len(recs) - len(groups['wayback'])))
w("")
w("### 5.1 Monthly statements June and September, hosted path that works")
w("")
ok = groups['monthly_ok']
w("%d requests, all HTTP 200 application/pdf, outcome `saved_pdf`. Years 1998 to 2018, months 06 and 09 (the two calibration fetches of mts0614 and mts0914 included)." % len(ok))
w("")
w("| File | HTTP | Bytes | Outcome |")
w("|---|---|---|---|")
for r in sorted(ok, key=lambda r: (f(r, 1)[-6:-4], f(r, 1)[-8:-6])):
    w("| %s | %s | %s | %s |" % (f(r, 1).rsplit("/", 1)[1], f(r, 2), f(r, 4), f(r, 5)))
w("")
w("### 5.2 Pre-1998 monthly files (June and September 1985 to 1997)")
w("")
w("%d requests, all HTTP 404 (`system/files/.../mtsMMYY.pdf` for 85 to 97). Monthly PDFs before 1998 are not hosted at this path. Pre-1998 data therefore come from the bound-volume scans in 5.4." % len(groups['monthly_404']))
w("")
w("### 5.3 Probes and other path variants")
w("")
w("| URL | HTTP | Outcome | Note |")
w("|---|---|---|---|")
for r in groups['probe'] + groups['other']:
    w("| %s | %s | %s | %s |" % (f(r, 1), f(r, 2), f(r, 5), f(r, 6)))
w("")
w("### 5.4 Bound volumes (FY1980 to FY1998)")
w("")
w("| File | HTTP | Bytes |")
w("|---|---|---|")
for r in sorted(groups['volume'], key=lambda r: f(r, 1)):
    w("| %s | %s | %s |" % (f(r, 1).rsplit("/", 1)[1], f(r, 2), f(r, 4)))
w("")
w("### 5.5 Prior-month statements (vintage check only)")
w("")
w("%d requests, May and August 1998 to 2018, all HTTP 200 application/pdf, outcome `saved_pdf` (note `prior-month consistency check`). File names `mts05YY.pdf` and `mts08YY.pdf`; see the TSV for each row." % len(groups['prior']))
w("")
w("### 5.6 Context documents")
w("")
w("| URL | HTTP | Note |")
w("|---|---|---|")
for r in groups['context']:
    w("| %s | %s | %s |" % (f(r, 1), f(r, 2), (f(r, 6) or f(r, 5)).replace("|", "/")))
w("")
w("Failures and non-uses among context fetches: `investinglive.com` returned HTTP 202 with an empty body (not used); the three `webarchive.library.unt.edu` Publication 505 URLs and the UNT MTS index URL returned small HTML wrapper pages rather than the document (Pub 505 copies deleted; not used). Other news sites tried through the web tools (UPI, Bloomberg, Columbian, CNN Money, AOL) returned 403 or 404 and were not used.")
w("")
w("## 6. Rights and policy pages")
w("")
w("| URL | HTTP | Result |")
w("|---|---|---|")
for r in groups['rights']:
    code = f(r, 2)
    note = "fetch failed (HTTP/2 INTERNAL_ERROR)" if code.startswith("curl") else ("ok, read" if code == "200" else "not found")
    w("| %s | %s | %s |" % (f(r, 1), code.split(":")[0] if code.startswith("curl") else code, note))
w("")
w("Guessed URLs `fiscal.treasury.gov/privacy.html`, `/legal.html` and `home.treasury.gov/utility/privacy` returned 404. The actual pages, found by web search, are `www.fiscal.treasury.gov/about-us/privacy-policy` and `home.treasury.gov/footer/privacy-act/privacy-policy` (privacy and legal notices). No explicit copyright, redistribution or automated-access restriction was found on them. Stored under `sources/raw/rights/`.")
w("")
w("## 7. Internet Archive availability: earliest capture per statement")
w("")
w("Source: `data/_wayback_earliest.json` (script `code/wayback_earliest.py`). For each target file, six URL patterns were queried through the availability API; the earliest returned capture on or before 20190328 is shown. Captures are weak public-by evidence only (a capture shows a file existed at that URL by that date, not when it was first released). Captures at or after 20190329 were discarded unseen.")
w("")
w("| Statement | Earliest capture (UTC) | Pattern | Captured in same calendar year |")
w("|---|---|---|---|")
for k in sorted(wb):
    items = [i for i in wb[k] if i.get("timestamp") and i["timestamp"] < "20190329"]
    if not items:
        w("| %s | none | none | n/a |" % k)
        continue
    e = min(items, key=lambda i: i["timestamp"])
    same = "yes" if e["timestamp"][:4] == k[:4] else "no"
    w("| %s | %s | %s | %s |" % (k, e["timestamp"], e["pattern"], same))
w("")
w("## 8. Web searches")
w("")
w("Web search was used only for discovery of source pages and release-date evidence. Search results are untrusted data; every value in the CSV comes from a fetched statement, not from a search snippet. Exact query strings were not logged (see section 4 caveat).")
w("")
open(os.path.join(root, "logs/SOURCE_AND_RIGHTS_TREASURY.md"), "w").write("\n".join(L))
print("written", sum(len(x) for x in L))
for k, v in groups.items():
    print(k, len(v))
