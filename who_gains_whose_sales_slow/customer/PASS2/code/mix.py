import sys,re,glob
cik,a=sys.argv[1:3]; n=int(sys.argv[3]) if len(sys.argv)>3 else 10
extra=sys.argv[4] if len(sys.argv)>4 else r'(?i)sales mix|product mix|merchandise mix|categor(y|ies)|pharmacy|fuel|gasoline|non-?food|perishable|general merchandise|international|outside (of )?the (u\.s|united states)|canada|mexico|franchis|wholesale|commercial'
for f in sorted(glob.glob(f'/home/user/wgs/customer/PASS2/txt/{cik}_*{a}*.txt')):
    t=re.sub(r'\s+',' ',open(f).read()); print('###',f.split('/')[-1])
    # sentences with a percent and keyword
    sents=re.split(r'(?<=[.;]) (?=[A-Z])|\| \| \|',t)
    k=0
    for s in sents:
        if re.search(r'\d(\.\d+)? ?(%|percent)',s) and re.search(extra,s) and 40<len(s)<900:
            print('  *',s[:330]); k+=1
            if k>=n: break
