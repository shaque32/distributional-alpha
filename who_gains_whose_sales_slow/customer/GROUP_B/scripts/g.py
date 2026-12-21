import sys,csv,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import txt
B='/home/user/wgs/customer/GROUP_B/'
U={r[1]:r for r in csv.reader(open(B+'filing_urls.csv'))}
for r in csv.reader(open(B+'screen_urls.csv')): U.setdefault(r[1],r)
F=sorted(csv.DictReader(open(B+'proceed_filings.csv')),key=lambda r:(int(r['cik']),r['filed']))
_c={}
def T(adsh):
    if adsh not in _c: _c[adsh]=re.sub(r'[ \t\r\f\v]+',' ',txt.totext(U[adsh][3]))
    return _c[adsh]
def g(adsh,pat,n=2,w=150):
    t=T(adsh);out=[];last=-10**9
    for m in re.finditer(pat,t,re.I):
        if m.start()-last<w*2: continue
        last=m.start();out.append(re.sub(r'\s+',' ',t[max(0,m.start()-w):m.end()+w]))
        if len(out)>=n:break
    return out
if __name__=='__main__':
    cik=sys.argv[1];pat=sys.argv[2];n=int(sys.argv[3]) if len(sys.argv)>3 else 1;w=int(sys.argv[4]) if len(sys.argv)>4 else 150
    which=sys.argv[5] if len(sys.argv)>5 else 'first'
    fs=[f for f in F if f['cik']==cik]
    sel=fs if which=='all' else ([fs[0]] if which=='first' else [fs[-1]])
    for f in sel:
        print('--',f['adsh'],f['filed'],f['period'])
        for s in g(f['adsh'],pat,n,w): print('   ',s)
