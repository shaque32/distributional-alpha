import sys,re,csv
rows=[r for r in csv.DictReader(open('/home/user/wgs/customer/GROUP_B/assignments.csv'))]
for cik in sys.argv[1:]:
    L=sorted([r for r in rows if r['cik']==cik],key=lambda r:r['filed'])
    r=L[len(L)//2]
    t=re.sub(r'\s+',' ',open(f"/home/user/wgs/customer/PASS2/txt/{cik}_{r['adsh']}.txt").read())
    print('###',r['name'][:30],r['filed'],len(L),'filings; prior b=',r['category_share'])
    P=[('ST',r'(?i)(operated|operates|operate|had) (approximately )?[\d,]+ (retail )?(stores|locations|department stores|boutiques)[^.]{0,200}\.'),
       ('GEO',r'(?i)[^.|]{0,100}(Canad|Puerto Rico|Guam|Mexico|United Kingdom|Europe|Japan|international)[^.|]{0,60}(net sales|revenues?|sales)[^.]{0,150}\d(\.\d)? ?%[^.]{0,80}|(net sales|revenues?)[^.|]{0,80}(Canad|Puerto Rico|Mexico|United Kingdom|Europe|international)[^.]{0,200}\d(\.\d)? ?%[^.]{0,60}'),
       ('MIX',r'(?i)(apparel|women.s|men.s|jewelry|footwear|shoes|home|furniture)[^.|]{0,60}(accounted for|represent(ed|s)?|comprised|were)[^.]{0,40}\d+(\.\d)? ?%[^.]{0,100}'),
       ('WH',r'(?i)(wholesale|franchis|licens|international)[^.|]{0,100}(\d+(\.\d)? ?% of|percent of)[^.]{0,100}')]
    for tag,p in P:
        m=re.search(p,t)
        print(' ',tag,'|',(m.group(0)[:300] if m else None))
