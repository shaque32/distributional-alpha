import sys,re,json; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from extract import *; from screenlist import *; from revtab import parse_row; from proceed_list import *
NAME={int(c['cik']):c['name'] for c in cands}
def cl(s): return re.sub(r'\s+',' ',s).strip()[:300]
def first_row(t,rx,minv=0,start=0.2,after=0):
    L=t.split('\n'); n=len(L)
    for i,l in enumerate(L):
        if i<after or i/n<start: continue
        r=parse_row(l)
        if r and re.match(rx,r[0].strip(),re.I) and r[1][0]>=minv: return r[1][0],cl(l),i
    return None
def sent(t,rx,w=130):
    fl=re.sub(r'\s+',' ',t); m=re.search(rx,fl,re.I)
    return cl(fl[max(0,m.start()-w//2):m.end()+w]) if m else None

def pair_rows(t,num_rxs,den_rx,win=25,start=0.15):
    """find a total row T and rows matching each num_rx (first value <=T) within +-win lines; returns (nums list, T, quotes)"""
    L=t.split('\n'); n=len(L)
    for i,l in enumerate(L):
        if i/n<start: continue
        r=parse_row(l)
        if not(r and re.match(den_rx,r[0].strip(),re.I) and r[1][0]>=100): continue
        T=r[1][0]; vals=[];qs=[]
        for rx in num_rxs:
            hit=None
            for j in list(range(max(0,i-win),i))+list(range(i+1,min(n,i+win))):
                rj=parse_row(L[j])
                if rj and re.match(rx,rj[0].strip(),re.I) and 0<rj[1][0]<=T*1.0001 and rj[1][0]>=100: hit=(rj[1][0],cl(L[j]));break
            if hit is None: vals=None;break
            vals.append(hit[0]);qs.append(hit[1])
        if vals and sum(vals)<=T*1.0001: return vals,T,qs+[cl(l)]
    return None
def mk(ck,f,cat,a,b,c,dec,rc,flags,quotes,url):
    bound=max(0.0,a+b+c-2) if None not in (a,b,c) else None
    return dict(cik=ck,name=NAME[ck],adsh=f['adsh'],filed=f['filed'],period=f['period'],category=cat,us_share=(round(a,3) if a is not None else ''),category_share=(round(b,3) if b is not None else ''),direct_share=(round(c,3) if c is not None else ''),bound=(round(bound,3) if bound is not None else ''),decision=dec,reason_code=rc,flags=';'.join(flags),evidence_quote=' || '.join(q for q in quotes if q),evidence_url=url,reviewer='GROUP_A_customer_researcher')
def decide(bound,flags): return ('accept','') if bound is not None and bound>=0.70 else ('reject','bound_below_0.70')
def do(ck):
    out=[]
    for f in sorted(by[str(ck)],key=lambda f:f['filed']):
        t=load(ck,f['adsh']); url=open(f"{CACHE}/{ck}_{f['adsh']}.meta").read().strip(); fl=[]; q=[]
        us=sent(t,r'(all|substantially all)[^.]{0,100}(operations|revenues?|stores|dealerships|stations)[^.]{0,60}(United States|U\.S\.)|(stores|supermarkets|dealerships|convenience stores|customers)[^.]{0,100}(in|across) (\d+|[a-z\-]+) states|located (throughout|in) the United States|customers are located throughout the United States')
        a=1.0; fl.append('a_us_listing' if us else 'us_share_unverified'); q.append(us)
        if ck==81061:
            m=re.search(r'Grocery \| (\d+)% \|',re.sub(r'\s+',' ',t))
            if not m: out.append(mk(ck,f,'Food at home',a,None,1.0,'reject','indeterminate',fl,[sent(t,r'lines of merchandise includ')],url)); continue
            b=int(m.group(1))/100; q.append(sent(t,r'percentage of consolidated sales by merchandise category'))
            fl.append('grocery_category_may_include_nonfood_grocery'); d,rc=decide(a+b+1-2,fl); out.append(mk(ck,f,'Food at home',a,b,1.0,d,rc,fl,q,url))
        elif ck==103595:
            nf=first_row(t,r'Non-Foods',minv=0.1,start=0.0); ph=first_row(t,r'Pharmacy',minv=0.1,start=0.0)
            fl.append('food_share_residual_after_nonfood_and_pharmacy')
            if nf and ph and nf[0]<50 and ph[0]<50:
                b=1-(nf[0]+ph[0])/100; q+= [nf[1],ph[1]]; d,rc=decide(a+b+1-2,fl); out.append(mk(ck,f,'Food at home',a,b,1.0,d,rc,fl,q,url))
            else: out.append(mk(ck,f,'Food at home',a,None,1.0,'reject','indeterminate',fl,[sent(t,r'product categories')],url))
        elif ck==1536035:
            r=re.search(r'Non-food \| ([\d\.]+) \| % \| ([\d\.]+) \| % \| ([\d\.]+) \| % \| ([\d\.]+) \| % \| ([\d\.]+) \| %',re.sub(r'\s+',' ',t))
            if r:
                b=1-float(r.group(5))/100; q.append(cl(r.group(0))); fl+=['food_share_residual_after_nonfood','current_year_is_last_column']
                d,rc=decide(a+b+1-2,fl); out.append(mk(ck,f,'Food at home',a,b,1.0,d,rc,fl,q,url))
            else: out.append(mk(ck,f,'Food at home',a,None,1.0,'reject','indeterminate',fl,[sent(t,r'perishable')],url))
        elif ck in (726958,915862,1573516):
            lab={726958:r'(Gasoline|Fuel)$',915862:r'Fuel revenue$',1573516:r'Petroleum product sales'}[ck]
            tot={726958:r'Total revenue$',915862:r'Total revenues?$',1573516:r'Total (operating )?revenues?$'}[ck]
            fr=first_row(t,lab,minv=100,start=0.2); tr=first_row(t,tot,minv=100,start=0.2)
            if fr and tr and fr[0]<tr[0]:
                b=fr[0]/tr[0]; q+=[fr[1],tr[1]]; fl.append('retail_motor_fuel_sales_treated_as_direct_consumer'); d,rc=decide(a+b+1-2,fl); out.append(mk(ck,f,'Gasoline and motor oil',a,b,1.0,d,rc,fl,q,url))
            else: out.append(mk(ck,f,'Gasoline and motor oil',a,None,1.0,'reject','revenue_parse_failed',fl,q,url))
        elif ck in (350698,1144980,1023128,1043509,1031203):
            pr=pair_rows(t,[r'New vehicles?( retail)?$',r'Used vehicles?( retail)?$'],r'Total revenues?$|Revenues$')
            if pr:
                b=sum(pr[0])/pr[1]; q+=pr[2]; fl.append('used_vehicle_row_may_include_wholesale')
                if ck==1031203:
                    g=sent(t,r'(U\.K\.|United Kingdom|Brazil)[^.]{0,200}(percent|%)'); 
                    fl.append('a_unverified_foreign_operations'); q.append(g); fl.append('us_share_unverified')
                    out.append(mk(ck,f,'Vehicle purchases (net outlay)',a,b,1.0,'reject','us_share_unverified',fl,q,url)); continue
                d,rc=decide(a+b+1-2,fl); out.append(mk(ck,f,'Vehicle purchases (net outlay)',a,b,1.0,d,rc,fl,q,url))
            else: out.append(mk(ck,f,'Vehicle purchases (net outlay)',a,None,1.0,'reject','revenue_parse_failed',fl,q,url))
        elif ck==799850:
            pr=pair_rows(t,[r'Sales$'],r'(Total|Revenues)$',win=6)
            if pr: b=pr[0][0]/pr[1]; q+=pr[2]; d,rc=decide(a+b+1-2,fl); out.append(mk(ck,f,'Vehicle purchases (net outlay)',a,b,1.0,d,rc,fl,q,url))
            else: out.append(mk(ck,f,'Vehicle purchases (net outlay)',a,None,1.0,'reject','revenue_parse_failed',fl,q,url))
        elif ck==1170010:
            pr=pair_rows(t,[r'Used vehicle sales$'],r'NET SALES AND OPERATING REVENUES$',win=8)
            if pr: b=pr[0][0]/pr[1]; q+=pr[2]; fl.append('wholesale_vehicle_sales_excluded_as_business_sales'); d,rc=decide(a+b+1-2,fl); out.append(mk(ck,f,'Vehicle purchases (net outlay)',a,b,1.0,d,rc,fl,q,url))
            else: out.append(mk(ck,f,'Vehicle purchases (net outlay)',a,None,1.0,'reject','revenue_parse_failed',fl,q,url))
        elif ck==1690820:
            w=first_row(t,r'Wholesale vehicle sales$',minv=100,start=0.2); o=first_row(t,r'Other sales and revenues',minv=100,start=0.2); n=first_row(t,r'Net sales and operating revenues$',minv=100,start=0.2)
            if w and o and n: b=(n[0]-w[0]-o[0])/n[0]; q+=[w[1],o[1],n[1]]; fl.append('retail_vehicle_sales_computed_as_net_sales_minus_wholesale_minus_other'); d,rc=decide(a+b+1-2,fl); out.append(mk(ck,f,'Vehicle purchases (net outlay)',a,b,1.0,d,rc,fl,q,url))
            else: out.append(mk(ck,f,'Vehicle purchases (net outlay)',a,None,1.0,'reject','revenue_parse_failed',fl,q,url))
        elif ck==1040130:
            q.append(sent(t,r'direct to the consumer')); fl.append('pet_medications_mapped_to_Pets_row')
            out.append(mk(ck,f,'Pets, toys, hobbies, and playground equipment',1.0,1.0,1.0,'accept','',fl,q,url))
        elif ck in (1001082,1042642):
            pr=pair_rows(t,[r'Subscriber-related revenue'],r'Total revenue',win=6)
            r=sent(t,r'(substantial majority|majority) of our revenue comes from residential customers')
            if pr and r: b=pr[0][0]/pr[1]; q+=pr[2]+[r]; fl+=['consumer_share_qualitative_substantial_majority','pay_TV_mapped_to_Audio_and_visual_services']; d,rc=decide(a+b+1-2,fl); out.append(mk(ck,f,'Audio and visual equipment and services',a,b,1.0,d,rc,fl,q,url))
            else: out.append(mk(ck,f,'Audio and visual equipment and services',a,None,None,'reject','indeterminate',fl,[r]+q,url))
        elif ck==1272830:
            res=re.search(r'approximately (\d+)% of our (?:United States|U\.S\.) subscriber lines were for residential',re.sub(r'\s+',' ',t))
            g=re.search(r'United States \| \$? ?\|? ?([\d,]+)[^A-Za-z]{0,10}Canada \| ?\$? ?\|? ?([\d,]+)[^A-Za-z]{0,10}United Kingdom \| ?\$? ?\|? ?([\d,]+)',re.sub(r'\s+',' ',t))
            gg=None
            L=t.split('\n')
            for i,l in enumerate(L):
                r1=parse_row(l)
                if r1 and r1[0].strip()=='United States' and r1[1][0]>100000 and i+2<len(L):
                    r2=parse_row(L[i+1]);r3=parse_row(L[i+2])
                    if r2 and r3 and r2[0].strip()=='Canada' and r3[0].strip()=='United Kingdom': gg=(r1[1][0],r2[1][0],r3[1][0],cl(' // '.join(L[i:i+3])));break
            if res and gg:
                a2=gg[0]/sum(gg[:3]); c=int(res.group(1))/100; q=[cl(res.group(0)),gg[3]]; fl=['consumer_share_proxy_US_residential_subscriber_lines','revenue_geography_US_Canada_UK_only']
                d,rc=decide(a2+1+c-2,fl); out.append(mk(ck,f,'Telephone services',a2,1.0,c,d,rc,fl,q,url))
            else: out.append(mk(ck,f,'Telephone services',None,None,None,'reject','indeterminate',['residential_or_geography_not_documented'],[sent(t,r'residential')],url))
        else:
            # indeterminate rejects with category-evidence quote
            cat={**{k:'Food at home' for k in GROC},866787:'Maintenance and repairs',1012704:'Vehicle purchases (net outlay)',1234308:'Audio and visual equipment and services',1465112:'Audio and visual equipment and services',1065049:'Telephone services'}.get(ck,'')
            qq=sent(t,r'(non-?perishable|perishables?|grocery sales|general merchandise|pharmacy|fuel)[^.]{0,80}\d+(\.\d+)?\s*(%|percent)|(\d+(\.\d+)?\s*(%|percent))[^.]{0,80}(sales|revenue)') or sent(t,r'(supermarkets?|stores?|customers|subscribers)[^.]{0,200}')
            rc='indeterminate' if ck!=1012704 else 'bound_below_0.70'
            out.append(mk(ck,f,cat,None,None,None,'reject',rc,['category_or_consumer_share_not_documented'],[qq],url))
    return out
if __name__=='__main__':
    from multiprocessing import Pool
    ids=GROC+CSTORE+AUTO+OTHER
    with Pool(4) as p: res=p.map(do,ids)
    rows=[o for r in res for o in r]
    json.dump(rows,open('/home/user/wgs/customer/GROUP_A/assign_other.json','w'))
    import collections; print(collections.Counter((o['decision'],o['reason_code']) for o in rows))
    for o in rows:
        if o['decision']=='accept' or o['reason_code'] not in('indeterminate',): print(o['cik'],o['name'][:14],o['filed'],o['decision'],o['reason_code'],o['us_share'],o['category_share'],o['bound'])
