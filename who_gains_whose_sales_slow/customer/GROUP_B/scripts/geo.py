import sys,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import g
def geo(adsh):
    t=g.T(adsh)
    out=[]
    for m in re.finditer(r'\n\s*\|?\s*(United States|U\.S\.|Canada|Other(?: international)?|International|Foreign|United Kingdom|Europe|Rest of world|Other foreign countries|Total)\s*(?:\([^)]*\))?\s*\|[\s|$]*([\d,]{3,}(?:\.\d+)?)',t):
        out.append((m.group(1),m.group(2),m.start()))
    # keep clusters: United States row followed within 600 chars by Canada/International/Total
    res=[]
    for i,(l,v,p) in enumerate(out):
        if l in('United States','U.S.'):
            cl=[(l2,v2) for l2,v2,p2 in out if 0<p2-p<500]
            if cl: res.append(((l,v),cl[:4]))
    return res[:2]
if __name__=='__main__':
    cik=sys.argv[1]
    for f in [f for f in g.F if f['cik']==cik]:
        print(f['filed'],geo(f['adsh']))
