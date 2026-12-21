"""Classify 8-K hits: does the text state that listed warrants HAVE BEEN called, with a redemption date 10-60 days after filing? Amounts redacted."""
import csv,json,re,time,datetime as D
from concurrent.futures import ThreadPoolExecutor
g={}; src=open("/mnt/project-files/patient-buyer/code/securities_refine.py").read(); exec(src[:src.index("def work(d)")],g)
R={}
for r in csv.reader(open("securities_fts_warrants.csv")): R.setdefault((r[2],r[3]),r)
def work(r):
    t=g["clean"](g["get"](f"https://www.sec.gov/Archives/edgar/data/{int(r[4].split('|')[0])}/{r[2].replace('-','')}/{r[3]}")); time.sleep(.6)
    f=D.date.fromisoformat(r[0]); best=None
    for m in re.finditer(r'(will redeem|has elected to redeem|elected to redeem|called for redemption|calling (all|its|the)|call(s|ed)? (for (the )?redemption|its|all)|notice of redemption|(announce[sd]?|intention|intends)[^.]{0,60}(redemption|redeem|call))[^.]{0,120}warrants',t,re.I):
        for k in g["dx"].finditer(t[m.start():m.end()+1500]):
            x=D.date(int(k[3]),g["MON"].index(k[1])+1,min(int(k[2]),28)) if 1<=int(k[2])<=31 else None
            if x and 5<=(x-f).days<=65: best=(str(x),g["red"](t[m.start():m.end()+150])); break
        if best: break
    return r[0],r[2],r[4].split("|")[0],r[5].split("  (")[0],best, bool(re.search("cashless",t,re.I))
out=[]
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(work,R.values()):
        if x[4]: out.append(x)
out.sort(); seen=set(); w=csv.writer(open("securities_warrant_calls.csv","w")); w.writerow("filed accession cik name redemption_date_approx cashless_mentioned text_redacted".split())
import collections; c=collections.Counter()
for x in out:
    k=(x[2],x[0][:4])
    if k in seen: continue
    seen.add(k); c[x[0][:4]]+=1; w.writerow([x[0],x[1],x[2],x[3],x[4][0],x[5],x[4][1]]); print(x[0],x[1],x[3][:30],x[4][0],x[5],x[4][1][:130])
print(sorted(c.items()),len(seen))
