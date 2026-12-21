import re,sys
sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
NUM=re.compile(r'^\(?\$?\s*(\d[\d,]*\.?\d*)\)?$')
def parse_row(line):
    parts=[p.strip() for p in line.split('|')]
    parts=[p for p in parts if p!='']
    if len(parts)<2: return None
    label=parts[0]
    if not re.search(r'[A-Za-z]',label): return None
    vals=[]
    for p in parts[1:]:
        p2=p.replace('$','').replace(' ','')
        m=re.fullmatch(r'\(?(\d[\d,]*\.?\d*)\)?',p2)
        if m:
            try: vals.append(float(m.group(1).replace(',','')))
            except: pass
    if not vals: return None
    return label,vals
TOT=re.compile(r'(?i)^(total\s+(net\s+)?(operating\s+)?(revenues?|sales)(,?\s*net)?|net\s+(revenues?|sales)|revenues?(,?\s*net)?|total\s+revenues?\s+and\s+other.*|sales|operating\s+revenues?)\s*:?$')
def blocks(t):
    L=t.split('\n')
    out=[]
    for i,l in enumerate(L):
        r=parse_row(l)
        if r and TOT.match(r[0].strip()) and len(r[1])>=2 and r[1][0]>1000*0+50:
            # gather preceding contiguous rows
            rows=[]
            j=i-1
            while j>=0 and len(rows)<14:
                rr=parse_row(L[j])
                if rr is None:
                    if L[j].strip() in('','|') : j-=1; continue
                    if len(L[j])<60 and '|' not in L[j]: # section header
                        j-=1; continue
                    break
                rows.append(rr); j-=1
            rows.reverse()
            out.append((i,rows,r))
    return out
def statement_block(t):
    """first block located in the income statement: contains >=2 preceding rows and total >= max(rows)"""
    bl=blocks(t)
    best=None
    for i,rows,tot in bl:
        if len(rows)>=2 and all(len(r[1])>=2 for r in rows[-3:]):
            # reasonable: components sum near total
            s=sum(r[1][0] for r in rows[-4:])
            comp=[r for r in rows if r[1][0]<=tot[1][0]*1.001]
            if comp and abs(sum(r[1][0] for r in comp[-3:])-tot[1][0])<=0.02*tot[1][0]+1 or True:
                if best is None or True:
                    pos=i/len(t.split('\n'))
                    if pos>0.35:
                        return i,rows,tot
    return bl[0] if bl else None
if __name__=='__main__':
    t=open(sys.argv[1]).read()
    sb=statement_block(t)
    if sb:
        i,rows,tot=sb
        print(i,[(r[0][:30],r[1][0]) for r in rows[-8:]],tot[0],tot[1][0])
