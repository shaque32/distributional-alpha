"""Locate trace fields in the five filings: nearest preceding heading, <PAGE> number, redacted sentence. Numbers other than dates/times are masked."""
import sys,os,re,html,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
B="https://www.sec.gov/Archives/edgar/data/"
F={"gab01":B+"794685/000095012301000413/0000950123-01-000413.txt",
"bay01":B+"840387/000089843001500136/0000898430-01-500136.txt",
"usl01":B+"82020/000095013401000022/0000950134-01-000022.txt",
"gut02":B+"1080720/000095017202001176/0000950172-02-001176.txt",
"hhg02":B+"893739/000113388402000736/0001133884-02-000736.txt"}
def load(k):
    raw=get(F[k]);hdr=raw[:raw.find("<DOCUMENT>")]
    body=raw[raw.find("<DOCUMENT>"):];body=body[:body.find("</DOCUMENT>")]
    body=re.sub(r'(?i)<page>','\n@@PAGE@@\n',body);body=re.sub(r'(?i)</?(p|div|tr|br|h\d)\b[^>]*>','\n',body)
    body=html.unescape(re.sub(r'<[^>]+>','',body))
    for a,b in (('\x92',"'"),('\x93','"'),('\x94','"'),('\x96','-'),('\x97','-'),('\xa0',' ')): body=body.replace(a,b)
    return hdr,body
def head(body,pos):
    pre=body[:pos].split("\n")
    for l in reversed(pre):
        s=l.strip()
        if 4<len(s)<90 and s==s.upper() and re.search("[A-Z]{3}",s) and "PAGE" not in s and not re.search(r'^[\d\s$.,%()-]+$',s): return s
    return "(cover)"
def show(k,pat,n=3,w=200):
    hdr,body=H[k];flat=re.sub(r'[ \t]*\n[ \t]*',' ',body)
    last=-1;c=0
    for m in re.finditer(pat,flat,re.I):
        if m.start()<last: continue
        # map position back by searching the same leading words in the line-preserving text
        words=flat[m.start():m.start()+40].split()[:4]
        rx=r'\s+'.join(map(re.escape,words))
        it=[x.start() for x in re.finditer(rx,body)]
        idx=len([1 for x in re.finditer(rx,flat[:m.start()])])
        p=it[idx] if idx<len(it) else (it[0] if it else 0)
        print(f"  [{head(body,p)[:60]} | p{body[:p].count('@@PAGE@@')+1}] {red(re.sub(r' +',' ',flat[max(0,m.start()-60):m.end()+w]))}")
        last=m.end()+w;c+=1
        if c>=n: break
H={}
if __name__=="__main__":
    for spec in sys.argv[1:]:
        k,pat,n,w=spec.split("::")
        if k not in H: H[k]=load(k)
        if pat=="HDR": print(k,re.findall(r'(ACCEPTANCE-DATETIME>\d+|FILED AS OF DATE:\s*\d+|CONFORMED SUBMISSION TYPE:\s*\S+|DATE AS OF CHANGE:\s*\d+)',H[k][0]));continue
        print(f"== {k} /{pat[:60]}/");show(k,pat,int(n),int(w))
