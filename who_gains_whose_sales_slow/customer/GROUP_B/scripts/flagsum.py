import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import g,re,collections,csv
PATS={'CAN':r'\bCanad(?:a|ian)\b','INTL':r'international (?:segment|stores|operations|sales|revenue|business|division|franchise)','FOR':r'(?:united kingdom|europe|mexico|japan|china|australia)\b','WHL':r'wholesale (?:segment|sales|business|operations|revenue|division|customers)','FRN':r'\bfranchis(?:e|ee|ees|ed|ing)\b','LIC':r'licens(?:e|ing) (?:revenue|income|fees)|licensed (?:departments|shops)|leased (?:shoe )?departments'}
rows=collections.OrderedDict()
for f in g.F:
    if f['adsh'] not in g.U or g.U[f['adsh']][3] in('','None'): print('nofile',f['adsh']);continue
    t=g.T(f['adsh'])
    rows.setdefault(f['cik'],[]).append({k:len(re.findall(p,t,re.I)) for k,p in PATS.items()})
nm={r['cik']:r['name'] for r in csv.DictReader(open('/home/user/wgs/customer/GROUP_B/screen.csv'))}
for k,v in rows.items():
    print(k,nm[k][:20].ljust(20),' '.join(f"{p}:{min(x[p] for x in v)}-{max(x[p] for x in v)}" for p in PATS))
