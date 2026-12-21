import re,sys
sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from revtab import parse_row,TOT
NONDIR=re.compile(r'(?i)(franchis|royalt|licens|rent\b|rental|fees?\b|commissar|distribution|supply chain|manufactur|wholesale|contract|food products|other\b|advertis|management|gift card breakage|interest|investment|insurance|real estate|equity|gain)')
def revenue_split(t):
    L=t.split('\n'); n=len(L)
    first_single=None
    for i,l in enumerate(L):
        r=parse_row(l)
        if not(r and TOT.match(r[0].strip()) and len(r[1])>=2 and r[1][0]>=1): continue
        tot=r[1][0]
        rows=[];j=i-1
        while j>=0 and len(rows)<14:
            rr=parse_row(L[j])
            if rr is None:
                if L[j].strip() in('','|') or (len(L[j])<70 and '|' not in L[j]): j-=1; continue
                break
            if len(rr[1])<2: break
            rows.append(rr); j-=1
        rows.reverse()
        comp=None
        for k in range(1,min(9,len(rows))+1):
            sub=rows[-k:]
            if all(x[1][0]<=tot*1.0001 for x in sub) and abs(sum(x[1][0] for x in sub)-tot)<=0.004*tot+0.6:
                comp=sub
                if k>=2: break
        GEO=re.compile(r'(?i)(united states|canada|asia|europe|international|other countries|quarter|north america|domestic|united kingdom|mexico)')
        if comp and len(comp)>=2 and not any(GEO.search(x[0]) for x in comp):
            d=sum(x[1][0] for x in comp if not NONDIR.search(x[0]))
            return dict(total=tot,direct=d,share=d/tot,comp=[(x[0][:28],x[1][0]) for x in comp],line=i,tot_label=r[0],rows=[ (x[0][:60],x[1][:3]) for x in comp]+[(r[0][:60],r[1][:3])])
        if comp is None and first_single is None and i/n>0.3 and not rows:
            first_single=dict(total=tot,direct=tot,share=1.0,comp=[(r[0][:28],tot)],line=i,single=True)
        elif comp and len(comp)==1 and first_single is None and i/n>0.3:
            first_single=dict(total=tot,direct=tot if not NONDIR.search(comp[0][0]) else 0,share=1.0 if not NONDIR.search(comp[0][0]) else 0,comp=[(comp[0][0][:28],comp[0][1][0])],line=i,single=True)
    return first_single
if __name__=='__main__':
    print(revenue_split(open(sys.argv[1]).read()))
