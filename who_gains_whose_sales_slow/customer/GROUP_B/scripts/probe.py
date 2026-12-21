import sys,csv,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import txt
B='/home/user/wgs/customer/GROUP_B/'
U={r[1]:r for r in csv.reader(open(B+'filing_urls.csv'))}
for r in csv.reader(open(B+'screen_urls.csv')): U.setdefault(r[1],r)
def snips(t,pat,n=2,w=140,flags=re.I):
    out=[];last=-10**9
    for m in re.finditer(pat,t,flags):
        if m.start()-last<500: continue
        last=m.start(); out.append(re.sub(r'\s+',' ',t[max(0,m.start()-w):m.end()+w]))
        if len(out)>=n: break
    return out
P={
 'US':r'(outside (of )?the (U\.?S\.?|United States)|international (net )?(sales|operations|revenue|stores|segment)|Canad(a|ian)|Puerto Rico|United Kingdom|all of our (stores|operations)|substantially all of (our|the Company.s) (net )?(sales|revenue|operations|stores))',
 'CAT':r'(\d{1,2}(\.\d)?\s?%|percent)[^.]{0,60}(apparel|footwear|merchandise|furniture|accessories|jewelry|categor|admission|concession|home|food)|(apparel|footwear|accessories|womens?|mens?|children|cosmetics|jewelry|furniture|home)[^.]{0,60}\d{1,2}(\.\d)?\s?%',
 'DIR':r'(wholesale|franchis|licens|business customers|commercial customers|direct segment|retail segment)',
}
def probe(adsh,keys=('US','CAT','DIR'),n=2,w=140):
    u=U[adsh]
    if not u[3] or u[3]=='None' or not os.path.exists(u[3]): print('NOFILE',adsh);return
    t=txt.totext(u[3])
    for k in keys:
        for s in snips(t,P[k],n,w): print(f'  {k}>',s)
if __name__=='__main__':
    probe(sys.argv[1],tuple(sys.argv[2].split(',')) if len(sys.argv)>2 else ('US','CAT','DIR'),int(sys.argv[3]) if len(sys.argv)>3 else 2)
