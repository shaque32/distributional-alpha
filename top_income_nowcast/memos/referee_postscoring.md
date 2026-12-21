# Referee post-scoring audit: top_income_nowcast_v1

Independent statistical referee, 2026-12-21. Reconstruction: `memos/referee_recon.py` (standard library,
`python3 -I`). It reads data/vintage_dates.csv, data/mts_receipts.csv and sealed/topshares_vintages.csv, and does not
read or import code/nowcast/*.py. Tolerance: 1e-9.

## Bottom line: REPRODUCED, zero mismatches

| Check | primary | S1 | S2 |
|---|---|---|---|
| Origins | 2012-14 | 2012-17 | 2008-14 |
| forecasts CSV, all fields (L, L_year/vintage, G, X, train set, carry, median, B, C, X sign, rel, tier, batch) | match | match | match |
| scores CSV (actuals, abs errors) | match | match | match |
| summary JSON (MAEs, 3 gains, LOYO/LOBO minima, paired median, wins, X signs, influential year) | match | match | match |
| Fields compared | 157 | 289 | 333 |
| sha256 file = CSV = summary | yes | yes | yes |
| revisions CSV (first release vs TabFig2017prel) | match | match | match |

* All 13 entries in freeze/MANIFEST.sha256 match the current files.
* The tier-A flags agree with the save <= note + 14 days rule for every TabFig vintage.
* The verdict strings follow from n_years and n_batches, which are below 8 in every mode.
* Observation, not an error: in 11 cells the scores files differ from the hashed forecast files by 1 ulp
  (at most 9e-16). Re-reading the hashed CSVs with pandas' default parser reproduces the scores values exactly. The
  scorer therefore used the hashed values, read by a parser that is not round-trip exact. The effect is immaterial.

## Traces: 2013 and 2014 (primary)

* **MTS inputs.** Table 4, p.6 of mts06YY.pdf and mts09YY.pdf for 2005-2014. Every one was released before
  December 31 of its year. Example: G(2013) = 100 ln[(72874+85481)/(70886+70012)]. Sept 2013 was released
  2013-10-30, delayed by the shutdown. Its exact day is verified.
* **Y cells.** Each Y is Table A3 col D minus Table A1 col D, at workbook row = year - 1907.
  * Training outcomes for 2006-2012 come from TabFig2012prel D99-D105. It is the latest vintage with asof at or
    before the end of 2013, and also of 2014.
  * Feature L values come from TabFig2004, 2005, 2006, 2007, 2008 (used twice) and 2010.
  * Target L is TabFig2012prel D105.
  * Actuals: TabFig2013prel D106 for 2013 (2015-01-25) and TabFig2014prel D107 for 2014 (2015-06-25). Both are
    tier A.
* **Consequence.** 2013 and 2014 share their training set and L; only G and X differ. The primary set is in effect
  two model fits, not three.

## Statistical comment

* **Per-year B-C differences.**
  * Primary: -0.52, 0.00 and +0.13 pp (SE about 0.20).
  * S1 and S2: SE about 0.15, with mixed signs.
* **What a sign test can show.** If every year had the same sign, a one-sided sign test would give p = 0.125 with
  3 years, 0.016 with 6 and 0.008 with 7. Three errors cannot rank the models. Six or seven could detect only a
  large, consistent gap, and none appears.
* **Primary ranking.** The training median is best (MAE 0.31), then carry, then B, with C worst. The ordering is
  largely driven by 2012, where C was fitted on 5 rows with 3 slopes.
* **X sign.** "X positive in every refit" is weak evidence, because the refits use nested, mostly shared rows.
* **Revisions against forecast errors.** First-release-to-latest revisions (primary) are 0.83, 0.04 and 0.32 pp
  (mean 0.40). The absolute errors of C are 1.45, 1.04 and 0.26, and those of the median are 0.07, 0.52 and 0.34.
  * Revisions are the same size as the best benchmark's errors. In 2012 the revision is larger than the median's
    error.
  * Scoring on first release, as frozen, is correct. Model differences below about 0.3-0.4 pp are within revision
    noise.
* **S1 late years.** The zero revisions for 2016 and 2017 reflect that no later vintage exists. They are not
  evidence that those years are stable.

## Errors found

None in the forecasts, scores, summaries, hashes, manifest or revision tables.
