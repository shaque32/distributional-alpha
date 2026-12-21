ROLE: Statistical referee, pre-score audit (requested model Fable, high effort). Folder:
/home/user/wgs/review/referee. Read-only access to /home/user/wgs. Do NOT read acct/labels.csv outcome values
(Y, R_q2) or compute anything from them; label_status / label_filed columns are allowed for timing checks only.

Read PROTOCOL.md, acct/{COUNTS,TIMELINES,GAP_REPORT,REUSE_AUDIT}.md, macro/REPORT.md, customer/*/counts.md and
REPORT.md, review/briefs/quant.md. Check timing, dependence and selection:
* timing: T definition, D vintage dating (values_public_from, reissues, missing 2013-08-16 table), assignment
  dating (10-K filed <= T, 400-day staleness), label window (270 days, <= 2018-12-31), refit label guard, the q+2
  'not yet started' rule, 52/53-week handling. Spot-check 10 random origins in acct/origins.csv against
  acct/panel.csv for window linking and public-before-T (input columns only).
* dependence: one national D per release shared across all issuers; overlapping annual growth rates (Y spans
  q+2 vs q-2, consecutive origins of one issuer overlap); 17 evaluation quarters; block bootstrap of 4 quarters
  with ~4 full blocks; what the interval can and cannot say. Propose any additional descriptive (not decision)
  dependence statistic, e.g. count of distinct D values in evaluation quarters.
* selection: candidate SIC list, screening economy, extraction-driven rejections, survivorship (exits), O
  availability filter, missing labels by category, concentration in Food away from home and Apparel.
Classify every item as BLOCKING (must change before scoring), DISCLOSE, or NOTE, with exact proposed protocol
text. Do not change the primary test (C = B + D x H, decision rules sec. 6) except to make them computable.
Write review/referee/REFEREE_PRE.md (<= 2,000 words). Later you (or another referee) will independently
reconstruct the primary gain from the prediction rows; also write review/referee/RECON_PLAN.md: the exact steps
you will follow, written so it can be executed without access to the quant developer's scorer.
