from fw import *
# ---- OSI FY2011 and Bloomin FY2012/FY2013: company-owned sales by US/intl and brand alcohol shares disclosed
def osi_family(cik,s):
    a=sel(cik,s)[0]; t=txt(cik,a)
    m=re.search(r'COMPANY-OWNED RESTAURANT SALES \(in millions\):.{0,60}?Domestic[ (1)]*[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*International[ (12)]*[ |$]*([\d,]+).{0,80}?Carrabba.s Italian Grill[ |$]*([\d,]+).{0,40}?Bonefish Grill[ |$]*([\d,]+).{0,60}?Fleming.s[^|]*\|[ |$]*([\d,]+).{0,40}?Other[ (1)]*[ |$]*([\d,]+).{0,60}?Total Company-owned restaurant sales[ |$]*([\d,]+)',t)
    assert m,(cik,s)
    od,oi,cg,bg,fl,ot,tot=[float(x.replace(',','')) for x in m.groups()]
    assert abs(od+oi+cg+bg+fl+ot-tot)<=3,(od,oi,cg,bg,fl,ot,tot)
    def al(pat):
        mm=re.search(r'Alcoholic beverages account for approximately (\d+)% of '+pat,t); return float(mm.group(1))/100
    a_od=al(r'domestic Outback Steakhouse'); a_cg=al(r'Carrabba'); a_bg=al(r'Bonefish'); a_fl=al(r'Fleming'); a_roy=al(r'Roy')
    mx=max(a_od,a_cg,a_bg,a_fl,a_roy)
    alc=od*a_od+oi*mx+cg*a_cg+bg*a_bg+fl*a_fl+ot*a_roy
    b=round(1-alc/tot,3)
    au=round(1-oi/tot,3)
    rv=re.search(r'Total revenues[ |$]*([\d,]+)',t).group(1).replace(',','')
    rv=float(rv); 
    if rv>100000: rv=rv/1000
    c=round(tot/rv,3)
    print(cik,s,tot,rv,'a',au,'b',b,'c',c,'bound',round(au+b+c-2,3))
    return au,b,c
au,b,c=osi_family('874691','12-000017')
R('874691','12-000017','accept','',a=au,b=b,c=c,flags='a_company_owned_sales_proxy_Outback_International_all_non_US;alcohol_brand_weighted_upper_bound_Outback_International_at_max_disclosed_brand_share',
  q=[r'COMPANY-OWNED RESTAURANT SALES \(in millions\):.{0,60}?Domestic[ (1)]*[ |$]*[\d,]+',r'Alcoholic beverages account for approximately 12% of domestic Outback Steakhouse.s restaurant sales'],
  note='first pass used a=1.0 unverified and b=0.70; sales by US/intl and per-brand alcohol shares are disclosed')
for s in ['13-000038','14-000056']:
    au,b,c=osi_family('1546417',s)
    bd=au+b+c-2
    R('1546417',s,'accept' if bd>=0.70 else 'reject','bound_below_0.70',a=au,b=b,c=c,flags='a_company_owned_sales_proxy_Outback_International_all_non_US;alcohol_brand_weighted_upper_bound_Outback_International_at_max_disclosed_brand_share',
      q=[r'COMPANY-OWNED RESTAURANT SALES \(in millions\):.{0,60}?Domestic[ (1)]*[ |$]*[\d,]+',r'Alcoholic beverages account for approximately 11% of domestic Outback Steakhouse.s restaurant sales'],
      note='extra re-read (not extraction label): first pass used store-count a and unweighted alcohol; sales by US/intl and per-brand alcohol shares are disclosed')
# ---- BLOOMIN FY2014-FY2017: consolidated alcohol share and US revenue disclosed
a_='15-000027'; t=txt('1546417',sel('1546417',a_)[0])
fr=float(re.search(r'Revenue in foreign countries and Guam represented (\d+)%',t).group(1))/100
rs,tr=nums('1546417',sel('1546417',a_)[0],r'Restaurant sales[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Other revenues[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total revenues[ |$]*([\d,]+)')
R('1546417',a_,'accept','',a=round(1-fr,3),b=0.85,c=round(rs/tr,3),flags='a_foreign_and_Guam_revenue_share_disclosed;b_consolidated_alcohol_15pct_disclosed',
  q=[r'Revenue in foreign countries and Guam represented 13% , 9% and 8%[^.]{0,60}',r'Alcoholic beverage sales represent 15% of our consolidated restaurant sales',r'Restaurant sales[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Other revenues[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total revenues[ |$]*[\d,]+'],
  note='first pass carried forward a stale brand-weighted b=0.71 and did not use the revenue-geography sentence')
for s in ['16-000109','17-000012','18-000042']:
    a=sel('1546417',s)[0]; t=txt('1546417',a)
    us,intl=nums('1546417',a,r'Total revenues[ |]*U\.S\.[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*International[ |$]*([\d,]+)')
    rs,fo,tr=nums('1546417',a,r'Restaurant sales[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*(?:Other|Franchise and other) revenues[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total revenues[ |$]*([\d,]+)')
    # use first consolidated table: take match for consolidated (largest restaurant sales)
    cons=[m for m in re.finditer(r'Restaurant sales[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*(?:Other|Franchise and other) revenues[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total revenues[ |$]*([\d,]+)',t)]
    best=max(cons,key=lambda m:float(m.group(3).replace(',','')))
    rs,tr=float(best.group(1).replace(',','')),float(best.group(3).replace(',',''))
    al=float(re.search(r'Alcoholic beverage sales represent (\d+)% of our consolidated restaurant sales',t).group(1))/100
    print('bloomin',s,us,intl,rs,tr,al)
    R('1546417',s,'accept','',a=round(us/(us+intl),3),b=round(1-al,3),c=round(rs/tr,3),flags='a_US_segment_revenue_share;b_consolidated_alcohol_share_disclosed',
      q=[r'Total revenues[ |]*U\.S\.[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*International[ |$]*[\d,]+',r'Alcoholic beverage sales represent \d+% of our consolidated restaurant sales'],
      note='first pass carried forward stale b=0.71 and flagged US share unverified although segment revenue is disclosed')
