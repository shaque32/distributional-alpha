ROLE: Accounting analyst (requested model Sonnet, high effort). Folder: /home/user/wgs/acct.

Context: an earlier development study (protocol sha256 7adf3ce7..., folder
/mnt/project-files/wage-gap-earnings/, READ-ONLY: never modify anything there) built an SEC FSDS accounting panel.
Raw FSDS archives 2010q1..2018q4: /mnt/project-files/wage-gap-earnings/raw/fsds/*.zip (manifest MANIFEST.json).
Its code: code/accounting.py, code/common.py, tests in tests/, outputs in out/acct/ (facts.csv.gz,
quarters.csv.gz with one row per cik x fiscal quarter incl. R_standalone, O_standalone, filed, period, pos, sic,
countryba). Read PROTOCOL.md there (sections 0 and 2) and /home/user/wgs/PROTOCOL.md section 3 (this study).

Tasks:
1. Verify each component before reuse: date guards (archive range refusal, sealed dates), issuer identifiers
   (cik), original-quarter extraction (no amendments, qtrs=1, Q4 = FY - 9M from original Q3 10-Q with same tag),
   filing timestamps (filed), fiscal position logic, and its tests. Copy code into acct/code_reused/ (do not edit
   the originals), rerun its tests there (pytest) and record results. Spot-check 5 random issuer-quarters against
   the original EDGAR filings (revenue, operating income, period, filed date). Write acct/REUSE_AUDIT.md listing
   each component, how verified, and any difference.
2. Gap and repair: compare EDGAR full-index (form.idx, 2010Q1..2018Q4) original 10-Q and 10-K accessions with
   FSDS sub.txt adsh. Report, for every archive quarter, counts of index filings missing from FSDS (all issuers),
   and in particular the reported 2016-08-29..2016-09-27 gap in the 2016q3 archive. For the candidate issuers in
   /home/user/wgs/customer/candidates.csv (807 ciks), recover every missing original 10-Q/10-K from its original
   XBRL instance on EDGAR (same tags, same rules: R priority Revenues, RevenueFromContractWithCustomerExcluding
   AssessedTax, SalesRevenueNet, RevenueFromContractWithCustomerIncludingAssessedTax, SalesRevenueGoodsNet,
   SalesRevenueServicesNet; O = OperatingIncomeLoss; consolidated context only, duration 1 quarter or YTD/annual
   for Q4 derivation). Log unresolved holes (filing has no XBRL, parse failure) and which candidate issuers they
   affect. Output acct/repaired_filings.csv and acct/GAP_REPORT.md.
3. Build acct/panel.csv for the 807 candidate ciks, one row per cik x fiscal quarter, from FSDS + repairs:
   cik, name, sic, countryba, adsh, form, fp, fy, period, filed, pos (fiscal position 1-4), R, O, rev_tag,
   R_status, O_status, quarter length in days (period minus previous fiscal quarter's period end, same issuer,
   window 80-100 days else NA), source (fsds/repair), flags (noncomparable, duplicate conflict, Q4 derived).
4. Build acct/origins.csv per PROTOCOL section 3: for each row with T = filed + 1 day in 2012-04-01..2018-03-31:
   link q-1, q-2, q-4, q-5, q+1, q+2 by the period-end windows (no "next available"), each with its R, O,
   period, filed, adsh, length; compute g0, g1, size, m, dm; checks: public-before-T for all inputs, $10m and
   positivity screens, comparable-weeks rules, irregular-length exclusion, timing rule (T inside q+1, strictly
   before q+2 begins, using the known calendar); input_status with precedence-ordered reasons. DO NOT compute
   or look at the outcome here.
5. Build acct/labels.csv separately (outcome side, written to a separate file, do not summarize outcome values,
   do not compute any statistics of Y): for each origin, the q+2 original filing (filed after T, within 270 days
   of T, on or before 2018-12-31), R(q+2), Y = 100*(R(q+2)/R(q-2) - 1), label_status (scored, late, missing,
   exited, noncomparable incl. week-length mismatch), filed date of the label.
6. Recover fiscal calendars: flag 52/53-week issuers and 14-week quarters; log mergers/exits/accounting changes you
   observe (e.g., change of fiscal year end, transition forms 10-KT/10-QT).
7. Report counts after each filter in acct/COUNTS.md and audit two complete forecast timelines (origin filing,
   all input filings, label filing, with EDGAR URLs) plus one exclusion in acct/TIMELINES.md.
Code in acct/code/ with a single rerun command documented. Write tests (pytest) for the window linking, the
timing rule and the public-before-T guard (acct/tests/).
