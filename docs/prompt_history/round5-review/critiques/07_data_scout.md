# Critique 07: Data engineer and free-data scout

## Verdict
Round 4 was clean, and its failure generalises: free data gives many units only when exposure is measured finely; as an industry characteristic (R4-L) it gave about eight. I checked host access for every source in my brief. No combination gives both many independent units and a market-priced outcome that an independent researcher could trade. The many-unit sources (QWI, QCEW, LAUS county, HMDA, FDIC branch deposits, ACS) all have non-market outcomes. The only free market price source, the Ken French library, is one time series per hypothesis. My answer to the main question is **none**. The nearest miss is a bank-level design: free FDIC branch deposits give each bank its exposure to low-income places. It becomes a market test only if price data is bought, and its effect size has no external anchor yet.

## What Round 4 got right
- Licence records came before data use, with "unverified" meaning "excluded" (`data/licences/README.md`).
- QWI lag and the missing first-print archive were measured by code (`round4/facts/qwi_release_lags.json`, `c11_first_print.json`).

## Top flaws or risks in Round 4
1. **The "many cells" illusion was found at the power gate, not at the data gate.** QWI has 8,788 cells, but exposure was an industry average (`round4/exposure/README.md`, step 4). Sector effects absorb R-squared 0.780 of it (`summary.json`). A data gate could compute effective units from the exposure file alone (inverse Herfindahl of residualised exposure weights) and kill such a card before any outcome load.
2. **The licence table omits hosts that refuse or block automated access.** I checked from this session on 2026-12-17:
   - `data.bls.gov/robots.txt` reads `User-agent: * / Disallow: /`. The QCEW open-data CSV slices and the BLS API pages on that host are off-limits, so BLS ingestion must stay on the LABSTAT flat files.
   - `www.bls.gov` and `download.bls.gov` return 403 "Access Denied" to a generic User-Agent, so the approved BLS contact is required on those hosts.
   - The Census API page says "An API key must be used with all data queries". A key means signing up, which the rules forbid, so Census data must come from the flat files on `www2.census.gov` (no `User-agent: *` block) and `lehd.ces.census.gov` (`Disallow:` empty).
   - `www.ffiec.gov` serves a CAPTCHA page, and `www.fdic.gov` returns 403.
   None of these hosts has a licence record yet.
3. **`governance/fetch_allowlist.yaml` does not list `dartmouth.edu`.** Yet the French library was used (G_data record): either that fetch path ignores the allowlist or went around it. Owner to decide.

## Free sources inventory (checked 2026-12-17; "unv." = unverified)

| Source | Finest unit | Frequency, lag | Contact / access | Market-priced? |
|---|---|---|---|---|
| BLS QCEW (LABSTAT) | county x NAICS6 | quarterly, ~5 months (unv.) | BLS contact (approved) | no |
| BLS CES state/metro | state, metro x supersector | monthly, ~3-5 weeks (unv.) | BLS contact | no |
| BLS LAUS | county | monthly, ~1-2 months (unv.) | BLS contact | no |
| BLS OEWS | state/metro x SOC; national NAICS4 x SOC | annual (May reference), ~11 months (unv.) | BLS contact | no |
| BLS CPI by area | about 23 metro areas | monthly or bimonthly, ~2 weeks (unv.) | BLS contact | no (few units) |
| Census QWI | state x NAICS4 x age | quarterly, 3 quarters (verified, repo) | none; flat files | no |
| Census LODES, CBP, ACS 1-year | block / county / PUMA | annual, ~1-3 years (unv.) | none; flat files only (API needs key) | no |
| Census Household Pulse (HTOPS) | state, household microdata | roughly every 2 months. The Nov 2026 cycle was released 2026-12-16 (verified) | none; flat files | no |
| BEA regional | county income | annual / quarterly state | **blocked**: `apps.bea.gov` robots disallow all except listed paths; the API needs a UserID signup (signup page seen; requirement unv.) | no |
| HMDA (ffiec.cfpb.gov) | loan, lender, tract | annual. 2025 data released 2026-03-31 (verified) | none; robots `Disallow:` empty (verified) | loan rate spread is a price, but not a tradable one |
| CFPB complaints | company x ZIP3 | daily (unv.) | none; `files.consumerfinance.gov` has no robots file | no |
| FDIC BankFind / Summary of Deposits | bank branch | SOD annual (June 30); financials quarterly (unv.) | `api.fdic.gov` answered 200 to one probe; terms unv. | no |
| Treasury Fiscal Data | national | daily | robots `Allow: /` (verified) | auction yields: one national series |
| Ken French library | 49 industries, factors | monthly | robots allows the library path (verified); no redistribution | yes, but one series per spread |

For any host not marked, User-Agent and contact needs were not tested. Only BLS demonstrably needs the declared contact. SEC EDGAR also needs one and stays excluded.

## Candidate free-data themes considered
The brief's bar: two-sided alpha 0.01, power 0.80, so z = 2.576 + 0.842 = 3.42. The lab's "z above 3" variant gives 3 + 0.84 = 3.84. I use 3.84. MDE in SD units = 3.84 / sqrt(N_eff).

1. **Bank-level exposure to low-income places (FDIC SOD x LAUS/QCEW/ACS), outcome = bank charge-offs and deposit flows (call-report financials via FDIC).**
   - Units: about 4,000+ insured banks (unv.). Because banks share local markets, N_eff is nearer the number of distinct deposit-weighted market mixes, perhaps a few hundred (a gate must compute it).
   - Power: at N_eff = 300, MDE = 3.84 / 17.3 = 0.22 SD. That is reachable on paper.
   - Anchor: none that I verified.
   - Inequality content: real (losses fall on lenders to low-wage places).
   - Forward wait: quarterly financials, so 8 to 10 forward quarters fit in 36 months.
   - Trade path: none. The outcome is not a price, and most units are unlisted. **Fail on the goal**: claim level 3 at best.
2. **HMDA price dispersion by borrower income.**
   - Millions of loans and thousands of lenders.
   - Data dated before registration is sealed or model-seen. Only the 2027 and 2028 files (released about March 2028 and March 2029) count, which is two annual cross-sections.
   - A lender's rate spread is not a security that an independent researcher can trade. **Fail.**
3. **French industry spreads tilted by any free regional or age incidence.** One time series. R4-M already showed a median of 492.7 years for 2 percent per year (`round4/power/R4-M/years_needed.json`). **Fail.**
4. **CFPB complaints or Household Pulse hardship predicting consumer-firm returns.** Needs firm prices (none free). **Fail.** Treasury auctions: one national series. **Fail.**

In short: free many-unit sources measure labour or credit outcomes; free prices are national or industry-level. The only bridge is a firm-level geographic footprint, which free data has only for banks (SOD) and mortgage lenders (HMDA), and their prices are not free.

## If none: the smallest paid or approval-only option that changes the answer
- **Step 0, free and owner-approved: a declared contact for sec.gov.** It buys fundamentals and filing dates for listed firms, including listed bank holding companies. It buys no prices, so on its own the result is still "none".
- **Step 1: Norgate US package, USD 270 to 787.50 for 12 months.** This is the public price in `round4/proposal/sources.md`. Which tiers include delisted securities, and the licence terms for AI processing, are unverified.
  - Combined with free SOD exposure, it gives a market-priced test. The outcome is earnings-window abnormal returns of listed banks (a few hundred, unv.), sorted by each bank's deposit-weighted exposure to low-income-county stress, using only data available before the earnings date (LAUS county, QCEW).
  - Arithmetic, with assumed numbers. Take a 3-day abnormal-return SD of 4 percent (an assumption, unverified).
    - 300 banks x 8 quarters = 2,400 events. If regional co-movement cuts N_eff to 600, MDE = 3.84 x 4% / sqrt(600) = 0.63 percentage points per SD of exposure.
    - At N_eff = 2,400, the MDE is 0.31 points.
    - The forward wait is 8 quarters (about 27 months including the lag), which fits the 36-month horizon.
  - The binding gap is the plausible effect. I found no external anchor for how far bank earnings-window returns move with depositor-area income stress. Without one, the gate cannot pass, and a lab that tries would have to find one first.
  - Trade path if it passed: a regional-bank long-short or long-only tilt around earnings; small banks have wide spreads and costly borrow, so use 2x to 3x cost haircuts.
- **Step 2:** firm workforce data (Revelio, Lightcast; price not public) fixes R4-L's unit problem but still has no price outcome.

## Must-have clauses for a Round 5 prompt, or for a programme close-out report
- "Before any power run, the data gate computes effective units from the exposure file alone: 1 / sum(w_i^2), where w_i are the normalised squared residualised exposures after required controls. A card with N_eff below 3.84^2 / (plausible effect in SD)^2 is dropped without loading outcomes."
- "Every licence record states the host's robots.txt verdict (quoted lines), the response to a generic User-Agent, and whether a key or signup is required. Hosts that require signup (Census API, BEA API) are excluded; their flat-file mirrors are allowed only if robots permits."
- "No time cluster count below 12 may carry identification. In a 36-month forward window, identification must be cross-sectional."
- "The close-out report states: free US data provides many units only for labour and credit outcomes; free prices exist only at national or industry level; the bridge (firm-level geographic footprint plus firm prices) requires at minimum a sec.gov contact approval and a paid price file with delisted securities."
- "Any bank-footprint design must name an externally published effect anchor before its gate; author judgement is not an anchor."
