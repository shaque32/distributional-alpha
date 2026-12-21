"""Shared helpers. EDGAR fetch (SEC_UA from env, never printed or saved), <4 req/s, redaction of all non-date numbers before anything is shown or saved."""
import os,re,subprocess,time,html
_last=[0.0]
def get(u,tries=3):
    for i in range(tries):
        w=_last[0]+0.35-time.time()
        if w>0: time.sleep(w)
        p=subprocess.run(["curl","-sS","-m","90","--compressed","-A",os.environ["SEC_UA"],u],capture_output=True)
        _last[0]=time.time()
        t=p.stdout.decode("latin-1")
        if len(t)>200 and "Request Rate Threshold" not in t: return t
        time.sleep(3+3*i)
    return ""
def clean(t):
    t=html.unescape(re.sub(r'<[^>]+>',' ',t))
    for a,b in (('\x92',"'"),('\x93','"'),('\x94','"'),('\x96','-'),('\x97','-'),('\xa0',' '),('\u2019',"'"),('\u201c','"'),('\u201d','"')): t=t.replace(a,b)
    return re.sub(r'\s+',' ',t)
MONTHS="January|February|March|April|May|June|July|August|September|October|November|December"
KEEP=re.compile(r'((?:'+MONTHS+r')\s+\d{1,2}(?:\s*,\s*\d{4})?|\d{1,2}/\d{1,2}/\d{2,4}|\d{1,2}:\d{2}|(?:'+MONTHS+r'),?\s+\d{4})',re.I)
WORDS="one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty"
def red(s):
    parts=KEEP.split(s)
    for i in range(0,len(parts),2):
        x=parts[i]
        x=re.sub(r'(US)?\$\s*[\d,]*\.?\d+(\s*(million|billion))?','[amt]',x)
        x=re.sub(r'\d[\d,]*(\.\d+)?','[n]',x)
        x=re.sub(r'\b(for (?:each|every)) (?:'+WORDS+r')\b',r'\1 [n]',x,flags=re.I)
        x=re.sub(r'\b(?:'+WORDS+r')(?=[- ]for[- ](?:'+WORDS+r')\b)','[n]',x,flags=re.I)
        parts[i]=x
    return "".join(parts)
def ctx(t,pat,before=180,after=260,n=3):
    out=[];end=-1
    for m in re.finditer(pat,t,re.I):
        if m.start()<end: continue
        a=max(0,m.start()-before);end=m.end()+after
        out.append((m.start(),red(t[a:end])))
        if len(out)>=n: break
    return out
