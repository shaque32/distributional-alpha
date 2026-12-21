"""All inputs of the execution analysis. Tags: verified (URL) / assumption / unknown.
'verified' = the rule or fee was opened on 2026-12-21 (mostly stored copies) by the execution analyst unless the
note says 'per scout memo'. Current rules do not prove what applied before 2019-03-29. Strikes, stock and option
prices below are ROUND ILLUSTRATIVE NUMBERS, not market observations.
"""
P = {}  # name -> (value, tag, source_or_note)


def _p(name, value, tag, src):
    assert tag in ("verified", "assumption", "unknown"), tag
    assert tag != "verified" or "http" in src, name
    assert tag != "unknown" or value is None, name
    P[name] = (value, tag, src)


def v(name):
    value, tag, _ = P[name]
    if tag == "unknown":
        raise KeyError(name + " is unknown; solve for its maximum tolerable value instead")
    return value


IBKR_OPT = "https://www.interactivebrokers.com/en/pricing/commissions-options.php"
IBKR_STK = "https://interactivebrokers.com/en/pricing/commissions-home.php"
IBKR_OTH = "https://www.interactivebrokers.com/en/pricing/other-fees.php"
IBKR_RT = "https://www.interactivebrokers.com/support/faq/content/subscription-right-38465177"
SCHWAB = "https://www.schwab.com/legal/Schwab-pricing-guide-for-individual-investors"
FIDFEE = "https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/Brokerage_Commissions_Fee_Schedule.pdf"
FIDCASH = "https://fidelity.com/trading/faqs-trading-restrictions"
OCC = "https://www.theocc.com/clearing/clearing-services/specifications-equity-options.jsp"
ISE = "https://listingcenter.nasdaq.com/rulebook/ise/rules/ISE%20Options%204"
REGT = "https://www.law.cornell.edu/cfr/text/12/220.8"
TAF = "https://www.finra.org/sites/default/files/2026-09/SR-FINRA-2026-021.pdf"
SEC31 = "https://www.sec.gov/rules-regulations/fee-rate-advisories/2026-2"
T2 = "https://www.sec.gov/news/press-release/2017-68-0"
T1 = "https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/new-t1-settlement-cycle-what-investors-need-know-investor-bulletin"
F2360 = "https://www.finra.org/finramanual/rules/r2360"
HALT = "https://www.federalregister.gov/documents/2004/01/15/04-855/self-regulatory-organizations-the-options-clearing-corporation-notice-of-filing-and-immediate"
RH = "https://robinhood.com/us/en/support/articles/expiration-exercise-and-assignment"
SCHWABEXP = "https://www.schwab.com/learn/story/options-expiration-definitions-checklist-more"

# --- account and caps
_p("cash", 3500.0, "assumption", "mandate (directive section 4)")
_p("cap_strategy", 250.0, "assumption", "mandate; read here as a calendar-year budget per strategy")
_p("cap_annual", 500.0, "assumption", "mandate")

# --- settlement and cash-account rules
_p("t2_start", "2017-09-05", "verified", T2)
_p("t1_start", "2024-05-28", "verified", T1)
_p("option_premium_lag", 1, "assumption", "options premium settles next business day in all eras used")
_p("exercise_lag_today", 1, "verified", OCC + " (exercise delivers T+1 today)")
_p("exercise_follows_stock_cycle", True, "assumption", "before 2024-05-28 exercise delivery followed the stock cycle (T+3, T+2)")
_p("american_any_day", True, "verified", OCC + " (exercisable any business day up to expiration)")
_p("same_day_buy_and_exercise", True, "assumption", "follows from American style; no page opened says it in words, broker acceptance in a cash account not confirmed")
_p("regt_cash_account", "full cash payment; sale before payment freezes delayed payment 90 days", "verified", REGT)
_p("gfv_rule", "3 good-faith or 1 free-riding violation in 12 months: settled cash only for 90 days", "verified", FIDCASH)
_p("settled_cash_only", True, "assumption", "the ledger buys only with settled cash (stricter than Reg T)")

# --- contract and listing rules
_p("contract_shares", 100, "verified", OCC)
_p("weekly_classes_per_exchange", 50, "verified", ISE + " (also may list classes other exchanges select)")
_p("weekly_series_per_expiry", 30, "verified", ISE)
_p("weekly_min_interval_under_100", 0.50, "verified", ISE)
_p("weeklies_per_year", 52, "assumption", "one Friday deadline a week (Thursday if Friday is a holiday)")
_p("monthlies_per_year", 12, "verified", OCC + " (third Friday)")
_p("ex_by_ex_threshold", 0.01, "verified", "https://www.optionseducation.org/referencelibrary/faq/options-exercise")
_p("exercise_cutoff", "5:30 pm ET on expiry; early close: close + 90 minutes; brokers may be earlier", "verified", F2360)
_p("halt_rule", "halt known by Monday of expiry week and not lifted: exercise-by-exception suspended, explicit instruction needed", "verified", HALT + " (2004 policy)")
_p("broker_sellout", "may sell within last 30 minutes if no cash/shares", "verified", RH)
_p("broker_dne", "broker may file do-not-exercise or sell without notice", "verified", SCHWABEXP + " (general description)")

# --- fees. stock: (per_share, minimum, max_fraction_of_value); None max = no cap
BROKERS = {
    "Schwab": dict(stock=(0.0, 0.0, None), opt_contract=0.65, opt_min=0.0, clearing=0.0, exercise=0.0, rights_fee=0.0, src=SCHWAB),
    "Fidelity": dict(stock=(0.0, 0.0, None), opt_contract=0.65, opt_min=0.0, clearing=0.0, exercise=0.0, rights_fee=None, src=FIDFEE),
    "IBKR Pro": dict(stock=(0.005, 1.00, 0.01), opt_contract=0.65, opt_min=1.00, clearing=0.025, exercise=0.0, rights_fee=0.0, src=IBKR_OPT),
}
_p("fee_schwab", "stock $0; option $0.65; exercise $0; reorganisation $0", "verified", SCHWAB)
_p("fee_fidelity", "stock $0; option $0.65; exercise $0", "verified", FIDFEE)
_p("fee_fidelity_rights", None, "unknown", "no domestic rights/reorganisation fee listed; absence is not a stated zero")
_p("fee_ibkr_stock", "$0.005/share, min $1, max 1% of value", "verified", IBKR_STK)
_p("fee_ibkr_option", "$0.65, min $1/order (premium >= $0.10); exercise $0; OCC $0.025", "verified", IBKR_OPT)
_p("fee_ibkr_corp_action", "voluntary corporate actions free", "verified", IBKR_OTH)
_p("ibkr_rights_cash", "withdrawable funds needed when election is submitted", "verified", IBKR_RT)
_p("fee_ibkr_exchange", 0.50, "assumption", "IBKR option exchange pass-through per contract; amounts not on the page opened")
_p("orf_per_contract", 0.04, "verified", FIDFEE + " (range 0.02-0.04; top used)")
_p("sec31_rate", 20.60e-6, "verified", SEC31 + " (on sales, incl. stock delivered on exercise per 17 CFR 240.31)")
_p("taf_share", 0.000195, "verified", TAF + " (holiday 2026-10-01..12-31 ignored)")
_p("taf_contract", 0.00329, "verified", TAF)
_p("fx_custody_transfer", 0.0, "assumption", "USD assets, book entry, no custody or transfer charge")
_p("rights_agent_or_adr_fee", None, "unknown", "offer-specific agent/depositary fee")
_p("broker_reorg_fee_other", 38.0, "assumption", "stress case only: a broker charging $38 per voluntary action (seen on a stale E*TRADE copy, not relied on)")

# --- execution cost assumptions (not in the quoted entry price)
_p("l1_slippage_per_share", 0.01, "assumption", "price moves between the two legs; spread itself is inside the executable prices")
_p("l2_exit_halfspread", 0.0025, "assumption", "half-spread on selling delivered shares, fraction of principal")
_p("l2_slippage", 0.0025, "assumption", "fraction of principal")
_p("cost_multiplier", 1.5, "assumption", "mandate: 1.5x expected execution cost")

# --- risk and delay allowances (NOT multiplied by 1.5)
_p("opp_cost_annual", 0.04, "assumption", "cash opportunity cost; not an observed rate")
_p("p_missed_exercise", 0.005, "assumption", "per package: exercise fails or is blocked")
_p("gap_loss_fraction", 0.20, "assumption", "stress loss on stock held over a weekend")
_p("p_broken_leg", 0.05, "assumption", "per package: second leg not obtained")
_p("broken_leg_loss_per_share", 0.05, "assumption", "cost to unwind the first leg")
_p("default_fraud_rate", 0.0, "assumption", "listed, OCC/NSCC-cleared; broker failure above SIPC not priced")
_p("damage_rate", 0.0, "assumption", "book-entry securities")
_p("adverse_selection_rate", None, "unknown", "solved for: maximum tolerable")
_p("labour_rate_hour", 20.0, "assumption", "unpaid labour")
_p("labour_hours_l1", 0.25, "assumption", "per filled package")
_p("labour_hours_l2", 1.0, "assumption", "per event: read prospectus, elect, sell")

# --- L2 design assumptions
_p("finra_rights_unit", 100, "verified", "https://www.finra.org/rules-guidance/rulebooks/finra-rules/11840 (per securities scout memo)")
_p("l2_min_lot_rights", 1, "assumption", "odd lots of rights can be bought and exercised")
_p("ibkr_rights_deadline", "12:00 ET the day before the offer expires", "verified", "https://www.interactivebrokers.com/en/trading/corp-action-instructions.php")
_p("l2_entry_bdays_before_expiry", 5, "assumption", "referee objection 13: under T+3 a five-day entry settles before a noon-the-day-before election cut-off; three days did not")
_p("l2_shares_days_after_expiry", 14, "assumption", "per securities scout: confirmations 10-14 days after expiry")
_p("l2_principal_strict", 250.0, "assumption", "whole principal can be lost, so principal <= $250 cap")
_p("l2_principal_stress", 833.0, "assumption", "stress case: 30% gap over the unhedged window, 250/0.30")
_p("l2_rights_fraction", 0.10, "assumption", "illustrative share of principal paid for the rights; rest is the subscription call")
_p("l2_foreign_ads_names", ("Grifols SA", "VITRO SA DE CV", "Asia Entertainment & Resources Ltd.", "TATA MOTORS LTD/FI",
                            "Sibanye Gold Ltd", "OI S.A. - In Judicial Reorganization", "UNITED BREWERIES CO INC"), "assumption",
   "foreign-issuer offers: US retail exercise terms not checked, excluded in the conservative case")
_p("l2_fill_rate", None, "unknown", "nothing opened supports a fill rate; sensitivity shown")
_p("l1_fill_rate", None, "unknown", "no quote history; sensitivity shown")
_p("fill_sensitivity", (0.10, 0.25, 0.50, 0.75, 1.00), "assumption", "sensitivity grid")
_p("illustrative_strikes", (2.5, 5.0, 10.0, 35.0), "assumption", "round illustrative strikes")

# --- credit and REIT leads (from scout memos)
_p("credit_auctions_per_year", 181, "assumption", "memos/credit_scout.md: county totals from general knowledge, no source opened")
_p("credit_state_deadlines", 3, "assumption", "memos/credit_scout.md: one statutory window per state (FL, AZ, IA)")
_p("credit_largest_cluster", 99, "assumption", "memos/credit_scout.md: dropping Iowa leaves 82 of 181")
_p("credit_cash_short_seller_bets", 0, "assumption", "memos/credit_scout.md finding")
_p("reit_fill_rate", None, "unknown", "memos/secondary_scout.md: eligibility, lot cost and fills unverified")
