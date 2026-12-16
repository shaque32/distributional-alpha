"""Every place where the frozen card was not specific, and the choice made here.

This list was written BEFORE the registered test was run for the first time. Choices were fixed from the card,
the raw files and predictor-side diagnostics only (no target-predictor statistic had been computed).
"""

JUDGMENT_CALLS = [
    {"id": "J1", "topic": "decision date",
     "choice": "Last weekday (Mon-Fri) of January, April, July, October. Yields are the GSW row of that exact date; "
               "if the curve has no row that day the last earlier row within 7 days is used (flagged in "
               "preconditions.json; no such case inside the estimation sample).",
     "card_text": "Last business day of January, April, July, October"},
    {"id": "J2", "topic": "published before t",
     "choice": "A release counts as published before t only if its release date is strictly earlier than the "
               "decision date. Release dates come from the stored BLS release-archive index pages (CPI, Employment "
               "Situation, Usual Weekly Earnings; all cover the whole sample, so no lag assumption was needed). "
               "Consequence: on 2013-10-31 the latest published earnings quarter is 2013Q2 (2013Q3 was released "
               "2013-11-01 after the shutdown)."},
    {"id": "J3", "topic": "recursive standardization burn-in",
     "choice": "Expanding mean and SD (ddof = 1) over all published quarterly values of raw W up to and including "
               "the current one, requiring at least 8 quarterly values; winsorized at +/-3. Raw W exists from 2001Q1 "
               "(deciles start 2000Q1), so standardized W starts with 2002Q4 and the first decision date is "
               "2003-01-31. The card gives no minimum history. Sensitivity with 4 and 12 is reported, not used.",
     "affects": "n_decision_dates, first_decision_date, first_oos_origin, every estimate"},
    {"id": "J4", "topic": "revised earnings values / first prints",
     "choice": "The code finds that 2000Q1-2002Q4 first-decile and median levels were later revised (Census 2000 "
               "population controls, announced in the 2003-04-17 release); 2003Q1 onward first prints equal the "
               "current file. Per the card, first prints parsed from the 95 archived releases are used for every "
               "quarter, at both ends of the 4-quarter log change (so 2003Q1-2003Q4 changes compare new-control "
               "first prints with old-control first prints of 2002). Alternative (year-ago level taken from the "
               "revised series from 2003Q1) is reported as a sensitivity, not used.",
     "affects": "W for 2001Q1-2003Q4 and the expanding mean/SD"},
    {"id": "J5", "topic": "median earnings growth in the baseline",
     "choice": "100 x 4-quarter log change of the first-print median (same table, same vintage rule as W)."},
    {"id": "J6", "topic": "C(t) threshold comparison",
     "choice": "12-month percent change of CUUR0000SA0L1E for the latest published month, rounded to one decimal "
               "as BLS publishes it; C = 1 if that published figure exceeds 3.0. The unrounded rule gives the same C "
               "on every sample date (count reported in metrics.json)."},
    {"id": "J7", "topic": "payroll growth and unemployment rate vintages",
     "choice": "Payroll growth = 100 x 12-month log change of total nonfarm employment, seasonally adjusted "
               "(CES0000000001); unemployment rate = LNS14000000 (SA). Timing is real-time (reference month = latest "
               "Employment Situation released before t) but VALUES are the current vintage: the raw store holds no "
               "first prints for these series. Headline and core CPI are NSA indexes, which are not routinely "
               "revised. Headline/core CPI regressors are unrounded 12-month percent changes."},
    {"id": "J8", "topic": "3-month zero-coupon yield and intra-year maturities",
     "choice": "The GSW file publishes zero yields only at whole years. The 3-month yield (for the 2y-3m slope) and "
               "the 0.25-1.75 year yields (for the Hodrick increments) are evaluated from the published Svensson "
               "parameters; the 1- and 2-year yields of the target are the published SVENY01/SVENY02 columns "
               "(parameter formula reproduces them to the published rounding). The short end of the GSW curve is an "
               "extrapolation below the shortest fitted securities. The curve is the current vintage (staff research "
               "product, subject to revision)."},
    {"id": "J9", "topic": "target timing",
     "choice": "rx12(t) = 2*y2(t) - y1(t+4 quarters) - y1(t) in percent, where t+4 quarters is the decision date "
               "(last weekday) of the same month one year later. Lagged non-overlapping rx12 = rx12(t - 4 quarters), "
               "fully realized at t."},
    {"id": "J10", "topic": "Cochrane-Piazzesi-type factor",
     "choice": "Fitted value of the regression of the average 12-month excess return of 2- to 5-year zeros on a "
               "constant and the five one-year forward rates (y1, f2..f5; this spans the forward-spread version), "
               "least squares via SVD. Walk-forward: estimated on the training-window decision dates only and "
               "applied to the origin. Full-sample b regression: estimated on the full development sample. "
               "Leave-one-cycle-out: re-estimated on the retained dates. Subperiod and January regressions: the "
               "full-sample factor is held fixed (those samples are too small to re-estimate it)."},
    {"id": "J11", "topic": "training window and first forecast origin",
     "choice": "Training set at origin s = all sample decision dates t with t + 12 months <= s. Non-overlapping "
               "C = 0 origins are counted greedily (spacing of at least four quarters); the first origin is the "
               "first date with a count of at least ten. Quarterly (overlapping) observations are all used in the "
               "training regressions. A C intercept that is all-zero in a training window is dropped (coefficient "
               "0) in both models."},
    {"id": "J12", "topic": "OOS evaluation set",
     "choice": "OOS R-squared and Clark-West use every OOS origin of the development sample, including C = 1 "
               "origins (where the two forecasts differ only through re-estimated baseline coefficients). The C = 0 "
               "only version is reported separately, not used for the verdict."},
    {"id": "J13", "topic": "Clark-West inference",
     "choice": "MSPE-adjusted statistic; long-run variance by Newey-West with a Bartlett kernel and exactly 6 "
               "quarterly lags (the minimum the card allows); one-sided p from the standard normal."},
    {"id": "J14", "topic": "Newey-West for b",
     "choice": "Bartlett kernel, 6 quarterly lags, n/(n-k) degrees-of-freedom factor, one-sided p from Student t "
               "with n-k degrees of freedom. 8 lags reported as sensitivity."},
    {"id": "J15", "topic": "Hodrick (1992) 1B for a 12-month bond excess return",
     "choice": "The 12-month excess return is not the sum of one fixed one-period return series, so the 1B idea is "
               "applied to its exact telescoping decomposition into four quarterly news increments "
               "d_j(t) = -(F_j - F_{j-1}), F_j = (2 - j/4) y_{2-j/4}(t+j) - (1 - j/4) y_{1-j/4}(t+j), which are "
               "quarterly returns of a forward position and sum to rx12(t). Under the null of no predictability the "
               "(increment-specific) demeaned increments are serially uncorrelated; scores x_t * d_j(t) are grouped "
               "by the quarter of realization t + j and their outer products summed (no kernel). Same n/(n-k) "
               "factor and t reference distribution as Newey-West. The null is the textbook one (unpredictable "
               "returns), i.e. increments are demeaned, not residualized on the baseline."},
    {"id": "J16", "topic": "non-overlapping January regression",
     "choice": "Same eleven regressors on the January decision dates only (one observation per year, "
               "non-overlapping targets); classical OLS standard error; one-sided p from Student t with n-k degrees "
               "of freedom. The single C = 1 January is absorbed by the C intercept."},
    {"id": "J17", "topic": "most conservative",
     "choice": "Largest one-sided p (smallest t) among Newey-West, Hodrick 1B and January. The t-statistic compared "
               "with 3.0 is that smallest t. In leave-one-cycle-out the January regression enters only if it has at "
               "least 3 residual degrees of freedom."},
    {"id": "J18", "topic": "Stambaugh / IVX",
     "choice": "Trigger evaluated on the AR(1) coefficient of standardized W at the quarterly decision dates. It is "
               "well below 0.9 (value in metrics.json), so neither correction is computed; the code would flag the "
               "branch as required-but-not-implemented if it were triggered."},
    {"id": "J19", "topic": "subperiod estimates",
     "choice": "OLS point estimate of b on the C = 0 dates of each subperiod with the full baseline (C intercept "
               "dropped because C = 0; full-sample CP-type factor). Subperiods are by decision-date calendar year. "
               "1990-2007 has data only from 2003. A no-controls estimate is reported as secondary."},
    {"id": "J20", "topic": "leave-one-cycle-out",
     "choice": "Delete the decision dates that fall inside a cycle (by origin date), then redo the full-sample b "
               "tests and the whole walk-forward on the retained dates (training windows also exclude the deleted "
               "dates; first-origin rule re-applied; HAC lags and Hodrick grouping use calendar quarters so gaps are "
               "respected). 'Survives' = b > 0 and most conservative one-sided p < 0.05 and, when at least 8 OOS "
               "origins remain, OOS R-squared > 0. Sign-only survival is also reported. Cycles with no sample "
               "origins (before 2003) delete nothing."},
    {"id": "J21", "topic": "Holm across the registry",
     "choice": "Only the number of registry rows is read (id column). Without the other rows' p-values Holm can be "
               "decided only at the extremes: p >= 0.05 fails at any rank; p < 0.05/m passes at any rank; otherwise "
               "indeterminate."},
    {"id": "J22", "topic": "minimum detectable effect",
     "choice": "Simulation on the realized design (regressors, release timing, training windows, per-window "
               "CP-type factor), 5000 draws, common random numbers across effect sizes. DGP: rx12* = b W(1-C) + sum "
               "of four iid quarterly normal shocks (MA(3) overlap), shock scale from the residual SD of the "
               "baseline-only regression (W not involved). Detection = OOS R-squared > 0 and Clark-West p < 0.05; "
               "MDE = smallest true b with 80 percent power, reported as b, as the population incremental R-squared "
               "and as the mean/median realized OOS R-squared at that b. The lagged-rx12 regressor is held at its "
               "realized values. Power for the joint criterion with the conservative b test is also reported. "
               "Written to mde.json before the test statistics are computed."},
    {"id": "J23", "topic": "sample end",
     "choice": "Origins through 2022-10-31; the last target is realized on 2023-10-31. No data line dated "
               "2024-01-01 or later is parsed (loaders skip on the date key and count; the stored files already "
               "end in 2023)."},
]
