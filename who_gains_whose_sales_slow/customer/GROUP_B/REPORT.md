# REPORT: Customer researcher GROUP_B

## What was produced (all in /home/user/wgs/customer/GROUP_B)
- screen.csv: 407 issuers screened on the latest 10-K filed on or before 2012-04-01 (or the first listed 10-K). Evidence quotes are extracted verbatim by script from the saved filing text.
- assignments.csv: every listed 10-K (489) of the 95 "proceed" issuers with a, b, c, bound, decision, reason, flags, evidence quote and URL.
- counts.md, demo.md (Dillard's, Blue Nile, Bon-Ton), SOURCES_AND_RIGHTS.md, raw_manifest.csv (sha256 and URL of 1,600 cached files), progress.txt, scripts/ (fetch, evaluate, finalize; every number reproducible with `python3 -I scripts/evaluate.py` then `scripts/finalize.py`).

## Counts
- 407 candidates -> 95 proceed (312 rejected at screening) -> 38 issuers with at least one accepted 10-K; 148 accepted issuer-years of 489 evaluated.
- Accepted by category (issuer-years / issuers): Apparel and services 117 / 31; Household furnishings and equipment 21 / 4; Personal care products and services 6 / 1; Food at home 4 / 2.

## Method limits (important)
1. Evaluation is rule-based text extraction plus a hand-written config per issuer, not a line-by-line human reading of 489 filings. Accept requires: no foreign operations found (or an explicit all-US statement, or a stated international share), a category share (numeric merchandise table, or a company that describes itself solely as a retailer of that category), and no wholesale or franchise mention that is not benign.
2. 109 of the 148 accepted issuer-years rely on b = 1.0 from a descriptive statement (flag b_descriptive_single_category) rather than a numeric mix; 17 rely on an explicit all-US sentence; 5 use a stated international share (Blue Nile, a about 0.83 to 0.84). Treat the descriptive ones as lower-confidence in any sensitivity run.
3. Indeterminate rejections (322 filings) are over-inclusive: any foreign store mention without a disclosed foreign revenue share, any unparsed mix table, and any unmatched wholesale or franchise mention rejects the filing. Known false-negative examples: filings whose only foreign signal is a Canadian store count (Pier 1, Bed Bath & Beyond, Children's Place, Williams-Sonoma, Ross-type department stores without a category table), and years where a company dropped its mix table (Kohl's after 2014, Nordstrom after Canada entry in 2014, Hibbett before 2014). A person should review those if coverage is too thin.
4. The category mapping for Pier 1, Williams-Sonoma, Kirkland's (gifts, holiday items), Tuesday Morning, Ulta (salon services) and Tilly's/Citi Trends (hardgoods, home) is judged from descriptions only. Ulta, Nutrisystem and Blue Apron were mapped to Personal care products, Food at home and Food at home respectively without numeric confirmation of the mix.
5. Education, hospitals, casinos, hotels, funeral, propane and fuel oil issuers were rejected at screening (government- or insurer-paid revenue, product not in the dictionary, or mixed customers); this is a judgment, listed in screen.csv with the quoted business sentence.
6. Syms/Trinity Place was rejected for all years (Chapter 11 liquidation). Michaels, Genesco, Macy's, Ross, Belk, Burlington, Gordmans, Zulily, Netflix, Zipcar, Chegg, Guitar Center, Town Sports, Life Time and Monro were kept as "proceed" but have no usable numeric category disclosure in the text, so all their filings are indeterminate (not proven non-qualifying).

## Problems and unfinished items
- No numeric foreign share was extracted from segment notes for companies with Canada or Europe stores; a second pass could read those notes and may add accepts.
- AMC, United Artists, Regal and Digiplex (Fees and admissions) have admissions share below the 70 percent bar or not stated; all rejected.
- Cato's main document is a cover file; financial statements sit in an exhibit and were not read, but the business text was enough for the descriptive test.
- A User-Agent was used from SEC_UA and never written. The SEC webmaster FAQ page returned no content, so terms rely on privacy.htm only.
- Not done (GROUP A only): Darden audit, CE weights, feasibility.
