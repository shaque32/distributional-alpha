"""Wave R3: target-free power-gate designs for every Round 2 card test (spec v4 section 5.1).

Reads only predictor and baseline series from the store. No Stage A forward outcome and no Treasury return is read:
- Stage A spanning uses the card's core baseline terms built from macro series (their past values only).
- Stage B spanning drops the lagged excess-return term (reading pre-1984 returns would touch the untouched segment)
  and the GSW slope (curve data are market data of the Stage B target family); it uses the macro summary only.
- Credit spanning drops the lagged charge-off change (the charge-off series is not loaded before Gate 1).
Every dropped term is listed in the design's provenance. The code audit (audit/round2_R3_power_and_ingest.md) found
that these simplifications move power in both directions by small amounts; none moves any Round 2 test near the gate.
Business days ignore federal holidays. Records under round2/power/ embed the design actually simulated; the date rule
was corrected after the R3 runs (audit finding 2; effect on power below 0.01 in the audit's re-run).

Writes round2/designs/<card>__<stage>.json. Not a trial (ruling R1-1 applies: no target is read).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.conductor.common import ROOT

OUT = ROOT / "round2/designs"
CYCLES = ROOT / "round2/policy_cycles_r2.yaml"
FIRST_TEST_MONTHLY = 120   # director rule (R3): ten years of training origins, as on the credit cards (40 quarters)


def _series(store: pd.DataFrame, sid: str) -> pd.DataFrame:
    x = store[store.series_id == sid][["obs_date", "available_at", "value"]].copy()
    if x.empty:
        raise KeyError(sid)
    x["obs_date"] = pd.to_datetime(x["obs_date"])
    at = pd.to_datetime(x["available_at"])
    x["available_at"] = (at.dt.tz_localize(None) if at.dt.tz is not None else at).astype("datetime64[ns]")
    x = x.sort_values(["obs_date", "available_at"]).drop_duplicates("obs_date", keep="last")
    return x.reset_index(drop=True)


class AsOf:
    """Value of a transformation of a series at decision dates, using the latest reference month available."""

    def __init__(self, store: pd.DataFrame):
        self.store = store
        self.cache: dict = {}

    def ref(self, sid: str) -> pd.DataFrame:
        if sid not in self.cache:
            self.cache[sid] = _series(self.store, sid)
        return self.cache[sid]

    def latest_ref(self, sids: list[str], dates: pd.DatetimeIndex) -> pd.Series:
        """Latest reference month available for every input (the minimum across inputs) at each date."""
        out = None
        for s in sids:
            x = self.ref(s).sort_values("available_at")
            x["cum"] = x["obs_date"].cummax()
            m = pd.merge_asof(pd.DataFrame({"d": pd.DatetimeIndex(dates).astype("datetime64[ns]")}), x[["available_at", "cum"]].rename(columns={"available_at": "d"}),
                              on="d", direction="backward")["cum"]
            out = m if out is None else pd.concat([out, m], axis=1).min(axis=1)
        return pd.Series(out.values, index=dates)


def ln(s: pd.Series) -> pd.Series:
    return np.log(s.astype(float))


def monthly(av: AsOf, sid: str) -> pd.Series:
    x = av.ref(sid)
    return pd.Series(x["value"].astype(float).values, index=x["obs_date"].dt.to_period("M"))


def g(av, sid, k=12):
    s = monthly(av, sid)
    return 100 * (ln(s) - ln(s.shift(k, freq="M"))).dropna()


def bill(av, emp, ahe):
    return monthly(av, emp) * monthly(av, ahe)


def gb(av, emp, ahe, k=12):
    b = bill(av, emp, ahe).dropna()
    return 100 * (ln(b) - ln(b.shift(k, freq="M"))).dropna()


def at_dates(values: pd.Series, refs: pd.Series) -> pd.Series:
    """values indexed by monthly Period; refs = reference month (Timestamp) usable at each date."""
    p = refs.dt.to_period("M") if hasattr(refs, "dt") else pd.PeriodIndex(refs, freq="M")
    return pd.Series(values.reindex(p).values, index=refs.index)


# ----------------------------------------------------------------------------------------------------------------
# card definitions: predictor (monthly by reference month), input series for the as-of rule, core non-target terms
# ----------------------------------------------------------------------------------------------------------------
def card_defs(av: AsOf) -> dict:
    PRIV_A, LH_A, RT_A = "CES_PRIVATE_PNS_AHE_SA", "CES_LH_PNS_AHE_SA", "CES_RETAIL_PNS_AHE_SA"
    PRIV_E, LH_E, RT_E = "CES_PRIVATE_PNS_EMP_SA", "CES_LH_PNS_EMP_SA", "CES_RETAIL_PNS_EMP_SA"
    RENT, CORE, ALL, FOOD, ENER = ("CPI_U_NSA_RENT_PRIMARY_R2", "CPI_U_NSA_CORE_R2", "CPI_U_NSA_ALL_R2",
                                    "CPI_U_NSA_FOOD_HOME", "CPI_U_NSA_ENERGY")
    UR, NFP = "CPS_UNEMPLOYMENT_RATE_SA_R2", "CES_TOTAL_NONFARM_SA"
    ur = monthly(av, UR)
    d12u = (ur - ur.shift(12, freq="M")).dropna()
    d3u = (ur - ur.shift(3, freq="M")).dropna()
    d3u_l = d3u.shift(3, freq="M").dropna()
    ugap = (ur - ur.shift(1, freq="M").rolling(60).mean()).dropna()
    core = monthly(av, CORE)
    # one-sided seasonal rule of the rates cards is not reproduced here; three-month annualised log change of NSA
    # core (seasonality raises persistence noise only; spanning against the predictor is barely affected)
    pi3 = 400 * (ln(core) - ln(core.shift(3, freq="M"))).dropna()
    pi3_l = pi3.shift(3, freq="M").dropna()
    core12 = g(av, CORE)
    rent12 = g(av, RENT)
    d3rent12 = (rent12 - rent12.shift(3, freq="M")).dropna()
    catch = (g(av, ALL) - rent12).dropna()
    gpriv = g(av, PRIV_A)
    # credit-01 fixed 1984 weights
    e84 = {s: monthly(av, s)[[p for p in monthly(av, s).index if p.year == 1984]].mean() for s in (LH_E, RT_E)}
    wlh = e84[LH_E] / (e84[LH_E] + e84[RT_E])
    real_pay = (gpriv - g(av, ALL)).dropna()
    # fiscal-01 vacancy (quarterly)
    v = av.ref("HVS_RENTAL_VACANCY_US").copy()
    v["q"] = v["obs_date"].dt.to_period("Q")
    vq = pd.Series(v["value"].astype(float).values, index=v["q"])
    tight_q = (vq.shift(1).rolling(20).mean() - vq).dropna()
    return {
        "R2-rates-01": dict(pred=(gpriv - g(av, LH_A)).dropna(), inputs=[PRIV_A, LH_A],
                            stage_a=dict(terms={"lag_target": pi3, "second_lag": pi3_l, "core12": core12}, inputs=[CORE]),
                            stage_b=dict(terms={"macro_core12": core12}, inputs=[CORE],
                                         dropped=["lagged 1-month excess return (Treasury returns: untouched segment)",
                                                  "GSW 2y minus 3m slope (Stage B market data)"])),
        "R2-rates-02": dict(pred=(gpriv.shift(1, freq="M").rolling(60).mean() - gpriv).dropna(), inputs=[PRIV_A],
                            stage_a=dict(terms={"lag_target": pi3, "second_lag": pi3_l, "core12": core12}, inputs=[CORE]),
                            stage_b=dict(terms={"macro_core12": core12}, inputs=[CORE],
                                         dropped=["lagged 1-month excess return", "GSW slope"])),
        "R2-rates-03": dict(pred=(2 * (gb(av, PRIV_E, PRIV_A, 6) - gb(av, LH_E, LH_A, 6))).dropna(),
                            inputs=[PRIV_A, LH_A, PRIV_E, LH_E],
                            stage_a=dict(terms={"lag_target": d3u, "second_lag": d3u_l, "ugap": ugap}, inputs=[UR]),
                            stage_b=dict(terms={"macro_d12u": d12u}, inputs=[UR],
                                         dropped=["lagged 1-month excess return", "GSW slope"])),
        "R2-rates-04": dict(pred=(rent12 - gpriv).dropna(), inputs=[RENT, PRIV_A],
                            stage_a=dict(terms={"lag_target": d3u, "second_lag": d3u_l, "ugap": ugap}, inputs=[UR])),
        "R2-fiscal_inflation-01": dict(pred=tight_q, quarterly_pred=True, inputs=["HVS_RENTAL_VACANCY_US"],
                                       stage_a=dict(terms={"lag_target": d3rent12, "catch_up_gap": catch, "d12u": d12u},
                                                    inputs=[RENT, ALL, UR]),
                                       stage_b=dict(terms={"macro_d3rent12": d3rent12}, inputs=[RENT],
                                                    dropped=["lagged 3-month excess return", "GSW 2y minus 3m slope"])),
        "R2-fiscal_inflation-03": dict(pred=(0.5 * rent12 + 0.5 * g(av, FOOD) - core12).dropna(), inputs=[RENT, FOOD, CORE],
                                       stage_a=dict(terms={"lag_target": d3u, "energy_rel": (g(av, ENER) - g(av, ALL)).dropna(),
                                                           "payroll_g12": g(av, NFP)}, inputs=[UR, ENER, ALL, NFP])),
        "R2-fiscal_inflation-04": dict(pred=(gb(av, LH_E, LH_A) - gb(av, PRIV_E, PRIV_A)).dropna(),
                                       inputs=[LH_E, LH_A, PRIV_E, PRIV_A],
                                       stage_a=dict(terms={"lag_target": d3rent12, "catch_up_gap": catch, "d12u": d12u},
                                                    inputs=[RENT, ALL, UR])),
        "R2-credit-01": dict(pred=(rent12 - (wlh * g(av, LH_A) + (1 - wlh) * g(av, RT_A))).dropna(),
                             inputs=[RENT, LH_A, RT_A], quarterly_dates=True,
                             stage_a=dict(terms={"d12u": d12u, "real_pay": real_pay}, inputs=[UR, PRIV_A, ALL],
                                          dropped=["lagged one-quarter charge-off change (series not loaded before Gate 1)"])),
        "R2-credit-02": dict(pred=(100 * (ln(bill(av, LH_E, LH_A) + bill(av, RT_E, RT_A))
                                          - ln((bill(av, LH_E, LH_A) + bill(av, RT_E, RT_A)).shift(12, freq="M"))) - rent12).dropna(),
                             inputs=[LH_E, LH_A, RT_E, RT_A, RENT], quarterly_dates=True,
                             stage_a=dict(terms={"d12u": d12u, "real_pay": real_pay}, inputs=[UR, PRIV_A, ALL],
                                          dropped=["lagged one-quarter charge-off change"])),
    }


def decision_dates(card: dict) -> pd.DatetimeIndex:
    dd = card["decision_dates"]
    start, end = pd.Period(dd["sample_start"], "M"), pd.Period(dd["sample_end"], "M")
    months = pd.period_range(start, end, freq="M")
    if str(dd["frequency"]).startswith("quarterly"):
        months = [m for m in months if m.month in (3, 6, 9, 12)]
        return pd.DatetimeIndex([pd.Timestamp(m.year, m.month, 20) + pd.offsets.BDay(0) for m in months])
    if "Second business day" in str(dd["rule"]):
        return pd.DatetimeIndex([pd.offsets.BDay().rollforward(pd.Timestamp(m.year, m.month, 1)) + pd.offsets.BDay(1)
                                 for m in months])
    return pd.DatetimeIndex([pd.offsets.BMonthEnd().rollback(m.to_timestamp(how="end").normalize()) for m in months])


def ar1(x: np.ndarray) -> float:
    x = x[~np.isnan(x)]
    return float(np.corrcoef(x[:-1], x[1:])[0, 1])


def r2(y, X) -> float:
    X = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b
    return float(1 - e.var() / y.var())


def segments(dates: pd.DatetimeIndex, spans: list[tuple[str, str]]) -> list[tuple[int, int]]:
    out = []
    for a, b in spans:
        a, b = pd.Timestamp(a), pd.Timestamp(b) + pd.offsets.MonthEnd(0)
        idx = np.where((dates >= a) & (dates <= b))[0]
        if len(idx):
            out.append((int(idx[0]), int(idx[-1]) + 1))
    return out


def build(card_id: str, stage: str, card: dict, d: dict, av: AsOf) -> dict:
    dates = decision_dates(card)
    st = card[stage]
    quarterly = str(card["decision_dates"]["frequency"]).startswith("quarterly")
    h_months = int(st["horizon_months"])
    h = 1 if quarterly else h_months
    if d.get("quarterly_pred"):
        x = av.ref(d["inputs"][0]).copy()
        x["q"] = x["obs_date"].dt.to_period("Q")
        xs = x.sort_values("available_at")
        m = pd.merge_asof(pd.DataFrame({"d": pd.DatetimeIndex(dates).astype("datetime64[ns]")}), xs[["available_at", "q"]].rename(columns={"available_at": "d"}),
                          on="d", direction="backward")["q"]
        pred = pd.Series(d["pred"].reindex(pd.PeriodIndex(m, freq="Q")).values, index=dates)
    else:
        pred = at_dates(d["pred"], av.latest_ref(d["inputs"], dates))
    terms = {}
    for k, v in st_terms(d, stage).items():
        terms[k] = at_dates(v, av.latest_ref(d[stage]["inputs"], dates))
    df = pd.concat([pred.rename("x")] + [t.rename(k) for k, t in terms.items()], axis=1)
    n_missing_pred = int(df["x"].isna().sum())
    df = df.dropna()
    span_r2 = r2(df["x"].values, df[list(terms)].values) if terms else 0.0
    measured = span_r2
    rule = str(card["predictor"].get("residualisation_rule", "none")).strip().lower()
    if span_r2 > 0.5 and not rule.startswith("none"):
        span_r2 = 0.0      # the card's registered residualisation rule makes the predictor orthogonal to the baseline
    b_ar1 = float(np.mean([ar1(df[k].values) for k in terms])) if terms else 0.9
    N = len(dates)
    first_test = 40 if quarterly else FIRST_TEST_MONTHLY
    cyc = yaml.safe_load(CYCLES.read_text())["cycles"]
    cycles = segments(dates, [(c["start"], c["end"]) for c in cyc])
    names = [c["name"] for c in cyc if segments(dates, [(c["start"], c["end"])])]
    # LOCO only over cycles that touch the scored span
    keep = [(c, n) for c, n in zip(cycles, names) if c[1] > first_test]
    subs = segments(dates, [tuple(s) for s in card["subperiods"]])
    design = dict(n_origins=N, first_test=first_test, horizon=h, predictor_ar1=round(ar1(df["x"].values), 4),
                  nonoverlap_step=h, n_baseline=3, baseline_ar1=round(min(max(b_ar1, -0.99), 0.99), 4),
                  baseline_r2=round(min(max(span_r2, 0.0), 0.95), 4), cycles=[list(c) for c, _ in keep],
                  cycle_names=[n for _, n in keep], subperiods=[list(s) for s in subs],
                  subperiod_names=[f"{a}..{b}" for a, b in card["subperiods"]], family_size=5)
    return {"card_id": card_id, "test_id": f"{card_id}:{stage}", "plausible_oos_r2": st["plausible_oos_r2"],
            "plausible_justification": str(st.get("plausible_justification", ""))[:600],
            "design": design,
            "provenance": {"builder": "src/round2/designs.py", "reads_targets": False,
                           "decision_dates": f"{dates[0].date()}..{dates[-1].date()} ({'quarterly' if quarterly else 'monthly'})",
                           "horizon_months": h_months, "first_test_rule": "40 quarters" if quarterly else "120 months",
                           "predictor_dates_missing": n_missing_pred, "spanning_terms_used": list(terms),
                           "spanning_terms_dropped": d[stage].get("dropped", []),
                           "spanning_obs": int(len(df)), "measured_core_spanning_r2": round(measured, 4), "full_baseline_clause": "not simulated (n_full_extra=0), "
                           "which favours passing", "innov_corr": "0 (Stambaugh correlation needs the target)"}}


def st_terms(d, stage):
    return d[stage]["terms"]


def main() -> int:
    from src.ingestion.common import read_store
    av = AsOf(read_store())
    defs = card_defs(av)
    OUT.mkdir(parents=True, exist_ok=True)
    summary = []
    for cid, d in defs.items():
        card = yaml.safe_load((ROOT / f"round2/cards/{cid}.yaml").read_text())
        for stage in ("stage_a", "stage_b"):
            if (OUT / f"{cid}__{stage}.json").exists() and (ROOT / "round2/power" / cid).exists():
                continue   # a design already simulated is never overwritten (its record embeds it)
            if stage not in d or not card.get(stage):
                continue
            rec = build(cid, stage, card, d, av)
            (OUT / f"{cid}__{stage}.json").write_text(json.dumps(rec, indent=1, default=float))
            ds = rec["design"]
            summary.append((cid, stage, ds["n_origins"], ds["horizon"], ds["predictor_ar1"], ds["baseline_r2"],
                            len(ds["cycles"]), rec["provenance"]["predictor_dates_missing"]))
    for s in summary:
        print(*s, sep="\t")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
