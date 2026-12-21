from fw import *
DESC='b_descriptive_single_category'
R('812900','13','accept','',a=1.0,b=0.833,c=1.0,flags='b_residual_excl_cosmetics_and_other;a_no_foreign_operations_found_us_locations;c_foreign_licensed_stores_royalty_unquantified_small',
  q=[r'Cosmetics and fragrances[ |]*\d+\.\d ?%.{0,200}?Other[ |]*\d+\.\d ?%', r'five licensed Saks Fifth Avenue stores located outside of the United States'],
  note='first pass rejected only for a wholesale/franchise mention: five licensed stores abroad paid royalties; Saks-operated stores US only; sibling years accepted. b = 1 - cosmetics 12.1% - other 4.6%')
R('1091171','11','accept','',a=round(289589/332889,3),b=1.0,c=1.0,flags=DESC+';a_net_sales_US_vs_other_countries_table',
  q=[r'Net sales to customers:.{0,120}?United States[ |$]*289,589.{0,80}?Other countries[ |$]*43,300'],note='first pass indeterminate on a; geographic table: US net sales 289,589 of 332,889')
R('1171032','12','accept','',a=1.0,b=1.0,c=1.0,flags=DESC+';a_stores_US_malls_only_no_foreign_operations_found;c_no_wholesale_found',
  q=[r'As of April 21, 2012, we operated 225 stores, including 12 Wild Pair stores'],
  note='first pass indeterminate on a only because a foreign word appears (historical Edison Brothers stores in Mexico/Canada, and foreign sourcing); stores are US mall-based')
R('1478484','15','reject','us_share_unverified',flags='North_America_segment_includes_Canada_Australia_shipments;UK_segment_1.5pct',
  q=[r'North America[ |$]*[\d,]+.{0,200}?U\.K\.[ |$]*[\d,.]+'] ,
  note='segment table gives North America 1,181.5M and U.K. 18.6M of 1,200.1M; North America includes sales to Canada/Australia whose size is not disclosed -> US share not bounded')
