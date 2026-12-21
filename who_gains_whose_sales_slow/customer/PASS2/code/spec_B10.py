from fw import *
DESC='b_descriptive_single_category'
# ---- LANDS' END: US share by order fulfillment; non-apparel excluded from b; Business Outfitters (B2B) not quantified
LE={'15':(1309252,1555353,220385),'16':(1211226,1419778,183073),'17':(1143529,1335760,168945),'18':(1204199,1406677,176287)}
R('799288','15','reject','us_share_unverified',b=round(1-220385/1555353,3),flags='no_geographic_revenue_table_in_this_filing;Business_Outfitters_B2B_share_not_disclosed;b_residual_excl_non_apparel',q=[r'Non-apparel[ |$]*[\d,]+[ |$|]*[\d,]+', r'conduct business in six countries and ship our products to approximately \d+ countries'],note='first-year filing after spin-off has no revenue-by-country table; international (UK, Germany, Japan) revenue not bounded')
for s,(us,tot,na) in LE.items():
    if s=='15': continue
    R('799288',s,'reject','direct_share_not_documented',a=round(us/tot,3),b=round(1-na/tot,3),
      flags='b_residual_excl_non_apparel;a_US_share_from_geographic_table;Business_Outfitters_B2B_share_not_disclosed;bound_without_c_about_0.70_to_0.73',
      q=[r'United States[ |$]*[\d,]+[ |$|]*[\d,]+[ |$|]*[\d,]+.{0,300}?Total (?:n|N)et revenue[ |$]*[\d,]+', r'Non-apparel[ |$]*[\d,]+[ |$|]*[\d,]+'],
      note=f'US {us:,} of {tot:,}; non-apparel {na:,}; the Lands End Business Outfitters (corporate/school uniform, B2B) revenue is not quantified, so c is undocumented and a+b-1 is already only {us/tot+1-na/tot-1:.3f}')
# ---- DESTINATION XL (Casual Male): stores in US plus London (and Canada from FY2017)
DX={'12':(1,450),'13':(1,412),'14':(1,359),'15':(1,353),'16':(1,345),'17':(1,343),'18':(3,342)}
for s,(nf,nt) in DX.items():
    R('813298',s,'accept','',a=round(1-nf/nt,3),b=1.0,c=1.0,flags=DESC+';a_store_count_proxy;international_direct_business_Canada_Europe_unquantified;c_no_wholesale_found',
      q=[r'We operate \d+ .{0,200}?stores\.'],
      note=f'first pass indeterminate on a. Foreign stores {nf} (London' + (', Toronto/Canada' if nf==3 else '') + f') of {nt} -> store-count proxy (<1%)')
# ---- DESTINATION MATERNITY
for a in byc['896985']:
    R('896985',a,'reject','us_share_unverified',flags='Canada_stores_about_5_to_6pct_of_stores;Kohls_exclusive_supply_and_international_franchise_unquantified;revenue_by_country_not_disclosed',
      q=[r'(?:operate|operated) \d+ (?:Motherhood )?stores in Canada|we operate \d+ stores and \w+ leased dep ?artments? in Canada|including \d+ stores in all 50 states, Puerto Rico and Canada'],
      note='Canada store share is ~5-6% (>5%); revenue by country not disclosed; Kohl\'s exclusive supply arrangement and international franchise revenue not quantified')
# ---- PERFUMANIA: retail share of net sales (wholesale is B2B)
P='880460'
PR={'12':(354488,139019),'13':(364477,170302),'14':(352687,223170),'15':(344544,239411),'16':(293395,248569),'17':(237297,231568)}
for s,(r,w) in PR.items():
    cu=round(r/(r+w),3)
    if s=='12':
        R(P,s,'reject','us_share_unverified',b=1.0,c=cu,flags='b_descriptive_fragrance;wholesale_28pct_of_net_sales;wholesale_customers_international_unquantified',
          q=[r'Retail \| \$ \| 354,488 \| \| \| 71\.8[ |]*%'],note='retail 71.8% of net sales; wholesale 28.2% includes sales to international distributors that are not split out; even with a=1.0 bound is only 0.718')
    else:
        R(P,s,'reject','bound_below_0.70',b=1.0,c=cu,flags='b_descriptive_fragrance;wholesale_share_gt_30pct_is_B2B',
          q=[r'Wholesale[ |$]*[\d,]+[ |$|]*[\d,]+'],note=f'retail {r:,} vs wholesale {w:,} net sales: direct consumer share {cu:.3f} < 0.70 on its own')
# ---- NUTRISYSTEM FY2014-2017 filings
for a in byc['1096376']:
    if rows[('1096376',a)]['reason_code']!='indeterminate': continue
    t=txt('1096376',a)
    fd=int(re.search(r'food items have accounted for (\d+)%',t).group(1))
    dc=int(re.search(r'the direct channel accounted for (\d+)%',t).group(1))
    R('1096376',a,'accept','',a=1.0,b=fd/100,c=dc/100,flags='a_no_foreign_operations_found;c_direct_channel_share_only_QVC_and_retail_excluded;weight_loss_program_food_99pct_of_revenue',
      q=[r'Our food items have accounted for \d+%[^.]{0,80}', r'the direct channel accounted for \d+%[^.]{0,60}'],
      note=f'first pass: anchor not found. Food items {fd}% of revenue; direct channel {dc}% of revenue (QVC and retail channels treated as non-direct)')
# ---- BUILD-A-BEAR
for a in byc['1113809']:
    R('1113809',a,'reject','us_share_unverified',flags='company_owned_stores_in_UK_Ireland_about_17pct_of_stores;Canada_stores;international_franchise_and_commercial_segments;revenue_by_country_not_disclosed',
      q=[r'company-owned retail stores in the United States, Canada, the United Kingdom and Ireland'] if a.endswith('12-002376') else [r'(?:[Uu]nited [Ss]tates, Canada, the United Kingdom and Ireland|United Kingdom and Ireland)[^.]{0,120}'],
      note='company-owned stores in UK and Ireland alone are roughly 17% of the store base (58 of ~346 in FY2011); no revenue by country in the filing; franchise and commercial segments also exist')
# ---- ZIPCAR
for s,us,tot in [('12',185965,241649),('13',216721,278868)]:
    R('1131457',s,'reject','direct_share_not_documented',a=round(us/tot,3),b=1.0,flags='US_share_from_geographic_table;business_and_university_customers_share_not_disclosed',
      q=[r'United States[ |$]*'+f'{us:,}'+r'[ |$|]*[\d,]+[ |$|]*[\d,]+'],note=f'US revenue {us:,} of {tot:,}; business/university/government customer share of revenue is not disclosed so c is undocumented (a+b-1 = {us/tot:.3f})')
# ---- AEROPOSTALE: Canada stores > 5% of stores
for a in byc['1168213']:
    R('1168213',a,'reject','us_share_unverified',flags='Canada_stores_gt_5pct_of_stores;international_licensing;revenue_by_country_not_disclosed',
      q=[r'we operated \d+ (?:A[eé]ropostale )?stores[^.]{0,260}'],
      note='Canada stores are 5.1-8.2% of the store base (>5%) and revenue by country is not disclosed -> indeterminate')
# ---- CHEGG
for a in byc['1364954']:
    R('1364954',a,'reject','direct_share_not_documented',a=0.95,b=1.0,flags='a_qualitative_substantially_all_US;Chegg_Services_includes_enrollment_marketing_B2B_unquantified;b_descriptive_education',
      q=[r'substantially all of our revenues? and long-lived assets are located in the United States'],
      note='filing says substantially all revenue is US; Chegg Services includes enrollment-marketing (university-paid) revenue that is not quantified, so direct-consumer share is undocumented')
# ---- ASCENA
AS={'13':(38,3900,r'operate 23 stores and 15 stores, respectively, in Canada'),'14':(62,3900,r'operate 35 stores and 27 stores, respectively, in Canada'),'15':(75,3900,r'operate 44 stores and 31 stores, respectively, in Canada')}
for s,(nf,nt,pat) in AS.items():
    R('1498301',s,'accept','',a=round(1-nf/nt,3),b=1.0,c=1.0,flags=DESC+';a_store_count_proxy;c_licensing_unquantified_small',q=[pat],
      note=f'first pass indeterminate on a. Canada stores {nf} of approximately {nt} total -> store-count proxy (<5%)')
for s in ['11','12','17']:
    R('1498301',s,'reject','us_share_unverified',flags='Canada_store_count_not_given_in_filing;revenue_by_country_not_disclosed',
      q=[r'(?:operated|operate) [\d,]+ stores in [^.]{0,120}Canada|approximately [\d,]+ stores throughout the United States,? (?:Puerto Rico )?(?:and|,) ?Canada|approximately [\d,]+ stores in the United States, Canada and Puerto Rico'],
      note='filing states stores in US, Puerto Rico and Canada but gives no Canadian store or revenue count; US share not bounded')
