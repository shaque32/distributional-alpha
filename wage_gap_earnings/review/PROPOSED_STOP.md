# Director's proposed stopping reason (open only after your own reconstruction is saved)

Proposed verdict: "No improvement observed". The frozen primary estimate of B-minus-C absolute error is negative
(C is less accurate than B), so the brief's rule forbids any rescue. The director proposes to stop here and not
to treat the study as unmeasured or inconclusive. Challenge this: is the stop justified by the frozen rules and
data, or does any validity problem (timing, leakage, label selection, outliers, the 2016q3 archive gap, the
industry mapping, the referee's v2 changes) mean the verdict should instead be "Inconclusive" or "Unmeasured"?
Does the uncertainty still allow a useful gain?

## Challenge to the proposed stop

Independent reviewer (Fable), 2026-12-21. My reconstruction was saved to review/REVIEWER_RECONSTRUCTION.md before this
file was opened. Code: review/reviewer/recon.py, variant_t.py, challenge.py, lovo_q.py. All figures are from my own
code on predictions.csv, labels.csv, inputs.csv and forecast_log.csv; I did not read the director's results files or
score.py, so I cannot say whether the director's numbers match mine. Units: basis points of prior-year revenue.

### View

The stop is justified. "No improvement observed" is the verdict the frozen rule (section 6.5: estimate <= 0) requires,
and I found no validity problem that would turn it into "Unmeasured" or "Inconclusive". Three statements in a write-up
would need care, listed under "What I would not let the write-up say".

### What I reconstructed

* 19 primary quarters (2013Q4 to 2018Q2), 13,868 paired rows of 14,342 predictions.
* Primary estimate -15.3856. MAE P 2285.65, B 1843.67, C 1859.06, C0 1860.78. Relative reduction -0.834507%.
* Block bootstrap [-37.7568, -2.84092]; vintage-year t interval [-26.0078, -2.29244] (5 groups) or
  [-29.0361, -3.87888] (4 groups). Decision interval (wider) = the bootstrap interval, wholly below zero.
* B beats P, so the benchmark is not weak. C also beats P. The only failing condition is C against B.

### Challenges tried, and what each showed

1. Timing and leakage. Zero violations in every row check: latest training-label date before refit date, T inside its
   quarter, refit on the quarter's first day, no T after 2018-06-30, no vintage M2018 or later, one prediction per
   filing per model, scored labels filed after T, within 180 days and by E, Y reproduces from O_next, O_qm3, R_qm3,
   P equals S from inputs. Leakage would in any case favour C, not hurt it. Not verified by me: the ridge refits and
   the FSDS panel build (I did not refit or rebuild).
2. Outliers. The estimate is tail-heavy but the sign does not depend on the tail. The top 1% of |d| (139 rows)
   carries 58.9381% of the pooled sum of d. Dropping them gives -6.68771; dropping the largest 100 rows -7.30101;
   winsorizing d at 1/99 gives -11.7747. Medians agree: within-quarter median absolute error (averaged over quarters)
   is 446.427 for B and 463.363 for C; the within-quarter median of d is positive in only 2 of 19 quarters; 47.5123%
   of rows have d > 0.
3. One period. 2016Q1 (-119.140) and 2016Q2 (-105.645) supply -224.785 of the -292.326 sum of quarter means.
   Without those two quarters the estimate is -3.97298; without 2016Q1 to Q3, -1.94081. It stays negative under every
   leave-one-quarter-out (-18.6290 to -9.62144) and when each vintage's quarters are left out in turn (-17.1119 to
   -12.6034). So the size is a 2016 effect; the sign is not. In 2016Q1 the loss is concentrated in oil and gas
   extraction (211100: 46 rows, sum of d -46,662 of -85,661.6) and comes mostly through the S x G slope (C vs C0
   -77.9495); in 2016Q2 it is the G main effect (B vs C0 -121.200). Only 7 of 19 quarter means are positive.
4. Concentration. Without the top industry (334400, 1,498 rows): -14.9076. Mean of issuer means (1,115 issuers):
   -13.2347; 42.87% of issuers have a positive mean d. 68.2353% of 85 industries have a negative summed d.
5. Label selection. Non-scored share 3.30498% (exited 306, missing 116, noncomparable 34, late 18), well under 20%.
   G-tercile gap in non-scored share 0.584282 pp (pooled terciles) or 0.360161 pp (within-quarter), under 5 pp. The
   unscored rows would each need a mean d of about +448.665 to bring the estimate to zero, three times the mean |d|
   of scored rows (149.623). Selection cannot plausibly rescue C.
6. 2016q3 archive gap. It is visible: non-scored share is 11.47% in 2016Q2 against 1.13% to 4.88% elsewhere, and rows
   whose label window overlaps the gap are non-scored 7.36842% of the time against 2.71995% (82 of the 116 "missing"
   labels sit there). This hits the quarter with the second-largest loss, so 2016Q2's mean rests on a selected
   sample. It does not change the verdict: the estimate is negative without 2016Q2 and without 2016Q1 to Q3.
7. Industry mapping and v2 changes. Nothing in the rows suggests the mapping makes the comparison unmeasurable:
   85 industries, 1,115 issuers, all six admitted vintages represented. I did not audit the concordance itself. The v2
   rules (complete quarters, identified refits, revenue screen) are applied as written: 2013Q2 and 2013Q3 are
   correctly excluded, no row has R(q-4) or R(q-3) under $10m. Had the two excluded quarters been admitted they could
   not move a -15 estimate to positive without means near +150 each.
8. "Unmeasured". Not supportable. Inputs, labels and windows exist for 19 gap-free quarters at a 96.7% scored rate.

### Does the uncertainty still allow a useful gain?

No. The decision interval's upper end is -2.84092, so a positive gain is outside it. Honest caveats on that interval:

* It is narrow evidence: 19 quarters, 4 full blocks, 5 vintage groups. The protocol itself calls it a lower bound on
  true width.
* The bootstrap distribution is skewed by the 2016Q1-Q2 block. A plain t interval across the 19 quarter means,
  which is not a protocol quantity and ignores serial dependence, is [-34.2665, 3.49541] and does include zero
  (sign test p 0.359283, Wilcoxon p 0.133621). So "C is reliably worse than B" is weaker than the frozen interval makes
  it look.
* Even the most generous upper end (+3.5) is about 0.2% of MAE_B (1843.67). There is no reading of these data under
  which C offers a gain of practical size.

### What I would not let the write-up say

1. Not "wage gaps carry no information about earnings". The tested claim is narrower: adding G and S x G to this
   ridge benchmark, at this horizon and with this mapping, did not lower absolute error. B's W terms were not tested
   against a no-wage model.
2. Not "C is significantly worse than B" without the caveat above. The magnitude is mostly two quarters of 2016 and
   139 rows. The supportable statement is "no improvement, estimate negative, robust in sign, not in size".
3. The absolute error level deserves a sentence. Mean absolute error is about 18% of prior-year revenue while the
   median is about 4.5%; raw Y has 1st/99th percentiles of -1.5085 and 1.7817 and a maximum |Y| of 29.6122. The
   primary is a mean of a very heavy-tailed quantity. This was fixed in advance (score on raw Y) and both models face
   the same rows, so it is not grounds to reopen, but a reader should know the mean is driven by few rows.

### Protocol ambiguities found (do not change the verdict)

* Vintage-year interval: the leading M2012 group has 2 quarters and no preceding group to merge into. I report both
  readings; the bootstrap is wider under each.
* The centre of the t interval (mean of group means versus the primary estimate) is not specified; both are in my
  reconstruction file.
* Leave-one-vintage-out is not defined as dropping rows or dropping quarters. Dropping rows by their own vintage
  leaves a few thin quarters (for M2014 the row-based figure is -50.1660, an artefact of small remnant quarters);
  dropping whole quarters by modal vintage gives the range quoted in item 3. Both are negative for every vintage.

### Recommendation

Stop with "No improvement observed". Do not search other horizons, model families or subsets: with a negative frozen
primary the rule forbids rescue, and any later positive would be a selected result inside the development period.
