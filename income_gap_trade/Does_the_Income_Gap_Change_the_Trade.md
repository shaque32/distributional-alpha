# Does the Income Gap Change the Trade?

**For Shayan. Prepared 21 December 2026.** Exploratory research. Not validated for trading. No prices, returns, fills or held-out observations were viewed. Every number below comes from a cited release, from the directive, or from `code/director_calcs.py` (output in `out/director_calcs_output.txt`).

## Verdict: Reject the proposed implementation

There is no evidence that knowing who is financially stressed changes a trade you could make in a $3,500 cash account, or improves what you keep after costs. The reason is not a failed test. The test cannot be run honestly, and if it could, it could not reach your evidence standard or earn more than tens of dollars a year under your loss rule.

Three facts decide it; any one suffices.

1. **The signal was never recovered.** We found no pre-2024 public release that prints the income-group values. Every 2019 New York Fed release we read gives only the all-respondent mean, with phrases such as "most pronounced for ... household incomes under $50,000". The first missing cell is the under-$50k mean for July 2019, from the 12 August 2019 release. The gap D, and its change ΔD, are **unmeasured** at every historical decision date.
2. **The independent evidence comes in at 12 a year at most.** The gap changes once per monthly survey. However many company events share a month, they share one ΔD. Reaching 1,000 independent readings takes 83.3 years. From June 2013 to November 2023 there are 125 monthly changes in total: 87 for development and 38 to seal.
3. **The money is too small to matter.** Your $250 loss cap per strategy means at most $250 can be at risk at once if a stock can gap to zero. With twelve non-overlapping 20-day holds a year at an assumed 2% gross, the ceiling is $60 a year before costs. That is planning arithmetic, not a forecast.

This rejects the implementation, not the idea: the result is "not testable here", not "tested and false".

## Page-one scorecard

| Question | Evidence |
|---|---|
| **How many genuinely different decisions?** | **Unmeasured.** The decisions where B and C differ cannot be counted without the gap series. The structural ceiling is 12 independent gap readings a year, and quarterly retail reporting puts events in about four of those months. |
| **Which decisions would change because of the income gap?** | **Unmeasured.** The theory points both ways (section 3), so even the expected direction of a change is not fixed in advance. |
| **Evidence for additional net dollars?** | **None. Unmeasured.** No outcome was scored. No authorization for a development study exists. |
| What was recovered? | All-respondent mean U for July to October 2019: 11.7%, 11.1%, 12.6%, 11.6%, released 12 Aug, 9 Sep, 15 Oct and 5 Nov 2019. ΔU is computable. The earliest verified group release (L and H) is **none found**, so ΔD is **unmeasured**. |
| What could we trade? | One security per event. Event: a quarterly earnings release reporting comparable sales with transactions and ticket. Walmart, 16 May 2019, EDGAR acceptance at 07:00:41 ET, is the only verified example. Entry is at the open after one full regular session has passed (17 May 2019 for that example). Exit is at the close 20 trading days later. Failing example: Costco's 4 Dec 2019 release at 16:15 ET, with the November survey out on 9 Dec. Under a "close three days later" rule the survey changes between the news and the order, so the event is excluded. |
| How much independent evidence? | 125 survey changes in total. 1 issuer verified with traffic and ticket; the total issuer universe is **unknown**. Live bets: at the survey cadence, 1,000 takes 83 years. Affordable fills per year are capped at about 12 by the $250 rule with 20-day holds. |
| What did inequality add? | **Unmeasured.** B and C are implemented and tested on synthetic data only. The strongest rival is ordinary post-announcement drift: S is largely part of the earnings surprise. |
| Is there a viable path? | Not on this account. Remaining blocker: no dated pre-2024 publication of L and H. Best reason to stop: even with the data, the identifying variation and the loss cap bind. Section 6 lists what would reverse this. |

## 0. Correcting the record

**A. Event count.** The prior figures were 42 candidates, 29 development, 12 training within development, 17 scorable and 12 untouched. 29 + 12 = 41, one short of 42. The 17 is consistent: 29 − 12 = 17. A 30% seal of 42 events gives 13 sealed if rounded up or to nearest (29 + 13 = 42), or 12 if rounded down (30 + 12 = 42). The reported 29/12 fits 41 events with 12 sealed (0.3 × 41 = 12.3), or 42 with one boundary event purged. The prior files were not supplied, so the cause is **unmeasured**. No outcome tests were run; "scorable" meant reserved, not tested. The 12 untouched events stay sealed, and the design is retired.

**B. Dated predictor.** Verified on the release pages:

| Release | Reference month | U | Monthly change |
|---|---|---|---|
| 12 Aug 2019 | Jul 2019 | 11.7% | +1.1 (from 10.6% in June) |
| 9 Sep 2019 | Aug 2019 | 11.1% | −0.6 |
| 15 Oct 2019 | Sep 2019 | 12.6% | +1.5 |
| 5 Nov 2019 | Oct 2019 | 11.6% | −1.0 |

From decision to decision, using the 12 August and 5 November releases, ΔU = 11.6 − 11.7 = **−0.1 point**, as you said. The −1.0 is the September-to-October monthly change printed on 5 November. It answers a different question. In between, the series moved +1.5 and −1.0. A decision-to-decision change hides that path, and the model must say which one it uses. The frozen spec uses the change between consecutive monthly releases. No release gives L or H, so D is **unmeasured** on both dates. The 5 November release came out earlier than its usual slot. We did not re-verify the advance notice of the old Dollar General earnings dates (lookup budget spent), so the old timeline remains **illustrative**.

**C. Financial claims.** $250 × 2% × 4 = **$20.00** gross, less $250 × 15.3 bp × 4 = $1.53, gives **$18.47**, assuming four trades, a constant stake and no other costs. It is neither a ceiling nor a forecast; staying in cash only lowers the count. The earlier "1% pass estimate" was **conditional power** on an assumed effect, sample and test, and with incomplete trial history 2.58 is not shown sufficient. The sign restriction, penalty scaling, sample split and signal-noise filter were never frozen before; section 4 fixes each.

**D. Scale.** The minimum issuer count is ⌈1,000 / (4 × f × Y)⌉: 50 at 100% participation over five years, and 250 at 20%. Only **one** issuer is verified to report traffic and ticket. With one issuer, 1,000 bets in 1, 3 or 5 years needs a participation rate of 250, 83 or 50 per event. That is impossible, since participation cannot exceed 1. More decisively, issuer count does not create independent gap readings. The ceiling stays at 12 per year whatever the issuer count.

## 1. The distributional signal

**Measure.** The New York Fed Survey of Consumer Expectations question on the probability of missing a minimum debt payment in the next three months. Per the chart glossary and FAQ, the statistic is a **mean** (not a median) of a 0–100% point prediction. It is weighted to the US population of household heads. Income groups are under $50,000, $50,000–$100,000 and over $100,000. No smoothing is described. The reference month is the fieldwork month, and publication is usually around the second Monday of the next month. Respondents stay in the panel up to 12 months, with about 1,300 household heads per month in 2019. The measure is a perception, not a default. Revisions and subgroup standard errors are not published anywhere we found. We constructed none.

**Recovery attempts.** Five lawful routes to L and H failed, one tried independently by a second agent. Dated 2019 release pages give only U. Liberty Street posts give all-respondent values (one 2023 post uses a median, a different statistic). Archived workbook vintages were blocked from this environment. News search surfaced only 2024 coverage, outside the seal. The microdata link in the FAQ points to a "latest" file containing 2024+, so it was not downloaded; core microdata post with a nine-month lag, so group means rebuilt from them would establish **measurement but not availability** at the decision dates.

**Why the decomposition matters.** A rising L signals binding liquidity limits among high-spending-propensity households. A falling H sits near its floor and likely tracks wealth and market momentum. The spec reports ΔL and ΔH beside every ΔD; because U includes the middle group, ΔU and ΔD do not pin them down separately.

## 2. Counting the opportunities

**Monthly benchmark.** One decision per survey release: 83.3 years to 1,000; one quarterly stock: 250 years.

**A different source of fresh information.** We looked at operating updates with comparable sales:
- **Monthly reporters (Costco, Buckle, Cato).** They publish comparable sales only, with no transactions or ticket in the release. Costco's monthly release goes out after the close on the wire. Cato's went out at 07:00 ET.
- **Quarterly earnings (Walmart).** Walmart's 8-K for Q1 FY20 carries "Transactions" and "Ticket" rows for Walmart U.S. and Sam's Club. So the traffic and ticket requirement forces quarterly earnings, verified issuer by issuer.

**Timing rules.** Public time is the earliest verified wire timestamp, else EDGAR acceptance; never a website stamp (Walmart's web copy shows 23:05 for a release accepted at 07:00:41). Wire, website, 8-K exhibit and amendments collapse into one event, and a later 8-K repeating a public figure is not new (Costco's 12 December exhibit repeats 4 December). The universe comes from dated EDGAR metadata, which keeps delisted filers.

**Count progression.**

| Stage | Count | Label |
|---|---|---|
| Issuers reporting comparable sales with traffic or ticket, 2014–2023 | ≥1 | verified lower bound |
| Raw notices, deduplicated events | unknown | needs EDGAR Item 2.02 enumeration |
| Observable survey months with L and H available at the time | 0 | verified (none found) |
| Survey changes, all-respondent, Jun 2013 to Nov 2023 | 125 | verified cadence, arithmetic |
| Feasible orders, cash-funded positions, overlaps | unknown | depends on the universe |
| Decisions where B and C differ | unmeasured | needs the gap series |

Company-news predictability (S) is identified across events; the gap's contribution (S × ΔD) only across months. A hundred companies a month give 1,200 events a year and still 12 gap readings. Retail earnings bunch in February–March, May, August and November. Excluding the largest cluster (2020–2022) would remove much of ΔD's variation; that sensitivity is **unmeasured**. Planning rates for 1,000 bets: 1,000 a year for one year, 334 a year for three, 200 a year for five. The survey cadence supplies 12.

## 3. Why the gap could change the interpretation of news, and why it might not

The household economist set out three mechanisms. Their predicted signs conflict:
- **Liquidity squeeze.** Good comparable sales fade for sellers whose core customer is low-income. This mostly works through a main effect of ΔD.
- **Trading down.** Good comparable sales persist for broad value sellers that receive traded-down demand, and fade for mid-tier sellers that lose it.
- **Price-led versus traffic-led sales.** Ticket-led comparable sales are fragile when the gap widens. Traffic-led ones are durable.

The sign flips within value sellers and across issuer types. A single pooled interaction would average opposing effects toward zero.

The opposite case is strong:
- An issuer's own transactions and ticket are a census of what its customers actually spent. A survey of a few hundred households per group is unlikely to add to that.
- Stated probabilities move with news and sentiment.
- ΔD differences two noisy subgroup means, and its signal-to-noise falls with each difference taken.

The rival researcher's conventional explanation is post-announcement drift: S is largely part of the earnings surprise, and ΔD can look useful because it tracks the 2020–2022 cycle. The rival's compact B list, all known before entry, is the earnings surprise, the first full-session return, the sign of the guidance change, size and liquidity or short interest, and sector momentum with quarter dummies. The cleanest separating test replaces ΔD with an equally noisy placebo gap (an age split or a block permutation); the real interaction would have to beat the placebo spread out of sample. Investors might still misread the news after the first reaction through limited attention to a subgroup series absent from release headlines, or analysts anchoring on guidance. Both are plausible but unverified.

## 4. The frozen design (implemented, unscored)

The decision was made **before** any outcome was seen. Specification hash: `1522fa0c9bfc083f0356e400c2cdaa863a5eb9c960e57416d72e8964bfdab043` (`code/SPEC.md`).

- **Event and signal.** S is the comparable-sales surprise against the issuer's own prior comparable baseline. The survey used is the latest release strictly before the news date. A same-day release is not eligible. An event is excluded if a release falls between the news and the order.
- **Entry and exit.** Entry is at the open after one full regular session has passed since the news, which excludes the first jump. Exit is at the close 20 trading days later. The target is total return above cash.
- **Direction.** Two-sided and unrestricted. No sign was chosen after theory or results.
- **Models.** B is ridge on S, ΔU, S×ΔU, sector, quarter and conventional predictors; C adds ΔD and S×ΔD; a one-time diagnostic drops the interaction and is never promoted. Rows, missingness and windows are identical. Standardization uses training data only, the intercept is unpenalized, λ equals the training size, labels must have matured, and no forecast is made before 24 training months.
- **Action rule.** Buy if the predicted gross excess return clears 1.5× expected round-trip cost. Otherwise hold cash. Competing opportunities are ranked by predicted net return, with ties broken by earlier news, then CIK.
- **Ledger.** $3,500 start. Open notional plus costs never exceeds the remaining loss budget ($250 per strategy, $500 combined a year), so even a total loss fits. T+2 settlement before 2024; fractional shares and missed fills are parameters; no shorts, leverage or derivatives.
- **Statistics.** Net t is clustered by survey month, with a block bootstrap over whole months. The last 30% of survey months are sealed and overlapping labels purged; code refuses sealed labels. Five specifications are counted (B, C, diagnostic, lower-risk B, the retired single-retailer test); with incomplete history the bar is **t ≥ 2.58**.
- **Guard.** Returns load only through `load_returns`. It refuses unless an authorization file carries this exact spec hash, the study id and your approval. No such file exists, and none was created.
- **Tests.** All 45 synthetic tests pass. They cover the timing rules, the leak tests, the loss cap with ten competing trades, exact C − B dollar reconciliation, the guard and the seal. A planted-signal run and a null run are code checks, not evidence.

**Costs.** Commissions went to zero at Schwab on 7 October 2019. A 2014 SEC staff study gives median quoted spreads of 0.066%–0.237% for $2–5B stocks. That makes 1.5× round-trip costs on $3,500 between $3.46 and $12.44 for such firms. Spreads above $5B, Section 31 fees and odd-lot handling are **unmeasured**. Fixed data costs are $0, since public sources only.

**Power before scoring.** Per the referee, the detectable interaction scales with σ_e / (σ_S · σ_ΔD · √M_eff), divided by the reliability λ of ΔD, where M_eff counts independent months, not events. With hypothetical placeholders (8% residual SD, 88 months, 10 events a month, 0.1 within-month correlation) it is about 1% per one-SD by one-SD move, or 2% if half of ΔD is noise. The break-even edge is the 1.5× cost line, about 0.1–0.36% per trip for $2–5B names; even a 2% edge yields about $60 a year. Low power is **not** evidence against the hypothesis.

## 5. Strongest objection and response

**The referee's strongest objection.** The gap's contribution is identified by survey months, not events, and a null would be uninterpretable because sampling noise attenuates ΔD. The challenge round added that the missing data is a failed search, not a finding (an argument for parking), and that the $250 ceiling comes from the all-to-zero sizing rule.

**Response.** Agreed that the hypothesis is untested, not refuted. The verdict rejects this implementation on this account, and it holds even if the data turn up, because the 12-per-year ceiling and the loss cap bind independently. Sizing against a 25% stress gap instead of total loss would admit about $1,000 of exposure, lifting the hypothetical ceiling to roughly $240 a year at a 2% edge. That rule is yours to change.

**Open defects (recorded, not fixed, so the spec stays frozen):** no vintage field for L and H, so a later reconstruction could pass as historical; a label in excess of cash, which can credit ΔD for market timing; a seal boundary that moves if months are appended; a 20-day horizon that tests only diffusion, where the economist's mechanism points to the next comparable-sales release, about 60–65 trading days; a pooled interaction despite type-specific signs; S and conventional predictors not yet defined in writing; month-only clustering; and deduplication that can prefer an untimed copy. Any future version must fix these **before** seeing data and count as a new trial.

## 6. What would reverse the verdict, and the next decision

All three of the following would be needed. None requires looking at returns.
1. A dated pre-2024 publication, such as an archived capture or a dated chart release, printing L and H as first published, for about 96 consecutive months, under usable terms.
2. A month-clustered power simulation on the real event calendar. It would have to show the detectable effect at t = 2.58 is below a smallest relevant effect written down in advance, with reliability estimated from published or microdata standard errors.
3. A change by you to the sizing rule or cap under which that effect clears a stated minimum profit after stressed per-name costs.

Item 1 alone would only move this from reject to park.

**Best reason to stop.** An input that changes 12 times a year cannot produce 1,000 independent bets on any horizon relevant to you, and under a $250 loss rule it cannot earn enough to matter even if it works. This result saves building a pipeline, a universe and a live program for tens of dollars a year.

---

## Appendix A. Files

| File | Contents |
|---|---|
| `logs/SOURCE_AND_RIGHTS_LOG.md` | Dated source log, rights for automation, AI processing, storage and reuse, lookup count |
| `logs/ACCESS_AND_TRIAL_LOG.md` | Frozen decisions, access log, trial count |
| `AGENT_RECORD.md` | Each agent's model, effort, substitutions and work |
| `data/survey_U_2019_verified.csv` | Verified all-respondent values with URLs; L and H blank by design |
| `data/event_examples.csv` | Dated event examples with timestamps and sources |
| `code/SPEC.md`, `code/*.py`, `code/tests/` | Frozen spec, pipeline, guard, tests |
| `code/director_calcs.py` | All arithmetic in this report |
| `out/` | Test output (45 passed), synthetic run, spec hash, director calculations |
| `memos/` | Survey auditor, market researcher, referee, economist, rival and challenge memos |

## Appendix B. Key sources (accessed 20–21 December 2026)

- NY Fed SCE releases: [12 Aug 2019](https://www.newyorkfed.org/newsevents/news/research/2019/20190812), [9 Sep 2019](https://www.newyorkfed.org/newsevents/news/research/2019/20190909), [15 Oct 2019](https://www.newyorkfed.org/newsevents/news/research/2019/20191015), [5 Nov 2019](https://www.newyorkfed.org/newsevents/news/research/2019/20191105), [9 Dec 2019](https://www.newyorkfed.org/newsevents/news/research/2019/20191209)
- [SCE chart glossary](https://www.newyorkfed.org/medialibrary/interactives/sce/sce/downloads/glossary/FRBNY-SCE-ChartGlossary.pdf); [SCE FAQ](https://www.newyorkfed.org/microeconomics/sce/sce-faq); [NY Fed terms of use](https://www.newyorkfed.org/privacy/termsofuse)
- [Walmart Q1 FY20 8-K index](https://www.sec.gov/Archives/edgar/data/104169/000010416919000021/0000104169-19-000021-index.htm); [Costco 4 Dec 2019 release](https://www.globenewswire.com/de/news-release/2019/12/04/1956483/0/en/Costco-Wholesale-Corporation-Reports-November-and-First-Quarter-Fiscal-Year-2020-Sales-Results.html); [Cato 11 Jul 2019](https://www.prnewswire.com/news-releases/cato-reports-june-same-store-sales-up-8-300883096.html)
- [SEC EDGAR API documentation](https://www.sec.gov/edgar/sec-api-documentation); [SEC EDGAR access rules](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)
- [Schwab zero-commission release, 1 Oct 2019](https://pressroom.aboutschwab.com/news-details/2019/In-Conjunction-With-Chuck-Schwabs-New-Book-Invested-Schwab-Removes-the-Final-Pricing-Barrier-to-Investing-Online-by-Eliminating-U-S--Stock-ETF-and-Options-Commissions/default.aspx); [SEC 2014 small-cap liquidity study](https://www.sec.gov/marketstructure/research/small_cap_liquidity.pdf)
