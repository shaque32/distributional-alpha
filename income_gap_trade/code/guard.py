"""GUARD (spec 12) and chronological SEAL (spec 11). Fail closed.

Returns can only enter the code through load_returns(path, auth_path, seal) or, for tests and the
unscored demo only, LabelStore.from_synthetic(...).  Every label read goes through LabelStore.get,
which refuses sealed (and boundary-purged) rows.
"""
from __future__ import annotations
import hashlib, json, math, os
import datetime as dt
import pandas as pd
import params

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC_PATH = os.path.join(HERE, "SPEC.md")


class AuthorizationError(RuntimeError):
    pass


class SealedError(RuntimeError):
    pass


def spec_sha256(spec_path=None):
    with open(spec_path or SPEC_PATH, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class Seal:
    """status per event_id: 'dev' | 'purged' | 'sealed'.

    Seal = final SEAL_FRAC of distinct survey release months (whole months, ceil, at least 1).
    boundary = first day of the first sealed month.  Label window of an event = [t_public date, exit date].
      start >= boundary           -> sealed
      start < boundary <= exit    -> purged (window overlaps the boundary)
      else                        -> dev
    """

    def __init__(self, boundary, sealed_months, status):
        self.boundary = boundary
        self.sealed_months = list(sealed_months)
        self._status = dict(status)

    @classmethod
    def build(cls, events, survey_release_dates, frac=params.SEAL_FRAC):
        """events: DataFrame with event_id, t_date, exit_date (exit_date may be None)."""
        months = sorted({pd.Timestamp(d).strftime("%Y-%m") for d in survey_release_dates})
        n_seal = max(1, math.ceil(frac * len(months)))
        sealed = months[-n_seal:]
        y, m = map(int, sealed[0].split("-"))
        boundary = dt.date(y, m, 1)
        status = {}
        for eid, td, xd in zip(events["event_id"], events["t_date"], events["exit_date"]):
            if td is None or pd.isna(td):
                status[eid] = "dev"
            elif td >= boundary:
                status[eid] = "sealed"
            elif xd is not None and not pd.isna(xd) and xd >= boundary:
                status[eid] = "purged"
            else:
                status[eid] = "dev"
        return cls(boundary, sealed, status)

    def status(self, event_id):
        return self._status[event_id]

    def dev_ids(self):
        return {k for k, v in self._status.items() if v == "dev"}

    def counts(self):
        out = {"dev": 0, "purged": 0, "sealed": 0}
        for v in self._status.values():
            out[v] += 1
        return out

    def assert_dev(self, event_ids):
        bad = []
        for e in event_ids:
            s = self._status.get(e)
            if s is None:
                raise KeyError(f"event_id {e!r} unknown to the seal")
            if s != "dev":
                bad.append((e, s))
        if bad:
            raise SealedError(f"{len(bad)} row(s) are in the sealed/purged block, label access refused, e.g. {bad[:3]}")


class LabelStore:
    """Holds prices/dividends per event. The only label read path is .get()/.y()."""

    REQUIRED = ("event_id", "entry_open", "exit_close")

    def __init__(self, frame, seal, origin, _token=None):
        if _token is not _PRIVATE:
            raise AuthorizationError("construct via load_returns(...) or LabelStore.from_synthetic(...)")
        missing = [c for c in self.REQUIRED if c not in frame.columns]
        if missing:
            raise ValueError(f"returns file lacks columns {missing}")
        f = frame.copy()
        if "dividend" not in f.columns:
            f["dividend"] = 0.0
        self._frame = f.drop_duplicates("event_id").set_index("event_id")
        self.seal = seal
        self.origin = origin  # 'synthetic' | 'authorized_file'

    @classmethod
    def from_synthetic(cls, frame, seal):
        return cls(frame, seal, "synthetic", _PRIVATE)

    def get(self, event_ids):
        ids = list(event_ids)
        self.seal.assert_dev(ids)
        return self._frame.loc[ids, ["entry_open", "exit_close", "dividend"]].copy()

    def y(self, event_ids, cash_return=params.CASH_RETURN_OVER_HORIZON):
        """Gross excess return over cash for the holding window: (close + div)/open - 1 - cash."""
        g = self.get(event_ids)
        return ((g["exit_close"] + g["dividend"]) / g["entry_open"] - 1.0 - cash_return).to_numpy(float)


_PRIVATE = object()


def load_returns(path, auth_path, seal, spec_path=None):
    """The ONLY real-data entry point for returns. Raises unless a valid authorization file exists."""
    if not auth_path or not os.path.isfile(auth_path):
        raise AuthorizationError("no authorization file: returns remain closed")
    try:
        with open(auth_path) as f:
            auth = json.load(f)
    except Exception as e:  # unreadable or not JSON
        raise AuthorizationError(f"authorization file unreadable: {e}")
    if not isinstance(auth, dict):
        raise AuthorizationError("authorization file malformed")
    if auth.get("spec_sha256") != spec_sha256(spec_path):
        raise AuthorizationError("authorization does not contain the exact SHA-256 of SPEC.md")
    if auth.get("study_id") != params.STUDY_ID:
        raise AuthorizationError("study_id mismatch")
    if auth.get("approver") != params.APPROVER:
        raise AuthorizationError("approver mismatch")
    if seal is None:
        raise AuthorizationError("a Seal is required to load returns")
    return LabelStore(pd.read_csv(path), seal, "authorized_file", _PRIVATE)
