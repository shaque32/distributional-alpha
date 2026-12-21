import re,html,os
def totext(path):
    b=open(path,'rb').read().decode('latin1',errors='replace')
    b=re.sub(r'(?is)<(script|style).*?</\1>','',b)
    b=re.sub(r'(?i)</(p|div|tr|br|li|h\d|table)>|<br\s*/?>','\n',b)
    b=re.sub(r'(?i)</t[dh]>',' | ',b)
    b=re.sub(r'<[^>]+>',' ',b)
    b=html.unescape(b).replace('\xa0',' ').replace('\x92',"'").replace('\x93','"').replace('\x94','"').replace('\x96','-').replace('\x97','-')
    b=re.sub(r'[ \t]+',' ',b); b=re.sub(r'\n\s*\n+','\n',b)
    return b
IT1=re.compile(r'(?i)item\s*1[\s\.\-:|]*(?:and\s*2[\s\.|]*)?(?:description\s*of\s*)?(?:the\s*)?(?:our\s*)?business')
def item1(t,maxc=6000):
    ms=[m.start() for m in IT1.finditer(t)]
    best=None;bg=-1
    for s in ms:
        m2=re.search(r'(?i)item\s*1\s*a',t[s+20:])
        g=m2.start() if m2 else 20000
        if g>bg: bg=g;best=s
    s=best if best is not None else 3000
    return t[s:s+maxc]
KW=r'(?i)(united states|international|outside (of )?the (u\.?s|united)|franchis|wholesale|percent of (our )?(net )?(sales|revenue)|% of (our )?(total |net )?(sales|revenue)|residential|company-operated|segment)'
def kwsnips(t,n=12,w=160):
    out=[];last=-1000
    for m in re.finditer(KW,t):
        if m.start()-last<400: continue
        last=m.start()
        out.append(re.sub(r'\s+',' ',t[max(0,m.start()-w):m.end()+w]))
        if len(out)>=n: break
    return out
