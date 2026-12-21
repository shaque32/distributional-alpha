"""Second pass over documents mentioning transferable rights: better expiry/listing/sale-window extraction. Amounts redacted; raw text not kept."""
import sys,os,json,re,time,datetime as D,importlib.util
from concurrent.futures import ThreadPoolExecutor
sp=importlib.util.spec_from_file_location("c","/mnt/project-files/patient-buyer/code/securities_classify.py")
src=open(sp.origin).read().split("inp,out=sys.argv[1:3]")[0]+"\n"+src2 if False else open(sp.origin).read()
ns={}; head=src[:src.index("inp,out=sys")]+src[src.index("RED=re.compile"):src.index("def work(r)")]
exec(head,ns); get,red,html=ns["get"],ns["red"],ns["html"]
MON="January February March April May June July August September October November December".split()
dx=re.compile(r'('+"|".join(MON)+r')\s+(\d{1,2}),?\s+(\d{4})')
def clean(t):
    t=html.unescape(re.sub(r'<[^>]+>',' ',t))
    for a,b in(('\x92',"'"),('\x93','"'),('\x94','"'),('\x96','-'),('\x97','-')): t=t.replace(a,b)
    return re.sub(r'\s+',' ',t)
def ctx(t,pat,a,b,n):
    return [red(t[max(0,m.start()-a):m.end()+b]) for m in list(re.finditer(pat,t,re.I))[:n]]
def work(d):
    u=f"https://www.sec.gov/Archives/edgar/data/{int(d['cik'].split('|')[0])}/{d['acc'].replace('-','')}/{d['doc']}"
    t=clean(get(u)); time.sleep(.5); f=D.date.fromisoformat(d["date"])
    ex={}
    for m in re.finditer(r'(expir\w+|subscription period|offer (will )?(ends?|close))',t,re.I):
        for k in dx.finditer(t[m.end():m.end()+200]):
            try:x=D.date(int(k[3]),MON.index(k[1])+1,int(k[2]))
            except ValueError:continue
            if 5<=(x-f).days<=120: ex[str(x)]=ex.get(str(x),0)+1
            break
    rec={}
    for m in re.finditer(r'(record date|holders of record|shareholders of record)',t,re.I):
        for k in dx.finditer(t[max(0,m.start()-60):m.end()+160]):
            try:x=D.date(int(k[3]),MON.index(k[1])+1,int(k[2]))
            except ValueError:continue
            if -45<=(x-f).days<=60: rec[str(x)]=rec.get(str(x),0)+1
    return dict(date=d["date"],form=d["form"],acc=d["acc"],doc=d["doc"],cik=d["cik"],name=d["name"],len=len(t),transf=d["transf"],nontransf=d["nontransf"],
      exp=max(ex,key=ex.get) if ex else "",rec=max(rec,key=rec.get) if rec else "",exps=ex,
      trade=ctx(t,r'rights[^.]{0,200}(trade|traded|listed|listing|quoted)[^.]{0,120}(exchange|nasdaq|nyse|amex|bulletin|OTC|market)',40,120,3),
      nont=ctx(t,r'(non-? ?transferable|not (be )?transferable|may not (be )?(sell|sold|transfer))',120,140,2),
      last=ctx(t,r'(last (day|trading day)[^.]{0,80}(rights|trad)|rights[^.]{0,100}cease[^.]{0,40}trad|until[^.]{0,60}(business|trading) day[^.]{0,60}expir)',120,160,2),
      agent=ctx(t,r'(agent|dealer manager)[^.]{0,120}(attempt|endeavor|best efforts|use reasonable)[^.]{0,80}(sell|sale)',60,300,2))
if __name__=="__main__":
    out="securities_refined.jsonl"; done=set()
    if os.path.exists(out): done={json.loads(l)["acc"] for l in open(out)}
    S={}
    for l in open("securities_class.jsonl"):
        d=json.loads(l)
        if d["date"][:4]=="2001" or (d["transf"]>=1 and (d["list"] or d["transf"]>=3) and not d["name"].startswith("PROSPECT CAPITAL")): S[d["acc"]]=d
    J=[d for a,d in sorted(S.items(),key=lambda k:k[1]["date"]) if a not in done]; print(len(S),"todo",len(J))
    with open(out,"a") as f, ThreadPoolExecutor(3) as ex:
        for d in ex.map(work,J): f.write(json.dumps(d)+"\n"); f.flush()
