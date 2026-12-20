# Who Can Afford to Wait?

Exploratory, AI-assisted and unvalidated for trading. Prepared 20 December 2026 for Shayan. Every number below comes from `code/analysis.py` (output in `out/analysis_output.txt`) or is a cell quoted from a named source.

## The answer

We cannot yet say whether the spread of emergency-funding ability across income groups explains which credit boom is more fragile. Nor can we say a forecaster could have used it. The evidence stops at three points:

1. **The archive repair located the tables but extracted 0 of 64 cells.** The candidate BIS editions Astra pointed to exist, and the start page of each table is pinned down. Not one of the 64 endpoint cells (16 countries, 2 vintages, 2 endpoints) could be read with our tools, so we have 0 of 32 credit changes, 0 joined forecast rows and 0 evaluation years.
2. **The theory does not earn a sign.** Two independent derivations agree on this. Concentrating hardship among the poorest 40% raises the aggregate spending cut only if their liquidity penalty is larger than the rich-to-poor spending ratio. With assumed bottom-40% spending shares of 15 to 25%, that ratio is 2.0 to 3.8. Nothing published at country level pins it down, so we withdraw the directional prediction and keep a measurement study.
3. **The forecast test cannot be informative on this sample, whatever the data show.** Origins 2018 to 2021 give four target years. The 30% holdout keeps two closed, leaving 2019 and 2020 for development. An expanding-window rehearsal has zero training outcomes at both of those origins. Even with every cell, only one holdout year (2022) could be scored, so the best attainable status is imprecise. The six independent year-clusters the referee requires cannot accumulate before outcomes for 2027 are released.

**The result that most changed my mind** is the evaluation-year arithmetic, not the missing files. Before any data arrived, the frozen holdout and the release lags left zero training outcomes and at most one scorable year. Recovering every cell would make the measurement study possible. It would not make the forecast question answerable on 16 countries and four origins.

## 1. Correcting the record

**What Claude missed last time.** The previous report said no row had verified historical household credit. Astra was right that dated publications with the needed endpoints exist:

- BIS Statistical Bulletin June 2018 (dated 5 June 2018, 358 pages). Its contents list "F3.1" at page 295.
- BIS Statistical Bulletin September 2019 (343 pages). Its contents list "F3 Total credit to households (core debt) ... 290" and "F3.1 Percentage of GDP ... 290".

So the right status is **"located but inaccessible with our tools"**, not "no verified vintage". Only the start pages were seen, not the table pages. Whether each edition is eligible also depends on the WEO cutoffs, which were not located, so these are candidate editions. The old data rejection fails as stated. The old finding of too few evaluation years survives on separate arithmetic (section 4).

**What changes in the verdict.** Only the reason for the data gate changes: from "the series was revised and no vintage exists" to "a vintage exists and extraction is incomplete". The overall verdict does not change.

**Where Astra was wrong or too confident.**

- *"Upper bound of 32 inputs."* The count of three-year changes is right (16 × 2), but each change needs two cells, so 64 source cells are required. We located the candidate tables expected to hold all 64 and extracted none.
- *Expected values (Australia +7.2, Canada +7.6, Japan +1.4, United Kingdom +1.7, Spain −8.9, Portugal −9.8).* We could not check any of them, so they are **unexamined, not confirmed**. We did confirm one convention: in an earlier vintage the annual 2014 column equals Q4 2014 in all 16 of 16 rows. A "2018" column should therefore be a year-end value, but this needs re-checking in each edition.
- *Dates.* The archivist found BIS page metadata giving 5 June 2018, 23 September 2018 and 22 September 2019 for the three editions. Both September dates fall on a Sunday, so they may be metadata artefacts. We did not locate the October 2018 and October 2019 WEO information cutoffs. Whether the September 2018 bulletin missed that year's cutoff therefore remains unverified.
- *The IMF grouping.* IMF WP/18/76 is "Understanding the Macro-Financial Effects of Household Debt: A Global Perspective" (Alter, Feng and Valckx), dated 6 April 2018. Figure 8 on page 45 ("Panel VAR Analysis: High vs Low Debt Share for Low-Income Borrowers") lists:
  - High debt share: AUS, ESP, GRC, HUN, ITA, JPN, KOR, NLD.
  - Low debt share: BEL, CAN, DEU, FIN, FRA, GBR, PRT, USA.

  The grouping is the bottom 40%'s share of mortgage debt, not participation and not debt-to-income. Two text copies agreed, but both came through a summarising fetch tool, so the list has **not been verified against the rendered page**.

**The page 1 versus page 5 inconsistency.** I worked only from this assignment, as instructed, and did not reopen the old report. Going by Astra's description, the old page 1 should have said "one gate passed, one was unknown and four failed", not "every gate fails".

**Rank of the design matrix.** No eligible design matrix was built, so no full-rank claim is made.

**April WEO versus first national release.** Not compared. They are not treated as identical.

## 2. Showing the work

### The 16-country table

| ISO | Group (WP/18/76) | Jun 2018: 2014 | Jun 2018: Q4 2017 | Sep 2019: 2015 | Sep 2019: 2018 | X 2018 | X 2019 | Status |
|---|---|---|---|---|---|---|---|---|
| AUS | high | – | – | – | – | – | – | located, inaccessible |
| ESP | high | – | – | – | – | – | – | located, inaccessible |
| GRC | high | – | – | – | – | – | – | located, inaccessible |
| HUN | high | – | – | – | – | – | – | located, inaccessible |
| ITA | high | – | – | – | – | – | – | located, inaccessible |
| JPN | high | – | – | – | – | – | – | located, inaccessible |
| KOR | high | – | – | – | – | – | – | located, inaccessible |
| NLD | high | – | – | – | – | – | – | located, inaccessible |
| BEL | low | – | – | – | – | – | – | located, inaccessible |
| CAN | low | – | – | – | – | – | – | located, inaccessible |
| DEU | low | – | – | – | – | – | – | located, inaccessible |
| FIN | low | – | – | – | – | – | – | located, inaccessible |
| FRA | low | – | – | – | – | – | – | located, inaccessible |
| GBR | low | – | – | – | – | – | – | located, inaccessible |
| PRT | low | – | – | – | – | – | – | located, inaccessible |
| USA | low | – | – | – | – | – | – | located, inaccessible |

Sources: June 2018 Table F3.1 from p. 295; September 2019 Table F3.1 from p. 290. A dash means missing, never zero. Counts for both origins: 0 positive, 0 contractions, 0 zero, 16 missing, 0 matched pairs.

**2020 and 2021 origins.** Not audited. The budget ran out first, so the eligible bulletin editions for those origins are not located.

### Routes tried for the missing cells

There were five routes, and the reason each failed differs:

1. **Direct fetch of both bulletin PDFs**, by two researchers who did not share strategy. The tool returns only the first 120,000 characters, which reach printed page 27 to 33.
2. **Reading further with an offset.** The tool reports that the stored text ends at 120,000 characters.
3. **An archived copy.** web.archive.org is blocked for this session.
4. **Separate per-section PDFs.** The edition page confirms none exist.
5. **BIS table-only PDFs.** The current file holds revised history, which we rejected to avoid splicing. An older frozen file (`bis.org/statistics/totcredit/tables_f.pdf`, latest period Q4 2015, undated) was read and is used only for the column-convention check and the illustration below. Its 160 cells came through a summarising fetch tool and are not verified against the rendered page.

Direct download from bis.org is refused by this environment's network policy. That is the one route that would settle the cells.

### Matching on an illustrative earlier vintage (not eligible for any forecast row)

To show what the comparison looks like, the frozen matching rule was run on the three-year change from end-2012 to Q4 2015 in that older BIS file. This vintage is wrong for both forecast origins and carries no inference. It also applies the April 2018 WP/18/76 labels to a pre-2018 window, which the protocol's label-date rule forbids for any real row. Nothing below feeds a decision.

- **High group:** ESP −12.9, HUN −10.0, NLD −7.3, GRC −2.0, ITA −1.5, JPN +0.2, KOR +7.6, AUS +13.4. That is 3 positive, with a range of +0.2 to +13.4.
- **Low group:** PRT −13.0, USA −3.5, GBR −3.3, DEU −2.8, FRA +1.2, FIN +3.9, BEL +4.3, CAN +4.6. That is 4 positive, with a range of +1.2 to +4.6.
- **Overlap:** the positive ranges intersect at [+1.2, +4.6], which contains 4 economies (BEL, CAN, FIN, FRA), all from the low group. No high-group economy falls inside it.
- **Matches:** zero or one pair. JPN–FRA differ by exactly 1.0 point, on the tolerance edge, and each change carries up to ±0.2 of rounding from one-decimal cells. The other 14 economies are unmatched.
- **Ten-point expansion:** only Australia (+13.4) reaches ten points. The low group's largest change is +4.6, so any ten-point comparison across groups is unsupported.

### One dated measurement example: not reached

The emergency-funds item itself is verified from the World Bank microdata dictionary for Findex 2017 (item `fin24`):

- **Question:** "imagine that you have an emergency and you need to pay [1/20 of GNI per capita in local currency]". It asks whether coming up with that sum "within the NEXT MONTH" would be possible.
- **Answers:** Possible, Not possible, don't know, refused.
- **Population:** adults aged 15 and over, more than 150,000 interviews in over 140 economies.
- **Unit:** the observation is an adult, not a household.

What we could not find in 20 logged lookups:

- the country-by-income cells for the poorest 40% and richest 60% (the DataBank preview showed ".." in every cell);
- the exact release day;
- how "don't know" answers are treated in the published aggregates;
- the 27-point gap Astra cited.

The missing denominator is the Findex 2017 country table for `fin24` by income group, together with its release date. The EU-SILC fallback (ilc_mdes04) was identified but not opened. The two instruments are never pooled.

### One rejection

Under the frozen rules, the forecast-value comparison (Distribution versus Aggregate) is **not run**. The trigger today is that 0 countries are complete, against the 15 required. Even with every cell, the ceiling would be imprecise, with one scored year (2022).

### What the evidence cannot support

- Any statement that high-D economies had more optimistic forecasts.
- Any matched comparison across the old split for either eligible origin.
- Any claim about the marginal borrower or about rising inequality. A single 2017 cross-section gives a level, not a trend.

## 3. Verdicts

- **Measurement:** *test never run; definition verified.* The values and their release date are not located.
- **Mechanism:** *sign withdrawn.*
  - The holding-U-fixed derivation gives dK/dD = 0.24 × (c_P δ_P − c_R δ_R).
  - Amplification needs δ_P/δ_R to exceed c_R/c_P.
  - The household economist leans weakly toward the opposite sign. Poor households' spending sits near a floor, credit is concentrated in the top 60%, and a fixed-sum threshold makes "unable" nearly automatic at the bottom.
  - The test is therefore two-sided.
- **Incremental forecast value:** *test never run.* It cannot be run informatively on 16 countries and origins 2018 to 2021.
- **Market mispricing:** *test never run* and not authorised.
- **Tradability:** *test never run* and not authorised. A better forecast would still need an independent test against executable prices under the thresholds the directive preserves (1.5× costs, live validation and loss limits).

**The strongest rival** (from the rival economist) is **contract structure**. Ties go to the rival.

- **The mechanism:** where mortgages reset quickly, tightening cuts disposable income within months, whatever the distribution of buffers.
- **The contrast that would separate them:** the share of new house-purchase loans that are floating-rate or fixed for at most one year, taken from a vintage published before each forecast origin (ECB MIR statistics, EMF Hypostat, national central banks).
  - The rival wins if D loses its explanatory power once that share is added.
  - The rival loses if D still explains forecast errors, in either direction, among economies with similar variable-rate shares.
  - With at most three clusters, this contrast describes; it cannot decide.
- **The other rivals:** overall hardship (U) is the first to rule out and stays a required control. D is mechanically bounded by U, so the control must be flexible: U and U². Ordinary credit growth and starting debt level are handled partly by matching on X and adding the initial debt ratio.

## 4. How far the evidence goes

These are the losses at each join, as reached in this session:

| Join | Count |
|---|---|
| Countries with exposure labels (WP/18/76) | 16 |
| Candidate BIS editions located | 2 |
| BIS endpoint cells extracted | 0 of 64 |
| Credit changes X | 0 of 32 |
| Findex D and U cells | 0 of 48 |
| Joined forecast rows | 0 |
| Eligible target years / holdout / development | 4 / 2 / 2 |
| Training outcomes at development origins | 0 |
| Independent year-clusters attainable | at most 3 (6 needed) |

**What the old protocol's rules did, and which are binding:**

- **20-country minimum and 25% bloc cap:** referee design choices, kept for the original test. That test cannot pass with 16 countries.
- **Within-country variation requirement:** a mathematical necessity for any within-country claim.
  - A fixed survey split has no variation within a country and is collinear with country fixed effects.
  - It can compare slopes across economies (the X × D interaction).
  - It can never show that fragility rises when one country's distribution worsens.

## 5. Decision

**Retain the measurement design pending two named releases.** Do not advance any forecast design.

**The releases:**

1. BIS Statistical Bulletin June 2018, Table F3.1 from p. 295, and September 2019, Table F3.1 from p. 290, extracted from the rendered PDF.
2. The Global Findex 2017 country table for `fin24` by poorest 40% and richest 60%, with its first public date.
3. The information cutoffs of the October 2018 and October 2019 WEO, which decide whether those BIS editions are eligible.

**What would reverse the decision:**

These two criteria were set by the director after the illustration was seen, so they are post-illustration choices, not frozen rules:
- **Retire** if the eligible vintages yield fewer than two matched pairs at the frozen tolerance at both origins.
- **Retire** if D has almost no variation left after controlling for U and U² across the 16 economies (residual R² above 0.9 on U and U²), because the distribution would then add nothing beyond prevalence.
- **Advance** a design for independent review only if a sample with at least six independent year-clusters becomes available, with D dated before each origin.

## The referee's strongest unresolved objection

The referee reviewed this synthesis once and did not overturn it. It required 14 corrections, all applied (agents/referee_challenge.md). Its strongest unresolved objection is this:

> The most prominent finding and the first retirement trigger both rest on the one analysis declared inference-free: a post-crisis 2012 to 2015 window with a single knife-edge pair. The eligible vintages may differ, so the pair rule would settle the design on numbers nobody has read. Separately, "advance" needs six scored clusters with D predating each origin; on my arithmetic that cannot happen before the 2027 outcome is released, so "retain" buys description only.

I moved the headline finding off the illustration. The retirement trigger stays, labelled as post-illustration, and it is applied only to the eligible vintages. The second half of the objection stands: retaining the design buys a measurement study, not a forecast test.

## Team, models and effort actually used

| Role | Model and effort | What it did |
|---|---|---|
| Director | Opus 5.5 | Synthesis, recovery pass, code and report |
| Archivist | Sonnet, high | 15 lookups |
| Household economist | Fable, high | No lookups |
| Referee | Fable, high | No lookups |
| Replication auditor | Opus, high | 9 lookups |
| Data and rights investigator | Sonnet, high | 20 lookups |
| Rival economist | Opus, high | 5 lookups |

- **Lookups:** the director used 6 in the recovery pass, for a total of about 55 against a budget of about 50. The archivist and the auditor read the same BIS source, so they count as one source.
- **Blinding:** the auditor received the country list but not Astra's numbers or the archivist's work.
- **What was not used:** the earlier report and project files, by the owner's standing rule.
- **An access block:** auto mode blocked web access until the owner approved it at 22:46 UTC.
