#!/usr/bin/env python3
"""Fiscal calendars (52/53-week issuers, 14-week quarters), transition forms, FYE changes, revenue-tag switches and
exit evidence for the 807 candidates. Reads data/panel_full.pkl, the EDGAR index and FSDS sub.txt (forms only).
Writes acct/fiscal_calendars.csv and acct/CALENDAR_LOG.md."""
import sys
sys.path.insert(0, "/home/user/wgs/acct/code_reused"); sys.path.insert(0, "/home/user/wgs/acct/code")
import numpy as np
import pandas as pd
import index_lib

ROOT = "/home/user/wgs"
EXIT_FORMS = {"15-12B", "15-12G", "15-15D", "15F-12B", "15F-12G", "25", "25-NSE", "26"}
DEAL_FORMS = {"S-4", "S-4/A", "425", "DEFM14A", "PREM14A", "SC TO-T", "SC TO-T/A", "SC 14D9", "SC 14D9/A", "SC TO-C", "DEFM14C", "SC 13E3"}
ASC606 = {"RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax"}


def month_end(d):
    return d.dt.is_month_end


def main():
    P = pd.read_pickle(f"{ROOT}/acct/data/panel_full.pkl")
    idx = index_lib.load_all()
    cands = set(P["cik"].unique())
    ix = idx[idx["cik"].astype("int64").isin(cands)].copy()
    ix["cik"] = ix["cik"].astype("int64")
    rows = []
    for cik, g in P.sort_values("period_dt").groupby("cik"):
        e = ix[ix["cik"] == cik]
        per = g["period_dt"]
        wd = per.dt.weekday
        wd_share = wd.value_counts(normalize=True).iloc[0]
        me_share = month_end(per).mean()
        k = g[g["form"] == "10-K"].sort_values("period_dt")
        kmon = k["period_dt"].dt.month.tolist()
        # FYE change: consecutive 10-K period-end month differs by 2+ months (circular), tolerant to 52/53 week drift
        chg = []
        for (d0, m0), (d1, m1) in zip(zip(k["period_dt"], kmon), list(zip(k["period_dt"], kmon))[1:]):
            dm = min((m1 - m0) % 12, (m0 - m1) % 12)
            if dm >= 2 and 300 <= (d1 - d0).days <= 430:
                chg.append(str(d1.date()))
        flag_5253 = bool(len(per) >= 6 and wd_share >= 0.8 and me_share < 0.6)
        raw = g["qlen_raw"]
        tags = g.sort_values("period_dt")["rev_tag"].dropna().tolist()
        dates = g.sort_values("period_dt").loc[g["rev_tag"].notna(), "period_dt"].tolist()
        sw = [(str(dates[i].date()), tags[i - 1], tags[i]) for i in range(1, len(tags)) if tags[i] != tags[i - 1]]
        asc = [s for s in sw if s[2] in ASC606 and s[1] not in ASC606]
        trans = e[e["form"].isin(["10-KT", "10-QT", "10-KT/A", "10-QT/A"])]
        lastper = e[e["form"].isin(["10-Q", "10-K", "10-KT", "10-QT"])]["filed"].max()
        post = e[(e["filed"] > lastper)] if pd.notna(lastper) else e.iloc[0:0]
        ex = post[post["form"].isin(EXIT_FORMS)]
        deal = e[e["form"].isin(DEAL_FORMS)]
        deal_post = deal[deal["filed"] >= (lastper - pd.Timedelta(days=200))] if pd.notna(lastper) else deal.iloc[0:0]
        rows.append(dict(
            cik=cik, name=g["name"].iloc[-1], n_rows=len(g), first_period=str(per.min().date()), last_period=str(per.max().date()),
            weekday_mode_share=round(float(wd_share), 3), month_end_share=round(float(me_share), 3),
            flag_52_53_week=flag_5253, n_quarters_14wk=int(raw.between(96, 100).sum()),
            n_quarters_long_gt98=int((raw > 98).sum()), n_quarters_short_lt84=int((raw < 84).sum()),
            n_quarters_len_unknown=int(g["qlen"].isna().sum()),
            fye_change_dates=";".join(chg), n_10KT_10QT=len(trans),
            transition_forms=";".join(f"{r.form}@{r.filed.date()}" for r in trans.itertuples()),
            rev_tag_switches=len(sw), first_switch=";".join(f"{a}:{b}->{c}" for a, b, c in sw[:3]),
            switch_to_asc606=";".join(a for a, _, _ in asc),
            last_periodic_filed=str(lastper.date()) if pd.notna(lastper) else "",
            exit_forms_after_last_periodic=";".join(sorted(set(ex["form"]))), first_exit_form_date=str(ex["filed"].min().date()) if len(ex) else "",
            deal_forms_near_end=";".join(sorted(set(deal_post["form"]))),
            last_periodic_before_2018q4=bool(pd.notna(lastper) and lastper < pd.Timestamp("2018-10-01")),
        ))
    C = pd.DataFrame(rows)
    C.to_csv(f"{ROOT}/acct/fiscal_calendars.csv", index=False)
    n = len(C)
    md = ["# Fiscal calendar log (candidates, from panel + EDGAR full-index form types; observations only)", "",
          f"Issuers with panel rows: {n}", "",
          f"* 52/53-week pattern flagged (period-end weekday constant in >= 80% of rows and < 60% month-end): {int(C.flag_52_53_week.sum())}",
          f"* issuers with at least one quarter of 96-100 days (14-week): {int((C.n_quarters_14wk > 0).sum())} (quarters: {int(C.n_quarters_14wk.sum())})",
          f"* issuers with a quarter > 98 days (incl. 16-week first quarters): {int((C.n_quarters_long_gt98 > 0).sum())} (quarters: {int(C.n_quarters_long_gt98.sum())})",
          f"* issuers with a quarter < 84 days: {int((C.n_quarters_short_lt84 > 0).sum())} (quarters: {int(C.n_quarters_short_lt84.sum())})",
          f"* issuers with a fiscal-year-end change (10-K period-end month moves by >= 2 months): {int((C.fye_change_dates != '').sum())}",
          f"* issuers with 10-KT/10-QT filings in the index: {int((C.n_10KT_10QT > 0).sum())} ({int(C.n_10KT_10QT.sum())} forms)",
          f"* issuers whose chosen revenue tag changed at least once: {int((C.rev_tag_switches > 0).sum())}; "
          f"of which switched to an ASC 606 tag: {int((C.switch_to_asc606 != '').sum())}",
          f"* issuers whose last periodic filing (10-Q/10-K/10-KT/10-QT in the index) is before 2018-10-01: {int(C.last_periodic_before_2018q4.sum())}",
          f"* of those, with a Form 15/25 style exit form after the last periodic filing: {int(((C.exit_forms_after_last_periodic != '') & C.last_periodic_before_2018q4).sum())}",
          f"* of those, with merger/tender-type forms (S-4, 425, DEFM14A, SC TO-T, SC 14D9...) in the last 200 days of filing activity: "
          f"{int(((C.deal_forms_near_end != '') & C.last_periodic_before_2018q4).sum())}",
          "", "Form types are observations from the index; whether an issuer was acquired, delisted or failed is not inferred.",
          "Full per-issuer detail: fiscal_calendars.csv.", ""]
    for title, sel in [("52/53-week issuers (cik)", C[C.flag_52_53_week]), ("Issuers with fiscal-year-end changes", C[C.fye_change_dates != ""]),
                       ("Issuers with transition forms", C[C.n_10KT_10QT > 0])]:
        md.append(f"## {title}: {len(sel)}")
        md.append(", ".join(f"{r.cik}" + (f" [{r.fye_change_dates}]" if title.startswith("Issuers with fiscal") else (f" [{r.transition_forms}]" if title.endswith("forms") else "")) for r in sel.itertuples()) or "none")
        md.append("")
    open(f"{ROOT}/acct/CALENDAR_LOG.md", "w").write("\n".join(md))
    print("\n".join(md[:18]))


if __name__ == "__main__":
    main()
