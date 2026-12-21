from fw import *
DESC='b_descriptive_single_category'
def acc(c,s,a,b,c_,flags,q,note,cat=None): R(c,s,'accept','',cat=cat,a=a,b=b,c=c_,flags=flags,q=q,note=note)
# ---- BODY CENTRAL 14: explicit no international sales
acc('1379246','14',1.0,1.0,1.0,DESC+';a_explicit_no_international_sales;c_no_wholesale_found',[r'The Company has no international sales[^.]{0,80}'],
    'first pass indeterminate on a; filing states no international sales and identifiable assets all in US')
# ---- BLUEFLY 13: international net sales 6.4%
acc('1030896','13',0.936,1.0,1.0,DESC+';a_international_pct_of_net_sales_disclosed;c_online_retail_only',[r'International net sales for the period December 31, 2012 and December 31, 2011 represented 6\.4% and 6\.9% of total net sales'],
    'first pass indeterminate on a; international net sales 6.4% of total net sales')
# ---- COLDWATER CREEK: qualitative 'insignificant' foreign sales
for s in ['12','13']:
    acc('1018005',s,0.90,1.0,1.0,DESC+';a_qualitative_insignificant_foreign_sales_lower_bound_0.90_assumed;c_no_wholesale_found',
        [r'Our products are principally marketed to individuals within the United States\. Net sales realized from other geographic markets, primarily Canada and Japan, have collectively been insignificant'],
        'first pass indeterminate on a; filing says non-US net sales collectively insignificant (no number). a set to a conservative 0.90 lower bound, flagged')
# ---- CACHE
for s in ['12','13']:
    acc('350199',s,1.0,1.0,1.0,DESC+';a_stores_US_states_PR_USVI;c_discontinued_wholesale_division_Mary_L',
        [r'we operated \d+ stores located in \d+ states', r'wholesale division.{0,10}Mary L\.'],
        'first pass indeterminate on c due to wholesale mentions; the wholesale division (Mary L.) was discontinued in fiscal 2009')
# ---- STAGE FY2014
acc('6885','15',1.0,0.87,1.0,'b_residual_excl_cosmetics_fragrances_and_home_gifts_other;a_no_foreign_operations_found_us_locations;c_no_wholesale_found',
    [r'Cosmetics/Fragrances[ |]*\d+[ |]*\|[^A-Za-z]{0,20}Home/Gifts/Other[ |]*\d+', r'we operated \d+ specialty department stores in \d+ states'],
    'first pass: mix table not parsed. Department table: cosmetics/fragrances 9% + home/gifts/other 4% excluded -> 0.87')
# ---- JOS. A. BANK
for s in ['12','13','14']:
    acc('920033',s,1.0,1.0,1.0,DESC+';a_stores_44_states_DC;c_franchise_stores_15_fee_revenue_unquantified_small',
        [r'(?:through|under the Jos\. A\. Bank label through) \d+ retail stores \(as of[^)]*includes[^)]*15 Franchise stores\)', r'Merchandise sales exclude tailoring, tuxedo rental and franchise fee revenue|Franchisees pay us an initial fixed franchise fee'],
        'first pass indeterminate on c (22 wholesale/franchise mentions); 15 franchise stores of 556-628; fee revenue unquantified and small')
# ---- MATTRESS FIRM (franchise fees small and disclosed)
for s,ns,fr in [('12',703.910,4.7),('13',1007.337,5.4),('14',1216.812,5.6),('15',1806.029,4.6),('16',2541.672,5.2)]:
    acc('1419852',s,1.0,1.0,round(ns/(ns+fr),3),DESC+';a_no_foreign_operations_found_us_locations;c_franchise_fees_royalties_disclosed_small',
        [r'we derived \$ ?[\d.]+ million, \$ ?[\d.]+ million and \$ ?[\d.]+ million, respectively, from franchise fees and royalties' ] if s in ('15','16') else [r'we received \$[\d.]+ million in franchise fees and royalty income from our franchisees'],
        f'first pass indeterminate on c (franchise mentions). Franchise fees and royalties ${fr}M vs net sales ${ns}M; c = net sales / (net sales + fees)')
# ---- CHICO'S FAS
CH={'11':(0,1.0),'12':(0,1.0),'14':(3,1472),'15':(8,1547),'16':(10,1518),'17':(10,1501),'18':(10,1460)}
for s,(nc,nt) in CH.items():
    acc('897429',s,1.0 if nc==0 else round(1-nc/nt,3),1.0,1.0,DESC+(';a_store_count_proxy' if nc else ';a_no_foreign_stores')+';c_franchise_locations_Mexico_unquantified_small',
        [r'(?:we operated|we had) [\d,]+ (?:retail )?stores (?:in|across|located)[^.]{0,120}'] ,
        f'first pass indeterminate on a/c. Canada stores {nc} of {nt if nt!=1.0 else "all"} (<5%): store-count proxy; Mexico franchise locations unquantified')

# ---- NEW YORK & CO FY2016 filing (filed 2017)
acc('1211351','17',1.0,1.0,1.0,DESC+';a_no_foreign_operations_found_us_locations;c_no_wholesale_found',
    [r'operated \d+ stores, including \d+ New York & Company Outlet stores[^.]{0,40}in \d+ states'],
    'first pass indeterminate on c only because of two licence/franchise word mentions (trademark risk factor text); no wholesale/franchise revenue; siblings accepted')
# ---- PACSUN
for s in ['12','13','14','15']:
    acc('874841',s,1.0,1.0,1.0,DESC+';a_stores_50_states_PR;footwear_accessories_within_apparel_and_services;c_no_wholesale_found',
        [r'we leased and operated [\d,]+ stores in each of the 50 states and Puerto Rico'],
        'first pass: no numeric category disclosure. Apparel, footwear and accessories are all Apparel and services; stores in all 50 states and PR')
# ---- GUITAR CENTER
for s in ['12','13']:
    acc('1427553',s,1.0,1.0,1.0,DESC+';a_stores_US_states;c_music_arts_school_rental_and_direct_response_foreign_unquantified',
        [r'we operated \d+ Guitar Center stores in \d+ states'],
        'first pass: no numeric category disclosure; musical instruments/pro audio retailer; sole category; US stores')
# ---- EXPRESS (Canada stores count proxy)
EX={'12':(6,609,r'we currently operate six stores in Canada'),'13':(11,625,r'Alberta \| 4 \| \| British Columbia \| 2 \| \| Ontario \| 5 \| \| Total \| 11'),
    '14':(15,632,r'Alberta \| 4 \| \| British Columbia \| 2 \| \| Ontario \| 9 \| \| Total \| 15'),'15':(17,641,r'we currently operate 17 stores in Canada'),
    '16':(17,653,r'we currently operate 17 stores in Canada'),'17':(17,656,r'we currently operate 17 stores in Canada')}
for s,(nc,nt,pat) in EX.items():
    acc('1483510',s,round(1-nc/nt,3),1.0,1.0,DESC+';a_store_count_proxy;c_international_franchise_Middle_East_unquantified_small',
        [pat],f'first pass indeterminate on a. Canada stores {nc} of {nt} ({nc/nt:.1%}) <=5% -> store-count proxy')
# ---- TALBOTS
acc('912263','12',round(1-14/517,3),1.0,1.0,DESC+';a_store_count_proxy',[r'we operated \d+ stores in the United States and \d+ stores in Canada'],
    'first pass indeterminate on a. 14 Canada stores of 517 (2.7%) -> store-count proxy; revenue by country not found')
# ---- ANN INC
for s,nc,nt,pat in [('13',3,984,r'for the first time, three new stores in Canada'),
                    ('14',10,1025,r'bringing our total store base in Canada to 10 stores'),('15',13,1030,r'bringing our total store base in Canada to 13 stores')]:
    acc('874214',s,round(1-nc/nt,3),1.0,1.0,DESC+';a_store_count_proxy;a_online_international_shipping_unquantified;c_no_wholesale_found',[pat],
        f'first pass indeterminate on a. Canada stores {nc} of {nt} (<5%) -> store-count proxy (FY2012: three new Canada stores opened, first in Canada)' if s=='13' else f'first pass indeterminate on a. Canada stores {nc} of {nt} (<5%) -> store-count proxy')
# ---- DSW (Canada is equity-method investment / licensing, not consolidated revenue)
for s in ['15','16','17','18']:
    acc('1319947',s,1.0,1.0,1.0,DESC+';a_Canada_via_equity_method_Town_Shoes_not_consolidated;c_leased_department_and_licensing_revenue_unquantified_small',
        [r'we operated [\d,]+ DSW stores in \d+ states, the District of Columbia and Puerto Rico|equity (?:investment|interest) in Town Shoes[^.]{0,80}'],
        'first pass indeterminate on a. Canadian business is an equity-method investment (Town Shoes) with DSW licensed stores; consolidated stores are in US states, DC, PR')
# ---- NEIMAN MARCUS
NM={'13':(1.0,'a_no_foreign_operations_found_us_locations'),'14':(1.0,'a_no_foreign_operations_found_us_locations'),'15':(round(1-122.7/5095.087,3),'a_MyTheresa_revenue_disclosed_122.7M_of_5095.1M')}
for s,(a_,fl) in NM.items():
    acc('1358651',s,a_,0.82,1.0,'b_residual_excl_cosmetics_home_other;'+fl+';c_credit_card_and_other_unquantified_small',
        [r'Cosmetics and Fragrances[ |]*\d+[ |]*(?:\|[ |]*\d+[ |]*)*\|? ?Home Furnishings and D[ée]cor[ |]*\d+[ |]*(?:\|[ |]*\d+[ |]*)*\|? ?Other[ |]*\d+'] if s!='15' else [r'MyTheresa generated revenues of \$122\.7 million in the thirty-nine week period', r'Cosmetics and Fragrances[ |]*\d+'],
        'first pass indeterminate on a. Category table: cosmetics 11-12% + home 5% + other 1-2% excluded from b')
R('1358651','17','reject','us_share_unverified',b=0.82,c=1.0,flags='MyTheresa_consolidated_revenue_not_disclosed_in_filing',
  q=[r'MyTheresa. Our MyTheresa brand appeals to younger, fashion.forward, luxury customers, primarily from Europe, Asia and the Middle East'],
  note='MyTheresa (Germany-based, European/Asian/Middle East customers) consolidated; its revenue not disclosed in this filing; cannot bound US share')
# ---- HOT TOPIC (music in Hot Topic mix; segment weights not disclosed in text)
for s in ['12','13']:
    R('1017712',s,'reject','category_share_not_documented',flags='music_and_licensed_lines_inside_hot_topic_mix;segment_weights_not_located',
      q=[r'major merchandise categories expressed as a percentage of net sales'],note='Hot Topic mix includes music (27% in FY2011) and an unspecified accessories/other line; Torrid share of sales not found in text, so apparel/accessories share cannot be bounded')
# ---- BOOKS-A-MILLION
for s in ['12','13','14','15']:
    R('891919',s,'reject','category_share_not_documented',flags='books_plus_toys_games_electronics_gifts_unquantified;wholesale_stated_not_material',
      q=[r'books, magazines,? (?:and )?general merchandise[^.]{0,80}'],note='no category mix; assortment includes toys, games, electronics, gifts and cafes besides books; not single-category')
