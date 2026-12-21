ROLE: Customer researcher (requested model Sonnet, high effort), instance GROUP_X. Folder:
/home/user/wgs/customer/GROUP_X (EDGAR document cache in /home/user/wgs/raw/edgar/10k/).

Goal: dated, evidence-backed company-to-category assignments, built WITHOUT looking at any future revenue or
outcome. Read PROTOCOL.md section 2 (rules are frozen there; do not change them).

Inputs: /home/user/wgs/customer/candidates.csv (cik, name, SIC, n_10k, group) — handle only rows with
group == GROUP_X. /home/user/wgs/customer/candidate_10k_filings.csv lists each candidate's original 10-K
accessions (adsh, period, filed) filed 2010-06-01..2018-03-31. Category dictionary and H: PROTOCOL.md sec. 2;
the CE table is saved at /home/user/wgs/raw/ce/q.txt (text of the 2010 aggregate shares PDF).

Rule (frozen): an issuer is assigned category k for the dates after a given 10-K is public only if that 10-K
(or earlier filings) documents that >= 70% of consolidated revenue is direct US consumer sales in the single
dictionary category k. Combine separate disclosures as lower bounds: US share a and category share b ->
max(0, a+b-1); with a separate direct (retail vs wholesale/franchise) share c -> max(0, a+b+c-2). If the filing
says all/substantially all operations/revenues are in the US, a = 1.0 (quote it). Wholesale, franchise royalties,
fees/rent from franchisees, sales to businesses/government, and supply sales to franchisees are NOT direct
consumer sales. Restaurants: subtract disclosed alcohol share from Food away from home; if undisclosed, flag
alcohol_undisclosed (do not reject for that alone). Pharmacies: only out-of-pocket consumer share counts.
Utilities: residential revenue share of consolidated revenue. Indeterminate -> reject (reason indeterminate).
A later filing never classifies an earlier date. SIC only guides discovery.

Procedure:
1. Screen every issuer in your group using its earliest relevant 10-K = the latest 10-K filed on or before
   2012-04-01, or if none, its first listed 10-K. Fetch the filing index and main 10-K document from EDGAR,
   extract Item 1 (Business) and revenue-mix / geography passages programmatically (keywords such as
   "United States", "international", "franchise", "wholesale", "percent of net sales", "residential",
   "company-operated", segment tables), and judge. Reject with a quoted reason if structural exclusion is clear
   (sells mainly through wholesale/retailers, mostly business/government customers, > 30% non-US, multiple
   categories none near 70%, product not in the dictionary). Otherwise mark "proceed".
2. For each "proceed" issuer, evaluate EVERY listed 10-K: record a, b, c (as disclosed), the bound, accept/reject,
   category, verbatim evidence quote(s) (<= 300 characters each) with the document URL and section/table.
3. Before scaling, demonstrate on 3 issuers end to end and save to demo.md.
GROUP A only, additionally: (i) audit Darden Restaurants' fiscal-2015 10-K (filed mid-2015) as a mapping exercise:
verify geography and ownership independently (company-operated vs franchised, US vs outside US, alcohol); do not
presume inclusion; write darden_2015_audit.md. (ii) Reproduce H for two distinct categories and one exclusion
(an issuer rejected) from original records; verify the CE 2010 aggregate-shares table was public before
2012-04-01 (find the BLS CE 2010 release date, September 2011, from a dated BLS source) -> feasibility.md, and
write customer/GROUP_A/ce_weights.csv with every dictionary row: category, Q1 share, Q2 share, H.

Outputs (CSV, UTF-8): screen.csv (cik, name, sic, adsh, filed, url, decision proceed/reject, reason_code,
evidence_quote); assignments.csv (cik, name, adsh, filed, period, category, us_share, category_share,
direct_share, bound, decision accept/reject, reason_code, flags, evidence_quote, evidence_url, reviewer);
counts.md (issuers after each filter, accepted issuer-years by category); SOURCES_AND_RIGHTS.md (EDGAR terms:
fair access, automated use, storage). Checkpoint: append to the CSVs as you go so a stalled run can be resumed;
keep a progress.txt with the last cik done. Keep context small: print only short snippets, decide, write rows.
Be thorough and persistent; there is no lookup quota, but stay within 3 SEC requests per second.
