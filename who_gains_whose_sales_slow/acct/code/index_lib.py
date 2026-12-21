"""Parse EDGAR full-index form.idx files saved in raw/edgar/xbrl/_fullindex (2010Q1..2018Q4)."""
import os, re
import pandas as pd

IDX_DIR = "/home/user/wgs/raw/edgar/xbrl/_fullindex"
SEAL = pd.Timestamp("2019-03-29")


def parse_idx(path):
    with open(path, encoding="latin-1") as fh:
        lines = fh.read().split("\n")
    h = next(i for i, l in enumerate(lines) if l.startswith("Form Type"))
    hd = lines[h]
    c_name = hd.index("Company Name")
    rx = re.compile(r"^(.*?)\s+(\d+)\s+(\d{4}-\d{2}-\d{2})\s+(edgar/\S+)\s*$")
    rows = []
    for l in lines[h + 2:]:
        m = rx.match(l)
        if not m:
            continue
        head = m.group(1)
        rows.append((head[:c_name].strip(), head[c_name:].strip(), m.group(2), m.group(3), m.group(4)))
    d = pd.DataFrame(rows, columns=["form", "name", "cik", "filed", "path"])
    d["cik"] = pd.to_numeric(d["cik"], errors="coerce").astype("Int64")
    d["filed"] = pd.to_datetime(d["filed"], format="%Y-%m-%d", errors="coerce")
    d["adsh"] = d["path"].str.extract(r"/([0-9]{10}-[0-9]{2}-[0-9]{6})\.txt$", expand=False)
    return d


def load_all(idx_dir=IDX_DIR):
    frames = []
    for f in sorted(os.listdir(idx_dir)):
        m = re.fullmatch(r"form_(\d{4})Q([1-4])\.idx", f)
        if not m:
            continue
        d = parse_idx(os.path.join(idx_dir, f))
        d["idx_quarter"] = f"{m.group(1)}q{m.group(2)}"
        frames.append(d)
    d = pd.concat(frames, ignore_index=True)
    if (d["filed"] >= SEAL).any():
        raise SystemExit("refusing: index row dated on/after seal date")
    return d
