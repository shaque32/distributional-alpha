"""Build the release list from the saved BLS P&C archive index page (raw/bls_pc/index/prod_archive.htm).
Keeps only prod2_MMDDYYYY links dated 2010-01-01..2018-12-31. Run: python3 -I macro/code/list_releases.py"""
import csv, re, sys, hashlib, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
idx = ROOT / "raw/bls_pc/index/prod_archive.htm"
html = idx.read_bytes()
txt = html.decode("utf-8", "replace")
pat = re.compile(r'<a href="(/news\.release/archives/prod2_(\d{2})(\d{2})(\d{4})\.htm)">([^<]*)</a>')
rows = {}
for m in pat.finditer(txt):
    path, mm, dd, yyyy, title = m.groups()
    d = f"{yyyy}-{mm}-{dd}"
    if "2010-01-01" <= d <= "2018-12-31":
        rows[d] = dict(release_date=d, title=title.strip(), htm_url="https://www.bls.gov" + path,
                       pdf_url="https://www.bls.gov" + path[:-4] + ".pdf")
out = ROOT / "macro/release_list.csv"
with out.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["release_date", "title", "htm_url", "pdf_url", "index_sha256"])
    w.writeheader()
    for d in sorted(rows):
        w.writerow({**rows[d], "index_sha256": hashlib.sha256(html).hexdigest()})
print(len(rows), "releases listed ->", out)
