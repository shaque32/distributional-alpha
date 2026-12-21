"""Extract footnote text below Table 4 from original monthly PDFs (two-column aware: left column lines first, then right column).
Legend lines ('... No Transactions', '(**) Less than', 'Note: Details') are dropped. Writes data/_footnotes.json. Run: python3 -I code/extract_footnotes.py"""
import json, re, glob, os
import pdfplumber
ROOT="/home/user/distributional-alpha/top_income_nowcast"; RAW=f"{ROOT}/sources/raw/mts"
rows=json.load(open(f"{ROOT}/data/_extract_raw.json"))
LEG=re.compile(r"^(\.\.\.\s*No Transaction|\(\*\s*\*\)\s*Less than|Note:\s*Details|Note:\s*Throughout)",re.I)
out={}
for r in rows:
    pg=pdfplumber.open(f"{RAW}/{r['file']}").pages[r["page"]-1]
    words=pg.extract_words(x_tolerance=1.5,keep_blank_chars=False)
    off=[w for w in words if re.search(r"ff-?[Bb]udget",w["text"])]
    # last 'Off-budget' row bottom (table row); fall back on 'Total' row of Off-budget
    if not off: out[r["file"]]=None; continue
    y0=max(w["bottom"] for w in off)
    below=[w for w in words if w["top"]>y0+1]
    # group by line
    lines={}
    for w in below: lines.setdefault(round(w["top"]/2.5),[]).append(w)
    left=[];right=[]
    for k in sorted(lines):
        ws=sorted(lines[k],key=lambda w:w["x0"])
        # split at gap > 20pt after x>200
        cut=None
        for a,b in zip(ws,ws[1:]):
            if b["x0"]-a["x1"]>20 and a["x1"]>200: cut=b["x0"]; break
        L=[w for w in ws if cut is None or w["x0"]<cut]; R=[w for w in ws if cut is not None and w["x0"]>=cut]
        lt=" ".join(w["text"] for w in L); rt=" ".join(w["text"] for w in R)
        if lt and not re.fullmatch(r"\d{1,2}",lt): left.append(lt)
        if rt: right.append(rt)
    txt=[t for t in left+right if not LEG.match(t)]
    out[r["file"]]=" ".join(txt)
    print(r["file"],"::",out[r["file"]][:1500]); print()
json.dump(out,open(f"{ROOT}/data/_footnotes.json","w"),indent=1)
