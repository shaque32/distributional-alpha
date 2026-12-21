from fw import *
DESC='b_descriptive_single_category'
# ---- ZUMIEZ: net sales US vs foreign table; hardgoods (+other) excluded from b
Z='1318008'
for a in byc[Z]:
    t=txt(Z,a)
    m=re.search(r'Net sales \(1\):.{0,300}?United States[ |$]*([\d,]+).{0,120}?Foreign[ |$]*([\d,]+).{0,120}?Total net sales[ |$]*([\d,]+)',t)
    hg=int(re.search(r'Hardgoods[ |]*(\d+)[ |]*%',t).group(1))
    mo=re.search(r'Other[ |]*(\d+)[ |]*%[ |]*\|[ |]*\d+[ |]*%',t)
    oth=int(mo.group(1)) if mo else 0
    if m:
        us,fo,tot=[float(x.replace(',','')) for x in m.groups()]; au=round(us/tot,3); fl='a_US_share_from_geographic_net_sales_table'
        q=[r'Net sales \(1\):.{0,200}?Total net sales[^A-Za-z]{0,40}', r'Hardgoods[ |]*\d+[ |]*%']
        note=f'US net sales {us:,.0f} of {tot:,.0f}; hardgoods {hg}%'+(f' and other {oth}%' if oth else '')+' excluded from b'
    else:
        au=round(1-10/444,3); fl='a_store_count_proxy'
        q=[r'we operated \d+ stores in the United States and \d+ stores in Canada', r'Hardgoods[ |]*\d+[ |]*%']
        note=f'no geographic sales table in this filing; Canada 10 of 444 stores (2.3%) -> store-count proxy; hardgoods {hg}% and other {oth}% excluded'
    b=round(1-(hg+oth)/100,2)
    R(Z,a,'accept' if round(au+b+1.0-2,3)>=0.70 else 'reject','bound_below_0.70',a=au,b=b,c=1.0,
      flags=f'b_residual_excl_hardgoods_and_other;{fl};c_no_wholesale_found',q=q,
      note='first pass: foreign operations revenue share undisclosed / no numeric category. '+note)
# ---- WAYFAIR: geographic net revenue (US vs international) and Direct Retail vs Other
W='1616707'
WF={'15-002471':(1236215,1318951,1101686),'16-000017':(2135492,2249885,2040238),'17-000133':(3110497,3380360,3258909),'18-000087':(4153057,4720895,4643243)}
for ad,(us,tot,dr) in WF.items():
    R(W,ad,'accept','',a=round(us/tot,3),b=1.0,c=round(dr/tot,3),
      flags=DESC+';a_US_segment_share_of_net_revenue;c_direct_retail_share_Other_revenue_excluded',
      q=[r'Geographic net revenue:.{0,80}United States[ |$]*[\d,]+.{0,60}International[ |$]*[\d,]+'] if ad in('15-002471','16-000017') else [r'U\.S\. segment net revenue[ |$]*[\d,]+[ |$]*\|?[ |$]*[\d,]+[^A-Za-z]{0,30}International Direct Retail[ |$]*[\d,]+'],
      note=f'first pass: foreign revenue undisclosed. Net revenue US {us:,} of {tot:,}; Direct Retail {dr:,} of {tot:,} (Other revenue excluded from c)')
