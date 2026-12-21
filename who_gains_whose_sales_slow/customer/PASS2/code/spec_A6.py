from fw import *
# ---- FOGO DE CHAO
for s in ['16-015671','17-004395']:
    a=sel('1627487',s)[0]
    br,tot=nums('1627487',a,r'Brazil[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total revenue[ |$]*([\d,]+)')
    rs=tot  # restaurant sales share via segment table below
    m=re.search(r'Total revenue[ |$]*([\d,]+)',txt('1627487',a))
    R('1627487',s,'accept','',a=round(1-br/tot,3),b=1.0,c=1.0,flags='alcohol_undisclosed;a_non_Brazil_revenue_treated_as_US;c_franchise_revenue_inside_US_line_not_separated',
      q=[r'United States\(a\)[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Brazil[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total revenue[ |$]*[\d,]+'],
      note='first pass us_share_unverified although revenue by US and Brazil is in the segment note')
a=sel('1627487','18-005016')[0]
t=txt('1627487',a)
us17,br17,seg17=nums('1627487',a,r'United States\(a\)[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Brazil[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total segment revenue from restaurant sales[ |$]*([\d,]+)')
tot17=nums('1627487',a,r'Total revenues[ |]*([\d,]+)[ |]*[\d,]+[ |]*[\d,]+[ |]*[\d,]+[ |]*[\d,]+[ |]*Restaurant operating costs')[0]
R('1627487','18-005016','accept','',a=round(1-br17/tot17,3),b=1.0,c=round(seg17/tot17,3),flags='alcohol_undisclosed;a_non_Brazil_revenue_treated_as_US;c_segment_restaurant_sales_over_total_revenues',
  q=[r'United States\(a\)[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Brazil[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Total segment revenue from restaurant sales[ |$]*[\d,]+'],
  note='first pass us_share_unverified although revenue by US and Brazil is in the segment note')
# ---- WENDY'S FY2010, FY2011: geographic revenue note and income statement
for s in ['11-000019','12-000007']:
    a=sel('30697',s)[0]; t=txt('30697',a)
    m=re.search(r'Consolidated revenues?[ |$]*([\d,]+)[ |$]*([\d,]+)[ |$]*([\d,]+)[ |$]*([\d,]+)',t)
    us,ca,oi,tot=[float(x.replace(',','')) for x in m.groups()]
    sa=nums('30697',a,r'Sales[ |$]*([\d,]+)[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Franchise revenues[ |$]*([\d,]+)')[0]
    print('wendys',s,us,tot,sa)
    R('30697',s,'accept','',a=round(us/tot,3),b=1.0,c=round(sa/tot,3),flags='alcohol_undisclosed;c_company_restaurant_sales_over_total_revenues;a_geographic_revenue_note',
      q=[r'Consolidated revenues?[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+',r'Sales[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Franchise revenues[ |$]*[\d,]+'],
      note='first pass us_share_unverified although revenue by US/Canada/other is in the geographic note')
# ---- ARK FY2011
a=sel('779544','11-008132')[0]
fb,tr=nums('779544',a,r'Food and beverage sales[ |$]*([\d,]+)[ |$]*[\d,]+[ |]*Other revenue[ |$]*[\d,]+[ |$]*[\d,]+.{0,200}?Total revenues[^|]*\|[ |$]*([\d,]+)')
R('779544','11-008132','accept','',a=1.0,b=1.0,c=round(fb/tr,3),flags='alcohol_undisclosed;a_all_restaurants_in_US_cities;c_food_and_beverage_sales_over_total_revenues',
  q=[r'seven of our restaurant and bar facilities are located in New York City, four are located in Washington, D\.C\.[^.]{0,120}',r'Food and beverage sales[ |$]*[\d,]+[ |$]*[\d,]+[ |]*Other revenue[ |$]*[\d,]+[ |$]*[\d,]+.{0,40}Total revenues'],
  note='first pass revenue_parse_failed; income statement parsed by hand')
# ---- DRH FY2014 (filed 2015)
R('1394156','15-005000','accept','',a=1.0,b=0.818,c=1.0,flags='a_all_restaurants_in_US_states;b_consolidated_alcohol_18.2pct_disclosed;c_single_revenue_line_restaurant_sales;b_descriptive_not_used',
  q=[r'approximately 18\.2% of our consolidated restaurant sales were attributable to the sale of alcoholic beverages',r'one of the largest BWW franchisees and currently operates 42 DRH-owned BWW restaurants \(19 in Michigan, 14 in Florida, four in Illinois, and five in Indiana\)'],
  note='first pass revenue_parse_failed; revenue is one line (restaurant sales), consolidated alcohol share disclosed')
# ---- CRUMBS (net sales; catering+ecommerce+wholesale worst-case non-direct)
for s,pat in [('12-142738',r'Net sales from Crumbs.{0,3} catering services, e-commerce division and wholesale distribution business in 2011 were \$([\d.]+) million'),
              ('13-021842',r'Net sales from Crumbs.{0,3} catering services, e-commerce division and wholesale distribution business in 2012 were \$([\d.]+) million'),
              ('14-019529',r'Net sales from Crumbs.{0,3} catering services, e-commerce division and wholesale distribution business in 2013 were \$([\d.]+) million')]:
    a=sel('1476719',s)[0]
    nd=nums('1476719',a,pat)[0]*1e6
    ns=nums('1476719',a,r'Net sales[ |$]*([\d,]+)')[0]
    print('crumbs',s,nd,ns)
    R('1476719',s,'accept','',a=1.0,b=1.0,c=round(1-nd/ns,3),flags='a_stores_in_US_states_and_DC;c_all_catering_ecommerce_wholesale_treated_as_nondirect;no_alcohol_sold',
      q=[pat.replace(r'([\d.]+)',r'[\d.]+'),r'Crumbs.{0,3} sales are substantially conducted through its stores[^.]{0,120}|Crumbs currently operates \d+ stores[^.]{0,80}|We currently operate \d+ stores[^.]{0,80}'],
      note='first pass revenue_parse_failed; net sales parsed by hand')
