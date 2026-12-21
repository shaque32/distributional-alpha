"""Paired cash ledgers: $3,500 cash, long only, no leverage, $250 open worst-case loss cap per strategy,
$500 annual realized-loss cap across both. Worst case for a long position = full notional plus fees."""
from dataclasses import dataclass, field

CASH0 = 3500.0
STRAT_CAP = 250.0
ANNUAL_CAP = 500.0
COST_MULT = 1.5

@dataclass
class Ledger:
    name: str
    cash: float = CASH0 / 2           # equally funded alternatives
    open: dict = field(default_factory=dict)
    realized_loss_ytd: dict = field(default_factory=dict)
    log: list = field(default_factory=list)

    def at_risk(self):
        return sum(p["notional"] + p["fee_reserve"] for p in self.open.values())

    def try_open(self, key, date, notional, exp_ret, rt_cost, shared_loss_ytd):
        stressed = COST_MULT * rt_cost
        if exp_ret <= stressed:
            self.log.append((date, key, "skip: forecast below stressed cost")); return False
        fee_reserve = stressed * notional
        if self.at_risk() + notional + fee_reserve > STRAT_CAP:
            self.log.append((date, key, "skip: strategy loss cap")); return False
        if shared_loss_ytd.get(date[:4], 0.0) + notional + fee_reserve > ANNUAL_CAP:
            self.log.append((date, key, "skip: annual loss cap")); return False
        if notional + fee_reserve > self.cash:
            self.log.append((date, key, "skip: cash")); return False
        self.cash -= notional + fee_reserve
        self.open[key] = {"notional": notional, "fee_reserve": fee_reserve, "cost": stressed * notional}
        self.log.append((date, key, "open")); return True

    def close(self, key, date, gross_ret, shared_loss_ytd):
        p = self.open.pop(key)
        pnl = p["notional"] * gross_ret - p["cost"]
        self.cash += p["notional"] + p["fee_reserve"] + pnl
        if pnl < 0:
            shared_loss_ytd[date[:4]] = shared_loss_ytd.get(date[:4], 0.0) - pnl
        self.log.append((date, key, f"close pnl={pnl:.4f}")); return pnl

def rank_candidates(cands):
    """cands: list of (issuer_id, forecast_net_of_cost). Highest first, ties by stable issuer id."""
    return sorted(cands, key=lambda c: (-c[1], c[0]))
