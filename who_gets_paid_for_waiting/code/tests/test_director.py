import datetime as D, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import director_count as C
def e(c, f, d, k="proxy", n="X"): return dict(cik=c, name=n, filed=D.date.fromisoformat(f), deadline=D.date.fromisoformat(d), kind=k)
class T(unittest.TestCase):
    def test_years(self): self.assertEqual((C.years(5000), C.years(10), C.years(0)), (0.5, 100, float("inf")))
    def test_refiled_proxy_is_one_bet(self): self.assertEqual(len(C.events([e("1", "2015-01-01", "2015-02-01"), e("1", "2015-01-20", "2015-02-01")])), 1)
    def test_later_deadline_is_new(self): self.assertEqual(len(C.events([e("1", "2015-01-01", "2015-02-01"), e("1", "2015-06-01", "2015-07-01")])), 2)
    def test_serial_blocks_overlap(self): self.assertEqual(C.serial([e("1", "2015-01-01", "2015-02-01"), e("2", "2015-01-01", "2015-02-05"), e("3", "2015-03-01", "2015-04-01")]), 2)
    def test_fee_hurdle(self): self.assertAlmostEqual(C.breakeven(3500, 100, 5, opp=0, spread=0), 150 / 3500)
    def test_target_adds_100_over_A(self): self.assertAlmostEqual(C.breakeven(250, 0, 4, 100) - C.breakeven(250, 0, 4), 0.1)
    def test_seal(self): self.assertTrue(all(r["filed"] < D.date(2019, 3, 29) for r in C.load()))
if __name__ == "__main__": unittest.main()
