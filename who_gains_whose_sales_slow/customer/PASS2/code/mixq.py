import sys,re,glob
cik=sys.argv[1]; sel=sys.argv[2] if len(sys.argv)>2 else ''
for f in sorted(glob.glob(f'/home/user/wgs/customer/PASS2/txt/{cik}_*{sel}*.txt')):
    t=re.sub(r'\s+',' ',open(f).read())
    hits=[]
    for m in re.finditer(r'(?:[A-Za-z’\'&,/ -]{4,45}[ |$]*\d{1,2}(?:\.\d)?[ |]*%[ |,;]*){3,}',t):
        hits.append(m.group(0)[:260])
    print('###',f.split('/')[-1][-22:],len(hits))
    for h in hits[:3]: print('   ',h)
