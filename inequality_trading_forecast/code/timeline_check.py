"""The ONE real dated decision (data_investigator.md s.5): DG Q3 FY2019. Prices and D are None (unknown)."""
import datetime as dt
from asof import decision_date, latest_release, trading_day_offset

D = dt.date
# Hand-entered NYSE trading days Nov-Dec 2019 (Thanksgiving 2019-11-28 and Christmas 2019-12-25 closed).
NYSE_2019_NOV_DEC = [D(2019, 11, d) for d in (1, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 18, 19, 20, 21, 22, 25, 26, 27, 29)] + \
    [D(2019, 12, d) for d in (2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 16, 17, 18, 19, 20, 23, 24, 26, 27, 30, 31)]

EVENT = {"announcement_day": D(2019, 12, 5), "release_8k_accepted_et": "07:06",
         "entry_close": D(2019, 12, 3), "exit_close": D(2019, 12, 5),
         "entry_price": None, "exit_price": None}
RELEASES = [  # release_time_et None: 11:00 by convention only, not stamped
    {"release_date": D(2019, 10, 15), "release_time_et": None, "survey_month": "2019-09", "U": 12.6, "D": None},
    {"release_date": D(2019, 11, 5), "release_time_et": None, "survey_month": "2019-10", "U": 11.6, "D": None},
    {"release_date": D(2019, 12, 9), "release_time_et": None, "survey_month": "2019-11", "U": None, "D": None},
]


def run_check():
    cal = NYSE_2019_NOV_DEC
    A = EVENT["announcement_day"]
    dd = decision_date(cal, A)
    assert dd == EVENT["entry_close"] == D(2019, 12, 3), dd
    assert D(2019, 11, 28) not in cal
    rel, status = latest_release(RELEASES, dd)
    assert status == "ok" and rel["release_date"] == D(2019, 11, 5) and rel["U"] == 11.6
    # rejected: 2019-12-09 is after the exit (and after the decision)
    rejected = RELEASES[2]
    assert rejected["release_date"] > EVENT["exit_close"]
    assert rel["release_date"] != rejected["release_date"]
    # even offered alone, it must not be selected
    r2, s2 = latest_release([rejected], dd)
    assert r2 is None and s2 == "none"
    prev = [r for r in RELEASES if r["release_date"] < rel["release_date"]][-1]
    return {"decision_day": dd, "selected_release": rel["release_date"], "selected_U": rel["U"],
            "age_days": (dd - rel["release_date"]).days, "previous_release": prev["release_date"],
            "previous_U": prev["U"], "release_to_release_U_change": round(rel["U"] - prev["U"], 4),
            "rejected_release": rejected["release_date"], "D": None, "prices": None,
            "dU_note": "dU as specified uses DG's PREVIOUS DECISION (Aug-2019 event), which is not encoded; "
                       "the release-to-release change shown is NOT the spec's dU."}


if __name__ == "__main__":
    for k, v in run_check().items(): print(f"{k}: {v}")
