from fw import *
DESC='b_descriptive_single_category'
# ---- TAILORED BRANDS (Men's Wearhouse): US share from geography table; corporate apparel (B2B) excluded from c
T='884217'
def f(x): return float(x.replace(',',''))
for a in byc[T]:
    t=txt(T,a)
    m=re.search(r'U\.?S\.?[ |$​]*([\d,]{7,})[ |$​|]*[\d,]{7,}[ |$​|]*[\d,]{7,}.{0,200}?(?:Total )?[Nn]et sales[ |.$​]*([\d,]+)',t)
    if not m: raise SystemExit(f'no geo {a}')
    us,tot=f(m.group(1)),f(m.group(2))
    mc=re.search(r'Corporate apparel clothing product[ |$​]*([\d,]+)',t) or re.search(r'Corporate apparel[ |$​]*([\d,]{6,})',t)
    corp=f(mc.group(1))
    au=round(us/tot,3); cu=round(1-corp/tot,3)
    bd=round(max(0,au+1.0+cu-2),3)
    R(T,a,'accept' if bd>=0.70 else 'reject','bound_below_0.70',a=au,b=1.0,c=cu,
      flags=DESC+';a_US_share_from_geographic_net_sales_table;c_corporate_apparel_B2B_excluded;UK_and_Canada_treated_as_non_US'+(';margin_thin' if bd<0.73 else ''),
      q=[r'U\.?S\.?[ |$​]*[\d,]{7,}[ |$​|]*[\d,]{7,}[ |$​|]*[\d,]{7,}', r'(?:Total )?[Nn]et sales[ |.$​]*[\d,]{7,}[ |$​|]*[\d,]{7,}', r'Corporate apparel(?: clothing product)?[ |$​]*[\d,]{6,}'],
      note=f'first pass: foreign revenue undisclosed. US net sales {us:,.0f} of {tot:,.0f}; corporate apparel (B2B) {corp:,.0f}')
# ---- PETSMART: Canada net sales share disclosed
for s,pc in [('11',5.2),('12',5.4),('13',5.5),('14',5.4)]:
    R('863157',s,'accept','',a=round(1-pc/100,3),b=1.0,c=1.0,flags=DESC+';a_Canada_pct_of_consolidated_net_sales_disclosed;c_no_wholesale_found;in_store_vet_clinic_rent_unquantified',
      q=[r'Net sales in Canada, denominated in United States dollars, were \$[\d.]+ (?:million|billion),? (?:or [\d.]+%,? of our consolidated net sales)?'],
      note=f'first pass indeterminate on a. Canada net sales {pc}% of consolidated net sales')
# ---- GENESCO
for a in byc['18498']:
    R('18498',a,'reject','us_share_unverified',flags='Schuh_UK_13_14pct_of_net_sales;Licensed_Brands_wholesale_4pct;Johnston_Murphy_wholesale_unquantified;Canada_stores_unquantified',
      q=[r'Schuh Group segment[^.]{0,200}accounted for approximately \d+%'],
      note='retailer AND wholesaler; UK Schuh 13-14% of net sales plus unquantified Canada, wholesale and team dealer sales: US direct share cannot be bounded >= 0.70 from the filing')
# ---- REGIS: international salons ~6% + Canada unquantified within North American segment; franchise royalties ~2%
for a in byc['716643']:
    t=txt('716643',a)
    q=[r'International salons[ |$]*[\d,]+'] if re.search(r'International salons[ |$]*[\d,]+',t) else [r'Royalties and fees[ |$]*[\d,]{5,}']
    R('716643',a,'reject','us_share_unverified',flags='international_salons_about_6pct_of_revenue;Canada_salons_inside_North_American_unquantified;franchise_royalties_about_2pct',
      q=q,note='UK/international salons are about 6% of revenue and Canadian salons sit inside the North American total; revenue by country not disclosed, so US share is not bounded')
