"""Trade schedule from the first usable time of the news.

reaction session = first regular session whose OPEN is at or after `usable` (one full regular session after
                   the news is usable; an early-close day counts as a full session of that day);
entry            = OPEN of the next regular session after the reaction session (holding day 1);
exit             = CLOSE of holding session 20 (entry index + 19).
If any of these falls after the last calendar session (2023-12-29) the event is 'crosses_calendar_end' and
must be purged (it would need sealed observations).
"""
from __future__ import annotations

import bisect
import datetime as dt

from .nyse_calendar import NY


class Schedule:
    def __init__(self, sessions):
        self.sessions = sessions
        self.opens = [s["open"] for s in sessions]
        self.index = {s["date"]: i for i, s in enumerate(sessions)}

    def plan(self, usable: dt.datetime, hold: int = 20) -> dict:
        if usable.tzinfo is None:
            raise ValueError("usable must be timezone-aware (America/New_York)")
        usable = usable.astimezone(NY)
        i = bisect.bisect_left(self.opens, usable)  # first open >= usable
        r = {"usable_et": usable.isoformat()}
        if i + 1 + hold - 1 >= len(self.sessions):
            r["status"] = "crosses_calendar_end"
            return r
        entry_i, exit_i = i + 1, i + hold
        r.update({"status": "ok", "reaction_session": self.sessions[i]["date"].isoformat(),
                  "entry_date": self.sessions[entry_i]["date"].isoformat(),
                  "entry_open_et": self.sessions[entry_i]["open"].isoformat(),
                  "exit_date": self.sessions[exit_i]["date"].isoformat(),
                  "exit_close_et": self.sessions[exit_i]["close"].isoformat(),
                  "entry_idx": entry_i, "exit_idx": exit_i})
        return r
