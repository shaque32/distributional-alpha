"""Fetch each prospectus once, keep ONLY non-price fields (amounts redacted before anything is written).
Raw text is not retained. Usage: python -I securities_classify.py in.csv out.jsonl"""
import sys,os,csv,json,re,subprocess,time,html
from concurrent.futures import ThreadPoolExecutor
inp,out=sys.argv[1:3]
R=[r for r in csv.reader(open(inp))]; assert all(r[0]<="2019-03-28" for r in R)
done=set()
if os.path.exists(out): done={json.loads(l)["acc"] for l in open(out)}
RED=re.compile(r'(US)?\$\s*[\d,.]+( (million|billion))?|[\d.,]+\s*(%|percent)|\b\d+\.\d+\b')
def red(s): return RED.sub("[amt]",s)
def get(u):
    for i in range(3):
        p=subprocess.run(["curl","-sS","-m","90","--compressed","-A",os.environ["SEC_UA"],u],capture_output=True)
        t=p.stdout.decode("latin-1")
        if len(t)>2000 and "Request Rate Threshold" not in t: return t
        time.sleep(2+3*i)
    return ""
MON=r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}'
def sents(t,pat,n=3):
    o=[]
    for m in re.finditer(pat,t,re.I):
        a=max(0,m.start()-160); o.append(red(t[a:m.end()+260]))
        if len(o)>=n: break
    return o
def work(r):
    u=f"https://www.sec.gov/Archives/edgar/data/{int(r[4].split('|')[0])}/{r[2].replace('-','')}/{r[3]}"
    t=get(u); time.sleep(.6)
    t=html.unescape(re.sub(r'<[^>]+>',' ',t)); t=t.replace('\x92',"'").replace('\x93','"').replace('\x94','"').replace('\x96','-').replace('\x97','-'); t=re.sub(r'\s+',' ',t)
    d=dict(date=r[0],form=r[1],acc=r[2],doc=r[3],cik=r[4],name=r[5].split("  (")[0],len=len(t))
    d["nontransf"]=len(re.findall(r'(non-? ?transferable|not (be )?transferable|may not (sell|transfer)[^.]{0,60}rights)',t,re.I))
    d["transf"]=len(re.findall(r'(rights (are|will be) (freely )?transferable|(?<!non)(?<!non-)(?<!non )(?<!non- )transferable (subscription )?rights)',t,re.I))
    d["list"]=sents(t,r'rights[^.]{0,120}(will|expected to|are expected to|been approved|to be|are|have)[^.]{0,80}(trade|traded|listed|listing|quoted|quotation)[^.]{0,160}(New York Stock Exchange|NYSE|Nasdaq|American Stock Exchange|AMEX|bulletin board|OTC)')
    d["notlist"]=sents(t,r'rights[^.]{0,60}(will not|not be|no (public )?market)[^.]{0,80}(listed|trade|market|quoted)',2)
    d["expire"]=sents(t,r'(expire|expiration (date|time))[^.]{0,120}'+MON,2)
    d["record"]=sents(t,r'(record date|holders of record|close of business on|as of)[^.]{0,120}'+MON,2)
    d["agent_sale"]=sents(t,r'(subscription|rights|information) agent[^.]{0,120}(will (attempt|endeavor|use)|attempt)[^.]{0,80}(sell|sale)',2)
    d["cease"]=sents(t,r'rights[^.]{0,100}(cease|until|last (day|trading))[^.]{0,120}(trad|clos)',2)
    return d
J=[r for r in R if r[2] not in done]
with open(out,"a") as f, ThreadPoolExecutor(3) as ex:
    for i,d in enumerate(ex.map(work,J)):
        f.write(json.dumps(d)+"\n"); f.flush()
print("done",len(J))
