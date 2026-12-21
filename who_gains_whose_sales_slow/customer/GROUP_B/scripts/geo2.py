import sys,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import g
ROW=re.compile(r'(United States|U\.S\.|Canada|Mexico|United Kingdom|Europe|Other(?: foreign countries| international)?|International|Foreign|Rest of (?:the )?world|Asia|Japan|Germany|Australia)[^|\n]{0,25}\|[\s|$]*\(?([\d,]{3,}(?:\.\d+)?)\)?')
def geo(adsh):
    t=g.T(adsh)
    res=[]
    for m in re.finditer(r'(net sales|revenues?|sales)[^\n]{0,120}(geographic|by country|by region|domestic|foreign)|(geographic (?:area|information|data|segment)|by geographic)',t,re.I):
        seg=t[m.start():m.start()+1800]
        rows=[(a,b) for a,b in ROW.findall(seg)]
        if any(a in('United States','U.S.') for a,_ in rows) and len(rows)>=2:
            res.append((seg[:60].replace('\n',' '),rows[:5]))
    return res[:2]
if __name__=='__main__':
    cik=sys.argv[1]
    for f in [f for f in g.F if f['cik']==cik]:
        r=geo(f['adsh']); print(f['filed'],[x[1] for x in r])
