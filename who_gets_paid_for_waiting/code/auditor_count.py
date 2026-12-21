"""Audit results for the 148 rows: applies census exclusions and date corrections, sample error rate with exact hypergeometric and Clopper-Pearson intervals, corrected counts."""
import csv,datetime as D,collections,math,random,json
import os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","data","")
rows=list(csv.DictReader(open(P+"securities_listed_rights_events.csv")))
EXCL={17:"rights not listed",30:"rights not listed",48:"non-transferable",75:"merger proxy, not a rights offering",86:"non-transferable",105:"non-transferable",116:"non-transferable",122:"non-transferable",138:"non-transferable",139:"non-transferable"}
FIX={85:("record","2011-09-06"),106:("expiry","2013-10-04"),119:("expiry","2015-04-27"),128:("expiry","2017-06-06"),147:("expiry","2018-12-17")}
EXT=[7,8,28,37,47,49,57,67,82,131,147]
sample=sorted(random.Random(20261221).sample(range(148),20))
out=[]
for i,r in enumerate(rows):
    x=dict(r,row=i,in_sample=int(i in sample),excluded=EXCL.get(i,""),corrected_field="",extended_found=int(i in EXT))
    if i in FIX: k,v=FIX[i];x["corrected_field"]=f"{k}: {r[k]} -> {v}";x[k]=v
    out.append(x)
w=csv.DictWriter(open(P+"auditor_rights_events_audited.csv","w"),out[0].keys());w.writeheader();w.writerows(out)
def hyper(K,N,n,k): return math.comb(K,k)*math.comb(N-K,n-k)/math.comb(N,n)
def ci_h(x,N=148,n=20):
    lo=min(K for K in range(N+1) if sum(hyper(K,N,n,k) for k in range(x,n+1))>0.025)
    hi=max(K for K in range(N+1) if sum(hyper(K,N,n,k) for k in range(0,x+1))>0.025)
    return lo,hi
def cp(x,n):
    def solve(f):
        a,b=0.,1.
        for _ in range(60):
            m=(a+b)/2
            if f(m): a=m
            else: b=m
        return a
    cdf=lambda p,k:sum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(k+1))
    lo=0 if x==0 else solve(lambda p:1-cdf(p,x-1)<0.025)
    hi=solve(lambda p:cdf(p,x)>0.025)
    return round(lo,3),round(hi,3)
print("sample rows",sample)
for lab,x in (("inclusion errors",sum(i in EXCL for i in sample)),("date errors",sum(i in FIX for i in sample)),("any error",sum(i in EXCL or i in FIX for i in sample))):
    lo,hi=ci_h(x); print(f"{lab}: {x}/20; CP95 {cp(x,20)}; hypergeom errors in 148 [{lo},{hi}]; surviving rows point {round(148*(1-x/20),1)} range [{148-hi},{148-lo}]")
keep=[r for r in out if not r["excluded"]]
print("excluded",len(EXCL),"kept",len(keep),"per year",round(len(keep)/18,2),"fund",sum(r["type"]=="fund" for r in keep),"operating",sum(r["type"]!="fund" for r in keep))
c=collections.Counter(r["family"] for r in keep);f,b=c.most_common(1)[0];print("largest family",f,b,"drop",len(keep)-b,round((len(keep)-b)/18,2))
def greedy(L):
    free=D.date.min;n=0
    for r in sorted(L,key=lambda r:r["expiry"]):
        e=D.date.fromisoformat(r["expiry"])
        if e-D.timedelta(5)>=free: n+=1;free=e+D.timedelta(14)
    return n
print("one-at-a-time orig",greedy(rows),"audited",greedy(keep))
for n,L in (("kept",len(keep)),("drop",len(keep)-b),("serial",greedy(keep))): print("years to 1000",n,round(1000/(L/18)))
print("by year",dict(sorted(collections.Counter(r["year"] for r in keep).items())))
print("extensions found (floor)",len(EXT),"of",len(keep))
