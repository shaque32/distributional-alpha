from fw import *
# ---- WHOLE FOODS: US share of sales from geographic table; self-described natural/organic foods supermarkets
for a in byc['865436']:
    v=nums('865436',a,r'United States \|[ |]*([\d.]+)[ |%]*([\d.]+)[ |%]*([\d.]+)[ |%]*Canada and United Kingdom')
    us=v[0]/100
    R('865436',a,'accept','',a=us,b=1.0,c=1.0,
      flags='b_descriptive_single_category;b_prepared_foods_supplements_body_care_within_lines_unquantified;a_from_geographic_sales_table',
      q=[r'United States \|[ |]*[\d.]+[ |%]*[\d.]+[ |%]*[\d.]+[ |%]*Canada and United Kingdom[ |]*[\d.]+[ |%]*[\d.]+[ |%]*[\d.]+',
         r'(We have one operating segment, natural and organic foods supermarkets|leading retailer of natural and organic foods)'],
      note='first-pass indeterminate although geography disclosed (>=96.5% US); sales-by-category table (non-perishables, prepared foods, other perishables) sums to 100%')
# ---- SPROUTS
for a in byc['1575515']:
    v=nums('1575515',a,r'Perishables \|[ |]*([\d.]+)[ |%]*([\d.]+)[ |%]*([\d.]+)[ |%]*Non-Perishables \|[ |]*([\d.]+)')
    assert v,a
    R('1575515',a,'accept','',a=1.0,b=1.0,c=1.0,
      flags='b_descriptive_single_category;b_vitamins_body_care_within_nonperishables_unquantified;a_stores_in_US_states_only',
      q=[r'(We are a complete food retailer[^.]{0,60}|differentiating us from other food retailers, while also providing a complete offering for our customers)',r'Perishables \|[ |]*[\d.]+[ |%]*[\d.]+[ |%]*[\d.]+[ |%]*Non-Perishables \|[ |]*[\d.]+[ |%]*[\d.]+[ |%]*[\d.]+'],
      note='perishable + non-perishable sales mix = 100% of sales')
# ---- FRESH MARKET
for a in byc['1489979']:
    R('1489979',a,'accept','',a=1.0,b=1.0,c=1.0,
      flags='b_descriptive_single_category;b_floral_beer_wine_hbc_within_lines_unquantified;a_stores_in_US_states_only',
      q=[r'[Tt]he Company.s revenues come from the sale of items at its specialty food stores[^.]{0,60}',r'Perishable \|.{0,100}Non-perishable \|.{0,25}'],
      note='perishable + non-perishable categories = 100% of sales; all stores in US states')
# ---- iFRESH FY2017 (Mar-2017): retail third-party net sales / total net sales
a=byc['1681941'][0]
v=nums('1681941',a,r'Net sales of retail-third parties[ |$]*([\d,]+).{0,400}?Total Net Sales[ |$]*([\d,]+)')
assert v
R('1681941',a,'accept','',a=1.0,b=1.0,c=round(v[0]/v[1],3),
  flags='c_wholesale_third_party_and_related_party_sales_excluded;b_category_table_perishables_plus_grocery_100pct;a_US_supermarkets',
  q=[r'Net sales of retail-third parties[ |$]*[\d,]+[ |$]*[\d,]+',r'Total Net Sales[ |$]*[\d,]+[ |$]*[\d,]+',r'Perishable Total/Average.{0,100}Grocery[ |]*36[ |]*%'],
  note='retail third-party net sales 81.6% of total (wholesale and related-party excluded as non-direct); category table perishables 64% + grocery 36%')
