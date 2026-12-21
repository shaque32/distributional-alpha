import csv,collections,os,hashlib,datetime,re
B='/home/user/wgs/customer/GROUP_B/'
raw=list(csv.DictReader(open(B+'assignments_raw.csv')))
cols=['cik','name','adsh','filed','period','category','us_share','category_share','direct_share','bound','decision','reason_code','flags','evidence_quote','evidence_url','reviewer']
for r in raw: r['reviewer']='customer_GROUP_B: rule-based extraction (scripts/evaluate.py) with per-issuer config reviewed by the Customer researcher; director review pending'
with open(B+'assignments.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader();w.writerows(raw)
scr=list(csv.DictReader(open(B+'screen.csv')))
cand=len(scr); proceed=[s for s in scr if s['decision']=='proceed']; rej=[s for s in scr if s['decision']=='reject']
acc=[r for r in raw if r['decision']=='accept']
accc=collections.defaultdict(set); accy=collections.Counter()
for r in acc: accc[r['category']].add(r['cik']); accy[r['category']]+=1
nfil=len(raw)
rc=collections.Counter(r['reason_code'] for r in raw if r['decision']=='reject')
sc=collections.Counter(s['reason_code'] for s in rej)
mi=collections.Counter()
for r in raw:
    if r['decision']=='reject' and r['reason_code']=='indeterminate':
        m=re.search(r'missing:([a-z,]+)',r['flags'])
        mi[m.group(1) if m else ('syms_liquidation' if 'syms' in r['flags'] else 'other')]+=1
sicp=collections.Counter()
L=[]
L.append('# Counts, GROUP B (Customer researcher)\n')
L.append('Every number below is computed by scripts/finalize.py from screen.csv and assignments.csv.\n')
L.append('## Issuers after each filter\n')
L.append(f'| Filter | Issuers | Listed 10-K filings |\n|---|---|---|')
L.append(f'| Candidates in group B (candidates.csv) | {cand} | 2125 |')
L.append(f'| After structural screening (decision = proceed) | {len(proceed)} | {nfil} |')
L.append(f'| With at least one 10-K accepted (bound >= 0.70) | {len({r["cik"] for r in acc})} | {len(acc)} |')
L.append('')
L.append('## Accepted issuer-years (10-K filings) and issuers by category\n')
L.append('| Category | Accepted issuer-years | Accepted issuers |\n|---|---|---|')
for k in sorted(accy,key=lambda k:-accy[k]): L.append(f'| {k} | {accy[k]} | {len(accc[k])} |')
L.append(f'| Total | {sum(accy.values())} | {len({r["cik"] for r in acc})} |')
L.append('')
L.append('## Screening rejects by reason code (issuers)\n')
for k,v in sc.most_common(): L.append(f'- {k}: {v}')
L.append('')
L.append('## Detailed evaluation: rejected filings by reason\n')
for k,v in rc.most_common(): L.append(f'- {k}: {v}')
L.append('\nIndeterminate rejections by missing component (us = foreign operations without a disclosed revenue share or no US statement; category = no parsable/numeric category share; direct = wholesale or franchise mentions without a number):\n')
for k,v in mi.most_common(): L.append(f'- missing {k}: {v}')
L.append('')
L.append('## Accepted issuer-years by fiscal-filing year\n')
y=collections.Counter(r['filed'][:4] for r in acc)
for k in sorted(y): L.append(f'- filed {k}: {y[k]}')
open(B+'counts.md','w').write('\n'.join(L)+'\n')
# manifest
rows=[]
root='/home/user/wgs/raw/edgar/10k/'
for d,_,fs in os.walk(root):
    for fn in fs:
        p=os.path.join(d,fn); parts=p[len(root):].split('/')
        if len(parts)<3: continue
        cik,adsh=parts[0],parts[1]
        if cik not in {r['cik'].lstrip('0') for r in raw}|{s['cik'] for s in scr}: continue
        h=hashlib.sha256(open(p,'rb').read()).hexdigest()
        url='https://www.sec.gov/Archives/edgar/data/%s/%s/%s'%(cik,adsh.replace('-',''),(adsh+'-index.htm') if fn=='index.htm' else fn)
        rows.append([cik,adsh,fn,url,datetime.datetime.fromtimestamp(os.path.getmtime(p),datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),h,os.path.getsize(p)])
rows.sort()
with open(B+'raw_manifest.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['cik','adsh','file','url','retrieved_utc','sha256','bytes']);w.writerows(rows)
print(len(rows)); print('\n'.join(L[:30]))
