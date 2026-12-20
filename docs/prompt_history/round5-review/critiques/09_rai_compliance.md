# Critique 09: Responsible AI and compliance reviewer

## Verdict
Round 4 was the most compliant round so far. It kept a licence record for every source, refused EDGAR rather than sending an unapproved contact, respected robots.txt at BEA, cut ingestion at 2019Q4 and 2022-10 while streaming, committed no French return rows, and wrote its null as "a statement about power, not about the world". It has three accuracy gaps: it claims more than one design version supports, it describes an unverified robots exclusion as verified, and it cleared Ken French data while terms questions were still open. My direct answer is **none**. I found no theme that is licence-clean on free data, clears the power gate at an externally anchored effect, and ends in a price an independent researcher could trade. Every candidate fails on licence or contact, on one-time-series power, or on contamination. The programme should close out under section 7.

## What Round 4 got right
- Licence records with quoted terms before ingestion (`data/licences/*.md`).
- No contact address was sent to sec.gov (`data/licences/sec_edgar.md`). The BLS contact is read from `LAB_CONTACT` and is not committed. The Round 4 test fixture uses a reserved `.invalid` domain.
- O*NET 27.0 (August 2022) was used rather than the current 31.1, with the full CC BY attribution and a change notice (`round4/exposure/README.md`).
- The disclaimer is present and the claims language is restrained. There is no "edge" or "alpha" wording, and the "market-level tests run with power to date: 0" line is kept.

## Top flaws or risks in Round 4

1. **The headline over-generalises from one design version.** `report_4.md` says free data "cannot test even the labour-market incidence leg with power within the programme's 36-month horizon." The evidence is one power run of one design (R4-L v1). That run used one exposure score at NAICS4 with the adversary's controls (`round4/power/R4-L/v1_power.json`), and two design versions were deliberately left unspent (`round4/decisions/D1_no_further_design_versions.md`). The claim that holds is narrower: "an industry-level Felten exposure contrast, net of sector, routine-task and wage controls, has about 8 effective units and cannot reach the gate." A close-out report must use the narrow wording.

2. **Ken French was "cleared" against the spec's own rule.** SPEC_R4 5.6 says "Unverified terms mean excluded." `data/licences/ken_french.md` marks automated download and AI processing as "unverified" and says "if the director counts unverified automated download as exclusion, French is excluded (R4-M cannot run)." The lab then downloaded the zip by script and an agent processed it (`round4/power/R4-M/years_needed.json`, `source.url`). The harm is small (only summary statistics were published, which the terms allow), but the report does not disclose it as a deviation.

3. **"BEA bridge barred by robots.txt" is stronger than the record.** `data/licences/bea_pce_bridge.md` says the bridge path is "not on the part of the list read" and that its location was "not independently confirmed this session". The correct statement is "treated as barred: location and robots status unverified." The record also notes an owner's manual download could be reconsidered; the report omits that owner action.

4. **The exposure score was chosen after the shock, and the report omits this.** The Felten LM-AIOE was published in March 2023, and its language-modelling weight was set because of ChatGPT (`data/licences/felten_lm_aioe.md`; `round4/gates/G_data.yaml` `exposure_vintage_note`). `report_4.md` says only "built without labour-market outcomes". It omits that the spec's pre-2022-11 preference was not met.

5. **The design choice is contaminated even though the data are clean.** R4-L's contrast (ages 22-24 against 35-54) mirrors the post-2024 "Canaries" finding (22-25 year-olds; that paper's age band is from memory and unverified). The contamination register lists that paper as "motivation only" (`round4/contamination_register.csv`). Forward data would still be clean, but a pass would replicate a result the market had already read ("known and priced", 5.5). The two-row register cannot capture what the models know about 2024 to 2026, so it should not be presented as complete.

6. **Governance residue is disclosed but unresolved.** 87 earlier commits sit under the owner's account, and `governance/approvers.yaml` still lists it. `governance/state.json` is stale. The fetch allowlist still lists excluded domains. All are correctly listed as owner actions.

## Candidate free-data themes considered

**A. R4-F revived: consumer-firm revenue by customer income mix.** Outcomes from EDGAR, and the BLS CE income-quintile tables (cleared, public domain, 2023 and earlier) replace the BEA bridge. Units: several hundred firms, but exposure is assigned by CE spending category, so the effective units are categories, perhaps 10 to 15 (unverified count). Licence: EDGAR is approval-only, with no contact approved. Power: with about 10 clusters, Satterthwaite df is about 6 to 10. The one-sided critical t at the z>3 level (p = 0.00135) is 4.90 at df 6 and 3.96 at df 10. Adding the 80 percent quantile (0.91 and 0.88) gives an MDE of 4.8 to 5.8 standard errors. That is the same structure that put R4-L's MDE at 5.1 times plausible. There is no price stage, so it is claim level 3. **Fail: power, goal, and approval.**

**B. Low-income inflation gap against TIPS breakevens or Treasury auction tails.** Public domain; one national series. Using the repo's formula, years = 14.8 / SR^2: a Sharpe of 0.5 needs 59 years, and a 36-month verdict needs a Sharpe of 2.22. **Fail: power** (this is the Rounds 1 and 2 problem).

**C. State or municipal bond spreads against state income-distribution shocks.** Units: 50 states with strong common factors. Source: MSRB EMMA, whose terms on automated bulk use were not read, and whose historical bulk data I believe is a subscription product (unverified). **Fail: licence (unverified means excluded), then power.**

**D. Earnings-announcement reaction of low-income-customer firms.** This is the only design whose unit is events, not a spread. It needs single-name prices including delisted firms. Yahoo is personal-use only, Stooq has no terms, and EDGAR has no prices. **Fail: licence.** This becomes the paid option below.

**E. "K-shaped consumer": discounters against premium retailers.** One time series (fails as in B). It is also contaminated: the models have read 2022 to 2026 retailer results and the narrative around them, so any parameter choice is author-known. **Fail: power and contamination.**

## If none: the smallest paid or approval-only option that changes the answer
1. **Owner approves a contact for sec.gov (free, approval only).** This buys filing dates and fundamentals for consumer firms, which give event dates for D and the outcomes for A. On its own it does not change the answer: A stays at about 10 effective units and has no price leg.
2. **Smallest paid option that does change it: a survivorship-free US daily price file plus option 1.** Norgate's public page shows USD 270 to 787.50 for 12 months (`round4/proposal/sources.md`). Which tier includes delisted securities is unverified. Its licence for automated processing by AI agents, and for an independent researcher's own trading, is unverified and must be read before purchase. It buys roughly 300 to 600 consumer firms times 4 announcements a year, so 3,600 to 7,200 events in 36 months (assumed counts). Events cluster by week and macro news, so effective units are fewer (a guess: a few hundred event-weeks, far above about 8); the gate must compute this from real event-window volatility. The plausible effect has no clean external anchor yet. The anchor must come from pre-2024 published work and be checked, not recalled. For alternative data (Revelio, Lightcast), read the vendor's sourcing, privacy and no-MNPI representations before any spend.

## Must-have clauses for a Round 5 prompt, or for a programme close-out report
- *"Close-out headline: 'Under the free-data limits, no design tried reached the power gate. Market-level tests run with power to date: 0. This is a statement about the designs tried and their power, not about whether inequality is mispriced.' Do not write 'free data cannot test' without naming the designs and versions it covers."*
- *"Licence deviations table: any source used while a licence flag was 'unverified' (Ken French automated download and AI processing; QWI redistribution) is listed as a disclosed deviation, with what was published from it."*
- *"Exclusions are labelled by evidence: 'verified barred' only where the robots line or terms text was read for the exact path; otherwise 'treated as barred, unverified'."*
- *"The exposure vintage is stated in the main text: published after the shock, with a post-shock weight choice and no outcome data."*
- *"Contamination statement: the register lists known sources only. Model knowledge of 2024 to registration is assumed to cover every popular inequality or AI narrative. Any theme matching a published post-2022 finding counts as known and priced."*
- *"No contact identifier appears in any committed file, log, report or critique. Contacts are read from the environment at run time. Approval for each host is an owner action, recorded by the owner."*
- *"A Round 5 exists only on a written owner instruction naming the theme, the paid or approved input, and accepting the cumulative count (43 cards, 24 card tests). Before any spend, the vendor licence is read for storage, AI processing, derived publication and the owner's own trading use, and alternative-data vendors supply sourcing, privacy and no-MNPI representations."*
- *"Owner actions carried forward unchanged: allowlist cleanup, the approver identity in approvers.yaml, the stale state.json, the holdout-lock wording, repository visibility. None is marked done by an agent."*
- *"Keep the v5 disclaimer and claims language verbatim."*
