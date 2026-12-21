#!/usr/bin/env python3
"""TIMELINES.md: two complete forecast timelines (origin filing, all input filings, label filing) and one
exclusion, each filing re-verified against its EDGAR index page and original XBRL instance (audit_spot.check_row).
Selection is random (seed 20261221) among eligible, scored origins; no outcome value is printed (only revenue
levels of the label filing's own quarter are verified; Y itself is never shown)."""
import sys
sys.path.insert(0, "/home/user/wgs/acct/code")
import numpy as np
import pandas as pd
import audit_spot as S

ROOT = "/home/user/wgs"
DATA = f"{ROOT}/acct/data"


def url(cik, adsh):
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{adsh.replace('-', '')}/{adsh}-index.htm"


def money(x):
    return "NA" if pd.isna(x) else f"{x:,.0f}"


def fill_row(Q, adsh):
    return next(Q[Q["adsh"] == adsh].itertuples())


def table(Q, items):
    lines = ["| role | adsh | form | period end (panel) | filed (panel) | R (panel) | R (EDGAR instance) | O (panel) | O (EDGAR instance) | period/filed match EDGAR page | URL |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for role, adsh in items:
        r = fill_row(Q, adsh)
        c = S.check_row(r)
        pm = (c["period_panel"] == c["period_edgar"]) and (c["filed_panel"] == c["filed_edgar"])
        R_e = money(c.get("R_edgar", np.nan))
        O_e = money(c.get("O_edgar", np.nan))
        lines.append(f"| {role} | {adsh} | {r.form} | {c['period_panel']} | {c['filed_panel']} | {money(r.R)} | {R_e} | {money(r.O)} | {O_e} | "
                     f"{'yes' if pm else 'NO (edgar: ' + str(c['period_edgar']) + ', ' + str(c['filed_edgar']) + ')'} | {url(r.cik, adsh)} |")
    return "\n".join(lines)


def main():
    Q = pd.read_pickle(f"{DATA}/panel_full.pkl").reset_index(drop=True)
    O = pd.read_csv(f"{ROOT}/acct/origins.csv", dtype={"adsh": str})
    Lb = pd.read_csv(f"{ROOT}/acct/labels.csv", dtype={"adsh": str, "q2_adsh": str})
    rep = set(pd.read_csv(f"{ROOT}/acct/repaired_filings.csv")["adsh"])
    m = O.merge(Lb[["adsh", "label_status", "q2_adsh", "label_filed"]], on="adsh")
    ok = m[(m["input_status"] == "eligible") & (m["label_status"] == "scored")].copy()
    ok["uses_repair"] = ok[["adsh", "adsh_qm1", "adsh_qm2", "adsh_qm4", "adsh_qm5", "q2_adsh"]].apply(lambda r: any(x in rep for x in r), axis=1)
    rng = np.random.default_rng(20261221)
    a = ok[~ok["uses_repair"]].iloc[rng.integers(len(ok[~ok["uses_repair"]]))]
    b = ok[ok["uses_repair"]].iloc[rng.integers(len(ok[ok["uses_repair"]]))]
    ex = O[(O["input_status"] == "missing_qm4") & (O["hole_affected_lags"].fillna("").str.contains("qm4"))]
    e = ex.iloc[rng.integers(len(ex))]
    md = ["# Forecast timelines (audit)", "",
          "Each filing below was re-read from its EDGAR index page (Filing Date, Period of Report) and from its original XBRL instance "
          "(independent of FSDS; Q4 values for 10-Ks are annual minus the nine-month YTD of the original Q3 10-Q instance). "
          "Selection: random with seed 20261221 among eligible origins whose label is scored (timelines 1 and 2; timeline 2 restricted to "
          "origins that use at least one filing repaired from XBRL) and among exclusions caused by an unresolved hole (exclusion). "
          "The outcome Y is not shown; the label filing's own quarterly revenue is verified as an input to Y.", ""]
    for n, row in [(1, a), (2, b)]:
        o = fill_row(Q, row["adsh"])
        md += [f"## Timeline {n}: {o.name_ if hasattr(o, 'name_') else ''}cik {int(row['cik'])} {row['name']}, origin filing {row['adsh']}", "",
               f"* Origin filing (q): period {row['period']}, filed {row['filed']} -> forecast time T = {row['T']} (end of day, ET); "
               f"fiscal position {int(row['pos'])}; predicted end of q+1 {row['q1_end_predicted']} (T must not exceed it).",
               f"* Inputs (all filed on or before T): q-1 {row['filed_qm1']}, q-2 {row['filed_qm2']}, q-4 {row['filed_qm4']}, q-5 {row['filed_qm5']}.",
               f"* Label filing (q+2): {row['q2_adsh']}, filed {row['label_filed']} (after T, within 270 days, on or before 2018-12-31).",
               f"* Features computed from these inputs: g0 = 100[R(q)/R(q-4) - 1], g1 = 100[R(q-1)/R(q-5) - 1], size, m, dm (see origins.csv).", ""]
        items = [("origin q", row["adsh"]), ("q-1", row["adsh_qm1"]), ("q-2", row["adsh_qm2"]), ("q-4", row["adsh_qm4"]),
                 ("q-5", row["adsh_qm5"]), ("label q+2", row["q2_adsh"])]
        md += [table(Q, items), ""]
        md += ["Repaired filings (source=repair) in this timeline: " + (", ".join(a_ for _, a_ in items if a_ in rep) or "none"), ""]
    md += [f"## Exclusion: cik {int(e['cik'])} {e['name']}, origin filing {e['adsh']}", "",
           f"* Origin: period {e['period']}, filed {e['filed']}, T = {e['T']}.",
           f"* input_status = {e['input_status']}; all reasons: {e['input_reasons']}; hole-affected lags: {e['hole_affected_lags']}.",
           f"* The q-4 filing (period end about 350-380 days before {e['period']}) is not in the panel. The EDGAR full-index lists an original "
           "10-Q/10-K by this issuer in that interval that is absent from FSDS and has no XBRL instance (see repaired_filings.csv), so the "
           "origin is excluded rather than substituted with another quarter.", ""]
    hole = pd.read_csv(f"{ROOT}/acct/repaired_filings.csv")
    hh = hole[(hole["cik"] == e["cik"]) & (hole["status"] != "parsed")].copy()
    hh["d"] = (pd.to_datetime(hh["filed_index"]) - pd.Timestamp(e["period"])).dt.days
    hh = hh[(hh["d"] > -380 + 15) & (hh["d"] < -350 + 130)]
    md += ["| unresolved filing | form | filed | status | URL |", "|---|---|---|---|---|"]
    for r in hh.itertuples():
        md.append(f"| {r.adsh} | {r.form} | {r.filed_index} | {r.status} | {url(r.cik, r.adsh)} |")
    md.append("")
    open(f"{ROOT}/acct/TIMELINES.md", "w").write("\n".join(md))
    print("\n".join(md)[:3000])


if __name__ == "__main__":
    main()
