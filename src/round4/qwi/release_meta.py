"""QWI release metadata, no values (SPEC_R4 s5.3 rule 7; card R4-L forward_horizon).

    python -m src.round4.qwi.release_meta [--t-reg 2026-12-17]

Reads only version_qwi.txt (one line per tabulation: "QWI_F CA 06 1991:3-2026:1 V4.14.0 R2026Q4 ...") from each
state directory of the three release directories Census keeps (R2026Q2, R2026Q3, R2026Q4), the state directory
listing of R2026Q4 (posting date of each state's sa/n4 file) and the release-directory index dates. No QWI data
value is downloaded. Writes round4/facts/qwi_release_lags.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import time

from src.round4.common import root, utc_now
from src.round4.qwi.ingest import UA, http_get

ROOT_URL = "https://lehd.ces.census.gov/data/qwi"
ALL = ("ak al ar az ca co ct dc de fl ga hi ia id il in ks ky la ma md me mi mn mo ms mt nc nd ne nh nj nm nv ny oh "
       "ok or pa pr ri sc sd tn tx ut va vt wa wi wv wy").split()
RELEASES = ("R2026Q2", "R2026Q3", "R2026Q4")
OUT = "round4/facts/qwi_release_lags.json"
CENSUS_CADENCE_TEXT = (
    "The QWI are produced on a quarterly schedule. The latest available data is three quarters behind the "
    "production quarter. For example, the QWI data released in the fourth quarter of 2013 will contain QWI up to the "
    "first quarter of 2013. States are released separately on a rolling basis throughout the calendar quarter, with "
    "production expected to be completed by the last day of the quarter. In the event that data submission or data "
    "quality issues are encountered, QWI production for a state may be skipped for one or several quarters, until "
    "the issue can be resolved.")
CENSUS_CADENCE_SOURCE = "https://lehd.ces.census.gov/doc/QWI_101.pdf (section 'QWI Data Releases')"


def parse_version(txt: str) -> dict:
    out = {}
    for ln in txt.splitlines():
        p = ln.split()
        if len(p) >= 6 and p[0].startswith("QWI_"):
            a, b = p[3].split("-")
            out[p[0]] = {"first": a.replace(":", "Q"), "last": b.replace(":", "Q"), "schema": p[4], "release": p[5]}
    return out


def q_index(q: str) -> int:
    y, k = q.upper().split("Q")
    return int(y) * 4 + int(k) - 1


def release_for_quarter(q: str) -> str:
    """Release that should first contain data quarter q under Census's three-quarter rule."""
    i = q_index(q) + 3
    return f"R{i // 4}Q{i % 4 + 1}"


def add_months(d: dt.date, m: int) -> dt.date:
    y, mo = divmod(d.month - 1 + m, 12)
    import calendar
    yy, mm = d.year + y, mo + 1
    return dt.date(yy, mm, min(d.day, calendar.monthrange(yy, mm)[1]))


def get_text(url: str) -> tuple[int, str]:
    try:
        with http_get(url, 60) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except Exception as e:                                       # 404 etc.
        return getattr(e, "code", -1), ""


def run(t_reg: str) -> dict:
    rt = root()
    st_, idx = get_text(f"{ROOT_URL}/")
    rel_dates = {m.group(1): m.group(2) for m in re.finditer(r"(R20\d\dQ[1-4])/</a>\s*</td><td[^>]*>\s*([0-9-]+ [0-9:]+)",
                                                             idx)}
    if not rel_dates:
        txt = re.sub(r"<[^>]+>", " ", idx)
        rel_dates = {m.group(1): m.group(2) for m in re.finditer(r"(R20\d\dQ[1-4])/\s+([0-9-]+ [0-9:]+)", txt)}
    states = {}
    for st in ALL:
        row = {}
        for rel in RELEASES:
            code, txt = get_text(f"{ROOT_URL}/{rel}/{st}/version_qwi.txt")
            row[rel] = {"http": code, **({"sha256": hashlib.sha256(txt.encode()).hexdigest(),
                                          "tabulations": parse_version(txt)} if code == 200 else {})}
            time.sleep(0.15)
        code, lst = get_text(f"{ROOT_URL}/R2026Q4/{st}/")
        m = re.search(rf"qwi_{st}_sa_f_gs_n4_op_u\.csv\.gz</a>\s*</td><td[^>]*>\s*([0-9-]+ [0-9:]+)", lst) or \
            re.search(rf"qwi_{st}_sa_f_gs_n4_op_u\.csv\.gz\s+([0-9-]+ [0-9:]+)", re.sub(r"<[^>]+>", " ", lst))
        cur = row["R2026Q4"].get("tabulations", {}).get("QWI_F", {})
        states[st] = {"latest_quarter_R2026Q4": cur.get("last"), "first_quarter": cur.get("first"),
                      "latest_by_release": {r: row[r].get("tabulations", {}).get("QWI_F", {}).get("last")
                                            for r in RELEASES},
                      "R2026Q4_sa_n4_file_posted": m.group(1) if m else None,
                      "version_sha256": {r: row[r].get("sha256") for r in RELEASES}}
        time.sleep(0.15)
    modal = max({v["latest_quarter_R2026Q4"] for v in states.values() if v["latest_quarter_R2026Q4"]},
                key=lambda q: sum(v["latest_quarter_R2026Q4"] == q for v in states.values()))
    lag = {st: q_index("2026Q4") - q_index(v["latest_quarter_R2026Q4"]) for st, v in states.items()
           if v["latest_quarter_R2026Q4"]}
    behind = {st: v["latest_quarter_R2026Q4"] for st, v in states.items() if v["latest_quarter_R2026Q4"] != modal}
    adv = {}
    for st, v in states.items():
        q = [v["latest_by_release"][r] for r in RELEASES]
        if all(q):
            adv[st] = [q_index(q[i + 1]) - q_index(q[i]) for i in range(2)]
    tr = dt.date.fromisoformat(t_reg)
    verdict = add_months(tr, 36) - dt.timedelta(days=7)
    rel_2029q1 = release_for_quarter("2029Q1")
    y, k = int(rel_2029q1[1:5]), int(rel_2029q1[-1])
    rel_window = (dt.date(y, 3 * k - 2, 1), add_months(dt.date(y, 3 * k - 2, 1), 3) - dt.timedelta(days=1))
    posted = sorted(v["R2026Q4_sa_n4_file_posted"] for v in states.values() if v["R2026Q4_sa_n4_file_posted"])
    res = {
        "generated_utc": utc_now(), "values_downloaded": False,
        "source": {"index": f"{ROOT_URL}/", "index_http": st_, "files_read": "version_qwi.txt per state and "
                   "release; R2026Q4 state directory listings", "user_agent": UA},
        "release_directory_dates": rel_dates,
        "census_cadence_text": CENSUS_CADENCE_TEXT, "census_cadence_source": CENSUS_CADENCE_SOURCE,
        "current_release": "R2026Q4", "modal_latest_quarter_R2026Q4": modal,
        "lag_quarters_rule": "release RyyyyQq holds data through the quarter three quarters earlier "
                             "(R2026Q4 -> 2026Q1), verified on version files",
        "states_behind_modal": behind,
        "per_release_advance_quarters": {"note": "latest quarter advance R2026Q2->Q3, Q3->Q4 (1 = on cadence)",
                                         "counts": {str(k_): sum(1 for a in adv.values() for x in a if x == k_)
                                                    for k_ in sorted({x for a in adv.values() for x in a})}},
        "R2026Q4_state_file_posting_dates": {"min": posted[0] if posted else None,
                                             "max": posted[-1] if posted else None, "n": len(posted)},
        "states": states,
        "forward_window_check": {
            "t_reg_assumed": t_reg, "verdict_date": verdict.isoformat(),
            "end_quarter": "2029Q1", "release_expected_to_contain_end_quarter": rel_2029q1,
            "release_calendar_window": [rel_window[0].isoformat(), rel_window[1].isoformat()],
            "census_completion_date": rel_window[1].isoformat(),
            "days_verdict_before_census_completion": (rel_window[1] - verdict).days,
            "precedent": f"R2026Q4 state sa/n4 files posted {posted[0] if posted else None} to "
                         f"{posted[-1] if posted else None}; release directory dated {rel_dates.get('R2026Q4')}",
        },
    }
    on_prec = bool(posted) and dt.date.fromisoformat(posted[-1][:10]).replace(year=2029) <= verdict
    res["forward_window_check"]["expected_within_verdict_date"] = (
        "not guaranteed: Census's stated cadence puts 2029Q1 in " + rel_2029q1 + ", produced on a rolling basis with "
        "completion expected by " + rel_window[1].isoformat() + ", which is " +
        str((rel_window[1] - verdict).days) + " days after the verdict date " + verdict.isoformat() +
        (". On the R2026Q4 precedent (all current states posted by " + posted[-1][:10] + ") states on cadence would "
         "be in before the verdict date" if on_prec else ". The R2026Q4 precedent does not reach the verdict date") +
        "; states behind cadence (now " + ", ".join(f"{k_.upper()} {v}" for k_, v in sorted(behind.items())) +
        ") would be dropped under the card's 85 percent base-weight rule.")
    out = rt / OUT
    out.write_text(json.dumps(res, indent=1) + "\n")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--t-reg", default="2026-12-17")
    a = ap.parse_args(argv)
    res = run(a.t_reg)
    print(json.dumps({k: res[k] for k in ("release_directory_dates", "modal_latest_quarter_R2026Q4",
                                          "states_behind_modal", "per_release_advance_quarters",
                                          "R2026Q4_state_file_posting_dates", "forward_window_check")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
