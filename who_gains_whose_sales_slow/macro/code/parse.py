"""Parse the nonfinancial corporate sector table from every saved BLS Productivity and Costs release.

Inputs (saved, untrusted): raw/bls_pc/prod2_MMDDYYYY.htm listed in macro/release_list.csv.
Outputs: macro/release_rows.csv     every quarterly row of the YoY section of every parsed release
         macro/table_check_log.csv  per-release heading / header / units / footer-date checks
Run from /home/user/wgs:  python3 -I macro/code/parse.py
No network access. Values are copied as published (strings), never imputed.
"""
import csv, hashlib, pathlib, re, datetime

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "raw/bls_pc"
OUT = ROOT / "macro"

COLS = ["output_per_hour", "output", "employee_hours", "hourly_comp", "real_hourly_comp",
        "ulc", "unit_nonlabor_costs", "total_unit_cost", "unit_profits", "deflator"]

# Column-header blocks (whitespace collapsed, lines joined by "|") that were inspected by hand and verified to
# list the ten columns in the order of COLS. Any other header is logged and the release is not used.
ACCEPTED_HEADERS = {
    # 2010-2016 style: "Output per all-employee hour ... Employee hours ..."
    "Real Unit|Output Hourly hourly non- Total Unit Implicit|Year per all- compen- compen- Unit labor unit pro- price|"
    "and employee Employee sation sation labor costs cost fits deflator|"
    "quarter hour Output hours (1) (2) costs (6) (7) (8) (4)": "A_output_per_all_employee_hour",
    # early-2010 style (Feb-Jun 2010; rows oldest first, revision flag printed before the value)
    "Output Hourly Real Unit Total Unit Implicit|Year per all- compen- hourly Unit non- unit pro- price|"
    "and employee Employee sation compen- labor labor costs fits deflator|"
    "quarter hour Output hours (1) sation(2) costs costs(6) (7) (8) (4)": "C_2010_oldest_first",
    # 2017-2018 style: "Labor productivity ... Hours worked ..."
    "Real|Hourly hourly Unit Total Implicit|Year Labor compen- compen- Unit nonlabor unit Unit price|"
    "and produc- Hours sation sation labor costs costs profits deflator|"
    "quarter tivity Output worked (1) (2) costs (6) (7) (8) (4)": "B_labor_productivity_hours_worked",
}

HEAD_RE = re.compile(r"^\s*Table\s+(\w+)\.\s*Nonfinancial corporate sector:", re.I)
YOY_RE = re.compile(r"Percent change from corresponding quarter of previous year", re.I)
QOQ_RE = re.compile(r"Percent change from previous quarter at annual rate", re.I)
IDX_RE = re.compile(r"Indexes\s+\d{4}\s*=\s*100", re.I)
ROW_RE = re.compile(r"^\s*(?:(\d{4})\s+)?(ANNUAL|IV|III|II|I)\s+(.*)$")
NUM_RE = re.compile(r"^-?\d+(?:\.\d+)?$")
QNUM = {"I": 1, "II": 2, "III": 3, "IV": 4}
MONTHS = "January February March April May June July August September October November December".split()


def parse_values(rest):
    """Return list of (value_str, flag_str) from the text after the quarter label, or None if malformed."""
    toks = rest.split()
    vals = []
    for t in toks:
        if NUM_RE.match(t):
            vals.append([t, ""])
        elif re.fullmatch(r"[a-z]", t) and vals:   # r = revised, c = corrected (Dec 2012 reissue), etc.
            vals[-1][1] += t
        elif re.fullmatch(r"[a-z]-?\d+(?:\.\d+)?", t):   # 2010 layout: flag printed before the value, "r-6.4"
            vals.append([t[1:], t[0]])
        else:
            return None, t
    return vals, None


def parse_release(path):
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    lines = raw.decode("latin-1").replace("\r", "").split("\n")
    chk = {"file": path.name, "sha256": sha, "table_found": False, "table_number": "", "heading": "",
           "heading_ok": False, "header_variant": "", "header_ok": False, "yoy_section_found": False,
           "footer_date": "", "footer_date_ok": False, "flags_seen": "", "bad_tokens": "", "n_yoy_quarter_rows": 0,
           "problems": ""}
    start = next((i for i, l in enumerate(lines) if HEAD_RE.match(l)), None)
    if start is None:
        chk["problems"] = "no nonfinancial corporate sector table"
        return chk, []
    chk["table_found"] = True
    chk["table_number"] = HEAD_RE.match(lines[start]).group(1)
    end = next(i for i in range(start, len(lines)) if "</PRE>" in lines[i].upper())
    block = lines[start:end]
    # heading = lines up to the first line that does not look like heading continuation
    heading = " ".join(l.strip() for l in block[:2])
    chk["heading"] = heading
    h = heading.lower()
    chk["heading_ok"] = ("nonfinancial corporate sector" in h and "unit profits" in h and "seasonally adjusted" in h
                         and "unit labor costs" in h)
    dash = next(i for i, l in enumerate(block) if l.strip().startswith("-----"))
    hdr = "|".join(" ".join(l.split()) for l in block[2:dash] if l.strip())
    chk["header_variant"] = ACCEPTED_HEADERS.get(hdr, "UNRECOGNIZED: " + hdr)
    chk["header_ok"] = hdr in ACCEPTED_HEADERS
    # footer date
    for l in block:
        if not l.strip().startswith("See footnotes following Table"):
            continue
        m = re.search(r"(" + "|".join(MONTHS) + r")\s+(\d{1,2}),\s+(\d{4})", l)
        if m:
            d = datetime.date(int(m.group(3)), MONTHS.index(m.group(1)) + 1, int(m.group(2)))
            chk["footer_date"] = d.isoformat()
    section = None
    year = None
    rows, flags, bad = [], set(), []
    for l in block[dash:]:
        if YOY_RE.search(l):
            section = "yoy"; chk["yoy_section_found"] = True; year = None; continue
        if QOQ_RE.search(l):
            section = "qoq"; continue
        if IDX_RE.search(l):
            section = "idx"; continue
        if l.strip().startswith("-----"):
            section = None; continue
        if section != "yoy":
            continue
        m = ROW_RE.match(l)
        if not m:
            if l.strip() and not l.strip().startswith("---"):
                bad.append(l.strip())
            continue
        if m.group(1):
            year = int(m.group(1))
        label = m.group(2)
        vals, badtok = parse_values(m.group(3))
        if vals is None or len(vals) != len(COLS):
            bad.append(l.rstrip())
            continue
        for v in vals:
            if v[1]:
                flags.add(v[1])
        if label == "ANNUAL":
            continue
        rows.append({"reference_quarter": f"{year}Q{QNUM[label]}", "vals": vals, "row_text": l.rstrip()})
    chk["flags_seen"] = "".join(sorted(flags))
    chk["bad_tokens"] = " || ".join(bad)
    chk["n_yoy_quarter_rows"] = len(rows)
    probs = []
    if not chk["heading_ok"]: probs.append("heading")
    if not chk["header_ok"]: probs.append("columns")
    if not chk["yoy_section_found"]: probs.append("no YoY section")
    if bad: probs.append("unparsed lines")
    if chk["table_number"] != "6": probs.append("table number " + chk["table_number"])
    chk["problems"] = "; ".join(probs)
    return chk, rows


def main():
    rel = list(csv.DictReader(open(OUT / "release_list.csv")))
    out_rows, checks = [], []
    for r in rel:
        f = RAW / pathlib.Path(r["htm_url"]).name
        chk, rows = parse_release(f)
        chk["release_date"] = r["release_date"]
        chk["footer_date_ok"] = chk["footer_date"] == r["release_date"]
        if chk["table_found"] and not chk["footer_date_ok"]:
            chk["problems"] = "; ".join(x for x in [chk["problems"], "footer date"] if x)
        checks.append(chk)
        usable = chk["table_found"] and not chk["problems"]
        for k, row in enumerate(rows):
            d = {"release_date": r["release_date"], "release_url": r["htm_url"], "table_number": chk["table_number"],
                 "header_variant": chk["header_variant"], "row_position": k + 1,
                 "reference_quarter": row["reference_quarter"], "table_checks_ok": usable}
            for c, (v, fl) in zip(COLS, row["vals"]):
                d[c] = v
                d[c + "_flag"] = fl
            d["any_revised_flag"] = any(fl for _, fl in row["vals"])
            d["row_text"] = row["row_text"]
            d["sha256"] = chk["sha256"]
            out_rows.append(d)
    fields = (["release_date", "release_url", "table_number", "header_variant", "row_position", "reference_quarter",
               "table_checks_ok"] + [x for c in COLS for x in (c, c + "_flag")] + ["any_revised_flag", "row_text",
                                                                                      "sha256"])
    with open(OUT / "release_rows.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(out_rows)
    cf = ["release_date", "file", "sha256", "table_found", "table_number", "heading", "heading_ok", "header_variant",
          "header_ok", "yoy_section_found", "footer_date", "footer_date_ok", "flags_seen", "bad_tokens",
          "n_yoy_quarter_rows", "problems"]
    with open(OUT / "table_check_log.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cf); w.writeheader(); w.writerows(checks)
    n_ok = sum(1 for c in checks if c["table_found"] and not c["problems"])
    print(f"releases: {len(checks)}; table found: {sum(c['table_found'] for c in checks)}; all checks ok: {n_ok}; "
          f"YoY quarterly rows: {len(out_rows)}")
    for c in checks:
        if c["problems"]:
            print("  PROBLEM", c["release_date"], c["problems"], c["header_variant"][:200], c["bad_tokens"][:200])


if __name__ == "__main__":
    main()
