# Referee pre-scoring audit: top_income_nowcast_v1

Independent statistical referee, 2026-12-21. Blinding kept: the sealed file and INCOME_TRACE.md were not opened;
score.py was read, not run; no outcome value was printed.

## Overall decision: CLEARED TO SCORE (no blocking items)

Score with code/nowcast/score.py unchanged, against these frozen hashes (recomputed by the referee):

* forecasts_primary.csv `628295ea56036f71080e61b8d2c913b107f652c851da336b6e4feb461606044c`
* forecasts_S1.csv `0a1993b77347c97c3e6a2f29f33d4a9319fa702c4d13a394208312b01769310c`
* forecasts_S2.csv `7bc68f6b0cc519f8257693844cb06db23fbad3f27bee6a0984907b74bfe0316c`

Conditions: confirm `manifest_ok: true` in each summary JSON, and report the primary verdict as the rule gives it.
Under the frozen rules the primary set (3 years, 3 batches) is **Inconclusive by construction**. S1 has 6 years and 6
batches; S2 has 7 years and 6 batches. Both are also below 8. This is known before scoring and must not be presented
as a finding of the scores.

## Item 1. Information dates: PASS WITH NOTES

* `asof = max(known_public, note)` is implemented in load_vintage_meta and checked by a test. The guard refuses
  asof > origin and anything on or after 2019-03-29.
* L(s) comes from the latest-asof admitted vintage, years <= s-1. Training outcomes come from the latest admitted vintage
  with asof <= Dec 31 of t. Coverage shows TabFig2011prel correctly unused at origin 2012 and TabFig2013prel
  at 2014.
* MTS: rows with status `unresolved` (1980-84) are dropped. All used June and September statements carry July or
  October release dates, and the asof filter applies them per row. Of 68 used rows, 60 are `inferred` from the
  printed release rule plus PDF metadata; 8 have a dated press or third-party confirmation.
* TabFig2006prel and TabFig2015prel bytes are later resaves; asof uses the later date, and both are non-tier-A.

## Item 2. Eligibility and selection: PASS WITH NOTES

* I checked the tiers in vintage_dates.csv against the evidence text in release_chronology.csv, and they agree. Tier A
  (note names the workbook, save <= note + 14 days): 2007 (-2 d), 2008 (0), 2010 (+1), 2011prel (save before note),
  2012prel (0), 2013prel (0), 2014prel (+9). Not tier A: 2006prel (+94 d), 2015prel (+118 d), 2016 and 2017prel (no
  note), 2004prel-2006 (no Saez note).
* Earlier-release evidence: 2003 (TabFig2004prel says it updates an earlier 2003 estimate) and 2007 (APS JEL workbook
  cites "website ... November 2008, Table A1", covering through 2007). Both are excluded as PROTOCOL requires. 2009
  first appears with 2010 (TabFig2010) and is flagged as a batch.
* Primary = 2012, 2013 and 2014. Tier-A years 2008-2011 drop out because n_train < 5. The first TabFig asof date is
  2006-07-16, so no complete row exists before s = 2006. This follows mechanically from section 3; it is not a
  discretionary choice. No year is included or excluded beyond what the protocol dictates.

## Item 3. Code: PASS WITH NOTES

* Ridge: closed form (Z'Z/n + 0.1 I)b = Z'(y - ybar)/n on standardized columns with population sd (ddof=0). The
  intercept is ybar and is not penalized. Constant columns are dropped, and X is flagged when dropped. Tests match a
  brute-force minimiser. In every frozen forecast, X was estimable (x_dropped = False).
* Deletion invariance: I re-ran it on the real data for all 13 primary, S1 and S2 origins. Truncating vintages and
  MTS to the origin, and separately corrupting all later vintages and later MTS, left every forecast field identical.
* The scorer checks the SHA-256 before joining the first-release value from the `batch` (rel) vintage. MAE gains,
  LOYO and LOBO without refit, the X-sign majority and the 8-year/8-batch thresholds match section 5.
* Notes, none affecting this run:
  1. The "Unmeasured" verdict is not coded, and manifest_ok is informational only, hence the condition above.
  2. The median paired gain is computed for B vs C only.
  3. LOBO would return NaN if dropping a batch emptied the set. This cannot happen when there are at least 2 batches.
* 19 tests pass, all synthetic.

## Item 4. Hashes and manifest: PASS

The three .sha256 files match their CSVs. All 13 entries in freeze/MANIFEST.sha256 match the current files. Rebuilding
in a scratch copy with run_all.sh reproduced byte-identical forecasts, coverage.csv and manifest.

## Item 5. MTS vintage and units: PASS WITH NOTES

* For 1998-2018 (42 statements), the month value agrees within ±1 $m with the FYTD difference against the original
  prior-month PDF. The sum check passes for every row.
* Units: the 1980-81 statements are printed in thousands and were converted; those rows are unresolved and unused.
  From 1982 on, statements are in millions, and the 1985-2018 series is consistent.
* The 1985-1997 rows come from bound volumes and have no FYTD vintage check. They enter no forecast: the earliest
  training row needs MTS from 2000 (S2) or 2005 (primary).
* The hosted Sept 2009, Sept 2010 and Sept 2013 PDFs were created after the dated release, so they may be
  re-issues. Their FYTD checks pass, but equality with the first-released PDFs is unproven. They feed the 2013 and 2014
  primary forecasts.
* Disaster postponements (2005, 2008, 2017, 2018) are left unadjusted, as the protocol requires.

## Item 6. Leakage paths: PASS WITH NOTES

* No code path in build.py or forecast.py reads values except through the guarded `series()`. The use of the sealed
  file in coverage is structural only: which years each vintage holds.
* Process note: PROTOCOL.md (08:43:56) and vintage_dates.csv (08:44) were last modified after the sealed file (08:16)
  and INCOME_TRACE.md (08:21) existed, and the directory has no git history or external timestamp. I cannot rule out
  that their authors saw outcome values. The tier and eligibility rules are mechanical, and I reproduced them from the
  evidence text, which limits the room for outcome-driven choices. The hashes in this memo serve as the external
  anchor for the freeze.
