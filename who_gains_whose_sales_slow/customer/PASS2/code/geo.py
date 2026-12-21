import sys,re,csv,collections
rows=[r for r in csv.DictReader(open('/home/user/wgs/customer/GROUP_B/assignments.csv'))]
ciks=sys.argv[1:]
PAT=re.compile(r'(?:United States|U\.S\.|Domestic)(?: ?\([^)]{0,12}\))?[ |$]*([\d,]{4,})(?![\d,]*\.)[ |$%)]*.{0,420}?Total[^|]{0,45}[ |$]*([\d,]{4,})')
for cik in ciks:
    L=sorted([r for r in rows if r['cik']==cik],key=lambda r:r['filed'])
    print('##',cik,L[0]['name'])
    for r in L:
        t=re.sub(r'\s+',' ',open(f"/home/user/wgs/customer/PASS2/txt/{cik}_{r['adsh']}.txt").read())
        out=[]
        for m in PAT.finditer(t):
            a=float(m.group(1).replace(',','')); b=float(m.group(2).replace(',',''))
            if b>a>0.3*b and b/a<3: out.append((round(a/b,3),m.group(1),m.group(2)))
            if len(out)>=3: break
        print('  ',r['filed'],r['decision'],r['reason_code'],out)
