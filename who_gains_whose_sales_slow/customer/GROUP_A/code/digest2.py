import sys; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from extract import *; from screenlist import *
lo,hi=int(sys.argv[1]),int(sys.argv[2]); n=int(sys.argv[3]); ml=int(sys.argv[4])
for c in cands[lo:hi]:
    s=screening(c['cik'])
    try:
        t=load(c['cik'],s['adsh']); I=' // '.join(intro(t,n,ml))
        tf=t.lower()
        f=lambda w: tf.count(w)
        meta=f"fr{f('franchis')} wh{f('wholesale')} res{f('residential')} intl{f('international')+f('foreign')}"
    except Exception as e: I='ERR '+str(e);meta=''
    print(f"[{c['cik']}] {c['name'][:28]} {int(float(c['sic_last']))} {meta}: {I}")
