# EPISODES: when "household distress means rates stay lower than priced" lost

Author: automation_history (claude-fable-5-2, Wave 2), 2026-12-15. Spec section 4.4 requires losing episodes and
failed practitioners, not only the famous winner. Source ids (S01 to S24) refer to SOURCES.md in this folder.

## Rules used in this file

- Gary Stevenson's account is an unverified single-practitioner anecdote. Nothing here is taken from it, and it is
  not used to calibrate a horizon or a payoff.
- Episodes stop at 2023-12-31. Nothing from 2024 onward is described, because that period is the sealed holdout.
- "Proxy excess return" means rx12 = 2*y2(t) - y1(t+12m) - y1(t) computed BY HAND from Treasury par yields
  (S04, S05, S06, S09), in percentage points. Par yields stand in for zero-coupon yields, so each figure is an
  approximation to be recomputed by code. A negative value means a holder of the 2-year position lost against
  rolling the 1-year: rates ended above the forward. These are not futures returns.
- "Recollection" marks a fact the agent believes but did not fetch. It is not evidence.
- Realized minus implied is not mispricing (spec section 2). These episodes show losses on a position, which mix
  premium and expectation error. They are case evidence about sign and regime, not tests.

## Summary

| Episode | What was priced | What happened | Proxy rx12 (hand) | Distress backdrop | Why the trade lost |
|---|---|---|---|---|---|
| 1994 | Futures implied 111 basis points of tightening (S19; horizon not captured) | 300 basis points in a year (S12, S19) | -2.33 from 1993-12-31; +3.00 the next year | Not documented from a primary source this wave | Pre-emptive tightening against expected inflation; path and term premium both repriced |
| 2004 to 2006 | First increase and "similar increases at each of the remaining four meetings" of 2004 were expected (S19) | Recollection only for the full path | Not computed | Not documented | Unclear whether it lost; see text |
| 2013 taper | First increase expected "in 2015 or 2016" (S01) | 5- to 30-year yields up 65 to 85 basis points by mid-July (S01); no policy-rate change | +0.19 for the 2-year from 2013-05-02; about -1.98 for the 5-year | Unemployment 7-1/2 percent, over a third long-term (S01) | Mark-to-market loss beyond 2 years from term premium and path repricing; the front end did not lose |
| 2016 to 2018 | Desk survey still expected two more increases in 2019 (S24) | Target raised to 2-1/4 to 2-1/2 percent in December 2018 (S24) | Not computed | Auto delinquency flow 2.4 percent against 1.5 in 2012; over 8 percent below a 620 score (S13) | Bottom-end credit stress coexisted with a strong aggregate labour market; the Fed tightened on the aggregate |
| 2021 to 2023 | Desk median first increase June 2022; SEP median 0.9 percent for end-2022 (S02, S10) | Target at 4-1/4 to 4-1/2 percent in December 2022 (S21) | -3.57 from 2022-01-03 | Real hourly earnings down 3.6 percent over the year to June 2022 (S03); card and auto delinquency transitions rising (S11, S21) | Distress was caused by inflation; the Fed tightened into it |

## Episode 1: 1994

What the market priced. A Federal Reserve Board note on the episode says that before February 1994 "market
participants generally appeared to expect that the federal funds rate would remain unchanged in the near future",
that "The tightening came sooner than investors had anticipated." and that futures "substantially underestimated
the subsequent tightening": the fetch reported 111 basis points implied against 300 realised (S19; the horizon of
the 111 figure was not captured).

What happened. The FOMC "raised the policy rate by 300 basis points in a year" and the action "caught the Treasury
market by surprise, triggering a sharp decline in long-term bond prices" (S12). The 10-year yield rose "about 200
basis points over the next nine months" (S19). Treasury par yields (S04): from 1994-02-03 to 1994-11-07 the 3-month
went from 3.20 to 5.42, the 1-year from 3.73 to 6.42, the 2-year from 4.28 to 7.06, the 10-year from 5.81 to 8.05.

Size of the loss, by hand. On 1993-12-31 the 1-year was 3.63 and the 2-year 4.25, so the implied 1-year rate one
year ahead was about 4.87. On 1994-12-30 the 1-year was 7.20. Proxy rx12 = 2*4.25 - 7.20 - 3.63 = -2.33.
The following year reversed: from 1994-12-30 (1-year 7.20, 2-year 7.69) to 1995-12-29 (1-year 5.18),
rx12 = 2*7.69 - 5.18 - 7.20 = +3.00. A receiver who survived 1994 was paid in 1995; one stopped out in 1994 was not.

Distributional backdrop. NOT documented from a primary source in this wave (fetch budget). Recollection only: the
early-1990s recovery was widely called jobless and the official poverty rate peaked in 1993. The St. Louis Fed
article page did not discuss household conditions (S12). Treat the backdrop as unknown until a Census or BLS source
is captured.

Why it matters. The Fed tightened pre-emptively, with inflation not yet rising, and the outcome was "the avoidance
of a recession and an eventual slowing in inflation and inflation expectations" (S12). A trade premised on weak
households lost because the reaction function looked at expected aggregate inflation, not at the bottom of the
distribution.

## Episode 2: 2004 to 2006 (partly documented; possibly not a loser at the start)

What the market priced. By June 2004 markets expected the first increase and expected that it "would be followed by
similar increases at each of the remaining four meetings of the year" (S19). The 10-year yield "in fact decreased
8 basis points on the day of the initial target rate increase" (S19). The start of this cycle was priced.

What happened. Recollection only, not fetched: the target went from 1 percent in June 2004 to 5-1/4 percent in June
2006 in quarter-point steps. Whether futures at mid-2004 under-priced the full two-year path, and by how much, was
not established: S19 does not make the comparison, and no yields for 2004 to 2006 were captured.

Distributional backdrop. Not documented.

Verdict. Unknown. The episode is listed because it is the cleanest case of a well-telegraphed tightening cycle, and
because it shows that a tightening cycle is not automatically a loss for the trade: what matters is the gap between
the priced and the realised path. It should be computed by code from H.15 before anyone cites it either way.

## Episode 3: 2013 taper tantrum

What the market priced. In mid-2013 most FOMC participants and dealers put the first rate increase in 2015 or later:
"most expecting the first increase to occur in 2015 or 2016", while market quotes were "suggesting that investors
may now expect the target funds rate to lift off from its current range significantly earlier" and "dealers'
expectations of the date of liftoff have moved up one quarter since the end of last year" (S01).

What happened. No change in the policy rate. Longer yields jumped: "yields on 5-, 10-, and 30-year nominal Treasury
securities have increased between 65 and 85 basis points, on net", and "The rise in longer-term yields appears to
have been amplified by a pullback from duration risk" (S01). Treasury par yields (S05), 2013-05-02 to 2013-09-05:

| Maturity | 2013-05-02 | 2013-09-05 | Change (hand) |
|---|---|---|---|
| 1-year | 0.11 | 0.16 | +0.05 |
| 2-year | 0.20 | 0.52 | +0.32 |
| 3-year | 0.30 | 0.97 | +0.67 |
| 5-year | 0.65 | 1.85 | +1.20 |
| 10-year | 1.66 | 2.98 | +1.32 |

Distributional backdrop. Households were weak by the Fed's own description: "the unemployment rate, at 7-1/2
percent in June, was still well above levels prevailing prior to the recent recession"; "the fraction of the
unemployed who had been out of work for more than six months remained greater than one-third"; "mortgage credit
remains limited for borrowers without excellent credit scores or the ability to make sizable down payments"
(S01). Mortgage rates rose with the sell-off (S01), which tightened conditions for exactly those households. The
report has no separate discussion of lower-income households (S01), so this is an aggregate-slack backdrop, not a
measured distributional one.

Size of the loss depends on maturity, by hand (S05, S09), holding from 2013-05-02 to 2014-05-02:
- 2-year position: rx12 = 2*0.20 - 0.10 - 0.11 = +0.19. The front end WON.
- 3-year position (becomes a 2-year): 3*0.30 - 2*0.42 - 0.11 = -0.05.
- 5-year position (becomes a 4-year; 4-year yield interpolated at 1.28 from the 3-year 0.89 and 5-year 1.67):
  5*0.65 - 4*1.28 - 0.11 = about -1.98.
Other start dates give the same front-end sign: from 2013-01-02, 2*0.27 - 0.13 - 0.15 = +0.26; from 2013-12-31 to
2014-12-31, 2*0.38 - 0.25 - 0.13 = +0.38.

Why it matters. The thesis "the policy rate will stay lower than priced" was right in 2013 to 2014 at the 1- to
2-year point and still lost money beyond it, through the path further out and the term premium. The loss was a
duration and term-premium loss, not a refutation of the policy-path view. Two consequences for the lab: (1) H1's
restriction to 0 to 2 years is doing real work and should not be relaxed; (2) any "distributional" signal that
predicts 5-year returns better than 1- to 2-year returns is probably a duration bet. Card H-automation_history-02
turns this into a test. Mark-to-market on the 2-year itself was not trivial for a leveraged holder: 0.20 to 0.52 in
four months before falling back.

## Episode 4: 2016 to 2018 (a bottom-end delinquency signal that stayed on while the Fed tightened)

Distributional backdrop. New York Fed staff wrote that the flow into serious auto-loan delinquency "crept up to 2.4
percent, substantially above the low of 1.5 percent seen in 2012", that "Borrowers with credit scores less than 620
saw their transitions into delinquency exceed 8 percent in the fourth quarter" of 2018, that "there were over 7
million Americans with auto loans that were 90 or more days delinquent at the end of 2018", and called it "a
development that is surprising during a strong economy and labor market": "not all Americans have benefitted from
the strong labor market" (S13). Loans to borrowers under 30 had worsened sharply "between 2014 and 2016" (S13).

What happened. The FOMC kept tightening and in December 2018 "decided to raise the target range for the federal
funds rate to 2-1/4 to 2-1/2 percent" (S24). In the same minutes participants noted that "labor force participation
had been improving for low-skilled workers and for prime-age workers" (S24): the aggregate and even the low-skill
labour market were strong while subprime credit performance was poor.

What the market priced. By December 2018 the market-implied path had "shifted down markedly" and Desk survey
respondents expected "only two additional quarter-point policy firmings next year" (S24). Recollection, not
fetched: no further increases followed and the target was lowered in 2019, so from late 2018 the trade won; the
number of increases from December 2015 to December 2018 (recollection: nine) was not fetched, and the priced path
at each date was not obtained.

Why it matters. A subprime delinquency FLOW rose for several years (2012 to 2018) for reasons of credit supply and
loan mix while employment and wages improved. As a rates signal it would have been "on" through a full tightening
cycle. A flow predictor that drifts for six years is close to a stock for testing purposes, and a delinquency rise
driven by loose underwriting is not a demand signal. Proxy returns for these years were not computed (no yields
captured for 2015 to 2019); the claim here is about the signal, not about a measured loss.

## Episode 5: 2021 to 2023

What the market priced. December 2021: the Desk survey median for the first increase "moved earlier from the first
quarter of 2023 to June 2022" (S02); the SEP median for the federal funds rate at end-2022 was 0.9 percent, up from
0.3 in September (S10); the Committee kept the range "at 0 to 1/4 percent" (S02). Treasury par yields on 2022-01-03:
1-year 0.40, 2-year 0.78 (S06), an implied 1-year rate one year ahead of about 1.16 (hand).

What happened. In December 2022 the FOMC raised the range to 4-1/4 to 4-1/2 percent, and "No participants
anticipated that it would be appropriate to begin reducing the federal funds rate target in 2023." (S21). On
2022-12-30 the 1-year was 4.73 and the 2-year 4.41 (S06). Proxy rx12 from 2022-01-03 = 2*0.78 - 4.73 - 0.40 = -3.57,
the largest loss in this file. The Committee's own median missed by about 3.5 percentage points in the same
direction (0.9 projected, range midpoint near 4.4), so the error was shared by the policy maker.

Distributional backdrop. Distress at the bottom was real and was recorded by the Fed while it tightened:
- "Real average hourly earnings decreased 3.6 percent, seasonally adjusted, from June 2021 to June 2022." For
  production and nonsupervisory employees: "From June 2021 to June 2022, real average hourly earnings decreased 3.1
  percent, seasonally adjusted." (S03).
- December 2021 minutes: the burden of inflation on "U.S. households, particularly those who had limited scope to
  pay higher prices" (S02).
- 2022 Q4: "The delinquency transition rate for credit cards and auto loans increased by 0.6 and 0.4 percentage
  points, respectively." (S11).
- December 2022 minutes: "budgets were stretched for low-to-moderate-income households"; "delinquency rates for
  credit cards and auto loans continued to rise over the third quarter", "while those on auto loans surpassed their
  pre-pandemic peak" (S21).
The Wave 1 cards cite evidence that low-wage NOMINAL wage growth was strong in the same period (the wage-compression
paper cited in H-rates_front_end-01). Both are true: nominal strength, real squeeze.

Why it matters. This is the clean counter-example to the unconditional thesis. Real income fell and delinquency rose
at the bottom, the Committee discussed it, and the 1-year rate ended about three and a half percentage points above
the forward implied a year earlier (hand arithmetic above). The distress came from prices, not from lost jobs or lost nominal income. The same statistic (falling real
earnings for lower-paid workers) therefore had the opposite meaning for rates than it had in 2009 to 2013. Card
H-automation_history-01 tests exactly this split on a long sample.

## Practitioners who ran a similar trade and lost

1. Hoisington Investment Management (documented from its own letter and an SEC filing). The firm's long-standing
   view is that debt overhang lowers growth and inflation: "the massive secular increase in debt levels relative to
   economic activity has undermined economic growth" (S22). In its review of the fourth quarter of 2021 it argued
   from household distress to lower inflation and yields: "The faster inflation shredded the budgets of about 75% of
   our households."; "the faster observed inflation of last year should unwind noticeably in 2022"; "as economic
   growth disappoints and inflation recedes in 2022" (S22). The Wasatch-Hoisington U.S. Treasury Fund, which it
   sub-advises and which holds long Treasuries "when HIMCo determines that economic conditions suggest lower
   inflation", returned -34.14% in the year to 2022-12-31 against -13.01% for the Bloomberg US Aggregate index,
   and 0.08% a year over ten years (S20). Its effective duration was 19.50 years at 2022-09-30 (S20).
   Caveats: this is a long-duration vehicle, not a front-end trade, so most of the loss is duration; the fund's 2013
   return was not obtained (bar-chart values were not in the page text); the same fund had its best quarter, 26.16%,
   in early 2020 (S20), so the record is a large win followed by a larger loss, not a simple failure.
2. Rokos Capital, October 2021 (secondary source, news report). The fund "tumbled about 18% last month" and was "now
   down more than 26% in 2021"; it "had wagered that the difference between short- and long-term U.K. and U.S.
   government bond yields would widen" (S14). A curve-steepening position profits if short rates stay anchored while
   long yields rise, so it is a bet that central banks stay patient at the front end. The stated rationale was not
   reported and nothing links it to a household-distress thesis; the similarity is in the position, and that link is
   this agent's inference. The report names Brevan Howard, Alphadyne and ExodusPoint as also losing that month
   without giving positions (S14).
3. The FOMC as a forecaster. Its median projection for end-2022 moved from 0.3 (September 2021) to 0.9 (December
   2021) (S10) against a realised range of 4-1/4 to 4-1/2 percent (S21). From August 2020 the Committee described
   maximum employment as "a broad-based and inclusive goal" (quoted and sourced in H-rates_front_end-04). This is
   not a trader, but it is an institution that weighted distributional labour-market outcomes, expected a low path,
   and was wrong in the same direction as the trade.
4. What was NOT found. No named practitioner was found who publicly ran an explicit "inequality means lower rates"
   trade and published losses from it. That is a statement about a 25-fetch search, not evidence that none exist.
   Survivorship is the likely reason: losing versions of the trade are not written up by the people who ran them.
   One search-result headline (not read) reports a large 2021 loss at Alphadyne on a SHORT rates position, which is
   a reminder that 2021 hurt macro funds in both directions and that position reports should not be read as thesis
   reports.

## What the losing episodes have in common

1. The reaction function reads aggregates. In 1994, 2018 and 2022 the Fed tightened while some measure of household
   weakness was present. In the two episodes with direct quotes (2018, 2022) the minutes show the Committee knew
   about bottom-end strain and tightened anyway (S24, S21).
2. The source of distress decides the sign. Job-loss and nominal-income distress with low inflation (2013) went with
   a policy rate that stayed lower than priced at the front end. Price-driven distress (2022) went with the opposite.
   Credit-supply-driven delinquency (2016 to 2018) carried no demand signal at all.
3. Maturity decides whether being right pays. In 2013 the 2-year proxy position gained and the 5-year lost.
4. Timing is brutal. 1994 lost 2.33 and 1995 returned 3.00 on the same proxy. A trade with a correct medium-term
   view can be stopped out before it pays; spec section 8's underwater and stop rules matter more than the forecast.
5. The policy maker can share the error (2021 to 2022), which removes the usual anchor of "the Fed's own path".

## Not documented in this wave (unknowns)

- Distributional backdrop for 1994 and for 2004 to 2006 from Census or BLS.
- The priced path for 2004 to 2006 and 2015 to 2018, and proxy returns for those years.
- Winning episodes (2009 to 2012, 2015 to 2016, 2019 to 2020) were not documented; recollection says the trade won
  in each. A fair base rate needs both lists computed by code from H.15 for every year since 1976.
- The Hoisington fund's 2013 result; any audited return for the macro funds named in S14.
- Whether the Treasury per-year CSV endpoints (S05, S06, S09) are covered by the lab's allowlist and terms; they
  are federal-government data but the data_licensing agent has not recorded Treasury terms.
