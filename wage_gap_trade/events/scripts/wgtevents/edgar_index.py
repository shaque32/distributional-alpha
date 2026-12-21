"""Parse EDGAR quarterly full-index files (master.idx pipe-delimited; form.idx fixed width)."""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass

from . import seal

EARNINGS_8K = {"8-K", "8-K/A"}
PERIODIC = {"10-Q", "10-K", "10-Q/A", "10-K/A", "10-QSB", "10-KSB", "10-QSB/A", "10-KSB/A",
            "10-K405", "10-K405/A", "10-KT", "10-QT", "10-KT/A", "10-QT/A"}
LISTING = {"25-NSE", "25-NSE/A", "25", "25/A", "8-A12B", "8-A12B/A", "8-A12G", "8-A12G/A",
           "15-12B", "15-12B/A", "15-12G", "15-12G/A", "15-15D", "15-15D/A"}
WANTED = EARNINGS_8K | PERIODIC | LISTING


@dataclass(frozen=True)
class IndexRow:
    cik: int
    company: str
    form: str
    date_filed: dt.date
    filename: str

    @property
    def accession(self) -> str:
        return self.filename.rsplit("/", 1)[-1].replace(".txt", "")

    def url(self, kind: str = "hdr") -> str:
        acc = self.accession
        base = f"https://www.sec.gov/Archives/edgar/data/{self.cik}/{acc.replace('-', '')}/{acc}"
        return {"hdr": base + ".hdr.sgml", "index": base + "-index.htm", "txt": base + ".txt"}[kind]


def _date(s: str) -> dt.date:
    s = s.strip()
    return dt.date.fromisoformat(s) if "-" in s else dt.datetime.strptime(s, "%Y%m%d").date()


def _body(text: str):
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        if re.fullmatch(r"-{20,}\s*", ln):
            return lines[i + 1:]
    raise ValueError("index header separator not found")


def parse_master(text: str, forms=WANTED) -> list[IndexRow]:
    out = []
    for ln in _body(text):
        if not ln.strip():
            continue
        parts = ln.split("|")
        if len(parts) != 5:
            raise ValueError(f"bad master.idx line: {ln!r}")
        cik, name, form, date, fn = parts
        if forms is None or form.strip() in forms:
            out.append(IndexRow(int(cik), name.strip(), form.strip(), _date(date), fn.strip()))
    seal.check_record_dates([r.date_filed for r in out], "master.idx")
    return out


def parse_form(text: str, forms=WANTED) -> list[IndexRow]:
    out = []
    for ln in _body(text):
        if not ln.strip():
            continue
        m = re.match(r"^(\S+(?: \S+)*?)\s{2,}(.+?)\s{2,}(\d+)\s+(\d{4}-?\d{2}-?\d{2})\s+(edgar/\S+)\s*$", ln)
        if not m:
            raise ValueError(f"bad form.idx line: {ln!r}")
        form, name, cik, date, fn = m.groups()
        if forms is None or form in forms:
            out.append(IndexRow(int(cik), name.strip(), form, _date(date), fn))
    seal.check_record_dates([r.date_filed for r in out], "form.idx")
    return out


def index_url(year: int, q: int, kind: str = "master") -> str:
    return f"https://www.sec.gov/Archives/edgar/full-index/{year}/QTR{q}/{kind}.idx"
