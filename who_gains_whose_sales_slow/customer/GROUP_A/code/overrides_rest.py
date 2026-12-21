import re,sys
sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from revtab import parse_row
def _clean(s): return re.sub(r'\s+',' ',s).strip()[:300]
def c_rows(t,direct_rx,total_rx,start=0.2,win=40,minval=1000):
    """first row matching direct_rx (value>=minval) and a total row within +-win lines with total>=direct. returns (c,quote)"""
    L=t.split('\n'); n=len(L)
    for i,l in enumerate(L):
        if i/n<start: continue
        r=parse_row(l)
        if r and re.match(direct_rx,r[0].strip(),re.I) and r[1][0]>=minval:
            d=r[1][0]
            for j in list(range(i+1,min(n,i+win)))+list(range(max(0,i-win),i)):
                rr=parse_row(L[j])
                if rr and re.match(total_rx,rr[0].strip(),re.I) and rr[1][0]>=d and rr[1][0]<=3*d:
                    return d/rr[1][0],_clean(L[i])+' // '+_clean(L[j])
            # fallback: first total row anywhere with first value in [d,3d]
            for j,l2 in enumerate(L):
                rr=parse_row(l2)
                if rr and re.match(total_rx,rr[0].strip(),re.I) and d<=rr[1][0]<=3*d:
                    return d/rr[1][0],_clean(L[i])+' // '+_clean(L[j])
    return None
def line_quote(t,rx):
    m=re.search(rx,re.sub(r'\s+',' ',t),re.I)
    if not m: return None
    s=re.sub(r'\s+',' ',t); return _clean(s[max(0,m.start()-60):m.end()+120])
# issuer/filing-level c overrides: function(t,filed)->(c,quote) or None
def c_override(ck,filed,t):
    y=filed[:4]
    if ck==868611: return c_rows(t,r'Company Drive-In sales',r'Total revenues')
    if ck==807882 and y in('2010','2011'): return c_rows(t,r'Company restaurant sales',r'Total revenues')
    if ck==779544 and y=='2011':
        q=line_quote(t,r'Food and beverage sales[^.]{0,200}'); return None
    if ck==809248 and y>='2015':
        q=line_quote(t,r'Restaurant sales \| \$ \| [\d,]+ \| \$ \| [\d,]+ \| \$ \| [\d,]+'); return (1.0,q) if q else None
    if ck==1394156 and y=='2015': return c_rows(t,r'Food and beverage sales',r'Total revenues',minval=1000)
    if ck==1048620 and y in('2012','2014'):
        q=line_quote(t,r'Restaurant revenue \| 100\.0'); return (1.0,q) if q else None
    if ck==30697 and y<='2016':
        # sales vs franchise revenues
        L=t.split('\n'); n=len(L); d=f=None; qd=qf=None
        for i,l in enumerate(L):
            if i/n<0.2: continue
            r=parse_row(l)
            if not r: continue
            if d is None and re.match(r'Sales$',r[0].strip(),re.I) and r[1][0]>=100000: d=r[1][0];qd=_clean(l)
            elif d is not None and f is None and re.match(r'Franchise revenues?$',r[0].strip(),re.I): f=r[1][0];qf=_clean(l);break
        if d and f: return d/(d+f),qd+' // '+qf
        if y>='2016':
            m=re.search(r'Sales \| \$ \| ([\d,\.]+) \| \$ \| \([\d,\.]+ \| \) \| \$ \| ([\d,\.]+)',t)
        return None
    if ck==30697 and y>='2017':
        for rx_d,rx_t in [(r'Sales',r'(Total revenues|Revenues)')]:
            L=t.split('\n'); 
            for i,l in enumerate(L):
                m=re.match(r'\s*Sales \| ([\d,\.]+) \| (\d+\.\d) \| % \|',l) or re.match(r'\s*Sales \| \$ \| ([\d,\.]+) \| (\d+\.\d) \| % \|',l)
                if m: return float(m.group(2))/100,_clean(l)
    if ck==33769:
        fl=re.sub(r'\s+',' ',t)
        if y=='2011':
            m=re.search(r'Restaurant segment net sales accounted for (\d+\.\d) percent of total net sales',fl)
            return (float(m.group(1))/100,_clean(fl[m.start()-40:m.end()+60])) if m else None
        m=re.search(r'Bob Evans.? Restaurants \| \$ \| ([\d,]+) \| \$ \| ([\d,]+) \| \$ \| ([\d,]+) \| Mimi.s Caf. \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| (?:BEF )?Foods \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+)',fl)
        if m:
            g=[float(x.replace(',','')) for x in m.groups()]; return (g[0]+g[3])/g[9],_clean(m.group(0))
        m=re.search(r'Bob Evans.? Restaurants \| \$ \| ([\d,]+) \| \$ \| ([\d,]+) \| \$ \| ([\d,]+) \| (?:BEF )?Foods \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \|',fl)
        if m:
            g=[float(x.replace(',','')) for x in m.groups()]; return g[0]/(g[0]+g[3]),_clean(m.group(0))
        m=re.search(r'Net sales \| Bob Evans.? Restaurants \| \$ \| ([\d,]+) \| \$ \| ([\d,]+) \| \$ \| ([\d,]+) \| Mimi.s Caf. \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| Foods \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+)',fl)
        if m:
            g=[float(x.replace(',','')) for x in m.groups()]; return (g[0]+g[3])/g[9],_clean(m.group(0))
        if y=='2017': return (0.0,line_quote(t,r'In April 2017, we completed the sale of the Bob Evans Restaurants business'))
    return None
# alcohol-weighted overrides / a overrides are applied in build_rest via functions below

def a_override(ck,filed,t):
    """returns (a,quote,flag) or None"""
    fl=re.sub(r'\s+',' ',t)
    if ck in (1546417,874691):
        m=re.search(r'Company-owned[—–-] ?domestic[^|]{0,6}\|[^0-9]{0,6}([\d,]+)[^A-Za-z]{0,40}Company-owned[—–-] ?international[^|]{0,12}\|[^0-9]{0,6}([\d,]+)',fl)
        if m:
            d=float(m.group(1).replace(',','')); i=float(m.group(2).replace(',',''))
            return d/(d+i),_clean(m.group(0)),'a_count_proxy_company_owned_restaurants'
        m=re.search(r'Number of restaurants[^|]{0,40}\| Domestic[^|]{0,8}\| ?([\d,]+)[^A-Za-z]{0,20}International[^|]{0,8}\| ?([\d,]+)',fl)
        return None
    if ck==30697:
        m=re.search(r'Revenues \| \$ \| ([\d,]+) \| \$ \| ([\d,]+) \| \$ \| ([\d,]+) \| \$ \| ([\d,]+) \|',fl)
        if m:
            g=[float(x.replace(',','')) for x in m.groups()]
            if abs(sum(g[:3])-g[3])<=1.5 and g[3]>1000: return g[0]/g[3],_clean(m.group(0)),'a_total_revenue_geography_proxy'
    if ck==1627487:
        m=re.search(r'US Restaurant \| \$ \| ([\d,]+) \|[^A-Za-z]{0,30}Brazil Restaurant \| ([\d,]+) \|[^A-Za-z]{0,40}Other \| ([\d,]+)',fl)
        if m:
            g=[float(x.replace(',','')) for x in m.groups()]; return g[0]/(g[0]+g[1]+g[2]),_clean(m.group(0)),'a_segment_revenue'
    return None

def darden_alcohol(t):
    """upper bound on company alcohol share: named large brands weighted by their sales, remainder at the max disclosed brand share"""
    fl=re.sub(r'\s+',' ',t)
    br={}
    for m in re.finditer(r"alcoholic beverages acc ?ounting for ([\d\.]+) percent of ([A-Za-z' 0-9]+?)(?:’s|'s|’|') sales",fl):
        br.setdefault(m.group(2).strip(),(float(m.group(1)),_clean(fl[max(0,m.start()-60):m.end()])))
    seg={}; total=None
    for l in t.split('\n'):
        r=parse_row(l)
        if not r: continue
        lab=re.sub(r'\s*\(\d\)$','',r[0].strip())
        if lab in('Red Lobster','Olive Garden','LongHorn Steakhouse') and lab not in seg and len(r[1])>=3 and r[1][0]>=500 and re.search(r'\d,\d{3}\.\d',l):
            seg[lab]=(r[1][0],_clean(l))
        if total is None and lab=='Sales' and len(r[1])>=3 and r[1][0]>3000 and re.search(r'\d,\d{3}\.\d',l) and '%' in l: total=r[1][0]
    if 'Olive Garden' not in seg or 'LongHorn Steakhouse' not in seg or not total or not br: return None
    mx=max(v[0] for v in br.values())
    acc=0.0; share=0.0; parts=[]
    for lab,(v,q) in seg.items():
        if lab in br:
            acc+=v*br[lab][0]; share+=v; parts.append(f'{lab} {v:g}x{br[lab][0]:g}%')
        else: return None
    rest=total-share
    acc+=rest*mx; parts.append(f'other brands {rest:g}x{mx:g}% (max disclosed brand share)')
    return acc/total,_clean('upper bound: '+'; '.join(parts)+' of sales '+f'{total:g}'+' || '+' || '.join(x[1] for x in list(br.values())[:1])+' || '+seg['Olive Garden'][1]),'alcohol_upper_bound_brand_weighted'
