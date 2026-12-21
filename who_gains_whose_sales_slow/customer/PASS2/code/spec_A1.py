from fw import *
# ---- AUTOZONE: commercial (B2B) share and Mexico revenue never stated
for a in byc['866787']:
    R('866787',a,'reject','direct_share_not_documented',a=None,
      q=[r'commercial (sales )?program[^.]{0,160}',r'[Oo]perating segments? \([^)]{0,80}\)[^.]{0,40}aggregated as one reportable segment'],
      note='No filing states commercial (repair-garage/dealer) share of sales or revenue by country; DIY share cannot be shown >= 70% with US share by store count only')
# ---- PUBLIX FY2013-FY2017 (parse failure); first pass accepted FY2010-12 on the same table
for s in ['14-000002','15-000002','16-000041','17-000007','18-000006']:
    a=sel('81061',s)[0]
    v=nums('81061',a,r'Grocery \| \| (\d+) \| %')
    R('81061',s,'accept','',a=1.0,b=v[0]/100,c=1.0,flags='a_us_states_only;b_grocery_line_may_include_nonfood;c_retail_only',
      q=[r'operating retail food supermarkets in Florida, Georgia[^.]{0,80}',r'Grocery \| \| \d+ \| % \| \| \d+ \| % \| \| \d+ \| % \| Other \| \| \d+ \| %'],
      note='table parse fixed')
# ---- KROGER
kr=['12','13','14','15','16','17']
for s in kr:
    a=sel('56873',s)[0]
    v=nums('56873',a,r'Non[ -]?Perishable ?\(1\) \| \| \$ \| [\d,]+ \| \| ([\d.]+) \| % .{0,80}?Perishable ?\(2\) \| \| \|? ?[\d,]+ \| \| ([\d.]+) \| %')
    assert v,a
    b=round((v[0]+v[1])/100,3)
    q=[r'All of the Company.s operations are domestic',r'Non[ -]?Perishable ?\(1\) \| \| \$ \| [\d,]+ \| \| [\d.]+ \| % .{0,80}?Perishable ?\(2\) \| \| \|? ?[\d,]+ \| \| [\d.]+ \| %']
    if b>=0.70:
        R('56873',s,'accept','',a=1.0,b=b,c=1.0,flags='a_all_operations_domestic;b_residual_method_nonperishable_perishable_lines_may_include_nonfood;fuel_pharmacy_other_excluded',q=q)
    else:
        R('56873',s,'reject','bound_below_0.70',a=1.0,b=b,c=1.0,q=q)
R('56873','11-017372','reject','category_share_not_documented',q=[r'operations are domestic'],
  note='FY2010 10-K gives no sales-by-type-of-product table; no earlier filing in window')
# ---- WEIS
for a in byc['105418']:
    v=nums('105418',a,r'Center Store ?\(1\) \|[ |]*([\d.]+) ?\|? ?%?[ |]*[\d.]+[ |%]*[\d.]+[ |%]*Fresh ?\(2\) \|[ |]*([\d.]+)')
    b=round((v[0]+v[1])/100,3)
    R('105418',a,'accept','',a=1.0,b=b,c=1.0,flags='a_stores_in_PA_MD_NJ_NY_WV;b_residual_method_center_store_fresh_lines_may_include_nonfood;pharmacy_fuel_other_excluded',
      q=[r'(operated [\d ]+ retail food stores in Pennsylvania and \w+ surrounding states[^.]{0,80}|for a total of [\d ]+ retail food stores[^.]{0,60})',r'Center Store ?\(1\) \|[ |]*[\d.]+ ?\|? ?%?[ |]*[\d.]+[ |%]*[\d.]+[ |%]*Fresh ?\(2\) \|[ |]*[\d.]+'])
# ---- INGLES: food (grocery+perishables) of retail grocery segment sales
for a in byc['50493']:
    t=txt('50493',a)
    def first(lbl):
        m=re.search(lbl+r' \|[ |$]*([\d,.]+)',t[t.index('Non-foods')-200:]); return float(m.group(1).replace(',',''))
    g,n,p,gas=first('Grocery'),first('Non-foods'),first('Perishables'),first('Gasoline')
    b=round((g+p)/(g+n+p+gas),3)
    R('50493',a,'reject','bound_below_0.70',a=1.0,b=b,c=1.0,flags='b_grocery_plus_perishables_share_of_retail_grocery_segment',
      q=[r'Grocery \|[ |$]*[\d,.]+.{0,60}Non-foods \|[ |]*[\d,.]+',r'The grocery category includes grocery, dairy and frozen foods\.'],
      note='food lines <= 66% of retail sales (non-foods and gasoline quantified): genuine below bound')
