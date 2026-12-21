"""Domestic nonfinancial operating-company screen. Each rule returns a reason string or None (pass).
Applied to PRE-EVENT attributes (header/sub.txt values as of a filing accepted before the event)."""
from __future__ import annotations

import re

US_STATES = set("""AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ
NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY""".split())
SHELL_NAME = re.compile(r"\b(ACQUISITION\s+CORP(ORATION)?|BLANK\s+CHECK|SPAC|CAPITAL\s+TRUST|FUND|ETF|"
                        r"TRUST\s+(SERIES|UNITS?)|DEPOSITARY|ADR|LIQUIDATING)\b", re.I)


def rule_domestic(a: dict):
    inc = (a.get("countryinc") or "").upper()
    if inc and inc != "US":
        return "foreign_incorporation"
    if not inc and (a.get("state_inc") or "").upper() not in US_STATES:
        return "incorporation_not_us_state_or_unknown"
    ba_c = (a.get("countryba") or "").upper()
    if ba_c and ba_c != "US":
        return "foreign_business_address"
    if not ba_c and (a.get("ba_state") or "").upper() not in US_STATES:
        return "business_address_not_us_or_unknown"
    return None


def rule_nonfinancial(a: dict):
    sic = a.get("sic")
    if sic in (None, "", 0):
        return "sic_missing"
    sic = int(sic)
    if 6000 <= sic <= 6799:
        return "financial_sic_6000_6799"
    if sic in (9995, 8888, 9721):  # non-operating establishments, foreign governments, intl affairs
        return "nonoperating_sic"
    return None


def rule_operating(a: dict):
    if a.get("shell_flag"):
        return "shell_company_flag"
    if SHELL_NAME.search(a.get("name") or ""):
        return "name_indicates_fund_spac_trust_or_adr"
    if a.get("form", "").startswith(("20-F", "40-F", "6-K", "N-", "10-D")):
        return "non_operating_or_foreign_form"
    return None


RULES = (("domestic", rule_domestic), ("nonfinancial", rule_nonfinancial), ("operating", rule_operating))


def screen(a: dict):
    """Return (passed: bool, first_failure_reason or None, all_reasons list)."""
    reasons = [f"{n}:{r}" for n, f in RULES if (r := f(a))]
    return (not reasons), (reasons[0] if reasons else None), reasons
