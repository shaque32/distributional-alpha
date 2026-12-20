# Protocol draft (not yet frozen; no outcome viewed; no external source opened)

Status 2026-12-20: drafted before any lookup. Freezing waits for the source inputs below, because the exposure
definition depends on which dated tables are lawfully recoverable. No forecast error has been viewed.

Original test (kept intact, not re-scored): IMF WP/18/76 Fig. 8 high/low bottom-40% mortgage-share groups.
New exploratory test:
- Exposure D = able(richest 60%) - able(poorest 40%), Global Findex 2017, "possible to come up with emergency funds"
  (pp). U = overall % unable. Fallback EU-SILC ilc_mdes04 (below minus above poverty threshold), never pooled.
- X = household credit-to-GDP, year-end t-1 minus year-end t-4, same BIS vintage, pp.
- Target: autumn IMF WEO forecast of next-year real GDP growth; error = forecast - first-released growth.
- Models: Published; Aggregate (forecast, recent growth, inflation, initial debt, X, U, X*U);
  Distribution (+D, X*D); Diagnostic (Distribution minus X*D).
- Matching (old split only): high vs low, both X>0, |dX|<=1pp, max pairs without replacement, then min total
  distance, ties by ISO code. Exploratory tolerance; no alternatives.
- Holdout: latest 30% of eligible target years, rounded up, closed.
- Minimum useful improvement: to be fixed at freeze, before outcomes.
