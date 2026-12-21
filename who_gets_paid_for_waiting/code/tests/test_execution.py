import datetime as D
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.dont_write_bytecode = True

import execution_costs as K  # noqa: E402
import execution_counts as C  # noqa: E402
from execution_ledger import Ledger, LossBudget, Rejected, add_bdays, filled_lots, is_bday, settle_date  # noqa: E402
from execution_params import P, v  # noqa: E402

d = D.date.fromisoformat


class Cash(unittest.TestCase):
    def test_cannot_overspend(self):
        led = Ledger(1000)
        led.buy(d("2025-06-02"), "a", 700)
        with self.assertRaises(Rejected):
            led.buy(d("2025-06-02"), "b", 400)
        led.advance(d("2025-06-30"))
        self.assertGreaterEqual(led.settled, 0)
        self.assertEqual(led.settled, 300)

    def test_funding_call_is_reserved_at_entry(self):
        led = Ledger(1000)
        led.buy(d("2025-06-02"), "r", 100, funding_call=900)
        with self.assertRaises(Rejected):
            led.buy(d("2025-06-03"), "x", 1)
        led.pay_call(d("2025-06-20"), "r")
        self.assertEqual(led.settled, 0)
        self.assertGreaterEqual(led.min_settled, 0)

    def test_historical_and_combined_runs_never_negative(self):
        import execution_run as R
        _, _, led = C.l2_funnel()
        self.assertGreaterEqual(led.min_settled, 0)
        self.assertGreaterEqual(led.min_available, -1e-9)
        for year in (2001, 2017, 2018):
            for model in ("completed", "strict"):
                _, _, _, led = R.combined(year, model)
                self.assertGreaterEqual(led.min_settled, -1e-9)
                self.assertGreaterEqual(led.min_available, -1e-9)
        _, _, led = R.turnover(d("2015-01-02"), 100)
        self.assertGreaterEqual(led.min_settled, -1e-9)
        self.assertEqual(led.violations, [])


class Settlement(unittest.TestCase):
    def test_eras(self):
        self.assertEqual(settle_date(d("2017-09-01")), d("2017-09-07"))  # T+3 over Labor Day
        self.assertEqual(settle_date(d("2017-09-05")), d("2017-09-07"))  # first T+2 day
        self.assertEqual(settle_date(d("2024-05-24")), d("2024-05-29"))  # T+2 over Memorial Day
        self.assertEqual(settle_date(d("2024-05-28")), d("2024-05-29"))  # first T+1 day
        self.assertEqual(settle_date(d("2016-06-10"), "option"), d("2016-06-13"))

    def test_holidays(self):
        self.assertFalse(is_bday(d("2025-04-18")))  # Good Friday
        self.assertFalse(is_bday(d("2001-09-12")))

    def test_proceeds_not_spendable_before_settlement(self):
        led = Ledger(1000)
        led.buy(d("2025-06-02"), "a", 1000)
        led.sell(d("2025-06-02"), "a", 1000, exercise=True)
        with self.assertRaises(Rejected):
            led.buy(d("2025-06-02"), "b", 1000)
        led.buy(d("2025-06-03"), "b", 1000)

    def test_delayed_settlement(self):
        led = Ledger(1000)
        led.buy(d("2025-06-02"), "a", 1000)
        led.sell(d("2025-06-02"), "a", 1000, extra_delay=3)
        with self.assertRaises(Rejected):
            led.buy(d("2025-06-04"), "b", 500)
        led.buy(d("2025-06-06"), "b", 500)

    def test_good_faith_violation_flagged(self):
        led = Ledger(1000, allow_unsettled=True)
        led.buy(d("2025-06-02"), "a", 1000)
        led.sell(d("2025-06-03"), "a", 1000)
        led.buy(d("2025-06-03"), "b", 1000)  # on unsettled proceeds
        led.sell(d("2025-06-03"), "b", 1000)
        self.assertEqual([x[0] for x in led.violations], ["good_faith"])

    def test_chronology(self):
        led = Ledger()
        led.advance(d("2025-06-05"))
        with self.assertRaises(ValueError):
            led.advance(d("2025-06-04"))


class Caps(unittest.TestCase):
    def test_strategy_and_total(self):
        b = LossBudget()
        b.open_position(2025, "a", "L1", 250)
        with self.assertRaises(Rejected):
            b.open_position(2025, "b", "L1", 1)
        b.open_position(2025, "c", "L2", 250)
        with self.assertRaises(Rejected):
            b.open_position(2025, "d", "L3", 1)

    def test_prior_losses_reduce_capacity_and_reset_yearly(self):
        b = LossBudget()
        b.open_position(2025, "a", "L1", 200)
        b.close(2025, "a", 200)
        self.assertEqual(b.remaining(2025, "L1"), 50)
        self.assertEqual(b.remaining(2025, "L2"), 250)
        self.assertEqual(b.remaining(2026, "L1"), 250)

    def test_package_states(self):
        rows = {r[0]: r for r in K.l1_loss_table()}
        self.assertLess(rows["complete package, exercise works"][1], 5)
        self.assertGreater(rows["only the stock fills"][1], v("cap_strategy"))
        self.assertLess(rows["only the put fills (buy put first)"][1], v("cap_strategy"))
        for _, mx, stress, _ in rows.values():
            self.assertLessEqual(stress, mx + 1e-9)

    def test_complete_package_payoff_floor(self):
        for end in (0, 5, 10, 14):
            self.assertGreaterEqual(K.package_pnl(10, 9, 0.95, 1.8, end), 100 * 0.05 - 1.8 - 1e-9)


class Counts(unittest.TestCase):
    def test_year_formula(self):
        self.assertEqual(C.years_to_1000(10), 100)
        self.assertEqual(C.years_to_1000(5000), 0.5)
        self.assertEqual(C.years_to_1000(2000), 0.5)
        self.assertEqual(C.years_to_1000(0), float("inf"))
        with self.assertRaises(ValueError):
            C.years_to_1000(-1)

    def test_denominator_keeps_missed_and_refused(self):
        sets, by_year, _ = C.l2_funnel()
        self.assertEqual(len(sets["raw"]), 138)
        self.assertEqual(sum(by_year["raw"].values()), 138)
        funded, refused, _ = C.run_l2_ledger(sets["eligible_cons"], v("l2_principal_strict"))
        self.assertEqual(len(funded) + len(refused), len(sets["eligible_cons"]))
        self.assertGreater(len(refused), 0)
        self.assertEqual(len(sets["raw"]), 138)
        self.assertEqual(filled_lots(1, 0.5), 0)

    def test_funnel_monotone_and_clusters_partition(self):
        sets, _, _ = C.l2_funnel()
        n = [len(sets[k]) for k in ("raw", "unique", "observable", "eligible_cons", "feasible_strict")]
        self.assertEqual(n, sorted(n, reverse=True))
        for gs in C.groupings(sets["unique"]).values():
            self.assertEqual(sum(map(len, gs)), len(sets["unique"]))

    def test_strike_limit(self):
        self.assertEqual(C.l1_max_strike(), 35)
        self.assertEqual(C.l1_lots(35), 1)
        self.assertEqual(C.l1_lots(35.01), 0)


class BreakEven(unittest.TestCase):
    def test_round_trip(self):
        dollars, rate = K.break_even(1000, 4.0, 2.0)
        self.assertAlmostEqual(dollars, 8.0)
        self.assertAlmostEqual(K.net_annual(rate, 37, 1000, 4.0, 2.0), 0.0)

    def test_hundred_dollars(self):
        r = K.required_rate(1000, 4.0, 2.0, 20)
        self.assertAlmostEqual(K.net_annual(r, 20, 1000, 4.0, 2.0), 100.0)

    def test_max_unknowns(self):
        fee = K.max_unknown_fee(0.02, 1000, 3.0, 2.0)
        self.assertAlmostEqual(K.break_even(1000, 3.0 + fee, 2.0)[1], 0.02)
        a = K.max_adverse_selection(0.02, 1000, 3.0, 2.0)
        self.assertAlmostEqual(K.break_even(1000, 3.0, 2.0 + a * 1000)[1], 0.02)

    def test_unknown_is_not_zero(self):
        with self.assertRaises(KeyError):
            v("fee_fidelity_rights")
        self.assertIsNone(K.l2_cost_items("Fidelity", 250)["rights exercise / reorganisation fee"])

    def test_verified_inputs_have_urls(self):
        for name, (_, tag, src) in P.items():
            self.assertIn(tag, ("verified", "assumption", "unknown"))
            if tag == "verified":
                self.assertIn("http", src, name)


if __name__ == "__main__":
    unittest.main()
