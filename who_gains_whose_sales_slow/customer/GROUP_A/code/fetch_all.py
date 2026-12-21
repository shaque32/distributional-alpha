import sys; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from edgarlib import *; from screenlist import *; from proceed_list import *
log=open('/home/user/wgs/customer/GROUP_A/fetch_all.log','a')
for p in PROCEED:
    for f in sorted(by[str(p)],key=lambda f:f['filed']):
        pth,u=fetch(p,f['adsh'])
        print(p,f['adsh'],'OK' if pth else 'FAIL',u if not pth else '',file=log,flush=True)
print('done',file=log,flush=True)
