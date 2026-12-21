from fw import *
# ---- GROUP 1 AUTOMOTIVE: a from revenue by geography
g1=rows
def b_of(a):
    return float(rows[('1031203',a)]['category_share'])
for s,pat in [('12-052522',r'were \$([\d,.]+) million, \$[\d,.]+ million and \$[\d,.]+ million from our domestic operations, respectively, and \$([\d,.]+) million'),
              ('13-000004',r'were \$([\d,.]+) million , \$[\d,.]+ million and \$[\d,.]+ million from our domestic operations, respectively, and \$([\d,.]+) million'),
              ('14-000010',r'were \$([\d,.]+) million , \$[\d,.]+ million and \$[\d,.]+ million from our domestic operations, respectively, and \$([\d,.]+) million')]:
    a=sel('1031203',s)[0]; us,fo=nums('1031203',a,pat); au=round(us/(us+fo),3); b=b_of(a)
    bd=au+b+1-2
    R('1031203',s,'accept' if bd>=0.70 else 'reject','bound_below_0.70',a=au,b=b,c=1.0,flags='a_revenue_by_geographic_area;b_new_plus_used_retail_lines_only_wholesale_excluded',
      q=[r'By geographic area, our revenues from external customers for the years ended.{0,200}'],
      note='first pass a unverified; revenue by domestic/foreign operations is disclosed')
for s,pat in [('15-000009',r'were \$([\d,.]+) million , \$[\d,.]+ million and \$[\d,.]+ million from our U\.S\. operations, respectively, and \$([\d,.]+) million , \$[\d,.]+ million , and \$[\d,.]+ million from our U\.K\. operations, respectively\. For the years ended December 31, 2014 and 2013, our revenues from external customers from our Brazil operations were \$([\d,.]+) million'),
              ('16-000045',r'were \$([\d,.]+) million , \$[\d,.]+ million , and \$[\d,.]+ million from our U\.S\. operations, respectively, and \$([\d,.]+) million , \$[\d,.]+ million , and \$[\d,.]+ million from our U\.K\. operations, respectively\. For the years ended December 31, 2015 , 2014 , and 2013 , our revenues from external customers from our Brazil operations were \$([\d,.]+) million'),
              ('17-000007',r'was \$([\d,.]+) million , \$[\d,.]+ million , and \$[\d,.]+ million from our U\.S\. operations, respectively, and \$([\d,.]+) million , \$[\d,.]+ million , and \$[\d,.]+ million from our U\.K\. operations, respectively\. For the years ended December 31, 2016 , 2015 , and 2014 , our revenues from external customers from our Brazil operations were \$([\d,.]+) million')]:
    a=sel('1031203',s)[0]; us,uk,br=nums('1031203',a,pat); au=round(us/(us+uk+br),3); b=b_of(a)
    bd=au+b+1-2
    R('1031203',s,'accept' if bd>=0.70 else 'reject','bound_below_0.70',a=au,b=b,c=1.0,flags='a_revenue_by_segment_US_UK_Brazil;b_new_plus_used_retail_lines_only_wholesale_excluded',
      q=[r'By (reportable )?segment, our revenues from external customers for the years ended.{0,220}'],
      note='first pass a unverified; revenue by US/UK/Brazil segment is disclosed')
a=sel('1031203','18-000013')[0]
us,uk,br=nums('1031203',a,r'U\.S\.[ |$]*(4,732,177)[ |]*[\d.]+%.{0,150}?U\.K\.[ |$]*([\d,]+)[ |]*.{0,150}?Brazil[ |$]*([\d,]+)')
au=round(us/(us+uk+br),3)
R('1031203','18-000013','reject','bound_below_0.70',a=au,b=b_of(a),c=1.0,flags='a_same_store_revenue_by_country_proxy;b_new_plus_used_retail_lines_only_wholesale_excluded',
  q=[r'U\.S\.[ |$]*4,732,177[ |]*[\d.]+%',r'U\.K\.[ |$]*943,182'],
  note='total-revenue segment table not located; same-store revenue by country gives US share ~0.79, bound below 0.70')
# ---- DIRECTV
R('1465112','all','reject','direct_share_not_documented',q=[r'DIRECTV U\.S\.[ |$]*[\d,]+[ |$]*[\d,.]+[ |%]*'],
  note='US share 0.78-0.84 (segment revenue); commercial (hotel/bar/restaurant) and non-pay-TV share never quantified, so b+c >= 1.92 cannot be documented')
R('1234308','all','reject','direct_share_not_documented',q=[r'individual residential subscribers throughout the United States',r'low market share in the private businesses and smaller bars and restaurants segments'],
  note='DIRECTV Holdings is US-only, but commercial subscriber revenue is not quantified (residential-only wording is credit-risk context)')
# ---- LEAP
R('1065049','all','reject','direct_share_not_documented',q=[r'(?i)(Cricket|Leap)[^.]{0,200}(wireless|prepaid)[^.]{0,120}(customers|subscribers)[^.]{0,60}'],
  note='Cricket consumer vs business/wholesale revenue never quantified; no all-consumer statement')
# ---- VONAGE
R('1272830','15-000025','reject','direct_share_not_documented',q=[r'approximately 84% of our United States consumer subscriber lines were for residential service',r'Customers in the United States represented 93% of our subscriber lines[^.]{0,60}'],
  note='84% residential covers consumer lines only; Vonage Business Solutions revenue never quantified in the filing')
R('1272830','16-000113','reject','direct_share_not_documented',q=[r'approximately 2\.5 million combined consumer subscriber lines and business seats as of December 31, 2015[^.]{0,60}'],
  note='business seat revenue share not quantified (single reportable segment)')
for s,pat in [('17-000018',r'Total revenues[ |$]*376,352[ |$]*579,269[ |$]*955,621'),('18-000013',r'Total revenues[ |$]*498,922[ |$]*503,364[ |$]*1,002,286')]:
    a=sel('1272830',s)[0]
    if s=='17-000018': biz,con,tot=376352.,579269.,955621.
    else: biz,con,tot=498922.,503364.,1002286.
    us,tt=nums('1272830',a,r'United States \| \$ \| ([\d,]+) \| \| \$ \| [\d,]+ \| \| \$ \| [\d,]+ \| \| Canada.{0,300}?\$ \| ([\d,]+) \| \| \$ \| [\d,]+ \| \| \$ \| [\d,]+ \| \| \| ') or (None,None)
    R('1272830',s,'reject','bound_below_0.70',a=None,b=1.0,c=round(con/tot,3),flags='c_consumer_segment_revenue_share',
      q=[pat],note='segment table: Business revenue is 39-50% of total; consumer share < 0.70 even with US share = 1')
