from fw import *
DESC='b_descriptive_single_category'
# ---- WILLIAMS-SONOMA (store-count proxy; revenue by country not disclosed in 10-K text)
W='719955'
for sp,nf,nt in [('11',16,592),('12',16,576),('13',21,581)]:
    R(W,sp,'accept','',a=round(1-nf/nt,3),b=1.0,c=1.0,
      flags=DESC+';a_store_count_proxy;a_ecommerce_international_unquantified;c_franchise_unquantified_small',
      q=[r'(?:we operated|operating) [0-9,]+ stores in 44 states.{0,40}(?:Canada|Puerto Rico)', r'(?:[0-9]+ stores (?:across|in) Canada)'],
      note=f'first pass indeterminate (foreign ops, revenue not disclosed). Revenue by country not disclosed; foreign stores {nf}/{nt} = {nf/nt:.1%} (<=5%) so store-count proxy allowed. Home furnishings descriptive.')
for sp in ['14','15','16','17','18']:
    R(W,sp,'reject','us_share_unverified',flags=DESC+';foreign_store_share_gt_5pct;revenue_by_country_not_disclosed',
      q=[r'operating [0-9,]+ stores (?:comprised of|comprising) [0-9,]+ stores in 4\d states[^.]{0,120}'],
      note='foreign stores (Canada/Australia/UK) >5% of store base and country revenue not disclosed -> indeterminate under frozen rule')
# ---- ROSS: b = 1 - Home Accents/Bed&Bath share (fragrances inside accessories group unquantified)
for a in byc['745732']:
    v=nums('745732',a,r'Home Accents and Bed and Bath[ |]*(\d+)[ |]*%')
    h=v[0]/100
    R('745732',a,'accept','',a=1.0,b=round(1-h,2),c=1.0,
      flags='b_residual_excl_home;b_accessories_group_incl_fragrances_unquantified;a_no_foreign_stores_US_states_DC_Guam;c_no_wholesale_found',
      q=[r'Home Accents and Bed and Bath[ |]*\d+[ |]*%', r'[0-9]+ states(?:, the District of Columbia,?)? (?:and|&) Guam'],
      note='first pass: no numeric category disclosure; sales mix by department is disclosed (Home 24-25%). All stores in US states/DC/Guam.')
# ---- MACY'S: cosmetics inside a 36-38% group is unquantified -> category share not documented
for a in byc['794367']:
    R('794367',a,'reject','category_share_not_documented',
      flags='b_cosmetics_inside_accessories_group_unquantified;home_misc_share_disclosed',
      q=[r'(?:Feminine|Women.s) Accessories, Intimate Apparel, Shoes,? (?:and|&)? ?Cosmetics[^|]*\|[ |]*\d+[ |]*%', r'Home/Miscellaneous[ |]*\d+'],
      note='merchandise mix is given but cosmetics (personal care) sits in a 36-38% group with accessories/intimates/shoes; apparel-only share cannot be bounded >=70% (Home/Misc 15-16% + unquantified cosmetics)')
# ---- HIBBETT FY2010-12 filings: no category mix in the filing
for a in ['11','12','13']:
    R('1017480',a,'reject','category_share_not_documented',
      flags='mix_table_absent_in_this_filing;team_hibbett_B2B_unquantified',
      q=[r'a leading supplier of customized athletic apparel, equipment and footwear primarily to school athletic programs'],
      note='filings dated before the first filing that carries the footwear/apparel/equipment table; no category shares documented; cannot use later filings')

# ---- BURLINGTON (both CIKs): definite apparel share from category table; combined Youth/Baby/Home line excluded from b
BT={('1368775','14-154994'):28,('1579298','14-124097'):28,('1579298','15-105212'):27}
for (c,s),h in BT.items():
    R(c,s,'accept','',a=1.0,b=round(1-h/100,2),c=1.0,
      flags='b_residual_excl_combined_youth_baby_home_line;a_no_foreign_stores_US_states_PR;c_no_wholesale_found',
      q=[r'Youth Apparel/Baby/Home[ |]*\|[ |]*\d+[ |]*%', r'\d+ states and Puerto Rico'],
      note='first pass: no numeric category disclosure. Category table gives 72-73% in women/men/accessories-footwear/coats; combined youth/baby/home line (27-28%) treated as non-category (conservative)')
for (c,s),h in {('1579298','16'):11,('1579298','17'):12,('1579298','18'):14}.items():
    R(c,s,'accept','',a=1.0,b=round(1-h/100,2),c=1.0,
      flags='b_residual_excl_home;a_no_foreign_stores_US_states_PR;c_no_wholesale_found',
      q=[r'Home[ |]*\|[ |]*\d+[ |]*%[ |]*\|[ |]*\d+[ |]*%[ |]*\|[ |]*\d+[ |]*%', r'\d+ states and Puerto Rico'],
      note='first pass: no numeric category disclosure. Category table lists Home separately; b = 1 - Home share of current year')
for s in ['12','13']:
    R('1368775',s,'reject','category_share_not_documented',flags='mix_table_absent_in_this_filing',
      q=[r'Over 99% of our net sales are derived from our BCF stores'],note='no category share table in this filing; descriptive text mentions baby/home/gifts besides apparel')
# ---- GORDMANS
for a in ['12','13','14','15']:
    ad=sel('1490636',a)[0]
    v=nums('1490636',ad,r'Home Fashions[ |]*\|[ |]*([\d.]+)')
    R('1490636',a,'accept','',a=1.0,b=round(1-v[0]/100,3),c=1.0,
      flags='b_residual_excl_home_fashions;a_no_foreign_stores_US_states;c_leased_department_licensing_unquantified',
      q=[r'Home Fashions[ |]*\|[ |]*[\d.]+', r'we operated \d+ stores under the trade name .Gordmans. located in \d+ (?:primarily Midwestern )?states'],
      note='first pass: no numeric category disclosure. Table: Apparel / Home Fashions / Accessories (incl. fragrances) as % of sales; home fashions excluded from b (72-73%)')
R('1490636','16','reject','category_share_not_documented',flags='mix_table_absent_in_this_filing',
  q=[r'Our merchandise assortment includes[^.]{0,150}home fashions'],note='no category share table in this filing')
# ---- BELK
for a in byc['1051771']:
    R('1051771',a,'reject','category_share_not_documented',flags='cosmetics_inside_34pct_group_unquantified',
      q=[r'Cosmetics, Shoes and Accessories[ |]*\|?[ |]*\d+[ |]*%'],
      note='department store mix: women/men/children 57%, home 9-10%, cosmetics+shoes+accessories 34% (cosmetics unquantified): category share not bounded >=70%')
# ---- TRINITY PLACE (Syms): liquidation basis
for a in byc['724742']:
    R('724742',a,'reject','no_continuing_consumer_sales_liquidation',flags='syms_liquidation_basis_accounting',
      q=[r'[Ll]iquidation basis of accounting'],note='Syms Chapter 11 / liquidation basis from Oct 2011; later filings are a real-estate holding shell. Mix table (apparel ~95%) exists only in the first two filings but there is no continuing consumer revenue base.')
# ---- FRANCESCA'S: b = 1 - gifts share
for a in byc['1399935']:
    ad=a
    v=nums('1399935',ad,r'Gifts (\d+)% of Net Sales')
    R('1399935',a,'accept','',a=1.0,b=round(1-v[0]/100,2),c=1.0,
      flags='b_residual_excl_gifts;a_no_foreign_boutiques_US_states_DC;c_no_wholesale_found',
      q=[r'Gifts \d+% of Net Sales', r'boutiques in \d+ states'],
      note='first pass: no numeric category disclosure. Net sales by product category given (apparel, jewelry, accessories, gifts); gifts excluded from b')
# ---- ZALE (Canada = all foreign revenue; revenue disclosed)
for s,fr,tot in [('12',313.0,1866.878),('13',316.9,1888.016)]:
    R('109156',s,'accept','',a=round(1-fr/tot,3),b=1.0,c=1.0,
      flags=DESC+';a_foreign_revenue_from_selected_data_note;c_insurance_reinsurance_revenue_unquantified_small',
      q=[r'Includes \$313\.0, \$298\.1.{0,100}related to foreign operations', r'Reflects all revenue from Canadian operations, which constitutes all of our foreign operations'] if s=='12' else [r'Includes \$316\.9, \$313\.0.{0,120}related to foreign operations'],
      note=f'first pass: Canada revenue undisclosed. Foreign (Canadian) revenue ${fr}M of ${tot}M revenues')
# ---- MONRO: tires 34-42% of sales; tire sales vs maintenance/repair mapping, wholesale/franchise/dealer unquantified
for a in byc['876427']:
    R('876427',a,'reject','category_share_not_documented',flags='tire_sales_share_34_42pct_mapping_ambiguous;wholesale_franchise_dealer_unquantified',
      q=[r'Tires \|[ |]*\d+[ |]*(?:%)?', r'(?:providing|provides) automotive undercar repair and tire[^.]{0,60}|automotive undercar repair and tire[^.]{0,60}'],
      note='category table (brakes/exhaust/steering/tires/maintenance) exists but tire product sales (34-42%) cannot be placed in Maintenance and repairs without a mapping; wholesale/franchise/dealer revenue unquantified')

# ---- MICHAELS (both CIKs): Canada % of sales disclosed; crafts-only share < 70% when department table exists
for c,s,ca in [('740670','14',10),('1593936','15',10),('1593936','16',9),('1593936','17',9),('1593936','18',9)]:
    ad=sel(c,s)[0]
    cr=nums(c,ad,r'General crafts[ |]*\|[ |]*(\d+)[ |]*%')[0]
    pc=nums(c,ad,r'(?:Scrapbooking|Papercrafting)[ |]*\|[ |]*(\d+)')[0]
    b=round((cr+pc)/100,2); a_=round(1-ca/100,2)
    R(c,s,'reject','bound_below_0.70',a=a_,b=b,c=1.0,
      flags='b_crafts_plus_paper_only_conservative;home_decor_seasonal_and_framing_excluded;a_canada_pct_of_sales_disclosed',
      q=[r'General crafts[ |]*\|[ |]*\d+[ |]*%[ |]*\|[ |]*\d+[ |]*%[ |]*\|[ |]*\d+[ |]*%.{0,40}', r'Canada, which accounted for approximately \d+% of total sales'],
      note='department table: general crafts + papercrafting only ~61-63%; home decor/seasonal and framing (37-39%) not hobbies; Canada 9-10% of sales')
for c,s in [('740670','12'),('740670','13')]:
    R(c,s,'reject','category_share_not_documented',a=0.90 if s=='12' else 0.90,flags='a_canada_pct_of_sales_disclosed;no_department_table_in_filing',
      q=[r'Canada, which accounted for approximately \d+% of total sales'],note='Canada 9-10% of sales disclosed but no department/category mix in this filing')
# ---- NORDSTROM
N='72333'
for s,can,tot,mixpat,cl in [('14',0,None,r'Cosmetics \| (\d+) \| % \| \| (?:\d+) \| % \| \| (?:\d+) \| %',None),]: pass
spec={'14':(0,1.0),'15':(2,292),'16':(3,326),'17':(5,349),'18':(6,369)}
for s,(nc,nt) in spec.items():
    ad=sel(N,s)[0]
    t=txt(N,ad)
    m=re.search(r'(?:Cosmetics|Beauty)[ |]*(\d+)[ |]*%.{0,80}?Other[ |]*(\d+)[ |]*%',t)
    cos,oth=int(m.group(1)),int(m.group(2))
    a_=1.0 if nc==0 else round(1-nc/nt,3)
    R(N,s,'accept','',a=a_,b=round(1-(cos+oth)/100,2),c=1.0,
      flags='a_store_count_proxy;b_residual_excl_cosmetics_and_other;c_credit_card_revenue_unquantified_small',
      q=[r'(?:Cosmetics|Beauty)[ |]*\d+[ |]*%.{0,80}?Other[ |]*\d+[ |]*%', r'(?:two|three|five|six) (?:Nordstrom full-line |Canada full-line )?stores in Canada|We have announced plans to open six full-line stores in Canada'],
      note=f'first pass: Canadian operations revenue undisclosed. Canada stores {nc} of ~{nt if nt!=1.0 else "n/a"} (<5%) -> store-count proxy; category table: cosmetics/beauty {cos}%, other {oth}% excluded')
