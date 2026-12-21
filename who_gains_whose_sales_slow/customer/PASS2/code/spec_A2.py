from fw import *
# ---- SAFEWAY
sw={'11-049301':'fy2010','12':'fy2011','13':'fy2012'}
for s in sw:
    a=sel('86144',s)[0]
    g=nums('86144',a,r'geographic area \(in millions\):.{0,200}?Sales and other revenue[ |$]*([\d,.]+)[ |$]*([\d,.]+)[ |$]*([\d,.]+)')
    p=nums('86144',a,r'Non-perishables ?\(1\)[ |$]*[\d,.]+[ |]*([\d.]+)[ |]*%.{0,200}?Perishables ?\(2\)[ |$]*[\d,.]+[ |]*([\d.]+)[ |]*%')
    assert g and p,(a,g,p)
    us=g[0]/g[2]; b=(p[0]+p[1])/100
    R('86144',s,'reject','bound_below_0.70',a=round(us,3),b=round(b,3),c=1.0,flags='a_us_share_of_sales_and_other_revenue_from_geographic_note;b_nonperishables_plus_perishables',
      q=[r'U\.S\.[ |]*Canada[ |]*Total.{0,40}Sales and other revenue[ |$]*[\d,.]+[ |$]*[\d,.]+[ |$]*[\d,.]+'],
      note='Canada ~15% of sales disclosed; combined bound below 0.70 (genuine)')
# FY2013: Canada discontinued; retail operates in US only; Blackhawk (separate line, up to 3.1%) treated as possibly all foreign
a=sel('86144','14-000009')[0]
p=nums('86144',a,r'Non-perishables ?\(1\) \| \|? ?\$ \| [\d,.]+ \| \|? ?([\d.]+) \| %.{0,200}?Perishables ?\(2\) \|[^%]{0,60}?\| ([\d.]+) \| %.{0,400}?Blackhawk \| [^%]{0,60}\| ([\d.]+) \| %')
assert p,a
R('86144','14-000009','accept','',a=round(1-p[2]/100,3),b=round((p[0]+p[1])/100,3),c=1.0,
  flags='a_lower_bound_blackhawk_line_treated_as_non_US;b_residual_method_nonperishables_perishables_may_include_nonfood;fuel_pharmacy_blackhawk_excluded',
  q=[r'Safeway.s retail business operates in the United States\.',r'Non-perishables ?\(1\) \| \|? ?\$ \| [\d,.]+ \| \|? ?[\d.]+ \| %.{0,100}'],
  note='Canada reported as discontinued operations; US-only retail; Blackhawk line (3.1%) conservatively all non-US')
a=sel('86144','15-000004')[0]
p=nums('86144',a,r'Non-perishables ?\(1\) \| \|? ?\$ \| [\d,.]+ \| \|? ?([\d.]+) \| %.{0,200}?Perishables ?\(2\) \|[^%]{0,60}?\| ([\d.]+) \| %')
assert p,a
R('86144','15-000004','accept','',a=1.0,b=round((p[0]+p[1])/100,3),c=1.0,
  flags='a_retail_business_operates_in_US;b_residual_method_nonperishables_perishables_may_include_nonfood;fuel_pharmacy_other_excluded',
  q=[r'Safeway.s retail business operates in the United States\.',r'Non-perishables ?\(1\) \| \|? ?\$ \| [\d,.]+ \| \|? ?[\d.]+ \| %.{0,100}'])
# ---- STATER, HARRIS TEETER, TOPS, ARDEN, NATURAL GROCERS, FAIRWAY: stay
R('882829','all','reject','category_share_not_documented',q=[r'(grocery|retail grocery), (health and )?general merchandise[^.]{0,100}'],
  note='Stater: grocery, general merchandise and pharmaceutical products; no sales mix or category share disclosed')
R('85704','all','reject','category_share_not_documented',q=[r'(?i)pharmac[^.]{0,150}'],note='Harris Teeter: supermarkets with pharmacies/fuel; no sales mix disclosed')
R('1483173','all','reject','category_share_not_documented',q=[r'(?i)[Ff]uel sales[^.]{0,200}|pharmacy sales[^.]{0,150}'],note='Tops: supermarkets with pharmacies, fuel and franchise revenue; no sales mix disclosed')
R('1584701','all','reject','category_share_not_documented',q=[r'(?i)[Ff]uel sales[^.]{0,200}|pharmacy scripts[^.]{0,150}'],note='Tops: supermarkets with pharmacies, fuel and franchise revenue; no sales mix disclosed')
R('225051','all','reject','category_share_not_documented',q=[r'(?i)carry both perishable and dry grocery products[^.]{0,100}'],note='Gelson\'s: supermarkets selling grocery, liquor, wine, floral, HBC; no sales mix disclosed')
R('1547459','all','reject','category_share_not_documented',q=[r'(?i)specialty retailer of natural and organic groceries and dietary supplements'],note='two product groups (groceries and dietary supplements); supplement share never disclosed')
R('1555492','all','reject','category_share_not_documented',q=[r'(?i)Fairway Wines & Spirits locations offer a full assortment of wines and spirits[^.]{0,60}'],note='3 of 14 locations are wine and spirits stores (>5% of stores), their revenue is not disclosed; alcohol is a separate category')
