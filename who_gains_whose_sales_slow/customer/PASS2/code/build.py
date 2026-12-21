import sys,csv,glob,runpy
sys.path.insert(0,'/home/user/wgs/customer/PASS2/code')
import fw
for f in sorted(glob.glob('/home/user/wgs/customer/PASS2/code/spec_*.py')):
    runpy.run_path(f)
from fw import *
cols=list(next(iter(rows.values())).keys()); cols=[c for c in cols if not c.startswith('_')]
out=cols+['prior_decision','prior_reason','changed','reread','pass2_note']
W=csv.writer(open('/home/user/wgs/customer/PASS2/pass2_decisions.csv','w',newline=''))
W.writerow(out); n=0; missing=[]
for k in order:
    o=rows[k]; s=S.get(k)
    if s is None:
        in_scope = o['decision']=='reject' and o['reason_code'] not in('bound_below_0.70','bound_lt_70')
        if in_scope: missing.append(k)
        r=dict(o); r['prior_decision']=o['decision']; r['prior_reason']=o['reason_code']; r['changed']='False'; r['reread']='False'
        r['pass2_note']='not re-read: first-pass accept, genuine below-bound reject, or screen-stage structural reject (outside pass-2 scope)' if not in_scope else 'MISSING'
        W.writerow([r[c] for c in out]); continue
    n+=1
    r=dict(o)
    a,b,c=s['a'],s['b'],s['c']
    if a is not None: r['us_share']=a
    if b is not None: r['category_share']=b
    if c is not None: r['direct_share']=c
    if None not in (a,b,c): r['bound']=round(max(0,a+b+c-2),3)
    r['category']=s['cat']; r['decision']=s['decision']; r['reason_code']=s['reason'] if s['decision']=='reject' else ''
    r['flags']=s['flags']
    if s['quote']: r['evidence_quote']=s['quote']
    r['evidence_url']=s['url']; r['reviewer']='PASS2_customer_researcher (hand re-read; outcome-blind)'
    if s['decision']=='accept' and (r['bound']=='' or float(r['bound'])<0.70): raise SystemExit(f'accept below bound {k}')
    r['prior_decision']=o['decision']; r['prior_reason']=o['reason_code']
    r['changed']=str(s['decision']!=o['decision'])
    r['reread']='True'
    r['pass2_note']=s['note']
    W.writerow([r[c] for c in out])
print('rows',n,'missing in-scope',len(missing))
import collections
print(collections.Counter(k[0] for k in missing))
