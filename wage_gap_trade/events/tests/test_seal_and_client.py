import datetime as dt

import pytest

from wgtevents import seal
from wgtevents.sec_client import RateLimiter, SecClient, SecClientError

UA = "Synthetic Tester tester@example.invalid"


def test_quarter_index_allowed_and_sealed():
    assert seal.check_url("https://www.sec.gov/Archives/edgar/full-index/2023/QTR4/master.idx") == dt.date(2023, 12, 31)
    assert seal.check_url("https://www.sec.gov/Archives/edgar/full-index/2003/QTR1/form.idx") == dt.date(2003, 3, 31)
    with pytest.raises(seal.SealedError):
        seal.check_url("https://www.sec.gov/Archives/edgar/full-index/2024/QTR1/master.idx")
    with pytest.raises(seal.SealedError):
        seal.check_url("https://www.sec.gov/files/dera/data/financial-statement-data-sets/2024q1.zip")
    assert seal.check_url("https://www.sec.gov/files/dera/data/financial-statement-data-sets/2009q1.zip")


@pytest.mark.parametrize("url", [
    "https://data.sec.gov/api/xbrl/frames/us-gaap/OperatingIncomeLoss/USD/CY2019Q1.json",
    "https://data.sec.gov/api/xbrl/companyfacts/CIK0001125376.json",
    "https://data.sec.gov/api/xbrl/companyconcept/CIK0001125376/us-gaap/Revenues.json",
    "https://data.sec.gov/submissions/CIK0001125376.json",
    "https://www.sec.gov/files/company_tickers_exchange.json",
    "https://efts.sec.gov/LATEST/search-index?q=%22Item%202.02%22",
    "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=1125376&type=8-K",
    "https://www.sec.gov/Archives/edgar/full-index/",
    "https://www.example.com/anything",
])
def test_blocked_or_unknown(url):
    with pytest.raises(seal.SealedError):
        seal.check_url(url)


def test_single_filing_rules():
    u = "https://www.sec.gov/Archives/edgar/data/1125376/000112537621000126/0001125376-21-000126.hdr.sgml"
    with pytest.raises(seal.SealedError):
        seal.check_url(u)  # no index-supplied date
    assert seal.check_url(u, dt.date(2021, 7, 28)) == dt.date(2021, 7, 28)
    with pytest.raises(seal.SealedError):
        seal.check_url(u, dt.date(2024, 1, 2))
    u24 = "https://www.sec.gov/Archives/edgar/data/1125376/000112537624000135/0001125376-24-000135-index.html"
    with pytest.raises(seal.SealedError):
        seal.check_url(u24, dt.date(2023, 12, 29))
    with pytest.raises(seal.SealedError):  # inconsistent date vs accession year
        seal.check_url(u, dt.date(2005, 1, 1))


def test_quarter_range_and_record_dates():
    qs = seal.quarter_range("2003Q1", "2023Q4")
    assert len(qs) == 84 and qs[0] == (2003, 1) and qs[-1] == (2023, 4)
    with pytest.raises(seal.SealedError):
        seal.quarter_range("2023Q1", "2024Q1")
    with pytest.raises(seal.SealedError):
        seal.check_record_dates([dt.date(2023, 12, 29), dt.date(2024, 1, 2)], "x")


class FakeTransport:
    def __init__(self, responses):
        self.responses, self.calls = responses, []

    def __call__(self, url, headers):
        self.calls.append((url, headers))
        r = self.responses.get(url)
        if isinstance(r, list):
            return r.pop(0)
        return r if r else (404, b"")


def test_client_requires_ua(tmp_path, monkeypatch):
    monkeypatch.delenv("SEC_UA", raising=False)
    with pytest.raises(SecClientError):
        SecClient(str(tmp_path))
    with pytest.raises(SecClientError):
        SecClient(str(tmp_path), ua="nobody")


def test_client_refuses_before_network_and_before_cache(tmp_path):
    t = FakeTransport({})
    c = SecClient(str(tmp_path), ua=UA, transport=t, sleep=lambda s: None)
    sealed = "https://www.sec.gov/Archives/edgar/full-index/2024/QTR1/master.idx"
    p = c.cache_path(sealed)
    import os
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(b"planted sealed content")
    with pytest.raises(seal.SealedError):
        c.get(sealed)
    assert t.calls == []


def test_client_caches_and_sends_ua(tmp_path):
    url = "https://www.sec.gov/Archives/edgar/full-index/2021/QTR3/master.idx"
    t = FakeTransport({url: [(503, b""), (200, b"hello")]})
    c = SecClient(str(tmp_path), ua=UA, transport=t, sleep=lambda s: None)
    assert c.get(url) == b"hello"
    assert c.get(url) == b"hello"
    assert len(t.calls) == 2 and t.calls[0][1]["User-Agent"] == UA
    off = SecClient(str(tmp_path), offline=True)
    assert off.get(url) == b"hello"


def test_client_stops_on_403(tmp_path):
    url = "https://www.sec.gov/Archives/edgar/full-index/2021/QTR3/master.idx"
    c = SecClient(str(tmp_path), ua=UA, transport=FakeTransport({url: (403, b"")}), sleep=lambda s: None)
    with pytest.raises(SecClientError):
        c.get(url)


def test_rate_limiter_spacing():
    t = [0.0]
    sleeps = []

    def clock():
        return t[0]

    def sleep(s):
        sleeps.append(s)
        t[0] += s
    rl = RateLimiter(5.0, clock=clock, sleep=sleep)
    stamps = []
    for _ in range(6):
        rl.wait()
        stamps.append(t[0])
    gaps = [b - a for a, b in zip(stamps, stamps[1:])]
    assert all(g >= 0.2 - 1e-12 for g in gaps)
    with pytest.raises(ValueError):
        RateLimiter(11)
