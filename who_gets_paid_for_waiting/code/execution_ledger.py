"""Business-day calendar, one cash ledger (no borrowing, no shorts) and the loss-cap budget."""
import datetime as D
from execution_params import v

DAY = D.timedelta(days=1)
SPECIAL = {D.date(2001, 9, 11), D.date(2001, 9, 12), D.date(2001, 9, 13), D.date(2001, 9, 14), D.date(2004, 6, 11),
           D.date(2007, 1, 2), D.date(2012, 10, 29), D.date(2012, 10, 30), D.date(2018, 12, 5)}


def easter(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return D.date(y, month, day + 1)


def _nth(y, m, wd, n):
    d = D.date(y, m, 1)
    d += D.timedelta(days=(wd - d.weekday()) % 7 + 7 * (n - 1))
    return d


def _obs(d):
    return d - DAY if d.weekday() == 5 else d + DAY if d.weekday() == 6 else d


def holidays(y):
    """Days with no securities settlement (exchange holidays plus Columbus and Veterans Day)."""
    last_may = _nth(y, 5, 0, 4)
    if (last_may + 7 * DAY).month == 5:
        last_may += 7 * DAY
    h = {_obs(D.date(y, 1, 1)), _nth(y, 1, 0, 3), _nth(y, 2, 0, 3), easter(y) - 2 * DAY, last_may,
         _obs(D.date(y, 7, 4)), _nth(y, 9, 0, 1), _nth(y, 10, 0, 2), _obs(D.date(y, 11, 11)),
         _nth(y, 11, 3, 4), _obs(D.date(y, 12, 25))}
    if y >= 2022:
        h.add(_obs(D.date(y, 6, 19)))
    return h


def is_bday(d):
    return d.weekday() < 5 and d not in holidays(d.year) and d not in SPECIAL


def add_bdays(d, n):
    step = DAY if n >= 0 else -DAY
    n = abs(n)
    while n:
        d += step
        if is_bday(d):
            n -= 1
    return d


def stock_lag(trade_date):
    if trade_date >= D.date.fromisoformat(v("t1_start")):
        return 1
    if trade_date >= D.date.fromisoformat(v("t2_start")):
        return 2
    return 3


def settle_date(trade_date, kind="stock", extra=0):
    lag = v("option_premium_lag") if kind == "option" else stock_lag(trade_date)
    return add_bdays(trade_date, lag + extra)


class Rejected(Exception):
    pass


class Ledger:
    """settled cash = money that has actually settled. A purchase must be covered by settled cash net of amounts
    already committed (unpaid purchases and reserved funding calls). Selling a position that was bought with
    unsettled proceeds (only possible if allow_unsettled) before they settle is logged as a good-faith violation."""

    def __init__(self, cash=None, allow_unsettled=False):
        self.settled = float(v("cash") if cash is None else cash)
        self.payables, self.receivables, self.reserves = [], [], {}
        self.allow_unsettled = allow_unsettled
        self.today = D.date(1900, 1, 1)
        self.funded_by_unsettled = {}  # position -> date the funding settles
        self.violations, self.log = [], []
        self.min_settled, self.min_available = self.settled, self.settled

    def advance(self, date):
        if date < self.today:
            raise ValueError("ledger is chronological")
        flows = sorted([(d, 0, a) for d, a in self.receivables if d <= date] +
                       [(d, 1, -a) for d, a in self.payables if d <= date])
        for _, _, amt in flows:  # receipts before payments on the same day
            self.settled += amt
            self.min_settled = min(self.min_settled, self.settled)
        self.receivables = [x for x in self.receivables if x[0] > date]
        self.payables = [x for x in self.payables if x[0] > date]
        self.today = date

    def committed(self):
        return sum(a for _, a in self.payables) + sum(self.reserves.values())

    def available(self):
        return self.settled - self.committed()

    def unsettled(self):
        return sum(a for _, a in self.receivables)

    def buy(self, date, pos, cost, kind="stock", funding_call=0.0):
        self.advance(date)
        need = cost + funding_call
        room = self.available() + (self.unsettled() if self.allow_unsettled else 0.0)
        if need > room + 1e-9:
            raise Rejected("insufficient settled cash for %s: need %.2f, have %.2f" % (pos, need, room))
        due = settle_date(date, kind)
        if need > self.available() + 1e-9:  # relies on unsettled proceeds
            fund = max(d for d, _ in self.receivables)
            self.funded_by_unsettled[pos] = fund
            due = max(due, fund)
        self.payables.append((due, cost))
        if funding_call:
            self.reserves[pos] = funding_call
        self.min_available = min(self.min_available, self.available())
        self.log.append((date, "buy", pos, round(cost, 2)))
        return due

    def pay_call(self, date, pos):
        """Subscription / exercise cash taken from the reservation."""
        self.advance(date)
        amt = self.reserves.pop(pos)
        self.settled -= amt
        self.min_settled = min(self.min_settled, self.settled)
        self.log.append((date, "call", pos, round(amt, 2)))

    def sell(self, date, pos, proceeds, extra_delay=0, exercise=False):
        """Sale, or delivery of shares against the strike when exercise=True."""
        self.advance(date)
        if pos in self.funded_by_unsettled and date < self.funded_by_unsettled[pos]:
            self.violations.append(("good_faith", pos, date))
        due = settle_date(date, "stock", extra_delay)
        self.receivables.append((due, proceeds))
        self.log.append((date, "exercise" if exercise else "sell", pos, round(proceeds, 2)))
        return due


class LossBudget:
    """Per calendar year: realised losses plus the worst case of every open position must fit both caps."""

    def __init__(self, cap_strategy=None, cap_total=None):
        self.cs = v("cap_strategy") if cap_strategy is None else cap_strategy
        self.ct = v("cap_annual") if cap_total is None else cap_total
        self.realised = {}  # (year, strategy) -> $
        self.open = {}      # pos -> (strategy, worst $)

    def remaining(self, year, strategy):
        rs = self.realised.get((year, strategy), 0.0)
        rt = sum(a for (y, _), a in self.realised.items() if y == year)
        os_ = sum(w for s, w in self.open.values() if s == strategy)
        ot = sum(w for _, w in self.open.values())
        return max(0.0, min(self.cs - rs - os_, self.ct - rt - ot))

    def open_position(self, year, pos, strategy, worst):
        if worst > self.remaining(year, strategy) + 1e-9:
            raise Rejected("loss cap: worst case %.2f > remaining %.2f" % (worst, self.remaining(year, strategy)))
        self.open[pos] = (strategy, worst)

    def close(self, year, pos, loss):
        strategy, _ = self.open.pop(pos)
        self.realised[(year, strategy)] = self.realised.get((year, strategy), 0.0) + max(0.0, loss)


def filled_lots(wanted, fill_fraction, min_lot=1):
    """Whole lots only; a fill below the minimum lot is a miss."""
    got = int(wanted * fill_fraction + 1e-9)
    return got if got >= min_lot else 0
