import sys,glob,os,re; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from edgarlib import *
from edgarlib import _get
n=0
for ip in sorted(glob.glob(CACHE+'/*.index.htm')):
    base=ip[:-len('.index.htm')]
    if not os.path.exists(base+'.txt'): continue
    if os.path.exists(base+'.ex13.txt') or os.path.exists(base+'.noex13'): continue
    t=open(ip,encoding='utf-8',errors='replace').read()
    doc=None
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S):
        tds=re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)
        if len(tds)>=4 and re.sub('<[^>]+>','',tds[3]).strip().upper().startswith('EX-13'):
            m=re.search(r'href="([^"]+)"',tds[2]); doc=m.group(1) if m else None; break
    if not doc: open(base+'.noex13','w').write('1'); continue
    url='https://www.sec.gov'+doc
    hp=base+'.ex13.html'
    if _get(url,hp)==200:
        open(base+'.ex13.txt','w').write(html2text(open(hp,'rb').read().decode('utf-8',errors='replace')))
        open(base+'.ex13.meta','w').write(url+'\n'); n+=1
print('fetched',n)
