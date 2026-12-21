"""Builds REPORT.md and APPENDIX.md. Every number in the report is read from study outputs or computed here."""
import csv, json, math, statistics, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"


def rd(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


S = {m: json.load(open(OUT / f"summary_{m}.json")) for m in ("primary", "S1", "S2")}
SC = {m: rd(OUT / f"scores_{m}.csv") for m in ("primary", "S1", "S2")}
REV = {m: rd(OUT / f"revisions_{m}.csv") for m in ("primary", "S1", "S2")}
FC = {m: rd(OUT / f"forecasts_{m}.csv") for m in ("primary", "S1", "S2")}
COV = rd(OUT / "coverage.csv")
MTS = rd(ROOT / "data" / "mts_receipts.csv")
VD = rd(ROOT / "data" / "vintage_dates.csv")
CHRON = rd(ROOT / "data" / "release_chronology.csv")
HASH = {m: (OUT / f"forecasts_{m}.sha256").read_text().split()[0] for m in ("primary", "S1", "S2")}


def f2(x):
    return f"{float(x):.2f}"


def f3(x):
    return f"{float(x):.3f}"


P = S["primary"]
tested = [r for r in COV if r["mts_G_ok"] == "True" and r["mts_X_ok"] == "True"]
lok = [r for r in COV if r["L_ok"] == "True"]
first_L = min(int(r["year"]) for r in lok)
mts_years = sorted({int(r["year"]) for r in MTS if r["release_date_status"] != "unresolved"})
tabfig = [v for v in VD if v["admitted_primary"] == "yes"]
tier_a = [v for v in tabfig if v["tier_a"] == "yes"]


def mts_row(y, m):
    for r in MTS:
        if int(r["year"]) == y and int(r["month"]) == m:
            return r


def timeline(y):
    fc = next(r for r in FC["primary"] if int(r["year"]) == y)
    sc = next(r for r in SC["primary"] if int(r["year"]) == y)
    rv = next(r for r in REV["primary"] if int(r["year"]) == y)
    lines = [f"**{y}.**"]
    for yy in (y - 1, y):
        for m in (6, 9):
            r = mts_row(yy, m)
            lines.append(f"- MTS {('June' if m == 6 else 'September')} {yy}: Withheld {int(r['withheld_gross_musd']):,}, "
                         f"Other {int(r['other_gross_musd']):,} ($ million, gross); released {r['release_date']} "
                         f"({r['release_date_status']}).")
    lv = next(v for v in VD if v["vintage_id"] == fc["L_vintage"])
    lines.append(f"- L: {fc['L_year']} gap from {fc['L_vintage']} (public {lv['known_public_date']}) = {f3(fc['L'])} pp. "
                 f"G = {f2(fc['G'])}, X = {f2(fc['X'])}.")
    lines.append(f"- Origin {fc['origin_date']}: training rows {fc['train_years'].replace(';', ', ')} (n = {fc['n_train']}). "
                 f"Forecasts carry {f3(sc['carry'])}, median {f3(sc['median'])}, B {f3(sc['B'])}, C {f3(sc['C'])}.")
    lines.append(f"- First release {sc['release_date']} in {sc['batch']} (Table A3 minus Table A1, P99-100): actual "
                 f"{f3(sc['actual'])} pp, {sc['days_gained']} days after the origin. Latest pre-seal vintage "
                 f"{rv['latest_vintage']}: {f3(rv['latest'])} pp (revision {f3(rv['revision'])}).")
    return "\n".join(lines)


def rows_table(m):
    h = ("| Year | Forecast date | Release | Days gained | n | Carry | Median | B | C | Actual | |e| carry | |e| median | |e| B | |e| C | X sign |\n"
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    body = [f"| {r['year']} | {r['forecast_date']} | {r['release_date']} | {r['days_gained']} | {r['n_train']} | {f3(r['carry'])} | "
            f"{f3(r['median'])} | {f3(r['B'])} | {f3(r['C'])} | {f3(r['actual'])} | {f3(r['ae_carry'])} | {f3(r['ae_median'])} | "
            f"{f3(r['ae_B'])} | {f3(r['ae_C'])} | {'+' if int(r['X_coef_sign']) > 0 else '-'} |" for r in SC[m]]
    return h + "\n" + "\n".join(body)


def summ_table():
    h = ("| Set | Years | Batches | Median lead (days) | MAE carry | MAE median | MAE B | MAE C | B-C | carry-C | median-C | Worst leave-one-out B-C | X > 0 |\n"
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    b = []
    for m, lab in (("primary", "Primary (verified)"), ("S1", "S1 (+ unverified dates)"), ("S2", "S2 (definition-break lag)")):
        s = S[m]
        worst = min(s["loyo_min_B_minus_C"], s["lobo_min_B_minus_C"])
        b.append(f"| {lab} | {s['n_years']} | {s['n_batches']} | {s['median_lead_days']:.0f} | {f3(s['mae_carry'])} | {f3(s['mae_median'])} | "
                 f"{f3(s['mae_B'])} | {f3(s['mae_C'])} | {f3(s['gain_B_minus_C'])} | {f3(s['gain_carry_minus_C'])} | "
                 f"{f3(s['gain_median_minus_C'])} | {f3(worst)} | {s['x_positive_count']}/{s['n_years']} |")
    return h + "\n" + "\n".join(b)


# trading arithmetic (illustrative; no returns used)
def sharpe_needed(t, n):
    return t / math.sqrt(n)


def years_needed(t, sr):
    return math.ceil((t / sr) ** 2)


trade = {
    "sr8": sharpe_needed(2.00, 8),
    "y03": years_needed(2.00, 0.3),
    "y05": years_needed(2.00, 0.5),
}
loss_cap_share = 250 / 3500 * 100

prim_years = ", ".join(r["year"] for r in SC["primary"])
s1_extra = ", ".join(r["year"] for r in SC["S1"] if r["year"] not in prim_years)
rev_p = [abs(float(r["revision"])) for r in REV["primary"]]
best_bench = min(("carry", P["mae_carry"]), ("median", P["mae_median"]), ("B", P["mae_B"]), key=lambda x: x[1])

report = f"""# Can We See the Top 1% Income Gap Before Publication?

*Private development study, trial `top_income_nowcast_v1`. Director: Claude Opus 5.5. Run date 2026-12-21. Exploratory; not holdout evidence. All numbers are produced by `code/make_report.py` from frozen outputs.*

## Headline

- **Years scored (primary, verified first releases):** {P['n_years']} ({prim_years}), in {P['n_batches']} release batches. Median lead time {P['median_lead_days']:.0f} days.
- **Gains of C (Treasury signal) in mean absolute error, pp:** versus B {f3(P['gain_B_minus_C'])}, versus carry {f3(P['gain_carry_minus_C'])}, versus historical median {f3(P['gain_median_minus_C'])}. Negative means C was worse. C won {P['years_C_beats_B']} of {P['n_years']} years against B; median paired gain versus B {f3(P['median_paired_gain_B_vs_C'])}.
- **Verdict: Inconclusive.** The frozen rules leave {P['n_years']} scorable verified years, far below the screening minimum of 8 years and 8 batches. On that small sample C was the worst of the four forecasts and the simple {best_bench[0]} was best (MAE {f3(best_bench[1])}). X's coefficient was positive in {P['x_positive_count']} of {P['n_years']} refits, which is weak because the refits share most training rows.
- **Strongest objection:** June and September "Other" receipts are mostly estimated-tax installments that taxpayers can peg to the *prior* year's liability under the safe-harbor rules, and gains realized late in the year are paid in January or April. X is therefore largely a lagged, market-driven signal, not a measure of this year's realized gains.

## What was tested

At December 31 of year t, before Saez publishes it, we forecast Y(t), the top 1% pretax income share including realized capital gains (Table A3, P99-100) minus the share excluding them (Table A1, P99-100). This is the working paper's cgdiff(1%) (Toda and Walsh, version of March 1, 2017, p. 9 and Table 1). The two groups are ranked separately and use different denominators. The working paper takes the series from the World Inequality Database (Piketty-Saez, 1913-2014); we use the dated Saez workbooks that carry the same series. The published version (Review of Financial Studies 33(8), August 2020) was read as a description only, because it postdates the seal; its tables were not compared.

Signal: original Monthly Treasury Statement, Table 4, gross current-month individual income tax receipts. W = June plus September Withheld, O = June plus September Other, G = 100 ln(W/W lag), X = 100 ln(O/O lag) - G. Calibration reproduced June 2014 exactly (Withheld {int(mts_row(2014, 6)['withheld_gross_musd']):,}, Other {int(mts_row(2014, 6)['other_gross_musd']):,}).

Forecasts: carry (latest public gap L), training median, ridge B (L, G), ridge C (B plus X). Expanding window, at least five complete prior rows, ridge penalty 0.1 on standardized slopes, nothing tuned.

## Results

{summ_table()}

Primary forecast rows:

{rows_table('primary')}

The 2012 forecast drives the primary ranking. It was fitted on five rows with three slopes, and the large X that year (the year before the 2013 rate increase) pushed C far above the first release. That first release was later revised by {f3(REV['primary'][0]['revision'])} pp. First-release-to-latest revisions in the primary years were {', '.join(f2(x) for x in rev_p)} pp, about the size of the benchmark errors, so differences under roughly 0.3 pp sit inside revision noise. Scoring on the first release follows the frozen rule.

In the secondary sets C does no better. Adding the unverified release years ({s1_extra}) gives B-C {f3(S['S1']['gain_B_minus_C'])}. Allowing lags from the earlier papers, whose including-gains series uses a different denominator, gives B-C {f3(S['S2']['gain_B_minus_C'])} and carry-C {f3(S['S2']['gain_carry_minus_C'])}, but C still loses to the median ({f3(S['S2']['gain_median_minus_C'])}) and one dropped year turns B-C negative ({f3(S['S2']['loyo_min_B_minus_C'])}). Neither set reaches 8 years or 8 batches, and neither counts toward the verdict.

## Why so few years

The sample is limited by when the data first appeared, not by the scores.

- The first comparable workbook (TabFig2004prel) became public on {next(v['known_public_date'] for v in VD if v['vintage_id'] == 'TabFig2004prel')}. No comparable lag exists for any earlier origin, so complete rows begin in {first_L}.
- Outcomes appear one to two years after the year ends, so five training rows are first available at the 2012 origin.
- Only {len(tier_a)} of {len(tabfig)} comparable workbooks have a dated release note that matches the file held (tier A). The 2015 to 2017 first releases have only hosting dates, so they are excluded from the primary score.
- 2007 is excluded because a November 2008 citation implies an earlier, unrecovered estimate. 2009 and 2010 first appear together.
- 2013 and 2014 share one training set, so the primary set is really two fits.

Treasury coverage was not the constraint. June and September statements are recovered for {mts_years[0]} to {mts_years[-1]}.

## Interpretation

Even a clean positive result would not isolate an inequality effect. The economist's memo (`memos/economist.md`) sets out the defeat conditions:

- X explained by April receipts or by its own lag;
- the effect vanishing once SECA reallocation footnotes are netted out;
- gains confined to crash years or to years when L is preliminary.

These checks were not run, because extra diagnostics were not preregistered. They are the first tests for any reopening.

## Could this ever support a trade?

No credible route exists today.

- **Past market moves.** A tax statistic that tracks realized gains largely reflects past market moves. Any price-based benchmark would need to control for:
  - trailing one-year and multi-year index returns to the origin;
  - the price-dividend and price-earnings ratios;
  - consumption-wealth ratios and short rates;
  - capital gains tax-rate changes;
  - the information in prices on December 31.
- **One decision a year.** The signal is one national number per year, so it gives one independent decision a year. Reaching 1,000 independent bets would take 1,000 years. Multiplying by tickers does not create independent bets.
- **Too few years for the t-test.** Under the eight-year route, a net t of at least 2.00 on 8 annual observations needs an annual Sharpe ratio of about {f2(trade['sr8'])}. At an illustrative 0.3 or 0.5, it needs about {trade['y03']} or {trade['y05']} years.
- **Long-only limits.** The cash account is long-only and unlevered, so a "lower expected return" signal can only move between equity and cash. It never shorts, and it must still be judged against a buy-and-hold benchmark.
- **Live testing is too slow.** The $250 cap is {f2(loss_cap_share)}% of $3,500. One annual decision cannot produce 1,000 tiny live bets in six months.
- **Other countries do not fix it.** Comparable dated top-income series from other countries would add only tens of correlated units, with different tax calendars.

Returns were not tested in this run.

## Decision

**Inconclusive.** The frozen paired score is reported on {P['n_years']} verified years and does not favor C. The binding limit is history: comparable dated vintages start in 2006, and verified first releases are few.

The smallest evidence that would change the verdict:

1. Dated copies of the 2015 to 2017 preliminary workbooks as first posted, for example from an archive this container cannot reach. These would add three verified years.
2. Recovery of the pre-2006 dated estimates (a 2003 workbook and the November 2008 estimate for 2007).
3. A comparable including-gains series for the 2001 and 2004 papers.

Items 1 and 2 alone stay below 8 years. Only item 3 combined with item 1 could reach the screening minimum before the 2019 seal, and item 3 may not exist because the papers used a different definition. Park the test. Reopen it only if items 1 and 3 are found. Keep the pipeline, which runs end to end and rebuilds exactly.
"""

app = [f"""# Appendix: reproducible record

## Rerun

```
cd top_income_nowcast/code && bash nowcast/run_all.sh     # tests, build, forecasts (hashed)
python3 -m nowcast.score                                   # scorer (after freeze)
python3 -I ../memos/referee_recon.py                       # independent referee rebuild
python3 make_report.py                                     # this report
```

Forecast hashes (SHA-256, frozen before scoring): primary `{HASH['primary']}`, S1 `{HASH['S1']}`, S2 `{HASH['S2']}`. Input/code manifest: `freeze/MANIFEST.sha256`. Freeze record copied outside the study folder before scoring (`FROZEN_AT.txt`). Tests: `out/pytest_output.txt`.

## Two complete timelines

{timeline(2013)}

{timeline(2014)}

## Release chronology (Saez vintages)

| Vintage | Known public | Note date | Tier A | Years | Both series |
|---|---|---|---|---|---|
"""]
for v in VD:
    c = next((r for r in CHRON if r["vintage_id"] == v["vintage_id"]), {})
    app.append(f"| {v['vintage_id']} | {v['known_public_date']} | {v['note_date'] or '-'} | {v['tier_a']} | "
               f"{c.get('years_first_covered', '')}-{c.get('years_last_covered', '')} | {c.get('has_both_series', '')} |\n")
app.append("\nSealed or withheld, never opened: TabFig2017.xls and saez-UStopincomes-2017.pdf (hosted 2019-03-02), "
           "TabFig2018prel.xls, TabFig2018.xls, saez-UStopincomes-2018.pdf and later.\n\n## Coverage and exclusions\n\n"
           "| Year | L year | n train | First release | Tier | Primary | Reason (primary) |\n|---|---|---|---|---|---|---|\n")
for r in COV:
    app.append(f"| {r['year']} | {r['L_year'] or '-'} | {r['n_train']} | {r['rel_vintage']} {r['rel_date']} | {r['tier']} | "
               f"{r['elig_primary']} | {r['reason_primary'] or '-'} |\n")
app.append(f"\n## Forecast rows, secondary sets\n\nS1:\n\n{rows_table('S1')}\n\nS2:\n\n{rows_table('S2')}\n\n## Revisions (primary)\n\n"
           "| Year | First vintage | First | Latest vintage | Latest | Revision |\n|---|---|---|---|---|---|\n")
for r in REV["primary"]:
    app.append(f"| {r['year']} | {r['first_release_vintage']} | {f3(r['first_release'])} | {r['latest_vintage']} | {f3(r['latest'])} | {f3(r['revision'])} |\n")
app.append("""
## Source and rights logs

- `logs/SOURCE_AND_RIGHTS_INCOME.md`: Saez-hosted files have no stated terms; robots.txt allows all; NBER WP 8467 and QJE copyright notices logged; no explicit grant for AI processing or storage. Raw workbooks are kept out of version control.
- `logs/SOURCE_AND_RIGHTS_TREASURY.md`: MTS is a US Government work (17 U.S.C. 105); no restrictions found. Every URL attempt is in `logs/url_attempts.tsv`.
- Exposures: incidental live-ticker boilerplate on news pages used for release dates, and post-seal titles in search results. Neither was used.

## Agents and independence

| Role | Model | Work product |
|---|---|---|
| Director | Claude Opus 5.5 | PROTOCOL.md, data/vintage_dates.csv, verdict, report |
| Income data researcher | Claude Sonnet (general-purpose agent, high effort) | release_chronology.csv, sealed vintages, INCOME_TRACE.md |
| Treasury researcher | Claude Sonnet (general-purpose agent, high effort) | mts_receipts.csv, MTS_TRACE.md |
| Skeptical economist | Claude Opus (general-purpose agent, high effort) | memos/economist.md |
| Forecast engineer | Claude Sonnet (general-purpose agent, high effort) | code/nowcast, tests, forecasts, hashes |
| Statistical referee | Claude Opus (general-purpose agent, high effort; two separate passes) | memos/referee_prescoring.md, referee_postscoring.md, referee_recon.py |

Custom agent types were not used; all agents were general-purpose with model overrides.

Independence limits:

- All agents share one model family.
- The director wrote the tiering file after the sealed file existed but did not open it. The referee could not rule this out from timestamps.
- The referee's rebuild matched every field (0 mismatches at 1e-9).

## Deviations

- The scorer is run as a module (`python3 -m nowcast.score`). The code is unchanged.
- The "Unmeasured" verdict is not coded; it did not apply.
""")

(ROOT / "Can_We_See_the_Top_1pct_Income_Gap_Before_Publication.md").write_text(report)
(ROOT / "APPENDIX.md").write_text("".join(app))
print("report words:", len(report.split()))
