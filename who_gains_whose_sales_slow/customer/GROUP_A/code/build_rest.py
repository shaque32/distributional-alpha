import sys,re,csv,json,os; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from extract import *; from screenlist import *; from revsplit import revenue_split,NONDIR; from proceed_list import REST
from alc_cfg import ALC
import overrides_rest as OR
C_OVR={};A_OVR={};CAT_OVR={};B_OVR={};ALC_OVR={}
NONCAT=re.compile(r'(?i)(retail|gift|amusement|package|merchandise|vending|game|entertainment|liquor|dough)')
def cleanq(s): return re.sub(r'\s+',' ',s).strip()[:300]
def rowquote(t,r):
    L=t.split('\n'); i=r['line']; k=len(r['comp'])
    seg=[l.strip() for l in L[max(0,i-k-1):i+1] if '|' in l]
    return cleanq(' // '.join(seg))
def do_issuer(ck):
    out=[]
    if True:
        fs=sorted(by[str(ck)],key=lambda f:f['filed'])
        last_alc=None; last_alc_q=None
        for f in fs:
            t=load(ck,f['adsh']); fl=flat(t); key=(ck,f['adsh'])
            url=open(f"{CACHE}/{ck}_{f['adsh']}.meta").read().strip()
            r=revenue_split(t)
            flags=[]; quotes=[]
            co=OR.c_override(ck,f['filed'],t)
            if co: C_OVR[key]=co
            # c and category share
            if key in C_OVR: c,cq=C_OVR[key]; quotes.append(cq); flags.append('c_manual')
            elif r:
                c=r['share']; quotes.append(rowquote(t,r))
            else:
                c=None
            catshare=1.0
            if r and key not in C_OVR:
                dcomp=[x for x in r['comp'] if not NONDIR.search(x[0])]
                tot_d=sum(x[1] for x in dcomp); nc=sum(x[1] for x in dcomp if NONCAT.search(x[0]))
                if tot_d>0: catshare=1-nc/tot_d
            if key in B_OVR: catshare=B_OVR[key]; flags.append('b_manual')
            # alcohol
            alc=None; aq=None
            if ck==940944:
                dz=OR.darden_alcohol(t)
                if dz: ALC_OVR[key]=(dz[0],dz[1]); flags.append(dz[2])
                else: flags.append('alcohol_weighting_unresolved')
            if key in ALC_OVR: alc,aq=ALC_OVR[key]
            elif ck in ALC:
                v=[]
                for m in re.finditer(ALC[ck],fl,re.I):
                    g=[x for x in m.groups() if x]
                    if g: v.append((float(g[0]),cleanq(fl[max(0,m.start()-80):m.end()+80])))
                if v: alc,aq=max(v)
            if alc is None and last_alc is not None: alc,aq=last_alc,last_alc_q; flags.append('alcohol_carried_forward')
            elif alc is not None: last_alc,last_alc_q=alc,aq
            na=re.search(r'(?i)[^.]{0,120}(do(es)? not|not) (currently )?(serve|sell|offer)[^.]{0,30}alcohol[^.]{0,80}',fl)
            if alc is None and na: alc=0.0; aq=cleanq(na.group(0)); 
            if alc is None: flags.append('alcohol_undisclosed'); alc=0.0
            else: quotes.append(aq)
            b=catshare*(1-alc/100)
            # a
            ao=OR.a_override(ck,f['filed'],t)
            if ao: A_OVR[key]=ao
            if key in A_OVR: a,aqt,ab=A_OVR[key]; flags.append(ab)
            elif ck in (30697,1546417,874691,1627487):
                a=1.0; aqt=None; flags.append('us_share_unverified')
            else:
                a=1.0
                aqt=None
                for pat in [r'[^.]{0,120}\b(restaurants?|stores?|units?|locations|shacks|cafes?|bakery-cafes|bistros|shops|steakhouses|drive-ins)\b[^.]{0,80}\b(in|across|throughout|within) (\d+|[a-z\-]+) states[^.]{0,80}',
                            r'[^.]{0,100}(all|substantially all) of (our|the Company.s)[^.]{0,120}(United States|U\.S\.)[^.]{0,80}',
                            r'[^.]{0,120}\b\d+\s+(company-owned |company-operated |owned and operated )?(restaurants|stores|units|shops|locations|bistros|steakhouses)\b[^.]{0,100}\b(states|United States)\b[^.]{0,60}',
                            r'[^.]{0,100}(restaurants?|stores?)[^.]{0,60}located in[^.]{0,80}(states|United States|Texas|Ohio|California|Florida|New York|Georgia)[^.]{0,60}',
                            r'[^.]{0,160}(restaurants?|drive-ins?|stores?|units?)[^.]{0,120}\bstates\b[^.]{0,60}',
                            r'[^.]{0,120}\b(Texas|Idaho|Oregon|Washington|Colorado|California|Oklahoma|Georgia|Ohio|Florida)\b[^.]{0,120}(restaurants?|drive-ins?|stores?|units?)[^.]{0,60}']:
                    m=re.search(pat,fl,re.I)
                    if m: aqt=cleanq(m.group(0)); break
                if aqt is None: flags.append('us_share_unverified')
                else: flags.append('a_us_listing')
            if aqt: quotes.append(aqt)
            if c is None:
                dec,rc,bound='reject','revenue_parse_failed',None
            else:
                bound=max(0.0,a+b+c-2)
                dec='accept' if bound>=0.70 and 'us_share_unverified' not in flags and 'alcohol_weighting_unresolved' not in flags else 'reject'
                rc='' if dec=='accept' else ('us_share_unverified' if 'us_share_unverified' in flags else ('alcohol_weighting_unresolved' if 'alcohol_weighting_unresolved' in flags else 'bound_below_0.70'))
            cat=CAT_OVR.get(ck,'Food away from home')
            out.append(dict(cik=ck,name=[x['name'] for x in cands if int(x['cik'])==ck][0],adsh=f['adsh'],filed=f['filed'],period=f['period'],category=cat,
                us_share=round(a,3),category_share=round(b,3),direct_share=(round(c,3) if c is not None else ''),bound=(round(bound,3) if bound is not None else ''),
                decision=dec,reason_code=rc,flags=';'.join(flags),evidence_quote=' || '.join(q for q in quotes if q),evidence_url=url,reviewer='GROUP_A_customer_researcher'))
    return out
def main():
    from multiprocessing import Pool
    with Pool(4) as p: res=p.map(do_issuer,REST,chunksize=1)
    return [o for r in res for o in r]
if __name__=='__main__':
    out=main()
    json.dump(out,open('/home/user/wgs/customer/GROUP_A/assign_rest.json','w'))
    import collections
    print(collections.Counter((o['decision'],o['reason_code']) for o in out))
    for o in out:
        if o['decision']=='reject' or 'alcohol_undisclosed' in o['flags']: print(o['cik'],o['name'][:14],o['filed'],o['bound'],o['direct_share'],o['category_share'],o['reason_code'],o['flags'])
