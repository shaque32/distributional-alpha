"""Analytic tables. Every input is an explicit parameter; assumptions from the frozen spec.
Nothing here is historical data. Illustrative share price is a PARAMETER, not data."""
from __future__ import annotations
import numpy as np

HALF_SPREAD = 0.0005          # spec: 5 bp per side (assumption, unverified)
SEC31_PER_M = 20.60           # spec: current rate, $ per $1M of sales
TAF_PER_SHARE = 0.000166
TAF_MAX = 8.30
COST_MULT = 1.5
ILLUSTRATIVE_PRICE = 100.0    # illustrative share price (parameter; not a DG price)


def flip_value(h, x_gamma, beta_D):
    """Trade iff forecast = x'gamma + beta_D*dD > h. With beta_D<0: trade iff dD < dD*, dD* = (h - x'gamma)/beta_D."""
    if beta_D == 0: return float("nan"), "none"
    return (h - x_gamma) / beta_D, ("trade iff dD < dD*" if beta_D < 0 else "trade iff dD > dD*")


def hurdle_fraction(position, price=ILLUSTRATIVE_PRICE, s=HALF_SPREAD, sec31=SEC31_PER_M,
                    taf=TAF_PER_SHARE, taf_max=TAF_MAX, mult=COST_MULT):
    shares = position / price
    return mult * (2 * s + sec31 / 1e6 + min(taf * shares, taf_max) / position)


def breakeven_edge(position, price=ILLUSTRATIVE_PRICE, s=HALF_SPREAD, sec31=SEC31_PER_M,
                   taf=TAF_PER_SHARE, taf_max=TAF_MAX, mult=COST_MULT):
    """Gross return e with e*P = mult*(2sP + sec31*P(1+e) + TAF). Returns (e in bp, dollars)."""
    taf_f = min(taf * position / price, taf_max) / position
    k = sec31 / 1e6
    e = mult * (2 * s + k + taf_f) / (1 - mult * k)
    return e * 1e4, e * position


def power_table(t_values=(2.58, 1.0), irs=(0.1, 0.2, 0.3, 0.5, 0.75, 1.0), total_events=42, dev_frac=0.7):
    dev = int(round(total_events * dev_frac)); hold = total_events - dev - 1  # one-event purge
    rows = [(t, ir, (t / ir) ** 2) for t in t_values for ir in irs]
    return rows, dev, hold


def opportunity_table(positions=(250.0, 3500.0), edges_bp=(25, 50, 100, 200), events_per_year=4.0,
                      price=ILLUSTRATIVE_PRICE):
    rows = []
    for P in positions:
        cost_bp = hurdle_fraction(P, price) * 1e4
        for e in edges_bp:
            gross = events_per_year * P * e / 1e4
            net = events_per_year * P * (e - cost_bp) / 1e4
            rows.append((P, e, gross, net))
    return rows


def print_tables(out=print):
    out("ANALYTIC TABLES (assumptions: half-spread 5 bp/side, Sec.31 $20.60/$1M, TAF $0.000166/sh max $8.30,"
        f" cost multiplier 1.5, illustrative share price ${ILLUSTRATIVE_PRICE:.0f} as a parameter, not data)")
    out("\n(a) Flip value dD* = (h - x'gamma)/beta_D  [formula; example with ILLUSTRATIVE numbers, not estimates]")
    h = hurdle_fraction(250.0)
    v, rule = flip_value(h, 0.0, -0.01)
    out(f"  h(250)={h*1e4:.2f} bp; example x'gamma=0, beta_D=-0.01 per pp -> dD*={v:.4f} pp ({rule})")
    out("\n(b) Break-even gross edge per position (includes the 1.5x multiplier)")
    out("  position  hurdle_h_bp  breakeven_edge_bp  breakeven_$")
    for P in (250.0, 3500.0):
        bp, d = breakeven_edge(P)
        out(f"  {P:8.0f}  {hurdle_fraction(P)*1e4:11.2f}  {bp:17.2f}  {d:11.4f}")
    out("\n(c) Power: events needed N=(t/IR_event)^2")
    rows, dev, hold = power_table()
    out("   t     IR_event  N_required")
    for t, ir, n in rows: out(f"  {t:5.2f}  {ir:7.2f}  {n:10.1f}")
    out(f"  Available: about 42 DG events 2013-07..2023-12; 70/30 split -> development {dev}, "
        f"one-event purge, holdout {hold}.")
    out("\n(d) Maximum annual dollar opportunity = events/yr x position x edge (4 events/yr)")
    out("  position  edge_bp  gross_$/yr  net_of_1.5x_cost_$/yr")
    for P, e, g, n in opportunity_table(): out(f"  {P:8.0f}  {e:7d}  {g:10.2f}  {n:21.2f}")
