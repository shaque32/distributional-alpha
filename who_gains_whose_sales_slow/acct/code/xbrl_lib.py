"""Minimal XBRL instance reader for the repair of filings missing from FSDS.

Same rules as the FSDS panel (code_reused/accounting.py): us-gaap tags OperatingIncomeLoss and the six revenue
tags; USD only; consolidated context only (no segment/scenario, entity identifier = filer); duration qtrs in
{1,3,4}; ddate (context end) = the filing's period of report. Duplicate values for one key with different values
-> conflict. Files are untrusted: DOCTYPE/ENTITY declarations are refused; parsed with ElementTree iterparse.
"""
import re
import datetime as dt
import xml.etree.ElementTree as ET
import io
from decimal import Decimal, InvalidOperation

O_TAG = "OperatingIncomeLoss"
R_TAGS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
          "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueGoodsNet", "SalesRevenueServicesNet"]
TAGS = [O_TAG] + R_TAGS
DEI_TAGS = ["DocumentType", "DocumentPeriodEndDate", "DocumentFiscalYearFocus", "DocumentFiscalPeriodFocus",
            "CurrentFiscalYearEndDate", "AmendmentFlag", "EntityCentralIndexKey"]
XBRLI = "http://www.xbrl.org/2003/instance"


class ParseError(Exception):
    pass


def _local(tag):
    if tag.startswith("{"):
        ns, _, ln = tag[1:].partition("}")
        return ns, ln
    return "", tag


def _date(s):
    return dt.date.fromisoformat(s.strip()[:10])


def parse_instance(data, filer_cik):
    """Return dict(dei=..., facts=[(tag, qtrs, end, value, custom_ns)], n_ctx, n_other_entity, n_dim_skipped)."""
    head = data[:20000].lower()
    if b"<!entity" in head or b"<!entity" in data[:300000].lower():
        raise ParseError("DOCTYPE/ENTITY refused")
    ctx, units, raw_facts, dei = {}, {}, [], {}
    cur = None
    stack = []
    try:
        for ev, el in ET.iterparse(io.BytesIO(data), events=("start", "end")):
            ns, ln = _local(el.tag)
            if ev == "start":
                stack.append(ln)
                continue
            stack.pop()
            if ns == XBRLI and ln == "context":
                cid = el.get("id")
                ident = None
                seg = False
                start = end = inst = None
                for c in el.iter():
                    cn, cl = _local(c.tag)
                    if cl == "identifier":
                        ident = (c.text or "").strip()
                    elif cl in ("segment", "scenario"):
                        seg = True
                    elif cl == "startDate":
                        start = (c.text or "").strip()
                    elif cl == "endDate":
                        end = (c.text or "").strip()
                    elif cl == "instant":
                        inst = (c.text or "").strip()
                ctx[cid] = dict(ident=ident, seg=seg, start=start, end=end, inst=inst)
                el.clear()
            elif ns == XBRLI and ln == "unit":
                uid = el.get("id")
                measures = [(c.text or "").strip() for c in el.iter() if _local(c.tag)[1] == "measure"]
                has_div = any(_local(c.tag)[1] == "divide" for c in el.iter())
                units[uid] = ("DIV" if has_div else (measures[0] if len(measures) == 1 else "MULTI"))
                el.clear()
            elif ns and ns != XBRLI:
                cref = el.get("contextRef")
                if cref is None:
                    continue
                if ln in DEI_TAGS and "dei" in ns.lower():
                    dei.setdefault(ln, []).append(((el.text or "").strip(), cref))
                elif ln in TAGS and el.get("{http://www.w3.org/2001/XMLSchema-instance}nil") != "true":
                    raw_facts.append((ln, ns, cref, el.get("unitRef"), (el.text or "").strip()))
    except ET.ParseError as e:
        raise ParseError(f"xml: {e}")
    facts, n_other, n_dim, n_unit = [], 0, 0, 0
    for ln, ns, cref, uref, txt in raw_facts:
        c = ctx.get(cref)
        if c is None or c["start"] is None or c["end"] is None:
            continue
        if units.get(uref) != "iso4217:USD":
            n_unit += 1
            continue
        if c["seg"]:
            n_dim += 1
            continue
        if re.sub(r"^0+", "", c["ident"] or "") != str(int(filer_cik)):
            n_other += 1
            continue
        try:
            s, e = _date(c["start"]), _date(c["end"])
            val = float(Decimal(txt))
        except (ValueError, InvalidOperation):
            continue
        days = (e - s).days
        qtrs = int(round(days / 91.3125))
        facts.append((ln, qtrs, e, val, "us-gaap" not in ns.lower()))
    # dei values from contexts without dimension (consolidated)
    d = {}
    for k, lst in dei.items():
        good = [v for v, cr in lst if cr in ctx and not ctx[cr]["seg"]]
        if good:
            d[k] = good[0]
    return dict(dei=d, facts=facts, n_ctx=len(ctx), n_other_entity=n_other, n_dim_skipped=n_dim, n_unit_skipped=n_unit)


def collapse(parsed, period):
    """Rows (tag, qtrs, n_rows, n_distinct, value, conflict, identical_dup, custom) for ddate == period, qtrs in 1,3,4."""
    per = _date(period)
    acc = {}
    for tag, q, end, val, custom in parsed["facts"]:
        if end != per or q not in (1, 3, 4):
            continue
        acc.setdefault((tag, q), []).append((val, custom))
    out = []
    for (tag, q), lst in acc.items():
        vals = sorted({v for v, _ in lst})
        conflict = len(vals) > 1
        out.append(dict(tag=tag, qtrs=q, n_rows=len(lst), n_distinct=len(vals),
                        value=float("nan") if conflict else vals[0], conflict=conflict,
                        identical_dup=(len(lst) > 1 and not conflict), custom=any(c for _, c in lst)))
    return out
