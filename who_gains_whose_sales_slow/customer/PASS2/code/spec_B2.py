from fw import *
def num(x): return float(x.replace(',',''))
DESC='b_descriptive_single_category'
# ---- AEO
for a in byc['919012']:
    v=nums('919012',a,r'United States[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Foreign ?(?:\(\d\))?[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total net (?:sales|revenue)[ |$]*([\d,]+)')
    assert v,a
    R('919012',a,'accept','',a=round(v[0]/v[2],3),b=1.0,c=1.0,flags=DESC+';c_franchise_royalty_revenue_unquantified_small;a_US_share_of_net_revenue_from_geographic_table',
      q=[r'United States[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Foreign ?(?:\(\d\))?[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total net (?:sales|revenue)[ |$]*[\d,]+'],
      note='first pass indeterminate (foreign/franchise mention); geographic net sales table gives US share; franchise royalties sit in foreign line')
# ---- FOOT LOCKER
for a in byc['850209']:
    v=nums('850209',a,r'United States[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*International[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total sales[ |$]*([\d,]+)')
    au=round(v[0]/v[2],3)
    R('850209',a,'accept' if au>=0.70 else 'reject','bound_below_0.70',a=au,b=1.0,c=1.0,flags=DESC+';a_US_share_of_sales_from_geographic_table;athletic_footwear_and_apparel',
      q=[r'United States[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*International[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total sales[ |$]*[\d,]+'],
      note='first pass indeterminate; sales by US/International disclosed. Margins thin (US share 0.70-0.73)')
# ---- CHILDREN'S PLACE
for a in byc['1041859']:
    p1=r"Children.s Place U\.S\.[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*(?:The )?Children.s Place (?:International|Canada)[^|]*\|[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total net sales[ |$]*([\d,]+)"
    v=nums('1041859',a,p1)
    assert v,a
    au=round(v[0]/v[2],3)
    R('1041859',a,'accept' if au>=0.70 else 'reject','bound_below_0.70',a=au,b=1.0,c=1.0,flags=DESC+';a_US_segment_share_of_net_sales;international_segment_incl_franchise_treated_as_non_US',
      q=[r"Children.s Place U\.S\.[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*(?:The )?Children.s Place (?:International|Canada)[^|]*\|[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total net sales[ |$]*[\d,]+"],
      note='first pass indeterminate on Canada; segment net sales by US vs International/Canada disclosed')
# ---- GAP
for a in byc['39911']:
    t=txt('39911',a)
    m=re.search(r'U\.S\. ?\(1\)[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Foreign[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total net sales[ |$]*([\d,]+)',t) or \
      re.search(r'U\.S\. ?\(1\)[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Canada[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total North America[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Other (?:foreign|regions)[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total net sales[ |$]*([\d,]+)',t)
    if m: au=round(num(m.group(1))/num(m.group(2)),3); pat=m.re.pattern; 
    else:
        m=re.search(r'U\.S\. ?\(1\)[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*(\d+)[ |]*%',t)
        assert m,a; au=int(m.group(1))/100
    q=[r'U\.S\. ?\(1\)[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]*[ |$]*[\d,]*[ |]*(?:Foreign|Canada|\d+[ |]*%).{0,60}']
    R('39911',a,'accept' if au>=0.70 else 'reject','bound_below_0.70',a=au,b=1.0,c=1.0,flags=DESC+';c_franchise_sales_unquantified;a_US_share_of_net_sales_geographic_table',
      q=q,note='first pass indeterminate; net sales by US/Canada/Europe/Asia disclosed (US share 0.76-0.80)')
# ---- ABERCROMBIE & FITCH
for a in byc['1018840']:
    t=txt('1018840',a)
    m=re.search(r'United States[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*(?:Europe|Other International|Canada)[^T]{0,200}?Total[ |$]*([\d,]+)',t)
    au=round(num(m.group(1))/num(m.group(2)),3)
    R('1018840',a,'accept' if au>=0.70 else 'reject','bound_below_0.70',a=au,b=1.0,c=1.0,flags=DESC+';a_US_share_of_net_sales_geographic_table',
      q=[r'United States[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*(?:Europe|Other International|Canada)[^T]{0,100}'],
      note='first pass indeterminate; geographic net sales table gives US share; decline below 0.70 from FY2012 filing')
# ---- KOHL'S FY2012/FY2013: mix table parsed by hand (Home share excluded)
for s in ['13-000004','14-000007']:
    a=sel('885639',s)[0]; t=txt('885639',a)
    home=float(re.search(r'Home[ |]*(\d+)[ |]*%',t).group(1))/100
    R('885639',s,'accept','',a=1.0,b=round(1-home,3),c=1.0,flags='a_explicit_all_US_statement;b_apparel_footwear_accessories_children_lines_excluding_Home',
      q=[r'Women.s[ |]*\d+[ |]*%.{0,120}Home[ |]*\d+[ |]*%',r'(?i)(we operated [\d,]+ department stores in \d+ states|all of our stores are located in the United States|stores in \d+ states)'],
      note='first pass mix_table_not_parsed; table is in the filing (Women 31, Men 19, Home 18, Children 13, Accessories 10, Footwear 9)')
R('885639',['15-000007','16-000033','17-000007','18-006671'],'reject','category_share_not_documented',
  q=[r'(?i)(we operated [\d,]+ department stores in \d+ states|all of our stores are located in the United States)'],
  note='no merchandise-mix table in this 10-K (dropped after FY2013); multi-category department store, no single-category statement')
