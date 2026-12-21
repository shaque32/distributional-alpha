from fw import *
DESC='b_descriptive_single_category'
# ---- NETFLIX: US share = 1 - international streaming revenue share (Domestic + Domestic DVD = US)
N='1065280'
NF={'11':(None,None,None),'12':(82850,3204577,r'International[ |]*\|[ |]*82,850'),
    '13':(3609282-3321740,3609282,r'Revenues[ |$]*3,321,740'),'14':(712390,4374562,r'Revenues[ |$]*712,390'),
    '15':(1308061,5504656,r'Revenues[ |$]*3,431,434'),'16':(1953435,6779511,r'Revenues[ |$]*1,953,435'),
    '17':(3211095,8830669,r'Revenues[ |$]*3,211,095'),'18':(5089191,11692713,r'Revenues[ |$]*5,089,191')}
for s,(intl,tot,pat) in NF.items():
    if s=='11':
        R(N,s,'accept','',a=0.95,b=1.0,c=1.0,flags=DESC+';a_qualitative_substantially_all_US_lower_bound_0.95_assumed;international_started_2010_Canada',q=[r'Substantially all of our revenues, operating income and net income are still generated in the United States'],note='first pass: a mis-parsed. FY2010 filing states substantially all revenues are generated in the United States (Canada streaming began Sept 2010); no number, a set to a conservative 0.95 lower bound and flagged')
        continue
    au=round(1-intl/tot,3)
    R(N,s,'accept' if au>=0.70 else 'reject','bound_below_0.70',a=au,b=1.0,c=1.0,
      flags=DESC+';a_US_share_from_segment_revenue;Canada_and_other_international_streaming_counted_as_non_US',
      q=[pat],note=f'first pass: US share mis-parsed/undisclosed. Segment revenues: international {intl:,} of total {tot:,} (US share = domestic streaming + domestic DVD)'+('; margin thin' if 0.70<=au<0.75 else ''))
# ---- AMC (both CIKs): admissions share alone < 0.70 (food and beverage separate category)
for c in ['722077','1411579']:
    for a in byc[c]:
        if rows[(c,a)]['reason_code']!='indeterminate': continue
        t=txt(c,a)
        m=re.search(r'Admissions[ |$]*([\d,.]+)[ |$]*[\d,.]+.{0,400}?Total revenues[ |$]*([\d,.]+)',t)
        b=round(float(m.group(1).replace(',',''))/float(m.group(2).replace(',','')),3)
        R(c,a,'reject','bound_below_0.70',b=b,flags='b_admissions_only_share_below_0.70;food_and_beverage_is_separate_category;foreign_ops_undisclosed',
          q=[r'Admissions[ |$]*[\d,.]+[ |$]*[\d,.]+.{0,200}?Total revenues[ |$]*[\d,.]+'],
          note=f'admissions {b:.1%} of total revenues (rest: food and beverage {1-b-0.04:.0%} approx. and other); bound <= admissions share < 0.70 regardless of US share')
# ---- UNITED ARTISTS THEATRE CIRCUIT
R('889570','12','accept','',a=1.0,b=0.702,c=1.0,flags='b_admissions_share_thin_margin;a_no_foreign_operations_found_us_locations;concessions_26pct_excluded',
  q=[r'Admissions[ |]*\|[ |]*70\.2[ |]*%'],note='first pass: admissions share not parsed. Admissions 70.2% of total revenues in the Fiscal 2011 Period; bound 0.702 (very thin)')
R('889570','13','reject','bound_below_0.70',a=1.0,b=0.697,c=1.0,flags='b_admissions_share_69.7pct',
  q=[r'Admissions[ |]*\|[ |]*69\.7[ |]*%'],note='admissions 69.7% of total revenues in the Fiscal 2012 Period -> below bound')
R('1510326','13','reject','bound_below_0.70',a=1.0,b=0.68,c=1.0,flags='b_admissions_share_68pct',
  q=[r'Admissions[ |$]*21,305[ |]*\|[ |]*68'],note='admissions 68% of total revenues (concessions 29%) -> below bound')
# ---- TOWN SPORTS: fees and admissions = membership revenue + personal training; Switzerland clubs proxy
T='1281774'
TS={'12':(79.5,13.4,3,160),'13':(78.8,13.7,3,160),'14':(79.4,14.1,3,162),'15':(78.3,15.5,3,158),'16':(76.0,17.3,3,152),'17':(76.7,16.8,3,150)}
for s,(mr,pt,sw,tot) in TS.items():
    R(T,s,'accept','',a=round(1-sw/tot,3),b=round((mr+pt)/100,3),c=1.0,
      flags='b_membership_plus_personal_training_revenue;a_store_count_proxy_Switzerland_clubs;other_ancillary_revenue_excluded',
      q=[r'Membership revenue[ |$]*[\d,]+[ |]*\|[ |]*[\d.]+[ |]*%', r'we operated \d+ fitness clubs in the New York metropolitan market.{0,220}?clubs in Switzerland'],
      note=f'first pass: foreign operations undisclosed / no numeric category. Membership revenue {mr}% + personal training {pt}% of revenue; Swiss clubs {sw} of {tot} (<=5%) -> store-count proxy')
R(T,'18','accept','',a=1.0,b=0.943,c=1.0,flags='b_membership_plus_personal_training_revenue;a_no_foreign_clubs_mentioned_in_this_filing;other_ancillary_revenue_excluded',
  q=[r'Membership revenue[ |$]*[\d,]+[ |]*\|[ |]*[\d.]+[ |]*%', r'owned and operated 165 fitness clubs'],
  note='first pass: foreign undisclosed. FY2017 filing lists only Northeast US clubs (no Switzerland mention); membership 77.0% + personal training 17.3%')
# ---- LIFE TIME FITNESS: dues+enrollment alone < 0.70, in-center revenue (29-32%) mixes fees with food, retail, spa
LT={'11':((603231+24426)/(894083+18761)),'12':((663439+18447)/1013674),'13':((727596+15346)/1126947),'14':((766846+13941)/1205904),'15':((810707+12224)/1290620)}
for s,b in LT.items():
    R('1076195',s,'reject','category_share_not_documented',b=round(b,3),flags='dues_plus_enrollment_below_0.70;in_center_revenue_mixed_unquantified;first_Canadian_center_only',
      q=[r'Membership dues[ |$]*[\d,]+[ |$]*[\d,]+'],
      note=f'membership dues + enrollment fees = {b:.1%} of revenue; in-center revenue (personal training, kids, cafe, spa, retail) is not split so fees share cannot be documented >= 0.70')
# ---- LCA VISION
for s in ['12','13','14']:
    R('1003130',s,'reject','category_share_not_documented',a=1.0,flags='all_revenue_United_States;out_of_pocket_share_not_documented',
      q=[r'Revenues from External Customers.{0,200}?United States[ |$]*[\d,]+'] if s=='12' else [r'United States[ |$]*[\d,]+[ |$]*[\d,]+[ |$]*[\d,]+'],
      note='US share documented (no Canadian revenue) but the out-of-pocket share of medical-services revenue (managed care/third-party payers) is not documented; elective but not shown to be self-pay')
