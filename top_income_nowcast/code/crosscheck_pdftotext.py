"""Independent cross-check: compare extracted values with pdftotext -layout tokens on the Table 4 page.
Reports where pdftotext token != extracted value (i.e., a glued footnote digit was dropped). Run: python3 -I code/crosscheck_pdftotext.py"""
import json, re, subprocess
ROOT="/home/user/distributional-alpha/top_income_nowcast"
rows=json.load(open(f"{ROOT}/data/_extract_raw.json"))
for r in rows:
    f=r["file"]
    t=subprocess.run(["pdftotext","-layout","-f",str(r["page"]),"-l",str(r["page"]),f"{ROOT}/sources/raw/mts/{f}","-"],capture_output=True,text=True).stdout
    out=[]
    for name,key in (("W","withheld_musd"),("O","other_musd")):
        s=f"{r[key]:,}"
        toks=re.findall(r"[\d,]*"+re.escape(s)+r"(?![\d,])",t)
        toks=[x for x in toks if x.endswith(s)]
        first=toks[0] if toks else None
        out.append(f"{name}={s} pdftotext_token={first}")
    print(f, *out)
