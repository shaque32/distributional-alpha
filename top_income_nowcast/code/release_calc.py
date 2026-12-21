"""Compute the 'normally released on the Nth workday of the following month' date for each June/September MTS, using the rule printed
in each statement's own Introduction (N differs by era), and compare with PDF CreationDate (weak metadata evidence).
Federal holidays: standard statutory list (+ observed rules). Special closures only matter outside Jul/Oct so are omitted.
Run: python3 -I code/release_calc.py -> data/_release_calc.json"""
import datetime as dt, json, subprocess, re, zoneinfo
ROOT="/home/user/distributional-alpha/top_income_nowcast"
def nth_weekday(y,m,wd,n):
    d=dt.date(y,m,1); d+=dt.timedelta((wd-d.weekday())%7); return d+dt.timedelta(7*(n-1))
def last_weekday(y,m,wd):
    d=dt.date(y+(m==12),(m%12)+1,1)-dt.timedelta(1)
    while d.weekday()!=wd: d-=dt.timedelta(1)
    return d
def observed(d):
    if d.weekday()==5: return d-dt.timedelta(1)
    if d.weekday()==6: return d+dt.timedelta(1)
    return d
def holidays(y):
    h={observed(dt.date(y,1,1)),observed(dt.date(y,7,4)),observed(dt.date(y,11,11)),observed(dt.date(y,12,25)),
       nth_weekday(y,2,0,3),last_weekday(y,5,0),nth_weekday(y,9,0,1),nth_weekday(y,10,0,2),nth_weekday(y,11,3,4)}
    if y>=1986: h.add(nth_weekday(y,1,0,3))
    return h
def nth_workday(y,m,n):
    d=dt.date(y,m,1); c=0
    H=holidays(y)|holidays(y+1)|holidays(y-1)
    while True:
        if d.weekday()<5 and d not in H:
            c+=1
            if c==n: return d
        d+=dt.timedelta(1)
def rule_n(y,m):
    if y<=1985 : return 17 if (y,m)<=(1985,9) else 15
    if y<=1999 : return 15
    if y<=2002 : return 14
    if (y,m)==(2003,6): return 13
    if (y,m)==(2003,9): return 12
    return 8
out={}
for y in range(1985,2019):
    for m in (6,9):
        n=rule_n(y,m); nm=m+1
        d=nth_workday(y,nm,n)
        rec={"rule_n":n,"rule_date":d.isoformat()}
        f=f"{ROOT}/sources/raw/mts/mts{m:02d}{y%100:02d}.pdf"
        try:
            ci=subprocess.run(["pdfinfo","-isodates",f],capture_output=True,text=True).stdout
            mm=re.search(r"CreationDate:\s+(\S+)",ci)
            if mm:
                c=dt.datetime.fromisoformat(mm.group(1).replace("Z","+00:00"))
                rec["pdf_creation_utc"]=c.isoformat(); et=c.astimezone(zoneinfo.ZoneInfo("America/New_York")); rec["pdf_creation_et"]=et.isoformat()
                rec["pdf_minus_rule_days"]=(et.date()-d).days
        except Exception as e: pass
        out[f"{y}-{m:02d}"]=rec
json.dump(out,open(f"{ROOT}/data/_release_calc.json","w"),indent=1)
for k,v in out.items(): print(k,v["rule_n"],v["rule_date"],v.get("pdf_creation_et","")[:16],v.get("pdf_minus_rule_days",""))
# self-check: Special Notice in Sept 1985 statement said Oct 1985 statement scheduled Nov 22, 1985 (15th workday)
print("selfcheck Oct 1985 15th workday of Nov 1985:",nth_workday(1985,11,15))
