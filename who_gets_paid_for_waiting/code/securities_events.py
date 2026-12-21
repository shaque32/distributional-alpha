"""Candidate events: prospectus whose text puts rights expiry 5-150 days after filing AND mentions listed/traded rights AND is mainly transferable."""
import json,re,datetime as D,collections,csv
MON={m:i+1 for i,m in enumerate("January February March April May June July August September October November December".split())}
rx=re.compile(r'('+"|".join(MON)+r')\s+(\d{1,2}),?\s+(\d{4})')
def dts(ss):
    o=[]
    for s in ss:
        for m in rx.finditer(s):
            try:o.append(D.date(int(m[3]),MON[m[1]],int(m[2])))
            except ValueError:pass
    return o
ev=[];allT=0
for l in open("securities_class.jsonl"):
    d=json.loads(l); f=D.date.fromisoformat(d["date"])
    x=[e for e in dts(d["expire"]) if 5<=(e-f).days<=150]
    if not x: continue
    d["exp"]=str(max(x)) if len(set(x))>1 else str(x[0])
    d["exp0"]=str(min(x))
    rr=[e for e in dts(d["record"]) if -30<=(e-f).days<=60]; d["rec"]=str(rr[0]) if rr else ""
    ev.append(d)
ev.sort(key=lambda d:d["date"])
seen={};rows=[]
for d in ev:
    k=(d["cik"].split("|")[0],d["exp0"][:7])
    if k in seen: continue
    seen[k]=1; rows.append(d)
json.dump(rows,open("/tmp/ev.json","w"))
c=collections.Counter()
for d in rows:
    cls="T+listed" if d["list"] and d["transf"] and d["transf"]>=d["nontransf"] else "T?list" if d["list"] and d["transf"] else "T-nolist" if d["transf"]>d["nontransf"] else "nontransf"
    d["cls"]=cls; c[(d["date"][:4],cls)]+=1
for y in range(2001,2019): print(y,{k:c[(str(y),k)] for k in("T+listed","T?list","T-nolist","nontransf")})
csv.writer(open("securities_event_candidates.csv","w")).writerows([["filed","form","accession","doc","cik","name","record_date","expiry_first","class_auto","n_transferable","n_nontransferable"]]+[[d["date"],d["form"],d["acc"],d["doc"],d["cik"],d["name"],d["rec"],d["exp0"],d["cls"],d["transf"],d["nontransf"]] for d in rows])
for d in rows:
    if d["cls"]!="nontransf": print(d["date"],d["form"],d["acc"],d["name"][:38],"rec",d["rec"],"exp",d["exp0"],d["cls"],d["transf"],d["nontransf"])
