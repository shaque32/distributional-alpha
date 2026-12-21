from fw import *
# ---- DARDEN FY2010-FY2014 (brand-weighted alcohol upper bound, restaurant-count US proxy)
BR=r"((?:Olive Garden|Red Lobster|LongHorn Steakhouse|The Capital Grille|Bahama Breeze|Seasons 52|Eddie V.s|Yard House))[’']?s? sales of \$ ?([\d.,]+) (billion|million)"
AL=r"alcoholic beverages accounting for ([\d.]+) percent of ((?:The )?[A-Z][A-Za-z0-9 .’'-]*?)[’']?s? sales"
for s in ['10-165061','11-194810','12-000031','13-000027','14-000064']:
    a=sel('940944',s)[0]; t=txt('940944',a)
    sales={};
    for m in re.finditer(BR,t):
        sales.setdefault(m.group(1),float(m.group(2).replace(',',''))*(1000 if m.group(3)=='billion' else 1))
    al={}
    for m in re.finditer(AL,t):
        k=re.sub(r'Olive.*Garden','Olive Garden',m.group(2)); al.setdefault(k,float(m.group(1)))
    tot=None
    for pat in [r'Sales[ |$]*([\d,]+\.\d)[ |$]*[\d,]+\.\d[ |$]*[\d,]+\.\d']:
        m=re.search(pat,t); tot=float(m.group(1).replace(',','')) if m else None
    assert tot,a
    # brands with disclosed sales
    keys=[k for k in sales if k in al and not (s=='14-000064' and k=='Red Lobster')]
    known=sum(sales[k] for k in keys); alc=sum(sales[k]*al[k]/100 for k in keys)
    rem=tot-known
    mx=max(v for k,v in al.items() if k not in ('Red Lobster','Olive Garden','LongHorn Steakhouse')) if s!='x' else 0
    alc+=rem*mx/100
    b=round(1-alc/tot,3)
    own,lease=nums('940944',a,r'([\d,]+) were located on owned sites and ([\d,]+) were located on leased')
    can=nums('940944',a,r'[Ii]n Canada, we operated (\d+) restaurants')[0]
    au=round(1-can/(own+lease),3)
    print(s,tot,keys,round(rem,1),mx,b,au)
    R('940944',s,'accept','',a=au,b=b,c=1.0,
      flags='a_count_proxy_Canada_restaurants_all_non_US;alcohol_brand_weighted_upper_bound_remaining_sales_at_max_disclosed_brand_share;c_sales_principally_food_and_beverage',
      q=[r'In Canada, we operated \d+ restaurants[^.]{0,80}',r'alcoholic beverages accounting for [\d.]+ percent of LongHorn Steakhouse.s sales',r'Olive Garden.?s? sales of \$ ?[\d.,]+ (billion|million)'],
      note='alcohol disclosed per brand and brand sales disclosed in MD&A; first pass applied no weighting')
