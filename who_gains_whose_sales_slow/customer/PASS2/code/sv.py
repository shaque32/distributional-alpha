import sys,re,glob
cik=sys.argv[1]; which=sys.argv[2] if len(sys.argv)>2 else 'first'
fs=sorted(glob.glob(f'/home/user/wgs/customer/PASS2/txt/{cik}_*.txt'))
import csv
rows=[r for r in csv.DictReader(open('/home/user/wgs/customer/GROUP_B/assignments.csv')) if r['cik']==cik]
rows.sort(key=lambda r:r['filed'])
sel={'first':rows[:1],'last':rows[-1:],'mid':rows[len(rows)//2:len(rows)//2+1]}[which]
for r in sel:
    t=re.sub(r'\s+',' ',open(f"/home/user/wgs/customer/PASS2/txt/{cik}_{r['adsh']}.txt").read())
    print('###',r['name'],r['filed'],r['adsh'],'prior:',r['reason_code'],r['us_share'],r['category_share'],r['direct_share'])
    pats=[('TABLE',r'(?i)(United States|U\.S\.|Domestic)[ |$]*[\d,.]{4,}[ |$%]*[\d,.]{4,}.{0,260}'),('GEO',r'(?i)(net sales|revenues?)[^.|]{0,100}(outside|foreign|international|Canada|Europe|United Kingdom|Mexico|Puerto Rico|Asia)[^.]{0,220}'),
          ('STORES',r'(?i)(\d+ (stores|locations|boutiques|shops)[^.]{0,40}(in|located in) (Canada|Puerto Rico|Mexico|the United Kingdom|Europe|Japan|Asia|Guam|international)[^.]{0,100})|((Canada|Puerto Rico|Mexico|United Kingdom|Europe|Japan|Guam)[^.|]{0,20}\| ?\d+ ?\|)'),
          ('WHOLE',r'(?i)(wholesale|franchis|licens|e-?commerce|direct)[^.]{0,120}(\d+(\.\d)? ?%|percent of)[^.]{0,100}'),
          ('SELF',r'(?i)(we are|is) an? [^.]{0,60}(retailer|specialty)[^.]{0,200}')]
    for tag,p in pats:
        k=0;last=-999
        for m in re.finditer(p,t):
            if m.start()-last<300: continue
            last=m.start(); print(' ',tag,'|',m.group(0)[:330]); k+=1
            if k>=3: break
