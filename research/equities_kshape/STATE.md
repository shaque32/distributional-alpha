# STATE: equities_kshape

Updated: 2026-12-15, end of Wave 2b (amendment pass).

Done:
- Cards 01 to 04 revised to version 2 (version 1 kept in hypotheses/archive/). No card added or withdrawn.
  All status proposed, none above claim level 3, no return target (no licensed single-name prices).
  - 01: lower-paid job-class wage-bill gap (BLS payroll data) predicts LOW-INC minus HIGH-INC revenue surprise.
  - 02: Daily Treasury Statement transfer cash times exposure score; this is the outcome validation of the score.
  - 03: quintile-weighted price squeeze (shared with H-fiscal_inflation-02) predicts lower relative gross margin;
    revenue signs split by component, with the shelter sign taken from H-housing-03.
  - 04: lagged market and house-price returns as wealth-effect guard.
- Michigan and Atlanta Fed predictors removed. Inflation regime variable is the BLS core CPI rule of
  H-fiscal_inflation-02, used as intercept and split only.
- EXPOSURE_SCORE.md specifies the firm score (CEX Table 1101 tilt plus 10-K dictionaries), the shared targets
  and a five-part acceptance rule. SOURCES.md has a Wave 2b section (14 fetches).
- Each falsification_rule ends with the registered test to freeze.

Honest limits:
- Effective sample is about 13 independent years and three consumer cycles (three transfer episodes for 02).
  As time series the cards are close to untestable; version 1 overstated this.
- All four cards share one target with H-housing-03: one family.
- The exposure score is unbuilt and unvalidated. If it fails, every card is blocked.

Open questions:
- One lab-wide inflation regime rule (core CPI 3.0 against SEP or core PCE 2.5) must be frozen by the director.
- SIC code meanings, XBRL tag names, the SIC to CEX crosswalk and how stimulus payments were booked in the
  Daily Treasury Statement are unverified.
- Depth of archived first-print payroll tables B-4 and B-9.
- Catalog terms for BLS, Treasury, SEC, FHFA and the Kenneth French library.

Next step: card adversaries (Wave 3). Before Gate 1, freeze the dictionaries, crosswalk and universe rule, then
run acceptance steps V1 to V4, which need no target data.
