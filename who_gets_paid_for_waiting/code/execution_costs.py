"""Costs, break-even, required discounts and the loss of the L1 package when things work or break.
All share and option prices are illustrative inputs, never observations."""
from execution_params import BROKERS, P, v


def stock_commission(broker, shares, value):
    per, lo, cap = BROKERS[broker]["stock"]
    fee = max(per * shares, lo) if per or lo else 0.0
    return min(fee, cap * value) if cap is not None else fee


def sale_fees(shares, value):
    return value * v("sec31_rate") + min(shares * v("taf_share"), 9.79)


def l1_cost_items(broker, strike, lots=1, unwind=False):
    """Expected execution cost of the put package, $. Spread is inside the executable prices and not repeated."""
    b, n = BROKERS[broker], 100 * lots
    items = {
        "stock commission": stock_commission(broker, n, n * strike),
        "option commission": max(b["opt_contract"] * lots, b["opt_min"]),
        "ORF + clearing": (v("orf_per_contract") + b["clearing"]) * lots,
        "exchange pass-through": v("fee_ibkr_exchange") * lots if broker == "IBKR Pro" else 0.0,
        "exercise fee": b["exercise"] * lots,
        "SEC + TAF on delivered shares": sale_fees(n, n * strike),
        "slippage between legs": v("l1_slippage_per_share") * n,
        "FX, custody, transfer": v("fx_custody_transfer"),
    }
    return items


def l1_call_cost_items(broker, strike, lots=1):
    b, n = BROKERS[broker], 100 * lots
    return {"option commission": max(b["opt_contract"] * lots, b["opt_min"]),
            "ORF + clearing": (v("orf_per_contract") + b["clearing"]) * lots,
            "exchange pass-through": v("fee_ibkr_exchange") * lots if broker == "IBKR Pro" else 0.0,
            "exercise fee": b["exercise"] * lots,
            "sell shares commission": stock_commission(broker, n, n * strike),
            "SEC + TAF on sale": sale_fees(n, n * strike),
            "exit half-spread": v("l2_exit_halfspread") * n * strike,
            "slippage": v("l1_slippage_per_share") * n,
            "FX, custody, transfer": v("fx_custody_transfer")}


def l1_allowances(strike, lots=1, days=1):
    """Risk and delay, $ expected (not multiplied by 1.5). days = calendar days cash is locked."""
    n, principal = 100 * lots, 100 * strike * lots
    return {
        "missed exercise (p x gap loss)": v("p_missed_exercise") * v("gap_loss_fraction") * principal,
        "broken leg (p x unwind)": v("p_broken_leg") * v("broken_leg_loss_per_share") * n,
        "default / fraud / damage": (v("default_fraud_rate") + v("damage_rate")) * principal,
        "cash opportunity cost": principal * v("opp_cost_annual") * days / 365.0,
        "unpaid labour": v("labour_rate_hour") * v("labour_hours_l1") * 1,
    }


def l2_cost_items(broker, principal, share_price=10.0, rights_fee=None):
    b = BROKERS[broker]
    shares = principal / share_price
    rv = principal * v("l2_rights_fraction")
    fee = b["rights_fee"] if rights_fee is None else rights_fee
    return {
        "buy rights commission": stock_commission(broker, shares, rv),
        "rights exercise / reorganisation fee": fee,  # None = unknown
        "sell shares commission": stock_commission(broker, shares, principal),
        "SEC + TAF on sale": sale_fees(shares, principal),
        "exit half-spread": v("l2_exit_halfspread") * principal,
        "slippage": v("l2_slippage") * principal,
        "FX, custody, transfer": v("fx_custody_transfer"),
    }


def l2_allowances(principal, days=21):
    return {"default / fraud / damage": (v("default_fraud_rate") + v("damage_rate")) * principal,
            "cash opportunity cost": principal * v("opp_cost_annual") * days / 365.0,
            "unpaid labour": v("labour_rate_hour") * v("labour_hours_l2")}


def known_total(items):
    return sum(x for x in items.values() if x is not None)


def break_even(principal, expected_cost, allowances=0.0, multiplier=None):
    """Gross discount in $ and as a fraction of principal at which net expected gain is zero."""
    m = v("cost_multiplier") if multiplier is None else multiplier
    dollars = m * expected_cost + allowances
    return dollars, dollars / principal


def net_annual(discount_rate, r, principal, expected_cost, allowances=0.0, fixed_annual=0.0):
    dollars, _ = break_even(principal, expected_cost, allowances)
    return r * (discount_rate * principal - dollars) - fixed_annual


def required_rate(principal, expected_cost, allowances, r, target=100.0, fixed_annual=0.0):
    """Gross discount to net `target` dollars a year with annual filled principal A = r x principal."""
    if r <= 0:
        return float("inf")
    a = r * principal
    return break_even(principal, expected_cost, allowances)[1] + (target + fixed_annual) / a


def max_unknown_fee(discount_rate, principal, known_cost, allowances=0.0):
    """Largest unknown per-event execution cost (before the 1.5x) that still breaks even."""
    return (discount_rate * principal - allowances) / v("cost_multiplier") - known_cost


def max_adverse_selection(discount_rate, principal, known_cost, allowances=0.0):
    """Largest adverse-selection rate (fraction of principal) that still breaks even."""
    return discount_rate - break_even(principal, known_cost, allowances)[1]


# ---- loss of the L1 package: stock at S, put at strike K bought for p; all illustrative ----
def package_pnl(K, S, p, fees, S_end):
    """Complete package, exercised or sold at the better of strike and market at expiry."""
    return 100 * (max(K, S_end) - S - p) - fees


def l1_loss_table(K=10.0, S=9.00, p=0.95, fees=1.80):
    g = v("gap_loss_fraction")
    stock, prem = 100 * S, 100 * p
    works = max(0.0, -package_pnl(K, S, p, fees, 0.0))
    return [
        ("complete package, exercise works", works, works, "OCC exercise pays the strike whatever the stock does"),
        ("only the put fills (buy put first)", prem + fees, prem + fees, "no shares: cannot exercise, sell or lose premium"),
        ("only the stock fills", stock + fees, g * stock + fees, "plain long stock"),
        ("partial fill: 2 lots wanted, 1 complete + 1 put only", prem + fees, prem + fees, "matched lot riskless, orphan put at risk"),
        ("missed exercise / broker do-not-exercise, S held over weekend", stock + prem + fees, g * stock + prem + fees, "put lapses"),
        ("stock closes >= K (put not auto-exercised), kept over weekend", stock + prem + fees, g * 100 * K + prem + fees - 100 * (K - S), "sell before the close instead"),
        ("halt, explicit exercise instruction sent", works, works, "exercise still allowed"),
        ("halt, no instruction and exercise-by-exception suspended", stock + prem + fees, stock + prem + fees, "put lapses, stock may be worthless"),
        ("assignment", 0.0, 0.0, "not possible: long options only"),
        ("early close: instruction missed (cut-off = close + 90 min)", stock + prem + fees, g * stock + prem + fees, "same as missed exercise"),
        ("delayed settlement, exercise delivers late", works, works, "cash locked longer, no price loss"),
    ]


def call_version(K=10.0, c=1.05, fees=1.00):
    """Buy call, exercise (needs 100K settled cash), sell next business day."""
    g = v("gap_loss_fraction")
    return dict(cash=100 * K + 100 * c + fees, max_loss=100 * K + 100 * c + fees, gap_loss=g * 100 * K + fees)
