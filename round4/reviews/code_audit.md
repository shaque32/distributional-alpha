# Round 4 code audit (read-only; diff 630f4f0..HEAD, src/round4 and tests/round4)

Tests: `uv run pytest -q tests/round4 -k "not slow"` passes (65 tests). Power run not executed; I read the existing record round4/power/R4-L/v1_power.json.

## Verdict on Q1 (R4-L power simulation)
The simulation implements the card's pass rule faithfully and I found no bug that makes power artificially low. No blockers.

- Statistic: D = Y - P regressed on exposure plus baseline (power_run.py:178, cells.py:122-126). It is exactly the stacked, fully interacted difference. check_equivalence (power_run.py:240-273) compares it with an explicit stacked CR2 (cr2.py:150-186). The record shows agreement to 1e-10 in b, SE and df.
- Sign: D = -theta*x + E (power_run.py:178), pass is t < crit (negative) (power_run.py:106). The effect is on the standardised-exposure scale (per 1 SD, log units), so theta 0.02 matches the card. The median recovered effect is 0.0193 at theta 0.02, so the estimator is unbiased.
- SEs and df: three CR2 clusterings, two-way as V_A+V_B-V_AxB, Satterthwaite df tr(B)^2/tr(B^2) (cr2.py:118-129, 131-146). Each SE uses its own df, and all three must clear the 0.00135 quantile (power_run.py:100,106). That is equivalent to "most conservative". Leave-top-5 uses the max t over SEs, so the least negative, against -2 (power_run.py:109-112). The p<0.01 clause is implied by the 0.00135 clause.
- Weight cap: water-filling, exact 5% (cells.py:272-292), applied after the p99 winsorisation (cells.py:318-321).
- Noise: real historical D residuals with NAICS3-block sign flips (power_run.py:149-157). The sign flips make the noise mean zero. This is not double-counted, because the effect enters only via -theta*x.
- The fail is not a df artefact. At theta 0.02 the effect SD is 0.0098, so the mean t is about -2. Even a plain z < -3 rule would give power of roughly 15%, below 0.8. The record gives df of 6.0 (two-way), 7.7 (unit) and 3.4 (NAICS3), with 8.1 effective units. The MDE is 0.10.

## Findings

### Material
1. No null-size check. Nothing in power_run.py shows P(pass | theta=0). With df of 3.4 to 7.7 the CR2 + Satterthwaite test could be far more conservative than 0.00135. It would not change the verdict, but "false fail matters" is better answered with a rejection-rate table. Fix: add `power_at(d, noise, 0.0, ...)` and report the rates of the main, p and loo clauses (power_run.py:~303).
2. The noise windows include 2005 to 2009 (power_run.py:150 draws uniformly from base 2005..2017; calib.py:29). Residual SD is 0.118-0.120 in 2008-09 against 0.100 in 2012-17 (calibration.json). That inflates SE by roughly 10% in some draws. This is conservative but small. Fix: also report power using only 2012..2017 windows (Noise.draw `window` argument already exists).
3. Residuals are taken without exposure (calib.py:84), so any real historical exposure-correlated component is kept and then sign-randomised as noise. This is conservative and mean-zero. Document it as a choice in the power record `noise` block (power_run.py:349).
4. The effective-units figure (8.1) disagrees with the card's proxy of 14 weighted (card line effective_independent_units). Business Support Services (561400) holds 32% of the weighted residual exposure variation, and the top two units hold 42%. The leverage drives the low df. This is the real design property, since the 5% cap acts on weights and not on residual exposure variance. Fix: state in the report that the card's 14 was a different weighting and that the cap does not bound leverage. Treat it as a card-design finding and not as a code bug.

### Minor
5. The design keeps cells that lack end values (power_run.py:290, cells.py:311-317; 4 cells dropped in 2017). In the forward test they would be dropped and the weights recapped. The effect is negligible. Fix: filter `cells.end_ok` for the design, or note it.
6. 242 units are present rather than 244 (power_run record `units`: 242). Two units fail the 2017 base filter, so the reported "244" in standardisation (cells.py:226-230) differs from the count in the design. Fix: state it in the record.
7. The record's `run_contract` text and the log note say "dirty tree" (power_run.py:367, 389). The §5.9 contract is not met, so the director must re-run clean. Not a code error.
8. cells.py:263-264 uses `aggfunc="first"` on a duplicated key silently. Fix: assert uniqueness of (state, ind_level, industry, agegrp).

## Q2 Effective units
power_run.py:69-77 and 98 compute the exposure residualised on the core baseline under the card weights (WLS). They take unit shares of the weighted residual squares and then 1/sum(share^2). This matches the card ("inverse-Herfindahl count of industries' shares of weighted residual exposure variation"). The count is reported beside the cluster counts (power_run.py:340-343). There is no separate "gate" implementation: power.py:507 only reports sim.J for the long-diff panel, which is not used for R4-L. OK.

## Q3 QWI ingest and calibration
- qwi/ingest.py:51-53 and 65-69: the year field is tested on the raw string, before any other field is looked at or any value parsed. Only 2005..2019 rows are kept (ingest.py:36). No 2020+ observation is parsed, kept or written. The full raw file is not retained, only its hashes (ingest.py:161). cells.py:256-257 re-asserts 2005..2019 on load. OK.
- Minor: the full line is split before the year test (ingest.py:67). That is string splitting, not value parsing, so I count it as compliant. The decompressed 2020+ bytes pass through memory and the stream hash (ingest.py:93-97), which is unavoidable.
- calib.py:76 removes the exposure columns (NO_EXPOSURE_COLS) and asserts no `x_std` or `exposure` (calib.py:82). The design matrix is built without exposure (calib.py:84). OK.

## Q4 R4-M years needed
r4m_years.py: no function takes an exposure input (spread_vols, years_needed, summarise). The date token is tested before any value is parsed (r4m_years.py:58-62). END_YYYYMM=202210 (r4m_years.py:36). Rows after it are skipped unparsed. Only the date token is read for them. OK. Minor: the zip is read into memory in full (r4m_years.py:129). Nothing after 2022-10 is parsed.

## Q5 require_gate
gate.py:220-249: the gate id is validated by regex. The record must exist, be tracked (`ls-files --error-unmatch`) and be unmodified (`status --porcelain`). verify_chain (gate.py:123-163) checks the prev-hash chain, that the file path matches the gate id, the commit exists, is an ancestor of HEAD, touches only that file, the blob hash at the commit equals the working-tree hash, the chain file is committed, and no record is missing from the chain. require_gate then re-checks the ancestor, tests `test_id in [i for i in ids if isinstance(i, str)]` (exact list membership, no substring test) and checks approval_strength and decision. OK.
- Minor: `G_cards` validation does not tie `test_ids` to the `cards` field (gate.py:33-41). Fix: assert set(test_ids) <= card ids in validate().
- Minor: rows[0] is used (gate.py:238). That is safe, because duplicate ids fail verify_chain (gate.py:134-135).
