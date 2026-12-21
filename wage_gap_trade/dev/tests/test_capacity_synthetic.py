import datetime as dt

from wgtdev import cal, capacity_real as cr, config, loaders, pipeline, split, synth
from wgtdev.guard import AccessGuard


def test_capacity_closed_forms_on_real_calendar():
    s = split.build_split()
    a, b = cr.window_idx(dt.date.fromisoformat(s["dev"]["first_session"]), dt.date.fromisoformat(s["dev"]["last_session"]))
    U = b - a + 1
    assert U == s["dev"]["sessions"] == 1762
    sel, _ = cr.solve(cr.intervals(a, b, config.N_SLOTS), config.N_SLOTS)
    assert len(sel) == config.N_SLOTS * ((U - 1) // config.HOLD)
    assert all(cal.session_dates()[x[3]] <= dt.date(2019, 3, 28) for x in sel)
    # bunching: seasons shorter than the hold allow at most one position per slot per season
    allowed = cr.season_filter(10, 14)
    n = len(cr.solve(cr.intervals(a, b, config.N_SLOTS, allowed=allowed), config.N_SLOTS)[0])
    assert n <= config.N_SLOTS * 4 * 8


def test_synthetic_e2e_small_plant_vs_null():
    s = split.load()
    rows, _ = loaders.load_wage_dev(AccessGuard(s))
    res = {}
    for beta in (0.06, 0.0):
        ev, cl, rate, counts = synth.make_panel(rows, s, beta_sg=beta, n_industries=30, issuers_per_ind=6, seed=7)
        assert (ev.exit_date < dt.date(2019, 3, 29)).all() and (ev.synthetic == "SYNTHETIC").all()
        o = pipeline.run(ev, cl, rate, s, modes=("notional",))
        res[beta] = o
        m = o["notional"]["metrics"]
        assert abs(m["reconciliation"]["reconciliation_residual_usd"]) < 1e-6
    assert res[0.06]["summary"]["coef_SG_C_mean"] > 0.02
    assert res[0.06]["summary"]["forecast_B_vs_C"]["t_dmse_cluster_month"] > 2
    assert abs(res[0.0]["summary"]["coef_SG_C_mean"]) < 0.01
    assert res[0.0]["summary"]["forecast_B_vs_C"]["t_dmse_cluster_month"] < 2
