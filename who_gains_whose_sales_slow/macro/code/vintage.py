"""Build release-by-release (vintage) D for the nonfinancial corporate sector from macro/release_rows.csv.

Outputs: macro/vintage_D.csv, macro/revisions.csv, macro/episodes.csv, macro/descriptive_summary.csv,
         macro/RELEASE_CHRONOLOGY.md (generated table part)
Run from /home/user/wgs:  python3 -I macro/code/vintage.py   (after parse.py). No network access.
"""
import csv, math, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "macro"
COLS = ["output_per_hour", "output", "employee_hours", "hourly_comp", "real_hourly_comp",
        "ulc", "unit_nonlabor_costs", "total_unit_cost", "unit_profits", "deflator"]
WINDOW = ("2012-04-01", "2018-03-31")   # calendar dates of forecast time T (PROTOCOL section 3)

# Release-specific dispositions established by reading the release text (see REPORT.md / RELEASE_CHRONOLOGY.md).
DISPOSITION = {
    "2012-12-05": dict(values_public_from="2012-12-17", usable=True,
                       note="Archive copy (htm and pdf) is the version reissued 2012-12-17 to correct nonfinancial "
                            "corporate data (2009Q1-2012Q1 levels; percent changes through 2012Q2; YoY rows marked "
                            "'c'). The values public 2012-12-05..2012-12-16 are not recoverable: T in that span is "
                            "not input-eligible; from 2012-12-17 these reissued values apply."),
    "2017-02-02": dict(values_public_from="2017-02-02", usable=True,
                       note="Archive copy (htm and pdf) is the version reissued 2017-02-08; BLS notice says only 2015 "
                            "annual-average nonfinancial corporate data (table 6, appendix table 1) were corrected. "
                            "Quarterly YoY rows used as of 2017-02-02 on the strength of that notice (strict "
                            "alternative: treat as public from 2017-02-08)."),
    "2013-08-16": dict(values_public_from="", usable=False,
                       note="Release published no nonfinancial corporate sector table ('Nonfinancial Corporate Sector "
                            "Data Not Available', BEA source-data corrections of 2013-08-15); next NFC data in "
                            "2013-09-05 release. T from 2013-08-16 to 2013-09-04 is not input-eligible (no "
                            "substitution of the previous release)."),
}


def lg(x):
    return 100.0 * math.log(1.0 + x / 100.0)


def fmt(x, n=6):
    return "" if x is None else f"{x:.{n}f}"


def main():
    rel = list(csv.DictReader(open(OUT / "release_list.csv")))
    checks = {r["release_date"]: r for r in csv.DictReader(open(OUT / "table_check_log.csv"))}
    rows = collections.defaultdict(list)
    for r in csv.DictReader(open(OUT / "release_rows.csv")):
        rows[r["release_date"]].append(r)

    # ---- revisions: every value change between consecutive releases that both print a reference quarter
    history = collections.defaultdict(list)   # (refq) -> [(release_date, row)]
    for d in sorted(rows):
        for r in rows[d]:
            history[r["reference_quarter"]].append((d, r))
    revs = []
    for q in sorted(history):
        h = history[q]
        for (d0, r0), (d1, r1) in zip(h, h[1:]):
            for c in COLS:
                if r0[c] != r1[c]:
                    revs.append(dict(reference_quarter=q, column=c, old_release=d0, old_value=r0[c],
                                     new_release=d1, new_value=r1[c], new_flag=r1[c + "_flag"],
                                     old_row_text=r0["row_text"], new_row_text=r1["row_text"]))
    with open(OUT / "revisions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(revs[0].keys())); w.writeheader(); w.writerows(revs)
    # unflagged changes (value changed but new value carries no r/c flag) as a consistency diagnostic
    unflagged = [x for x in revs if not x["new_flag"]]

    # ---- vintage rows
    seen_quarters = set()
    prev_top_value = {}   # refq -> (release, unit_profits, ulc) from the most recent earlier release printing it
    out = []
    for r in rel:
        d = r["release_date"]
        chk = checks[d]
        disp = DISPOSITION.get(d, {})
        v = dict(release_date=d, release_url=r["htm_url"], title=r["title"], table_number=chk["table_number"],
                 header_variant=chk["header_variant"], table_footer_date=chk["footer_date"],
                 values_public_from=disp.get("values_public_from", d), usable=disp.get("usable", True),
                 note=disp.get("note", ""), sha256=chk["sha256"])
        rs = rows.get(d, [])
        structural_ok = chk["table_found"] == "True" and chk["heading_ok"] == "True" and chk["header_ok"] == "True" \
            and chk["yoy_section_found"] == "True" and not chk["bad_tokens"] and chk["table_number"] == "6"
        if not rs or not structural_ok:
            v["usable"] = False
            v["note"] = v["note"] or ("table checks failed: " + chk["problems"])
            out.append(v)
            continue
        top = max(rs, key=lambda x: x["reference_quarter"])
        pos = int(top["row_position"])
        layout_top = 1 if not chk["header_variant"].startswith("C_") else len(rs)
        v["latest_reference_quarter"] = top["reference_quarter"]
        v["latest_row_position"] = pos
        v["latest_is_layout_top_row"] = pos == layout_top
        vals = {c: float(top[c]) for c in COLS}
        if any(top[c] == "" for c in COLS):
            v["usable"] = False
            v["note"] += " missing value in latest row"
        p, w_ = vals["unit_profits"] / 100.0, vals["ulc"] / 100.0
        v["p"] = fmt(p); v["w"] = fmt(w_)
        v["D"] = fmt(100.0 * (math.log(1 + p) - math.log(1 + w_)))
        v["ln_output_per_hour"] = fmt(lg(vals["output_per_hour"]))
        v["ln_employee_hours"] = fmt(lg(vals["employee_hours"]))
        v["ln_real_hourly_comp"] = fmt(lg(vals["real_hourly_comp"]))
        v["ln_deflator"] = fmt(lg(vals["deflator"]))
        v["labor_share_growth"] = fmt((1 + w_) / (1 + vals["deflator"] / 100.0) - 1)
        for c in COLS:
            v["pct_" + c] = top[c]
        v["row_revised_flags"] = "".join(sorted({top[c + "_flag"] for c in COLS if top[c + "_flag"]}))
        q = top["reference_quarter"]
        v["print_status"] = "revision" if q in seen_quarters else "first_print"
        if q in prev_top_value:
            pd_, pup, pulc = prev_top_value[q]
            v["prev_release_same_quarter"] = pd_
            v["prev_unit_profits"] = pup
            v["prev_ulc"] = pulc
            v["p_or_w_changed_vs_prev"] = (pup != top["unit_profits"]) or (pulc != top["ulc"])
        v["row_text"] = top["row_text"]
        out.append(v)
        for x in rs:
            seen_quarters.add(x["reference_quarter"])
            prev_top_value[x["reference_quarter"]] = (d, x["unit_profits"], x["ulc"])

    fields = ["release_date", "values_public_from", "usable", "latest_reference_quarter", "print_status", "p", "w",
              "D", "ln_output_per_hour", "ln_employee_hours", "ln_real_hourly_comp", "ln_deflator",
              "labor_share_growth"] + ["pct_" + c for c in COLS] + [
              "row_revised_flags", "prev_release_same_quarter", "prev_unit_profits", "prev_ulc",
              "p_or_w_changed_vs_prev", "latest_row_position", "latest_is_layout_top_row", "table_number",
              "header_variant", "table_footer_date", "title", "release_url", "sha256", "row_text", "note"]
    with open(OUT / "vintage_D.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(out)

    # ---- descriptive episodes (no modeling)
    usable = [v for v in out if v["usable"] and v.get("D")]
    # releases serving some T in the forecast window: release_date <= 2018-03-31 and next release > 2012-04-01
    all_dates = [v["release_date"] for v in out]
    def in_window(d):
        i = all_dates.index(d)
        nxt = all_dates[i + 1] if i + 1 < len(all_dates) else "9999"
        return d <= WINDOW[1] and nxt > WINDOW[0]
    eps = []
    prev = None
    for v in usable:
        D = float(v["D"]); up = float(v["pct_unit_profits"]); oph = float(v["pct_output_per_hour"])
        rhc = float(v["pct_real_hourly_comp"]); lsg = float(v["labor_share_growth"])
        e = dict(release_date=v["release_date"], reference_quarter=v["latest_reference_quarter"],
                 in_forecast_window=in_window(v["release_date"]), D=v["D"], positive_D=D > 0,
                 rising_productivity=D > 0 and oph > 0 and rhc >= 0, falling_compensation=D > 0 and rhc < 0,
                 profit_rebound=D > 0 and up > 0 and prev is not None and float(prev["pct_unit_profits"]) < 0,
                 labor_share_growth=v["labor_share_growth"], prev_usable_release=prev["release_date"] if prev else "")
        if prev is not None:
            dD = D - float(prev["D"]); dL = lsg - float(prev["labor_share_growth"])
            e["D_rose"] = dD > 0; e["labor_share_growth_rose"] = dL > 0; e["both_rose"] = dD > 0 and dL > 0
        eps.append(e)
        prev = v
    ef = ["release_date", "reference_quarter", "in_forecast_window", "D", "positive_D", "rising_productivity",
          "falling_compensation", "profit_rebound", "labor_share_growth", "prev_usable_release", "D_rose",
          "labor_share_growth_rose", "both_rose"]
    with open(OUT / "episodes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ef); w.writeheader(); w.writerows(eps)
    summ = []
    for scope, sub in (("all_usable_releases_2010_2018", eps), ("releases_serving_T_2012-04-01_to_2018-03-31",
                                                                 [e for e in eps if e["in_forecast_window"]])):
        withprev = [e for e in sub if "D_rose" in e]
        s = dict(scope=scope, n_releases=len(sub), n_positive_D=sum(e["positive_D"] for e in sub),
                 n_rising_productivity=sum(e["rising_productivity"] for e in sub),
                 n_falling_compensation=sum(e["falling_compensation"] for e in sub),
                 n_profit_rebound=sum(e["profit_rebound"] for e in sub),
                 n_with_previous=len(withprev), n_D_rose=sum(e["D_rose"] for e in withprev),
                 n_labor_share_growth_rose=sum(e["labor_share_growth_rose"] for e in withprev),
                 n_D_rose_and_labor_share_growth_rose=sum(e["both_rose"] for e in withprev))
        summ.append(s)
    with open(OUT / "descriptive_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summ[0].keys())); w.writeheader(); w.writerows(summ)

    # ---- counts
    distinct_q = sorted({r["reference_quarter"] for d in rows for r in rows[d]})
    top_q = sorted({v["latest_reference_quarter"] for v in out if v.get("latest_reference_quarter")})
    rev_top = [v for v in out if v.get("print_status") == "revision"]
    changed_top = [v for v in out if v.get("p_or_w_changed_vs_prev") is True]
    counts = dict(releases_listed=len(rel), releases_with_table=sum(1 for v in out if v.get("D")),
                  releases_usable=len(usable), yoy_quarterly_rows=sum(len(x) for x in rows.values()),
                  distinct_reference_quarters_any_row=len(distinct_q),
                  distinct_reference_quarters_top_row=len(top_q),
                  top_rows_first_print=sum(1 for v in out if v.get("print_status") == "first_print"),
                  top_rows_revision=len(rev_top), top_rows_revision_with_p_or_w_changed=len(changed_top),
                  value_changes_all_columns=len(revs),
                  value_changes_unit_profits=sum(1 for x in revs if x["column"] == "unit_profits"),
                  value_changes_ulc=sum(1 for x in revs if x["column"] == "ulc"),
                  quarter_column_pairs_ever_revised=len({(x["reference_quarter"], x["column"]) for x in revs}),
                  value_changes_without_flag=len(unflagged))
    with open(OUT / "counts.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["metric", "value"]); w.writerows(counts.items())
    for k, x in counts.items():
        print(f"{k}: {x}")
    print("distinct reference quarters (any row):", distinct_q[0], "..", distinct_q[-1])
    print("top-row quarters:", top_q[0], "..", top_q[-1])

    # ---- chronology markdown (generated)
    L = ["# Release chronology: BLS Productivity and Costs, nonfinancial corporate sector (Table 6)", "",
         "Generated by `python3 -I macro/code/vintage.py` from macro/vintage_D.csv. D = 100 x [ln(1+p) - ln(1+w)], "
         "p = unit profits YoY/100, w = unit labor costs YoY/100, latest reference quarter of each release. "
         "Releases at 08:30 ET.", "",
         "| release date | values public from | usable | ref. quarter | first print / revision | unit profits % | "
         "ULC % | D | notes |", "|---|---|---|---|---|---|---|---|---|"]
    for v in out:
        notes = []
        if v.get("row_revised_flags"):
            notes.append(f"row flags: {v['row_revised_flags']}")
        if v.get("p_or_w_changed_vs_prev") is True:
            notes.append(f"p/w revised vs {v['prev_release_same_quarter']} (UP {v['prev_unit_profits']}, ULC "
                         f"{v['prev_ulc']})")
        if v["note"]:
            notes.append(v["note"])
        L.append(f"| {v['release_date']} | {v['values_public_from'] or 'n/a'} | {'yes' if v['usable'] else 'NO'} | "
                 f"{v.get('latest_reference_quarter', '')} | {v.get('print_status', '')} | "
                 f"{v.get('pct_unit_profits', '')} | {v.get('pct_ulc', '')} | "
                 f"{float(v['D']):.2f} | " if v.get("D") else
                 f"| {v['release_date']} | {v['values_public_from'] or 'n/a'} | NO | | | | | | ")
        L[-1] += "; ".join(notes) + " |"
    L += ["", "Counts:", ""] + [f"* {k}: {x}" for k, x in counts.items()]
    (OUT / "RELEASE_CHRONOLOGY.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
