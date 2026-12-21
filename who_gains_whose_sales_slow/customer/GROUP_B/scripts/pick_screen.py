import csv
cand=[r for r in csv.DictReader(open('/home/user/wgs/customer/candidates.csv')) if r['group']=='B']
ck={r['cik'] for r in cand}
fil={}
for r in csv.DictReader(open('/home/user/wgs/customer/candidate_10k_filings.csv')):
    if r['cik'] in ck: fil.setdefault(r['cik'],[]).append(r)
out=[]
for r in cand:
    fs=sorted(fil.get(r['cik'],[]),key=lambda x:x['filed'])
    pre=[f for f in fs if f['filed']<='2012-04-01']
    pick=pre[-1] if pre else (fs[0] if fs else None)
    if pick: out.append(dict(cik=r['cik'],name=r['name'],sic=r['sic_last'],adsh=pick['adsh'],filed=pick['filed'],period=pick['period'],nfil=len(fs)))
    else: print('no filings',r['cik'],r['name'])
w=csv.DictWriter(open('../screen_targets.csv','w',newline=''),fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print(len(cand),len(out),sum(len(v) for v in fil.values()))
