"""Parse the Felten, Raj and Seamans (2023) LM-AIOE occupation appendix (arXiv 2303.01157v2) from the PDF.

Source: "FULL LIST OF OCCUPATIONS SORTED BY LANGUAGE MODELING EXPOSURE SCORE" (774 rows: Rank, SOC Code,
Occupation Title, Language Modeling AIOE). CC BY 4.0. Text is extracted with poppler `pdftotext -layout`; each row
starts with rank and SOC code and ends with the score; a title that wraps continues on the next indented line.
Checks: PDF sha256 equals the licence record, 774 rows, ranks 1..774 contiguous, 774 distinct SOC codes, scores
non-increasing in rank. Any failure raises; nothing is written on failure.

    python -m src.round4.exposure.felten
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

from src.round4.common import root, sha256_file

PDF = "data/raw/felten_2303.01157/2303.01157v2.pdf"
PDF_SHA256 = "8ecd70d65e875b817cded2b13bb4e668d196a4ef737c2411ddda32f56a17ad2b"
OUT = "round4/exposure/felten_lm_aioe_occ.csv"
N_ROWS = 774
HEADER = "FULL LIST OF OCCUPATIONS"
ROW = re.compile(r"^\s*(\d{1,3})\s+(\d{2}-\d{4})\s+(.*?)\s+(-?\d\.\d{3})\s*$")
ROW_NOSCORE = re.compile(r"^\s*(\d{1,3})\s+(\d{2}-\d{4})\s+(.*\S)\s*$")
CONT = re.compile(r"^\s{4,}([A-Za-z(].*\S)\s*$")
PAGENO = re.compile(r"^\s*\d{1,3}\s*$")


class ParseError(Exception):
    pass


def pdf_text(pdf: Path) -> str:
    r = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True)
    return r.stdout


def parse_text(text: str) -> pd.DataFrame:
    lines = text.splitlines()
    try:
        start = next(i for i, ln in enumerate(lines) if HEADER in ln)
    except StopIteration:
        raise ParseError("appendix header not found")
    rows: list[dict] = []
    pending: dict | None = None  # a row whose score has not been seen yet (title wrapped before score)
    for ln in lines[start + 1:]:
        if not ln.strip() or PAGENO.match(ln):
            continue
        m = ROW.match(ln)
        if m:
            if pending is not None:
                raise ParseError(f"row {pending['rank']} has no score")
            rows.append({"rank": int(m[1]), "soc2010": m[2], "title": m[3].strip(), "score": float(m[4])})
            continue
        m2 = ROW_NOSCORE.match(ln)
        if m2 and rows is not None and re.match(r"^\s*\d", ln):
            if pending is not None:
                raise ParseError(f"row {pending['rank']} has no score")
            pending = {"rank": int(m2[1]), "soc2010": m2[2], "title": m2[3].strip(), "score": None}
            continue
        c = CONT.match(ln)
        if c and (rows or pending):
            frag = c[1]
            sm = re.match(r"^(.*?)\s+(-?\d\.\d{3})$", frag)
            if pending is not None and sm:
                pending["title"] += " " + sm[1].strip()
                pending["score"] = float(sm[2])
                rows.append(pending)
                pending = None
            elif pending is not None:
                pending["title"] += " " + frag
            else:
                rows[-1]["title"] += " " + frag
            continue
        # header lines of each page ("Rank SOC Code ...", "Language", "Modeling", "AIOE") are skipped
        if re.search(r"Rank|SOC|Code|Language|Modeling|AIOE|Occupation Title|SORTED BY", ln):
            continue
        raise ParseError(f"unparsed line in appendix: {ln!r}")
    if pending is not None:
        raise ParseError("last row has no score")
    df = pd.DataFrame(rows)
    return df


def check(df: pd.DataFrame) -> None:
    if len(df) != N_ROWS:
        raise ParseError(f"{len(df)} rows, expected {N_ROWS}")
    if df["rank"].tolist() != list(range(1, N_ROWS + 1)):
        raise ParseError("ranks are not 1..774 in order")
    if df["soc2010"].nunique() != N_ROWS:
        raise ParseError("SOC codes are not distinct")
    if not (df["score"].diff().dropna() <= 1e-12).all():
        raise ParseError("scores are not non-increasing in rank")


def build(rt: Path | None = None) -> pd.DataFrame:
    rt = root(rt)
    pdf = rt / PDF
    if sha256_file(pdf) != PDF_SHA256:
        raise ParseError("PDF sha256 differs from the licence record")
    df = parse_text(pdf_text(pdf))
    check(df)
    df["title"] = df["title"].str.replace(r"\s+", " ", regex=True)
    return df[["rank", "soc2010", "title", "score"]]


def main() -> int:
    rt = root()
    df = build(rt)
    out = rt / OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False, float_format="%.3f")
    print(f"rows {len(df)}; wrote {OUT}")
    for r in (1, 33, 36, 100, 400, 773, 774):
        x = df[df["rank"] == r].iloc[0]
        print(f"spot rank {r}: {x.soc2010} | {x.title} | {x.score:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
