import sys,re,glob
cik=sys.argv[1]; sel=sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 3
pat=r'(?:(?:Canada|Canadian|United Kingdom|U\.K\.|Europe|Mexico|international|foreign|Puerto Rico|Switzerland|Australia)[^.|]{0,100}(?:\$ ?[\d.,]+ ?(?:million|billion)?|\d+(?:\.\d+)? ?%)|(?:\$ ?[\d.,]+ ?(?:million|billion)?|\d+(?:\.\d+)? ?%)[^.|]{0,100}(?:Canada|Canadian|United Kingdom|U\.K\.|Europe|Mexico|international|foreign))'
for f in sorted(glob.glob(f'/home/user/wgs/customer/PASS2/txt/{cik}_*{sel}*.txt')):
    t=re.sub(r'\s+',' ',open(f).read()); print('###',f.split('/')[-1][-22:])
    k=0;last=-999
    for m in re.finditer(pat,t):
        if m.start()-last<400: continue
        last=m.start();k+=1
        print('  --',t[max(0,m.start()-90):m.end()+110][:330])
        if k>=n: break
