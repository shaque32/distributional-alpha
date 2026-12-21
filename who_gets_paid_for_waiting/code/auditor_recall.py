"""Independent recall test, years drawn by random.Random(20261221).sample(range(2007,2019),2). Route A: exchange-filed Form 25-NSE whose security class is a subscription right. Route B: Form 8-A12B registering subscription rights. Neither uses prospectus text search."""
import sys,os,re,json,csv,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_efts import *
P="/mnt/project-files/patient-buyer/data/"
yrs=sorted(random.Random(20261221).sample(range(2007,2019),2))
out=dict(years=yrs,nse=[],a12=[])
def url(fid):
    acc,fn=fid.split(":");return f"https://www.sec.gov/Archives/edgar/data/{{}}/{acc.replace('-','')}/{fn}"
import urllib.parse
def hits(q,y,f):
    p=dict(q=q,dateRange="custom",startdt=f"{y}-01-01",enddt=f"{y}-12-31",forms=f);frm=0;H=[]
    while True:
        d=json.loads(get("https://efts.sec.gov/LATEST/search-index?"+urllib.parse.urlencode({**p,"from":frm})))
        h=d["hits"]["hits"];H+=h;frm+=len(h)
        if not h or frm>=d["hits"]["total"]["value"]: return H
def doc(h,cik):
    acc,fn=h["_id"].split(":")
    return get(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-','')}/{fn}")
for y in yrs:
    for h in hits('"rights"',y,"25-NSE"):
        s=h["_source"]
        t=doc(h,s["ciks"][0])
        d=re.findall(r"<descriptionClassSecurity>(.*?)</descriptionClassSecurity>",t,re.S)
        if not d: d=re.findall(r"descriptionClassSecurity>(.*?)<",t,re.S)
        out["nse"].append(dict(year=y,date=s["file_date"],ciks=s["ciks"],names=s["display_names"],desc=[red(clean(x)) for x in d],id=h["_id"]))
    seen=set()
    for q in ('"subscription rights"','"rights to purchase"'):
        for h in hits(q,y,"8-A12B"):
            if h["_id"].split(":")[0] in seen: continue
            seen.add(h["_id"].split(":")[0]);s=h["_source"]
            t=clean(doc(h,s["ciks"][0]))
            pill=len(re.findall(r"rights agreement|preferred (stock|share) purchase right|stockholder protection|shareholder rights plan|tax benefit",t,re.I))
            sub=ctx(t,r"subscription rights?|rights? to subscribe|rights offering",60,80,2)
            out["a12"].append(dict(year=y,date=s["file_date"],ciks=s["ciks"],names=s["display_names"],pill=pill,sub=[x for _,x in sub],id=h["_id"]))
json.dump(out,open(P+"auditor_recall_raw.json","w"),indent=1)
for x in out["nse"]:
    if re.search("right",str(x["desc"]),re.I) and not re.search("preferred (stock|share) purchase|purchase rights",str(x["desc"]),re.I): print("NSE",x["year"],x["date"],x["names"][0][:45],x["desc"])
for x in out["a12"]:
    if x["pill"]==0 and x["sub"]: print("8A",x["year"],x["date"],x["names"][0][:45],x["sub"][0][:130])
