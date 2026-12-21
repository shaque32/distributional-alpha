import sys,glob,os; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from edgarlib import *
for hp in glob.glob(CACHE+'/*.html'):
    raw=open(hp,'rb').read().decode('utf-8',errors='replace')
    open(hp[:-5]+'.txt','w').write(html2text(raw))
print('ok')
