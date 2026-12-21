import re,os,sys
sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
CACHE='/home/user/wgs/raw/edgar/10k'
def load(cik,adsh):
    b=f'{CACHE}/{int(cik)}_{adsh}'
    t=open(b+'.txt',encoding='utf-8').read()
    if os.path.exists(b+'.ex13.txt'): t+='\n[[EX-13 ANNUAL REPORT EXHIBIT]]\n'+open(b+'.ex13.txt',encoding='utf-8').read()
    return t
def flat(s): return re.sub(r'\s+',' ',s)
def business(t):
    t=t.replace('|',' ')
    starts=[m.start() for m in re.finditer(r'(?i)items?\s*1\s*\.?\s*((&|and|,)\s*\.?\s*2\s*\.?)?\s*[\.\-–—:]?\s*(description\s+of\s+)?(the\s+)?(our\s+)?business',t)]
    ends=[m.start() for m in re.finditer(r'(?i)item\s*(1a|1b|2|3)\s*[\.\-–—:]?\s*(risk|unresolved|propert|description of propert|legal)',t)]
    best=(0,None,None)
    for s in starts:
        e=[x for x in ends if x>s+200]
        e=e[0] if e else min(len(t),s+60000)
        if e-s>best[0]: best=(e-s,s,e)
    if best[1] is None: return t[:60000]
    return t[best[1]:best[2]]
def sentences(s):
    return re.split(r'(?<=[\.;])\s+(?=[A-Z])',flat(s))
KW=re.compile(r'(?i)(\d+(\.\d+)?\s?%|percent)')
def kwsent(t,pats,n=6,maxlen=300,window=None):
    out=[]
    for s in sentences(t):
        if len(s)<25: continue
        if all(re.search(p,s,re.I) for p in pats):
            out.append(s[:maxlen])
            if len(out)>=n: break
    return out

PAT=re.compile(r'(?i)\b(we|our|the company|company|corporation|inc\.|group|holdings)\b[^\.]{0,220}\b(operate[sd]?|own[sd]?|provid(e|es|ing)|engaged|is an? |are an? |serves?|sells?|distribut\w+|offers?|delivers?|supplies|supply|generat\w+)\b')
BAD=re.compile(r'(?i)(item\s*\d|pursuant|forward-looking|commission|exchange act|table of contents|\bpage\b|incorporated by reference|annual report|shares outstanding|aggregate market value|\|)')
def intro(t,n=2,maxlen=260):
    t=t.replace('\r','')
    out=[]
    # skip cover/TOC: begin after the first 'Item 1' business heading occurrence region if available
    b=business(t)
    src=b if len(b)<59000 else t[8000:]
    for s in sentences(src):
        if 90<len(s)<700 and PAT.search(s) and not BAD.search(s):
            out.append(s[:maxlen])
            if len(out)>=n: break
    return out
