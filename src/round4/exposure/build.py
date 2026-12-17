"""Build industry exposure, controls, incidence gradient, variance kept and the OEWS-to-QWI concordance.

    python -m src.round4.exposure.build

Requires gate G0 (round4/gates/G0.yaml, test id "round4") through require_gate. Loads NO outcome series: inputs are
the Felten LM-AIOE occupation table (parsed by felten.py), the BLS SOC 2010-2018 crosswalk, OEWS May 2022 staffing
(national 4-digit, 3-digit, sector and cross-industry files), O*NET 27.0 (August 2022) Work Activities and Work
Context, and the QWI industry label file (codes and labels only). Writes under round4/exposure/.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.round4.common import root, sha256_file, utc_now, write_json
from src.round4.exposure import core
from src.round4.gate import require_gate

RAW = "data/raw"
OUTDIR = "round4/exposure"
OEWS_DIR = f"{RAW}/oews_2022/x"
FILES = {
    "felten_csv": "round4/exposure/felten_lm_aioe_occ.csv",
    "soc_xwalk": f"{RAW}/soc_crosswalk/soc_2010_to_2018_crosswalk.xlsx",
    "oews_4d": f"{OEWS_DIR}/oesm22in4/nat4d_M2022_dl.xlsx",
    "oews_3d": f"{OEWS_DIR}/oesm22in4/nat3d_M2022_dl.xlsx",
    "oews_sector": f"{OEWS_DIR}/oesm22in4/natsector_M2022_dl.xlsx",
    "oews_national": f"{OEWS_DIR}/oesm22nat/national_M2022_dl.xlsx",
    "onet_wa": f"{RAW}/onet_27_0/x/db_27_0_text/Work Activities.txt",
    "onet_wc": f"{RAW}/onet_27_0/x/db_27_0_text/Work Context.txt",
    "qwi_labels": f"{RAW}/qwi_labels/label_industry.csv",
}

# Acemoglu and Autor (2011), Handbook of Labor Economics vol. 4B, ch. 12, O*NET task measures (element lists).
# (element id, file, scale, reverse)
AA2011 = {
    "nr_cog_analytical": [("4.A.2.a.4", "wa", "IM", False), ("4.A.2.b.2", "wa", "IM", False),
                          ("4.A.4.a.1", "wa", "IM", False)],
    "nr_cog_interpersonal": [("4.A.4.a.4", "wa", "IM", False), ("4.A.4.b.4", "wa", "IM", False),
                             ("4.A.4.b.5", "wa", "IM", False)],
    "routine_cognitive": [("4.C.3.b.7", "wc", "CX", False), ("4.C.3.b.4", "wc", "CX", False),
                          ("4.C.3.b.8", "wc", "CX", True)],
    "routine_manual": [("4.C.3.d.3", "wc", "CX", False), ("4.A.3.a.3", "wa", "IM", False),
                       ("4.C.2.d.1.i", "wc", "CX", False)],
}


def read_oews(p: Path) -> pd.DataFrame:
    d = pd.read_excel(p, dtype=str)
    d["emp"] = core.to_num(d["TOT_EMP"])
    return d


def load_inputs(rt: Path) -> dict:
    fel = pd.read_csv(rt / FILES["felten_csv"], dtype={"soc2010": str})
    x = pd.read_excel(rt / FILES["soc_xwalk"], header=None, dtype=str, skiprows=9)
    x.columns = ["soc2010", "title2010", "soc2018", "title2018"]
    x = x.dropna(subset=["soc2010", "soc2018"])
    x["soc2010"], x["soc2018"] = x.soc2010.str.strip(), x.soc2018.str.strip()
    return {"felten": fel, "xwalk": x}


def occupation_scores(rt: Path, inp: dict, oews_detail_codes) -> dict:
    fel, x = inp["felten"], inp["xwalk"]
    wts = core.crosswalk_weights(x)
    s2010 = fel.set_index("soc2010")["score"]
    dropped = sorted(set(fel.soc2010) - set(wts.soc2010))
    s18 = core.score_2018(s2010, wts)
    cmap = core.oews_code_map(oews_detail_codes, wts.soc2018.unique())
    occ = core.occ_values(cmap, s18.set_index("soc2018")["score"]).rename("score")
    return {"weights": wts, "s18": s18, "code_map": cmap, "occ_score": occ, "felten_not_in_crosswalk": dropped}


def onet_rti(rt: Path, cmap: pd.DataFrame, nat_emp: pd.Series) -> tuple[pd.Series, pd.DataFrame, dict]:
    """RTI per OEWS code. Steps: (1) O*NET 27.0 rows with Recommend Suppress != 'Y'; Work Activities scale IM,
    Work Context scale CX; (2) mean over O*NET-SOC codes within a 6-digit SOC 2018 code (first 7 characters);
    (3) map to OEWS codes with the same code map as exposure; (4) z-score each element with OEWS May 2022 national
    employment weights; reverse 4.C.3.b.8; (5) task measure = sum of its element z-scores, re-standardised the same
    way; (6) RTI = RC + RM - NRCA - NRCI (lab composite of the AA 2011 measures), standardised."""
    wa = pd.read_csv(rt / FILES["onet_wa"], sep="\t", dtype=str)
    wc = pd.read_csv(rt / FILES["onet_wc"], sep="\t", dtype=str)
    elems = {}
    for meas, lst in AA2011.items():
        for eid, f, scale, rev in lst:
            d = wa if f == "wa" else wc
            d = d[(d["Element ID"] == eid) & (d["Scale ID"] == scale) & (d["Recommend Suppress"] != "Y")]
            if f == "wc":
                d = d[d["Category"].isin(["n/a", None]) | d["Category"].isna()]
            v = pd.to_numeric(d["Data Value"]).groupby(d["O*NET-SOC Code"].str[:7]).mean()
            elems[eid] = (meas, rev, v)
    onet6 = set().union(*[set(v.index) for _, _, v in elems.values()])
    in_xwalk = len(onet6 & set(cmap.soc2018.dropna())) / len(onet6)
    occ = pd.DataFrame({eid: core.occ_values(cmap, v) for eid, (_, _, v) in elems.items()})
    w = nat_emp.reindex(occ.index)
    z = pd.DataFrame({eid: core.wzscore(occ[eid], w) * (-1 if elems[eid][1] else 1) for eid in occ})
    meas = {}
    for m, lst in AA2011.items():
        s = z[[e for e, *_ in lst]].sum(axis=1, min_count=len(lst))
        meas[m] = core.wzscore(s, w)
    meas = pd.DataFrame(meas)
    rti = core.wzscore(meas.routine_cognitive + meas.routine_manual - meas.nr_cog_analytical
                       - meas.nr_cog_interpersonal, w).rename("rti")
    info = {"onet_6digit_codes": len(onet6), "share_onet_6digit_in_crosswalk_2018": in_xwalk,
            "oews_codes_with_rti": int(rti.notna().sum())}
    return rti, meas, info


def industry_table(d: pd.DataFrame, occ: pd.DataFrame) -> pd.DataFrame:
    tot = d[d.O_GROUP == "total"][["NAICS", "NAICS_TITLE", "OWN_CODE", "emp", "A_MEDIAN"]].copy()
    tot = tot.rename(columns={"emp": "emp_total", "A_MEDIAN": "median_wage_annual"})
    tot["median_wage_annual"] = core.to_num(tot["median_wage_annual"])
    det = d[d.O_GROUP == "detailed"].merge(occ, left_on="OCC_CODE", right_index=True, how="left")
    e = core.weighted_mean_by(det, "NAICS", "score", "emp").rename(columns={"mean": "exposure",
                                                                            "w_matched": "emp_matched"})
    r = core.weighted_mean_by(det, "NAICS", "rti", "emp").rename(columns={"mean": "rti", "w_matched": "emp_rti"})
    known = det.groupby("NAICS")["emp"].sum().rename("emp_detailed_known")
    nsup = det.groupby("NAICS")["emp"].apply(lambda s: int(s.isna().sum())).rename("n_detailed_suppressed")
    t = tot.merge(e, on="NAICS", how="left").merge(r, on="NAICS", how="left")
    t = t.merge(known, on="NAICS", how="left").merge(nsup, on="NAICS", how="left")
    t["coverage"] = t.emp_matched / t.emp_total
    t["known_share"] = t.emp_detailed_known / t.emp_total
    return t, det


def wage_gradient(nat: pd.DataFrame, occ: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    det = nat[(nat.O_GROUP == "detailed")].copy()
    a = core.to_num(det.A_MEDIAN)
    h = core.to_num(det.H_MEDIAN)
    topcoded = det.A_MEDIAN.astype(str).str.strip() == "#"
    a = a.where(a.notna(), h * 2080)
    a = a.where(~topcoded, np.inf)  # top-coded annual medians sort above every reported value
    det["median_wage"] = a
    det = det.merge(occ, left_on="OCC_CODE", right_index=True, how="left")
    d = det.dropna(subset=["median_wage", "emp"])
    d = d.assign(decile=core.weighted_quantile_bins(d.median_wage, d.emp, 10))
    rows = []
    for k, g in d.groupby("decile"):
        m = g.dropna(subset=["score"])
        fin = g.median_wage[np.isfinite(g.median_wage)]
        rows.append({"wage_decile": int(k), "n_occupations": len(g), "employment": float(g.emp.sum()),
                     "emp_share_matched": float(m.emp.sum() / g.emp.sum()),
                     "exposure_mean": float(np.average(m.score, weights=m.emp)) if len(m) else np.nan,
                     "rti_mean": float(np.average(g.dropna(subset=["rti"]).rti,
                                                           weights=g.dropna(subset=["rti"]).emp)),
                     "median_wage_min": float(fin.min()), "median_wage_max": float(fin.max()),
                     "n_topcoded": int(np.isinf(g.median_wage).sum())})
    m = d.dropna(subset=["score"])
    fin = m[np.isfinite(m.median_wage)]
    info = {"n_detailed_occ": int(len(det)), "n_with_wage_and_emp": int(len(d)),
            "n_topcoded": int(topcoded.sum()), "n_hourly_only_annualised": int((core.to_num(
                nat[nat.O_GROUP == "detailed"].A_MEDIAN).isna() & ~topcoded.values & h.notna().values).sum()),
            "corr_score_log_median_wage_empw": core.wcorr(fin.score, np.log(fin.median_wage), fin.emp),
            "deciles": "employment-weighted deciles of occupation median annual wage (each ~10% of employment)"}
    return pd.DataFrame(rows), info


def main() -> int:
    rt = root()
    gate = require_gate("G0", "round4", rt)
    out = rt / OUTDIR
    inp = load_inputs(rt)
    d4 = read_oews(rt / FILES["oews_4d"])
    d3 = read_oews(rt / FILES["oews_3d"])
    ds = read_oews(rt / FILES["oews_sector"])
    nat = read_oews(rt / FILES["oews_national"])
    codes = set().union(*[set(d[d.O_GROUP == "detailed"].OCC_CODE) for d in (d4, d3, ds, nat)])
    oc = occupation_scores(rt, inp, codes)
    nat_det = nat[nat.O_GROUP == "detailed"].set_index("OCC_CODE")["emp"]
    rti, meas, rti_info = onet_rti(rt, oc["code_map"], nat_det)
    occ = pd.concat([oc["occ_score"], rti], axis=1)

    # registered crosswalk tables
    oc["weights"].to_csv(out / "soc2010_2018_split_weights.csv", index=False, float_format="%.6f")
    oc["s18"].to_csv(out / "lm_aioe_soc2018.csv", index=False, float_format="%.6f")
    oc["code_map"].to_csv(out / "oews_occ_to_soc2018_map.csv", index=False, float_format="%.6f")
    occ_out = occ.join(meas).rename_axis("oews_occ").reset_index()
    occ_out.to_csv(out / "occupation_scores_oews2022.csv", index=False, float_format="%.6f")

    # industry tables at three levels
    levels = {}
    summary = {"generated_utc": utc_now(), "gate": gate, "outcome_series_loaded": False}
    for lvl, d in (("naics4", d4), ("naics3", d3), ("sector", ds)):
        t, det = industry_table(d, occ)
        t["sector"] = t.NAICS.map(core.sector_of) if lvl != "sector" else t.NAICS
        t.to_csv(out / f"industry_exposure_{lvl}.csv", index=False, float_format="%.6f")
        levels[lvl] = (t, det)
        vk = core.variance_kept(det, "NAICS", "score", "emp")
        cov = t.dropna(subset=["exposure"])
        summary[lvl] = {
            "n_units": int(len(t)), "n_with_exposure": int(t.exposure.notna().sum()),
            "coverage_overall": float(cov.emp_matched.sum() / t.emp_total.sum()),
            "coverage_min": float(cov.coverage.min()), "coverage_median": float(cov.coverage.median()),
            "n_coverage_below_0_8": int((cov.coverage < 0.8).sum()),
            "known_share_overall": float(t.emp_detailed_known.sum() / t.emp_total.sum()),
            "variance_kept": vk,
        }
    # sanity: unweighted occupation-level variance check and level variance with RTI too
    t4, det4 = levels["naics4"]
    summary["variance_kept_rule"] = ("between-industry / total, occupation-level exposure, weights = OEWS May 2022 "
                                     "industry-by-occupation employment (frozen), suppressed cells (**) excluded")
    c = t4.dropna(subset=["exposure", "rti", "median_wage_annual"])
    lw = np.log(c.median_wage_annual)
    dummies = pd.get_dummies(c.sector).astype(float).to_numpy()
    wts = c.emp_total.to_numpy()
    beta = np.linalg.lstsq(dummies * np.sqrt(wts)[:, None], c.exposure.to_numpy() * np.sqrt(wts), rcond=None)[0]
    resid = c.exposure.to_numpy() - dummies @ beta
    r2 = 1 - np.average(resid ** 2, weights=wts) / np.average((c.exposure - np.average(c.exposure, weights=wts))
                                                                ** 2, weights=wts)
    summary["controls_naics4"] = {
        "n_industries": int(len(c)),
        "corr_exposure_rti_empw": core.wcorr(c.exposure, c.rti, wts),
        "corr_exposure_rti_unw": core.wcorr(c.exposure, c.rti),
        "corr_exposure_log_median_wage_empw": core.wcorr(c.exposure, lw, wts),
        "corr_exposure_log_median_wage_unw": core.wcorr(c.exposure, lw),
        "corr_rti_log_median_wage_empw": core.wcorr(c.rti, lw, wts),
        "r2_exposure_on_sector_effects_empw": float(r2),
        "n_sectors": int(c.sector.nunique()),
    }
    summary["occupation_level"] = {
        "felten_rows": int(len(inp["felten"])), "felten_not_in_crosswalk": oc["felten_not_in_crosswalk"],
        "crosswalk_pairs": int(len(oc["weights"])),
        "crosswalk_relations": oc["weights"].relation.value_counts().to_dict(),
        "soc2018_codes_scored": int(len(oc["s18"])),
        "oews_detailed_codes": int(len(codes)),
        "oews_codes_scored": int(oc["occ_score"].notna().sum()),
        "oews_code_map_types": oc["code_map"].drop_duplicates("oews_occ").map_type.value_counts().to_dict(),
        "oews_codes_unscored": sorted(set(codes) - set(oc["occ_score"].dropna().index)),
        "rti": rti_info,
        "corr_score_rti_occ_natemp": core.wcorr(occ.score, occ.rti, nat_det.reindex(occ.index)),
    }
    grad, ginfo = wage_gradient(nat, occ)
    grad.to_csv(out / "incidence_gradient_wage_decile.csv", index=False, float_format="%.6f")
    summary["incidence_gradient"] = {**ginfo, "table": "round4/exposure/incidence_gradient_wage_decile.csv",
                                     "written_before_any_outcome": True}

    # concordance OEWS -> QWI
    lab = pd.read_csv(rt / FILES["qwi_labels"], dtype=str)
    labd = lab.set_index("industry")
    rows = []
    for _, r in t4.iterrows():
        typ, qs = core.oews_to_qwi(r.NAICS, r.NAICS_TITLE)
        if not qs:
            rows.append({"oews_naics": r.NAICS, "oews_title": r.NAICS_TITLE, "map_type": typ, "qwi_industry": "",
                         "qwi_label": "", "qwi_ind_level": "", "in_qwi_labels": False})
        for q in qs:
            ok = q in labd.index
            rows.append({"oews_naics": r.NAICS, "oews_title": r.NAICS_TITLE, "map_type": typ, "qwi_industry": q,
                         "qwi_label": labd.label.get(q, "") if ok else "",
                         "qwi_ind_level": labd.ind_level.get(q, "") if ok else "", "in_qwi_labels": ok})
    conc = pd.DataFrame(rows)
    norm = lambda s: s.str.lower().str.replace(r"[^a-z]", "", regex=True)
    conc["qwi_label_equals_oews_title"] = norm(conc.oews_title) == norm(conc.qwi_label)
    # QWI label text is not committed (Census redistribution unverified): codes and a flag only
    conc.drop(columns=["qwi_label"]).to_csv(out / "concordance_oews2022_naics4_to_qwi.csv", index=False)
    matched_units = conc.groupby("oews_naics").in_qwi_labels.all() & conc.groupby("oews_naics").qwi_industry.apply(
        lambda s: (s != "").all())
    one = conc[conc.map_type == "4digit"]
    title_eq = one.qwi_label_equals_oews_title
    q4 = set(lab[lab.ind_level == "4"].industry)
    covered4 = set(conc[conc.qwi_ind_level == "4"].qwi_industry) | {q for q in q4 if q[:3] in set(
        conc[conc.qwi_ind_level == "3"].qwi_industry)}
    summary["concordance"] = {
        "oews_units": int(conc.oews_naics.nunique()),
        "matched_units": int(matched_units.sum()),
        "unmatched_units": sorted(matched_units[~matched_units].index.tolist()),
        "map_types": conc.drop_duplicates("oews_naics").map_type.value_counts().to_dict(),
        "one_to_one_4digit_title_identical": int(title_eq.sum()), "one_to_one_4digit": int(len(one)),
        "one_to_one_title_differs": one[~title_eq][["oews_naics", "qwi_industry"]].values.tolist(),
        "qwi_4digit_codes": len(q4),
        "qwi_4digit_not_covered_by_any_oews_unit": sorted(q4 - covered4),
        "vintage_note": ("OEWS May 2022 industry titles and codes follow 2022 NAICS (e.g. 455000 General "
                         "Merchandise Retailers, 513200 Software Publishers, 516200); QWI uses 2022 NAICS for all "
                         "years. Checked by title equality above, not assumed."),
    }
    summary["substitution_augmentation"] = {
        "feasible_from_cleared_sources": False,
        "reason": ("Felten, Raj and Seamans (2023) define exposure as agnostic between substitution and augmentation "
                   "(PDF text: 'agnostic as to the effects of AI on the occupation, which could involve "
                   "substitution or augmentation') and publish no split; O*NET has no substitution/augmentation "
                   "field; Eloundou et al. is excluded by licence. RTI is a control, not a substitution measure."),
    }
    write_json(out / "summary.json", summary)
    print(json.dumps({k: summary[k] for k in ("naics4", "naics3", "sector", "controls_naics4")}, indent=1,
                     default=float))
    print(json.dumps(summary["concordance"], indent=1)[:3000])
    print(json.dumps(summary["occupation_level"], indent=1, default=float)[:3000])
    print(grad.to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
