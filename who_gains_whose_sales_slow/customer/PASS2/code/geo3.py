import sys,re,glob
cik,sel=sys.argv[1],sys.argv[2]
pat=r'(?:United States|U\.S\.|Domestic)[^|A-Za-z]{0,4}\|[ |$]*[\d,.]{4,}[ |$]*\|[ |$]*[\d,.]{4,}.{0,240}'
for f in sorted(glob.glob(f'/home/user/wgs/customer/PASS2/txt/{cik}_*{sel}*.txt')):
    t=re.sub(r'\s+',' ',open(f).read()); print('###',f.split('/')[-1][-22:])
    k=0
    for m in re.finditer(pat,t):
        ctxs=t[max(0,m.start()-120):m.end()]
        if re.search(r'tax|income before|earnings before|assets|property|long-lived|deferred|Federal|pension|credit',ctxs[:200],re.I) and not re.search(r'net sales|revenue',ctxs,re.I): continue
        print('  --',ctxs[:420]); k+=1
        if k>=3: break
