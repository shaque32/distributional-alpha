from fw import *
DESC='b_descriptive_single_category'
# ---- J.CREW: store-count proxy (foreign = Canada + UK + Hong Kong stores)
J='1051251'
JC={'12':(1,362),'13':(7,401),'14':(15,451),'15':(24,504),'16':(29,551),'17':(29,575),'18':(26,532)}
for s,(nf,nt) in JC.items():
    sh=nf/nt
    pat=r'(?:Alberta, Canada|Ontario, Canada|Canada)[ |]*\d+[ |]*\|[^A-Za-z]{0,60}'
    if sh<=0.05:
        R(J,s,'accept','',a=round(1-sh,3),b=1.0,c=1.0,flags=DESC+';a_store_count_proxy;a_online_international_unquantified;c_wholesale_licensing_unquantified_small',q=[pat],
          note=f'first pass indeterminate on a (revenue by country not disclosed). Foreign (Canada/UK/HK) stores {nf} of {nt} = {sh:.1%} <=5% -> store-count proxy')
    else:
        R(J,s,'reject','us_share_unverified',flags=DESC+';foreign_store_share_gt_5pct;revenue_by_country_not_disclosed',q=[pat],
          note=f'foreign stores {nf} of {nt} = {sh:.1%} >5% with revenue by country undisclosed -> indeterminate')
# ---- RH
H='1528849'
for s in ['13','14','15','16']:
    R(H,s,'reject','us_share_unverified',flags=DESC+';foreign_store_share_gt_5pct_Canada_galleries;revenue_by_country_not_disclosed',
      q=[r'we operated a total of \d+ (?:retail (?:stores|galleries)|stores)[^.]{0,80}Canada'],
      note='Canada galleries (Alberta 2, British Columbia 1, Ontario 2 = 5, plus an outlet) are about 6-7% of the store base; revenue by country not disclosed -> indeterminate')
for s in ['17','18']:
    R(H,s,'reject','us_share_unverified',flags=DESC+';foreign_store_share_gt_5pct_Canada_UK;revenue_not_material_statement_only',
      q=[r'Revenues from Canadian and U\.K\. operations, and the long-lived assets in Canada and the U\.K\., are not material to the Company'],
      note='Canada 6-7 and UK 1 of roughly 100 stores (>5%); filing only says foreign revenues are not material (no number) -> store rule applies, indeterminate')
# ---- BED BATH & BEYOND
B='886158'
BB={'11':(22,1139),'12':(27,1173),'13':(34,1471),'14':(40,1496),'15':(44,1513),'16':(46,1530),'17':(56,1546)}
for s,(nf,nt) in BB.items():
    pre = s in ('11','12')
    R(B,s,'accept','',a=round(1-nf/nt,3),b=1.0,c=1.0 if pre else 0.90,
      flags=DESC+';a_store_count_proxy;consumables_and_other_lines_unquantified;'+('c_no_institutional_segment_yet' if pre else 'c_Linen_Holdings_institutional_below_10pct_segment_threshold_lower_bound_0.90')+';Mexico_JV_equity_method',
      q=[r'Alberta, Canada[ |]*\d+'],
      note=f'first pass indeterminate on a (revenue by country not disclosed). Canada stores {nf} of {nt} = {nf/nt:.1%} (<=5%) -> store-count proxy'+('' if pre else '; Institutional Sales (Linen Holdings) is not a reportable segment (below 10% threshold) so c >= 0.90'))
