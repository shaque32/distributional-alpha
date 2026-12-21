"""Director arithmetic for 'Does the Income Gap Change the Trade?'.

Every number printed here is computed from inputs stated in the directive or verified on
dated NY Fed release pages (see logs/SOURCE_AND_RIGHTS_LOG.md). No prices, returns or
income-group survey values are used. Run: python3 -B director_calcs.py
"""
import math
from datetime import date

def line(t=""):
    print(t)

line("=" * 72)
line("SECTION 0A  Event-count reconciliation (prior report figures from directive)")
candidates, dev, train, scorable, untouched = 42, 29, 12, 17, 12
line(f"dev + untouched = {dev} + {untouched} = {dev + untouched} vs candidates {candidates}: gap {candidates - dev - untouched}")
line(f"dev - train = {dev} - {train} = {dev - train} (matches 'potentially scorable' {scorable})")
for rule, n_seal in [("30% by event, rounded up", math.ceil(0.3 * candidates)),
                     ("30% by event, rounded down", math.floor(0.3 * candidates)),
                     ("30% by event, rounded to nearest", round(0.3 * candidates))]:
    line(f"  {rule:34s}: sealed {n_seal}, development {candidates - n_seal}")
line("  Reported 29/12 matches none of these with 42 events; it matches 41 events with 12 sealed")
line(f"  (0.3*41 = {0.3*41:.1f} -> 12) or 42 with one purged boundary event. Cause: unmeasured (prior files not supplied).")
line("  Tests actually run on outcomes in the prior round: 0 (prior verdict was park, unscored).")

line("=" * 72)
line("SECTION 0B  Dated predictor (all-respondent mean U only; L and H not published)")
releases = [  # (release date, reference month, U %), from newyorkfed.org release pages
    (date(2019, 8, 12), "2019-07", 11.7),
    (date(2019, 9, 9), "2019-08", 11.1),
    (date(2019, 10, 15), "2019-09", 12.6),
    (date(2019, 11, 5), "2019-10", 11.6),
]
prior_june = 10.6  # quoted in the Aug 12 2019 release
prev = prior_june
for d, ref, u in releases:
    line(f"  released {d}  ref {ref}  U={u:5.1f}  monthly dU={u - prev:+.1f}")
    prev = u
line(f"  decision-to-decision dU (Aug 12 -> Nov 5 releases) = {releases[-1][2]} - {releases[0][2]} = {releases[-1][2] - releases[0][2]:+.1f} pp")
line(f"  the -1.0 figure is the Sep->Oct monthly change printed with the Nov 5 release: {11.6 - 12.6:+.1f} pp")
line("  L, H, D, dD for every date: UNMEASURED (no pre-2024 publication found).")

line("=" * 72)
line("SECTION 0C  Financial claims")
stake, n, gross, cost_bp = 250.0, 4, 0.02, 15.3
g = stake * gross * n
c = stake * cost_bp / 1e4 * n
line(f"  gross = {stake:.0f} x {gross:.0%} x {n} = ${g:.2f}; cost = {stake:.0f} x {cost_bp}bp x {n} = ${c:.2f}; net = ${g - c:.2f}")

line("=" * 72)
line("SECTION 0D / 2C  Scale needed for 1,000 bets")
def issuers_needed(f, Y, per_year=4, target=1000):
    return math.ceil(target / (per_year * f * Y))
for f, Y in [(1.0, 5), (0.2, 5), (1.0, 1), (1.0, 3)]:
    line(f"  f={f:.0%} Y={Y}: issuers >= {issuers_needed(f, Y)}")
verified_issuers = 1  # Walmart: only issuer verified with traffic/ticket in release
for Y in (1, 3, 5):
    f_req = 1000 / (4 * verified_issuers * Y)
    line(f"  with {verified_issuers} verified issuer, required participation for Y={Y}: f = {f_req:.0f} (>1, infeasible)")
for label, per_year in [("monthly survey reading", 12), ("one quarterly stock", 4)]:
    line(f"  {label}: {1000/per_year:.1f} years to 1,000")
for Y in (1, 3, 5):
    line(f"  rate needed for 1,000 in {Y} yr: {math.ceil(1000/Y)} per year")

line("=" * 72)
line("SURVEY-MONTH BUDGET (identifying variation for dD)")
# SCE debt-payment series: first reading June 2013; last pre-seal reference month Nov 2023
# (Dec 2023 reading is released in Jan 2024, after the seal).
first, last = (2013, 6), (2023, 11)
levels = (last[0] - first[0]) * 12 + (last[1] - first[1]) + 1
changes = levels - 1
dev_m = math.floor(0.7 * changes)
line(f"  monthly levels {levels}, monthly changes {changes}; 70/30 split by whole months: dev {dev_m}, sealed {changes - dev_m}")
line(f"  even with every month traded, independent dD draws to 1,000 = {1000/12:.1f} years")
line(f"  live rule (6 months) supplies at most 6 new dD readings")

line("=" * 72)
line("PROFIT CEILING UNDER THE LOSS CAP (planning arithmetic, not a forecast)")
holding_days, trading_days = 20, 252
max_rounds = trading_days // (holding_days + 1)
for gross_r in (0.01, 0.02):
    line(f"  $250 always deployed, {max_rounds} non-overlapping 20-day holds, {gross_r:.0%} gross each: ${250*gross_r*max_rounds:.2f}/yr before costs")
line("  Fixed data cost: $0 assumed (public sources only).")
