"""Print OCR text lines for Table 4 Individual income taxes block from bound-volume scans (sources/raw/mts_vol).
Run: python3 -I code/extract_vol.py  -> writes data/_vol_ocr_lines.json. Values must be verified visually (see logs/MTS_TRACE.md)."""
import re, json, subprocess
ROOT="/home/user/distributional-alpha/top_income_nowcast"
VOL=f"{ROOT}/sources/raw/mts_vol"
PAGES={ # (volume file, pdf page of Table 4, year, month)
 "vol-17-mts-oct84-sep85.pdf":[(266,1985,6),(374,1985,9)],
 "vol-18-mts-oct85-sep86.pdf":[(262,1986,6),(358,1986,9)],
 "vol-19-mts-oct86-sep87.pdf":[(262,1987,6),(358,1987,9)],
 "vol-20-mts-oct87-sep88.pdf":[(262,1988,6),(358,1988,9)],
 "vol-21-mts-oct88-sep89.pdf":[(262,1989,6),(358,1989,9)],
 "vol-22-mts-oct89-sep91.pdf":[(262,1990,6),(358,1990,9),(646,1991,6),(744,1991,9)],
 "vol-23-mts-oct91-sep93.pdf":[(266,1992,6),(362,1992,9),(650,1993,6),(746,1993,9)],
 "vol-24-mts-oct93-sep95.pdf":[(262,1994,6),(358,1994,9),(646,1995,6),(742,1995,9)],
 "vol-25-mts-oct95-sep96-hc.pdf":[(255,1996,6),(360,1996,9)],
 "vol-26-mts-oct96-sep97-ks.pdf":[(262,1997,6),(359,1997,9)],
}
res=[]
for v,lst in PAGES.items():
    for pg,y,m in lst:
        t=subprocess.run(["pdftotext","-layout","-f",str(pg),"-l",str(pg),f"{VOL}/{v}","-"],capture_output=True,text=True).stdout
        lines=t.split("\n")
        blk=[]
        for i,l in enumerate(lines):
            if re.search(r"Individual income taxes:|Individual Income taxes:|Individual income\s*taxes",l,re.I) and not blk:
                blk=lines[i:i+9]
        res.append({"vol":v,"pdf_page":pg,"year":y,"month":m,"title":lines[0].strip(),"block":[b.rstrip()[:200] for b in blk]})
        print(v,pg,y,m,"|",lines[0].strip()[:90]); [print("   ",b.rstrip()[:170]) for b in blk]
json.dump(res,open(f"{ROOT}/data/_vol_ocr_lines.json","w"),indent=1)
