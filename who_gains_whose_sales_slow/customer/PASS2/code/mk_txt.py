import csv,os,re,sys,glob
sys.path.insert(0,'/home/user/wgs/customer/GROUP_B/scripts')
from txt import totext
R='/home/user/wgs/raw/edgar/10k'
out='/home/user/wgs/customer/PASS2/txt'
n=0;miss=[]
for g in 'AB':
    for r in csv.DictReader(open(f'/home/user/wgs/customer/GROUP_{g}/assignments.csv')):
        cik,adsh=r['cik'],r['adsh']
        dst=f'{out}/{cik}_{adsh}.txt'
        if os.path.exists(dst): continue
        url=r['evidence_url']; fn=url.rsplit('/',1)[1]
        cands=[f'{R}/{cik}/{adsh}/{fn}',f'{R}/{cik}_{adsh}.html',f'{R}/{cik}_{adsh}.htm',f'{R}/{cik}_{adsh}.txt']
        src=next((c for c in cands if os.path.exists(c)),None)
        if not src: miss.append((g,cik,adsh,fn)); continue
        if src.endswith('.txt'):
            t=open(src,'rb').read().decode('latin1')
        else: t=totext(src)
        # exhibit 13 if exists
        for ex in glob.glob(f'{R}/{cik}_{adsh}.ex13*')+glob.glob(f'{R}/{cik}/{adsh}/*ex13*')+glob.glob(f'{R}/{cik}/{adsh}/*ex-13*'):
            if ex.endswith(('.htm','.html')):
                t+='\n=====EX13=====\n'+totext(ex)
        open(dst,'w').write(t); n+=1
print(n,len(miss),miss)
