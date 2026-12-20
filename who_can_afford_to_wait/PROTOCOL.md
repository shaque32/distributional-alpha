# Frozen protocol, 2026-12-20 (director). Frozen before any forecast error, outcome or country ranking on D was viewed.

Inputs viewed at freeze: WP/18/76 group labels (archivist), BIS edition dates; no BIS cells, no Findex cells,
no WEO forecasts or outcomes.

## Original test (mortgage-share split), preserved
Exposure: IMF WP/18/76 (6 Apr 2018) Fig. 8 high/low bottom-40% mortgage-debt share, 16 countries.
Labels are applied only to origins after 6 Apr 2018 (autumn 2018 onward). Earlier gates (20-country minimum,
25% bloc cap, within-country variation) are kept and are not relaxed. It cannot pass: 16 < 20 countries and
the split is fixed (zero within-country variation).

## Credit change X
Household credit-to-GDP (%), BIS statistical bulletin Table F3.1, single vintage per origin.
Forecast year t: X = ratio(end t-1) - ratio(end t-4), same vintage. Autumn 2018: latest BIS edition public before
the Oct 2018 WEO cutoff; autumn 2019 likewise. Contractions (X<0), zeros and positives are counted separately.
Booms = X>0 only.

## Matching (old split, exploratory)
High vs low, both X>0, |dX|<=1.0 pp; maximise pairs without replacement, then minimise total |dX|, ties by ISO code.
One tolerance, no alternatives. Code: code/matching.py.

## New exposure (exploratory, separate)
D = % able to raise emergency funds, richest 60% minus poorest 40% (pp), Global Findex 2017, per economy.
U = overall % unable. Fallback only if Findex country-by-income cells are not lawfully recoverable: EU-SILC
ilc_mdes04 below-minus-above poverty threshold, never pooled with Findex. Chosen on coverage, not outcomes.

## Sign
Two-sided. Amplification requires delta_P/delta_R > c_R/c_P (THEORY.md, confirmed independently by the economist).
No directional prediction is registered.

## Forecast comparison
Models: Published, Aggregate, Distribution, Diagnostic (as in the directive). Eligible origins with D available:
autumn 2018 to 2021, targets 2019 to 2022. Holdout ceil(0.3*4)=2 years (2021, 2022) stays closed.
Development years: 2019, 2020. An expanding-window rehearsal has zero training outcomes at both development
origins, so the model comparison is NOT RUN under this protocol. Referee rules (agents/referee.md) govern:
minimum useful improvement 10% lower year-averaged squared error vs Aggregate; 6 independent year-clusters
needed for inference; 2020 and 2021 form one COVID cluster.

## Allowed analyses
All-country X table per origin; counts; ranges and intersections of positive X by group; the one matching rule;
one dated Findex measurement example with reconciliation to the overall rate; cross-sectional D vs U and X
descriptives (no outcome). Anything else is exploratory and labelled so.
