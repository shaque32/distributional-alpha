import sys,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import g
HEAD=r'(percent(?:age)?s? of (?:total |net )?(?:net )?(?:sales|revenues?)[^|]{0,80}(?:by|of)[^|]{0,60}(?:categor|line|merchandise|department|product)|(?:net )?sales by (?:merchandise )?(?:categor|product|department|line)|merchandise (?:categor|mix)|product (?:categor|mix)|following table[^.]{0,80}(?:percentage|%)[^.]{0,80}(?:categor|merchandise|product|department))'
def parse(adsh,maxrows=14):
    t=g.T(adsh)
    best=None
    for hm in re.finditer(HEAD,t,re.I):
        seg=t[hm.start():hm.start()+2500]
        rows=[]
        for lab,num in re.findall(r"([A-Za-z][A-Za-z&',’ /\-\.]{2,50}?)\s*\|[\s|]*\$?\s*(\d{1,3}(?:\.\d)?)\s*\|?\s*%?",seg):
            rows.append((lab.strip(),float(num)))
            if len(rows)>=maxrows:break
        body=[v for l,v in rows if not l.lower().startswith('total') and v<100 and not (201<=v<=204)]
        tot=[v for l,v in rows if l.lower().startswith('total')]
        score=len(body)+(5 if tot and abs(tot[0]-100)<1 else 0)+(5 if 95<=sum(body)<=102 else 0)
        if best is None or score>best[0]: best=(score,seg[:120].replace('\n',' '),rows)
    return None if best is None else (best[1],best[2])
if __name__=='__main__':
    cik=sys.argv[1]
    for f in [f for f in g.F if f['cik']==cik]:
        r=parse(f['adsh'])
        print(f['filed'],r if r is None else (r[1]))
