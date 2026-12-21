"""All 148 rows: machine screen of the prospectus for (1) statements that the rights will NOT be listed, (2) missing listing statement, (3) CSV record/expiry date absent from the text. Flags go to hand review; no raw text kept."""
import csv,json,re,sys,os,datetime as D
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
P="/mnt/project-files/patient-buyer/data/"
rows=list(csv.DictReader(open(P+"securities_listed_rights_events.csv")))
out=[]
for i,r in enumerate(rows):
    assert r["filed"]<="2018-12-31"
    acc=r["accession"];u=f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{acc.replace('-','')}/{acc}.txt"
    raw=get(u);body=raw[raw.find("<DOCUMENT>"):];t=clean(body[:body.find("</DOCUMENT>")])
    def has(d):
        x=D.date.fromisoformat(d);m=x.strftime("%B")
        return len(re.findall(rf"{m}\s+{x.day}\s*,?\s*{x.year}|{m}\s+{x.day}(?!\d)",t,re.I))
    nl=ctx(t,r"rights[^.]{0,160}(will not be|not be|are not|not been|not intend to|not currently)[^.]{0,30}\b(listed|list|listing|quoted|traded on)\b|no application[^.]{0,120}rights|not (apply|applied) to list[^.]{0,60}rights",150,120,4)
    nt=ctx(t,r"(rights|subscription rights) (are|will be|is) non-?\s?transferable|rights (are|will) not (be )?transferable",100,80,2)
    yl=ctx(t,r"rights[^.]{0,220}(New York Stock Exchange|NYSE|Nasdaq|NASDAQ|American Stock Exchange|AMEX)|(New York Stock Exchange|NYSE|Nasdaq|NASDAQ|American Stock Exchange|AMEX)[^.]{0,120}(\bRT\b|symbol[^.]{0,30}rights)",100,100,2)
    out.append(dict(row=i,name=r["name"],acc=acc,len=len(t),form_url=u,n_exp=has(r["expiry"]),n_rec=has(r["record"]) if r["record"] else None,csv_record=r["record"],csv_expiry=r["expiry"],
        notlisted=[x for _,x in nl],nontransf=[x for _,x in nt],listed=len(yl)))
    if i%25==0: print(i,flush=True)
json.dump(out,open(P+"auditor_census_flags.json","w"),indent=1)
print("short docs",[o["row"] for o in out if o["len"]<5000])
print("notlisted",[o["row"] for o in out if o["notlisted"]])
print("nontransf",[o["row"] for o in out if o["nontransf"]])
print("no listing sentence",[o["row"] for o in out if not o["listed"]])
print("expiry absent",[o["row"] for o in out if not o["n_exp"]])
print("record blank",[o["row"] for o in out if not o["csv_record"]])
print("record absent",[o["row"] for o in out if o["csv_record"] and not o["n_rec"]])
