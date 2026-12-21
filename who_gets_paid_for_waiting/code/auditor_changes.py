"""For each row surviving the listing screen: later EDGAR filings by the same CIK (filing+0 to expiry+30d, never past 2018-12-31) that report an extension, termination or postponement. Only the matched redacted sentence is kept."""
import csv,json,re,sys,os,datetime as D
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_efts import *
P="/mnt/project-files/patient-buyer/data/"
rows=list(csv.DictReader(open(P+"securities_listed_rights_events.csv")))
BAD={17,30,48,75,86,105,116,122,138,139}
Q='"has extended" OR "extends rights offering" OR "announces extension" OR "extension of the rights offering" OR "extended the expiration" OR "terminated the rights offering" OR "termination of the rights offering" OR "cancelled the rights offering" OR "postponed the rights offering" OR "withdraws rights offering"'
PAT=r"(has|have|had|announced|announces|today|elected to|determined to|decided to)\s[^.]{0,60}\b(extend(ed|s)?|extension|terminat(e|ed|ion)|cancel(l?ed|s)?|postpone(d|ment)?|withdr[ae]wn?)\b[^.]{0,100}(rights offer|expiration|subscription (period|offer)|the offer\b)|\b(extends|terminates|cancels|postpones|withdraws)\b[^.]{0,60}(rights offer|expiration|subscription period)"
out=[]
for i,r in enumerate(rows):
    if i in BAD: continue
    s=r["filed"];e=min(D.date.fromisoformat(r["expiry"])+D.timedelta(30),D.date(2018,12,31)).isoformat()
    hits,tot=search(Q,s,e,ciks=r["cik"],maxn=100)
    rec=dict(row=i,name=r["name"],query_ok=tot is not None,candidates=len(hits),found=[])
    for fd,form,fid,_ in sorted(set(hits))[:12]:
        acc,fn=fid.split(":")
        if acc==r["accession"]: continue
        t=clean(get(f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{acc.replace('-','')}/{fn}"))
        for _,x in ctx(t,PAT,60,60,2):
            rec["found"].append(dict(date=fd,form=form,id=fid,text=x))
    out.append(rec)
json.dump(out,open(P+"auditor_offer_changes.json","w"),indent=1)
print("queried",len(out),"failed queries",sum(not o["query_ok"] for o in out),"rows with candidate filings",sum(o["candidates"]>0 for o in out),"rows with matched sentence",sum(bool(o["found"]) for o in out))
for o in out:
    if o["found"]:
        print("##",o["row"],o["name"][:30],rows[o["row"]]["expiry"])
        seen=set()
        for f in o["found"][:3]: print("   ",f["date"],f["form"],f["text"][:260])
