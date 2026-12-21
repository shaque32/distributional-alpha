import sys; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from edgarlib import *; from screenlist import *
log=open('/home/user/wgs/customer/GROUP_A/fetch_screen.log','a')
for c in cands:
    s=screening(c['cik'])
    p,u=fetch(c['cik'],s['adsh'])
    print(c['cik'],s['adsh'],'OK' if p else 'FAIL',u if not p else '',file=log,flush=True)
print('done',file=log,flush=True)
