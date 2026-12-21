import sys,re,os,csv,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import g,mix,evalcfg
B='/home/user/wgs/customer/GROUP_B/'
FOREIGN=r'(?:Canad\w*|United Kingdom|U\.K\.|Mexico|Japan|Europe\w*|Australia\w*|China|Hong Kong|Switzerland|Ireland|Germany|France|Brazil|Korea)'
# foreign store/operation evidence (excludes sourcing language)
RISKCTX=r'(?:vendors?|suppliers?|manufactur\w+|sourc\w+|import\w*|produced|purchas\w+|factories|tariff|currency|exchange rates?)'
FO_PATS=[
 r'\b'+FOREIGN+r'\b[^.\n]{0,100}\b(?:stores?|operations?|segment|websites?|revenues?|net sales|customers?|clubs?|theatres?|theaters?|locations?|subsidiar\w+|boutiques?|outlets?|salons?|franchis\w+)\b',
 r'\b(?:stores?|operations?|segment|websites?|revenues?|net sales|customers?|clubs?|theatres?|theaters?|locations?|subsidiar\w+|boutiques?|outlets?|salons?|franchis\w+)\b[^.\n]{0,100}\b'+FOREIGN+r'\b',
 r'\binternational\s+(?:segment|stores?|operations?|sales|revenues?|business|division|markets?|expansion|e-?commerce|net sales|franchis\w+|licens\w+)',
]
FUT=r'(?:served as|prior to|board|director|president|experience|exhibit|incorporated by reference|joinder|agreement|expan|trademark|intend|plan|expect|may open|will open|announced|could|would|risks?|border|continue to evaluate|potential|opportunit|future|if we)'
FO_IGNORE={'6885':r'Mexic','863456':r'international markets','1211351':r'international markets','1337885':r'French court','1399935':r'DataMonitor','1610250':r'Hong Kong','1096376':r'legally dissolved','1168696':r'digital in-theatre network','19353':r'international operations and therefore'}
CURCIK=[None]
def fo_hits(t):
    hits=[]
    for p in FO_PATS:
        for m in re.finditer(p,t,re.I):
            ms=t[m.start():m.end()]
            s=t[max(0,m.start()-160):m.end()+120]
            if re.search(RISKCTX,ms,re.I): continue
            if re.search(r'(?:prime rate|interest rate|LIBO|EURIBO|bank of|royal bank|credit agreement|loan|facility)',s,re.I): continue
            if re.search(FUT,t[max(0,m.start()-120):m.end()+60],re.I): continue
            if re.search(r'(?:sourc|manufactur|vendor|supplier|product(?:ion|ed)|import|factory|factories)',s,re.I): continue
            ig=FO_IGNORE.get(CURCIK[0])
            if ig and re.search(ig,s,re.I): continue
            hits.append(re.sub(r'\s+',' ',s))
    return hits
def foreign_pct(t):
    pats=[r'(?:international|foreign|Canad\w*|outside (?:of )?the (?:U\.S\.|United States)|U\.K\.|Europe\w*)\b[^.\n]{0,80}?(?:net sales|total sales|revenues?|net revenues?)[^.\n]{0,40}?(?:represent\w*|account\w*|compris\w*|were|was|totaled|of)[^.\n]{0,40}?(\d+(?:\.\d+)?)\s?(?:%|percent)',
          r'(\d+(?:\.\d+)?)\s?(?:%|percent) of (?:our |the Company.s )?(?:total |consolidated )?(?:net )?(?:sales|revenues?)\s+(?:was|were|came|is|are|from)[^.\n]{0,60}(?:Canad\w*|international|foreign|outside (?:of )?the (?:U\.S\.|United States))']
    for p in pats:
        for m in re.finditer(p,t,re.I):
            s=t[max(0,m.start()-60):m.end()+60]
            if re.search(r'currenc|denominat|transacted|exchange rate|purchas|sourc|stores? (?:sales|in)',s,re.I): continue
            return float(m.group(1)),re.sub(r'\s+',' ',s)
    return None,None
EXPL=r'(?:has|have|had) no (?:international|foreign) (?:sales|operations)|no operations outside (?:of )?the (?:United States|U\.S\.)|all of (?:our|the Company.s) (?:operations|revenues?|net sales|stores|sales|customers)[^.\n]{0,60}(?:in|within|from) the (?:United States|U\.S\.)|substantially all of (?:our|the Company.s) (?:revenues?|net sales|operations|sales)[^.\n]{0,80}(?:United States|U\.S\.)|(?:operates?|operated) (?:solely|only|exclusively) in the (?:United States|U\.S\.)|(?:only|exclusively) in the (?:United States|U\.S\.)|primarily (?:in|within) the United States|sales (?:are|were) (?:made )?(?:primarily|principally) (?:in|to) (?:customers in )?the United States'
BENIGN=r'(?:intercompany|sponsoring bank|issuing bank|visa|credit card|served as|vice president|chief|licensed products|advance royalty|royalty revenue when sales|associated with its wholesale division|net royalty revenue|sales royalty income|wholesale division of)'
def whl_hits(t):
    out=[]
    for m in re.finditer(r'wholesale (?:segment|sales|business|operations|revenue|division|customers)|franchise (?:revenue|royalt\w+|fees|stores?|agreements?)|royalt(?:y|ies) (?:revenue|income)',t,re.I):
        s=t[max(0,m.start()-160):m.end()+160]
        if re.search(BENIGN,s,re.I): continue
        out.append(re.sub(r'\s+',' ',s))
    return out
APP_KEEP=re.compile(r'\b(apparel|shoes?|footwear|accessor\w*|men\S*|women\S*|child\w*|junior\w*|misses|dress\w*|intimate\w*|outerwear|sportswear|special sizes|jewelry|handbags?|lingerie|young|boutique|kids|ladies\S*|haberdashery)\b',re.I)
APP_DROP=re.compile(r'(cosmetic|beauty|fragrance|home|furniture|gift|other(?! apparel)|service|total|weeks|fiscal|merchandise category|department|construction|sephora|food|electronics|toys|stores)',re.I)
def mixb(adsh,tag):
    r=mix.parse(adsh,16)
    if not r: return None,None
    rows=r[1]
    keep=[(l,v) for l,v in rows if v<100 and not (201<=v<=204) and APP_KEEP.search(l) and not APP_DROP.search(l)]
    # special: labels like "Ladies' accessories and lingerie" ok
    tot=sum(v for l,v in rows if l.lower().startswith('total'))
    body=sum(v for l,v in rows if not l.lower().startswith('total') and v<100 and not (201<=v<=204))
    if not keep or not (94.5<=body<=102.5): return None,None
    b=sum(v for l,v in keep)
    return b/100.0,'; '.join(f'{l} {v:g}%' for l,v in rows)
def quote(t,pat,w=140):
    m=re.search(pat,t,re.I)
    if not m: return ''
    return re.sub(r'\s+',' ',t[max(0,m.start()-40):m.start()+w+40])[:300]
STATES=r'(?:[\d,]+|\w+) (?:\w+ ){0,4}(?:stores?|locations?|theatres?|clubs?)[^.\n]{0,60}\b(\d+) states'
def evaluate(f):
    cik=f['cik'];adsh=f['adsh'];cat,bm,anch,tag=evalcfg.CFG[cik];CURCIK[0]=cik
    t=g.T(adsh);url=g.U[adsh][2]
    out=dict(cik=cik,name=NM[cik],adsh=adsh,filed=f['filed'],period=f['period'],category=cat,us_share='',category_share='',direct_share='',bound='',decision='',reason_code='',flags=[],evidence_quote='',evidence_url=url,reviewer='customer_GROUP_B_auto+director_review_pending')
    ev=[]
    # ---- a
    fo=fo_hits(t)
    a=None
    pct0,q0=foreign_pct(t)
    ex=re.search(EXPL,t,re.I)
    if pct0 is not None:
        a=1-pct0/100.0; out['flags'].append('a_from_foreign_pct_statement'); ev.append('A: '+q0)
    elif ex and not re.search(r'(?:Canad\w*|U\.K\.|United Kingdom|Europe\w*)[^.\n]{0,60}(?:stores?|operations)',t[max(0,ex.start()-300):ex.end()+300],re.I) and not [h for h in fo if re.search(r'\d|international (?:operations|segment|sales|revenue)',h,re.I)]:
        a=1.0; out['flags'].append('a_explicit_all_us_statement'); ev.append('A: '+re.sub(r'\s+',' ',t[max(0,ex.start()-80):ex.end()+120]))
    elif not fo:
        a=1.0
        q=quote(t,STATES) or quote(t,r'all of our (?:stores|operations|locations)[^.]{0,80}(?:United States|U\.S\.)') or quote(t,r'\b(?:stores?|locations)\b[^.]{0,80}\bstates\b')
        out['flags'].append('a_no_foreign_operations_found_us_locations')
        ev.append('A: '+q)
    else:
        out['flags'].append('foreign_operations_revenue_share_undisclosed'); ev.append('A_foreign: '+fo[0])
    # ---- b
    b=None
    if bm=='desc':
        qq=quote(t,anch) or quote(t,r'(?:leading|largest|national|premier)?[^.\n]{0,40}(?:specialty )?(?:retailer|retail chain|retail company|retailers?) (?:of|offering|that|devoted|focused|with)[^.\n]{0,200}') or quote(t,r'(?:operat\w+|own\w*)[^.\n]{0,60}(?:stores|boutiques|clubs|theatres)[^.\n]{0,120}')
        if qq: b=1.0; out['flags'].append('b_descriptive_single_category'); ev.append('B: '+qq)
        else: out['flags'].append('anchor_not_found')
    elif bm in('mix','mixN'):
        b,desc=mixb(adsh,tag)
        if b is None: out['flags'].append('mix_table_not_parsed')
        else: ev.append('B: mix '+desc[:220])
    elif bm=='num': 
        b=NUMB(cik,t,adsh,out,ev)
    else:
        out['flags'].append('no_numeric_category_disclosure')
    # ---- c
    wh=whl_hits(t)
    c=None
    if not wh: c=1.0; out['flags'].append('c_no_wholesale_or_franchise_found')
    else:
        c=NUMC(cik,t,wh,out,ev)
    out['us_share']='' if a is None else round(a,3); out['category_share']='' if b is None else round(b,3); out['direct_share']='' if c is None else round(c,3)
    ub=None
    if a is not None and b is not None and c is None: ub=a+b-1.0
    if ub is not None and ub<0.70:
        out['decision']='reject'; out['reason_code']='bound_lt_70'; out['bound']=round(max(0.0,ub),3); out['flags'].append('upper_bound_with_c_le_1')
    elif a is None or b is None or c is None:
        out['decision']='reject'; out['reason_code']='indeterminate'
        miss=[n for n,v in(('us',a),('category',b),('direct',c)) if v is None]; out['flags'].append('missing:'+','.join(miss))
    else:
        bound=max(0.0,a+b+c-2.0); out['bound']=round(bound,3)
        if bound>=0.70: out['decision']='accept'; out['reason_code']='bound_ge_70'
        else: out['decision']='reject'; out['reason_code']='bound_lt_70'
    if out['bound']=='' and a is not None and c is not None and b is not None and c is not None: out['bound']=round(max(0.0,a+b+c-2.0),3)
    if cik=='724742':
        out['decision']='reject'; out['reason_code']='indeterminate'; out['flags'].append('syms_chapter11_liquidation_no_continuing_consumer_sales')
    out['evidence_quote']=' || '.join(x[:300] for x in ev)[:900]
    out['flags']=';'.join(out['flags'])
    return out
def NUMB(cik,t,adsh,out,ev):
    # issuer-specific numeric category share
    if cik=='19353':
        m=re.search(r'plus-size apparel represented approximately (\d+)% of our total net sales',t,re.I)
        if m: ev.append('B: '+quote(t,r'plus-size apparel represented approximately')); return int(m.group(1))/100
        return None
    if cik in('722077','889570','1168696','1411579','1510326'):
        m=re.search(r'concessions? (?:sales|revenues?)[^.]{0,80}?(\d+(?:\.\d+)?)\s?%|(\d+(?:\.\d+)?)\s?%[^.]{0,60}concessions',t,re.I)
        mq=quote(t,r'concessions? (?:sales|revenues?)[^.]{0,80}?\d+(?:\.\d+)?\s?%')
        # admissions share from revenues table not parsed; admissions = 100 - concessions - other (other not parsed) => cannot document >=70 unless admissions stated
        m2=re.search(r'admissions? (?:revenues?|sales)?[^.]{0,80}?(\d+(?:\.\d+)?)\s?%\s+of (?:our )?total revenues',t,re.I)
        if m2: ev.append('B: '+quote(t,r'admissions? (?:revenues?|sales)?[^.]{0,80}?\d+(?:\.\d+)?\s?%\s+of (?:our )?total revenues')); return float(m2.group(1))/100
        if mq: ev.append('B(concessions only): '+mq)
        out['flags'].append('admissions_share_not_stated_only_concessions')
        return None
    if cik=='1399935':
        vals={}
        for k in('Apparel','Jewelry','Accessories','Gifts'):
            m=re.search(k+r' (\d+)% of Net Sales',t)
            if m: vals[k]=int(m.group(1))
        if 'Apparel' in vals and 'Jewelry' in vals and 'Accessories' in vals:
            ev.append('B: '+quote(t,r'Apparel \d+% of Net Sales',200)); return (vals['Apparel']+vals['Jewelry']+vals['Accessories'])/100
        return None
    if cik=='880460':
        m=re.search(r'(\d+(?:\.\d+)?)%[^.]{0,40}of our net sales[^.]{0,80}retail division',t,re.I)
        out['flags'].append('b_descriptive_fragrance'); ev.append('B: '+quote(t,r'specialty retailer of perfumes and fragrances'));return 1.0
    return None
def NUMC(cik,t,wh,out,ev):
    if cik=='880460':
        m=re.search(r'approximately (\d+(?:\.\d+)?)% and (\d+(?:\.\d+)?)% of our net sales[^.]{0,120}retail division',t,re.I)
        if m: ev.append('C: '+quote(t,r'approximately \d+(?:\.\d+)?% and \d+(?:\.\d+)?% of our net sales[^.]{0,120}retail division')); return float(m.group(1))/100
        out['flags'].append('wholesale_share_not_parsed'); return None
    out['flags'].append('wholesale_or_franchise_mentions:%d'%len(wh)); ev.append('C_mention: '+wh[0])
    # benign contexts
    if all(re.search(r'(licensed departments|no franchise|do not franchise|not franchise)',h,re.I) for h in wh): return 1.0
    return None
NM={r['cik']:r['name'] for r in csv.DictReader(open(B+'screen.csv'))}
if __name__=='__main__':
    ciks=set(sys.argv[1:]) or set(NM)
    rows=[evaluate(f) for f in g.F if f['cik'] in ciks and f['adsh'] in g.U and g.U[f['adsh']][3] not in('','None')]
    if not sys.argv[1:]:
        w=csv.DictWriter(open(B+'assignments_raw.csv','w',newline='',encoding='utf-8'),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for r in rows: print(r['cik'],r['filed'],r['decision'][:3],r['us_share'],r['category_share'],r['direct_share'],r['bound'],r['flags'][:110])
